# 22. FeatherSpec als Ideengeber

[FeatherSpec von Gregor Biswanger](https://github.com/GregorBiswanger/featherspec) war ein Ideengeber: kleiner aktiver Kontext, persistenter Plan und nachvollziehbare Abnahme. Danke für die Inspiration. Dieses Projekt ist keine FeatherSpec-Implementierung und übernimmt nicht automatisch dessen Regeln oder Dateistruktur.

## Was aus dem Vergleich folgt

Dieses Buch behält vor allem die bewusste Freigabe zwischen Steps und reduziert doppelte Zustände. OpenCode dient als Harness. Für das Management umfangreicher Spezifikationen kann ein spezialisierter Ablauf sinnvoll sein, sofern sich der Zusatzaufwand in überprüfbaren Artefakten niederschlägt.

Die Zuordnung beschreibt Entscheidungen **dieses** Buchs. Sie behauptet nicht, dass die Begriffe im anderen Projekt dieselbe Architektur oder dieselbe Zustandsmaschine bezeichnen.

| Impuls aus der ursprünglichen Fassung | Heutige Ausgestaltung |
|---|---|
| Kleiner Active Context | Kurzer Einstieg mit gezielt nachgeladenem Bereich; kein zweites automatisch gepflegtes Dashboard. Siehe [Projektkontext](06-stabiler-projektkontext.md). |
| Persistenter Plan | Daten in versionierter Arbeitsakte bzw. optional im Ledger, nicht im Chat. Vor dem Schreiben menschliche Entscheidung; kein dauerhafter Freigabestatus. |
| Nachweis pro Step | Scope, tatsächlicher Diff, Prüfmethode, Ergebnis und offene Grenzen. Plan und Nachweis getrennt lesen. |
| Architektur-Fingerprint | Tatsächlich belegte Einstiegspunkte, technische Grenzen und Quellen knapp notieren. Bei Bedarf modular ergänzen; keine erfundene Architekturabsicht. |
| Evidenzstufen | `observed`, `decided`, `unknown`, `conflict` getrennt nennen. Der Plan darf unbekannte Gründe nicht zu Entscheidungen oder einen Konflikt zu Gewissheit umdeuten. |

Die entscheidende Trennung bleibt: **Step bearbeiten → verifizieren → belegten Zustand übernehmen → STOP → nächste Freigabe abwarten.** Die Historie zeigt, woher die Ideen stammen ([ursprüngliches Kapitel](https://github.com/MaikHo/OpenCodeBuch/blob/4350e6f370383551d1faf61fc902e8fcce98a698/Buch/22-featherspec.md)); sie belegt keine Kompatibilität, Integration oder Testausführung für FeatherSpec.

[Aiders Repository-Map-Dokumentation](https://aider.chat/docs/repomap.html) ist ein anderer Vergleichspunkt: Sein Repository-Map-Ansatz priorisiert für den aktuellen Kontext relevante Symbole. Das ist etwas anderes als dauerhafter Arbeitszustand. Für kleine lokale Modelle zuerst konkrete Pfade und kurze Leserollen verwenden; automatische Repository-Abbilder erst einführen, wenn ihnen ein beobachtbares Problem gegenübersteht.

Vergleichskriterium: Wer entscheidet über Änderungen, welche Belege sind unabhängig überprüfbar, und wie wird ohne Chat fortgesetzt? Feature-Anzahl allein sagt wenig.
