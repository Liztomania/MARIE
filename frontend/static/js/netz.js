/* MARIE – Netzwerkdarstellung mit Cytoscape.js (gemeinsam für Übersicht und Netzwerkseite) */
function marieNetz(container, elemente, optionen) {
  optionen = optionen || {};
  return cytoscape({
    container: container,
    elements: elemente,
    layout: { name: "circle", radius: optionen.radius, padding: optionen.padding || 80 },
    minZoom: 0.3,
    maxZoom: 1,
    userZoomingEnabled: false,
    userPanningEnabled: false,
    boxSelectionEnabled: false,
    autoungrabify: !!optionen.fest,
    style: [
      { selector: "node", style: {
          "background-color": "#8e8e8e", "width": 10, "height": 10,
          "label": "data(label)", "font-family": "Montserrat, sans-serif", "font-size": optionen.schrift || 13,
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
}
