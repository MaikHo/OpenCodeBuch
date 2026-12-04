# 8. Kleine Schritte: Spec → Plan → Step

Eine **Spec** erklärt, was nachher beobachtbar anders ist und was unverändert bleibt. Der **Plan** zerlegt das Ziel in überprüfbare Arbeit. Ein **Step** hat genau einen begrenzten Scope und eine konkrete Abnahme. Für größere Arbeiten stehen diese drei Ebenen in der Arbeitsakte; ein Planentwurf darf aus der lesenden Rolle kommen, aber er wird erst nach menschlicher Entscheidung Teil des dauerhaften Zustands.

### Beispiel: Importer

- **Spec:** Leere Datensätze werden gewarnt und übersprungen; Reihenfolge gültiger Datensätze bleibt erhalten. Keine Änderung an öffentlicher API oder Datenbank.
- **T-001:** Repräsentativen Testfall isolieren. Abnahme: erwartetes Fehlverhalten vor dem Fix reproduziert.
- **T-002:** Guard ergänzen. Abnahme: neuer Test und vorhandene Importer-Tests laufen grün.
- **T-003:** Benutzerhinweis aktualisieren, falls das Verhalten nach außen sichtbar ist.

Freigabe für T-002 ist weder eine Freigabe zum Anpassen der Tests an einen falschen Fix noch für T-003. Wenn die Abnahme neue Bibliotheken oder anderen Scope fordert, anhalten und Plan ändern lassen.
