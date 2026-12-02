"""MARIE – Flask-Anwendung."""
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

# Alle abgeleiteten Verbindungen zwischen den Kernpersonen (für das Netzwerk)
KANTEN = """
MATCH (a:E21_Person)-[:CONNECTED_WITH]->(b:E21_Person)
WHERE (a)-[:P2_HAS_TYPE]->(:E55_Type {label: 'core person'})
  AND (b)-[:P2_HAS_TYPE]->(:E55_Type {label: 'core person'})
RETURN a.id AS quelle, b.id AS ziel
"""

# Direkte Verbindungen über die abgeleiteten Kanten CONNECTED_WITH
DIREKT = """
MATCH (a:E21_Person {id: $person_a})-[r:CONNECTED_WITH]-(b:E21_Person {id: $person_b})
MATCH (e:Resource {uri: r.via})
OPTIONAL MATCH (e)-[:P4_HAS_TIME_SPAN]->(t:E52_Time_Span)
RETURN a.id AS von_id, b.id AS zu_id, a.label AS von, b.label AS zu,
       e.label AS ereignis, r.kind AS art, t.year AS jahr,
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
RETURN x.id AS von_id, y.id AS zu_id, x.label AS von, y.label AS zu,
       e.label AS ereignis, r.kind AS art, t.year AS jahr,
       r.provenance AS herkunft, r.evidence AS belege
ORDER BY i
"""

# Lebensdaten: Geburts- und Sterbejahr über E67_Birth und E69_Death
LEBEN = """
MATCH (p:E21_Person) WHERE p.id IN $ids
OPTIONAL MATCH (g:E67_Birth)-[:P98_BROUGHT_INTO_LIFE]->(p)
OPTIONAL MATCH (g)-[:P4_HAS_TIME_SPAN]->(tg:E52_Time_Span)
OPTIONAL MATCH (d:E69_Death)-[:P100_WAS_DEATH_OF]->(p)
OPTIONAL MATCH (d)-[:P4_HAS_TIME_SPAN]->(td:E52_Time_Span)
RETURN p.id AS id, tg.year AS geboren, td.year AS gestorben
"""

# Anzeigenamen
HERKUNFT = {"letter": "Brief", "literature": "Literatur", "collection": "Sammlung", "gnd": "GND"}
ART = {"meeting": "Treffen", "exhibition": "Ausstellung", "employment": "Arbeitsverhältnis"}


def auswahl_pruefen(person_a, person_b, personen):
    """Gibt bei ungültiger Auswahl die Startseite mit Meldung zurück, sonst None."""
    meldung = None
    if not person_a or not person_b:
        meldung = "Bitte wähle zwei Personen aus."
    elif person_a == person_b:
        meldung = "Bitte wähle zwei verschiedene Personen aus."
    if meldung:
        return render_template(
            "start.html", personen=personen, person_a=person_a, person_b=person_b, meldung=meldung
        )
    return None


def verbindungen_holen(person_a, person_b):
    """Direkte Verbindungen; falls keine, den kürzesten Weg. Gibt (Liste, direkt) zurück."""
    parameter = {"person_a": person_a, "person_b": person_b}
    beziehungen = run_query(DIREKT, parameter)
    if beziehungen:
        return beziehungen, True
    return run_query(WEG, parameter), False


def lebensdaten(zeile):
    """Formatiert Geburts- und Sterbejahr, z. B. 1876–1907."""
    geboren, gestorben = zeile.get("geboren"), zeile.get("gestorben")
    if geboren and gestorben:
        return f"{geboren}–{gestorben}"
    if geboren:
        return f"geb. {geboren}"
    if gestorben:
        return f"gest. {gestorben}"
    return ""


def netz_elemente(personen, person_a, person_b, beziehungen):
    """Knoten und zusammengefasste Kanten im Cytoscape-Format; Auswahl und Verbindung als 'auswahl' markiert."""
    blaue_kanten = {frozenset((b["von_id"], b["zu_id"])) for b in beziehungen}
    elemente = []
    for p in personen:
        klasse = "auswahl" if p["id"] in (person_a, person_b) else ""
        rolle = "a" if p["id"] == person_a else "b" if p["id"] == person_b else ""
        elemente.append({"data": {"id": p["id"], "label": p["label"], "rolle": rolle}, "classes": klasse})
    gesehen = set()
    for k in run_query(KANTEN):
        paar = frozenset((k["quelle"], k["ziel"]))
        if paar in gesehen:
            continue
        gesehen.add(paar)
        klasse = "auswahl" if paar in blaue_kanten else ""
        elemente.append(
            {"data": {"id": "-".join(sorted(paar)), "source": k["quelle"], "target": k["ziel"]}, "classes": klasse}
        )
    return elemente


@app.route("/")
def start():
    return render_template("start.html", personen=run_query(PERSONEN), person_a="", person_b="")


@app.route("/verbindungen")
def verbindungen():
    person_a = request.args.get("person_a", "")
    person_b = request.args.get("person_b", "")
    personen = run_query(PERSONEN)
    fehler = auswahl_pruefen(person_a, person_b, personen)
    if fehler:
        return fehler
    namen = {p["id"]: p["label"] for p in personen}
    beziehungen, direkt = verbindungen_holen(person_a, person_b)
    return render_template(
        "verbindungen.html",
        personen=personen,
        person_a=person_a,
        person_b=person_b,
        name_a=namen.get(person_a, person_a),
        name_b=namen.get(person_b, person_b),
        elemente=netz_elemente(personen, person_a, person_b, beziehungen),
    )


@app.route("/netzwerk")
def netzwerk():
    person_a = request.args.get("person_a", "")
    person_b = request.args.get("person_b", "")
    personen = run_query(PERSONEN)
    fehler = auswahl_pruefen(person_a, person_b, personen)
    if fehler:
        return fehler
    namen = {p["id"]: p["label"] for p in personen}
    beziehungen, direkt = verbindungen_holen(person_a, person_b)

    jahre = {z["id"]: lebensdaten(z) for z in run_query(LEBEN, {"ids": [person_a, person_b]})}

    zwischen = [b["zu_id"] for b in beziehungen[:-1]] if not direkt else []
    elemente = netz_elemente(personen, person_a, person_b, beziehungen)

    return render_template(
        "netzwerk.html",
        person_a=person_a,
        person_b=person_b,
        name_a=namen.get(person_a, person_a),
        name_b=namen.get(person_b, person_b),
        zwischen=[namen.get(z, z) for z in zwischen],
        jahre_a=jahre.get(person_a, ""),
        jahre_b=jahre.get(person_b, ""),
        beziehungen=beziehungen,
        direkt=direkt,
        elemente=elemente,
        herkunft=HERKUNFT,
        art=ART,
    )


def personen_kontext(person_a, person_b):
    """Prüft die Auswahl; gibt (Fehlerseite, None) oder (None, Namen und Lebensdaten) zurück."""
    personen = run_query(PERSONEN)
    fehler = auswahl_pruefen(person_a, person_b, personen)
    if fehler:
        return fehler, None
    namen = {p["id"]: p["label"] for p in personen}
    jahre = {z["id"]: lebensdaten(z) for z in run_query(LEBEN, {"ids": [person_a, person_b]})}
    return None, {
        "person_a": person_a,
        "person_b": person_b,
        "name_a": namen.get(person_a, person_a),
        "name_b": namen.get(person_b, person_b),
        "jahre_a": jahre.get(person_a, ""),
        "jahre_b": jahre.get(person_b, ""),
    }


@app.route("/orte")
def orte():
    fehler, kontext = personen_kontext(request.args.get("person_a", ""), request.args.get("person_b", ""))
    return fehler or render_template("orte.html", **kontext)


@app.route("/werke")
def werke():
    fehler, kontext = personen_kontext(request.args.get("person_a", ""), request.args.get("person_b", ""))
    return fehler or render_template("werke.html", **kontext)


@app.route("/kontakt")
def kontakt():
    return render_template("kontakt.html")


@app.route("/impressum")
def impressum():
    return render_template("impressum.html")


@app.route("/datenschutz")
def datenschutz():
    return render_template("datenschutz.html")


if __name__ == "__main__":
    app.run(debug=True, port=5001)
