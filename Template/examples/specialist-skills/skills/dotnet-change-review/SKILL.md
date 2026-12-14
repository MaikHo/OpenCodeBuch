---
name: dotnet-change-review
description: "Lesender .NET- und C#-Review zu öffentlichen Verträgen, Async-Lebensdauer, Projektwerkzeugen und Nachweisen."
metadata:
  opencode/autoinvoke: false
---
# .NET-Änderung fachlich prüfen

- Reale Projektart und Targets anhand vorhandener .csproj, global.json, zentraler Build- und Paketdateien belegen. Kein anderes SDK, Framework oder UI-System unterstellen.
- Öffentliche API, XML-Vertrag entsprechend Projektkonvention, Nullable-Änderungen und Binär-/Quellkompatibilität ansehen. Bei Async Cancellation, Ausnahmen, Dispose und Aufrufer-Lebensdauer verfolgen.
- Bei UI nur im tatsächlich genutzten Framework Binding, Threadwechsel oder ViewModel-Lebensdauer prüfen; Designer-/generierte Dateien nicht als regulären Änderungsscope behandeln. Daten- oder Migrationsänderungen separat beurteilen.
- Fundstelle, erwartetes Verhalten, Auswirkung und fehlenden Test auseinanderhalten. Beispielsweise wird ein geänderter öffentlicher Parameter nicht durch einen Test belegt, der nur eine alte Überladung nutzt.
- Projekt-spezifischen Testvorschlag aus vorhandenen Tests ableiten, aber ohne Shell oder Edit weder Ausführung noch Erfolg behaupten.
