# Datenmodell

- **Entity-Relationship-Modell** ([`erm_MARIE.drawio`](./erm_marie.drawio), erstellt mit draw.io) – konzeptuelles Modell des Fallbeispiels, Ausgangspunkt der Ontologie-Entscheidung
- **MARIE-Ontologie** ([`marie.ttl`](./marie.ttl), Turtle-Export aus Protégé) – Abbildung des ERM auf CIDOC CRM 7.1.3 (per `owl:imports`), ergänzt um eigene Properties und die Individuen des Fallbeispiels; Grundlage für den Neo4j-Erstbestand in [`data/`](../data)
