## 2026-08-18 (13:52) — The DCP manifest is now renderable: realisable rows + frame header + render tool

Root cause of "why is rendering 10 prizes an hour of re-solving": the manifest recorded
degrees + durations but NOT pitch levels -- degrees wrap mod 7, so a row's contour was
unrecoverable and the only faithful render was a deterministic re-solve of its unit.
The operator killed the 8h full sweep mid-run, which made the gap concrete: a durable
record you cannot render is not durable.

Built (worktree s/dcp-render-entry):
- Manifest survivor blocks now carry the REALISABLE lines: subject/cs pitch_levels,
  alterations (only when chromatic), kopfmotiv_notes (the pinned head length); the
  header records the sweep frame {metre, bars, harmonic_rhythm}
  (subject_dcp_report/_survivor, threaded from run_search).
- The lean catalogue entry carries the same fields (subject_dcp_entry/_output) --
  pitch levels ARE primary material, exactly what "persist the primary material"
  always meant.
- counterpoint.pair_export._zones made public as subject_zones (the render path
  rebuilds zones with it).
- NEW src/subject_generator/subject_dcp_render.py: pair_from_survivor (row + frame ->
  GeneratedSubjectPair + brief; REFUSES a pre-fields row or a frameless manifest with
  the fix named -- never guesses a contour) and render_survivor (.mid + .note via the
  standard demo writer).
- NEW tools/dcp_render_entry.py: render any manifest rows in ~1 s each, no solver:
  dcp_render_entry.py <manifest> --prizes N [--ranked N] [--out DIR] [--tempo BPM].

End-to-end confirmed: a fresh 1-unit sweep's manifest carries the frame + fields; the
tool rendered prize00/01 + rank00 to .mid/.note instantly. 19 targeted tests green
(report/entry/render + counterpoint roundtrip); validate.py green.

Caveat, stated: the KILLED sweep's manifest predates the fields, so the tool refuses
it by design; its prizes are renderable only by deterministic unit reproduction, or by
re-running the sweep with this writer (after which every row renders forever).
