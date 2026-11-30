#!/usr/bin/env python3
"""
ttl_to_cypher.py - MARIE: Protégé-Export (Turtle) -> Neo4j (Cypher, MERGE)

Aufruf:   python3 ttl_to_cypher.py ontology/marie.ttl data/erstbestand.cypher

Mapping-Regeln (Stand 30.11.2026)
---------------------------------
Knoten
  * jedes owl:NamedIndividual -> Knoten mit Labels :Resource + CIDOC-Klasse(n)
    (Bindestriche im Klassennamen werden zu Unterstrichen: E52_Time_Span)
  * Properties: uri (voll, MERGE-Schluessel), id (IRI-Fragment),
    label (rdfs:label ohne Sprachtag), notes (Liste, aus P3_has_note),
    year (Integer, nur bei E52_Time_Span, aus dem Label)
Kanten
  * nur Vorwaerts-Properties (P11, P70, ...); Inverse (P11i, P70i, ...) werden
    nicht importiert, weil Neo4j-Kanten in beide Richtungen traversierbar sind
  * Kantentyp = Propertyname in Grossbuchstaben, '-' -> '_' (P11_HAD_PARTICIPANT)
  * eigene Erweiterung marie:addressed_to -> ADDRESSED_TO
Kantenproperties aus Axiom-Annotationen
  * marie:provenance -> provenance (String)
  * marie:evidence   -> evidence   (immer Liste)
  * Annotation wird am Vorwaerts-Axiom gelesen; fehlt sie dort, am Axiom der
    Inversen (Fallback, betrifft P67 Brief -> Herstellung)
Default
  * Kanten P98, P100, P4, P7, die von einem E67_Birth/E69_Death-Knoten ausgehen
    und keine Annotation tragen, erhalten provenance = 'gnd' (ohne evidence)
  * alle uebrigen Kanten ohne Annotation: Property fehlt (IS NULL)
"""
import re
import sys
from collections import OrderedDict, defaultdict

CRM = "http://www.cidoc-crm.org/cidoc-crm/"
MARIE = "https://ma-rie.eu/ontology/marie#"
RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"
RDFS_LABEL = "http://www.w3.org/2000/01/rdf-schema#label"
OWL = "http://www.w3.org/2002/07/owl#"
NAMED_INDIVIDUAL = OWL + "NamedIndividual"

TOKEN = re.compile(
    r'"""(?:[^"\\]|\\.|"(?!""))*"""'          # long string
    r'|"(?:[^"\\]|\\.)*"(?:@[A-Za-z\-]+|\^\^\S+)?'  # string (+lang/datatype)
    r'|<[^>]*>'                                 # IRI
    r'|#[^\n]*'                                 # comment
    r'|[;,\[\]]'                                # punctuation
    r'|\.(?=\s|$)'                              # statement end
    r'|[^\s;,\[\]"<>]+'                         # word / prefixed name
)


class Lit(str):
    """Literal (Sprachtag wird verworfen)."""


def unescape(s):
    return re.sub(r'\\(u[0-9a-fA-F]{4}|.)', lambda m: {
        'n': '\n', 't': '\t', 'r': '\r', '"': '"', "'": "'", '\\': '\\'
    }.get(m.group(1)) or (chr(int(m.group(1)[1:], 16)) if m.group(1)[0] == 'u' else m.group(1)), s)


def tokenize(text):
    return [t for t in TOKEN.findall(text) if not t.startswith('#')]


class Parser:
    def __init__(self, text):
        self.toks = tokenize(text)
        self.i = 0
        self.prefixes = {}
        self.triples = []   # (s, p, o); bnodes as ('_:bN')
        self.nb = 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else None

    def next(self):
        t = self.toks[self.i]
        self.i += 1
        return t

    def term(self, t):
        if t.startswith('"""'):
            return Lit(unescape(re.match(r'"""(.*?)"""', t, re.S).group(1)))
        if t.startswith('"'):
            m = re.match(r'"((?:[^"\\]|\\.)*)"', t, re.S)
            return Lit(unescape(m.group(1)))
        if t.startswith('<'):
            return t[1:-1]
        if t == 'a':
            return RDF_TYPE
        pre, _, loc = t.partition(':')
        return self.prefixes[pre] + loc

    def bnode_body(self):
        bn = '_:b%d' % self.nb
        self.nb += 1
        self.pol(bn, end=']')
        assert self.next() == ']'
        return bn

    def pol(self, s, end):
        while True:
            p = self.term(self.next())
            while True:
                if self.peek() == '[':
                    self.next()
                    o = self.bnode_body()
                else:
                    o = self.term(self.next())
                self.triples.append((s, p, o))
                if self.peek() == ',':
                    self.next()
                    continue
                break
            if self.peek() == ';':
                self.next()
                if self.peek() in (end, '.'):
                    return
                continue
            return

    def parse(self):
        while self.peek() is not None:
            t = self.next()
            if t == '@prefix':
                pre = self.next().rstrip(':')
                self.prefixes[pre] = self.next()[1:-1]
                assert self.next() == '.'
            elif t == '@base':
                self.next()
                assert self.next() == '.'
            else:
                if t == '[':
                    s = self.bnode_body()
                else:
                    s = self.term(t)
                if self.peek() != '.':
                    self.pol(s, end='.')
                assert self.next() == '.'
        return self.triples


def local(iri):
    return iri.rsplit('#', 1)[-1] if iri.startswith(MARIE) else iri.rsplit('/', 1)[-1]


def cy(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n').replace('\r', '') + "'"


def cy_list(xs):
    return '[' + ', '.join(cy(x) for x in xs) + ']'


def main(src, dst):
    triples = Parser(open(src, encoding='utf-8').read()).parse()

    types = defaultdict(list)
    labels = {}
    notes = defaultdict(list)
    objprops = []
    axioms = defaultdict(dict)
    bn = defaultdict(dict)
    for s, p, o in triples:
        if s.startswith('_:'):
            bn[s].setdefault(p, []).append(o)
    for b, d in bn.items():
        if OWL + 'Axiom' in d.get(RDF_TYPE, []):
            key = (d[OWL + 'annotatedSource'][0], d[OWL + 'annotatedProperty'][0], d[OWL + 'annotatedTarget'][0])
            axioms[key] = {
                'provenance': d.get(MARIE + 'provenance', []),
                'evidence': d.get(MARIE + 'evidence', []),
            }

    individuals = {s for s, p, o in triples if p == RDF_TYPE and o == NAMED_INDIVIDUAL}
    for s, p, o in triples:
        if s.startswith('_:') or s not in individuals:
            continue
        if p == RDF_TYPE and o != NAMED_INDIVIDUAL:
            types[s].append(o)
        elif p == RDFS_LABEL:
            labels.setdefault(s, str(o))
        elif p == CRM + 'P3_has_note':
            notes[s].append(str(o))
        elif isinstance(o, str) and not isinstance(o, Lit) and o in individuals:
            objprops.append((s, p, o))

    inv_re = re.compile(r'^P\d+i_')
    fwd_for_inv = {}   # Inverse-Property -> Vorwaerts-Property (aus den Daten ableitbar)
    for s, p, o in objprops:
        if p.startswith(CRM) and inv_re.match(local(p)):
            fwd_for_inv[p] = None
    # Zuordnung ueber die Nummer: P70i_... <-> P70_...
    fwd_by_num = {}
    for s, p, o in objprops:
        if p.startswith(CRM) and not inv_re.match(local(p)):
            fwd_by_num[re.match(r'^P\d+', local(p)).group(0)] = p

    out = []
    out.append('// Erzeugt mit ttl_to_cypher.py aus %s - nicht von Hand aendern.' % src.split('/')[-1])
    out.append('// Regeln: siehe Kopf des Skripts. Idempotent (MERGE auf :Resource.uri).')
    out.append('CREATE CONSTRAINT resource_uri IF NOT EXISTS FOR (n:Resource) REQUIRE n.uri IS UNIQUE;')
    out.append('')
    out.append('// ---- Knoten ----')
    for s in sorted(individuals):
        labs = sorted({local(t).replace('-', '_') for t in types[s]})
        props = ['n.id = ' + cy(local(s))]
        if s in labels:
            props.append('n.label = ' + cy(labels[s]))
        if notes[s]:
            props.append('n.notes = ' + cy_list(notes[s]))
        if 'E52_Time_Span' in labs and s in labels and labels[s].isdigit():
            props.append('n.year = %d' % int(labels[s]))
        out.append('MERGE (n:Resource {uri: %s}) SET n:%s, %s;' % (cy(s), ':'.join(labs), ', '.join(props)))

    out.append('')
    out.append('// ---- Kanten (nur Vorwaerts-Richtung) ----')
    stats = defaultdict(int)
    nedges = 0
    seen = set()
    for s, p, o in sorted(objprops):
        name = local(p)
        is_marie = p.startswith(MARIE)
        if not is_marie and (not p.startswith(CRM) or inv_re.match(name)):
            continue
        if (s, p, o) in seen:
            continue
        seen.add((s, p, o))
        reltype = name.upper().replace('-', '_')
        prov, ev = [], []
        ann = axioms.get((s, p, o))
        if ann is None and not is_marie:
            num = re.match(r'^P\d+', name).group(0)
            inv = [q for (_, q, _) in objprops if q.startswith(CRM) and inv_re.match(local(q)) and local(q).startswith(num + 'i_')]
            for q in set(inv):
                ann = axioms.get((o, q, s)) or ann
        if ann:
            prov, ev = ann['provenance'], ann['evidence']
        elif re.match(r'^P(98|100|4|7)_', name) and {'E67_Birth', 'E69_Death'} & {local(t) for t in types[s]}:
            prov = ['gnd']
        sets = []
        if prov:
            sets.append('r.provenance = ' + cy(str(prov[0])))
            stats[str(prov[0])] += 1
        if ev:
            sets.append('r.evidence = ' + cy_list([str(e) for e in ev]))
        stmt = 'MATCH (a:Resource {uri: %s}), (b:Resource {uri: %s}) MERGE (a)-[r:%s]->(b)' % (cy(s), cy(o), reltype)
        if sets:
            stmt += ' SET ' + ', '.join(sets)
        out.append(stmt + ';')
        nedges += 1

    open(dst, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('Knoten: %d | Kanten: %d | Kanten je provenance: %s' % (len(individuals), nedges, dict(stats)))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
