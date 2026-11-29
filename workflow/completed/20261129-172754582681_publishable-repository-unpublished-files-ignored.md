## 2026-11-29 (17:27) — Publishable repository: unpublished files ignored, README rewritten

The repository is made publishable as it is (operator 2026-11-29: ignore what is not published so a plain push works); README rewritten; prose_style in the repo.

Untracked and gitignored (files stay on disk): *.flac, serenda_message_catalog.csv, Microsoft/, data/counterpoint/**/*.pdf (186 engraved library scores, regenerable), corpus/sources/bach/*.mid (73 third-party Bach files; composed MIDI stays tracked), .claude/ and .agents/ (every dot folder: local tool configuration). The Calvert_Quintal_Phase_Transport.pdf joke is deleted. The corpus .db files stay ignored (canonical.db is 1.4 GB, over GitHub's 100 MB file limit).
workflow/tools/wt.py copies .claude/ and .agents/ (without settings.local.json) from the main checkout into every new worktree, because .claude/settings.json holds the guard that refuses edits in the main checkout and a gitignored folder is not checked out.
docs/prose_style.txt now lives in the repo and CLAUDE.md points to it (it named D:\projects\Brava\docs). CLAUDE.md, AGENTS.md and corpus/sources/bach/_readme.md say the Bach MIDI is local only.
README.md rewritten from the current repository: what it composes (29 genres), how to try it (setup.cmd, compose.py, tools.cmd), how it works (plan then execute, deterministic realisation, checker as a floor, the trace, metre-free subjects), the repository map, what is not here (corpus databases, audio, library PDFs, Bach source MIDI), status.
Still open: the 1 GB history (flacs under publishold/) decides between a one-time history cut and a fresh root before the first push; merging this deletes the untracked files from the main checkout unless they are copied aside first and restored after.
