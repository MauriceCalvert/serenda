# Spec: fingerprints W3 — graded seam confirmation for every genre with `pivot_seams`

**Status:** Specification, **NOT BUILT** (re-verified 2026-09-22 on `master` `4680697a4`: no
`seam_grade`, `SEAM_GRADES`, `cadence_vocabulary` or `draw_seam_grades` anywhere, and
`harmonic_planner_seam.py` still hardcodes the prelude pass's `"V/V"`). Session S3. **Its IMITATIVE
arm may build now; only its PRELUDE arm waits for the n-voice preludes' S1.0** (charter
`algorithmic_fingerprints.md` §5.1 item 1, replacing the index order that held all of S3 behind
S1.0). S0's four T4 tables are on `master` on the 2026-09-21 corpus (`924f55268`, `f6e59269d`). **Homed here
2026-09-22 (§5.1 item 13), neither yet in this spec's scope** (§1.2 still leaves the quality draw,
`_apply_dominant_prep` and the final untouched): the `MIN_SEVENTH_SPAN = 3/4` span gate
(`constants_harmonic_grammar.py`, read by `quality_draw.py`), ownerless since #0404 closed
`superseded` (`eebf0d2fd`); and Bob's "the close DECELERATES" (charter §4 W1, the S2b table), shared
with `unified_close.md`. Three later facts are recorded below the Ruling record. The common contract
is `docs/Tier4_Specs/algorithmic_fingerprints_specs.md`.

**Ruling record:** no ruling asked on the grading (pinned by `interior_cadence_confirmation.md` §5 —
a premise now superseded, fact (b) below; its ear gate, closed 2026-09-15 without an audition, is
re-opened: W3 goes to the operator's ear on whole pieces before merge). W3(b) — "an arrival entry
plants the root" — is WITHDRAWN (it contradicts the 2026-08-07 ruling: rootedness is hard at
structural points only, an interior inversion is legal, the root is planted by the confirming
cadence; `piece_checker_harmony`). W3(c) (chord-quality draw) was WITHDRAWN 2026-09-21 (#0384 closed
`superseded`, `54bc22e9d`; charter §5 item 6); its leftover span gate is now W3's (Status). **Two
rulings this session OWED before the duetto/sinfonia and invention cells compose — both ANSWERED
2026-09-22 by the thin-genre standing rule (charter §5.1 item 8):** a genre grades from its OWN
slice's table where its evidence suffices, else borrows `inventions` as a proxy DECLARED in its
genre YAML ("suffices" is a bound the building session states with its rationale), so neither the
invention nor the duetto grades from `preludes` and the 2026-08-24 prelude proxy is retired. The
questions as asked: (1) the cadence table the duetto and sinfonia grade from — their own
`duetti`/`sinfonias` tables (S0's T4 produces them) or `inventions` as an explicit proxy: the charter
granted no proxy (its §5 lists six items, none this), and W1's "explicit proxy" for the device grammar
is a separate ruling; (2) the supersession of the 2026-08-24 ruling in the design doc §5 that "the
prelude vocabulary carries the invention and the duetto" — the charter's W3(a) (approved) moves every
genre to ITS OWN slice's table, which retires that ruling; the operator confirms, else the invention
declares `cadence_vocabulary: preludes`. Recording the answer in the design doc stays in §8's bill.

**Facts since 2026-09-18** (recorded 2026-09-22; the design below does not yet absorb them):
(a) **The invention is no longer a continuous genre.** #0490 (implemented; `4a85b118f`, `4e8563fc`,
`d57a6b33`) set `continuous_flow: false` and `carry_interior_cadence: true` in
`data/genres/invention.yaml`, so the invention now plans carried interior cadences — two per seed in
#0490's twelve-cell matrix (`4a85b118f`; charter §9). §1.2's "`plan_cadences` stays zeroed for
continuous genres" no longer covers it, and the imitative pass skips a seam whose arrival bar is a
cadence (`harmonic_planner_seam.py`, `owner[b][0] == "cadence"`). (b) **"Pinned by §5" no longer
holds:** `interior_cadence_confirmation.md`'s header declares §5's measured vocabulary SUPERSEDED
(`b5c6baace`) — the rebuilt prelude mix is PAC 32.3 % raw, and PAC is the largest type of the
cleaned table (0.4338, `data/mined/preludes/interior_cadence.yaml`); §2's draw reads the re-mined T4
tables, not §5. (c) **E011 is a gate this spec predates** (`laws.md`: ruled 2026-09-22 in
`c83b0d8c2`; "THE EAR OVERRIDES THE BAR" added in `4680697a4`): fewer than 2 % of notes MOVED refutes a
change unless a listener named the fault, and `light` is today's imitative pivot (§2.1), so that arm
moves notes only where a seam draws another grade. The ear this spec gives the operator has been
Bob's since 2026-09-21 (CLAUDE.md, Pipeline and Evaluation step 4).

**Responsibility:** Every interior key seam of a genre with `pivot_seams` (prelude, toccata_prelude,
invention, duetto, sinfonia in plan) carries one of a small closed set of GRADES, drawn per seam from
the genre's corpus slice's cleaned interior-cadence table by journey station, and stamped on the
harmonic grid as protos the running figure carries — never a `CadenceSpec`, never a halt, never a
re-keying of `local_key` (the deleted clash route). The prelude pass voices non-fifth seams with the
computed numeral. The annotation labels the grade and its validator recomputes it.

**Design:** `algorithmic_fingerprints.md` §2 R3, §4 W3; `interior_cadence_confirmation.md` §4.4
(grading, deferred there), §5 (the pinned vocabulary), §8. Corpus ground: S0's T4
`data/mined/<slice>/interior_cadence.yaml` (`cleaned.by_station`).

**Prerequisites:** S0 landed — T4 run over `preludes`, `inventions`, `duetti` and `sinfonias`
(`fingerprints_s0_measure.md` §2.3 names it as a deliverable); the session-start checklist verifies
each `data/mined/<slice>/interior_cadence.yaml` exists with `cleaned.by_station`. **The prelude
arm** (the device-schedule pass and every note the prelude family changes at a seam) starts only after
the n-voice preludes' S1.0 restatement is on `master` (the campaign doc §10); the imitative arm lands
first — ruled 2026-09-22 (charter §5.1 item 1) — and the two passes no-op on each other's owners, so
they are separable commits.

**Depends on:** `planner.harmonic_planner` (`plan_harmonic_grid`, `_apply_harmony_passes`),
`planner.harmonic_planner_seam` (both passes; its `_ROMAN_BY_SEMITONE` / `_applied_dominant_numeral`
MOVE into the new `harmonic_planner_seam_grade.py`, §3), `planner.harmonic_planner_windows` (imports
the helper from its new home), `theory.metre.has_half_bar`,
`planner.harmonic_planner_proto.Proto`, `planner.harmonic_planner_resolve` (`_resolve_chord`,
`resolve_protos`), `planner.harmonic_planner_clock`, `planner.key_planner` (`dominant`, `key_at_bar`,
`is_major`), `planner.climax_placement.fifths_distance`, `common.domain_harmony.HarmonicSlot`,
`annotation.tonal`, `annotation.build_running`, `annotation.validate`,
`analysis.form.journey_stations` (S0 §3.3, for the station tokens the table is keyed by).

---

## 1 · Scope

### 1.1 In scope

The grade vocabulary and its data; the per-seam draw; the stamping of both seam passes; the prelude
pass's non-fifth seams; the slot field, the annotation and its validator; the trace; the seam
leading-tone fixture that §6 of the design doc promised and never got; tests; docs.

### 1.2 Out of scope, deliberately

- `plan_cadences` stays zeroed for continuous genres; no interior `CadenceSpec`, no stamp
  (`cadence_family_test::check_interior_always_light` and `close_append_test::check_interior_cadences_are_left_where_they_were`
  stay green untouched).
- The arrival bar's own harmony (entry-owned in the imitative model: `entry_protos` opens on the tonic
  it establishes from the sounding notes; figuration-owned in the prelude family: the span's own
  progression). W3 stamps the OUTGOING bar(s) only, with one named exception (§3.2, the prelude
  family's `deceptive` grade on the arrival's figuration proto). The `chord_not_stated` warnings at
  arrival bars were #0467's tie-break, not W3's; #0467 is closed `implemented` (`fe0ea91e5`).
- `draw_chord_quality` (W3c), the quality draw, `_should_force_dominant` (B2), the dominant prep of
  the final (`_apply_dominant_prep`), the sequence applied dominants — untouched.
- The half-bar clock's own rules (B3) — untouched; W3 only emits protos the clock already leaves
  alone (§3.4).

---

## 2 · The grade vocabulary and its data

### 2.1 Grades (closed set, `src/common/constants_form.py`)

```python
SEAM_GRADES: tuple[str, ...] = ("light", "approach", "dwell", "deceptive")
```

| grade | what the outgoing bar carries | owner kinds | corpus class it is drawn for |
|---|---|---|---|
| `light` | the last half-bar (episode) or the whole bar (figuration) as `V/incoming` — today's pivot | both | IAC-class rows, plagal, Phrygian, and the floor |
| `approach` | two slots: `V/V-of-incoming` then `V/incoming` over the outgoing bar's two halves | both | PAC-class rows (the stronger confirmation the dominant earns; also a PAC at any station) |
| `dwell` | both halves `V/incoming` (the dominant held a full bar under the running figure — the elided half-cadence feel) | episode only; a figuration owner maps `dwell` → `light` (its whole-bar pivot already dwells) | HC rows |
| `deceptive` | the outgoing bar as `light`, AND the arrival bar's first proto re-rooted to degree 6 of the incoming key (V → vi) | figuration-owned arrival bars only; an entry-owned arrival maps `deceptive` → `light` | deceptive rows |

`light` is the FLOOR: every seam is at least the pivot Bob cleared and the operator ruled
(2026-07-08, 2026-08-14). The corpus's zero-cadence works (the "none" mass) are not drawn: the bare
key switch was the measured defect this campaign exists to remove, and D017's "chiefly to mark a
modulation" is exactly a seam.

### 2.2 The data — `data/mined/<slice>/interior_cadence.yaml` (T4, S0), read by station

The genre names its cadence slice (M010, data):

```yaml
# data/genres/invention.yaml
cadence_vocabulary: inventions     # the slice whose cleaned interior-cadence table grades this genre's seams (charter W3(a); supersedes the 2026-08-24 prelude proxy -- ruling (2) above)
# data/genres/duetto.yaml, sinfonia.yaml
cadence_vocabulary: duetti         # / sinfonias -- their own T4 tables where their evidence suffices, OR `inventions` as a proxy declared here (ruling (1) above, answered by the charter's 5.1 item 8)
# data/genres/prelude.yaml, toccata_prelude.yaml
cadence_vocabulary: preludes
```

`brief_keys.py` gains the key; `ResolvedBrief.cadence_vocabulary: str = ""` (`domain_brief.py` 72 → 73
after W1); `brief_resolver` reads it inside the existing construction (no new statement — the module
is grandfathered at 90 and never grows); the path-component refusal (`/`, `\`, `.`, `..`) lives in
`seam_grade_draw.load_station_table` and the empty-with-`pivot_seams` refusal in `draw_seam_grades`,
both naming `cadence_vocabulary` (L021). `prelude_arch` (single key, no seams) and the non-seam
genres leave it empty.

### 2.3 The draw — `src/planner/seam_grade_draw.py` (new, ≤ 80)

```python
SEED_AXIS_SEAM_GRADE_SALT: int = 733       # home: common/constants_planner_axes.py, registered in AXIS_SALTS
@dataclass(frozen=True)
class SeamGrade:
    arrival_bar: int; incoming: str; from_key: str; station: str; grade: str
@dataclass(frozen=True)
class SeamGrades:
    grades: tuple[SeamGrade, ...]            # one per interior seam of the journey, by arrival bar
    def at(self, *, arrival_bar: int) -> SeamGrade | None: ...
def load_station_table(*, slice_name: str, path: Path | None = None) -> dict[str, dict[str, int]]
    """Exact-key loader of interior_cadence.yaml -> cleaned.by_station: {station: {type: count}}.
    Refuses a missing file (naming tools/mine_interior_cadence.py), a station outside
    journey_stations.STATIONS, a type outside cadence_mine.CADENCE_TYPES, a non-integer count."""
def grade_weights(*, types: dict[str, int]) -> dict[str, int]
    """Type counts -> grade counts: PAC -> approach; IAC, plagal, Phrygian -> light; HC -> dwell;
    deceptive -> deceptive; 'unknown' refused. A station with no rows at all -> {'light': 1}
    (the floor, recorded in the trace as 'floor')."""
def draw_seam_grades(*, slice_name: str, key_journey: list[tuple[int, str]], home: str, seed: int) -> SeamGrades
    """rng = random.Random(seed + SEED_AXIS_SEAM_GRADE_SALT). For each interior arrival (b, key) with
    b > key_journey[0][0]: from_key = the previous journey key; station = journey_station_of(...)
    (below); grade = rng.choices(list(weights), weights=list(weights.values()))[0] over
    grade_weights(types=table[station])."""
```

The station of a seam is the station of the key area it ENTERS. `journey_stations` (S0) classifies
bars over `tKeyArea` rows; here the same tokens are computed over the plan's own `key_journey`
(a list of `(bar, key)`), by a sibling function in this module (`journey_station_of(*, key_journey,
home, arrival_bar) -> str`) that applies S0's rule VERBATIM — pitch-class equality, mode ignored, as
`fifths_distance` ignores mode: `return` = the last arrival with `tonic_midi_class(key) ==
tonic_midi_class(home)` provided it is not the first area; an arrival before any area whose pc
differs from home is `exposition` (a parallel-mode opening area; the draw REFUSES such a journey
naming it rather than grading from a station the table never held); `far_point` = the greatest
`fifths_distance` from home, ties later; `middle` otherwise. One vocabulary, two inputs, one rule.

---

## 3 · Stamping — `src/planner/harmonic_planner_seam_grade.py` (new, ≤ 80) and the two passes

### 3.1 `plan_harmonic_grid` gains `seam_grades: SeamGrades | None = None`

Threaded to `_apply_harmony_passes` and to both seam passes (`harmonic_planner.py` is grandfathered
at 76: the two new keyword lines are inside existing calls; the `if pivot_seams:` block passes the
grades). `pivot_seams=True` with `seam_grades=None` is REFUSED (an assert naming the genre key): the
grade is no longer optional once the passes run. Both models build the grades:
`imitative.build_spans` and `device_schedule_model.build_spans` call `draw_seam_grades(slice_name=brief.cadence_vocabulary, key_journey=, home=brief.home_key, seed=brief.seed)`
(the device-schedule model is at 78/80 and its `build_spans` at 28/30: the call goes through a
one-line helper in `device_schedule_spine.py`, which has room).

### 3.2 The stamp

```python
_ROMAN_BY_SEMITONE, _applied_dominant_numeral   # MOVED here from harmonic_planner_seam.py (which, with harmonic_planner_windows.py, imports them from this module): this module imports only key_planner and harmonic_planner_proto, so no import cycle -- the reverse layout (seam imports stamp_seam, this module imports the numeral helper from seam) fails at first import, since harmonic_planner.py enters seam first
def stamp_seam(*, proto: Proto, bl: Fraction, metre: tuple[int, int], from_key: str, incoming: str,
               grade: str, owner_kind: str) -> tuple[Proto, ...]
    """Returns the REPLACEMENT proto(s) for ONE outgoing-bar proto (1 or 2 of them); the caller
    substitutes them in its list. owner_kind in ('episode', 'figuration').
    episode: the bar has two half-bar protos (harmonic_planner_lines._episode_bar_protos, two per
    bar in EVERY metre); the pass calls stamp_seam once per half with the half's role.
    figuration: one whole-bar proto; `approach` returns two half-bar protos (start..mid, mid..end)
    ONLY when theory.metre.has_half_bar(metre); on a triple metre (3/4, 3/8, 9/8 -- the prelude
    family draws them) `approach` maps to `light` (the same rule `dwell` has on a figuration owner)
    and the trace says so -- a chord change at beat 2.5 is the split the clock itself refuses.
    light: last half (episode) / whole (figuration) <- secondary_target=incoming,
           numeral_override=_applied_dominant_numeral(from_key, incoming), seam_grade='light'.
    approach: first half <- secondary_target=dominant(key=incoming),
           numeral_override=_applied_dominant_numeral(from_key, dominant(key=incoming)); second half <- as light;
           both seam_grade='approach'.
    dwell (episode only): both halves <- as light, seam_grade='dwell'. A figuration owner receives 'light'.
    Never sets is_dominant_prep (tonal.seam_pivots excludes it; the renderer reads it as a pedal).
    A proto already carrying is_dominant_prep / force_dominant / secondary_target is left alone and
    the seam traced as 'already a functioning dominant' (today's rule)."""
def stamp_deceptive_arrival(*, protos: list[Proto], arrival_bar: int, bl: Fraction, incoming: str,
                            by_window: ...) -> list[Proto]
    """Figuration-owned arrival bar only: its whole-bar proto <- root_degree=6 (local_key stays
    incoming, the span's own key), seam_grade='deceptive'. An entry-owned arrival is not touched and
    the seam's grade is recorded as 'light'."""
```

`Proto` gains `seam_grade: str = ""` (`harmonic_planner_proto.py` 12 → 13) and `HarmonicSlot` gains
`seam_grade: str = ""` (`domain_harmony.py` 20 → 21; `resolve_protos` copies it; the `a_slot` test
builder gains the keyword). The `_resolve_chord` contract is unchanged: a `secondary_target` proto
carries its `numeral_override`; the chord is `dominant_triad_pcs(target)`; the incoming leading tone
lands in `raised_natural_pcs` (the checker's chromatic warrant) — for `approach`, the first slot's
target is the incoming key's DOMINANT, so its raise is that key's raised fourth (V/V of the incoming
key), e.g. C→G: `V/II` (A major, C♯ over C) then `V/V` (D major, F♯) — the labels come from
`_applied_dominant_numeral` against `from_key`, exactly as the existing pass labels.

**The list never changes length while `by_window` is live.** Both passes build `by_window` once
(window → index into the input list) and loop bars ascending; a figuration `approach` that replaced
one proto by two in place would shift every later index (the assert still passes: its keys are the
original windows) and re-stamp the WRONG bar. So the prelude pass collects replacements as window →
`tuple[Proto, ...]` and flattens ONCE after the bar loop; the imitative pass never changes length (an
episode bar already has two halves). Must-reject fixture in `tests/seam_pivot_test.py`: two
figuration seams, the first drawn `approach`, the second `light` — the second seam's OWN proto, not
its predecessor, carries `secondary_target`.

### 3.3 The passes

- **Imitative pass** (`_apply_seam_applied_dominant_imitative`): unchanged conditions (the bar before
  the arrival is episode-owned, the arrival is not a cadence, the family is not a skip family), then
  `stamp_seam(..., grade=seam_grades.at(arrival_bar=b).grade, owner_kind="episode")`. Its trace gains
  the grade and station: `L2h Harmony: imitative seam bar {b-1} elides a pivot into {incoming} ({numerals} -> I at bar {b}, grade={grade}, station={station}, carried by the episode figure, no cadence)`.
- **Prelude pass** (`_apply_seam_applied_dominant`): the fifth-up restriction is REMOVED — the
  numeral is computed (`_applied_dominant_numeral`), the chord always was; the skip families, the
  cadence-abutting rule and the whole-bar assertion stay; `stamp_seam(..., owner_kind="figuration",
  metre=metre)` with the flatten-after-loop rule above; `deceptive` additionally calls
  `stamp_deceptive_arrival` when the arrival bar is figuration-owned. The hardcoded
  `numeral_override="V/V"` goes. Its trace as above. (`confirm_key_seams` stays imitative-only: the
  prelude family hard-codes `pivot_seams=True` in `device_schedule_model` and reads no brief flag.)
- Both passes still no-op on the other's owners (the additive proof stays as evidence).

### 3.4 The half-bar clock

Runs after the passes, unchanged. A whole-bar figuration proto stamped `light` keeps one chord (an
authored mark, `_splits` refuses it — today's behaviour); `approach` has already split the bar into
two half protos, which the clock never touches (`proto.end − proto.start != bl`). `deceptive`'s
arrival proto carries a mark (`seam_grade`) → add `seam_grade` to the marks `_splits` refuses
(`harmonic_planner_clock.py` 59/80: one condition added), so the deceptive arrival keeps its vi for
the bar. `tests/half_bar_clock_test.py` gains the two fixtures.

---

## 4 · Annotation

- `tonal.seam_pivots(grid, bar_length) -> dict[int, str]` returns, per arrival bar, the ASCII text
  `"{grade} {numerals}"` where numerals are the `V/…` numerals of the contiguous secondary slots
  ending at the arrival, deduplicated when consecutive and equal, joined by `->` (e.g. `approach
  V/II->V/V`, `light V/V`, `dwell V/v`, `deceptive V/vi`). The detection rule stays (a `V/` numeral,
  not `is_dominant_prep`, next slot's key differs), extended to read `slot.seam_grade` for the word
  and to walk back ONLY over adjacent slots whose `seam_grade` is non-empty and equal to the
  arrival slot's grade: a secondary slot with an empty `seam_grade` — a sequence bloom
  (`_apply_sequence_applied_dominants` stamps `V/V` on a figuration bar whose root resolves to
  degree 5), a planned secondary (`apply_planned_secondaries`), a dominant prep — ENDS the walk.
  Fixture: sequence `V/V` at b−2, `light` seam C→Am at b−1 → label `light V/vi`, never
  `light V/V->V/vi`.
- `build_running.build_marks_spans`: `Mod {key} ({pivots[bar]})` unchanged in shape
  (`build_running.py` is at 79/80: no new statement — the text comes from `seam_pivots`).
- `validate._check_mark`: compares the parenthesised text to `seam_pivots`' text at that bar
  (unchanged logic; the text now carries the grade). ASCII by convention (`definitions.md` §6;
  `model.py` documents it in its docstrings, nothing asserts it): `->`, never the arrow glyph.
- `annotation.md` §5 table: the Tonal mark's suffix.

---

## 5 · Trace and predictions

- The `L2h` lines above, one per seam, plus `L1 SeamGrades: [D@18 approach (middle), Em@24 light (middle), Bm@27 dwell (far_point), G@39 light (return)]` from the model after the draw.
- **Duetto G/1** (journey G–D–Em–Bm–G; W1 may move the arrival bars): the D seam draws from the
  `middle` station of the inventions table; the Bm seam from `far_point`; the G return from `return`.
  The bar before each arrival carries the drawn grade; `Mod D (approach V/II->V/V)` or `Mod D (light
  V/V)` per the draw; notes change in the outgoing bars only; 0 errors; the leading tone of each
  incoming key sounds in its approach (the fixture of §6 asserts it on the grid).
- **Invention Dm/1000**: its seams graded from the same table; its `chord_not_stated` warnings are
  unchanged by W3 (#0467, implemented `fe0ea91e5`: its Resolution found the four at arrival bars
  already gone and ONE left, at bar 2, on the warrant path).
- **Prelude C/1000** (three seams; after S1.0): the non-fifth seam(s) now voiced with the computed
  numeral; notes change at the seams only; the B3 split behaviour at graded bars per §3.4.
- Five-seed test: the grade sequence differs across seeds and its pooled shares sit inside the
  table's type mix (the D018 distribution test over `SeamGrades`).

---

## 6 · Tests

- `tests/seam_grade_draw_test.py`: the loader's must-rejects (missing file, unknown station, unknown
  type, non-integer); `grade_weights` mapping incl. the floor; determinism per seed; a journey with
  no interior seam yields an empty `SeamGrades`; the far-point station over a journey with a tie goes
  to the later arrival.
- `tests/seam_pivot_test.py`: extended with the imitative sibling (episode owners, two half-bar
  protos) and every grade on both owner kinds; the prelude non-fifth seam now voiced (`C -> Am`
  gets `V/vi`); `dwell` on a figuration owner is `light`; `deceptive` on an entry-owned arrival is
  `light`; an already-dominant proto is left alone.
- `tests/harmonic_planner_test.py`: **the seam leading-tone fixture** the design doc §6 promised: a
  two-key plan (C → G) whose seam grade is `approach` has `raised_natural_pcs == frozenset({0})` in
  the `V/II` slot (A major over C raises C→C♯) and `frozenset({5})` in the last slot before the
  arrival (D major: F→F♯, the incoming leading tone); the must-reject is a grid carrying `{5}` in the
  first half or `{0}` in the last; a `light` seam has `{5}` in the last half only. Also the
  triple-metre figuration fixture (`approach` in 3/4 → `light`, one whole-bar proto) and the
  `pivot_seams=True` without grades refusal (homed here beside the other `plan_harmonic_grid`
  fixtures).
- `tests/half_bar_clock_test.py`: an `approach` pair of half protos is untouched; a `deceptive`
  arrival proto holds.
- `tests/annotation_build_test.py` / `annotation_validate_test.py`: a slot sequence with grade
  `approach` yields `Mod G (approach V/II->V/V)`; a label whose grade or numerals the grid does not
  realise is rejected.
- The distribution test of §5 (compose-free over `draw_seam_grades`).

---

## 7 · Gate

The index matrix (the prelude cells only after S1.0); `pytest` on the files above plus
`tests/cadence_family_test.py`, `tests/close_append_test.py`, `tests/piece_checker_harmony_test.py`
(the 2026-08-07 ruling's guards stay green); lawcheck `--new-only`; `validate.py`; M008 direct
(`harmonic_planner.py` ≤ 80 after threading; `harmonic_planner_seam.py` functions ≤ 30 — the stamping
lives in the new module; `harmonic_planner_clock.py` ≤ 80; `build_running.py` unchanged at 79). Bob
blind, asked only "where does the music arrive somewhere?" on one seed per genre; Chaz reads the
`L1 SeamGrades` line against the table; **the operator's ear on whole pieces before merge** (the
design doc's own §8 gate, re-opened).

---

## 8 · Doc drift (same commit)

`interior_cadence_confirmation.md` (status header: ear gate re-opened; §4.2 which proto/half carries
each grade; §4.3 the prelude pass voices every seam; §4.3a the labels; §4.4 grading BUILT, density
decision — the floor — recorded; §5 the regenerated cleaned table, `cadence_mine.py`'s stale
"~0 in the inventions" caveat, AND the 2026-08-24 prelude-proxy ruling marked superseded by the
2026-09-18 charter W3(a) once the operator confirms ruling (2) — two live rulings is the defect;
§6 the fixture now real; §8 delete the misattribution at :189);
`bicinium_genre.md:182-183` and `data/genres/duetto.yaml:33-34` (the same misattribution: `axes.md`
§7 says "subtle, never a heavy halt", nothing about "one sanctioned interior arrival");
`harmonic_grid.md` (Types: `seam_grade`, `root_pc` already missing; a Construction section for the
`applied_dominants` / `pivot_seams` passes; the stale "V/V only by construction" line); `cadence_planner.md`
(state the `continuous` zeroing and that confirmation is a grid inflection); `annotation.md` §5/§9;
`cadence_redesign.md` §6.3/§7.6 cross-links; `harmonic_journey_spine.md` §2.2 and the "over-aggressive
every-seam pivot" note (reconciled: the grade is drawn, the floor is light); `algorithmic_fingerprints.md`
§4 W3 (settled design) and §2 R3; docstrings: `harmonic_planner_seam.py` (module and both passes),
`harmonic_planner.py` (`plan_harmonic_grid`'s `pivot_seams` paragraph), `harmonic_planner_clock.py`
module docstring, `harmonic_planner_windows.py` (the moved import), `annotation/tonal.py`,
`build_running.py`, `validate.py`, `domain_brief.py` (the new key `cadence_vocabulary` only;
`confirm_key_seams`'s "imitative model only" stays true),
genre YAML comments (invention, duetto, sinfonia, prelude, toccata_prelude); `data/genres/_readme.md`,
`grammar.md`, `brief_resolver.md` (the new key); `data/mined/_readme.md:20`; `workflow/survey_2026-09-14_uncompleted_work.md:130-136`
(the table now has a reader). (#0467 needs no pointer: it is archived `implemented`, `fe0ea91e5`.)

---

## 9 · Hard stops

- Any re-keying of `local_key` at a seam (the deleted clash route).
- `is_dominant_prep` set by a seam grade.
- A seam whose grade cannot be stamped (no episode bar before an arrival in the imitative model):
  W1's invariant `ArrivalPrecededByEpisode` should have refused the plan; if it did not, that is the
  stop, not a silent `light`.
- A prelude note changing anywhere but at a seam; an imitative note changing anywhere but in the
  outgoing bar(s) of a seam.
- The one confirming compose per cell; a surprise is a stop.
