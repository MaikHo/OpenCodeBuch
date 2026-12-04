# 19. Verifikation und Step-Abschluss

**Prüfkriterium** ist der vorab geplante Test; **Evidenz** ist das beobachtete Ergebnis. Ein tatsächlich fehlgeschlagener Test ist eine wertvolle Information. Ein fehlender Test ist kein grüner Status.

Beispiel für einen erledigten Prüfversuch, **keine Behauptung über dieses Repository**:

```text
Step: T-002
Prüfkriterium: Ungültiger Datensatz wird gewarnt und übersprungen.
Ausgeführt: dotnet test tests/Importer.Tests/Importer.Tests.csproj
Umgebung: Linux, SDK laut global.json
Ergebnis: Exit 0; 14 Tests bestanden
Grenze: Kein Windows-UI-Test, keine Datenbankintegration
```

Wurde nicht ausgeführt, ausdrücklich `nicht ausgeführt` samt Grund angeben. Bei Teilprüfung differenzieren, etwa Linkprüfung bestanden, Modelllauf nicht ausgeführt. Status und Evidenz im selben Arbeitsstand aktualisieren. Falls ein Prüfkriterium fehlt, bleibt der Step offen oder seine eingeschränkte Abnahme wird ausdrücklich durch den Menschen entschieden. Danach STOP. Ein Agent kann fehlende Evidenz nicht durch einen optimistischen Status ersetzen.
