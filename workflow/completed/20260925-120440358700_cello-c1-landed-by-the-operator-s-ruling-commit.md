## 2026-09-25 (12:04) — Cello C1 landed by the operator's ruling; commit 9, the survivor renames

The cello prelude on the passage engine (C1) is on master, landed by the operator's ruling "land it" after the
renders in d:/downloads/serenda/OURS_cello_v1/, over its unmet pre-registered rule (Bob 1 of 4 FIT, 30 of 31
credited, 0 COPIED) -- the violin V1 precedent. The rule's verdict is recorded, not relabelled
(cello_prelude_passage.md S7.16-S7.18).

Landing (S7.18):
- s/cello-v rebased clean onto master dd44bf99f (N-voice S2.2/S2.2b); no surviving module imports any of the 80
  deleted .py files.
- Violin screen, master export (common.constants asserted under the export) vs the rebased tip, six pieces
  --no-pdf --no-annotate --mechanical: 18/18 .note/.mid/.trace 0 bytes; each .brief differs only by commit 6's
  registered loss of `figure_hold_windows: 0`.
- Cello screen: commit 8's composed files had gone with the build session's scratchpad, so it is anchored on the
  pre-rebase tip ae517065a (20/20 files 0 bytes) AND on the delivered renders: humanisation is deterministic, and
  the rebased tip's four .mid re-humanised with S7.11's command equal the delivered .human.mid byte for byte (4/4).
- Gate at the rebased tip: set V at S5.5's counts, anti-copy 31, Bach through the checker 16 (RAN), the eight
  N-voice test files master's new commits touched -- 29 files, all passed.
- ff: merge-base --is-ancestor held; update-ref master dd44bf99f -> 458e237b8; maurice rebased --autostash (the
  operator's organ.yaml edit carried).

Commit 9, the survivor renames (S7.11): solo_line_plan -> solo_line_walk_grid, domain_figure -> domain_line_note,
solo_line_tiles -> solo_line_pitch; spans_line moved into solo_line_frame_trace with its own `_span_bars` (that
module's `_bars` writes "bar N"), solo_line_trace.py deleted; domain_model_parts keeps its name. Every live
reference follows (imports, the walk-inputs _CHAIN, docstrings, both _readme.md files, two prelude_voices.md rows --
one still said the Form renders through draw_weave). harmony_scale.scale_pcs' bare `% 12` -> `% PITCH_CLASSES` with
its L028 justification, the one lawcheck hit in the touched files (byte-inert). Screened against master 458e237b8:
violin 24/24 and cello 20/20 files 0 bytes, the four .human.mid identical to the delivered; the 29 gate files at the
same counts; pytest --collect-only 8,773 collected, no error. Two independent reviews (references incl. dynamic
imports and data; accuracy of every changed sentence): no missed reference, three false doc sentences corrected.

Next: C2 on "nothing pulls" from S7.17's diagnosis (section root paths), when the operator asks for it.
