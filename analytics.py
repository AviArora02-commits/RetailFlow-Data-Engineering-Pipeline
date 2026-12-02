"""Print each analytics query as a JSON result set."""
import argparse,sqlite3,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--db',default='warehouse.db');a=p.parse_args()
with sqlite3.connect(a.db) as c:
    c.row_factory=sqlite3.Row
    for query in Path(__file__).with_name('sql').joinpath('analytics.sql').read_text().split(';'):
        if query.strip(): print(json.dumps([dict(r) for r in c.execute(query)],indent=2))
