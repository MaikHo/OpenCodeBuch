# 8. Kleine Schritte: Spec → Plan → Step

Eine **Spec** erklärt, was nachher beobachtbar anders ist und was unverändert bleibt. Der **Plan** schlägt vor, wie dieses Ziel erreicht und geprüft wird. Ein **Step** hat einen begrenzten Scope und ein konkretes Prüfkriterium. „Architektur aufräumen, Datenzugriff modernisieren und UI verbessern“ ist kein Step, sondern mehrere Entscheidungen ohne gemeinsame Abnahme.

## Kleine Änderung, großer Unterschied

Bei einem klaren kleinen Fix können Ziel, Nicht-Ziele, erlaubte Pfade und ein einziger Step in `.project/work.md` reichen. Kein Extra-Dokument und keine automatische Kette. Trotzdem wird dieser eine Step erst lesend geprüft und vom Menschen in derselben Session freigegeben.

Bei größerer Arbeit bleiben **zwei getrennte fachliche Entscheidungen** erhalten:

1. **Spec annehmen:** Problem, beobachtbares Ziel, ausdrücklich unveränderte Eigenschaften und Akzeptanz bestätigen. Der Mensch hält die akzeptierte Spec in der Arbeitsakte fest. Das ist noch keine Zustimmung zu Architektur, Code oder nachfolgenden Schritten.
2. **Plan annehmen:** Gegen die akzeptierte Spec eine Reihe begrenzter Steps mit IDs, Pfaden, Abhängigkeiten und jeweils einem Prüfkriterium entscheiden. Der Mensch übernimmt den akzeptierten Plan. Auch ein angenommener Plan ist noch keine Umsetzungsfreigabe. `/arbeit-plan` liefert nur einen Entwurf; eine separate Zustimmung ist eine Arbeitsvereinbarung, keine automatisch erzwungene Bestätigungsmaske.

Wenn sich Ziel oder Nicht-Ziele ändern, zur Spec zurückgehen. Wenn sich nur der vorgeschlagene Weg ändert, den Plan neu entscheiden. Freigabe erteilt der Mensch anschließend für genau einen zuvor geprüften Step.

## Durchgespieltes Mini-Fixture: Leerzeile im Import

**Spec:** Leere Datensätze werden gewarnt und übersprungen; Reihenfolge gültiger Datensätze bleibt erhalten. Keine Änderung an öffentlicher Schnittstelle oder Datenbank.

**Plan:** T-001 legt einen Regressionstest an und reproduziert den vereinbarten Fehler auf der Baseline. T-002 ergänzt die Guard-Klausel, sobald der Fehler belegt ist. T-003 ist ein möglicher separater Hinweis für Nutzer, falls die Produktentscheidung das verlangt. Der Test für T-001 ist nicht „bestanden“, weil ein Fehler erscheint: Die absichtlich negative Probe ist dann aussagekräftig, wenn sie **genau** das vereinbarte Fehlverhalten reproduziert.

In einem leeren Testordner diese zwei Dateien anlegen:

```python
# importer.py — baseline
def import_rows(rows, warn):
    return [row.strip() for row in rows]
```

```python
# test_importer.py
import unittest

from importer import import_rows


class ImportRowsTest(unittest.TestCase):
    def test_skip_blank_and_preserve_order(self):
        warnings = []
        actual = import_rows([" alpha ", "  ", " beta "], warnings.append)
        self.assertEqual((actual, len(warnings)), (["alpha", "beta"], 1))
```

Vor T-002 als Mensch `python3 -m unittest -v` laufen lassen. Beim geprüften Durchlauf wurde `["alpha", "", "beta"]` ohne Warnung geliefert; der Test schlug erwartungsgemäß fehl (Exit 1). Den Befund als reproduzierte Regression für T-001 eintragen, nicht als bestandenen Importer-Test. Die nächsten Einträge können so aussehen:

| Schritt-ID | Änderung und Umfang | Vorgesehene Prüfung | Status und Beleg direkt vor T-002 |
|---|---|---|---|
| T-001 | `test_importer.py`: Baseline-Fehler isolieren | Fehlverhalten für genau dieses Fixture sichtbar | `verified`: vereinbarter Negativnachweis, Exit 1; kein grüner Importer-Test |
| T-002 | Nur `importer.py`: Leerzeilen überspringen, Warnung ausgeben | `python3 -m unittest -v`: beide gültigen Werte in Reihenfolge, eine Warnung | `planned`; T-002-Prüfung nicht ausgeführt |

Die Spec, den Plan und diese zulässigen Pfade vorab in `.project/work.md` festhalten. In OpenCode soll **`/arbeit-step T-002`** den Step lesend aus der Akte vorschlagen. Erst wenn Pfade und Prüfkriterium stimmen, kann der Mensch in derselben Session **`/arbeit-ausfuehren T-002`** eingeben und eine passende Toolanfrage für `importer.py` einzeln freigeben. Erwartete funktionale Änderung:

```python
def import_rows(rows, warn):
    result = []
    for row in rows:
        value = row.strip()
        if not value:
            warn("empty record")
            continue
        result.append(value)
    return result
```

Den Diff kontrollieren und den Test erneut **als Mensch** ausführen. Beim manuellen Fixture-Durchlauf bestand danach ein Test (Exit 0). Diesen Befund auf dem tatsächlich geprüften Stand erfassen; falls du ihn nicht selbst ausgeführt hast, bleibt dein Status `not_run`. Der Umsetzungsagent hat keine Shell und schreibt diese Verifikation nicht in die Arbeitsakte. Danach **STOP**, auch wenn ein weiterer Step bereitsteht. [Abnahme und Grenzen des Beispiels](../maintainer/book-review-00-08.md): Python-Fixture tatsächlich ausgeführt, OpenCode-TUI-Sequenz in diesem Kapitel nicht ausgeführt.
