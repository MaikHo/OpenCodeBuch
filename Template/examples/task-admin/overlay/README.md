# Optionale Aufgabenpflege in OpenCode

Dieses Overlay trennt Auftragsarten für die [transaktionale Aufgabenakte](../README.md): `projekt-aufnahme-klaeren` für offene Fachfragen, `projekt-aufnahmeplanung` für klare neue Fachaufträge, `projekt-aufgabenpflege` für laufende Aufgaben und Status, `projekt-nachweispflege` für vorhandene Prüfnachweise und `projekt-aufgaben-fortsetzen` ausschließlich für den nächsten lesenden Vorschlag. Die Auswahl der Rolle legt fest, welche Operationen das Modell überhaupt aufrufen kann. Die Standardrolle im Template bleibt unverändert. Das Overlay ist kein Ersatz für die getrennte menschliche Freigabe und Abnahme.

## Bewusst aktivieren

Für ein vertrauenswürdiges lokales Zielprojekt mit der restriktiven Standardkonfiguration, getestet unter Linux mit **OpenCode v2.4.4** und vorhandenem `python3`:

1. Erst [Plugin](.opencode/plugins/aufgabenverwaltung/index.ts), [Aufgabenpflege](.opencode/agents/projekt-aufgabenpflege.md), [Nachweispflege](.opencode/agents/projekt-nachweispflege.md), [Aufnahmeplanung](.opencode/agents/projekt-aufnahmeplanung.md), [Klärungsrolle](.opencode/agents/projekt-aufnahme-klaeren.md), [Wiederaufnahme](.opencode/agents/projekt-aufgaben-fortsetzen.md) und [Python-Programm](../task_admin.py) prüfen. Wenn eine Ziel-Datei bereits existiert, nicht überschreiben, sondern bewusst entscheiden. Der Projektordner muss bereits `.project/` enthalten.
2. In das Zielprojekt übernehmen: die Agentendateien nach `.opencode/agents/`, das Plugin nach `.opencode/plugins/aufgabenverwaltung/index.ts` und das Python-Programm nach `.opencode/task-admin/task_admin.py`. Das Plugin wird aus seinem Ordner nativ entdeckt. Verwende keine symbolischen Links für die übernommenen Pfade oder die Akte.
3. Neue Sitzung im lokalen Zielprojekt starten und die passende Rolle **manuell** auswählen, nicht als Standard setzen. Prüfe das tatsächliche Werkzeugangebot. Die Aufgabenpflege sieht nur `aufgabenverwaltung`, `aufgabe_anlegen`, `aufgabe_status_setzen` und `aufgabe_naechste`. Die Aufnahmeplanung sieht je Phase nur `plan_stand`, `plan_aufgaben`, `plan_verbinden` oder `plan_folge`; die Nachweispflege zuerst `nachweis_stand`, dann `nachweis_melden`. Beide schließen nach erfolgreicher Aktion ohne Werkzeuge ab. Keine dieser Rollen bietet Shell, Edit, weitere Agenten oder Code Mode. Der Standardrolle bleiben die Overlay-Werkzeuge verborgen. Es gibt keinen Slash-Befehl, der fremde Texte über Host-Interpolation einspeist.
4. Zum Entfernen die bewusst übernommenen Plugin-/Agentendateien aus dem Discovery-Pfad nehmen. `.project/tasks.sqlite` enthält den fachlichen Stand und wird dabei weder gelöscht noch in eine zweite Akte gespiegelt. Diese SQLite-Akte nicht gleichzeitig mit dem optionalen JSON-Ledger oder `work.md` als Aufgabequelle verwenden.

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

```bash
python3 Template/examples/task-admin/test_native.py --opencode /pfad/zu/opencode
```

Der native Test verwendet OpenCode v2.4.4, die echte Python-/SQLite-Akte und ein deterministisches Modell-Mock auf Loopback. Er benutzt temporäre Dateien, kein Providerkonto und keine Produktionsdaten. Ein Modelltest mit tatsächlicher Aufgabeninterpretation ist davon getrennt.

**Getaggte Primärquellen:** [experimentelle Todo-Option](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/schema/src/config/flag.ts), [native Todo-Implementierung](https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/tool/plugin/todo.ts), [Server-Plugins und ausführende Rechteprüfung](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/build/plugins/server.mdx), [Plugin-Discovery](https://github.com/anomalyco/opencode/blob/v2.4.4/services/site/src/docs/content/build/plugins/index.mdx). Der native Todo-Eingang in diesem Stand kennt nur Inhalt und Status und ist standardmäßig ausgeschaltet; seine Implementierung liefert Tool-Evidenz, keine eigene versionierbare Projektakte mit Abhängigkeiten und menschlichen Prüfsummen-Freigaben. Skills und Slash-Befehle allein sind Arbeitsanweisungen, keine transaktionale Schreibschnittstelle.
