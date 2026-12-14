# Identität und Zugriff
- **decided**, I-01: Eine Architekturentscheidung verlangt Autorisierung am Suchdienst vor der Weitergabe von Treffern. Clientseitige Filterung ist kein Äquivalent.
- **observed**, I-02: Der Entwurf verwendet getrennte Lesekonten pro Mandant; das Verhalten ist nicht durch einen Test belegt.
- Testfrage: Für zwei synthetische Konten bei gleicher Anfrage die zulässigen Dokument-IDs vergleichen. Eine Zugriffsgrenze und Recall sind getrennte Abnahmen.
- Nicht mit Ticketstatus verwechseln: Ein freigegebener Architekturentscheid beweist weder Implementierung noch erfolgreiche Verifikation.
