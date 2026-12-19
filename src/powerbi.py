"""Generate the portable Maison Orme Power BI project from the SQL export."""
import base64
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi"
REPORT = OUT / "Orme.Report"
MODEL = OUT / "Orme.SemanticModel"
DEFINITION = REPORT / "definition"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
PAGE = "ea01bdf403914ffc94a2"
EURO = '#,##0 "€"'
PERCENT = '0.00%'
DIMENSIONS = {"period": "Période", "channel": "Canal", "city": "Ville", "category": "Univers"}
METRICS = ["tickets", "returns", "billed", "revenue", "contribution"]


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def definition(path, schema, **fields):
    write(DEFINITION / path, {"$schema": SCHEMA + "item/report/definition/" + schema + "/schema.json", **fields})


def table(name, fields, expression):
    columns = []
    for field in fields:
        numeric = field in METRICS
        columns.append(dict(name="raw_" + field if numeric else field, sourceColumn=field, dataType="int64" if numeric else "string",
                            summarizeBy="none", isHidden=name == "Ventes"))
    return dict(name=name, columns=columns, partitions=[
        dict(name=name, mode="import", source=dict(type="m", expression=expression))
    ])


def measures():
    result = []

    def add(name, dax, fmt):
        result.append(dict(name=name, expression=dax, formatString=fmt))

    for name, field in zip(["Tickets", "Retours", "Facturé", "CA net", "Contribution"], METRICS):
        add(name, f"SUM('Ventes'[raw_{field}])", "#,##0" if field in ("tickets", "returns") else EURO)
    add("Taux retour", "DIVIDE([Retours], [Tickets])", PERCENT)
    add("Taux contribution", "DIVIDE([Contribution], [CA net])", PERCENT)
    for year in (2024, 2025):
        for metric in ("CA net", "Contribution", "Taux retour", "Taux contribution", "Tickets", "Retours"):
            fmt = next(m["formatString"] for m in result if m["name"] == metric)
            add(f"{metric} {year}", f"CALCULATE([{metric}], 'Calendrier'[Année] = \"{year}\")", fmt)
    for metric in ("CA net", "Contribution"):
        add("Variation " + metric, f"DIVIDE([{metric} 2025] - [{metric} 2024], [{metric} 2024])", PERCENT)
    return result


def semantic_model():
    source = ROOT / "data/monthly.csv"
    with source.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    payload = base64.b64encode(source.read_bytes()).decode()
    types = ", ".join('{"' + field + '", Int64.Type}' for field in METRICS)
    fact = table("Ventes", list(rows[0]), [
        "let",
        f'    Source = Binary.FromText("{payload}", BinaryEncoding.Base64),',
        '    Raw = Csv.Document(Source, [Delimiter=",", Encoding=65001]),',
        '    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),',
        '    Typed = Table.TransformColumnTypes(Headers, {' + types + '}, "fr-FR")',
        "in",
        "    Typed"
    ])
    fact["measures"] = measures()
    tables = [fact]
    relationships = []
    for key, label in DIMENSIONS.items():
        name = "Calendrier" if key == "period" else label
        values = sorted({row[key] for row in rows})
        fields = [label]
        records = [[v] for v in values]
        if key == "period":
            fields += ["Année", "Mois"]
            records = [[v, v[:4], v[5:]] for v in values]
        literals = ", ".join("{" + ", ".join(json.dumps(s, ensure_ascii=False) for s in row) + "}" for row in records)
        header = ", ".join(f"{field} = text" for field in fields)
        tables.append(table(name, fields, [f"#table(type table [{header}], {{{literals}}})"]))
        relationships.append(dict(name="Ventes_" + key, fromTable="Ventes", fromColumn=key,
                                  toTable=name, toColumn=label, crossFilteringBehavior="oneDirection"))
    write(MODEL / "model.bim", dict(name="Orme", compatibilityLevel=1600,
          model=dict(culture="fr-FR", sourceQueryCulture="fr-FR", defaultPowerBIDataSourceVersion="powerBI_V3",
                     tables=tables, relationships=relationships)))


def projection(entity, prop):
    kind = "Measure" if entity == "Ventes" else "Column"
    field = {kind: {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}
    return dict(field=field, queryRef=entity + "." + prop, nativeQueryRef=prop)


def visual(index, kind, x, y, width, height, **roles):
    name = f"{index:020x}"
    state = {role: dict(projections=items) for role, items in roles.items()}
    definition(f"pages/{PAGE}/visuals/{name}/visual.json", "visualContainer/2.1.0", name=name,
               position=dict(x=x, y=y, width=width, height=height, z=index, tabOrder=index),
               visual=dict(visualType=kind, query=dict(queryState=state), drillFilterOtherVisuals=True))


def metrics(*names):
    return [projection("Ventes", name) for name in names]


def report():
    write(OUT / "Orme.pbip", {"$schema": SCHEMA + "pbip/pbipProperties/1.0.0/schema.json",
          "version": "1.0", "artifacts": [{"report": {"path": "Orme.Report"}}],
          "settings": {"enableAutoRecovery": True}})
    write(MODEL / "definition.pbism", {"$schema": SCHEMA + "item/semanticModel/definitionProperties/1.0.0/schema.json",
          "version": "1.0", "settings": {}})
    write(REPORT / "definition.pbir", {"$schema": SCHEMA + "item/report/definitionProperties/2.0.0/schema.json",
          "version": "4.0", "datasetReference": {"byPath": {"path": "../Orme.SemanticModel"}}})
    definition("version.json", "versionMetadata/1.0.0", version="2.0.0")
    definition("report.json", "report/2.0.0", themeCollection={})
    definition("pages/pages.json", "pagesMetadata/1.0.0", pageOrder=[PAGE], activePageName=PAGE)
    definition(f"pages/{PAGE}/page.json", "page/1.4.0", name=PAGE, displayOption="FitToPage",
               displayName="Maison Orme · 2025 vs 2024 · Simulation", width=1280, height=780)
    for i, label in enumerate(["Ville", "Canal", "Univers"]):
        visual(i, "slicer", 16 + i*420, 8, 408, 130, Values=[projection(label, label)])
    for i, metric in enumerate(["CA net", "Contribution", "Taux contribution", "Taux retour"]):
        visual(i+3, "card", 16+i*315, 148, 300, 112, Values=metrics(metric+" 2025"))
    visual(7, "clusteredColumnChart", 16, 275, 740, 300, Category=[projection("Calendrier", "Mois")],
           Y=metrics("CA net 2024", "CA net 2025"))
    visual(8, "clusteredBarChart", 770, 275, 490, 300, Category=[projection("Univers", "Univers")],
           Y=metrics("Taux retour 2024", "Taux retour 2025"))
    visual(9, "tableEx", 16, 595, 1248, 170, Values=[projection("Canal", "Canal")] +
           metrics("Tickets 2025", "Retours 2025", "CA net 2025", "Variation CA net",
                   "Contribution 2025", "Variation Contribution", "Taux contribution 2025"))


if __name__ == "__main__":
    semantic_model()
    report()
