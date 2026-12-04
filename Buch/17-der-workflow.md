# 17. Der Workflow als Ganzes

Der normale Ablauf ist: **lesen → planen → ausdrückliche Freigabe → ein Step → verifizieren → Zustand sichern → STOP**. `/arbeit-plan` liefert bei größerer Arbeit den Entwurf; der Mensch bestätigt Ziel und Scope und übernimmt beziehungsweise lässt den bestätigten Text kontrolliert in die Arbeitsakte übernehmen. Ein gespeicherter Plan ist keine Implementierungsfreigabe.

- **Kleiner Fix:** Kurzen Step, Scope und Prüfmethode in der Session vereinbaren; bei Bedarf den nachvollziehbaren Ausgang in der Arbeitsakte ergänzen.
- **Größere Arbeit:** Spec und Steps unter `.project/work.md` festhalten. Pro Session und Step neu genehmigen. Reviewer optional getrennt einsetzen.
- **Fortsetzung:** In einer neuen Session mit `/arbeit-status` beginnen, Pfade und tatsächlichen Git-Stand gegen die Akte prüfen. Einen alten Vorschlag neu bestätigen.
- **Blockade:** Unvollständige Tests, Konflikte oder Scope-Ausweitung kennzeichnen. Keine Autokette und keinen Abschluss erfinden.

Wenn eine Aufgabe nicht in ein kleines Ziel mit einem prüfbaren Ergebnis passt, ist Zerlegen sinnvoller als ein immer komplexerer Command.
