"""Generate a reproducible retail case and publish a standalone dashboard."""
import csv
import json
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CATALOG = [
    ("S01", "Maroquinerie", 1250, 390),
    ("S02", "Maroquinerie", 890, 295),
    ("R01", "Prêt-à-porter", 640, 240),
    ("R02", "Prêt-à-porter", 420, 160),
    ("A01", "Accessoires", 260, 85),
    ("A02", "Accessoires", 180, 62),
    ("C01", "Chaussures", 590, 210),
    ("C02", "Chaussures", 480, 190),
]


def simulate():
    rng = random.Random(2026)
    ticket = 0
    for year in (2024, 2025):
        for month in range(1, 13):
            peak = month in (11, 12)
            count = 900 + 450 * peak + 110 * (year == 2025)
            for _ in range(count):
                ticket += 1
                web = rng.random() < (0.36 if year == 2024 else 0.49)
                city = rng.choices(["Paris", "Lille", "Lyon"], [5, 2, 3])[0]
                sku, category, *_ = rng.choice(CATALOG)
                risk = 0.04 + 0.06 * web + 0.04 * (category == "Chaussures")
                if web and category == "Prêt-à-porter":
                    risk += 0.09 if year == 2024 else 0.21
                promo = rng.random() < (0.12 + 0.15 * peak + 0.10 * web)
                discount = rng.choice([10, 20]) if promo else 0
                yield (ticket, f"{year}-{month:02}", "Web" if web else "Boutique",
                       city, sku, discount, int(rng.random() < risk))


def export(db, table):
    cursor = db.execute(f"SELECT * FROM {table}")
    with (DATA / f"{table}.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow([col[0] for col in cursor.description])
        writer.writerows(cursor)


def build():
    DATA.mkdir(exist_ok=True)
    with sqlite3.connect(DATA / "build.tmp") as db:
        db.executescript((ROOT / "sql/model.sql").read_text(encoding="utf-8"))
        db.executemany("INSERT INTO product VALUES (?,?,?,?)", CATALOG)
        db.executemany("INSERT INTO sale VALUES (?,?,?,?,?,?,?)", simulate())
        for table in ("sale", "product", "monthly"):
            export(db, table)
        db.row_factory = sqlite3.Row
        rows = [dict(row) for row in db.execute("SELECT * FROM monthly")]
    db.close()
    (DATA / "build.tmp").replace(DATA / "retail.db")
    template = (ROOT / "src/template.html").read_text(encoding="utf-8")
    page = template.replace("__DATA__", json.dumps(rows, ensure_ascii=False))
    (ROOT / "dashboard.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    (DATA / "build.tmp").unlink(missing_ok=True)
    build()
