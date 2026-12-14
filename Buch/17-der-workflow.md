# 17. Der Workflow als Ganzes

Der normale Ablauf ist: **lesen → planen → ausdrückliche Freigabe → ein Step → verifizieren → Zustand sichern → STOP**. `/arbeit-plan` liefert bei größerer Arbeit den Entwurf; der Mensch bestätigt Ziel und Scope und übernimmt beziehungsweise lässt den bestätigten Text kontrolliert in die Arbeitsakte übernehmen. Ein gespeicherter Plan ist keine Implementierungsfreigabe.

- **Kleiner Fix:** Nur einen kurzen Step mit erlaubten Pfaden und Prüfmethode in der Arbeitsakte festhalten; kein eigener Planapparat nötig. Wer die Template-Umsetzungsrolle nutzt, verwendet auch für diesen Step Vorschau und Freigabe.
- **Größere Arbeit:** Spec und Steps unter `.project/work.md` festhalten. Pro Session und Step neu genehmigen. Reviewer optional getrennt einsetzen.
- **Fortsetzung:** In einer neuen Session mit `/arbeit-status` beginnen, Pfade und tatsächlichen Git-Stand gegen die Akte prüfen. Einen alten Vorschlag neu bestätigen.
- **Blockade:** Unvollständige Tests, Konflikte oder Scope-Ausweitung kennzeichnen. Keine Autokette und keinen Abschluss erfinden.

Wenn eine Aufgabe nicht in ein kleines Ziel mit einem prüfbaren Ergebnis passt, ist Zerlegen sinnvoller als ein immer komplexerer Command.

## Freigabe und Werkzeugzugriff im Ablauf

```mermaid
flowchart TD
    A["Lesen und genau einen Schritt anzeigen"] --> B{"Mensch stimmt diesem Schritt zu?"}
    B -->|Nein| X["Lesend bleiben und Vorschlag klären"]
    B -->|Ja| C["Mensch startet die Umsetzungsrolle bewusst"]
    C --> D{"Werkzeuganfrage passt und ist einzeln erlaubt?"}
    D -->|Nein| X
    D -->|Ja| E["Genau diesen Schritt bearbeiten"]
    E --> F{"Vereinbarte Prüfung belegt?"}
    F -->|Nein oder fehlgeschlagen| G["Offen lassen oder Blocker festhalten"]
    F -->|Ja| H["Ergebnis und Nachweis durch den Menschen festhalten"]
    G --> I["STOP: kein automatischer Folgeschritt"]
    H --> I
```

Die Einwilligung in den Schritt und die native Werkzeugfreigabe sind getrennte Entscheidungen. Die Tabelle darunter beschreibt denselben Ablauf auch ohne Grafik.

## Wiederanlauf in einer neuen Sitzung

```mermaid
sequenceDiagram
    participant M as Mensch
    participant L as Lesende Rolle
    participant G as Git
    participant A as Führende Arbeitsakte
    M->>L: Neue Sitzung mit Statusabfrage beginnen
    L->>G: Ist-Stand prüfen
    L->>A: Letzten Schritt und Prüfnachweis lesen
    L-->>M: Abweichungen und nächsten Vorschlag anzeigen
    alt Nachweis fehlt, Prüfung rot oder Wirkung unklar
        M->>M: Erst prüfen oder Blocker klären
    else Prüfnachweis und Scope passen
        M->>M: Genau einen nächsten Schritt neu entscheiden
    end
    Note over M,L: Kein automatischer Start
```

Kurzform: Mit `/arbeit-status` beginnen, Git und führende Arbeitsakte abgleichen, fehlenden Nachweis oder unklare Wirkung zuerst klären, danach genau einen Schritt neu entscheiden. Im Kernworkflow führt `.project/work.md`; beim optionalen SQLite-Ledger ist die Markdown-Akte nur eine Projektion.

## Die getrennten Zustände im Durchlauf

| Zustand | Führender Beleg | Nächster menschlicher Entscheid |
|---|---|---|
| Entwurf | Scope, Akzeptanz und geplante Prüfung in einem lesenden Vorschlag. | Plan übernehmen oder verändern. |
| Geplant | Ein akzeptierter Auftrag, stabil identifizierte Steps und erlaubte Pfade. | Konkreten Step lesend anzeigen, dann bewusst freigeben. |
| In Bearbeitung | Die Einzelanfrage zeigt die betroffenen Pfade; Git zeigt den tatsächlichen Diff. | Passenden Zugriff einmal erlauben oder ablehnen. |
| Fertig zur Prüfung | Diff und wirklicher Testlauf bzw. explizit fehlender Test. | Beleg manuell übernehmen, nachbessern oder offen lassen. |
| STOP | Beendete Interaktion; kein automatisch freigegebener Folgeschritt. | Lesende Rolle wählen oder neue Session öffnen. |

Wenn der Auftrag größer wird, nicht unter einer alten Bestätigung weiterarbeiten. Neue Anforderungen ändern den Plan. Bei mehreren Tasks zeigt das freiwillige Ledger nur ausgewählten Stand und nächste Möglichkeit; es erteilt keine Freigabe und startet keinen Job.

## Bedienung ohne versteckte Übergänge

Der frühere Workflow machte Start, Status und Abschluss über getrennte Commands sichtbar. Die Trennung bleibt wichtig, obwohl heute weniger Zustandsdateien synchronisiert werden: `/arbeit-step` **zeigt** genau einen gespeicherten Step mit seinen belegten Kriterien, `/arbeit-ausfuehren` **wählt** die Umsetzungsrolle erst nach menschlicher Entscheidung im vorgesehenen Ablauf, und `/arbeit-status` **liest** die aktuelle Akte. Die Akte bleibt einsehbar; kein Command gilt als Bestätigung des Folgeschritts. Die getrennte native Toolfrage ist in [Kapitel 15](15-governance-und-permissions.md) beschrieben; [Kapitel 20](20-vollstaendiger-arbeitsablauf.md) zeigt den vollständigen Durchlauf.
