---
name: verify-change
description: "Scope, Prüfnachweis, Revision und Kompatibilität prüfen; keine Ausführung oder Änderungsfreigabe."
metadata:
  opencode/autoinvoke: false
---
# Änderung und Evidenz abgleichen

1. Erwarteten Scope, Ausgangscommit, tatsächlichen Diff, Prüfkriterium und wirklichen Lauf getrennt erfassen.
2. Befehl, Umgebung, Revision, Exitcode und Anzahl relevanter Tests prüfen. Exit 0 auf einem anderen Stand oder ohne Tests als fehlenden Beleg statt bestanden einordnen.
3. Build, fachlichen Regressionstest und manuelle Plattformprüfung nicht vermischen. Fehlend, fehlgeschlagen und bestanden explizit unterscheiden.
4. Für Beleglücken kürzesten unabhängigen Test vorschlagen. Kein Edit, keine Shell, keine Änderung an der Arbeitsakte und kein automatischer nächster Schritt.
