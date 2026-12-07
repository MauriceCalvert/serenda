# Spec: fingerprints W5 — register continuity across spans (the register-authority drain, bounded)

**Status:** **CLOSED by the #0521 direction ruling, with residue** (re-verified 2026-09-22 on
`master` `4680697a4`; charter `algorithmic_fingerprints.md` §5.1). #0466 closed `superseded` into
#0521 (`27e392a7e`), and #0521 closed `wontfix` (`03696a944`, operator 2026-09-21): the
plan-governed entry seat is dropped from the imitative path, because `tools/research/probe_hand_gap.py` puts
master's hand gap at 10.3 / 17.5 / 23.3 against Bach's 10.8 / 18.0 / 25.1 (p10/p50/p90). #0521's
direction ruling (`03696a944`) dropped the plan-governed entry seat from the imitative path; it did
not choose among (a)/(b)/(c). S3 (#0518, `e4a2260e3`) is built; S4's entry seat is abandoned. Not
yet recorded in `register_authority_specs.md` §13.14 (§8's bill). **Landed by other mechanisms than
this spec's:** §4 on the transform/store path as #0426 (`4942bf69c`); §5 as #0481 (`082c2f60e`,
`f2709b917`) and #0504 (`dad89f2a1`) — see the notes under each. **Residue:** §2 (Step 0 item 11)
is ruled MEASURED (§5.1 item 11), not yet done [2026-09-22, measured (§5.1 item 11): a defect of the
published duetto G/1, since repaired; item 11 is CLOSED — §2's note]; the certified carriers still seat from `spec.opening_octave`, carried by open
#0414; the register fusion Bob named in S2 is homed to #0414 (§5.1 item 13); ruling 2 is answered
(§5.1 item 8) but `duetto.yaml` declares no `register_slice` yet. No §8 ear read was recorded. The
discarded entry-seat build (#0520; branch `s/w5-entryseat`, never on `master`) was DELETED 2026-09-28
with its rescue copies; #0520 was brought to `master` first and closed `superseded` into
`register_authority.md` rejected approach 9. Its seat-ledger candidate room took verbatim bars from 46
to 0 (its tip's message) -- recorded here, the code gone. The common contract is
`docs/Tier4_Specs/algorithmic_fingerprints_specs.md`, and `register_authority.md` +
`register_authority_specs.md` GOVERN the register layer (their §9.1 campaign rules and §13.14
re-scope bind this file).

**What the extraction corrected (read before anything else):**
1. The duetto and the sinfonia have NO register plan: neither genre declares `register_slice`, so
   `run_register_plan` returns `None` and duetto G/1's trace carries no `R1/R2/R3` line at all. Only
   the invention and the prelude family draw a frame.
2. For the invention the script exists but is DARK for every entry and episode: `attach_register_plan`
   stamps only the close handover and the prelude's `walk_targets` (its lane door, `GaitVariant.lanes`,
   since prelude_voices.md S1.0 C14); `tests/register_wiring_test.py::check_no_renderer_reaches_the_script`
   forbids any renderer importing the script modules. No seat named by the campaign plan reads the
   ledger today.
3. `rank_seated` chooses no octave — the carriers seat at `EpisodeSpec.opening_octave` (the planner's
   `_compute_octaves`); the lever is that plan field, not the ranking.
4. The register authority's approved re-scope (specs §13.14, ratified 2026-08-28) VOIDS the
   figure/subject/melody from the script's authority and keeps the walk/support voice; imitative
   genres have no `figure_register_trajectory`, so which half governs their subject line is an OPEN
   RULING, not an assumption. [2026-09-22: #0521's direction ruling (`03696a944`) dropped the
   plan-governed entry seat from the imitative path; it did not choose among (a)/(b)/(c). S3 (#0518,
   `e4a2260e3`) is built; S4's entry seat is abandoned. Not yet recorded in
   `register_authority_specs.md` §13.14 (§8's bill). See §3.]
5. The F♯1 bass in duetto G/1 bars 5/17/41 is, by the code, #0426's mechanism on the certified
   exchange path: at reps `r >= exchange_at` the bass carries the skeleton's LOWER line seated at
   `opening_octave[1]`, an octave chosen for the skeleton's UPPER line in that voice; the lifted
   countersubject must stay above the subject, so with the bass as follower `seated_at_interval`
   declines and the own-octave line is used; the `range` gate is the SOUNDING compass (29..65), so
   MIDI 30 passes. A hypothesis until measured on the plan objects (§2). [2026-09-22: measured --
   the certified exchange carrier's falling figure from a B2 seat; it no longer reproduces on
   `master`; §2's note.]

**Responsibility (bounded):** (1) the measurement that names the F♯1 cause on the plan objects;
(2) the two rulings the register layer owes before any seat is made to read a target; (3) the one
plan-side fix the campaign owns outright — a swapped line takes an opening octave derived for the
line it carries (#0426's fix on the certified path and the transform loop); (4) the born-in-compass
contract for the episode figure (#0481); (5) the register-authority stages S3/S4 as the design
governs them, NOT built here — their entry conditions stated. The close findings (#0407, #0417) stay
their own.

**Prerequisites:** items 1–4 need no external campaign; item 5 waits for the n-voice preludes'
S1.0 (the seats in `spun_*` and `register/skeleton` are that campaign's) and for the rulings.

---

## 1 · Scope

### 1.1 In scope

§2 the measurement; §3 the rulings; §4 the per-line opening octave; §5 the figure compass contract;
§6 the S3/S4 entry conditions; tests; docs; the findings kept current.

### 1.2 Out of scope, deliberately

- Any renderer reading REALISED predecessor notes to choose a seat (rejected §8, realized-feedback
  seating); any corridor clamp without an event; any DP weight ratio (D016); any post-hoc octave
  transpose (D008, #0481's own sketch).
- The `_search_anchor_grid` render-ahead search (on the register design's §5 deletion table: the
  repair moratorium, §9.1 rule 5, forbids patching it; its deletion trails the S4 ear by one stage).
- The sinfonia: the frame family was 2-voice at the time (2026-09, `register_frame_draw._VOICES`), the
  DP asserted on the trio's compasses (`sinfonia.yaml` records it); the design's §6.8 N-voice
  extension is its own work. [Since then `register_frame_draw` draws the frame by PART over the
  formation (nvoice_parts.md S3.1), and `_VOICES` is gone.]
- #0407 / #0417 (the close's approach and grounding): their own findings; the "body's last bass
  register" input they share is noted, not built.

---

## 2 · The measurement — item 11 of S0, done here (the slot object is the authority)

[2026-09-22: **NOT yet done; ruled MEASURED** (charter §5.1 item 11): fixed if it is a defect, closed
if it is Bach's. #0466 is archived `superseded`, so the "Record in #0466" below is void; the charter
§2 R5 record stands.]

[2026-09-22, measured (§5.1 item 11): in the published duetto G/1
(`publish/001_Duetto_G_Major_Harpsichord`, 2026-09-17) the F♯1 notes (MIDI 30) at bars 5, 17 and 41
are the second bar of three two-bar episodes realised by the certified exchange carrier: the bass
figure B2 F♯2 E2 B1 F♯1 falls 17 semitones in half a bar from a B2 seat. It does NOT reproduce on
`master` (`4680697a4`): today's duetto G/1 has its lowest note at D2 (MIDI 38). Bach's floor over
BWV 772-805 (`canonical.db`, `vNoteStrict`) is B1 (MIDI 35), and the Duetti's is C2-D2, so the
published F♯1 sat five semitones below anything Bach wrote: a defect, since repaired. Item 11 is
CLOSED; W5's ruling 2 is answered by §5.1 item 8.]

Compose the reference (`.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1 --out output\w5_g1 --no-pdf --mechanical`)
and read the PLAN OBJECTS through the driver's result (`ComposeResult.plan`), never the trace:
`plan.episodes[0]` (bars 4–5), `[5]` (16–17) and the episode at 40–41: `register[1]`,
`opening_octave`, `exchange_at`, `exchange_interval`, `lead_voice`, `skeleton.source`; then, for
rep 2 of episode 0, the `_RepetitionOutput` that `_certified_exchange_output` returned —
`output.result.upper_opening_octave` / `lower_opening_octave`, `output.leader_voice`,
`output.exchange_sig` (the `SeatedExchange` and `cs_voice` are loop locals folded into the result by
`_seat`; the trace's `L2e` line names the path, not the seat). The harness is NEW: a targeted test
over `render_certified_exchange` with the same `ctx`/`frame` (the existing test file exercises
`_slot_stated` only). Record in #0466 (a duetto
repro) and in the campaign doc §2 R5: the voice, the line it carried, the octave it was seated at,
and the register band `_compute_register(bar=4)` gave voice 1. Prediction: `opening_octave[1]` was
chosen for the upper line's opening degree in voice 1; at rep 2 voice 1 carries the lower line at
that octave and the diminution reaches MIDI 30 inside the sounding compass. A different cause is a
stop and is written into #0466 before anything is changed.

---

## 3 · The rulings the register layer owes (obtained before §4's build starts on the invention path, and before §6)

1. **Which half of §13.14 governs the imitative subject/entry line.** The re-scope keeps the
   script's authority for the walk/support voice and voids it for the figure/subject; an invention
   has no figure trajectory, so today the subject line is seated by the arc band
   (`register_target`) plus `_assign_octaves` / `pl_anchored_octaves`. Options under the ruling as
   approved: (b) the subject line stays arc-band-owned and only the support/counter voice reads the
   script (the design's literal §13.14 reading); (c) neither: the arc band plus a per-line opening
   octave (§4) is the invention's register plan until S3/S4 are re-approved. A third option, (a) —
   the subject line of an imitative genre script-governed (the ledger hands every entry its target
   and the render-ahead grid dies) — is the route §13.14 VOIDED ("the figure's entry placement is
   voided from S4 — it stays trajectory-owned"; its §13.7 forbids retiring the trajectory "unless a
   future, separate decision — with new evidence"), so (a) can only be asked as an explicit
   RE-OPENING of §13.14 S4, naming the new evidence: no `figure_register_trajectory` exists for the
   imitative genres, so "trajectory-owned" there means the arc band + `_assign_octaves` /
   `pl_anchored_octaves` — and choosing it requires the operator to amend specs §13.14 in the same
   ruling. §4 is built under any answer; §6 under (b), or under (a) only after that amendment.
   [2026-09-22: #0521's direction ruling (`03696a944`) dropped the plan-governed entry seat from the
   imitative path; it did not choose among (a)/(b)/(c). S3 (#0518, `e4a2260e3`) is built; S4's entry
   seat is abandoned. Not yet recorded in `register_authority_specs.md` §13.14 (§8's bill).]
2. **A register slice for the duetto.** `register_slice` is data on the genre YAML (M010, #0339); the
   four duetti are under `HULL_MIN_POPULATION = 16`. Options: `register_slice: inventions` as an
   explicit proxy (the same 2-voice keyboard frame family; the duetto's home/apex/gather then draw
   from the inventions' hull) with a comment naming the ruling; or a duetti artefact under a stamped
   `floor_exception` (the invention's own precedent). The sinfonia stays undeclared.
   [2026-09-22: **answered** by the thin-genre standing rule (charter §5.1 items 8 and 11): the duetto
   reads its own slice where its evidence suffices, else `inventions` as a proxy declared in its genre
   YAML. Not yet declared — `data/genres/duetto.yaml` has no `register_slice`.]

---

## 4 · The per-line opening octave (#0426's fix; the campaign's own build)

[2026-09-22: **landed on the transform/store path by a different mechanism**, #0426 (`4942bf69c`):
`_build_rep_slice` takes the octave `_pl_range_and_octave` chooses, and the store, the pedal-crossing
test and the rep boundary read the same two octaves. `opening_for`, `opening_octave_swapped`,
`render_repetition_octaves.py` and the swapped-map invariant were not built. The certified carriers
still seat from `spec.opening_octave` (`render_certified_exchange._certified_exchange_output`'s
`lead_oct`/`foll_oct`, and `render_certified_arpeggio`'s leader octave) — open #0414's "term 1".
Since then the discarding wrapper `_compute_pl_range` has been removed: every caller takes
`_pl_range_and_octave` (`render_grids_register.py`) and anchors on the octave it returns.]

**Root (as of 2026-09).** `EpisodeSpec.opening_octave: dict[int, int]` is per VOICE, computed by
`_compute_octaves` for the skeleton's upper line in the lead voice and lower line in the follower.
When the rep frame swaps roles (`r >= exchange_at`, or the prep rep's pedal swap), each voice keeps
its octave while carrying the OTHER line; `_pl_range_and_octave` re-anchors and `_compute_pl_range`
discarded the re-anchor; the certified carriers seat at the same field.

**Change (plan-side, D010 — the seat is decided once, in the planner).**
- `EpisodeSpec` gains `opening_octave_swapped: dict[int, int] = field(default_factory=dict)`
  (`domain_plan.py` 77 → 78 after W1+W2; cap 80, `> 80` fires; W6 takes 79) — the opening octave per
  voice when the voices exchange lines: computed by `_compute_octaves` a second time with the lines
  swapped (`skeleton.lower_degrees` in the lead voice's band, `upper_degrees` in the follower's), same
  `register` bands, same key, for EVERY episode — not only those with `exchange_at`: the PREP swap
  (`_build_rep_frame`: `is_prep_rep and follower_voice != ctx.bottom_voice`) is decided from the
  harmonic grid at render time, fires on episodes whose `exchange_at` is `None` (the invention's
  `n_reps < 3` case; #0426's own measured case is a prep swap), and would read a missing key. The
  middle-voice loop anchors any interior voice as today, so the swapped map has the SAME key set as
  `opening_octave`.
- A new sibling `render_repetition_octaves.py`: `opening_for(*, spec: EpisodeSpec, frame: _RepFrame,
  voice: int) -> int` — the flag is derived from the RESOLVED frame, `swapped = frame.leader_voice !=
  spec.lead_voice` (the XOR of the exchange swap and the prep swap: an exchange rep that is also a
  prep rep swaps twice and every voice carries its ORIGINAL line, so an OR of the two conditions
  would re-create the very defect §4 fixes), returning `spec.opening_octave_swapped[voice]` when
  swapped else `spec.opening_octave[voice]`. No new `_RepFrame` field (`render_repetition_frame.py`
  is at 80; a field is a statement, an import is not). Its callers, each an in-place replacement of a
  `spec.opening_octave[...]` read: `_build_rep_slice` (`leader_base_pos`/`follower_base_pos` — the
  two reads live there, not in `_build_rep_frame`), `render_repetition_store._finalise_repetition`
  (`leader_open_oct`/`follower_open_oct`), `render_certified_exchange._certified_exchange_output`
  (`lead_oct`/`foll_oct`; AT 80 — no new statement), `render_certified_arpeggio` (the LEADER's
  octave only), `render_repetition_solve._pedal_clears_leader` (the pedal-crossing verdict; module at
  79, in-place replacement), and `render_repetition_boundary._cross_rep_boundary` (the seam-parallel
  gate reads the NEXT rep's opening MIDI: `_next_rep_boundary` already returns `None` when the next
  prep rep would flip roles, so the next rep's flag equals the current frame's EXCEPT at `r + 1 ==
  ctx.exchange_at`, where the next rep's leader is the other voice — the boundary reads the next rep's
  roles (voice AND octave) there). `render_free_tail_prep` reads no `spec.opening_octave`; its octave
  enters through `_compute_pl_range` (next bullet).
- `_compute_pl_range` / `_pl_range_and_octave` (`render_grids_register.py`, 49/80) take the per-rep
  octave `opening_for(...)` returns as `base_oct` instead of `spec.opening_octave[voice]` (callers:
  `_build_rep_slice`; `render_free_tail_prep` for the LAST rep's roles). The re-anchor STAYS: it
  exists for per-rep sequential transposition too (a wrapped opening degree whose pitch at the planned
  octave falls outside the clamped register), not only the exchange. When it fires, the chosen octave
  is RETURNED to the caller (never the silent discard the docstring calls "correct only for callers
  whose planned octave is always the chosen one"), and the transposed-rep fixture asserts it.
- Invariant, in `plan_invariants_device.py::validate_device_specs` (which already iterates the
  episodes' exchange fields; `plan_invariants.py` has no register section): on EVERY episode
  `set(opening_octave_swapped) == set(opening_octave)`; a mismatch raises naming the episode's
  `start_bar`.

**Prediction.** Duetto G/1 bars 5, 17, 41: at reps 2–3 the bass carries the lower line at the
octave `_compute_octaves` chose for THAT line in voice 1's band (`register[1]`), so the diminution
no longer reaches MIDI 30 (a band-bottom figure needs the band to reach the compass floor, which
`_compute_register`'s band does not); invention C/1000 bars 34–35 (#0426's measured case) seats its
prep reps inside the band. Read fresh; the checker's `range` count does not rise.

---

## 5 · The episode figure's born-in-compass contract (#0481)

[2026-09-22: **resolved by other means.** #0481's range errors were in the appended CLOSE, not the
episode figure, and were fixed at source by `src/cadence/final_seat.py` (`082c2f60e`, `f2709b917`:
122 range errors to 1); the one left, an episode arpeggio a note over its compass, was #0504
(`dad89f2a1`: the arpeggio's seat gate judges the altered notes). The candidate-list compass filter
and `tests/figure_compass_test.py` below were never built.]

[2026-09-23: the free tail no longer calls `seat_voice` (the "×2" caller below). It continues its
repetition's seated frame and is never re-seated; its chord snap chooses only playable levels in that
frame, and both its knots are asserted inside the playable band there (`render_free_tail_voices.
_assert_continues_in_compass`) -- the "postcondition" below, built as a precondition on the knots,
because a seat asked of a tail whose snap overshot F6 dropped its sounded E4 start to E3.
`tests/free_tail_compass_test.py`.]

L003: the compass is a hard bound at realisation. The figure realiser reaches above it (108 soprano
`range` errors in 200 pieces; `invention G/1002` bars 36–38 sounds G6/F♯6 against F1–F6 with the
frame's apex at 85 and the realised line at 91). The seats: `render_grids_register.seat_voice`
(compass-only, "decide a voice's register ONCE, pre-solve"; keyboard seat 0) with callers
`render_repetition_lines`, `render_repetition_solve`, `render_free_tail_voices` ×2; and the figure
CANDIDATE LIST — `figure_select_gapfill._rank_gap_candidates` (its exact-fit / mode / leading-tone /
cadence filter loop, before `_choose_figure`), reached from `figure_select.figure_targets_for_voice`
(no compass or register parameter today) via `render_knots_context`. `figure_select_geometry` and
`figure_select_tiling` are pure helpers (contour mirror, chord-tone snap, gap segmentation), not the
filter site.

**Change (at source, never a transpose afterwards).** The compass and the planned window are
threaded `render_knots_context` → `figure_targets_for_voice` → `_fill_gap` / `_tile_gap` →
`_rank_gap_candidates`, which REFUSES a figure whose excursion (`pl_a + fig` pitch levels against the
voice's base position) would leave the compass — a capability filter on the candidate list, before
ranking, with a trace line naming the figure and the bound. The compass is
`scoring.voice_capability(voice).compass` (the register design's single door; the same value as
`voice_compass()[voice]` today, but the design retires `voice_compass()` consumers and this seat
must not be a new one); the window is `EpisodeSpec.register[voice]` (or the script's window once §6
lands). The free tail's `seat_voice` postcondition asserts the realised line is inside the compass
(the "postconditions throw" contract of the design's §4.4) so a breach is a refusal at source
(L030), never a `range` error left for the checker. The tile-boundary snap (`_snap_to_chord_tone`)
may also need the bound; it is not the candidate list. This spec fixes the contract: compass in,
refusal on breach, no post-hoc shift.

**Prediction.** The 16 pieces of #0481's 200-piece set compose error-clean or refuse naming the
figure; no `range` error from an episode figure remains in the matrix.

---

## 6 · The register-authority stages S3/S4 — entry conditions only

[2026-09-22: #0521's direction ruling (`03696a944`) dropped the plan-governed entry seat from the
imitative path; it did not choose among (a)/(b)/(c). S3 (#0518, `e4a2260e3`) is built; S4's entry
seat is abandoned. Not yet recorded in `register_authority_specs.md` §13.14 (§8's bill). That file's
status records S4, S6, S7 and S8 without a build outcome.]

Under ruling 1(b) — or 1(a) only after the §13.14 amendment §3 names — S3 and S4 are built as
`register_authority_specs.md` §7 and §8 specify AS RE-SCOPED BY ITS §13.14 (approved 2026-08-28),
never as their original text: **S3** = the WALK/support voice's episode register planned per span
from the script (`EpisodeSpec.opening_octave` derives from the script for the walk voice; the
episode FIGURE keeps its trajectory/episode-figure register — "the episode figure is not scripted");
the seats read it via a plan-stamped carrier — the `walk_targets` precedent — or the threaded
`FormalPlan.register_script`; the ledger proves every rep and boundary seam. **S4** = the entry event
drives walk-voice seam typing only, plus the non-register value `_search_anchor_grid` buys ("the
figure's entry placement is VOIDED from S4 — it stays trajectory-owned"); the render-ahead loop is
retired for its register half only, one stage later. Each stage re-approved individually (§9.1 rule
1), each with its expected-fault table row in `data/register/expected_faults.yaml` and its operator
evening. The duetto joins once ruling 2 gives it a slice. The DP's entry spans then carry BOTH voices (as of
2026-09, `build_dp_spans` gave an entry only its lead voice) and material-aware reach (as of 2026-09,
`_DEFAULT_REACH = (2, 2)` and `root_degree = 1` — the Tier-4 §4.4 claim was not built; #0515 has
since replaced `_DEFAULT_REACH` for episodes by the band width `episode_band_seats` carries,
`register_script_costs.episode_span`); both are
S3/S4's, named here so they are not rediscovered.

---

## 7 · Tests

- `tests/episode_rep_octaves_test.py` (new): `opening_for` returns the swapped octave at and after
  `exchange_at` and at a prep swap, and the UNSWAPPED octave on the double-swap case (`lead_voice` =
  top, `r >= exchange_at`, a prep rep); `_compute_octaves` twice gives different octaves for a skeleton
  whose two lines open in different octaves; the invariant's must-reject (an episode whose swapped map
  lacks a voice); the transposed-rep fixture (a wrapped opening degree outside the clamped register:
  the re-anchor fires and its octave is RETURNED, never discarded).
- `tests/episode_renderer*`: the certified exchange seats the swapped line at the swapped octave
  (a fixture with a band that excludes the old octave).
- `tests/figure_compass_test.py` (new): a figure whose excursion leaves the compass is refused and
  traced; one inside is admitted; the free-tail postcondition asserts.
- `tests/register_wiring_test.py`: unchanged (no renderer imports the script modules under §4/§5).
- Findings: #0466 gains the duetto repro and the §2 answer; #0426 gains the §4 resolution when it
  lands; #0481 the §5 resolution. [2026-09-22: all three are archived — #0466 `superseded`, #0426
  and #0481 `implemented` with their own Resolutions.]

---

## 8 · Gate and docs

The index matrix (the invention and duetto cells; `range` counts must not rise, #0481's set
composes clean or refuses by name); Bob blind on bars 3–8 of invention Em/1105 and Dm/1000 (#0466's
repros: the hands' spacing) and on the duetto's exchange episodes; Chaz reads the plan objects.
Docs: `episode_renderer_v2.md` §4.7/§4.8/§6 ("register continuity is maintained" is false today);
`episode_planner.md` step 7; `duetto_genre.md` §8 "Implementation status" (the `rank_seated` /
`seated_at_interval` "lowest clean octave" text at its lines 786–790) plus the mentions in §0.3
(line 99) and §3.2 (line 446);
`register_authority.md` §4.4/§5/§9 status lines and `register_authority_specs.md` §4.4 (the
material-aware claim), §13.14 (the imitative ruling recorded); docstrings named in the extraction
(`register_driver_step.py`, `register_script_costs.py`, `episode_planner_octaves.py`,
`render_grids_register.py`, `render_certified_exchange.py`, `episode_exchange.py`,
`domain_cadence.py`, `domain_form.py`, `domain_plan.py`); `data/genres/duetto.yaml` (the slice
comment, ruling 2); `algorithmic_fingerprints.md` §2 R5 (the measured cause) and §4 W5.

---

## 9 · Hard stops

- The measured cause differs from the hypothesis: write it into #0466 first. [2026-09-22: #0466 is
  archived `superseded`; see §2's note.]
- Any seat reading realised notes; any octave shift applied after realisation.
- A statement added to a module at 80 (`render_repetition_frame.py`, `render_certified_exchange.py`,
  `render_certified_arpeggio.py`): split first.
- A renderer importing a script module (the wiring test).
- The one confirming compose per cell; a surprise is a stop.
