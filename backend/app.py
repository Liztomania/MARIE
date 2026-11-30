"""MARIE – Flask-Anwendung (Stufe 1: serverseitig gerendertes HTML, ohne JavaScript)."""
from pathlib import Path

from flask import Flask, render_template, request

from db import run_query

FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
app = Flask(
    __name__,
    template_folder=str(FRONTEND / "templates"),
    static_folder=str(FRONTEND / "static"),
)

# Personen für die Auswahl: nur die sechs Kernpersonen des Fallbeispiels
PERSONEN = """
MATCH (p:E21_Person)-[:P2_HAS_TYPE]->(:E55_Type {label: 'core person'})
RETURN p.id AS id, p.label AS label
ORDER BY label
"""

# Direkte Verbindungen über die abgeleiteten Kanten CONNECTED_WITH
DIREKT = """
MATCH (a:E21_Person {id: $person_a})-[r:CONNECTED_WITH]-(b:E21_Person {id: $person_b})
MATCH (e:Resource {uri: r.via})
OPTIONAL MATCH (e)-[:P4_HAS_TIME_SPAN]->(t:E52_Time_Span)
RETURN a.label AS von, b.label AS zu, e.label AS ereignis, t.year AS jahr,
       r.provenance AS herkunft, r.evidence AS belege
ORDER BY jahr
"""

# Kürzester Weg über andere Personen, falls es keine direkte Verbindung gibt
WEG = """
MATCH (a:E21_Person {id: $person_a}), (b:E21_Person {id: $person_b})
MATCH p = shortestPath((a)-[:CONNECTED_WITH*..6]-(b))
UNWIND range(0, length(p) - 1) AS i
WITH i, nodes(p)[i] AS x, nodes(p)[i + 1] AS y, relationships(p)[i] AS r
MATCH (e:Resource {uri: r.via})
OPTIONAL MATCH (e)-[:P4_HAS_TIME_SPAN]->(t:E52_Time_Span)
RETURN x.label AS von, y.label AS zu, e.label AS ereignis, t.year AS jahr,
       r.provenance AS herkunft, r.evidence AS belege
ORDER BY i
"""

# Anzeigenamen für die Herkunft der Belege
HERKUNFT = {"letter": "Brief", "literature": "Literatur", "collection": "Sammlung", "gnd": "GND"}


@app.route("/")
def start():
    return render_template("start.html", personen=run_query(PERSONEN), person_a="", person_b="")


@app.route("/verbindungen")
def verbindungen():
    person_a = request.args.get("person_a", "")
    person_b = request.args.get("person_b", "")
    personen = run_query(PERSONEN)
    meldung = None
    if not person_a or not person_b:
        meldung = "Bitte wähle zwei Personen aus."
    elif person_a == person_b:
        meldung = "Bitte wähle zwei verschiedene Personen aus."
    if meldung:
        return render_template(
            "start.html",
            personen=personen,
            person_a=person_a,
            person_b=person_b,
            meldung=meldung,
        )
    namen = {p["id"]: p["label"] for p in personen}
    parameter = {"person_a": person_a, "person_b": person_b}
    beziehungen = run_query(DIREKT, parameter)
    direkt = bool(beziehungen)
    if not direkt:
        beziehungen = run_query(WEG, parameter)
    return render_template(
        "verbindungen.html",
        personen=personen,
        person_a=person_a,
        person_b=person_b,
        name_a=namen.get(person_a, person_a),
        name_b=namen.get(person_b, person_b),
        beziehungen=beziehungen,
        direkt=direkt,
        herkunft=HERKUNFT,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)
