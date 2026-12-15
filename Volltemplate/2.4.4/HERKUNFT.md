# Herkunft des Pakets

Grundlage: [OpenCodeBuch, Modernisierungsbranch, Commit `d0f299a286f42255d03e47e2f91ac0ef865dccc8`](https://github.com/MaikHo/OpenCodeBuch/tree/d0f299a286f42255d03e47e2f91ac0ef865dccc8/Template).

Die vollständige Vorlage liegt direkt im Projektordner. Die fünf Agentendateien und das Plugin aus `examples/task-admin/overlay/.opencode/` sind zusätzlich im aktiven `.opencode/`-Ordner installiert; die unveränderte Python-Engine liegt dort unter `task-admin/task_admin.py`. README und AGENTS.md wurden für dieses vormontierte Paket erläutert. Verweise aus der Vorlage auf außerhalb des ZIPs liegende Repo-Unterlagen wurden auf den exakten GitHub-Commit umgestellt. Der MIT-Lizenztext des Repositories liegt bei.

Kein OpenCode- oder Python-Binary, kein Modell, keine Zugangsdaten, keine angelegte Datenbank. Das ursprüngliche Prüf-ZIP ist die funktionale Referenz. Diese Fassung korrigiert nur die Begleitdokumentation. Agenten, Commands, Skills, Plugin, Engine, Konfiguration, Berechtigungen und Tests bleiben unverändert.
