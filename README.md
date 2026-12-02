# MARIE – Meeting Artists in Research and Interdisciplinary Education

Netzwerkvisualisierung kunsthistorischer Beziehungen am Fallbeispiel Paula Modersohn-Becker.

Dieses Repositorium enthält den funktionalen Prototyp, der im Rahmen einer Masterarbeit im Studiengang *Digitale Methodik in den Geistes- und Kulturwissenschaften* (Hochschule Mainz und Johannes Gutenberg-Universität Mainz) entstanden ist.


🔗 Prototyp: (Link folgt noch, Stand Dezember 2026)
🔗 Landingpage: [ma-rie.eu](https://www.ma-rie.eu/) ([Repository](https://github.com/Liztomania/MARIE-landing))

### Inhalt

Das Repositorium bildet die Prüfungsleistungen der Masterarbeit ab:

- **Thesis:** Die schriftliche Ausarbeitung wird nach Abgabe im Ordner [`thesis/`](./thesis) als PDF abgelegt.
- **Daten:** Der Erstbestand der Datenbank liegt als Cypher-Dateien in [`data/`](./data). Er wird mit `data/ttl_to_cypher.py` aus dem Protégé-Export [`model/marie.ttl`](./model/marie.ttl) erzeugt; Reihenfolge und Inhalt der Dateien erläutert [`data/README.md`](./data/README.md).
- **Prototyp/Website:** Das Python-Backend (Flask) in [`backend/`](./backend) fragt die Neo4j-Datenbank per Cypher ab und liefert die Seiten aus; Templates, CSS und die Netzwerkansicht (Cytoscape.js) liegen in [`frontend/`](./frontend).
- **Poster:** Wird nach Fertigstellung in [`poster/`](./poster) als PDF abgelegt.

## Projektkontext

MARIE macht künstlerische und persönliche Beziehungen zwischen historischen Akteur:innen sichtbar, die in normdatenbasierten Systemen wie der GND oder Wikidata nicht primär als Netzwerk erschlossen sind. Als Fallbeispiel dient ein Sechs-Personen-Netzwerk um Paula Modersohn-Becker:

- Paula Modersohn-Becker
- Rainer Maria Rilke
- Clara Rilke-Westhoff
- Camille Claudel
- Bernhard Hoetger
- Auguste Rodin

## Datenquellen

- **GND** – Personendaten und Basisrelationen ([Gemeinsame Normdatei, Deutsche Nationalbibliothek](https://www.dnb.de/gnd))
- **Briefe** – Paula Modersohn-Becker, *Briefe und Tagebuchblätter*, hrsg. von S. D. Gallwitz, 13. Aufl. (Berlin: Kurt Wolff, 1920); benutzt in der Fassung von [Projekt Gutenberg](https://projekt-gutenberg.org/authors/paula-modersohn-becker/books/briefe-und-tagebuchblaetter/)
- **Ausstellungskatalog** – Yvette Deseyve und Frank Schmidt, Hrsg., *Camille Claudel & Bernhard Hoetger: Emanzipation von Rodin* (München: Hirmer, 2025)
- **Sammlung** – [Online-Sammlung der Hamburger Kunsthalle](https://online-sammlung.hamburger-kunsthalle.de/)

Die Fundstelle jeder Beziehung ist in der Datenbank als Kanteneigenschaft (`provenance`, `evidence`) hinterlegt.

## Datenmodellierung

Die Modellierung folgt den Stufen vom konzeptuellen über das logische zum physischen Modell: Ausgangspunkt ist ein Entity-Relationship-Modell (draw.io), auf dessen Basis die Entscheidung für CIDOC CRM (Version 7.1.3) als Ontologie begründet wird. Die Abbildung auf CIDOC CRM wurde in [Protégé](https://protege.stanford.edu/) modelliert und mit Individuen getestet; der Turtle-Export liegt als [`model/marie.ttl`](./model/marie.ttl) vor. Aus ihm wird der Erstbestand der Neo4j-Datenbank in [`data/`](./data) erzeugt.

## Software

| Bereich | Technologie | Dokumentation |
|---|---|---|
| Datenbank | [Neo4j](https://neo4j.com/) (lokal über [Neo4j Desktop](https://neo4j.com/download/)) | [Docs](https://neo4j.com/docs/) |
| Backend | [Python](https://www.python.org/) 3.13 mit [Flask](https://flask.palletsprojects.com/) 3.1 und dem [Neo4j-Python-Treiber](https://neo4j.com/docs/python-manual/current/) 6.3 | [Flask Docs](https://flask.palletsprojects.com/) |
| Visualisierung | [Cytoscape.js](https://js.cytoscape.org/) 3.35 | [Docs](https://js.cytoscape.org/#getting-started) |
| Datenmodellierung | [draw.io](https://www.drawio.com/) (ERM), [Protégé](https://protege.stanford.edu/) (CIDOC CRM 7.1.3) | [Protégé Docs](https://protegewiki.stanford.edu/) |

## Repository-Struktur

```
├── backend/     # Python: db.py (Verbindung zu Neo4j), app.py (Flask-Anwendung), requirements.txt
├── data/        # Erstbestand (erstbestand.cypher), abgeleitete Netzwerkkanten, Prüfabfragen, Konvertierungsskript ttl_to_cypher.py
├── docs/        # Dokumentation, Screenshots
├── frontend/    # Templates (Jinja2/HTML), CSS, Schriften, Abbildungen, Cytoscape.js-Netzwerkansicht
├── model/       # Protégé-Export der MARIE-Ontologie (marie.ttl), ER-Modell
├── poster/      # Poster (PDF)
└── thesis/      # Schriftliche Ausarbeitung (PDF)
```

## Setup

Voraussetzungen: Python ≥ 3.13 und eine Neo4j-Datenbank (z. B. eine lokale Instanz in [Neo4j Desktop](https://neo4j.com/download/)).

**1. Repository klonen und Python-Umgebung einrichten**

```bash
git clone https://github.com/Liztomania/MARIE.git
cd MARIE/backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**2. Zugangsdaten hinterlegen**

```bash
cp .env.example .env
```

Anschließend in `backend/.env` die Zugangsdaten der eigenen Neo4j-Instanz eintragen. Die Datei ist über `.gitignore` von der Versionierung ausgeschlossen.

**3. Datenbank befüllen**

Die Dateien aus `data/` in dieser Reihenfolge ausführen (Neo4j Browser oder `cypher-shell`):

1. `erstbestand.cypher` – Knoten und Kanten aus dem Protégé-Export
2. `abgeleitete_kanten.cypher` – berechnete Netzwerkkanten (`CONNECTED_WITH`)
3. optional `pruefung.cypher` – Gegenprüfung des Bestands

Beide Skripte arbeiten mit `MERGE` und können daher gefahrlos mehrfach ausgeführt werden.

**4. Prototyp starten**

```bash
python db.py     # Verbindungstest
python app.py
```

Der Prototyp ist dann unter <http://127.0.0.1:5001> erreichbar.

## Autorin

Elisabeth Pilhofer – Masterarbeit, betreut von Prof. Dr. phil. Franziska Klemstein (HTWK Leipzig) und Prof. Dr. phil. Gabriele Schmid (HKS Ottersberg).

## Lizenz und Zitation

- **Code** (Python, Templates, CSS, JavaScript, Cypher-Skripte): [GNU Affero General Public License v3.0](./LICENSE) (AGPL-3.0)
- **Daten, Ontologie und Dokumentation**: [Creative Commons BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.de)

Ausgenommen ist Material Dritter, für das die jeweiligen Lizenzen und Rechte gelten: Werkabbildungen in `frontend/static/img/werke/` (auch in den Screenshots), die Schriften Bitter und Montserrat (SIL Open Font License) sowie Cytoscape.js (MIT).

Zitationsvorschlag (Chicago 17th ed.):
Pilhofer, Elisabeth. „Paula und der Panther in Paris: Entwicklung des Online-Tools MARIE zur Visualisierung kunsthistorischer Netzwerke.“ Masterarbeit, Hochschule Mainz und Johannes Gutenberg-Universität Mainz, 2027.
