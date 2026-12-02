/* MARIE – Netzwerkdarstellung mit Cytoscape.js (gemeinsam für Übersicht und Netzwerkseite) */

/* Die beiden gewählten Personen stehen nebeneinander in der Mitte (erste links, zweite rechts),
   alle anderen im Kreis drumherum. */
function marieLayout(cy) {
  var a = cy.nodes('[rolle = "a"]')[0], b = cy.nodes('[rolle = "b"]')[0];
  var positionen = {};
  if (a) positionen[a.id()] = { x: -130, y: 0 };
  if (b) positionen[b.id()] = { x: 130, y: 0 };

  /* Seite festlegen: nur mit a verbunden = links, nur mit b = rechts,
     mit beiden = oben (z. B. die Zwischenperson eines Umwegs), mit keiner = auffüllen */
  var links = [], rechts = [], oben = [], frei = [];
  cy.nodes(".auswahl").absoluteComplement().nodes().forEach(function (n) {
    var zuA = a && n.edgesWith(a).length > 0;
    var zuB = b && n.edgesWith(b).length > 0;
    if (zuA && zuB) oben.push(n);
    else if (zuA) links.push(n);
    else if (zuB) rechts.push(n);
    else frei.push(n);
  });
  frei.forEach(function (n) { (links.length <= rechts.length ? links : rechts).push(n); });

  var radius = 300;
  function verteilen(knoten, von, bis) {
    knoten.forEach(function (n, i) {
      var winkel = von + (i + 0.5) * (bis - von) / knoten.length;
      positionen[n.id()] = { x: radius * Math.cos(winkel), y: radius * Math.sin(winkel) };
    });
  }
  verteilen(oben, -Math.PI * 0.62, -Math.PI * 0.38);
  verteilen(links, Math.PI * 0.62, Math.PI * 1.38);
  verteilen(rechts, -Math.PI * 0.38, Math.PI * 0.38);
  return positionen;
}

function marieNetz(container, elemente, optionen) {
  optionen = optionen || {};
  var cy = cytoscape({
    container: container,
    elements: elemente,
    layout: { name: "null" },
    minZoom: 0.3,
    maxZoom: optionen.maxZoom || 1.3,
    userZoomingEnabled: false,
    userPanningEnabled: false,
    boxSelectionEnabled: false,
    autoungrabify: !!optionen.fest,
    style: [
      { selector: "node", style: {
          "background-color": "#8e8e8e", "width": 10, "height": 10,
          "label": "data(label)", "font-family": "Montserrat, sans-serif", "font-size": optionen.schrift || 15,
          "color": "#6b6b6b", "text-valign": "bottom", "text-margin-y": 6,
          "text-background-color": "#ffffff", "text-background-opacity": 1, "text-background-padding": 4,
          "overlay-shape": "ellipse", "overlay-padding": 6 } },
      { selector: "node.auswahl", style: {
          "background-color": "#10059f", "width": 16, "height": 16,
          "color": "#ffffff", "text-background-color": "#10059f", "text-background-opacity": 1,
          "text-background-padding": 4, "text-valign": "top", "text-margin-y": -10 } },
      { selector: "edge", style: { "line-color": "#bdbdbd", "width": 1, "curve-style": "straight" } },
      { selector: "edge.auswahl", style: { "line-color": "#10059f", "width": 2 } }
    ]
  });
  var positionen = marieLayout(cy);
  cy.layout({
    name: "preset",
    positions: function (n) { return positionen[n.id()]; },
    fit: true,
    padding: optionen.padding || 50
  }).run();
  return cy;
}
