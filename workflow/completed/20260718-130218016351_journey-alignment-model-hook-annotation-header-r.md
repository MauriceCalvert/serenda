## 2026-07-18 (13:02) — Journey-alignment model hook + annotation-header removal (s/stretto)

Converted the development key-journey alignment from an inline block in
`ImitativeModel.build_sections` into an `align_journey` override on the model
(`src/composition_model/imitative.py`), matching the `base.align_journey` no-op
default. `formal_planner` now applies `model.align_journey(...)` once after
`plan_spine` and BEFORE both `build_sections` and the trace, so the aligned journey
is the single source of truth: the trace `L1 KeyJourney` line now shows the aligned
bars (invention: `C@1 Am@12 Dm@22 C@27`, no longer the stale proportional
`Am@14 Dm@21`).

Effect: the #0167-family KEY-STRADDLE errors (a note whose degree frame sits in the
next key's slot at a journey arrival -> `spelling.py` refusal / `unwarranted_chromatic`)
are cleared across the whole imitative family. invention C 42 and fughetta C 42
compose 0 errors; fugue C 42 and ricercar C 42 (2 pre-existing `unwarranted_chromatic`
each, the `scope: extended` 5-key tours) now also compose 0 errors -- the alignment
already covers the longer journeys.

Annotation: the plan-header DASHBOARD is removed (it duplicated the `.trace`);
`--annotate` is now default ON (`BooleanOptionalAction`, `--no-annotate` for clean
urtext). Fixed the stale `--annotate` help (it still named the removed
`<stem>.timeline.txt`). The standard LilyPond title block is untouched.

M008: the new alignment code pushed `entry_planner_sections.py` 67->91. Extracted
`align_journey_to_entries` into a new `src/planner/entry_planner_alignment.py`
(17 SLOC), re-exported via the `entry_planner` facade; sections back to 74. Filed
finding 0168 for the PRE-EXISTING M008 debt on `tools/compose.py` (83, delta 0 this
branch) and `tests/annotation_build_test.py` (83, restored from my +1) -- both were
already 83 on master; not worsened here.

Docs: `annotation.md` (header removed, `--annotate` default), `entry_planner.md`
(`align_journey_to_entries` spec), `key_planner.md` (arrivals are a proportional
centre, re-placed by the model hook). Memory `audition-presentation-rules` updated to
add the PDF to the delivered bundle (operator directive).

Gate: targeted tests green (formal_planner, imitative_seam_leap, episode_*, annotation_*,
brief_resolver, fugue_entry_overlap, sg_double_counterpoint, notation_*); lawcheck clean
on all changed files except the two pre-existing 0168 modules; `validate.py` OK (161).
Bob+Chaz all-clean (0 errors). Delivered the audition bundle (flac + mechanical mid +
trace + note + pdf) to `d:\downloads\invention_C_42\`. Awaiting commit approval.
