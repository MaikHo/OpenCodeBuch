---
name: architecture-evidence
description: "Lesender Architekturabgleich: Codebelege, dokumentierte Entscheidungen und offene Konflikte trennen."
metadata:
  opencode/autoinvoke: false
---
# Architektur aus Belegen

1. Scope und betroffene Schnittstelle benennen. Nur die nötigen Projekt-, Modul- und Entscheidungsquellen lesen. Git-Basis und Stellen mit angeben.
2. Jede wesentliche Aussage als **observed** (belegter Ist-Stand), **decided** (dokumentierter Entscheid samt Geltung), **unknown** (unbelegt) oder **conflict** (konkret widersprechende Quellen) kennzeichnen.
3. ADR und beobachteten Code getrennt darstellen. Nebenwirkungen und noch zu klärende Zuständigkeit angeben. Beispielsweise bedeutet „ADR fordert Cache, Code fragt DB direkt“ nicht automatisch „die Entscheidung ist überholt“.
4. Eine kleine nächste Überprüfung vorschlagen. Keine Dateien oder Architektur ändern, keine Revisionsgeschichte erfinden, geschützte Daten aussparen.
