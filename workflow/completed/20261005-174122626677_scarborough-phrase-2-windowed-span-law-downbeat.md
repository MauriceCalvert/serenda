## 2026-10-05 (17:41) — Scarborough phrase 2; windowed span law + downbeat skeletons for long imports; parallel importer

Scarborough Fair, second phrase, and long imported subjects (branch s/scarborough-phrase2, uncommitted).

- `_sources/scarborough4.note/.mid`: phrase 2 ("Parsley, sage, rosemary and thyme") added from the abcnotation.com
  Dupont Music Circle transcription (E dorian, transposed to D); phrase sources `scarborough_p1`/`_p2` (4 bars each;
  p2's beat-1 rest filled by D4, an import attacks on the downbeat).
- Importer on 16 workers: skeletons and CS2 rows run on `subject_dcp_in_order.in_order` (`--workers`, default the
  hardwired 16), gathered in index order (serial result). Phrase-1 import 22 min -> 3.5 min.
- Windowed countersubject span law for subjects longer than Bach's longest mined class (4 bars):
  `counterpoint/span_windows.py`; one window (the old draw, byte-identical) up to 4 bars. Verified C/1000 invention
  .note byte-identical before/after.
- Long imports' skeletons must hold each slot's onset note (operator ruling 2026-10-05, long subjects only): 8-bar
  Scarborough 1,252 -> 9 skeletons; `import_scarborough8_00` written (line frame, 1 certified row).
- Found: CS2 layering yields 0 candidate triples for both 3/4 4-bar phrases (serial too; not the pool). Not chased.
- Wall: the invention's development key areas (~10 bars) cannot seat an 8-bar subject's exchange panel (needs 20);
  design session prompt `serenda-wt/_prompts/design_long_subject_invention_form.md`.
- Delivered: `d:\downloads\serenda\scarborough8\scarborough_8bar_s_cs.flac` (joined 2-voice S+CS of both phrases).
