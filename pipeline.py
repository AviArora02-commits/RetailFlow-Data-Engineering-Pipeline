"""Incremental retail ETL with transactional SQLite loading and quarantine."""
import argparse,csv,sqlite3,json,hashlib
from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation

SCHEMA='''CREATE TABLE IF NOT EXISTS customers(customer_id TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS products(product_id TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS orders(order_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers, product_id TEXT NOT NULL REFERENCES products, order_date TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0), unit_cents INTEGER NOT NULL CHECK(unit_cents>=0));
CREATE TABLE IF NOT EXISTS batches(digest TEXT PRIMARY KEY, source TEXT NOT NULL, accepted INTEGER, rejected INTEGER);
CREATE TABLE IF NOT EXISTS quarantine(digest TEXT, line INTEGER, reason TEXT, payload TEXT, PRIMARY KEY(digest,line));'''
FIELDS={'order_id','customer_id','product_id','order_date','quantity','unit_price'}
def transform(row):
    ids=[row[k].strip() for k in ('order_id','customer_id','product_id')]
    if not all(ids): raise ValueError('Missing identifier')
    date=datetime.strptime(row['order_date'],'%Y-%m-%d').date().isoformat()
    qty=int(row['quantity']); price=Decimal(row['unit_price'])
    if not price.is_finite() or price<0 or price>Decimal('1000000000') or price*100!=int(price*100) or not 0<qty<=1000000: raise ValueError('Invalid quantity or price')
    return (*ids,date,qty,int(price*100))
def ingest(db,source):
    source=Path(source); raw=source.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    import io
    reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    if not FIELDS.issubset(reader.fieldnames or []): raise ValueError('Missing required CSV columns')
    with sqlite3.connect(db) as conn:
        conn.execute('PRAGMA foreign_keys=ON'); conn.executescript(SCHEMA)
        conn.execute('BEGIN IMMEDIATE')
        if conn.execute('SELECT 1 FROM batches WHERE digest=?',(digest,)).fetchone(): return {'status':'skipped','accepted':0,'rejected':0}
        accepted=rejected=0
        for line,row in enumerate(reader,2):
            try:
                values=transform(row)
                old=conn.execute('SELECT * FROM orders WHERE order_id=?',(values[0],)).fetchone()
                if old and old!=values: raise ValueError('Conflicting order ID')
            except (ValueError,TypeError,KeyError,InvalidOperation,OverflowError) as e:
                conn.execute('INSERT INTO quarantine VALUES(?,?,?,?)',(digest,line,str(e),json.dumps(row))); rejected+=1; continue
            if old: continue
            conn.execute('INSERT OR IGNORE INTO customers VALUES(?)',(values[1],)); conn.execute('INSERT OR IGNORE INTO products VALUES(?)',(values[2],)); conn.execute('INSERT INTO orders VALUES(?,?,?,?,?,?)',values); accepted+=1
        conn.execute('INSERT INTO batches VALUES(?,?,?,?)',(digest,source.name,accepted,rejected))
        return {'status':'loaded','accepted':accepted,'rejected':rejected}
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('sources',nargs='+'); p.add_argument('--db',default='warehouse.db'); a=p.parse_args()
    for source in a.sources: print(json.dumps({'source':source,**ingest(a.db,source)}))
if __name__=='__main__': main()
