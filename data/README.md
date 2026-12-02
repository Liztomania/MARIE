# Daten

Erstbestand der Neo4j-Datenbank, erzeugt aus dem Protégé-Export [`model/marie.ttl`](../model/marie.ttl):

1. `erstbestand.cypher` – Knoten und Kanten (77 Knoten, 124 Kanten), erzeugt mit `ttl_to_cypher.py`; nicht von Hand ändern
2. `abgeleitete_kanten.cypher` – berechnete Netzwerkkanten `CONNECTED_WITH` aus gemeinsamen Ereignissen
3. `pruefung.cypher` – Gegenprüfung nach dem Import (Soll-Werte als Kommentar)

Neu erzeugen: `python3 data/ttl_to_cypher.py model/marie.ttl data/erstbestand.cypher`
