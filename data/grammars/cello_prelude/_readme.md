# grammars/cello_prelude

**The solo cello prelude's rules** — the FRAME its line is planned in and the PASSAGES that frame carries, read by
the `solo_line` Form's passage engine, the violin's (`docs/Tier3_Design/cello_prelude_passage.md` §7, C1; §11,
C2's middle).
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
| `frame.yaml` | the POOLS a seed draws from, in the order drawn (metre 3/4 or 4/4; the departure's timing by mode; the head's length per metre, one or two bars in 3/4 and one in 4/4; and, APPENDED after the head, the MIDDLE per mode: `[M3, M4]` or `[M3]`, how many keys the middle visits after the pin), the KEYS (one record per key region a section opens, by name: `home`; `departure`, V / III — minor departs to III; `second`, vi / iv; `third`, IV / ♭VI), the APEX offset, the DOMINANT coordinate (`above_tonic`: T+7 in every key), the SPAN, the section LENGTHS (V1's, but the departure's two bars and the later keys' two, both witnessed), the ANCHORS (`confirmed`, I, the tonic a middle key lands on, among them), the PEDALS, the PEDAL HOLDS (one walk-hold rule per pedal, `pedal_holds`: over the statement's tonic pedal no hold of the tonic enters a guarded fall bar, `never_on_root`; over the dominant and in the close no hold at all, `never`; witnessed W1, W2, C3 §12), and the SECTIONS in the violin's Q11 order with C2's M3 and M4 after the pin, each stating the timings it sounds in, whether it may carry applied dominants (none does: a key's own V -> I is never coloured), its first bar's anchor (the statement's is the tonic; each middle key's its own V; `none` where there is none) and its last bar's (`lands`: M1, M3 and M4 land on their key's tonic, `confirmed`; `none` elsewhere) | §7.2, §11 |
| `passages.yaml` | the PLAN's half: the PIN (its degrees, the order candidates are tried in — an open string first — and `near`, T+19), the WALKER (down a step a bar, below first), the OTHER rank (`distinct`: never the pin's or the walker's pitch class), the FALL's voicing at a SPACING of 7 above its bass (`six_five`: every member once, but where the free bass ENTERS on its dominant's third a V⁶₅ -- root, fifth and minor seventh, the leading tone never doubled; C2 S5a, §5.4 G12), and where the departure's free bass enters (`departure_bass: {near: 7, member: third}`, on its applied dominant's third). The SURFACE's half: the GRAIN, each passage's FIGURE per metre (the 4/4 fall on the half-bar clock, its bass on beats 1 and 3), the RE-FITS (the fall's `least_motion_fresh_entry`, C3 §12: least motion on every bar, but a passage's first bar enters on the voicing nearest the close one whose three upper strands no earlier fall bar sounded, over any bass; over the home dominant the close voicing), the opening's figures (HEAD), the SUMMIT's run (7 steps in 3/4, 11 in 4/4) and resolution, and the last bar (FINAL) | §7.3–§7.5 |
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
| goal-2026-09-24 | provisional | V1's values as the crude first piece's scale: the pin and arrival lengths (C2 replaced the departure's by a witnessed record), the pin passage's opening on I, the pin's degrees, the other rank and its re-fit, the pin cycles (the stopped 3/4 cycle has one witness of its form; the 4/4 cycle and the one-beat PEDAL none of theirs), the 3/4 summit run | C2's stages (§6.1), each replacing a door by a witnessed record |
| goal-2026-09-24 | sentence | the fall's complete voicing (its V⁶₅ at a free bass's entry is witnessed, C2 S5a) and its least-motion re-fit (*"re-voiced bar by bar"*; C3's fresh entry is witnessed, W6, the door keeping least motion on every later bar), C3's `pedal_holds` (witnessed W1, W2; the door, *"while the harmony changes under it"*, covers the refusal derived from them), the grain, the 4/4 summit run, the summit's resolution | the listener's own sentence (§4.2) |
| goal-2026-09-25 | provisional | C2's two one-piece values: the minor third middle key ♭VI (1008/1 26–27, a passing tonicisation) and the minor middle's `[M3]` option (no minor middle visits exactly two keys; the major class carried to minor so the minor middle is not one plan in every seed) | a second witness, or the operator striking them (§11) |
