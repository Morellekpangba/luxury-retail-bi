import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RetailTest(unittest.TestCase):
    def test_refund(self):
        with sqlite3.connect(":memory:") as db:
            db.executescript((ROOT / "sql/model.sql").read_text(encoding="utf-8"))
            db.execute("INSERT INTO product VALUES ('A','Test',100,40)")
            for flag in (0, 1):
                db.execute("INSERT INTO sale VALUES (?, '2025-01','Web','Paris','A',10,?)",
                           (flag, flag))
            result = db.execute("SELECT revenue, contribution FROM economics ORDER BY ticket")
            self.assertEqual(result.fetchall(), [(90, 38), (0, -30)])
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO sale SELECT * FROM sale")

    def test_reconciliation(self):
        with sqlite3.connect((ROOT / "data/retail.db").as_uri()+"?mode=ro", uri=True) as db:
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(db.execute("SELECT count(*) FROM monthly").fetchone(), (576,))
            values = db.execute("SELECT sum(tickets),sum(returns),sum(revenue),sum(contribution) FROM monthly")
            self.assertEqual(values.fetchone(), (24720, 2225, 12944686, 8113754))
            for query in (ROOT / "sql/analysis.sql").read_text(encoding="utf-8").split(";"):
                if query.strip():
                    self.assertTrue(db.execute(query).fetchall())
