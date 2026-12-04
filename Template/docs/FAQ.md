# FAQ

**Muss ich für einen Tippfehler eine große Spec schreiben?** Nein. Ein Ziel, ein erlaubter Pfad und ein überprüfbares Ergebnis reichen. Freigabe und STOP bleiben.

**Ist ein Slash-Command die Freigabe?** Nein. Der benannte Schritt wird zusammen mit Scope und Prüfung angezeigt; die Freigabe erfolgt danach in der aktuellen Session.

**Kann ich das mit kleinen lokalen Modellen verwenden?** Ja, als Vorgehensweise. Ob Tool Calls zuverlässig sind, hängt von Modell, Runtime und Adapter ab; teste sie bewusst oder arbeite mit Vorschlägen und führ die Aktionen selbst aus.

**Verliere ich nach `/compact` den Projektzustand?** Nein, wenn er tatsächlich in den Arbeitsdateien steht. Compaction ist kein Garant für die Vollständigkeit des Chats. Siehe [Neustart](CONTEXT-RESET.md).

**Wo sind die vielen alten Commands und Agenten?** In der Git-Historie. Ihre Kernfunktionen finden sich in vier Einstiegen und zwei Skills. Siehe [Migration](MODERNISIERUNG.md).

**Sind Git, MCP oder Plugins automatisch aktiviert?** Der Kern automatisiert keinen Git-Push und bringt keine MCP- oder Plugin-Konfiguration mit. Äußere Konfigurationsschichten können Fähigkeiten hinzufügen. Siehe [Permissions](PermissionTools.md).
