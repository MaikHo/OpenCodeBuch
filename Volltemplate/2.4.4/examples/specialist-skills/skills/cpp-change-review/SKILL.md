---
name: cpp-change-review
description: "Lesender C++-Review für Ownership, Lebensdauer, Toolchain und ABI-Belege."
metadata:
  opencode/autoinvoke: false
---
# C++-Änderung fachlich prüfen

- Leite Compiler, Standard, Presets und Paket-/Include-Konfiguration aus den tatsächlich vorhandenen CMake-, Meson- oder anderen Build-Dateien ab. Setze keines davon voraus.
- Verfolge Ownership und Lebensdauer an der API-Grenze. Prüfe, ob Referenzen oder Views die referenzierten Daten überleben können; bei Parallelität zusätzlich Zugriff und Abbruchpfad unterscheiden.
- Trenne API-/ABI-Folgen, beobachteten Fehler und nicht ausgeführte Compiler-/Sanitizer-Prüfung. Beispiel: Ein zurückgegebener View auf eine lokale Zeichenkette ist eine Lebensdauerfrage; die ABI-Frage beurteilst du getrennt an der exportierten Signatur.
- Zeige Fundstelle, erwartetes Verhalten und kürzesten unabhängig überprüfbaren Nachweis. Nicht ausführen, schreiben oder Toolchain upgraden.
