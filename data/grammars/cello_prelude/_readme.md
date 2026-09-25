# grammars/cello_prelude

**The solo cello prelude's rules** — the FRAME its line is planned in and the PASSAGES that frame carries, read by
the `solo_line` Form's passage engine, the violin's (`docs/Tier3_Design/cello_prelude_passage.md` §7, C1).
`data/genres/cello_prelude.yaml` names it (`plan_models:`), with the passage engine (`line_engine:`), the bowed
preludes' shared walk grammar (`walk_grammar: bowed_prelude`) and the solo cello (`consort: cello_solo`), whose
instrument file is the only source of the frame's coordinates.

**Authored, not mined.** Nothing here is read off a cello-mined number at compose (§4.1), and composing never
reads `canonical.db` or a named Bach piece (R10). Every decision is a RECORD — a `value` with its provenance —
and the loader (`composition_model/solo_line_frame_records.py`) refuses the file unless each record either

- names **`witnesses` from two or more pieces** of its layer's population (`_population.yaml`). Each witness
  names its movement first (`BWV nnnn/m`), and two passages of one movement are ONE witness (§7.0), or
- opens a **`door:`** — `sentence` (a listener sentence the operator adopted; `clause:` quotes the part it
  serves, verbatim) or `provisional` — tagged **`ruled:`** with the ruling that admitted it,

and unless every ruling a record cites is quoted, with its date, in the file's own **`rulings:` header**. A
`min`, `max` or `band` key anywhere refuses the file, and `weak: true` marks a value one more member would flip.

## The files

| File | What it decides | Design section |
|---|---|---|
| `frame.yaml` | the POOLS a seed draws from (metre 3/4 or 4/4; the departure's timing by mode; the head's length per metre, one or two bars in 3/4 and one in 4/4), the KEYS (one record per key region a section opens, by name: `home` and `departure`, their labels by mode — minor departs to III), the APEX offset, the DOMINANT coordinate (`above_tonic`: T+7 in every key), the SPAN, the section LENGTHS (V1's), the ANCHORS, the PEDALS, and the SECTIONS in the violin's Q11 order, each stating the timings it sounds in, whether it may carry applied dominants, its first bar's anchor (the statement's is the tonic; `none` where there is none) and its last bar's (`lands`, `none` on every row: C1's value, restated under goal-2026-09-25) | §7.2 |
| `passages.yaml` | the PLAN's half: the PIN (its degrees, the order candidates are tried in — an open string first — and `near`, T+19), the WALKER (down a step a bar, below first), the OTHER rank (`distinct`: never the pin's or the walker's pitch class), the FALL's complete voicing at a SPACING of 7 above its bass, and where the departure's free bass enters (`departure_bass: {near: 7, member: third}`, on its applied dominant's third). The SURFACE's half: the GRAIN, each passage's FIGURE per metre (the 4/4 fall on the half-bar clock, its bass on beats 1 and 3), the RE-FITS, the opening's figures (HEAD), the SUMMIT's run (7 steps in 3/4, 11 in 4/4) and resolution, and the last bar (FINAL) | §7.3–§7.5 |
| `_population.yaml` | the population each layer's rules are drawn from (F3, layered: FORM from the seven bowed running preludes, IDIOM from the six cello preludes, HARMONY from the walk grammar the genre names) and the catalogue the piece-free valve refuses in a `value`. The instrument is not restated here: it is the one the genre's consort binds (A007) | §4.1, §5.2 |

Every musical decision of the plan lives in these files with its witnesses or its door (L029); the code carries
no pitch and names no instrument. The cello's differences from the violin are record VALUES the engine implements
generally (§5.4), so the same rules place a frame on any instrument — the swap test
(`tests/solo_line_frame_swap_test.py`) moves the instrument a fifth down and every pitch moves with it. The exact
numbers the engine is held to on these files are `tests/fixtures/passage/cello_prelude.yaml` (§7.12).

**No file here may name a piece where the composer can read it.** `witnesses:`, `rulings:`, `clause:`,
`population:` and a prose `note:` are provenance — a generator draws from `value` and cannot read English — and
`tests/analysis/solo_line_rules_piece_free_test.py` refuses any number of `population.catalogue` anywhere else.

## The doors, and what retires them

| Ruling | Door | Values | Retired by |
|---|---|---|---|
| Q2 (violin, 2026-09-23) | sentence | the summit in the dominant pedal's last bar | the listener's own sentence — a ruling, not a measurement |
| Q4 (violin, 2026-09-23; a FORM ruling on the shared F4) | sentence | the head's length (one or two bars) and figures (a figure of our own); the apex member strictly above T+24 | — |
| op-2026-09-18 | provisional | the 4/4 fall on the half-bar clock the ear approved, witnessed for its clock by 1007/1 alone | a second clock witness, or the ear on C1's 4/4 pieces (release item (i), §7.13) |
| op-2026-09-18-register | provisional | the fall's `spacing` of 7, from the ear's *"the tessitura leans heavily to the bottom"* | the register stage (the instrument-coordinate register, §6.1) |
| goal-2026-09-24 | provisional | V1's values as the crude first piece's scale: the departure, pin and arrival lengths, the pin passage's opening on I, the pin's degrees, the other rank and its re-fit, the pin cycles (the stopped 3/4 cycle has one witness of its form; the 4/4 cycle and the one-beat PEDAL none of theirs), the 3/4 summit run | C2's stages (§6.1), each replacing a door by a witnessed record |
| goal-2026-09-24 | sentence | the fall's complete voicing and its least-motion re-fit (*"re-voiced bar by bar"*), the grain, the 4/4 summit run, the summit's resolution | the listener's own sentence (§4.2) |
