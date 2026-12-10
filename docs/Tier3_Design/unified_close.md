# Unified close engine — the appended N-voice final for every genre

**Status: Stages 1–3 BUILT (Stage 3 built 2026-09-01 and landed on master @31c17bbf; corrected 2026-09-15, this read "in worktree `s/unified-close-stage3`", which no longer exists. The block-genre ear gate — the 16- vs 18/19-bar dance period — is DEFERRED to the dance unshelving, operator ruling 2026-09-15; see `workflow/todo.md`).**
Operator rulings this session:
the engine composes the body, then a *separate close engine* appends the final cadence;
this is **one mechanism for all genres** (not a weave special-case), the weave-native
`weave_cadence.cadence_notes` is **excised**, the shared close is **voice-count-general**
(2/3/4), and its material is a **real mined Bach final** at every voice count.

This supersedes the weaver design `weaver_design/weaver_algorithm.md` §4.6 (which foresaw a
bespoke weave clausula) and completes the dormant **S5.10** append seam already anticipated
in `formal_planner.py`, `plan_invariants.assert_declared_total_matches_spans`, and
`common/domain_form.py`.

## The two things that were wrong

1. **Two cadence systems.** Prelude/invention render the final through the shared
   `driver._render_cadences → cadence.render_cadence`; the weave carried its own 3-voice
   clausula (`weave_cadence.cadence_notes`), used only by the reference `weave_plan` and
   never by the live pipeline. `_is_woven` made `_render_body_stages` `return ()` before the
   cadence stage, so the woven sinfonia **stopped mid-figure** — its `plan.cadences` already
   held a final PAC at the last bar, never rendered.

2. **The shared close was 2-voice.** `render_retrieved` emitted `hi→top`, `lo→bass` only;
   on a 3-voice piece the inner voice was silent. The vocabulary
   (`data/cadences/bach_finals.json`) reduced every final — 3-voice sinfonias included — to
   its outer pair via `outer_lines`.

3. **Placement disagreed with itself.** The live block path is *carve-out*
   (`total_bars == body_bars`, the body reserves the final bars). The weaver fills its whole
   `body_bars`. The design docs describe *append* (extend `total_bars`), and S5.10 was built
   but dormant (no caller of `assert_declared_total_matches_spans`).

## The canonical target

> The model composes bars `1..body_bars`. The **close engine appends** the final cadence at
> `body_bars+1 .. body_bars+final.bars`, sets `total_bars = body_bars + final.bars`, and the
> S5.10 gate asserts `total_bars == body_bars + len(appended_bars)`. The final is an
> **N-voice retrieved Bach gesture**, N = the piece's `voice_count`.

`ClosePlan.span_bars` (the S5.3 corpus close-*shape* budget) was the budget of the unbuilt lead-in
engine, never the appended count. It governed `--bars` accounting and the mined length route until
#0346 (landed on principle, 2026-09-15): both now narrow a piece by the final's own span
(`planner.cadence_final_draw`), and the field, left with no consumer once the bar-context multipliers
were deleted with the refused rhythm plan, was retired. S5.10 measures the range the close engine
**actually appended** (the final cadence's bars), per the existing `assert_declared_total_matches_spans`
contract.

## Stage 1 — the N-voice retrieved final (foundation) — **BUILT**

**Data.** `extract_bach_finals` stores the closing window two ways (rebuilt from `canonical.db`,
main checkout): the sounding **`verticals`** (per attack `[onset, span, [midi…]]`, top→bottom) for
the two-voice frame, and the true per-actuator **`voices`** (each note `[onset, dur, midi]`,
register-sorted) for the N-voice close. Scalar descriptors unchanged.

The window is the movement's last two bars **cut on the BARLINE** (#0425, 2026-09-21), off the
corpus's own bar grid, and a movement whose window no single bar length governs is refused by name
(#0525). Every stored window moved with that re-cut: 184 of the 405 entries changed.

*Why voices, not strata:* a strata reduction of a real three-part texture jumps between voices
wherever they cross or one rests (a 32-semitone "inner voice"). Per-actuator lines are Bach's actual
voices — coherent, each within a singable ambit — and are what fit a consort.

**Reduction.** `strata_from_window(window, 2)` is the outer framework (the retired `outer_lines`),
reduced from the entry's true `voices` and NOT from the stored `verticals`. A vertical is a per-attack
pitch *sample*: it cannot say whether a pitch is a note being held or a note being struck again, so
reducing it emitted one attack per sample and re-articulated Bach's held bass as a stream of repeated
notes — 29% of the library's 2-voice strata attacks were such fabricated re-attacks, and the audible
symptom was a 2-voice close hammering the tonic as 26 consecutive 32nds (finding #0352). Each sample
now carries its note's IDENTITY and consecutive samples of the same note rejoin into one held note;
because the test is identity and not pitch equality, a pitch Bach genuinely strikes twice stays two
notes. The pool, the filters and the seeded walk are unchanged.

**The two-voice close reads VOICES too (#0394, 2026-09-16).** The `n = 2` strata still jumped between
voices: in 12 of the 27 two-voice-drawable finals that come from three or more voices, and in 7 of the
20 native two-voice windows, a stratum changed voice mid-window. At the join it made a leap Bach never
wrote (BWV 854's bass C#4, A4, F#3; BWV 543's bass G#4, #0406) or put a brisé accompaniment in the
soprano (BWV 990 on invention C/1000, #0394). It also refused Bach's own two-part closes (BWV 778,
Invention 7: bass C3, D#5, C4).

The two-voice draw now reads `finals_geometry.landing_voice_lines`:
- the voice sounding the top of the final sonority (soprano) and the voice sounding its bottom (bass),
  each as its own outer line;
- identical to the strata wherever those never change voice (all 405 finals checked).

The median roles of `_reduce_to_n_voices` are not used at `n = 2`: on organ and keyboard sources they
misread an inner fragment as the soprano (BWV 531).

The walk passes over:
- a final whose sonority is sounded by one voice;
- a pair failing the distinctness contract on the lines actually drawn
  (`finals_geometry.pair_distinctness`; equal to the stored value for every unspliced final).

Crossings and unisons stay: they are warnings. Measurements, reach and prediction are in #0394.
`_reduce_to_n_voices(voices, n)` keeps the essential `n` **monophonic** voices by register —
soprano, bass, and the inner voice(s) nearest the evenly-spaced middle — so Bach's four- and
five-part closes reduce to three cleanly (keyboard/organ actuators, being polyphonic, are dropped
by `_strictly_monophonic`).

**Draw.** `draw_retrieved_final(*, …, voice_count)` reads the close's LINE-SOURCE ROW
(`data/cadences/line_sources.yaml`, prelude_voices.md S4.9, S1.0 C15-C16), never a `voice_count` branch:
two lines are the LANDING FRAME row, read as a final's two landing voices (#0394); three or more the
ACTUATOR VOICES row, which takes finals with **≥ n monophonic voices**, reduces to `n`, and requires a **FULL,
rooted close** — the bass resolves to the tonic and **every** voice is still sounding at that
resolution, together a tonic triad (`_closes_rooted_triad`, anchored on the bass's own last note so
a bass-dropout junk close is rejected, and requiring all voices present so no upper voice vanishes).
Plus STAMPABILITY, FIT (leap / parallel-unison run), LANDING, and -- where the Form asks it
(`CompositionModel.final_frame_authentic`: the imitative Form, operator ruling 2026-09-29) -- the landing
frame's AUTHENTIC FRAME: the pair's bass steps from the dominant root to the tonic, the pair sounds the
leading tone, and its bass is on the tonic when the top arrives, since a reduction that dropped the voices carrying the cadence is no cadence (BWV 604 in duetto
D/37; BWV 1002's bare-fifth dominant in the Scarborough partite, 2026-10-06; `cadence/finals_clausula.py`,
cadence_redesign.md S11). No fallback (L030).

**SEATABILITY** (#0481, 2026-09-20) is the piece-dependent filter beside those. The gesture moves by
WHOLE OCTAVES, so one narrower than the compass can still have no legal placement -- every octave
position overshoots one end or the other -- and the renderer then has nothing left to do. The draw is
where an alternative still exists, so it filters there: `cadence.final_seat` computes the legal
whole-octave seats, `FinalCadenceRequest.compasses` carries the piece's voice compasses (in the CLOSE
ORDER the render maps the lines onto, `common.close_order.close_compasses` since the parts core's K6;
the per-BODY range the CHECKER gates a `range` fault on, not the narrower per-hand band), and
an unseatable final is passed over for the next in the walk. Each final is seated by its ROW's seat
convention: a SHARED row (the landing frame) needs ONE shift legal for both lines -- which can fail where
each line alone would fit -- while a PER-LINE row (the actuator voices) seats each voice independently and
needs only that no single line is stuck; a row that walks the body floor seats inside the floored window. Measured over the
vocabulary: 1 of 31 fit two-voice G-major finals is unseatable on the harpsichord, and no three-voice
one is, so the pool is never emptied; `close_coverage_guarantee_test` holds that over the whole
roster x every affect x both modes x every offered metre.

**Domain.** `RetrievedFinal.lines: tuple[line, …]` top→bottom; `hi = lines[0]`, `lo = lines[-1]`
as properties (back-compat).

**Render.** `render_retrieved` maps `lines[k]` onto the seated parts in CLOSE ORDER
(`common.close_order.close_parts`, the parts core's K6: each body's order, the bodies by their first part,
the FOUNDATION last -- `voice_layout`'s top→bottom until K6, the same parts at every shipped formation)
and reads the final's ROW flags exactly as the draw does (S1.0 C22). A shared row keeps Bach's exact
spacing (one whole-gesture octave shift). A per-line row **seats each voice into its own instrument's
compass** (`_seat_to_compass`, key- and register-independent — the "relative pitches, any key"
requirement), inside the floored window where the row walks the floor. The landing-frame walk's last
note is held to the barline (its one-pitch-per-attack legato shape); the actuator voices keep Bach's own
durations and **rests** (a voice that resolved early stays silent).

Both seats choose the shift on MUSICAL grounds first (the register handover's gather target, the top
voice's floor, the #0316 no-plummet safety, the per-hand band) and are then **clamped into the legal
seat set** (`final_seat.nearest_seat`, #0481). The old safeties were single-ended — each raised or
lowered until its own bound was met and stopped — so where two of them disagreed the loop exited with
the gesture still out of compass: `invention G/1002` closed on G6 against an F6 ceiling because
dropping an octave would have put its bass under the keyboard's bottom F, and the piece carried 12
`range` errors. A shift already inside the legal set is returned unchanged, so a close that seats
cleanly is not moved.

**Two coupling fixes the append surfaced (both scoped to the retrieved-cadence span, additive):**
the checker's `exposed_second_over_sustain` now takes `retrieved_spans` (a transplanted Bach
suspension is correct counterpoint, not a fault — every sibling check already exempts it); and the
wind-breath pass (`playability.breath`) leaves the retrieved span untouched (breathing a 2-bar real
gesture both mangles the resolution and can halve a stamped 32nd to an off-grid 1/64).

## Stage 2 — the weave through the shared engine — **BUILT**

`close.close_append.append_final_close(plan)` (Stage 2's function; Stage 3 renamed it `append_final_cadence` and moved the call into every model's spine -- see §3.2) moved the
plan's final cadence to resolve at `body_bars + final.bars`, extends `total_bars`, pads the arc's
tension curve, and **extends the harmonic grid** over the appended bars (a home-key V→i, so the
annotation's key/chord bands tile the whole piece). `_render_body_stages`' woven branch lays the
body then calls `_render_cadences` (which stamps the appended final); `_is_woven` no longer
short-circuits the cadence stage. `weave_cadence.cadence_notes` is excised (and its reference use in
`weave_plan.compose_example_a`). The three-voice sinfonia gets a real three-voice Bach close, 0
errors, operator-approved (Am/1000). The S5.10 post-close GATE
(`plan_invariants.assert_declared_total_matches_spans`) is not yet wired for the woven plan (its
reach computation counts episodes/figurations, not imitative entries) — deferred to Stage 3. (Corrected 2026-09-15: Stage 3 wired it for every plan, §3.3. `formal_planner.py:260` calls it, and `plan_invariants.py:262-267` counts imitative entries; at 2026-12-07 they sit at `formal_planner.py:354` and `plan_invariants.py:253`.)

## Stage 3 — every genre appends: ONE placement mechanism — **BUILT** (2026-09-01)

### 3.1 The analysis (before a line was written)

**How the block genres carved.** `formal_planner.plan` drew or derived `bars`, passed it as
`total_bars` to the arc, the spine and the span builder, and every model's spine placed the final
cadence AT `bars` (`plan_cadences` / `build_cadence_spec(bar=total_bars, slot=final)`). Every span
builder then RESERVED the cadence's bars out of that total — `tiled_blocks` (free bars = the
non-cadence bars), the entry planner's `cadence_bars`, `figuration_spans`, the arch's
`body_end = total_bars - final.bars`, the ritornello's da-capo truncation — so the declared
`bars` was the PIECE and the body was `bars - final.bars`. `FormalPlan.body_bars` (S4.7) was stamped
equal to that piece total, so the S5.10 gate could never have bitten: `body_reach` reached the
carved final's own bar.

**How Stage 2 appended for the weave, and what it left.** `driver._append_woven_close` moved the
final AFTER the plan was built. The imitative span builder had already reserved the final's bars at
`bars-1..bars`, so the woven plan carried a two-bar HOLE there (no entry, no episode) that the
weaver filled anyway (it lays `1..body_bars` regardless of the plan's episodes), and the grid over
those bars was the OLD cadence's protos followed by `_close_grid_slots`' whole-bar V | I. The
S5.10 gate could not be wired for it (`body_reach = body_bars - 2`), which the handoff read as
"the reach does not count entries" — true, but the hole, not the reach, was the blocker.

**Why "stop reserving, then append the plan" cannot work.** With the final AT `bars` at build time,
a body filling `1..bars` overlaps it and `assert_coverage` (no_cross_overlap) refuses. The final
must already sit PAST the body when the span builder runs.

**Why the append must happen INSIDE the spine, not between spine and spans.** The device-schedule
spine re-derives the same tiling the span builder uses (`tiled_blocks`, `spine_phase_keys` rescaled
to the total) and the two MUST stay in lock-step (A005, L017). A spine that tiles with the final at
`bars-1..bars` against a span builder tiling with it at `bars+1..bars+2` gives two different block
seams. So the shared `plan_cadences` appends the final itself, and every spine computes the piece
total from the appended cadences before its own tiling.

### 3.2 The mechanism

`close/close_append.py` is the close engine, four pure functions:

* `append_final_cadence(cadences, body_bars)` — the final, planned AT the body's last bar, is
  re-placed to resolve at `body_bars + final.bars`; interiors untouched; an empty list (the canon,
  no cadence stamp) stays empty.
* `piece_total_bars(body_bars, cadences)` — `body_bars + final.bars` (asserting the final IS
  appended and every interior lies inside the body); `body_bars` when there is no cadence.
* `close_bars(body_bars, cadences)` — the appended range, which the S5.10 gate reads its length off.
* `pad_arc_to(arc, total_bars)` — the body's arc extended with its final value over the close.

Who calls what:

| seam | before (carve) | Stage 3 (append) |
|---|---|---|
| `plan_cadences(body_bars=…)` | final at `total_bars` | final built at `body_bars`, then `append_final_cadence` — resolves at `body_bars + bars` |
| `periodic.plan_spine` | medial at `total//2`, final at `total` | final FIRST (its span decides the total), appended; medial at the PIECE midpoint `(body + final.bars) // 2` |
| `ritornello.plan_spine` | final at the program's total | final at the program's total (= the body), appended; da-capo replay whole, no truncation |
| `device_schedule.body_bars` | Σ span over the whole chain, `D.close` included | Σ over the BODY devices (`body_devices`); the walk's `D.close` is the close engine's |
| `walk._walk_to_length` | fills `target - close_span` with body devices | fills `target` with body devices (the target IS the body) |
| `device_schedule.plan_spine` | tiles with `total_bars` = the carved piece | tiles with `piece_total_bars` = body + appended close (lock-step with `build_spans`) |
| `formal_planner.plan` | `total = body = bars`; gate dormant | `total = piece_total_bars`; arc padded; `build_spans(total_bars=total)`; `FormalPlan(total, body=bars)`; **S5.10 gate runs** |
| `driver` | `_append_woven_close` for the weave only | gone — every plan is born appended |
| imitative / canon / prelude_arch span builders | reserve the cadence bars | **unchanged**: the reserved bars now lie past the body, so the body fills `1..body_bars` |

`plan_spine(body_bars=…)` is renamed to say what it receives; `build_spans(total_bars=…)` keeps its
name because it receives what it always did — the piece, close included.

### 3.3 The spec, as built (planner_authority_specs.md S4.5–S4.7, S5.1b, S5.10)

* **S4.7 `assert_declared_total_matches_spans`** — WIRED for every genre, called at the end of
  `formal_planner.plan` (the post-close state now exists there: the append is a plan-time step).
  Its body reach now counts imitative ENTRIES beside figurations, episodes and body cadences.
* **S5.1b "the final moves out of the planner"** — as built, the planner still BUILDS the final
  (it needs the arc, the family draw, the seeded variant stream positioned after the interiors --
  corrected 2026-09-15, #0346: the final now draws off its own stream, not after the interiors) and
  the close engine PLACES it. `validate_cadence_invariants` therefore stays at plan time — the
  final exists there — and S5.10's reason for moving it (an empty body plan) does not arise.
* **S4.6 coverage with `close_bars`** — satisfied by the appended final's own `CadenceSpec`: it is
  the close's owner in every coverage map, so no second `Close@` label is registered.
* **S4.5 the completion contract (`assert_body_lands_on_tonic`)** — built, still DORMANT, and it
  must stay so under the retrieved close: `_apply_dominant_prep` stamps V/V → V on the two body
  bars before a final that is not self-prepared (a retrieved Bach final has no template, so it is
  not in `CADENCE_TEMPLATES_SELF_PREPARED`), which is the tree's operator-approved approach to the
  close since the retrieval landed. The body therefore ENDS ON THE DOMINANT PREPARATION and the
  close resolves it — the handover S4.5 was written for (a tonic body → a 3-bar tonic lead-in →
  the departure) belongs to the unbuilt lead-in engine, not to the 2-bar Bach final. *(#0527: on a
  device-schedule gather ending the gather's V7 … I arc is the approach and no prep is stamped on
  its bars; either tail is planned by the body walk as fixed roots, `device_schedule_sounding_roots`.)*
* **`--bars N`** — unchanged and still not exact: the driver narrows the request by
  `ClosePlan.span_bars` (the S5.3 budget, 5+) while the built close appends `final.bars` (2–3),
  so `--bars 32` yields 29 (was 27 under the carve). Filed as finding #0346. **Corrected
  2026-09-15 (#0346, landed on principle by operator ruling; `ClosePlan.span_bars` retired):** the final now
  draws off its OWN seeded stream (`planner/cadence_final_draw.py`), so its span is known before
  the body; the driver narrows `--bars` and `genre_length` narrows a mined total by that span, and
  `formal_planner.plan` asserts the spine appended exactly it. `--bars N` on the prelude yields N;
  a mined genre (sarabande, sinfonia) comes out at its drawn total. The planner still BUILDS the
  final, but no longer off "the seeded variant stream positioned after the interiors" (S5.1b above).

### 3.4 What each genre does now, and the PREDICTIONS (written before the confirming compose)

Baseline: master (`f73ccf2a`), seed 1000, one piece per genre — canon C 26 bars, prelude C 22,
prelude_arch C 35, invention C 35 (1 pre-existing error), duetto C 46 (1 pre-existing error),
minuet C / bourree D / hornpipe C 16, sarabande Am 27 (the mined route), sinfonia Am 28.

* **canon** — no cadence stamp; total = body. **Byte-identical to master.**
* **prelude (device_schedule)** — body = Σ body devices (the walk's `D.close` span, 2 in
  `base_recipes`, no longer counted); the retrieved final is 2 bars; so total = the old total, the
  free bars `1..body` and their tiling are the old free bars, the grid is the old grid. The arc is
  now sampled over the body and padded; nothing on the device-schedule path reads the tension
  curve (the retrieved final ignores tension; the walk, tiling and register frame read bar counts).
  **Predicted byte-identical `.note` to master**; only the trace's plan lines and the scorer's
  plan-tension distance may differ.
* **invention, duetto (imitative 2v), prelude_arch** — authored BODY ranges (S4.3b), so the piece
  GROWS by the final's bars (35 → 37; 46 → 48). The entry planner's peroration/recap slots are
  anchored to the final's start (`_recap_bar`) and move with it by up to `final.bars`; the
  development grid may gain a slot; the key journey (allocated over the body, unchanged) is
  re-snapped onto the new entries. The dominant prep sits on the body's last two bars, as before
  relative to the close.
* **sinfonia (woven, mined length)** — body = the mined total minus the close budget, unchanged;
  total unchanged (28 for the three anchors); the hole is gone: entries/episodes fill the body. The
  peroration moves later where its slot bound the recap, so **the three approved anchors are
  predicted NOT byte-identical** — the designed geometry (peroration → its 2-bar prep → the close)
  replaces Stage 2's (peroration → prep → 2 woven bars → close). Regenerated for the operator's ear.
* **minuet, bourree, hornpipe (periodic, authored)** — the authored (16,16) is a BODY range, so the
  dance becomes 18 bars (19 with the grande), halves 9 + 9 on the piece midpoint; **sarabande**
  (mined route) 27 → 29. The final is drawn before the medial, so both draws change. **This is the
  audition question for the dances**: if the operator wants the 16-bar period back, the body range
  is re-authored to 14 (a one-line change; the 3-bar grande would then make 17), not the mechanism.
* **ritornello** — no live genre; its tests are the witness. The da-capo replay is no longer
  truncated for the close. (The ritornello Form was cut entire 2026-09-02, `src/composition_model/__init__.py`.)

### 3.5 Task B — the thin minor 3-voice pool, MEASURED (no filter change)

> **Superseded filter, 2026-09-17** (`cadence_redesign.md` §11, "The surface"). The running-surface
> ceiling measured below was replaced: a final now qualifies when its source BODY runs in the
> piece's currency and the lines it stamps still run that fast. Re-read by that filter, the eight
> finals below called "chorale/aria/tutti closes" split: 56, 588 and 905/1642 have 8th bodies and
> 1041's stamped close does not run, so all stay out; 636, 945 and 956 close 16th bodies with 16th
> motion in the stamped lines and are admitted. The minor-4/4 three-voice request now draws from
> seven finals. The table stands as the measurement of its day.

Minor 4/4 finals in the vocabulary: 71; with ≥ 3 monophonic voices: 38; `_n_voice_appropriate`
(running surface ≤ 3/32, distinctness, soprano ambit): 14; surviving the walk (grid, rooted full
triad, fit, landing): **1** (BWV 578, A–E–A). Of the 13 refused, 11 fail `_closes_rooted_triad`
and 4 fail the 1/32 grid. The two handoff options, measured against the real vocabulary:

* **bias `_reduce_to_n_voices` toward the voice carrying the third** — admits **0** extra minor
  finals: no other inner-voice choice makes any refused final rooted (578's third-carrying inner
  voice fails `_lines_fit`). Major 4/4 already has 8 survivors, 7 with the third.
* **relax the running-surface ceiling** — dropping it admits 8 more, ALL chorale/aria/tutti closes
  at 8th-note or slower median motion (BWV 56, 636, 1041, 588, 905, 945, 956 …): the texture
  rupture the filter exists to stop (operator ruling 2026-08-21). A tolerance of 2.0 instead of 1.5
  admits the four at 1/8 median (636, 1041, 905/1642, 956) and also moves the 2-voice pool.

The root is in the DATA: the refused finals' stored voices do not all land on a rooted tonic triad
at the bass's last onset — some windows end on non-tonic pitch classes ([7,7,7], [2,9,9]), and
Sinfonia 4's own final (BWV 790) reads `[None, 0, 0]`, its top voice "not sounding" at the bass's
last onset, a duration-representation question for the miner (gate time vs notation on the last
note). That is `extract_bach_finals` work on `canonical.db` (main checkout) — filed as finding
#0347 with the table above. The filters are left as the operator ruled them.

### 3.6 RESULT of the confirming compose (one run per genre, seed 1000, 2026-09-01)

Every prediction held; no surprise, no second compose.

| genre | master | Stage 3 | errors | prediction |
|---|---|---|---|---|
| canon C | 26 | 26 | 0 | **byte-identical `.note`** ✓ |
| prelude C | 22 | 22 | 0 | **byte-identical `.note`** ✓ (`D.close` span 2 = the 2-bar retrieved final) |
| prelude_arch C | 35 | 38 (35 + 3) | 0 | +final.bars ✓ — its final is the 3-bar `cadenza_grande`, in master too |
| invention C | 35 | 37 (35 + 2) | 1 → 1 | +2 ✓; the one error is master's own bar-2 exposition range fault (bass E1), untouched |
| duetto C | 46 | 48 (46 + 2) | 1 → 1 | +2 ✓; same pre-existing bar-2 fault; 17 entries (was 16) |
| minuet C | 16 | 19 (16 + 3) | 0 | +2/+3 ✓ — the final drawn first now draws the grande; medial at 9 |
| bourree D | 16 | 19 (16 + 3) | 0 | as minuet |
| hornpipe C | 16 | 18 (16 + 2) | 0 | ✓, medial at 9 |
| sarabande Am | 27 | 29 (27 + 2) | 0 | ✓ (mined route), medial 13 → 14 |
| sinfonia Am | 28 | 28 (26 + 2) | 0 | ✓ total unchanged, body re-planned (540 → 538 notes) |
| 3 anchors | 28 | 28 (26 + 2) | 0 | **not byte-identical, as predicted**: the peroration 22 → 23 and a stretto entry at 24 fill the former hole (11 entries, was 10); the woven body is otherwise the same itinerary |

The invention and duetto seed-1000 pieces carry master's pre-existing error and are not fit for
audition under E010; an error-clean seed of each is auditioned instead (the bar-2 fault is the
exposition's, unrelated to the close). The `L1 Plan` trace line now reads
`N bars (B body + C close)`; the S5.10 gate ran on every plan above.

## 4-voice

Nothing voice-count-specific is hard-coded: the draw reads the line-source row, the reducer takes
`n`, the renderer iterates `lines` by the row's flags. A 4-line close is a DATA row -- `line_sources.yaml`
maps 4 to the actuator voices (S1.0 C15) -- over 4-voice finals already in the vocabulary; what is still
to come is S3e's holdability filter and the bass-ceiling safety on that row (prelude_voices.md S4.9, S3e),
not a close-engine branch on the count.

## Regression anchors

RETIRED: the three weaver anchors formerly under `weaver_design/composes/` (that directory no longer exists, so no anchor is runnable today) were composed with
`compose --genre sinfonia --home-key <Am|C> --seed 1000 --subject <prize> --no-pdf` (the home key
is part of the recipe — without it the key is seed-drawn and the pinned subject may refuse); on an
untouched tree the `.note` was byte-identical.

## Docs updated as behaviour landed

`planner_authority_specs.md` §4.7 / §5.1b / §5.10 (as-built notes), `planner.md`,
`cadence_planner.md`, `weaver_design/weaver_algorithm.md` §4.6, `data/cadences/_readme.md`, the
`close_append` / `formal_planner` / `cadence_planner` / device-schedule docstrings.
