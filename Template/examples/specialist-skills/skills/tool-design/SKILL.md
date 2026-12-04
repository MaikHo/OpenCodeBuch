---
name: tool-design
description: "Design a minimal deterministic repository helper with explicit input, output and safety boundaries."
metadata:
  opencode/autoinvoke: false
---
# Kleine Hilfswerkzeuge planen

1. Prüfe vorhandene native Repository-, Shell- oder OpenCode-Funktionen, bevor ein eigenes Werkzeug vorgeschlagen wird. Nur Wiederholbarkeit oder ein messbarer technischer Engpass rechtfertigen Zusatzcode.
2. Benenne Eingaben und Format, Normal- und Fehlerausgabe, Exitcodes, Ressourcengrenzen und Plattformannahmen. Beispiel: Eine lokale .csproj-Inventur liest wenige Projektdateien und gibt Frameworks aus; sie ändert weder Projektdateien noch stellt sie Pakete wieder her.
3. Entwirf synthetische Fixtures für fehlende/missgebildete Datei, leeres Ergebnis und lokal verifizierten Normalfall. Berücksichtige Lizenz und Abhängigkeiten. Keine Shell-Interpretation fremder Eingaben.
4. Ergebnis ist eine lesende Spezifikation und Prüfliste. Die Implementierung ist ein gesondert freizugebender Step; dieser Skill installiert oder führt nichts aus.
