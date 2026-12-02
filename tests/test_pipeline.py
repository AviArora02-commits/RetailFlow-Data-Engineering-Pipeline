import unittest,tempfile,sqlite3
from pathlib import Path
from pipeline import ingest,transform
class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.db=Path(self.tmp.name)/'test.db'
    def tearDown(self): self.tmp.cleanup()
    def test_initial(self): self.assertEqual(ingest(self.db,'data/batch1.csv')['accepted'],3)
    def test_quarantine(self): self.assertEqual(ingest(self.db,'data/batch1.csv')['rejected'],1)
    def test_replay(self):
        ingest(self.db,'data/batch1.csv'); self.assertEqual(ingest(self.db,'data/batch1.csv')['status'],'skipped')
    def test_incremental(self):
        ingest(self.db,'data/batch1.csv'); self.assertEqual(ingest(self.db,'data/batch2.csv'),{'status':'loaded','accepted':2,'rejected':1})
        with sqlite3.connect(self.db) as c: self.assertEqual(c.execute('SELECT COUNT(*),SUM(quantity*unit_cents) FROM orders').fetchone(),(5,55100))
    def test_bad_price(self):
        with self.assertRaises(ValueError): transform(dict(order_id='a',customer_id='b',product_id='c',order_date='2026-01-01',quantity='1',unit_price='NaN'))
