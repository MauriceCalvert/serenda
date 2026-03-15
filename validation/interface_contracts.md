# Interface Contract Audit

Produced: 2026-03-10
Updated: 2026-03-11 (all 19 original gaps resolved; 3 new gaps from L025 cascade)
Method: exhaustive trace of every boundary between specs in `docs/Tier3_Specs/`.
For each boundary: the data structure that crosses it, stated invariants, and gaps.

**Gap classes:**
- **HARD** — invariant cannot be stated; the design is underspecified and an
  implementation will have to invent a choice. Resolution required before coding.
- **INCON** — two specs describe the same thing differently. One is wrong.
- **MISS** — an invariant exists and is obvious but is not written down anywhere.
  No design decision required; just add it to `domain.md` or the relevant spec.

**Status markers:**
- **RESOLVED** — gap closed; resolution applied to the relevant spec(s) before first stub.
- **OPEN** — gap not yet closed; implementation blocked.

---

## B01 — `planner.py` → `key_planner.plan_key_journey`

**Data crossing:** `list[tuple[int, str]]` — (bar, key) pairs.

**Stated invariants:**
- Sorted ascending by bar.
- First entry is always `(1, root_key)`.
- All bars are 1-based.

**MISS B01a — last area extent not stated.**
The list has no "end bar" in each tuple. Downstream callers (`cadence_planner`,
`episode_planner`) must infer that the last key area extends to `total_bars`. This
is implied but never written as an invariant on the list.

**Status: RESOLVED (2026-03-11).** Added to `domain.md` invariants: "The last key
area in a key_journey list extends to `total_bars`: callers treat it as covering
all bars from its bar entry up to and including `total_bars`."

**MISS B01b — bars within bounds not stated.**
No invariant asserts that all bars in the list are in `[1, total_bars]`.

**Status: RESOLVED (2026-03-11).** Added to `domain.md` invariants: "All bars in a
key_journey list are in [1, total_bars]; every tuple `(bar, key)` satisfies
`1 <= bar <= total_bars`."

---

## B02 — `planner.py` → `arc_planner.plan_arc`

**Data crossing:** `DramaturgicArc`.

**Stated invariants:**
- `len(tension_curve) == total_bars`.
- `climax_bar` clamped to `[total_bars // 2, total_bars - 2]`.

**MISS B02a — tension values range not stated.**
No invariant asserts that all elements of `tension_curve` are in `[0.0, 1.0]`.

**Status: RESOLVED (2026-03-11).** Added to `domain.md` invariants: "All elements of
`FormalPlan.arc.tension_curve` are in [0.0, 1.0] (guaranteed by the piecewise
construction in arc_planner.plan_arc)."

---

## B03 — `planner.py` → `cadence_planner.plan_cadences`

**Data crossing:** `list[CadenceSpec]`.

**Stated invariants:**
- Final cadence is PAC at bar `total_bars - 1`.
- No two CadenceSpecs have overlapping bar ranges.
- `cadence_type` is one of {"PAC","HC","IAC","DC"} (domain.md invariant).

**MISS B03a — `CadenceSpec.bars` value not constrained in domain.md.**
`bars` is used in `renderer.py` and `_validate_coverage`; both silently accept
any positive integer.

**Status: RESOLVED (2026-03-11).** Added to `domain.md` invariants:
"`CadenceSpec.bars` in {1, 2}."

---

## B04 — `planner.py` → `entry_planner.plan_entries`

**Data crossing:** `list[EntrySpec]`.

**Stated invariants:**
- First entry at bar 1.
- All exposition entries have `treatment == "statement"`.
- `register_fits(pair, spec, scoring)` is True for every spec.

**HARD B04a — `EntrySpec.register` key set undefined.**
`EntrySpec.register: dict[int, tuple[int, int]]`. No invariant states which
voice indices are present as keys.

**Status: RESOLVED (2026-03-11).** Added to `domain.md` invariants:
"`EntrySpec.register.keys() == {EntrySpec.lead_voice} | {active CS voice indices}`
where 'active' means the voice produces notes in this entry. For the current
implementation (one CS per entry), this is exactly two keys." Also documented in
`entry_renderer.md` active-voice derivation step.

**MISS B04b — `EntrySpec.delay` invariant not in domain.md.**
The relationship `delay is None iff treatment != "stretto"` is tested but not
stated as an invariant.

**Status: RESOLVED (2026-03-11).** Added to `domain.md` invariants:
"`EntrySpec.delay is None` iff `EntrySpec.treatment != 'stretto'`."

---

## B05 — `planner.py` → `episode_planner.plan_episodes`

**Data crossing:** `list[EpisodeSpec]`.

**MISS B05a — `EpisodeSpec.from_key` / `to_key` relationship to key_journey.**
No invariant states that `from_key` equals the key active at `start_bar` per the
key_journey, or that `to_key` equals the key active at `start_bar + bars - 1`.

**Status: RESOLVED (2026-03-11).** Added to `domain.md` invariants:
"`EpisodeSpec.from_key` equals the key active at `EpisodeSpec.start_bar` in the
key_journey. `EpisodeSpec.to_key` equals the key active at `EpisodeSpec.start_bar
+ EpisodeSpec.bars - 1` in the key_journey."

**HARD B05b — from_key/to_key undefined when gap spans a key change.**
`plan_episodes` says "Determine from_key and to_key from the key journey at that
bar." Unspecified: if a gap spans a key change within it, which key is `to_key`?

**Status: RESOLVED (2026-03-11).** Stated explicitly in `episode_planner.md` and
`domain.md` invariants: "`to_key` is the key active at the gap's last bar
(i.e. `start_bar + bars - 1`); intermediate keys within a multi-bar episode are
not tracked."

---

## B06 — `planner.py` → `renderer.py` via `FormalPlan`

**Data crossing:** `FormalPlan` (frozen dataclass).

**Stated invariants (domain.md):**
- Every bar from 1 to `total_bars` is covered by exactly one section.
- `len(arc.tension_curve) == total_bars`.

**HARD B06a — coverage validation precondition is unprovable.**
`FormalPlan` carries no validation flag. A manually constructed FormalPlan
that skips `_validate_coverage` will produce overlapping notes with no
diagnostic.

**Status: RESOLVED (2026-03-11).** `FormalPlan` now carries
`coverage_validated: bool`, set only by `_validate_coverage`. `renderer.render`
asserts `plan.coverage_validated is True`. Manually constructed plans default
to `False`; confirmed in `domain.md`.

---

## B07 — `renderer.py` → `entry_renderer.render_entry`

**Data crossing:** `(spec, pair, scoring, is_answer, prior_notes)`.

**MISS B07a — `prior_notes` may contain any voice, including voices not in
this entry.** No invariant constrains `prior_notes.keys()`.

**Status: RESOLVED (2026-03-11).** Documented as a precondition in
`entry_renderer.md`: "keys are any subset of `range(voice_count)`; missing keys
mean the voice has not yet produced any notes and the register-centre fallback
applies in `degrees_to_midi`." Note: the `degrees_to_midi` reference in this
precondition is now stale under L025 (see B18 below).

---

## B08 — `renderer.py` → `episode_renderer.render_episode`

**Data crossing:** `(spec, pair, scoring, bar_length, prior_notes)`.

**HARD B08a — register for episode notes is unspecified.**
`render_episode` must call `degrees_to_midi`, which requires
`register: tuple[int, int]`. `EpisodeSpec` has no register field. No spec
states what register is passed to `degrees_to_midi` within `render_episode`.

**Status: RESOLVED (2026-03-11).** `EpisodeSpec` now carries
`register: dict[int, tuple[int, int]]`, populated by `episode_planner` from
`arc_planner.register_target` at the episode's start bar. `episode_renderer`
uses `spec.register[voice]` as the sole source of register; no fallback to
instrument sounding range. Confirmed in `episode_renderer.md` "Register source"
paragraph.

Note: `spec.register` currently supplies a range `(min_midi, max_midi)` for
proximity-based octave selection. Under L025, range-based octave inference is
forbidden. The resolution above is therefore partially superseded — `EpisodeSpec`
must be further updated to carry explicit octaves, not bounds. See B17.

---

## B09 — `renderer.py` → `cadence_renderer.render_cadence`

**INCON B09a — `prior_notes` parameter mismatch.**
`renderer.py` passes `prior_notes` to `render_cadence`; `cadence_renderer.md`
signature omits it. An implementation following `cadence_renderer.md` will
TypeError when called from `renderer.py`.

**Status: RESOLVED (2026-03-11).** `cadence_renderer.render_cadence` signature
updated to include `prior_notes: dict[int, Note]`. Octave continuity threading
documented. Note: the octave-continuity purpose of `prior_notes` is now in
conflict with L025; see B18.

**HARD B09b — cadence register ignores arc and prior_notes.**
`cadence_renderer.render_cadence` derives register from the scoring instrument's
sounding range — a static value unrelated to the arc's register targets.
Consequence: cadence notes may jump octave relative to the preceding section.

**Status: RESOLVED (2026-03-11).** `cadence_renderer.md` now states the register
source explicitly; `prior_notes` threading is documented for octave continuity.
The `arc_planner.register_target` reference in step 3 of `cadence_renderer.md`
is the register source at the cadence bar. However, `render_cadence` does not
receive `arc`; this inconsistency is an INCON under L025 — see B18.

---

## B10 — `entry_renderer` ↔ `episode_renderer` (shared `degrees_to_midi`)

**HARD B10a — `episode_renderer.render_episode` calls `degrees_to_midi`
with no register source.**
Same root as B08a: `render_episode` had no mechanism to supply a register.

**Status: RESOLVED (2026-03-11).** Resolved jointly with B08a: `EpisodeSpec.register`
is the source. Note: partially superseded by L025; see B17.

---

## B11 — `entry_renderer.apply_treatment` for stretto

**HARD B11a — stretto imitating voice construction path unspecified.**
`render_entry` generates `cs_notes` from `pair.cs_degrees` unconditionally before
calling `apply_treatment`. For stretto, the imitating voice must play the subject
delayed — not the CS. The construction path was not described.

**Status: RESOLVED (2026-03-11).** Stretto special-cased in `render_entry` before
`apply_treatment` (step 5 in `entry_renderer.md`): imitating voice is a
time-shifted copy of the subject, re-placed into the CS voice register via
`degree_and_octave_to_midi` using `spec.octaves[cs_voice]`. `apply_treatment`
performs identity for stretto (shift already applied). B16 cascade applied.

---

## B12 — `episode_renderer.transpose_fragment` return type

**INCON B12a — function signature and description contradict.**
Signature: `-> list[int]`. Description: "Returns `list[tuple[int, int]]`."

**Status: RESOLVED (2026-03-11).** Signature corrected to
`-> list[tuple[int, int]]` in `episode_renderer.md`. Confirmed by unit tests
`test_transpose_fragment_up_one` and `test_transpose_fragment_wraps`.

---

## B13 — `validate_pair` duplication across `planner.py` and `subject_library.py`

**INCON B13a — two modules define `validate_pair` with different bodies.**
L017 (single source of truth) violated.

**Status: RESOLVED (2026-03-11).** Structural checks (items 1–15) moved to
`subject_library.validate_pair`. `planner.validate_pair` calls
`subject_library.validate_pair` as step 1, then adds only the post-mutation
consonance check (which requires plan context — the tonal answer applied at
render time in this key).

---

## B14 — `music_math.degree_to_pitch_class` vs `key_planner.degree_to_pitch_class`

**INCON B14a — same function declared in two specs with different sharpening APIs.**
`key_planner.md` version always sharpens. `music_math.md` version takes a flag.
L005 and L017 violated.

**Status: RESOLVED (2026-03-11).** `degree_to_pitch_class` removed from
`key_planner`; canonical implementation is `music_math.degree_to_pitch_class`.
Call sites requiring always-sharpen behaviour use the explicit flag
`sharpen_leading_tone=True`.

---

## B15 — `note_writer.py` EntrySpec extent without `pair`

**HARD B15a — entry extent derived from gap heuristic, not from pair durations.**
`note_writer.write_note` does not receive `pair`. The gap-to-next heuristic
fails for the final entry (no next section).

**Status: RESOLVED (2026-03-11).** `EntrySpec` now carries `entry_bars: int`,
set by `entry_planner` at plan time from
`ceil(sum(pair.subject_durations) / pair.bar_length)`. `note_writer` uses
`spec.entry_bars` directly. Confirmed in `domain.md`.

---

## New Open Gaps — L025 Cascade (2026-03-11) — ALL RESOLVED (2026-03-11)

L025 revokes L024 and forbids all proximity-based octave selection:
`place_near`, prior-note nearest-octave logic, and register-range octave inference
are all prohibited. Every MIDI pitch must be computed from an explicit
`(degree, octave, key, raise_degree_7)` tuple via
`music_math.degree_and_octave_to_midi`. The cascade requires: (a) spec fields for
explicit octaves on EntrySpec, EpisodeSpec, CadenceSpec; (b) planner updates to
assign octaves at plan time; (c) renderer rewrites at all `degrees_to_midi` call
sites.

All three gaps resolved 2026-03-11. No remaining open gaps.

---

### B16 — `entry_renderer`: explicit octave source absent from EntrySpec

**Data crossing:** `EntrySpec` → `entry_renderer.render_entry`.

**HARD — `degrees_to_midi` removed; replacement call sites require `EntrySpec.octaves`
which does not yet exist in `domain.md`.**

`entry_renderer.md` has declared `degrees_to_midi` SUPERSEDED and noted: "The
revision must also update `EntrySpec` in `domain.md` to carry explicit octaves,
update `entry_planner.md` to assign octaves at plan time, and rewrite all
`degrees_to_midi` call sites." None of this has been done:

1. `domain.md` `EntrySpec` has no `octaves` field.
2. `render_entry` steps 2, 3 (and step 5b for stretto) still call `degrees_to_midi`
   with a `register` argument — a call that is now a bug under L025.
3. `apply_treatment` inversion row references `EntrySpec.octaves` (for the
   `degree_and_octave_to_midi` call) — a field that does not exist.
4. `entry_planner.md` is not documented as having been updated to compute and
   store explicit octaves.

**Effect if unresolved:** The inversion treatment and all three `degrees_to_midi`
call sites in `render_entry` cannot be implemented correctly. An implementor must
either invent an octave-assignment strategy (violating X006) or re-introduce
`degrees_to_midi` (violating L025).

**Status: RESOLVED (2026-03-11).** `EntrySpec.octaves: dict[int, list[int]]` added
to `domain.md`. `entry_planner.md`: `assign_octaves` function added; `plan_entries`
computes octaves for all treatments including inversion (reflection method) and
stretto (subject degrees in CS register). `entry_renderer.md`: `render_entry`
drops `prior_notes`; steps 2, 3, 5b use `degree_and_octave_to_midi` via
`spec.octaves`; inversion row reads stored octaves; `degrees_to_midi` marked REMOVED.

---

### B17 — `episode_renderer`: not updated for L025; explicit octave source absent

**Data crossing:** `EpisodeSpec` → `episode_renderer.render_episode`.

**Status: RESOLVED (2026-03-11).** `EpisodeSpec.octaves: dict[int, list[int]]` added
to `domain.md` (base octaves for fragment degrees; renderer adds `octave_offset`
from `transpose_fragment`). `episode_planner.md` step 7 updated to call
`assign_octaves` per active voice. `episode_renderer.md`: cascade notice added;
`render_episode` drops `prior_notes`; register source paragraph and step 3
rewritten; `fill_weak_beats` passing-tone octave derivation documented (unique
octave between bounding strong notes); `transpose_fragment` description updated.

---

### B18 — `cadence_renderer`: arc_planner.register_target referenced but arc not in signature; prior_notes purpose ambiguous under L025

**Data crossing:** `CadenceSpec` + `prior_notes` → `cadence_renderer.render_cadence`.

**Status: RESOLVED (2026-03-11).** `CadenceSpec.octaves: dict[int, list[int]]` added
to `domain.md`. `cadence_planner.md`: `plan_cadences` signature adds `scoring` and
`templates_path`; loads `templates.yaml` to get template degree sequences; calls
`assign_octaves` per voice. `cadence_renderer.md`: cascade notice added;
`render_cadence` drops `prior_notes`; step 3 reads `spec.octaves[voice]`; step 4
uses `degree_and_octave_to_midi`. `arc_planner.register_target` reference removed
from renderer. `prior_notes` removed (no remaining purpose under L025; cross-section
checks are in `renderer.py`). `renderer.md`: step 3 drops `prior_notes` dict;
step 4 call sites drop `prior_notes` argument.

---

## Summary of Gaps

### Original 19 gaps — all RESOLVED (2026-03-11)

| ID     | Class | Boundary                              | Resolution                                                   |
|--------|-------|---------------------------------------|--------------------------------------------------------------|
| B01a   | MISS  | planner → key_journey                 | Last area extent invariant added to domain.md               |
| B01b   | MISS  | planner → key_journey                 | Upper-bound validation invariant added to domain.md          |
| B02a   | MISS  | planner → arc                         | tension_curve [0,1] invariant added to domain.md             |
| B03a   | MISS  | planner → cadence                     | CadenceSpec.bars ∈ {1,2} added to domain.md                  |
| B04a   | HARD  | planner → entry                       | register.keys() == {lead_voice} ∪ {active CS voices}         |
| B04b   | MISS  | planner → entry                       | delay/stretto invariant added to domain.md                   |
| B05a   | MISS  | planner → episode                     | from_key/to_key invariant added to domain.md                 |
| B05b   | HARD  | planner → episode                     | to_key = key at last bar of gap; stated in domain.md         |
| B06a   | HARD  | planner → renderer                    | FormalPlan.coverage_validated: bool added                    |
| B07a   | MISS  | renderer → entry_renderer             | prior_notes key semantics added to entry_renderer precondition |
| B08a   | HARD  | renderer → episode_renderer           | EpisodeSpec.register added; sole register source in renderer |
| B09a   | INCON | renderer → cadence_renderer           | prior_notes added to render_cadence signature                |
| B09b   | HARD  | renderer → cadence_renderer           | register source stated; prior_notes threading documented     |
| B10a   | HARD  | entry_renderer → episode_renderer     | Resolved jointly with B08a via EpisodeSpec.register          |
| B11a   | HARD  | apply_treatment stretto               | Stretto special-cased in render_entry step 5                 |
| B12a   | INCON | transpose_fragment                    | Return type corrected to list[tuple[int, int]]               |
| B13a   | INCON | validate_pair in planner + library    | Structural checks in subject_library; planner adds post-mutation check |
| B14a   | INCON | degree_to_pitch_class in two modules  | Removed from key_planner; canonical in music_math            |
| B15a   | HARD  | note_writer EntrySpec extent          | EntrySpec.entry_bars: int added; set by entry_planner         |

Note on B08a/B10a: the `EpisodeSpec.register` resolution stores bounds
`(min_midi, max_midi)`, which was the correct resolution for the original gap
(no register source at all). This resolution is now partially superseded by L025:
bounds are insufficient — explicit octaves are required. See B17.

Note on B09a/B09b: the `prior_notes` addition to `render_cadence` was the correct
resolution for the original gap (parameter absent from callee). The octave-continuity
purpose of `prior_notes` is now superseded by L025. See B18.

### L025 cascade gaps — all RESOLVED (2026-03-11)

| ID  | Class | Boundary                              | Resolution                                                   |
|-----|-------|---------------------------------------|--------------------------------------------------------------|
| B16 | HARD  | entry_renderer: EntrySpec.octaves     | EntrySpec.octaves added; assign_octaves in entry_planner; render_entry rewritten |
| B17 | HARD  | episode_renderer: not updated for L025 | EpisodeSpec.octaves added; episode_planner + episode_renderer rewritten |
| B18 | INCON | cadence_renderer: arc ref + prior_notes | CadenceSpec.octaves added; cadence_planner updated; render_cadence rewritten |
