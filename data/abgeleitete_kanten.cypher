// Abgeleitete Netzwerkkanten (CONNECTED_WITH) aus gemeinsamen E7-Ereignissen.
// Erst nach erstbestand.cypher ausfuehren. Idempotent (MERGE je Ereignis).
// Die Kante ist inhaltlich ungerichtet; im Frontend mit -[r:CONNECTED_WITH]- abfragen.
// derived = true markiert sie als berechnet (nicht aus Protégé uebernommen).
MATCH (a:E21_Person)<-[:P11_HAD_PARTICIPANT]-(e)-[:P11_HAD_PARTICIPANT]->(b:E21_Person)
WHERE a.uri < b.uri
OPTIONAL MATCH (e)-[:P2_HAS_TYPE]->(t)
OPTIONAL MATCH (:E31_Document)-[d:P70_DOCUMENTS]->(e)
WITH a, b, e, t,
     collect(DISTINCT d.provenance) AS prov,
     reduce(acc = [], x IN collect(d.evidence) | acc + x) AS ev
MERGE (a)-[r:CONNECTED_WITH {via: e.uri}]->(b)
SET r.derived = true, r.kind = t.label, r.provenance = prov, r.evidence = ev;
