# Projektkontext: Notizen-Export

- Ziel: einzelne Markdown-Notiz als UTF-8-Text exportieren.
- Einstieg: `src/export.py`, Export-Funktion `export_note`.
- Verifikation: `python3 -m unittest tests.test_export`.
- Nicht-Ziele: Cloud-Sync, Markdown-Rendering, UI-Neugestaltung.
- **observed**: Export ist dateibasiert und benötigt keine Serververbindung.
- **unknown**: Ein erzwungener Zeilenabschluss ist nicht als Produktentscheidung belegt.

Aktive Arbeit steht ausschließlich in `work.json`. Dieses synthetische Profil braucht für den einzigen Fachbereich keine Modulzerlegung.
