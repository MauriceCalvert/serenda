# grammars/violin_prelude

**The solo violin prelude's rules** — the FRAME its line is planned in and the PASSAGES that frame carries,
read by the `solo_line` Form's passage engine (`docs/Tier3_Design/violin_prelude.md` §11, V1). Built at V1
step 4 (the plan) and step 5 (the surface: the grain, the figures, the re-fits, the opening, the summit and the
last bar); since step 6 `data/genres/violin_prelude.yaml` names it (`plan_models:`), with the passage engine
(`line_engine:`), the bowed preludes' shared walk grammar (`walk_grammar: bowed_prelude`, PROVISIONAL for the
violin) and the unaccompanied violin
(`consort:`), whose instrument file is the only source of the frame's coordinates.

**Authored, not mined.** V1 carries no violin-mined number (§11.1): V2's passage tables are what re-measure
it. So unlike `data/grammars/bowed_prelude/`, whose every number is a verbatim copy of a mined leaf, every
decision here is an authored RECORD -- as in `data/grammars/cello_prelude/`, the cello's slice on the same engine
since the cello rewrite (`docs/Tier3_Design/cello_prelude_passage.md`) — a `value` with its provenance — and the loader
(`composition_model/solo_line_frame_records.py`) refuses the file unless each record either

- names **`witnesses` from two or more pieces** (a law n/n over its layer's population, or a pool option with
  two witnesses of its own, §6.3). Each witness names its movement first (`BWV nnnn/m`), and two passages of one
  movement are ONE witness (the piece count, `cello_prelude_passage.md` §7.0), or
- opens a **`door:`** — `sentence` (a listener sentence the operator adopted; `clause:` quotes the part it
  serves, verbatim), `provisional`, or `ruling` (a value the operator admitted by a ruling on admission
  itself: V2-A's section lengths and V2-B's generated figures, `violin_prelude.md` §13.10) — tagged **`ruled:`**
  with the ruling that admitted it,

and unless every ruling a record cites is quoted, with its date, in the file's own **`rulings:` header**.
A `min`, `max` or `band` key anywhere refuses the file: at tiny n a band lands in the empty middle of a
bimodal family (§4), so a quantity is a law, a pool option or a sentence, never a range. `weak: true` marks a
value that would flip if one member were added ([WEAK], §6.3).

## The files

| File | What it decides | Design section |
|---|---|---|
| `frame.yaml` | the POOLS a seed draws from (metre, the departure's timing by mode, the head's length — per metre, under the metre's label), the KEYS (one record per key region a section opens, by name: `home` and `departure`, their labels by mode — minor departs to III, Q13), the APEX offset, the DOMINANT coordinate (`lowest`, V1's), the SPAN the opening falls and the last bar rises through, the section LENGTHS, the ANCHORS, the PEDALS, the PEDAL HOLDS (`pedal_holds`, one walk-hold rule per pedal: `once`, V1's guard, on all three -- restated under goal-2026-09-25, value unchanged), and the SECTIONS in the Q11 order, each naming its arch span, region, pedal, and the passage or gesture it sounds, and STATING the timings it sounds in (`timing`), whether its falling fifths may become applied dominants (`applied`), its first bar's anchor (`anchor`, `none` where there is none) and its last bar's (`lands`, `none` on every violin row: restated under goal-2026-09-25, value unchanged) — omitting any refuses (L031) | §11.2, §11.16 |
| `passages.yaml` | the PLAN's half: where a pin passage's PIN goes (its degrees, the order candidates are tried in, and `near`, the T+12 a pin is measured against), the WALKER (one scale step per bar, down; the side tried first), what a passage bar must leave its free ranks — the OTHER rank on the far side of the pin (`far`), the FALL's complete voicing at a SPACING of 1 above its bass — and where the departure's free bass enters (`departure_bass: {near: 12, member: nearest}`); `other`, `fall`, `spacing` and `departure_bass` are mandatory. The SURFACE's half: the GRAIN every laid note lasts, each passage's FIGURE as an explicit per-beat cycle of ranks (a fall's; a pin passage's for an open and a stopped pin), the RE-FITS of the other rank and of a fall, the opening's figures by length (HEAD), the SUMMIT's run and resolution, and the last bar (FINAL); the figures, the heads and the summit's run per metre, under `'3/4'` | §11.3–§11.5, §11.16 |
| `_population.yaml` | the population each layer's rules are drawn from (Q1, layered: FORM from the seven bowed preludes, IDIOM from the six violin running-line movements, HARMONY from the walk grammar the genre names — V1 walks on the shared `bowed_prelude`, PROVISIONAL) and the catalogue the piece-free valve refuses in a `value`. The instrument is not restated here: it is the one the genre's consort binds (A007) | §6.1, §11.7 |

Every musical decision of the plan lives in these files with its witnesses or its door (L029); the code
carries no pitch. The frame's coordinates are the instrument's (T and D are the lowest tonic and dominant at
or above its lowest open string), so the same rules place a frame on any instrument — the swap test
(`tests/solo_line_frame_swap_test.py`) moves the instrument a fifth down and every pitch moves with it.

**No file here may name a piece where the composer can read it.** `witnesses:`, `rulings:`, `clause:`,
`population:` and a prose `note:` are provenance — a generator draws from `value` and cannot read English —
and `tests/analysis/solo_line_rules_piece_free_test.py` refuses any number of `population.catalogue`
anywhere else.

## The doors, and what retires them

| Ruling | Door | Values | Retired by |
|---|---|---|---|
| Q2 | sentence | the summit in the dominant pedal's last bar; the pin order (open strings first); the walker; the fall's complete voicing; the grain (running semiquavers); the fall's re-fit (least motion); the summit's resolution to V inside its bar | the listener's own sentence — a ruling, not a measurement |
| Q4 | sentence | the head's length, one or two bars; the head's figures (a figure of our own) | — |
| Q13 | provisional | minor departs to III | V4 |
| goal-2026-09-25 | provisional | `pedal_holds`, V1's walk guard `once` on each pedal, restated as a record at the cello's C3 (`cello_prelude_passage.md` §12) with its value unchanged | the next violin design's walk refusals, which reuse the record (§11.16; V1.1, which planned them, was refused, `violin_prelude.md` §12) |
| Q15 | provisional | the three values its ruling quotes: the pin passage's length (5 bars), the arrival's length (2 bars), the summit's run of 7 steps; the two lengths are now also options of the V2-A pool | V2's passage tables (M0 measured them, §13.9) |
| V2-A | ruling | `pools.lengths` in `frame.yaml`: every statement (3-9), approach (3-4), pin (3, 5, 7: the lengths that place in every key) and arrival (2-5) length a draw may give, drawn after the middle | — |
| V2-B | ruling | `figure_rules` in `passages.yaml`: each passage section's figure generated by rule (`solo_line_figure_pool`) and drawn after the lengths; the fixed `figures` stay as the cycles a slice without figure rules sounds | — |
| goal-2026-09-23 | provisional | the records the build extended past Q15's three, under the operator's /goal delegation (*"make sensible decisions yourself"*; decision (D-c), `violin_prelude.md` §11.15): a pin passage's opening on I (`anchors.pin_opening`), its pin's degrees and nearness (`pin.degrees`, `pin.near`), the other rank and its re-fit (`other`, `refit.other`); and, restated as records at the cello rewrite's commit 5 with V1's values unchanged (§11.16), the dominant coordinate (`dominant`), the fall's `spacing`, where the departure's free bass enters (`departure_bass`, V1's `pin.near` entry), and `lengths.departure`, whose two witnesses are one piece. The operator's release of the four V1 pieces (2026-09-24) is his ear on their sound, not a ratification of these records | V2's passage tables |
