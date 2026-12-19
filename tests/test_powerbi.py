import base64
import csv
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "powerbi"


class PowerBITest(unittest.TestCase):
    def setUp(self):
        model = PROJECT / "Orme.SemanticModel/model.bim"
        self.model = json.loads(model.read_text(encoding="utf-8"))["model"]
        self.tables = {t["name"]: t for t in self.model["tables"]}

    def test_snapshot(self):
        query = self.tables["Ventes"]["partitions"][0]["source"]["expression"]
        encoded = re.search(r'Binary.FromText\("([^"]+)"', query[1]).group(1)
        snapshot = base64.b64decode(encoded, validate=True)
        self.assertEqual(snapshot, (ROOT / "data/monthly.csv").read_bytes())
        rows = list(csv.DictReader(snapshot.decode().splitlines()))
        page = (ROOT / "dashboard.html").read_text(encoding="utf-8")
        embedded = json.JSONDecoder().raw_decode(page.split("const data = ", 1)[1])[0]
        self.assertEqual(rows, [{k: str(v) for k, v in row.items()} for row in embedded])
        for rel in self.model["relationships"]:
            dimension = self.tables[rel["toTable"]]
            source = dimension["partitions"][0]["source"]["expression"][0]
            for key in {row[rel["fromColumn"]] for row in rows}:
                self.assertIn(f'"{key}"', source)

    def test_bindings(self):
        columns = {name: {c["name"] for c in table["columns"]} for name, table in self.tables.items()}
        measures = self.tables["Ventes"]["measures"]
        names = {m["name"] for m in measures}
        self.assertEqual(len(names), len(measures))
        for measure in measures:
            for entity, field in re.findall(r"(?:'([^']+)')?\[([^\]]+)\]", measure["expression"]):
                self.assertIn(field, columns[entity] if entity else names)
        visuals = list(PROJECT.rglob("visual.json"))
        self.assertEqual(len(visuals), 10)
        for file in visuals:
            visual = json.loads(file.read_text(encoding="utf-8"))["visual"]
            for role in visual["query"]["queryState"].values():
                for projection in role["projections"]:
                    kind, field = next(iter(projection["field"].items()))
                    entity = field["Expression"]["SourceRef"]["Entity"]
                    self.assertIn(field["Property"], names if kind == "Measure" else columns[entity])
