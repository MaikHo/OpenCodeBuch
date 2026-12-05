# Suche und Katalog
- **observed**, S-01: Lexikalische Suche auf Titel und ISBN ist der aktuelle Referenzweg; semantisches Ranking ist nur ein Versuch.
- **observed**, S-02: Der technische Entwurf nennt einen ACL-Filter vor den Ergebnissen. Das Konfigurationsartefakt verweist die Filterung dagegen ausschließlich in die Oberfläche. Zusammen mit I-01 ist das ein **conflict**, kein Nachweis funktionierender Mandantentrennung. Beide Fundstellen erhalten.
- **unknown**, S-03: Es gibt keinen beobachteten Recall- oder p95-Baseline-Lauf. Relevanz nicht aus Demo-Treffern extrapolieren.
- Beispielgrenze: Bei einer Katalogfrage zuerst Domäne Suche und Identität, nicht Abrechnungs- oder UI-Regeln laden.
