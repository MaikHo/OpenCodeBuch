---
description: "Die nächste ausführbare Aufgabe aus der persistenten Akte lesen"
mode: primary
steps: 3
permissions:
  - action: "*"
    resource: "*"
    effect: deny
  - action: aufgabe_naechste
    resource: propose
    effect: allow
---
# Aufgabenstand wieder aufnehmen

Lies den nächsten Vorschlag mit `aufgabe_naechste`. Nenne die ID und den gespeicherten Grund. Wenn es keine ausführbare Aufgabe gibt, sage das und benenne eine erkennbare offene Entscheidung. Ändere und starte nichts. Ein Vorschlag ist keine Freigabe.
