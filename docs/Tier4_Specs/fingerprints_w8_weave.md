# Spec: fingerprints W8 — the woven sinfonia sounds the plan (#0411)

**Status:** PARTLY BUILT (updated 2026-09-22; status re-read against the code 2026-12-07). **Section 3's STATION KEY is built and landed** as
`src/weave/weave_station_key.py` (+ `Placed.local_key`, `weave_itinerary(grid=...)`,
`weaver_algorithm.md` sec 2.5; `2cf1743b8`), closing #0411's binding fault: each woven BLOCK is a real
transposition to the key the plan's grid sounds at its onset, so a non-home station sounds its own
scale (sinfonia C/1002 body: 0 of 30 bars carried a non-home pitch class, now 11 of 30; the whole
32-bar piece gives 12 of 32, which is the figure #0411's table prints after a body-only "before" —
one measurement at two scopes, both `2cf1743b8`). Three
deliberate departures from what section 3 specified, each measured:

1. The key is read **per BLOCK, not per note**. The grid holds sub-beat slots whose local key
   differs from the bar's (C/1002 bar 2 flips to G for a sixteenth), and a per-note re-root would
   re-key the material inside a single line. `realize_line_in_grid` / `station_midi` were therefore
   not built; `weave_station_key.station_complex` re-keys the complex the block is drawn against,
   and every existing minting site is unchanged.
2. The **level axis is NOT retired**. `level_for_key(cx.key, entry.local_key)` self-cancels to 0 at
   the station, so `_SUBSTITUTE_DELTAS` survives as the deploy-or-substitute ladder within the
   station key -- additive, and it keeps the refusal behaviour that was measured to work.
   `transposition_levels` / `level_feasible` / the tonal-answer repair therefore all stay live.
3. `raised_natural_pcs` is not minted per note by this section (`station_midi` was not built). It
   is **SOUNDED since `c00b37ed9`** (2026-09-22) by another route: `weave_alteration.sounded` hands
   every drawn block to `theory.grid_harmony.spell_lines` before `_clean_with` gates it (§4's status;
   `weaver_algorithm.md` sec 2.5a). Since `0f48e1c17` a minor station's dominant carries the raise
   (L010 amended 2026-09-22), and since `aefeefb1b` the melodic 6th stepping into it is licensed
   (L010's checker clause). What stays owed is §4's GATE: a warranted slot whose block holds no note
   of the raised pitch class still sounds natural. It was BUILT on 2026-09-23 and ear-REFUSED (#0411;
   `weaver_algorithm.md` sec 2.5b records why, and its re-entry condition: §5's register-bounded
   copies first).

Also on `master`: the exposition's line keyed by its ENTRY, not the grid (`10e37497f`,
`weave_station_key.station_at_key`); the tonal answer's head SHELVED with its re-entry condition
(`4b52ba54c`, `weaver_algorithm.md` sec 2.5.1); the inner voice's support role read from the mined
grammar (`598292435`, `weave_support.py`).

§2, §4's gate, §6 and §7 remain UNBUILT, as do §3's slot read in `dwell_candidates` and §10's new
test files. §5 is PARTLY BUILT (`32a30361b`, 2026-10-03) as `src/weave/weave_march_plan.py` (the
spec's `weaver_march_plan.py`): a march chunk lying wholly inside a SEQUENCED episode
(`FormalPlan.march_follows_plan`; a drawn `EpisodeSpec.sequence_step`) takes its copy levels from the
planned roots (`planned_levels`), and `src/weave/weave_march_copies.py` sizes a chunk to the copy
counts the complex's model table certifies. Everywhere else the parity march stays the ranked
backstop, so **both conditions §12's fourth hard stop names are still present on `master`:** the
march's parity clocks survive — direction by half-bar parity (`weave_next_block.py:64`, with its
certificate twin `weave_certificate.py:107`), exchange by copy parity (`weave_march.py:51`) — beside
the copy ceiling `_MAX_MARCH_COPIES = 4` (`weaver_search_steps.py:23`, read by `_next_chunk` and by
`weave_march_copies`); and `weave_rest_pass._TARGET_BEATS` is a copy of the mined cell-length medians
(`weave_grammar.yaml` `chop.cell_length_beats`: 6.75 / 5.75 / 2.75), which §2's reader replaces.
§5's lift of W3's woven cap is unbuilt too: `imitative` still passes `woven=is_woven(...)` to
`draw_seam_grades`, so every woven seam stamps `light` (`SeamGrade.woven`).
Prerequisites: W1/W2 are on `master` (`d757106fb`, `68437bdce`); W3's seam grades are too
(`HarmonicSlot.seam_grade`, drawn by `planner.seam_grade_draw`, stamped by
`planner.harmonic_planner_seam_grade`), which §4's gate keys on; the corpus freeze was granted
2026-09-21 (#0405) and the last rebuild is owed (`algorithmic_fingerprints.md` §5.1 item 10), after
which §5.1 item 9 regenerates `weave_grammar.yaml`.
Original status: specification, nothing built (2026-09-18). #0411's own session (`severity: high`, `scope:
weave`, `rules: [D017]`, READY in the queue); this file and `algorithmic_fingerprints.md` are its
brief. The common contract is `docs/Tier4_Specs/algorithmic_fingerprints_specs.md`. The weave's
design authority stays `docs/Tier3_Design/weave_solution_from_fable.md` + `nvoice_weave_realizer.md`
+ `weaver_design/weaver_algorithm.md` (code wins over it); this spec names what they must say after.

**Rulings binding here:** "reproduce the working reference (`compose_example_a`), never the checker";
the guardrails (no all-episode texture, no block-butting, the inner voice sings full CS material in
entries and dwells in episodes, the subject migrates, the outer pair exchanges cells); the dwell law
(#0410, ear-accepted 2026-09-16); design point 6 (the weave lays the BODY only); "never refuse the
piece for a device" (deploy-or-substitute; since his R1, 2026-10-05: a device station yields its device or nothing, plan_fidelity_spec.md S22, a device refuses the subject, never the
piece); the sinfonia anchors are read fresh, never re-baselined
(E008). W8 is ear-gated on whole pieces before merge.

**What the extraction corrected (read before anything else):**
1. The finding's repro (`--subject prize_C_1010_13`) no longer pins: none of the three anchor stems
   exists in the live `4-4_1bar_bar_3v` frame (retired 2026-09-16, `weaver_algorithm.md` §12). The
   repro is an unpinned seed (§9).
2. `weaver_algorithm.md` §12 and `unified_close.md` "Regression anchors" still say the anchors are a
   BYTE-IDENTICAL regression — E008 drift, fixed in W8's commit.
3. The weaver has NO cost function: every decision is first-fit over a fixed candidate order gated by
   `gate_faults` (`PAIR_GATE_HARD_KINDS`). W4's `beat_octaves` (ruled "priced, not vetoed") has no
   pricing seat in the weave; it stays reported at the piece gate and never steers the search (§7).
   [Current: `gate_faults` reads `weave_gate.WEAVE_HARD_KINDS` (`PAIR_GATE_HARD_KINDS` plus
   `unresolved_struck_second`). Beat octaves now steer the weave at two seats sharing the checker's
   predicates (L017): `weave_veto` refuses a part shadowing another in beat octaves
   (`find_pair_beat_octaves`), and `weave_ep_join` prices a beat octave and a metric parallel at an
   episode join (`is_beat_octave_pair`, `is_metric_parallel_pair`).]
4. The sinfonia's lead order is round robin (`LEAD_STRATEGY_DEFAULT`), NOT seed-varied — the campaign
   doc's §10 already records the correction; its §2 R1 still lists "the woven lead schedule" among
   the seed-varied inputs and is fixed under §11.
5. `data/mined/sinfonias/weave_grammar.yaml` has ZERO readers; the cell-length medians are copied
   into `weave_rest_pass._TARGET_BEATS` (a python table of a mined population — the index's
   "thresholds are data" clause), while `weave_dwell._REACH_SEMITONES = 12` comes from the dwell
   miner's REPORT (#0410: "303 holds") and was NEVER written to data — `tools/research/mine_sinfonia_dwell.py`
   has no `--write` and the slice folder holds only `weave_grammar.yaml`; the slice is stamped
   2026-08-03 (stale) and holds none of the four measurements the finding asks for. [2026-09-22:
   "ZERO readers" no longer holds — `weave_support.py` reads it (`GRAMMAR_PATH`, `598292435`) for
   the support role. `_TARGET_BEATS` and `_REACH_SEMITONES = 12` are still Python literals, the
   dwell miner still has only `--db`, and the file still has no `dwell:` section.]
6. Two further clocks live in the weave: march direction by half-bar-index parity
   (`weaver_search.py:111`), voice exchange by copy parity (`weave_episode.py:111`); plus
   `_MAX_MARCH_COPIES = 4` and the seeded model rotation. [2026-09-22: now `weaver_search.py:130`
   and `weave_march.py:49` — the copy parity moved into `weave_march.py` with `598292435`; both
   still live.] [2026-09-30, the parts core's WS (`nvoice_parts.md` S10.6 item 153): the direction
   parity is in `weaver_search._assemble`; `_MAX_MARCH_COPIES` moved to `weaver_search_steps` with
   `_next_chunk`, its one reader.] [Current: the direction parity sits in `weave_next_block.py:64`
   (and `weave_certificate.py:107`), the copy parity in `weave_march.py:51`; `_MAX_MARCH_COPIES` is
   read by `_next_chunk` and `weave_march_copies`; the seeded rotation is
   `weaver_episode.march_candidates`' `seed`.]
7. The literal recapitulation has a code cause: exposition coordinates `("exp", k, breaths)` and
   development `("stmt", level, order, ...)` never meet in the novelty set, and level-0
   `statement_candidates` walks the orbit in the exposition's order.
8. The quantified root, measured on the committed anchors: the three BODIES (bars 1–26) carry ONE
   sharp in 1,766 notes; the whole pieces 4 sharps in 2,029 notes, 3 of them in the Am anchor's
   appended close — while each plan's grid holds `V/V`, `V/v`, `V/bVII` pivots at the seams: planned,
   never sounded.

**Responsibility:** (1) the sinfonias' Step 0 — the four measurements and the regenerated grammar,
read as data; (2) the station KEY — every woven pitch minted from the plan's grid slot at its onset
(key scale + `raised_natural_pcs`), the note's `local_key` from the slot; (3) the seam SOUNDED — a
candidate over a pivot slot is admitted only if it states the pivot's raised pitch class; (4) the
marches FOLLOW the planned roots (the parity clocks and the copy ceiling retired); (5) the
recapitulation by W2's combination, and the exposition in the novelty set; (6) the gate reads the
grid on the woven path; (7) the repro, the finding, the docs.

**Prerequisites:** W1–W3 on `master` (the plan's causes, the ledger's combinations, the seam grades
reach `plan.entries`, `plan.episodes`, `plan.harmonic_grid`); S0's tools; the corpus frozen. W4
landed or not (§7 is independent).

**Depends on:** `weave.weaver_key`, `weave.weave_place` (80/80: NO statement added; a new sibling.
[2026-09-30: below the cap since the parts core's W deleted `place_stack`, `nvoice_parts.md` S10.6
item 143; re-measure before relying on the headroom.]),
`weave.weave_note`, `weave.weaver_search` (75/80. [2026-09-30: 79/80 at the parts core's W; well
below since its WS moved `Unplaceable`, `_end`, `_next_chunk` and `_MAX_MARCH_COPIES` to
`weave.weaver_search_steps`, `nvoice_parts.md` S10.6 item 153; re-measure before relying on the
headroom.]), `weave.weaver_station`, `weave.weaver_exposition`,
`weave.weaver_episode`, `weave.weave_episode`, `weave.weave_entry` (`entry_notes` — the minting site
of statements and inversions), `weave.weave_stretto` (`stretto_notes` — the minting site of
strettos), `weave.weaver_tables` (`admissible`), `weave.weave_dwell`, `weave.weave_rest_pass`,
`weave.weave_gate`, `driver_pipeline._gate_and_score`, `driver_weave`, `common.domain_harmony`
(`HarmonicGrid`, `HarmonicSlot`), `theory.harmony_scale` (`parse_key`, `MAJOR_SCALE_ST`,
`MINOR_SCALE_ST`, `diatonic_pos_to_midi`), `episode.render_certified_chord._slot_stated` (pattern),
`tools/research/mine_sinfonia_dwell.py`.

**Name map (re-read against the code 2026-12-07).** The sections below keep the names of 2026-09-18;
a reader following them into `src/` finds: `weaver_search._clean_with` is gone, and
`weaver_search._try` commits the first candidate whose SOUNDED block (`as_heard`) adds no hard fault
(`weave_window_faults.added_faults`), with no backtracking — a block no candidate passes asserts (plan_execute.md S7.3);
`_weave_body_substituting` is gone too: `driver_weave` takes the first subject whose certificate
covers its own plan (`plannable`) and weaves it once, so no subject is substituted after the weave
(his R17, 2026-10-05); `stretto_candidates` is `weaver_station_stretto.planned_stretto_candidates`
(the planned stretto or none, his R2/R3/R19); `episode_notes` lives in `weave.weave_march`; the
tonal-answer repair functions (`tonal_answer_ficta` and its memo) are retired, the name surviving
as the `Deviation.TONAL_ANSWER_FICTA` record. §4's "where the refusal lands" and §9's substitution
count therefore read against that executor.

---

## 1 · Scope

### 1.1 In scope

The station pitch path; the seam-stated gate; the march plan; the recap coordinate; the gate's grid;
the mined data reader; the four measurements; the E008 doc fix; the repro; tests; docs.

### 1.2 Out of scope, deliberately

- The downbeat-coincidence texture (22 of 28 downbeats attacked by all three) and ties over the bar
  line: MEASURED here (§2), designed later — a drawn per-bar decision needs the planner's RNG and a
  plan field; it is filed as its own finding from W8's numbers, not built.
- (Superseded for planned strettos by his R19, `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S25: the plan's lead, any follower.)
- The stretto voice rule (`stretto_candidates` fixes bass-leads/treble-follows/inner-dwells
  regardless of `entry.lead_voice`): the reference's choice; changing it is an ear question, named
  in the finding. [2026-09-30, the parts core's W: the rule is stated once, by FUNCTION,
  `weave_stretto.stretto_parts` — the foundation leads, the first part follows, the part between
  them in the vertical order dwells — no longer on indices; still regardless of `entry.lead_voice`,
  which is T1's per-station role plan (`nvoice_parts.md` S10.6 items 140, 142, 148).]
- The weave's register (a consumer; W5 and the register campaign).
- The checker's 3-voice rules (`nvoice_checker_rules.md`, spec-only).
- The close (the shared appended close, design point 6).

---

## 2 · Step 0 for the sinfonias

The S0 tools run over the `sinfonias` slice (`tools\analyse.cmd --catalog BWV --numbers 787,...,801
--genre sinfonia --name sinfonias` then T3/T4/T5 with `--slice sinfonias`; T3's census generalised
to N actuators where it counts `all_attack_downbeats` — the share of downbeats on which every sounding
voice attacks — and `held_through_barlines` — the share of bar lines with at least one voice sounding
through; both new fields on `BeatCensus`, must-rejects on a 3-voice authored bar). Then:

- `tools\research\mine_sinfonia_weave.py --db corpus\canonical.db --write` regenerates `weave_grammar.yaml`
  on the frozen DB (the stamp advances); the tool gains the departure read: per movement, the bars
  where the sounding pitch set leaves the home scale, the accidental's degree relative to the local
  key the T4 cadence read assigns, and the device (an applied dominant's leading tone / a minor
  leading tone / a passing chromatic) — output `key_departures` in the same file.
- `tools\research\mine_sinfonia_dwell.py` gains `--write`, emitting a `dwell:` section (the octave reach that
  "303 holds" — the exact quantity `weave_dwell` reads, with its population) into
  `data/mined/sinfonias/weave_grammar.yaml` (or a sibling file the reader names): the artefact must
  EXIST before any reader exposes the reach — a reader defaulting a missing key is the L021
  fallback.
- `src/weave/weave_grammar_data.py` (new): `load_weave_grammar() -> WeaveGrammar` reading the
  file once (module-level cache keyed by path), exposing `target_beats: dict[int, Fraction]` (the
  per-role cell-length medians, `chop.cell_length_beats`) and `reach_semitones: int` (the `dwell:`
  section); it REFUSES a file lacking `chop`, `rest_grammar` or `dwell`, naming the regenerate lines.
  `weave_rest_pass._TARGET_BEATS` and `weave_dwell._REACH_SEMITONES` become reads of it (the index's
  "thresholds are data" clause). [2026-09-30, the parts core's W: `_TARGET_BEATS` is keyed by the
  tessitura ROLE (`weave_parts.TESSITURA_ROLES`: treble, inner, bass, the file's own keys), and each
  part takes its role's target by its place in the vertical order (`WeaveParts.tessitura`), so
  `target_beats` is keyed by role, not by voice index (`nvoice_parts.md` S10.6 item 142).] The
  slice name is an argument of the tools and a constant of the sinfonia's genre YAML (`weave_grammar: sinfonias`, registered in `brief_keys.py`), never a python
  literal (M010).

The numbers into the campaign doc §3 (a new item 12: the sinfonias' departures, run lengths,
all-attack downbeat share, held-through share) before any code below.

---

## 3 · The station key — `src/weave/weave_station_pitch.py` (new)

**Root.** `level_for_key` folds the key root's LETTER to a diatonic step; `weave_place._scale(home)`
mints every pitch from the home scale (natural minor); `to_notes` stamps `local_key = home` on every
note. Every station is a MODE of the home scale.

```python
def slot_at(*, grid: HarmonicGrid, onset: Fraction) -> HarmonicSlot          # the slot containing onset; asserts one exists
def station_midi(*, pos: int, slot: HarmonicSlot) -> int
    """root_pc, mode = parse_key(key=slot.local_key); scale = MAJOR_SCALE_ST if mode == "major" else
    MINOR_SCALE_ST (as weave_place._scale; theory.harmony_scale has no key_root_pc/scale_of);
    diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale), raised by one semitone when its
    pitch class is in slot.raised_natural_pcs (the grid's warrant for the raised degree: the minor
    leading tone, the applied dominant's third). The ONE chromatic channel."""
def realize_line_in_grid(*, line: WeaveLine, grid: HarmonicGrid, seat_octave: int, level: int, voice: int,
                         onset: Fraction, role: str, prov: str, ficta=None, drop_head=0, drop_tail=0) -> list[Placed]
    """weave_place.realize_line's twin: the same positions, each note's midi from station_midi at ITS
    onset's slot, each Placed carrying the slot's local_key. `level` is the diatonic transport the
    tables certified (unchanged: certification is degree-relative, a transposition keeps every
    interval); the KEY is the slot's."""
```
- `Placed` gains `local_key: str = ""` (a DEFAULT: `Placed` is frozen with no defaults and four
  constructor sites — `realize_line`, `place_stack` (deleted at the parts core's W, 2026-09-30,
  `nvoice_parts.md` S10.6 item 143), `dwell_note`, `weave_frame._tone_placed` — and
  §12 forbids a statement in `weave_place.py`; a keyword added to an existing multi-line `Placed(...)`
  call is not a statement, and the E008 carve-out compares the `Note` surface, not `Placed`);
  `weave_note.to_notes(placed, key)` stamps `placed.local_key or key` (the `key` parameter is then
  the frame path's default and is documented so).
- The MINTING SITES switch to `realize_line_in_grid` / `station_midi`: `weave_entry.entry_notes`
  (through which `statement_candidates` and `inversion_candidates` mint), `weave_stretto.stretto_notes`
  (`stretto_candidates`), `weaver_exposition._exp_step`, `weave_episode.episode_notes` and
  `weave_dwell.dwell_note`; the candidate generators only pass the complex. `dwell_candidates` reads
  the slot's scale and `chord_pcs` (a chord tone of the SLOT, not of "the sounding copy" re-derived
  from degrees). The grid reaches them through `WeaveComplex` — a `grid: HarmonicGrid | None` field,
  `None` only on the frame/prototype path (`weave_plan.compose_example_a`, `weave_frame.realize_frame`,
  the A/B/C frames), which keeps `realize_line` and the E008 carve-out test byte-unchanged.
- **Levels.** With the key transported, `level_for_key`'s fold is no longer the station: the
  station's level is the REGISTER fold only (`0` or the octave-equivalent the seat needs). The level
  axis is GONE, so `transposition_levels` / `level_feasible` / `_levels`' substitute deltas and their
  memo are retired — on that ground alone, NOT on "clean by construction": a statement minted with a
  slot's raised pitch class is not an interval-preserving image of the certified home statement (a
  raised 7 in one voice against a natural 7 or a 6 in another is a vertical never certified), so
  `_clean_with` (plus §4's gate) stays the SOLE authority and a station may have NO clean candidate
  at its key — a dead end that backtracks, then pool substitution (§4); those refusals are counted in
  §9's matrix. The tonal-answer table goes WITH the levels: the woven exposition states the subject at
  level 0 in every voice with no ficta (`_exp_step` passes none) — there is no tonal answer in the
  weave today — and `tonal_answer_ficta` / `_answer_repair` / `_compute_repair` / `_REPAIR_MEMO` /
  `_ANSWER_ALTS` are called only from the development levels, where they always yield `{}` at level 0:
  retired in the same commit (or a non-zero-level path is kept deliberately and the spec says which).
  Two live consumers of the retired names must change in the same commit: `weaver_tables.admissible`
  (calls `transposition_levels` and `level_feasible`; re-based on the new station key or retired
  with its Step-0 contract — it is not called by the realizer) and
  `tests/weave_realizer_test.py` (imports `transposition_levels` at module level and asserts it in
  `check_transposition_table_and_sequence_models_are_nonempty`: without the edit the whole test
  module fails at import and §10's "unchanged and green" checks cannot run). `statement_candidates`
  iterates the orbit at the station's own key. `weaver_algorithm.md` §4 records why.

---

## 4 · The seam sounded — a stated-pivot gate

> **STATUS 2026-09-22 — the MINT half is BUILT; the gate below is NOT, and is still owed.**
> `src/weave/weave_alteration.py` (new, #0411 fifth pass) sounds the raise on every drawn block:
> `weaver_search._try` hands each candidate to `theory.grid_harmony.spell_lines` — the engine's one
> raise component — **before** `_clean_with` gates it, so a raised vertical is certified rather than
> smuggled past the certificate. The station key stays per block, the alteration is per note; the
> design is `weaver_algorithm.md` sec 2.5a. Measured on four sinfonias, all 0 errors: distinct
> pitch classes 9/8/9/10 → 9/**10**/9/**11**, and `monotone_pitch_field` stops firing on the
> finding's own repro seed (C/1002, 8 → 10). Two things this did NOT do, both measured rather than
> assumed: a minor station whose dominant the planner spells `v` (C/1000 and C/1002's `Dm`) carries
> an EMPTY warrant and still sounds no leading tone — that is a planner item, not a weave one; and a
> warranted half-bar that happens to contain no note of the warranted pitch class raises nothing
> (C/1004: all four of its warranted half-bars, so the piece is byte-identical).
>
> What remains below is the **gate** — "certify what you deploy" — which would make a station whose
> material never touches the raised degree *refuse* rather than sound natural. It is unchanged by
> the mint and must not be assumed built.
>
> [Later 2026-09-22: the minor-`v` planner item is BUILT — L010 amended, a minor key area's dominant
> raises unconditionally (`0f48e1c17`, `harmonic_planner_resolve._should_force_dominant`), and the
> melodic 6th stepping into it is licensed by L010's checker clause (`aefeefb1b`). Bob on C/1002
> after it: one C♯ in bars 13-17 against roughly eighteen C naturals, *"the stretch is modal and
> unled"* — the warrant is built, the statement is this gate's. #0411's leading-tone question is
> discharged by E011's ear exception (`4680697a4`; `algorithmic_fingerprints.md` §5.1, closing
> paragraph). The gate is still not built.]
>
> [2026-09-23: the gate was **BUILT, CONFIRMED AND EAR-REFUSED, then reverted** (`4e98fae2e` and the
> commit after it; #0411; `weaver_algorithm.md` sec 2.5b). Measured first
> (`tools/research/probe_station_dominant.py`): the PLAN's dominant density is inside Bach's range (minor
> stations 7/46 half-bars against his 23/159), the STATEMENT is not (leading tone attacked in 4/46
> half-bars against his 72/218). Built as the run's LEADING TONE (not every raised pc), per RUN of
> adjacent slots, MARCHES only; it made all 24 body runs of four sinfonias sound their leading tone
> at 0 errors. Blind Bob refused the piece it moved most: the forced march's register collided in
> three of the four places he names. **Do not rebuild it before §5's register-bounded copies**: a gate
> that obliges a march to state a pitch obliges the search to take whatever march does.]

The plan's seam slot (W3: `HarmonicSlot.seam_grade != ""`, the applied dominant `V/x` with its
`raised_natural_pcs`) is planned and, until the mint above, never sounded, because the weave's cells
touch the raised degree only by accident. **Gate:** in `weaver_search._clean_with`'s window, a candidate block whose span
covers a slot with `raised_natural_pcs` non-empty is admitted only if the block's realised pitch
classes include every pc of that set (`weave_seam_gate.states_pivot(*, block, slot) -> bool`, new
module) — "certify what you deploy" (L030), the weave's sibling of
`episode.render_certified_chord._slot_stated`. **Where the refusal lands** (after §3, the level
substitutes no longer exist): a gate inside `_clean_with` runs AFTER a candidate is drawn, so a
station whose material never sounds the raised degree yields a `None` dead end that backtracks
through every earlier block (the #0376 enumeration), then `weave_itinerary` returns `None` and
`_weave_body_substituting` substitutes the SUBJECT — it never produces `Unplaceable`, which fires
only when the novelty-blind stream is empty. The fallback is therefore: the orbit / breath /
displacement variants at the station's key → the march's every model → backtracking → pool
substitution. If the session wants the #0376 short-circuit instead, the stated-pivot test must run
inside the fixed station's candidate stream (before drawing), and the spec's §12 "the substitute must
remain" then means the plain statement at the SAME station key. Never a silent modal seam. The trace
gains `L3 Weave bar N station <key> <coordinate>` per placed block
(`tracer.trace_decision`; the woven body writes no `L3` today) and `L3 Weave seam bar N states
<pcs>` at each pivot.

---

## 5 · The marches follow the plan — `src/weave/weaver_march_plan.py` (new)

**[2026-09-23: this section also lifts W3's woven cap.]** Until the weave draws against the grid, the
woven sinfonia stamps every W3 seam `light` (charter §5.1 item 18; `SeamGrade.woven`, whose `stamp`
is always `light`): a graded first half reached the woven surface only as a respelling in a drawn
block (sinfonia C/1000 bar 23, *"bass leaps a tritone"*). When this section lands, the cap goes with
it -- `imitative.build_spans` stops passing `woven=True` -- and the confirming compose re-reads the
sinfonia's graded seams.

**Root.** `direction = -1 if int(onset / half) % 2 == 0 else 1` (half-bar parity, L028),
`(exchange and c % 2 == 1)` (copy parity), `_MAX_MARCH_COPIES = 4`, the seeded rotation.

- **The carrier:** `weaver.weave` passes only `entries` and `body_bars` today;
  `weave_itinerary(*, cx, entries, body_bars, episodes=plan.episodes)` threads the episodes to
  `_assemble` (or a `WeaveComplex` field beside `grid`). A chunk's onset is the previous block's
  REAL end, which need not coincide with an `EpisodeSpec.start_bar`, so the index rule is explicit:
  the episode covering the chunk's onset, `k = (onset − (ep.start_bar − 1) * bar) / half`; a chunk
  starting before its episode or running past it reads the roots of the slots it actually covers
  (from `cx.grid`, which carries the same roots as `harmonic_progression`); a chunk covering no
  episode (the gap before the first development entry) marches on the grid's roots likewise — the
  grid is the one carrier of roots at every onset, `harmonic_progression` its planner-side source.
- The march's copies take their transport from those roots: copy `c` at half-bar `k` is transported
  by `root_k − root_0` (the roots' diatonic steps; W6's sequence interval is stamped as
  `transposition_interval` and the roots follow it), so the cell pair states the planned root motion
  (`weave_dwell` reads the slot's `chord_pcs` for the dwell). **Certification:** `sequence_models`
  certifies a `(top, bot, direction)` model only over UNIFORM stepping (`level = direction * c`) and
  `ordered_models` filters by that direction, while the plan's roots are a grammar walk with
  `max_root_run=1` (falling fifths etc., not uniform steps): the delta sequence `root_k − root_0` is
  a transport the model table never certified. Under W8 the GATE alone certifies a march;
  `sequence_models`' uniform certification becomes a pre-filter only, and `ordered_models` is keyed
  by the episode's delta sequence (memo key extended in `_models`) — one table per progression
  shape. `copies` = the episode's half-bar count, bounded by the register (`seatable`) —
  `_MAX_MARCH_COPIES` deleted; the parity clocks deleted; `direction` derived from the roots' sign.
  The exchange of the outer pair: `EpisodeSpec.exchange_at` is a REPETITION index (W6 owns it via
  `episode_renderer_v2.md` §5; W1/W2 never touch it) and the march's copies are half-bar copies, so
  the map is stated once — `copy_index = exchange_at * (statement_span / half)` — or the panel's
  exchange is read from W2's `ExhibitionLedger.exchange_for_panel`; else at the model's midpoint (the
  reference's shape, documented).
- The model order (`ordered_models`) stays M1-first; the seeded rotation becomes rotation by the
  episode's index in the plan (`ep.device` and its ordinal), deterministic and plan-keyed, L028-marked
  as a plan coordinate, not a bar clock.
- `_assemble`'s chunking (`_next_chunk`) stays end-anchored on the next entry.

---

## 6 · The recapitulation returns — coordinates and the combination

- `weaver_exposition` registers each exposition step's order in the SAME coordinate space as the
  development: the novelty set receives `("stmt", 0, order_k, _bkey(breaths), ())` beside
  `("exp", k, breaths)`, with `order_k[entries[k − i].lead_voice] = i` for `i in 0..k` exactly as
  `_exp_step` seats line `i` in voice `entries[k − i].lead_voice`, `_bkey` the sorted `(v, h, t)`
  tuple the development writes, and `()` (what `_dkey(None)` returns — a literal `0` there would never
  equal a development coordinate and the fix would be inert). Only the LAST exposition step is a
  full-complex statement with an order entry for every voice; earlier steps carry fewer lines and
  have no colliding coordinate. So a level-0 development statement in the exposition's order is `used`.
- `statement_candidates` honours `EntrySpec.combination` (W2's ledger). A `Combination` carries
  kind / offset (a stretto delay) / interval — NO voice assignment: the voice is `EntrySpec.lead_voice`
  (already the orbit filter). When the plan names the peroration's combination, the station's
  candidate stream starts from that combination's kind: an inversion via `inversion_candidates`; a
  stretto via `stretto_candidates` with `stretto_entries(cx, level)` FILTERED to the ledger's
  `offset` — an offset outside `weave_stretto._DELTAS` is probed explicitly, or the ledger's delay can
  never be found in the table; an exchange interval maps to the orbit order that exchanges the outer
  pair's lines. Deploy-or-substitute kept: the plain statement follows as today (retired by his R1, 2026-10-05: a device station yields its device or nothing, plan_fidelity_spec.md S22). The last entry
  therefore sounds W2's best combination, not the exposition's seating.

---

## 7 · The gate reads the grid

`driver_pipeline._gate_and_score(..., woven=True)` passes `harmonic_grid=plan.harmonic_grid`; the four
grid checks (`_check_chromatic_warrant`, `_check_cross_relations`, `check_chord_stated`,
`check_rooted_arrivals`) run on the woven piece. `unwarranted_chromatic` is an ERROR kind: every woven
pitch is minted from its slot's scale and raised set (§3), so the count is zero by construction —
E010 holds; `chord_not_stated` and `unrooted_arrival` are warnings and are reported (a warning
count per cell in the matrix; a cell whose rate exceeds the inventions' is a finding, not a tune).
`check_span_boundary=False` stays (one continuous body). `weave_gate.gate_faults` is unchanged
(`PAIR_GATE_HARD_KINDS`; W4's `beat_octaves` stays out of the weave's veto — ruled priced, and the
weave has no price; its per-piece count is read at the piece gate against T3's ceiling for the
sinfonias). [Current: `gate_faults` itself is unchanged, and beat octaves reach the weave through
`weave_veto` (the shadow veto) and `weave_ep_join` (the join price), extraction item 3.] The
`_gate_and_score` docstring ("a modal journey ... the grid is passed as None") is
rewritten to the truth.

---

## 8 · The E008 doc fix and the finding

- `weaver_algorithm.md` §12: the byte-identical regression text is replaced by the read-fresh
  protocol (re-compose an unpinned seed; Bob blind; Chaz reads the trace against the plan); the
  internally inconsistent RETIRED/re-run entries reconciled in one dated paragraph.
- `unified_close.md` "Regression anchors": same.
- `#0411`: Repro rewritten (§9), Coverage updated (anchors retired), and on close `disposition:
  implemented` with `## Resolution` naming the station pitch, the stated pivot, the plan-keyed march,
  the recap, the gate; the two out-of-scope textures (§1.2) filed as their own findings with W8's
  measured numbers.

---

## 9 · The repro and the predictions

Repro (unpinned):
```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 --no-pdf --mechanical --out output\w8_c1000
```
- Before: the `.note` body carries 0 accidentals; the trace's `L2h Harmony` pivots at the seams;
  the checker 0 errors.
- After: the body carries the raised pitch classes of every pivot slot at that slot (F♯ at the `V/V`
  seam into G, C♯ at `V/v` into Dm), and G♯/F♯ per the minor stations; the checker 0 errors,
  `unwarranted_chromatic` 0, `chord_not_stated` warnings counted; every march's copies state the
  planned roots (read the slots against the notes at each half-bar); the last entry's coordinate is
  W2's combination, not `("stmt", 0, <exposition order>)`; the trace carries `L3 Weave` lines.
- Am/1000: the minor stations sound the leading tone where the grid raises it; the natural-minor
  descent stays where it does not.
- Matrix: sinfonia cells error-clean before/after (never worse); the number of subject
  substitutions recorded per cell — `_weave_body_substituting` exports no counter; the datum is the
  `.brief`'s `draw_offset` (the attempts taken), and W8 adds an `L1 Subject` substitution-count trace
  line beside it — a cell exhausting the frame's pool under the stated-pivot gate is a stop (the gate
  or the pool, not a retry).

---

## 10 · Tests

- `tests/weave_station_pitch_test.py` (new): `station_midi` raises the leading tone in a slot with
  `raised_natural_pcs`; a G-station note from a C home is F♯ where the degree is the 7th; a slot with
  an empty raised set mints the natural; must-reject an onset outside every slot.
- `tests/weave_seam_gate_test.py` (new): a block covering a pivot slot without its raised pc is
  refused; one with it admitted; a block over a non-pivot slot is not gated.
- `tests/weaver_search_test.py`: a station whose planned key is sounded (the notes' `local_key` =
  the slot's; the pcs inside the station's scale) — must-pass; a home-scale-only transport over a
  pivot slot — must-reject; the march copies transported by the planned roots.
- `tests/weave_realizer_test.py`: its module-level import of `transposition_levels` and
  `check_transposition_table_and_sequence_models_are_nonempty` change with §3's retirement (else the
  module fails at import); `check_frames_reproduce_the_demonstration_note_for_note` UNCHANGED and
  green (the frame path keeps `realize_line`); `check_woven_reference_frames_are_audition_fit` green;
  a new check that a woven surface over a grid with pivots carries the raised pcs at the pivot bars.
- `tests/weave_dwell_law_test.py`: the dwell is a chord tone of the SLOT (a slot whose chord excludes
  the old "sounding copy" tone refuses it).
- `tests/driver_weave_test.py`: the stand-in passes a plan with a grid (today `plan=None`).
- `tests/weave_grammar_data_test.py` (new): the reader refuses a file without `chop`/`rest_grammar`
  keys; `target_beats` equals the file's medians; the rest pass reads the data (a changed file changes
  the target).
- `tests/mine_sinfonia_weave_test.py`: the departure read on authored rows.
- `tests/piece_checker*_test.py`: no new kind; the grid checks' existing fixtures suffice.

---

## 11 · Gate and docs

The index matrix (sinfonia cells); the tests above; lawcheck `--new-only`; M008 measured directly on
`weave_place.py` (no growth), `weaver_search.py` (the direction/chunk logic moved out; the chunk
arithmetic, `_next_chunk`, is already in `weaver_search_steps` since the parts core's WS, 2026-09-30), the new
modules; Bob blind on C/1000 and Am/1000 whole pieces; Chaz reads `L3 Weave` against the grid; **the
operator's ear on whole pieces before merge** (a wind-trio render per `weaver_algorithm.md` §12's
consort recipe and the harpsichord condition). Docs: `weaver_algorithm.md` §3 (form AND harmony from
the plan), §4 (the retired level tables, the station pitch), §6.2, §7, §9 pitfall 2, §12 (E008);
`weave_realizer_wiring.md` §2, §4.3 (`level` = register fold; the key is the slot's), stale refs;
`weaver_implementation_plan.md` banner (W8 supersedes the diatonic-level station);
`weave_solution_from_fable.md` §2 Step 2 (a station is a KEY); `nvoice_weave_realizer.md` §2/§5/§6/§7
(the module map: `weave_grammar_data`, `weave_station_pitch`, `weave_seam_gate`,
`weaver_march_plan`; `weave_cadence` gone); `nvoice_weave_grammar.md` §3.3 (outcome pointer);
`harmonic_grid.md` (the woven entry row: the weave now sounds the grid); `entry_harmony_reads_lines.md`
§4 (W8 is that design); `tracer.md` (the `L3 Weave` lines); `piece_checker.md` (it has no woven
passage today: ADD a woven row — the four grid checks now run on the woven surface; only the R016
span-boundary check stays exempt, `check_span_boundary=False`); `driver_pipeline.py`, `weaver.py`, `weave_realise.py`,
`woven.py`, `weaver_key.py`, `weave_place.py`, `weave_rest_pass.py`, `weave_dwell.py` docstrings;
`data/mined/sinfonias/weave_grammar.yaml` header; `sinfonia.yaml` comments (`weave_grammar:`, the
seams sounded); `algorithmic_fingerprints.md` §0 (the sinfonia cells), §2 R1 (round robin, not
seed-varied), §3 item 12, §4 W8 (the settled design), §9; `src/weave/_readme.md` (NEW — still to
write; `src/weave/` holds 116 modules).

---

## 12 · Hard stops

- A pitch minted from the home scale for a note whose slot names another key.
- A seam passed silently (a modal transport admitted over a pivot slot).
- A statement added to `weave_place.py`; `realize_line`'s contract changed (the carve-out test).
- A clock (parity, index) surviving in the march; a threshold copied from the mined file into code.
- A device refusing the PIECE (the substitute must remain).
- The one confirming compose per cell; a surprise is a stop.
