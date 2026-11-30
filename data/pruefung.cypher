// Gegenpruefung nach dem Import (Soll-Werte in Klammern)
MATCH (n) RETURN count(n) AS nodes;                                   // 77
MATCH ()-[r]->() WHERE r.derived IS NULL RETURN count(r) AS edges;    // 124
MATCH ()-[r:CONNECTED_WITH]->() RETURN count(r) AS derived;           // 6
MATCH ()-[r]->() WHERE r.provenance IS NOT NULL AND r.derived IS NULL
RETURN r.provenance AS provenance, count(*) AS n ORDER BY provenance; // collection 1, gnd 36, letter 5, literature 2
MATCH (a)-[r:CONNECTED_WITH]->(b)
RETURN a.label, b.label, r.kind, r.provenance ORDER BY a.label, b.label; // 6 Zeilen
