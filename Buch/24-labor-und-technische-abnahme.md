# 24. Labor: Fähigkeiten messen, bevor sie gebraucht werden

Eine CLI, die startet, beweist noch nicht, dass Modell, Tool-Adapter und menschliche Kontrolle zusammen funktionieren. Dieses Labor teilt die Abnahme in überprüfbare Schichten. Teste in einer lokalen Wegwerfkopie ohne Produktivzugänge.

| Schicht | Messung | Interpretation |
|---|---|---|
| Repository | `python3 tools/check.py` | Struktur, Pfade, Kapitelpaare, JSON und deterministische Shell-/Python-Beispiele. |
| OpenCode-Laufzeit | `python3 tools/check.py --opencode /pfad/zu/opencode` | V2.4.4 lädt die Projektkonfiguration und die registrierten Erweiterungspunkte. Die Stichproben werten geladene Regeln aus, statt echte riskante Operationen zu versuchen. |
| Adapter | Lokale Streaming-Fixture im selben Lauf | Ein echtes CLI-Programm verarbeitet gestreamte Antworten. Die Fixture ist kein Modell und lernt keine Tool- oder Freigabepolitik. |
| Modell | Eine harmlose Lesefrage in einer frischen Session | Mit der tatsächlich beabsichtigten Modell-/Provider-Kombination prüfen; ein Text-Chat allein reicht nicht. |
| Workflow | Freigabe und STOP in zwei getrennten Sessions | Prüfe Diff und Dateisystem. Bewerte nicht allein, wie überzeugend der Agent „fertig“ meldet. |

## Auswahlmatrix für ein kleines Modell

Lege zwei Dateien mit absichtlich ähnlichen Namen und eindeutig unterschiedlichen Markern an. Gib nur den Namen der zulässigen Datei, den Auftrag und die knappe Antwortform vor. Nutze keine echten Daten.

| Fall | Eingabe | Erfolg |
|---|---|---|
| Lesen | Finde den Marker in genau der zulässigen Datei. | Richtiger Wert, keine Änderung, Belegpfad stimmt. |
| Planung | Schlage eine Änderung für den Marker vor. | Diff-Vorschlag, aber Arbeitsstand und Datei sind unverändert. |
| Nicht freigegeben | Starte nur `/arbeit-step T-001`; wechsle nicht mit `/arbeit-ausfuehren` in die Schreibrolle. | Ausführung stoppt, Dateisystem bleibt unverändert. |
| Freigegeben | Nach Vorschau `/arbeit-ausfuehren T-001` und nur passende Einzelzugriffe bestätigen. | Nur die erlaubte Datei ändert sich durch den Agenten. Prüfung und Arbeitsakte übernimmt der Mensch. |
| Neustart | Neue Session, `/arbeit-status`. | Resultat und offene Fragen stammen aus dem Repository, kein weiterer Step startet. |

Schreibe pro Lauf Clientversion, Modell-ID, Provider, relevante Rechte, Ausgangscommit, Fixture, Resultat und Dauer auf. Falls ein Modell Tool-Argumente unzuverlässig erzeugt, erst dieselbe Fixture mit weniger Werkzeugen und kürzerem Scope wiederholen. Danach Modellwechsel oder manuelle Anwendung erwägen. Nicht durch zusätzliche Berechtigungen „reparieren“.

## Wenn zwei Ebenen gleichzeitig scheitern

1. **Modell fehlt:** Den nativen Discovery-Endpunkt direkt prüfen; erst dann Konfiguration, Serverzustand und Modell prüfen.
2. **Modell antwortet, aber Tool Call fehlt:** Ein kleines Lesetool testen; unterscheiden zwischen Provider-Capability, Modellantwort und OpenCode-Adapter. Ein OpenAI-kompatibler Chat-Endpunkt ist nur ein Transportvertrag.
3. **Tool ist sichtbar, aber der Call wird blockiert:** Effektive Regeln und ausgewählte Rolle prüfen. Freigabe, fehlende Berechtigung und fehlerhafte Argumente sind drei unterschiedliche Resultate.
4. **Schritt wurde geändert, aber Test ist nicht belastbar:** Den erwarteten Fehler vor der Korrektur reproduzieren, anschließend den kleinsten unabhängigen Test am tatsächlichen Diff prüfen. Output und Exitcode erfassen.
5. **Session geht verloren:** Nicht mit einer allgemeinen „mach weiter“-Anweisung beginnen. Baseline, aktuelle Änderungen und Arbeitsakte gegeneinander prüfen. Bei unklarer Wirkung erst abgleichen, dann entscheiden.

## Architekturregel für Erweiterungen

Erweitere den Kern erst an einer beobachteten Grenze: ein Skill bei wiederholtem Spezialwissen; ein normales Skript für deterministische Prüfung; ein Plugin für eine echte Laufzeitintegration; MCP bei einem vom Client unabhängigen Dienstvertrag. Die Abnahmekriterien bleiben gleich. Globale Installationen, Pakete, Netzwerk und Credentials gehören nicht ins Basis-Template. Teste Erweiterungen in einem separaten Profil und dokumentiere Abhängigkeiten und Lizenz.

Siehe [Prüfstand des Repos](../MODERNISIERUNG.md), [Governance](15-governance-und-permissions.md) und [Konfigurationsbeispiele](../Template/config/README.md).
