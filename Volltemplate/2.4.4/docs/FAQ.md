# Häufige Fragen

**Muss ich für einen Tippfehler eine umfangreiche Spezifikation schreiben?** Nein. Ein Ziel, ein erlaubter Pfad und ein überprüfbares Ergebnis reichen. Freigabe und STOP bleiben.

**Was gibt den Schritt frei?** `/arbeit-step <ID>` ist nur die lesende Vorschau. Erst der bewusst eingegebene `/arbeit-ausfuehren <ID>` nach passender Vorschau ist die fachliche Freigabe in dieser Sitzung. Werkzeuganfragen danach einzeln und nur für passende Pfade bestätigen.

**Kann ich das mit kleinen lokalen Modellen verwenden?** Ja, als Vorgehensweise. Ob Werkzeugaufrufe zuverlässig sind, hängt von Modell, Laufzeit und Adapter ab. Prüfe sie gezielt oder arbeite mit Vorschlägen und führe die Aktionen selbst aus.

**Verliere ich nach `/compact` den Projektzustand?** Nein, wenn er tatsächlich in den Arbeitsdateien steht. Die Kontextkompression ist keine Garantie für einen vollständigen Gesprächsverlauf. Siehe [Neustart](CONTEXT-RESET.md).

**Wo sind die vielen alten Slash-Befehle und Agenten?** In der Git-Historie. Ihre Kernfunktionen finden sich in den neu zugeordneten Einstiegen und Skills. Siehe [Migration](MODERNISIERUNG.md).

**Sind Git, MCP oder Plugins automatisch aktiviert?** Das Volltemplate startet keine Git-Integration und konfiguriert keinen MCP-Server. Das mitgelieferte SQLite-Projekt-Plugin liegt bereits im Discovery-Pfad; die zugehörigen Aufgabenwerkzeuge werden rollenabhängig angeboten. Äußere Konfigurationsschichten können das wirksame Angebot ändern. Siehe [Berechtigungen](PermissionTools.md).
