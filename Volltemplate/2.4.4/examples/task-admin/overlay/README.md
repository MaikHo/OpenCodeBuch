# SQLite-Aufgabenpflege: Rollen und Rechte

Dieses Unterverzeichnis ist die **Referenzkopie** des integrierten Overlays. Im Volltemplate findet OpenCode bereits die aktiven fünf Rollen unter `.opencode/agents/` und das Projekt-Plugin unter `.opencode/plugins/aufgabenverwaltung/index.ts`. Die Engine liegt unter `.opencode/task-admin/task_admin.py`. Aus diesem Beispielverzeichnis nichts nachinstallieren. Für den Betrieb siehe die [Hauptanleitung](../README.md); die Standardrolle bleibt `projekt-plan`.

## Werkzeugangebot abgleichen

| Rolle | Was das Modell angeboten bekommt |
| --- | --- |
| `projekt-aufnahme-klaeren` | Keine Werkzeuge. |
| `projekt-aufnahmeplanung` | Nacheinander `plan_stand`, `plan_aufgaben`, `plan_verbinden`, `plan_folge`; nach Erfolg keine weiteren Werkzeuge in dieser Folge. |
| `projekt-aufgabenpflege` | `aufgabenverwaltung`, `aufgabe_anlegen`, `aufgabe_status_setzen`, `aufgabe_naechste`; abhängig vom Ablauf kann das Angebot eingeschränkt sein. |
| `projekt-nachweispflege` | Erst `nachweis_stand`, dann `nachweis_melden`; nach dem Eintrag keine weiteren Werkzeuge in dieser Folge. |
| `projekt-aufgaben-fortsetzen` | Nur `aufgabe_naechste`; nach dem Lesen kein weiterer Werkzeugeinsatz. |

Keine dieser Rollen bekommt im geprüften Stand Shell, Projekt-Edit, weitere Agenten oder Code Mode. `authorize`, `accept` und `revoke` sind separate menschliche CLI-Operationen. Es gibt keinen mitgelieferten SQLite-Slash-Befehl. Prüfe wirksame globale Regeln und Erweiterungen, bevor du das Plugin mit realen Daten nutzt.

## Was die Rollen tun können

**Fachliche Klärung vor der Aufnahme:** Ist eine Entscheidung erkennbar offen oder soll zunächst nichts gespeichert werden, verwende `projekt-aufnahme-klaeren`. Diese Rolle kann nur antworten, nicht einmal lesende Werkzeuge aufrufen. Wechsle bei einem ausreichend klaren Auftrag in `projekt-aufnahmeplanung`. In dieser Rolle soll das Modell nicht raten; ihre Schreibrechte garantieren aber nicht, dass ein kleines Modell jede Mehrdeutigkeit erkennt. Ein geplanter Task ist deshalb nie eine Freigabe.

**Frische Sitzung:** `projekt-aufgaben-fortsetzen` hat genau das Werkzeug `aufgabe_naechste`. Die Frage „Was ist jetzt die nächste ausführbare Aufgabe?“ liest die bestehende Akte ohne vorherigen Chatverlauf. Nach dem Leseergebnis stehen keine Werkzeuge mehr zur Verfügung. Beleghistorie, Status und Freigaben bleiben unverändert.

| Aktion | Folge | Grenze |
|---|---|---|
| `view`, `propose`, `aufgabe_naechste` | Stand und Revision lesen, nächsten sinnvollen Kandidaten ermitteln. | Ein Vorschlag startet nichts und ist keine Freigabe. |
| `plan_stand`, `plan_aufgaben`, `plan_verbinden`, `plan_folge` | Für neue Fachaufträge den Stand lesen, Tasks entwerfen, Abhängigkeiten und Tasks atomar speichern und den nächsten Task begründet vorschlagen. Stabile IDs vergibt der Adapter. | Der Entwurf existiert nur in der Sitzung. Nur geplante Aufgaben; keine Statusänderung, Nachweismeldung, Freigabe oder Abnahme. Ein Revisionskonflikt erfordert neues Lesen. |
| `intake`, `refine` | Tasks mit stabilen IDs aufnehmen, unfertige und noch nicht freigegebene Tasks präzisieren oder priorisieren. | Änderungen brauchen eine aktuelle Revision; der Speicher prüft IDs, Abhängigkeiten und Zustände. |
| `aufgabe_anlegen` | Genau eine neue Aufgabe erfassen. `revision`, `id`, `title`, `scope`, `check`, `priority` und `depends_on` stehen auf derselben Ebene; kein umschließendes `task`-Objekt. | Dieselben Validierungen, Task-Rechte und Revisionsgrenzen wie bei der Sammelaufnahme. |
| `aufgabe_status_setzen` | Status einer einzelnen Aufgabe anhand von Revision, ID, Status und Begründung pflegen. | Keine Freigabe oder Selbstabnahme. Nach Erfolg folgt in dieser Runde nur noch die werkzeuglose Bestätigung. Für weitere Statusänderungen einen neuen Auftrag geben. |
| `progress` | Einen belegten Fortschritt oder eine offene Frage erfassen. | Beginn setzt die separate menschliche Freigabe voraus. |
| `nachweis_stand`, `nachweis_melden` | In der Nachweisrolle einen Task lesen und darauf einen vorhandenen Beleg speichern. Task-ID und Revision stammen aus genau diesem gelesenen Stand. | Einmalig und nur in derselben Sitzung nutzbar. Keine Statusänderung, Archivierung, Abnahme oder Testausführung. |
| `archive` | Bereits menschlich abgenommene Aufgaben archivieren. | Behaupteter Testerfolg allein genügt nicht. Kein automatischer Folgeschritt. |

**Außer Reichweite:** `authorize`, `accept` und `revoke` sind keine Werkzeugoperationen. Der getrennte menschliche Weg ist in der [Hauptanleitung](../README.md) beschrieben. Das Plugin ruft ohne Shell immer denselben lokalen Python-Pfad und immer die administrative Betriebsart `admin` auf. Kein Modellparameter wählt Prozess, Skript, Arbeitsverzeichnis oder SQLite-Datei. Der SQLite-Pfad bleibt `.project/tasks.sqlite`. Bei einem abgelehnten alten Stand, Timeout oder einer unvollständigen Antwort erneut lesen, bevor über eine Wiederholung entschieden wird.

Der Nachweisstand liegt nur im Speicher des Plug-ins und verfällt nach fünf Minuten. Bei neuer Sitzung, Neustart, Verbrauch oder Konflikt muss die KI erneut lesen. Die lokale Akte prüft die ursprünglich gelesene Revision beim Schreiben; die Rolle kann nie ohne neuen Lesevorgang still auf eine inzwischen aktuelle Revision ausweichen.

## Vertrauensgrenze und Nachweis

Ein Projekt-Plugin ist **ausführbarer Server-Code**, keine Sandbox. Die OpenCode-Plugin-Laufzeit selbst und ihr lokaler Python-Kindprozess haben die OS-Rechte des Serverkontos. Nur geprüfte Projekte und Installationspfade verwenden, keine Geheimnisse in der Aufgabenakte speichern. Pfadprüfungen halten keinen Angreifer auf, der Dateien parallel direkt austauschen kann: Sie reduzieren versehentliche Fehlkonfiguration, sind aber keine Isolations- oder Parallelmanipulationsgarantie. Die Rollen- und native Berechtigungsprüfung regelt Modellaufrufe; das Programm erzwingt Transaktionen und die getrennten administrativen bzw. menschlichen Operationen. Die Technik entscheidet nicht, ob eine erlaubte administrative Änderung fachlich erwünscht ist.

Der frühere native Paketnachweis verwendete OpenCode 2.4.4 auf Linux, eine echte temporäre SQLite-Akte und einen Modell-Mock auf Loopback. Die unveränderte `test_native.py` benötigt Repository-Fixtures; sie ist aus dem Paket allein nicht ausführbar. [Testaufbauten und Grenzen](../../../PRUEFUNG.md).

**Getaggte Primärquellen:** [experimentelle Todo-Option](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/schema/src/config/flag.ts), [native Todo-Implementierung](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/tool/plugin/todo.ts), [Server-Plugins und ausführende Rechteprüfung](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/build/plugins/server.mdx), [Plugin-Discovery](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/build/plugins/index.mdx). Der native Todo-Eingang in diesem Stand kennt nur Inhalt und Status und ist standardmäßig ausgeschaltet; seine Implementierung liefert Tool-Evidenz, keine eigene versionierbare Projektakte mit Abhängigkeiten und menschlichen Prüfsummen-Freigaben. Skills und Slash-Befehle allein sind Arbeitsanweisungen, keine transaktionale Schreibschnittstelle.
