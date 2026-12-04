# Vorwort

Ich nutze KI gern beim Programmieren. Trotzdem möchte ich sehen, warum etwas geändert wird, was der Agent tatsächlich verändert hat und wann ich stoppen kann. Genau dafür ist dieser Workflow gedacht: **Die KI nimmt Arbeit ab, aber nicht die Kontrolle über die Arbeit.** Ich bevorzuge häufig lokale Modelle; Cloud-Anbieter bleiben eine Option, keine Voraussetzung.

## Was sich in der zweiten Ausgabe ändert

Die Beispiele zielen auf **OpenCode 2.4.4**. Das [Template](../Template/README.md) nutzt native Konfiguration, Rollen und Commands mit getrennten Zuständigkeiten. Spezifikation, Plan und Ergebnis gehören weiterhin ins Repository; die vielen früheren Dateien zum Synchronisieren des Arbeitsstands sind nicht mehr nötig. Die englische Fassung beschreibt dieselben Abläufe und Pfade. Prüflabore und optionale Erweiterungen sind keine versteckten Standardeinstellungen.

Wenn du ein bestehendes Repository pflegst, ist das Buch ein Weg vom gefundenen Problem zum kleinen, nachvollziehbaren Diff. Wenn du OpenCode neu kennenlernst, nimm ein Wegwerfprojekt. Entscheide dort separat, welches Modell hilfreich ist, welche Rechte du erlauben willst und welcher Test ein Ergebnis wirklich beweist.

Wer OpenCode zuerst ausprobieren will, beginnt mit [Kapitel 3](03-opencode-einrichten.md). Wer schon ein Projekt hat, beginnt mit [Kapitel 4](04-projekt-und-template-einrichten.md). Wer nur den vollständigen Ablauf sehen will, springt zu [Kapitel 20](20-vollstaendiger-arbeitsablauf.md).

**Leseregel:** Dokumentiertes Verhalten, Projektkonvention und tatsächlich ausgeführte Tests sind verschiedene Dinge. Modell- und installationsabhängige Funktionen zuerst klein prüfen.
