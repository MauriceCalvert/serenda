# Spec: fingerprints W3 — graded seam confirmation for every genre with `pivot_seams`

**Status: IMITATIVE ARM LANDED 2026-09-23** (`s/w3-land`, re-based onto `master` `2ec349827`) for
the invention, the duetto and the sinfonia: the draw, the stamp, the grid field, the annotation, the
trace and their tests (§6); four later genres declare a vocabulary on the same path (§2.2). It was first built on `s/w3-seams`, refused by blind Bob at two of its own
seams and parked on two questions; the operator ruled both on 2026-09-23 (charter §5.1 items 17-18),
and §14 builds them and records the gate. **The PRELUDE ARM is NOT BUILT.** It waits for the n-voice
preludes' S1.0 (charter `algorithmic_fingerprints.md` §5.1 item 1); its bill is §10. Charter §5.1
item 13 homed two more faults on W3. Both are specified here and **neither is in this build**: the
`MIN_SEVENTH_SPAN = 3/4` span gate (§11: the imitative arm cannot reach it, so it rides the prelude
arm) and "the close DECELERATES" (§12, W3(d): measured before it is designed, in a separate commit).
The build settled ten design decisions, D1–D10 (§0). Where the earlier draft of this spec (re-verified
on `4680697a4`) disagreed with them, it is corrected in place, and §13 lists every correction. The
common contract is `docs/Tier4_Specs/algorithmic_fingerprints_specs.md`.

**Ruling record.**
- **The two cadence-table rulings this spec owed are ANSWERED** by charter §5.1 item 8 (2026-09-22,
  the thin-genre standing rule). A genre grades from its OWN slice's table where that slice's evidence
  suffices, and otherwise from `inventions` as a proxy DECLARED in its genre YAML. "Suffices" is a
  bound the building session states, and it is **D1**: *a slice's cleaned table suffices when no
  single work holds more than half of its cleaned rows*, read from `cleaned.per_work` in the same
  artefact. The draw stands for a genre's habit at each station, and what corrupts a categorical mix
  is one piece dominating it, not a small work count. `HULL_MIN_POPULATION = 16` is NOT the bound:
  it is a floor for fitting register hulls, and it would make the donor itself (`inventions`, 15
  works) thin, so the ruling would contradict itself. The verdicts are not knife-edge: "at least five
  contributing works" gives the same four. The loader enforces the bound (§2.2), so a genre that
  declares a table past it is refused at compose time and told to declare the proxy.

  | slice | largest single-work share of the cleaned rows | contributing works | verdict | declared by |
  |---|---|---|---|---|
  | inventions | 2 / 9 (BWV 781) | 8 | suffices | invention: `cadence_vocabulary: inventions` (own table) |
  | sinfonias | 4 / 19 (BWV 796, BWV 797) | 11 | suffices | sinfonia: `sinfonias` (own table) |
  | duetti | **17 / 25 (BWV 803)** | 3 | **fails** | duetto: `inventions`, a DECLARED PROXY |
  | preludes | 17 / 219 (BWV 811) | 78 | suffices | the prelude arm (§10), not yet |

  Neither the invention nor the duetto grades from `preludes`, so the 2026-08-24 prelude proxy
  (`interior_cadence_confirmation.md` §5) is retired, and that doc records the supersession.
- **The grade MAP (D2) is AUTHORED, not mined, and no ruling pins it.** The earlier draft said
  `interior_cadence_confirmation.md` §5 pinned it. That section is SUPERSEDED (its own status header),
  and its pin keyed on home-relative AREA × type, which this build does not read. The map is ear-gated.
  The ear is Bob's since 2026-09-21 (CLAUDE.md, Pipeline and Evaluation step 4).
- **W3(b) is WITHDRAWN.** "An arrival entry plants the root" contradicts the 2026-08-07 ruling:
  rootedness is hard at structural points only, an interior inversion is legal, and the confirming
  cadence plants the root (`piece_checker_harmony`). **W3(c), the chord-quality draw, was WITHDRAWN
  2026-09-21** (#0384 closed `superseded`, `54bc22e9d`). Its leftover span gate is W3's (§11).
- **E011 applies** (ruled 2026-09-22 in `c83b0d8c2`; THE EAR OVERRIDES THE BAR, `4680697a4`). §7
  says how.

**Facts the design absorbs** (recorded 2026-09-22 as facts (a)–(c); D6, D2 and §7 now carry them):
(a) **The invention is no longer continuous.** #0490 set `continuous_flow: false` and
`carry_interior_cadence: true`. For each in-budget arrival, `plan_cadences` now builds a one-bar
CARRIED interior cadence at arrival − 1 in the OUTGOING key, and that cadence owns the bar before the
arrival. The seam pass does not stamp such a seam: it traces it, and the cadence is the joint (D6
step 4). Only budget-demoted arrivals keep an episode before them, which gives about one graded seam
per invention seed. (b) **"Pinned by §5" never held for this design.** The grades come from the
re-mined T4 tables' `cleaned.by_station` (D2, §2.2). (c) **E011 postdates the earlier draft.**
`light` is today's imitative pivot, so only `approach` and `dwell` move notes (§7).

**Responsibility.** An imitative genre that sets `confirm_key_seams` gives every interior key seam
a GRADE from a small closed set. The grade is drawn per seam from the genre's declared slice's
cleaned interior-cadence table, by journey station. Where the seam's approach is an episode, the
grade is stamped on the harmonic grid as secondary-dominant protos that the running figure carries.
It is never a `CadenceSpec`, never a halt, and never a re-keying of `local_key` (the deleted clash
route). A seam that a cadence joins keeps the cadence and is traced. The annotation labels the grade,
and its validator recomputes it. The device-schedule family (prelude, praeludium) keeps its
plain `V/V` pivot until the prelude arm (§10).

**Design:** `algorithmic_fingerprints.md` §2 R3, §4 W3; `interior_cadence_confirmation.md` §4 (the
pivot this grades). **Corpus ground:** S0's T4 `data/mined/<slice>/interior_cadence.yaml`,
`cleaned.by_station` and `cleaned.per_work`.

**Prerequisites:** S0 landed. T4 was run over `preludes`, `inventions`, `duetti` and `sinfonias`, and
re-mined on the 2026-09-21 corpus (`924f55268`, `f6e59269d`). **This build re-mined all four with
the corpus unchanged** (§8): only the caveat line moved. **The prelude arm** starts only after
the n-voice preludes' S1.0 is on `master`. The two passes no-op on each other's owners, so the arms
are separable commits. D8 keeps the imitative arm's refusal out of the device-schedule path.

**Depends on:** `common.constants` (`SEAM_GRADES`, `JOURNEY_STATIONS`, `CORPUS_CADENCE_TYPES`,
`SEED_AXIS_SEAM_GRADE_SALT`, `MINED_DIR`); `axis_draw.axis_streams.axis_rng`;
`planner.development_stations` (W1's station rule, extended: `seam_station`);
`planner.harmonic_planner` (`plan_harmonic_grid`, `_apply_harmony_passes`);
`planner.harmonic_planner_seam` (the imitative pass); `planner.harmonic_planner_seam_grade` (new: the
stamp and the numeral helper); `planner.harmonic_planner_windows` (imports the helper from its new
home); `planner.harmonic_planner_proto.Proto`; `planner.harmonic_planner_resolve` (`resolve_protos`);
`planner.key_planner` (`dominant`, `is_major`, `tonic_midi_class`, `key_at_bar`);
`planner.climax_placement.fifths_distance` (through `development_stations`);
`common.domain_harmony.HarmonicSlot`; `brief.brief_slice.slice_name`; `composition_model.imitative`;
`planner.formal_planner_trace`; `annotation.tonal`, `annotation.build_running`,
`annotation.validate`. **Nothing in the planner imports `analysis`** (A009 rule 2): the two closed
vocabularies the loader checks against moved to `common` (D4).

---

## 0 · Design decisions (settled by the build; binding)

- **D1. Which table each genre grades from:** the bound and the table in the Ruling record.
- **D2. Cadence type → grade.** PAC → `approach`. IAC and plagal → `light`. HC and **Phrygian →
  `dwell`**. deceptive → `deceptive`. `unknown` is refused. The earlier draft mapped Phrygian to
  light. tCadence gives Phrygian strength 2, the same as HC (e.g. `[24, Phrygian, 2, "i"]` beside
  `[11, HC, 2, "vi"]`), so it is a half cadence, and `dwell` is the elided half-cadence feel. An
  empty station → `{"light": 1}`, the ruled floor, traced as `floor`. Weights iterate in
  `SEAM_GRADES` order, never YAML order, so a re-mine that reorders tied counts cannot change a draw.
- **D3. One planner station rule.** W3 adds no second station function. It extends W1's
  `planner/development_stations.py`. Home becomes the tonic PITCH CLASS (`tonic_midi_class`), mode
  ignored, in `far_point_bar` and `tonic_return_bar` alike: S0's rule, and what that module's
  docstring already claimed. For a journey of diatonic degrees no output changes, because
  `key_planner.degree_key` never names the home pitch class in the other mode, and
  `imitative_journey._resolvable_alphabet` drops every token on the home degree, whichever its mode.
  Any W1
  placement or station change is a hard stop (§9).
- **D4. Vocabulary homes (A009, A007).** `analysis.form.journey_stations.STATIONS` moved to
  `common.constants_form.JOURNEY_STATIONS`. It is renamed because `journey_mine.STATIONS` is a
  different closed set. `analysis.harmony.cadence_mine.CADENCE_TYPES` moved to
  `common.constants_cadence.CORPUS_CADENCE_TYPES`, renamed because `constants_cadence.CADENCE_TYPES`
  already exists as a different set: the types a `CadenceSpec` renders. The analysis modules
  (`journey_stations`, `entry_spacing_report`, `cadence_mine`, `cadence_hygiene`,
  `cadence_mine_report`, and `tools/research/mine_interior_cadence.py`) import them from `common`.
- **D5. Draw determinism.** `axis_rng(seed=seed, salt=SEED_AXIS_SEAM_GRADE_SALT)` (733). The draw
  consumes exactly ONE draw per interior arrival, in bar order, whether or not the seam is later
  stamped. So a seam's grade never depends on which other seams a carried cadence takes. There is no
  `home` parameter: the home is `key_journey[0][1]`, one source.
- **D6. Which seams stamp (the imitative pass, in check order).**
  1. `incoming == from_key`, or `owner[b-1]` is figuration → no-op, no trace. A figuration seam
     belongs to the device schedule's pass.
  2. `owner[b-1]` is an entry → REFUSED, naming `ArrivalPrecededByEpisode` (a hard stop).
  3. `seam_grades is None` → REFUSED: the model did not draw.
  4. `owner[b-1]` is a cadence (#0490's carried cadence), or `owner[b]` is a cadence → not
     stamped, TRACED. W1's invariant accepts a cadence as the joint.
  5. Otherwise the approach is an episode: stamp (§3.2). If a half the grade re-stamps already
     carries a functioning dominant, the stamp returns `None` and the seam is traced.
- **D7. The stamp works on the episode bar's PAIR of halves**, so there is no half ambiguity. In the
  imitative model every arrival is an entry's tonic statement, which a deceptive landing cannot turn
  aside, so `deceptive` → `light` always, traced `deceptive->light`.
- **D8. The refusal lives in the imitative pass, not in `plan_harmonic_grid`.**
  `device_schedule_model.py` hard-codes `pivot_seams=True`. An assert in `plan_harmonic_grid` would
  throw on every prelude and praeludium compose until the prelude arm lands.
- **D9. Trace roles.** `L1 SeamGrades` is the DRAW, which Chaz checks against the table. Each `L2h`
  seam line is the STAMP, which Chaz checks against the grid (`seam=` tags). Every drawn seam that is
  not stamped gets an `L2h` line saying why.
- **D10. An empty grade's annotation text stays the bare numeral**, so the prelude's `Mod` marks do
  not move until the prelude arm.

---

## 1 · Scope

### 1.1 In scope (built)

The grade vocabulary and its data declarations. The per-seam draw. The imitative pass's stamp. The
proto and slot field. The annotation and its validator. The trace. The seam leading-tone fixture
that §6 of the design doc promised and never got. The constant moves (D4). Tests and docs.

### 1.2 Out of scope, deliberately

- **Interior cadences.** The invention carries them (#0490, fact (a)). W3 never stamps a
  cadence-owned bar, and a cadence joint is traced (D6 step 4). The duetto and the sinfonia stay
  `continuous_flow: true`, so `plan_cadences` plans no interior cadence for them.
  `cadence_family_test::check_interior_always_light` and
  `close_append_test::check_interior_cadences_are_left_where_they_were` stay green untouched.
- **The arrival bar's own harmony.** In the imitative model it is entry-owned: `entry_protos` opens
  on the tonic it establishes from the sounding notes. W3 stamps the OUTGOING bar only. The
  `chord_not_stated` warnings at arrival bars come from the arrival-tonic rule
  (`harmonic_planner_windows._chosen`, rule 2 of that module's docstring), not from #0467, which is
  closed `implemented` (`fe0ea91e5`). W3 leaves them alone.
- **Untouched:** `draw_chord_quality` and the quality draw, `_should_force_dominant` (B2), the
  sequence applied dominants, the planned secondaries, the device schedule's seam pass and the
  half-bar clock (§10).
- **Homed on W3 but not in this build:** `MIN_SEVENTH_SPAN` (§11) and the close (§12). This build
  does not touch `_apply_dominant_prep` or the final.

---

## 2 · The grade vocabulary and its data

### 2.1 Grades (closed set, `src/common/constants_form.py`)

```python
SEAM_GRADES: tuple[str, ...] = ("light", "approach", "dwell", "deceptive")   # also the draw's iteration order (D2)
```

| grade | what the outgoing bar carries (episode owner, BUILT) | drawn for (D2) | figuration owner (prelude arm, §10) |
|---|---|---|---|
| `light` | the LAST half as `V/incoming`: today's pivot | IAC, plagal, and the floor | the whole bar as `V/incoming` |
| `approach` | first half `V/dominant-of-incoming`, last half `V/incoming`: a two-chord dominant chain | PAC | two half-bar protos where `has_half_bar(metre)`, else `light` |
| `dwell` | BOTH halves `V/incoming`: the dominant held a bar under the running figure, the elided half-cadence feel | HC, Phrygian | `light` (its whole-bar pivot already dwells) |
| `deceptive` | as `light`, traced `deceptive->light` (D7) | deceptive | the outgoing bar `light`, AND the arrival's figuration proto re-rooted to degree 6 |

`light` is the FLOOR: every seam is at least the pivot that Bob cleared and the operator ruled on
(2026-07-08, 2026-08-14). The corpus's zero-cadence works (the "none" mass) are not drawn: the bare
key switch is the measured defect this campaign exists to remove, and D017's "chiefly to mark a
modulation" is exactly a seam.

**Not reconciled: the every-seam pivot.** `harmonic_journey_spine.md` §1.3 measured the pivot at
about 5× Bach's explicit-V rate and asked for it on a drawn minority of seams (~1 in 5). #0439 adds
that Bach ends a seam's approach on V/incoming in 8/57 seams (3/29 settled). A `light` floor on every
seam, plus heavier grades, runs the other way. That is an open contradiction for the ear, not
something this build settles.

### 2.2 The data: the genre's declared table

The genre names its slice (M010, data), through `brief_slice.slice_name` at resolve time. That
function refuses `/`, `\`, `.` and `..` for every slice-valued key (A007: the loader does not repeat
it).

```yaml
# data/genres/invention.yaml
cadence_vocabulary: inventions     # own table (D1)
# data/genres/sinfonia.yaml
cadence_vocabulary: sinfonias      # own table (D1)
# data/genres/duetto.yaml
cadence_vocabulary: inventions     # DECLARED PROXY (charter S5.1 item 8): BWV 803 holds 17 of the duetti's 25 rows
# data/genres/prelude.yaml, praeludium.yaml -- NOT declared until the prelude arm (§10)
```

The three declarations above are the build's (2026-09-23). Four genres added since confirm their
seams and declare a vocabulary in the same way: `fugue.yaml`, `trio.yaml` and `trio_sonata.yaml`
draw from `sinfonias`, and `fugue_a_due.yaml` from `inventions`. The current roster is whatever
`data/genres/*.yaml` sets `confirm_key_seams: true` with a `cadence_vocabulary:`.

- **Plumbing, as built.** `brief_keys._READ_BY_RESOLVER` gains the key (13 → 13 statements).
  `ResolvedBrief.cadence_vocabulary: str = ""` sits beside `device_grammar` (`domain_brief.py`
  71 → 72). `brief_resolver` reads it inside the existing `ResolvedBrief(` construction, a keyword
  line (99 → 99, grandfathered). A genre that sets `confirm_key_seams` and declares nothing is
  refused at the draw, naming `cadence_vocabulary` (L021).
- **The loader** (`seam_grade_draw.load_station_table`) reads `cleaned.by_station` and checks it
  against `cleaned.per_work`. It REFUSES, each with an assert naming the file and the fix:
  - a missing file (the message names `tools/research/mine_interior_cadence.py --db <canonical.db> --slice
    <s>`);
  - a missing or non-mapping `cleaned.by_station` or `cleaned.per_work`;
  - a station set that is not exactly `JOURNEY_STATIONS`;
  - a station that is not a mapping;
  - a type outside `CORPUS_CADENCE_TYPES`;
  - `unknown` ("an unclassified arrival cannot grade a seam");
  - a count that is not a non-negative int (`bool` refused);
  - a `per_work` value that is not a list;
  - by-station counts whose sum differs from the per-work row count;
  - a table with no cleaned rows;
  - **a table past the D1 bound**: the message names the work, its share and §5.1 item 8, and says
    to declare `cadence_vocabulary: inventions`.

**The committed tables after D2** (grade weights per station; `floor` = empty station → `light`):

| table | exposition | middle | far point | return |
|---|---|---|---|---|
| inventions (invention; duetto by proxy) | floor | approach 7 (p = 1) | floor | approach 1 : deceptive 1 (both rows BWV 781, bars 30 and 32) |
| sinfonias | floor | approach 5 : dwell 5 : light 3 : deceptive 1 | approach 3 : dwell 1 | dwell 1 (p = 1) |
| duetti (REFUSED by D1; for the record) | floor | light 14 : approach 8 : dwell 1 | floor | approach 2 |
| preludes (prelude arm) | light 5 : dwell 3 : approach 2 | approach 64 : light 52 : dwell 26 : deceptive 7 | approach 8 : light 7 : dwell 3 | approach 21 : dwell 13 : light 7 : deceptive 1 |

So the far point's half cadence (`dwell`) is reachable only from the sinfonias. Under the
inventions table every middle seam is `approach`, and the far point and exposition take the floor.

### 2.3 The draw: `src/planner/seam_grade_draw.py` (new, 67 statements; largest function 15)

```python
StationTable = dict[str, dict[str, int]]
@dataclass(frozen=True)
class SeamGrade:
    arrival_bar: int; from_key: str; incoming: str; station: str; grade: str
    woven: bool = False                           # the woven sinfonia's surface (§14 Q2)
    @property
    def stamp(self) -> str                        # the grade the stamp WRITES (D7; §14 Q2)
@dataclass(frozen=True)
class SeamGrades:
    slice_name: str
    grades: tuple[SeamGrade, ...]                 # one per interior arrival, in bar order
    def at(self, *, arrival_bar: int, incoming: str) -> SeamGrade
        """Asserts exactly one grade drawn for the bar, and that its incoming key agrees:
        a mismatch means the draw and the grid read different key journeys."""
def load_station_table(*, slice_name: str, path: Path | None = None) -> StationTable     # §2.2
def grade_weights(*, types: dict[str, int]) -> dict[str, int]
    """Type counts -> grade weights in SEAM_GRADES order, zero weights dropped; empty -> the floor."""
def draw_seam_grades(*, slice_name: str, key_journey: list[tuple[int, str]], seed: int,
                     woven: bool, tracer: Tracer = NULL_TRACER) -> SeamGrades
```

Module-private: `_TABLE = "interior_cadence.yaml"`, `_GRADE_OF_TYPE` (the D2 map, since extended
with `evaded` → `deceptive`), `_FLOOR = {"light": 1}`, `_EPISODE_STAMP` (the D7 map: `deceptive`
stamps `light`; moved here from the stamp module, §14 Q2), `_WOVEN_STAMP = "light"`,
`_MAX_WORK_SHARE = Fraction(1, 2)`. `woven` is required and never enters the draw: it names the
surface the grades will be stamped on, so a seed draws the same grades either way.
`draw_seam_grades` does the following:
- asserts a non-empty `slice_name`, naming `cadence_vocabulary` (L021);
- asserts that consecutive journey keys differ, and that the journey's bars strictly ascend;
- loads the table (the path is `common.constants_root.MINED_DIR`, new, re-exported by the facade);
- for each `(from_key, incoming)` pair over `key_journey[1:]`, reads the station with
  `seam_station`, the weights with `grade_weights`, and the grade with
  `rng.choices(tuple(w), weights=tuple(w.values()))[0]`;
- emits the two L1 lines (§5).

**The station of a seam is the station of the ARRIVAL it enters** (D3):
`development_stations.seam_station(*, key_journey, arrival_bar) -> str` is S0's `station_at` over
the planned journey:
- `exposition`: the arrival comes before the first pitch-class departure from home;
- `return`: the arrival is `tonic_return_bar`, the last home area, and not the first;
- `far_point`: the arrival is `far_point_bar` over the WHOLE journey (greatest `fifths_distance`,
  ties to the later arrival);
- `middle` otherwise.

It asserts that the bar is an interior arrival. A journey that ends away from home has no return
station, as the mine has none. **There is no exposition refusal.** The earlier draft refused such a
journey "rather than grading from a station the table never held". Its premise is false: the
preludes hold 10 exposition rows, and the imitative tables' empty exposition floors to `light`
exactly as their empty far point does.

**One rule, two different counted objects.** The table counts every interior cadence by the station
of its OWN bar, non-seam cadences included (the preludes' 10 exposition rows are such). The draw
reads it at a seam's arrival. The rule is shared; what it counts is not.

---

## 3 · Stamping

### 3.1 Threading: `plan_harmonic_grid(..., seam_grades: SeamGrades | None = None)`

`seam_grades` is a `plan_harmonic_grid` parameter (followed today by `authored` and `walked`),
positional-or-keyword like the others. It is
threaded as a REQUIRED keyword into `_apply_harmony_passes` (one caller), and on to the imitative
pass ONLY. `harmonic_planner.py` stays at 76 (grandfathered). The `pivot_seams` docstring there now
says that the device schedule always sets `pivot_seams` and the imitative model sets it from
`confirm_key_seams` (the old "device_schedule sets it" was already stale).

The model draws inside the existing `plan_harmonic_grid(` call in `imitative.build_spans`, so
`imitative.py` stays at 79 (grandfathered) and `build_spans` at 18:

```python
seam_grades=draw_seam_grades(
    slice_name=brief.cadence_vocabulary, key_journey=harmonic, seed=brief.seed,
    woven=is_woven(brief=brief, pair=pair),
    tracer=tracer) if brief.confirm_key_seams else None,
```

The refusal is the imitative pass's (D6 step 3), never `plan_harmonic_grid`'s (D8).
`device_schedule_model` passes no grades until the prelude arm.

### 3.2 The stamp: `src/planner/harmonic_planner_seam_grade.py` (new, 37 statements; largest function 10)

```python
_ROMAN_BY_SEMITONE: tuple[str, ...]            # MOVED from harmonic_planner_seam.py
def applied_dominant_numeral(*, from_key: str, incoming: str) -> str
    """MOVED from harmonic_planner_seam._applied_dominant_numeral and made PUBLIC (importers: this
    module, harmonic_planner_windows). V/x, x = the incoming key's degree in the OUTGOING key, cased
    by the incoming mode. NEW RULE: returns plain "V" when incoming == from_key (an approach into
    IV/iv, whose first half is the outgoing key's own V), never "V/I"."""
# The D7 remap (deceptive -> light) lives in the draw module as `_EPISODE_STAMP`, read through
# `SeamGrade.stamp` (§2.3; moved there by §14 Q2).
def blocking_dominant(*, first: Proto, second: Proto, seam: SeamGrade) -> str
    """Why the grade cannot be stamped -- a half it re-stamps already carries secondary_target,
    force_dominant or is_dominant_prep -- as 'already carries a functioning dominant (<flags>)',
    or "" when nothing blocks."""
def stamp_episode_seam(*, first: Proto, second: Proto, seam: SeamGrade) -> tuple[Proto, Proto] | None
def seam_trace_line(*, seam: SeamGrade, stamped: tuple[Proto, Proto] | None, reason: str) -> str
```

`stamp_episode_seam`:
- **Asserts** that the halves are adjacent (`first.end == second.start`), that both halves'
  `local_key == seam.from_key` (a stamp never re-keys; §9). It writes `seam.stamp`, which asserts
  that the grade is in the vocabulary.
- **light:** the second half gets `secondary_target=incoming`,
  `numeral_override=applied_dominant_numeral(from_key, incoming)` and `seam_grade="light"`. The
  first half is untouched.
- **approach:** the first half gets `secondary_target=dominant(key=incoming)` with its numeral, and
  the second half is stamped as for light. Both get `seam_grade="approach"`.
- **dwell:** both halves are stamped as for light, `seam_grade="dwell"`.
- **deceptive:** stamped as `light` (D7).
- **Never sets `is_dominant_prep`.** `tonal.seam_pivots` excludes that flag, and the renderers read
  it as a cadence's pedal.
- **Returns `None`** when `blocking_dominant` names a flag. That is today's "already a functioning
  dominant" rule, now extended to the first half whenever the grade re-stamps it. It was silent until
  now; tracing it is new.

The module imports only `dataclasses.replace`, `Proto`, `key_planner` (`dominant`, `is_major`,
`tonic_midi_class`) and the `SeamGrade` record, so there is no cycle. `harmonic_planner_seam` imports it, never the reverse.

**The grid contract is unchanged.** A `secondary_target` proto carries its `numeral_override`. The
chord is `dominant_triad_pcs(target)`, and `_resolve_chord`'s secondary branch gives it function `D`.
The raised tones land in `raised_natural_pcs`, the checker's chromatic warrant. For `approach` the
first slot's target is the incoming key's DOMINANT, so its raise is that key's raised fourth. For
example, C→G gives `V/II` (A major, C♯ over C, raises {0}), then `V/V` (D major, F♯, raises {5}).
`key_planner.dominant` keeps the mode, so G→Em approaches through `V/iii` (F♯–A♯–C♯: two raises)
and then `V/vi`.

**The fields.**
- `Proto` gains a trailing `seam_grade: str = ""` (`harmonic_planner_proto.py` 12 → 13).
- `HarmonicSlot` gains a trailing `seam_grade: str = ""` (`domain_harmony.py` 26 → 27). Every
  constructor passes keywords.
- `resolve_protos` copies it: one keyword inside the existing `HarmonicSlot(` call
  (`harmonic_planner_resolve.py` 75 → 75).
- The `a_slot` test builder gains the keyword.
- `formal_planner_trace` tags each slot's `L2h` line ` seam=<grade>` (8 → 9).
- `harmonic_planner_windows` imports the helper from its new home (70 → 70).

**Deferred to the prelude arm (§10):** the figuration stamp (the triple-metre `approach` → `light`
and `dwell` → `light` mappings), `stamp_deceptive_arrival`, and the list-length rule. That rule: a
figuration `approach` replaces one whole-bar proto by two, so the prelude pass collects replacements
as window → `tuple[Proto, ...]` and flattens ONCE after the bar loop, with a must-reject fixture of
two figuration seams where the first is drawn `approach`. The imitative pass never changes the list's
length, because an episode bar already has two halves.

### 3.3 The passes

- **Imitative pass** (`_apply_seam_applied_dominant_imitative(protos, key_journey, owner,
  total_bars, bl, seam_grades=None, tracer=NULL_TRACER)`): rewritten to the D6 table, 23 of 30
  statements (was 24). As built:
  - `_cadence_joint(before=owner[b-1], at=owner[b])` names the reason: `the {template} cadence in
    {key} on the bar before is the joint`, or `the arrival bar is cadence-owned, so the cadence is
    the joint`.
  - The episode bar's two half-bar windows are looked up and ASSERTED present.
    `_episode_bar_protos` plans two halves per episode bar in every metre, and no pass changes their
    windows.
  - Deleted: the old "no second half-bar proto -- skipped" trace (now that assert), and the dead
    skip-family test (`EpisodeSpec` has no `figure_family`, so it never fired).
  - The module docstring no longer says every interior seam is voiced.
  - `harmonic_planner_seam.py` 52 → 53: the numeral helper moved out (−4), and the joint helper and
    the D6 checks came in.
- **Prelude pass** (`_apply_seam_applied_dominant`): NOT touched in this arm. It keeps the fifth-up
  restriction and its hard-coded `"V/V"` (§10).
- The two passes still no-op on each other's owners (the additive proof stands).

### 3.4 The half-bar clock: prelude arm only (§10)

The clock runs only on the device-schedule `half_bar` path and never on the imitative model. Its
`seam_grade` mark, which keeps a deceptive arrival's vi for the bar, lands with the prelude arm.

---

## 4 · Annotation (built)

- `tonal.seam_pivots(grid, bar_length) -> dict[int, str]` keeps its detection rule: a `V/` numeral,
  not `is_dominant_prep`, where the next slot's key differs. The text now comes from `_pivot_text`
  (tonal.py 45 → 55; `seam_pivots` 9, `_pivot_text` 10):
  - **no grade on the pivot slot → the bare numeral** (D10), as today, so the prelude's `Mod`
    marks do not move;
  - **a grade → `"{grade} {chain}"`**. The chain walks back over ADJACENT slots that carry the
    SAME non-empty `seam_grade` in the SAME `local_key`. Consecutive equal numerals are
    deduplicated, and the chain is joined `->`: `approach V/II->V/V`, `dwell V/V`, `light V/vi`.
    An ungraded secondary slot (a sequence bloom, a planned secondary, a dominant prep) ENDS the walk,
    and so does a change of `local_key` (the previous seam's area). So a sequence `V/V` right before
    a `light` C→Am pivot reads `light V/vi`, never `light V/V->V/vi`.
- `build_running.build_marks_spans` is unchanged in shape: `Mod {key} ({pivots[bar]})`. Only its
  docstring and comment examples changed (79 → 79).
- `validate._check_mark` is unchanged in logic (69 → 69). It compares the parenthesised text to
  `seam_pivots`' text exactly, so a wrong grade word and a wrong chain are both refused.
- The text is ASCII by convention (`definitions.md` §9; `annotation/model.py` now cites §9, not §6):
  `->`, never the arrow glyph.
- `annotation.md` §5 and §9 describe the graded mark.

---

## 5 · Trace and predictions

**The trace (flat mode).** The L1 lines print ABOVE `L1 KeyJourney`, because `build_spans` runs
before `formal_planner` emits it.

```
L1 SeamTable inventions: exposition=floor middle=approach:7 far_point=floor return=approach:1,deceptive:1
L1 SeamGrades inventions: G@13 approach (middle), Dm@21 light (far_point), C@29 deceptive (return)
L1 SeamGrades <slice>: no interior arrival
L2h Harmony: imitative seam bar 12 elides a pivot into G (V/II->V/V -> I at bar 13, grade=approach, station=middle, carried by the episode figure, no cadence)
L2h Harmony: imitative seam bar 20 into Dm at bar 21: the comma_puntata cadence in G on the bar before is the joint; drawn light (far_point), not stamped
L2h Harmony: imitative seam bar {b-1} into {X} at bar {b}: the arrival bar is cadence-owned, so the cadence is the joint; drawn {grade} ({station}), not stamped
L2h Harmony: imitative seam bar {b-1} into {X} at bar {b}: already carries a functioning dominant ({flags}); drawn {grade} ({station}), not stamped
L2h Harmony bar 12 C V/II D seam=approach
L2h Harmony bar 12+1/2 C V/V D seam=approach
```

The per-slot lines carry the OUTGOING key (the stamp never re-keys). A remapped grade reads
`grade=deceptive->light` in the stamped line. Every unstamped seam has one
format with a reason (D9). The cadence reason names the template, not "carried", because it
describes a stamped interior cadence as well.

**Predictions** (on paper before the confirming compose; one compose per cell, §7):

- **P1.** The error count of every cell is unchanged.
- **P2.** Notes move only inside the episode that owns a stamped `b-1` whose grade is `approach` or
  `dwell`. The episode renders as one solve, so a move anywhere in that episode is legal. A `light`
  or cadence-joint seam moves nothing.
- **P3.** The draw per table follows §2.2's table after D2.
- **P4. Invention C/1000** (journey C@1 G@13 Dm@21 C@29; carried cadences at bars 20 and 28; G@13
  budget-demoted):
  - Only G@13 is stamped: middle, `approach`. Bar 12 becomes V/II (A–C♯–E, raises {0}), then V/V
    (D–F♯–A, raises {5}), and the mark reads `Mod G (approach V/II->V/V)`.
  - Dm@21 and C@29 get cadence-joint traces, and their marks are unchanged.
  - In the other invention cells, the graded seams are the interior arrivals minus the carried
    cadences: typically one per seed, always `approach` (the inventions' middle has p = 1).
  - The `chord_not_stated` count may rise by at most one per approach seam (the new V/II slot's root
    must sound in its half).
- **P5. Duetto G/1.** The duetto is continuous, so every seam is episode-owned. If the before-trace
  confirms the journey G–D–Em–Bm–G:
  - D (middle): `approach V/II->V/V` (raises G♯, then C♯);
  - Em (middle): `approach V/vi->V/ii` (A♯, then D♯);
  - Bm (far point, floor): `light V/v`, unchanged;
  - G (return): `approach V/bIII->V/bVI` (no raise: every chord tone is diatonic in Bm) or `light
    V/bVI` (deceptive → light), 1 : 1.
  - The earlier draft's "`Mod D (light V/V)` per the draw" and "the Bm approach a half cadence"
    cannot occur under the inventions table.
- **P6. Sinfonia.** The grid follows the sinfonias' table. The sound changes only where the weave
  sounds a raised natural (`weaver_search.py`, through `weave_alteration.sounded`, #0411). Its
  checker runs with `grid=None` (`driver_pipeline.py`), so the chord rules are blind there and Bob
  is the only gate.
- **P7.** The incoming leading tone sounds in the second half of each stamped `b-1`, unless
  `spell_lines` suppresses it (#0411, `e530b0c7b`: a leading tone that does not lead is reverted).
  Count the suppressions per cell. If they are widespread, that is a surprise, and a stop.
- **P8.** Cross-relation warnings at an approach pair (C♯, then C♮ passed under V/V in C→G) are
  possible. Report them.
- **P9.** W1's `L2 Cause station=` and `L2 Cause far_point` lines are identical before and after
  (D3 is a no-op on these journeys).

The draw's variety across seeds is tested compose-free (§6), not by composing more seeds.

---

## 6 · Tests (as built; written while building, run only at the gate)

**`tests/seam_grade_draw_test.py`** (new):
- **The loader's must-rejects:**
  - the file is missing (the message names the mine);
  - `cleaned.by_station` or `cleaned.per_work` is missing or not a mapping;
  - a station is unknown or missing;
  - a station is not a mapping;
  - a type is outside the vocabulary, or is `unknown`;
  - a count is `1.5`, `"3"`, `True`, `-1` or `None`;
  - the by-station and per-work counts disagree;
  - a `per_work` value is not a list;
  - the table has no rows;
  - one work holds more than half the rows. **Accepted exactly at half.**
- **The map:** every type maps to its grade, Phrygian → `dwell` included. The map covers every
  corpus type but `unknown`. An empty station takes the floor. Types sum into their grade and zero
  weights drop. The weights follow `SEAM_GRADES` order, not table order. An ungraded type is refused.
- **The draw:**
  - it refuses an undeclared vocabulary (the message names `cadence_vocabulary`), a repeated
    journey key, and a slice past the bound;
  - a journey with no interior seam draws nothing;
  - each seam records its keys and station;
  - it replays through `axis_rng(seed, 733)`, one draw per seam;
  - tied counts in any table order draw identically;
  - the two L1 lines are traced;
  - `at()` returns the seam drawn for the bar, and refuses an unknown bar and a mismatched incoming
    key.
- **The D018 distribution check** replaces the earlier draft's pooled five-seed test. It runs
  compose-free over 400 seeds, per station, over each committed table that loads, BEFORE any owner
  remap. Every drawn grade has positive weight, and each share lies within 0.10 of its weight share.
- **Data checks over the roster** (no genre names, M010):
  - every `data/genres/*.yaml` with `confirm_key_seams: true` declares a `cadence_vocabulary`
    whose table loads;
  - the resolver carries each declared vocabulary to the brief;
  - the resolver refuses a vocabulary that is a path (`../inventions`, `inventions/..`, `a\b`, `.`,
    `..`);
  - every committed `interior_cadence.yaml` loads or fails only the bound. The duetti fail it.

**`tests/development_layout_test.py`** (extended; the existing asserts stay green):
- home is the tonic pitch class, not the key string (C–G–Cm puts Cm at `return`);
- a station tie goes to the later arrival (C–G–F);
- a parallel-mode first arrival is the `exposition`;
- a journey that ends away from home has no return station;
- every token is in `JOURNEY_STATIONS`;
- a bar that is not an arrival is refused.

**`tests/seam_pivot_test.py`** (extended; the prelude checks are untouched in this arm):
- **Positive:**
  - `light` stamps the last half only;
  - `approach` chains V-of-the-dominant into V-of-the-arrival;
  - `dwell` holds V/incoming across the bar;
  - `deceptive` is stamped `light`;
  - an approach into a minor key;
  - an approach into the subdominant reads plain `V`;
  - a figuration seam is left to the other pass, even with `seam_grades=None`;
  - a carried-cadence seam and a cadence arrival are traced, not stamped;
  - `light` over a dominant first half is still stamped;
  - `approach` over a dominant first half is left as is and traced.
- **Must-reject:**
  - an entry before an arrival;
  - an episode seam without grades;
  - an episode bar without its halves;
  - halves keyed off the outgoing key;
  - halves that are not adjacent;
  - a grade outside the vocabulary.

**`tests/harmonic_planner_test.py`**: the seam leading-tone fixture, through `resolve_protos`. An
approach C→G gives `raised_natural_pcs` `{0}` in the V/II slot and `{5}` in the V/V slot, function
`D` on both, and `seam_grade` copied onto both slots. A light seam leaves the first half unchanged
and gives `{5}` in the last. The assertions are exact, so a swapped stamp fails them.

**`tests/annotation_build_test.py`** (`CheckSeamPivotText`):
- `Mod G (approach V/II->V/V)`;
- `dwell V/V`, deduplicated;
- an ungraded pivot reads the bare `V/V`;
- the walk-back skips an ungraded applied dominant: a sequence `V/V` on the half right before a
  light C→Am pivot reads `light V/vi`;
- the walk-back stops at the previous seam's key.

`build_sample_annotation` takes an optional `plan`, so a graded grid is annotated from the plan it
belongs to.

**`tests/annotation_validate_test.py`:** a graded seam pivot is accepted. The labels `light V/V`,
`approach V/V` and `V/II->V/V` are rejected where the grid realises `approach V/II->V/V`.

**`tests/formal_planner_test.py`:** the only pre-compose run of the model wiring. A confirming
imitative plan (`confirm_key_seams=True`, `cadence_vocabulary: inventions`) yields:
- one `L1 SeamGrades` line;
- one `L2h` seam line per interior arrival (D9);
- no `deceptive` grade on the grid;
- graded pivot slots equal to the stamped lines, at least one.

The same brief without `cadence_vocabulary` is refused, with a message that names it.

**Moved-constant coverage:** `tests/analysis/journey_stations_test.py`, `cadence_hygiene_test.py`,
`cadence_report_test.py`, `tests/cadence_mine_test.py`, and `tests/analysis/selection_test.py`,
whose `"LOWER BOUND"` assert survives the caveat edit. **Automatic:** `brief_keys_test` (the key has
a reader) and `axis_draw_test` (733 is distinct: `_EXISTING_SALTS` is derived from the tree, and
`AXIS_SALTS` carries 733).

---

## 7 · Gate

- **Tests:** targeted pytest on §6's files plus `tests/cadence_family_test.py`,
  `tests/close_append_test.py` and `tests/piece_checker_harmony_test.py` (the guards of the
  2026-08-07 ruling). Never the full suite.
- **Lawcheck:** `--new-only` on every touched file.
- **M008, measured directly** (`check_m008._statement_lines`):

  | module | before → after | note |
  |---|---|---|
  | `planner/seam_grade_draw.py` | NEW → 67 | largest function 15 |
  | `planner/harmonic_planner_seam_grade.py` | NEW → 37 | largest function 10 |
  | `planner/harmonic_planner_seam.py` | 52 → 53 | imitative pass 24 → 23 |
  | `planner/development_stations.py` | 11 → 26 | `seam_station` 13 |
  | `planner/harmonic_planner.py` | 76 → 76 | grandfathered; must not grow |
  | `composition_model/imitative.py` | 79 → 79 | grandfathered; `build_spans` 18 → 18 |
  | `brief/brief_resolver.py` | 99 → 99 | grandfathered |
  | `annotation/tonal.py` | 45 → 55 | `seam_pivots` 9, `_pivot_text` 10 |
  | `common/domain_harmony.py` | 26 → 27 | |
  | `common/domain_brief.py` | 71 → 72 | |
  | `planner/harmonic_planner_proto.py` | 12 → 13 | |
  | `planner/formal_planner_trace.py` | 8 → 9 | |
  | `common/constants_form.py` / `constants_cadence.py` / `constants_planner_axes.py` / `constants_root.py` | 28 → 30 / 52 → 53 / 28 → 29 / 1 → 2 | |
  | `harmonic_planner_resolve.py`, `harmonic_planner_windows.py`, `build_running.py`, `validate.py`, `brief_keys.py`, `brief_slice.py` | 75, 70, 79, 69, 13, 8, unchanged | |
  | `analysis/harmony/cadence_mine.py` / `analysis/form/journey_stations.py` | 26 → 25 / 37 → 36 | the constants moved out |

- **Workflow:** `workflow/tools/validate.py`, then the log entry, then ask the operator before
  committing.
- **Composes: the imitative matrix only.** Invention 1-bar and 2-bar (from brief YAMLs:
  `--home-key` is refused beside a brief), duetto and sinfonia, × C, G, Am, Dm, at seed 1000, plus
  the duetto G/1 reference. Each before/after pair is taken in ONE checkout with the patch recipe
  (`git_sop.md`; never `git stash` in a worktree), on one base. If the drain session or the W7
  re-sweep lands mid-build, rebase and take the pair again.
- **E010:** zero errors in every cell before anyone listens.
- **Bob, then Chaz.**
  - Bob reads blind, asked only "where does the music arrive somewhere?", on three pieces: invention
    C/1000 (2-bar), duetto G/1, and one sinfonia cell with a stamped seam that is not `light`.
  - Chaz reads `L1 SeamTable`/`SeamGrades` against the table, and the `L2h` lines plus the `seam=`
    tags against the grid.
  - Bob's pass releases the change and his refusal ends it (2026-09-21).
- **E011.** Fact (c) holds: `light` is today's pivot, so only `approach` and `dwell` move notes.
  The provenance is named faults: F3, by the external assessor on the duetto, and Bob's "nothing
  lands" on the prelude (#0404). So the 2% bar does not apply to the change as a whole.
  - **Report the moved share per cell anyway.**
  - The invention cells will be well under 2%: about one half-bar per seed, measured at 1.40–1.57 %
    as an upper bound on C/1000, Dm/1000 and G/1001.
  - The invention's own F3 evidence was a measurement (#0467), not a listener.
  - **Put that to the operator at the commit ask**; do not settle it silently.

---

## 8 · Doc drift (same commit)

The imitative arm's bill, done with the build:
- **This spec**, rewritten to D1–D10.
- **Charter `algorithmic_fingerprints.md`:**
  - §3.4's preludes row (96 works, 462 raw, 219 cleaned, cleaned median 2, hygiene 39/88/67/49);
  - "the far point earns 4" (4 across the three imitative slices, all sinfonias; the preludes add
    18);
  - the §9 PAC row (cleaned 43.4 %, the plurality; it leads middle, far point and return, while IAC
    leads the exposition);
  - W3's Mechanism, Prediction, Ruling and Status;
  - a bracket on §5.1 item 8 recording the D1 bound.
- **`algorithmic_fingerprints_specs.md`:** the stale hand-list instruction dropped (the axis test
  derives the salts) and the S3 status.
- **`interior_cadence_confirmation.md`:** the status header (the ear is Bob's since 2026-09-21);
  §4.2/§4.4 (grading built for the imitative genres); §4.3a (the labels); §5 (the prelude-proxy
  ruling superseded, and the stale "~0 in the inventions" caveat); §6 (the fixture is real); §8 (the
  misattribution).
- **`duetto_genre.md` §3's draft YAML** and **`data/genres/duetto.yaml`**: the misattribution
  "the one sanctioned interior arrival, `axes.md` §7" (that section says only "subtle ... never a
  heavy mid-piece halt").
- **`harmonic_grid.md`:** `root_pc` and `seam_grade` in Types; the seam-pass rows in Construction;
  the stale "V/V only by construction".
- **`cadence_planner.md`:** the continuous zeroing and #0490's carried cadences.
- **`annotation.md`** §5 and §9.
- **Cross-links:** `cadence_redesign.md` §6.3/§7.6 and `harmonic_journey_spine.md` §2.2, plus the
  §1.3 "over-aggressive" note, recorded as NOT reconciled (§2.1).
- **`grammar.md`** (the genre block), **`data/genres/_readme.md`**, and **`brief_resolver.md`** (the
  slice-valued keys, `device_grammar` included, which W1 never registered).
- **`data/mined/_readme.md`:** the `interior_cadence.yaml` row now names its reader, and the :21
  pointer is fixed.
- **`workflow/survey_2026-09-14_uncompleted_work.md`:** the `prelude_interior_cadence.yaml` item is
  closed as superseded. That file is a frozen RECORD with no reader; W3 reads the slice-neutral
  table.
- **`canon_breathing_solution.md` / `canon_breathing_specs.md`:** the numeral helper's new home and
  name.
- **Docstrings:**
  - `harmonic_planner_seam.py` (the module and the imitative pass);
  - `harmonic_planner.py` (`pivot_seams`, `seam_grades`);
  - `formal_planner_trace.py`, `domain_harmony.py`, `domain_brief.py`, `brief_slice.py`;
  - `annotation/tonal.py`, `build_running.py`, `validate.py`, and `model.py`'s §6 → §9 cite;
  - `cadence_mine.py` and `cadence_mine_report.py`'s caveat, and the four re-mined artefacts that
    carry it;
  - `composition_model/base.py`'s `align_journey` and its `formal_planner.py` call-site comment
    (both claimed an imitative override that does not exist).
- **Genre YAML comments:** invention, duetto, sinfonia.

**#0467 takes no pointer:** it is archived `implemented`, `fe0ea91e5`. The prelude arm's own doc bill
is in §10.

---

## 9 · Hard stops (corrected)

- Any re-keying of `local_key` at a seam. The stamp asserts against it.
- A seam grade setting `is_dominant_prep`.
- An ENTRY-owned `b-1` at an interior arrival: asserted, naming `ArrivalPrecededByEpisode`, which
  checks only the development span. A carried cadence at `b-1` is a traced, legitimate skip (D6
  step 4). The earlier draft's stop ("no episode bar before an arrival ... is the stop"), built
  literally, would have aborted every invention seed.
- A note moving outside the episode that owns a stamped `b-1`.
- Any W1 placement or station change caused by D3.
- An at-cap module growing (`harmonic_planner.py` 76, `imitative.py` 79 and its `build_spans` 18,
  `brief_resolver.py` 99).
- One confirming compose per cell. Any surprise is a stop.

---

## 10 · Deferred: the prelude arm (after S1.0 is on `master`)

- **`_apply_seam_applied_dominant`:**
  - drop the fifth-up block and the hard-coded `"V/V"`;
  - add `stamp_figuration_seam` (triple-metre `approach` → `light`; `dwell` → `light`) with the
    flatten-after-loop rule and its must-reject fixture (§3.2);
  - add `stamp_deceptive_arrival` (the arrival's whole-bar figuration proto → `root_degree=6`,
    `local_key` staying the incoming key, `seam_grade="deceptive"`);
  - give it its own `seam_grades` refusal;
  - invert `seam_pivot_test.py`'s `check_leaves_non_fifth_seam_unvoiced` and fix that module's
    docstring.
- **`harmonic_planner_clock._splits`** gains `and not proto.seam_grade` (0 statements), with two
  fixtures in `half_bar_clock_test.py`: an `approach` pair of half protos is untouched, and a
  deceptive arrival holds.
- **`device_schedule_model.build_spans`** (28/30; module 78/80) draws through a one-line helper in
  `device_schedule_spine.py` (41).
- **`cadence_vocabulary: preludes`** in `prelude.yaml` and `praeludium.yaml`.
  `motion_preludes` has no table.
- **The trace.** Tree mode discards flat lines (`tracer_pipeline.get_output`), so the grades need a
  plan-tree node in a sibling module (`device_schedule_plan_tree.py` is at 78/80). The CLOCK node
  (`device_schedule_plan_tree_break.clock_node`) counts every bar with more than one window as a
  clock split, so it would miscount approach bars.
- **`device_schedule_texture.auto_texture_sequences`** tests the literal `'V/V'`. A non-fifth or
  approach seam would keep the locked parallel sixth under a raised leading tone (R014).
- **Gate the approach split on `harmonic_rhythm` as well as `has_half_bar`.** The praeludium is
  a bar-clock piece.
- **One-bar key areas:** a deceptive stamp and the next seam's stamp can land on one proto. Test it
  or refuse it.
- **Prelude non-locality.** `seat_spun_cell` and the register DP move notes away from the seam, so
  the note-locality stop (§9) needs restating for the prelude.
- **The imitative pass's refusal and the device schedule.** A device-schedule piece with a
  CADENCE-owned bar just before a key change would reach the imitative pass's `seam_grades`
  refusal (D6 step 3), because that pass skips only figuration owners. No such piece is reachable
  today (`key_journey_over_seams` puts the return at the final cadence's FIRST bar, so the bar before
  it is figuration). The arm either threads the prelude's grades or narrows that check.
- **Prelude C/1000 prediction** (measured on `a83280f0c`): three seams, b8 C→G, b11 G→Em and b17
  Em→C. ONE is reachable: b16, spun_parallel, the non-fifth Em→C, labelled `V/bVI`. The outgoing
  bars b7 and b10 are spun_dialogue, a skip family.
- **Its doc bill:**
  - `interior_cadence_confirmation.md` §4.3 (the prelude pass voices every seam);
  - the `harmonic_planner_clock` module docstring;
  - the `device_schedule_model.py` comment at the grid call;
  - `harmonic_planner_seam.py`'s prelude-pass docstring;
  - the prelude and praeludium YAML comments.
- `MIN_SEVENTH_SPAN` (§11).

---

## 11 · `MIN_SEVENTH_SPAN`: homed here, and the imitative arm cannot reach it

`MIN_SEVENTH_SPAN = Fraction(3, 4)` (`common/constants_harmonic_grammar.py`) came to W3 from #0404's
`superseded` closure (charter §5.1 item 13). The imitative arm cannot reach it:
- The gate acts only through a `QualityContext`. `imitative.py` passes one only behind
  `draw_chord_quality`, which no genre YAML sets.
- Secondary (seam) slots never draw a quality.
- Its live reach is the device-schedule family: every 3/4, 3/8 and 6/8 bar, and every half-bar-clock
  half.

It rides the prelude arm, which must:
1. Count what the gate vetoes per prelude (`tools/research/probe_chord_span_quality.py`).
2. Weigh that against #0404's corpus refutation. Bach's seventh share is flat across span bands,
   0.463–0.635 over 9,791 spans. The gate is a proxy for what the figure can sound, not a corpus
   fact, and its own comment names the durable form as an onset gate at the realisation layer.
3. Test the one W3 interaction. The prelude's deceptive vi, held as one whole 4/4 bar (span 1 > 3/4),
   can draw a vi7 that the figure then fails to state.

Readers to keep consistent: `quality_draw.py`, `quality_invariants.py`,
`tools/research/texture_grammar_line.py`, `tests/chord_quality_test.py`. It is ear-gated.

---

## 12 · "The close DECELERATES": W3(d), measure first, then a separate commit

Bob's S2b fault (charter §4 W1) was homed here and to `unified_close.md` by §5.1 item 13. It is not in
the seam build. On `master`, invention C/1000 (`D:\projects\serenda\output\f0496_base` (deleted 2026-10-06), 2026-09-22):

| symptom | what the output shows | where it lives | reach |
|---|---|---|---|
| a dominant planned but not sounded | bars 34–35 are `device=dominant_prep`; the grid plans V/V then V (`_apply_dominant_prep`, `DOMINANT_PREP_BARS_FINAL = 2`), but bar 34 warns `chord_not_stated` on both halves ("D A never sound") | the free tail snaps only to the END slot (`render_free_tail_prep._free_tail_snap_targets`), so the V/V slot is never a target | renderer; W3(d) |
| deceleration | the bass holds G3 for two bars; bar 36's second half is quavers | the pedal path (`render_free_tail`, `tail_is_pedal` via `render_seams._span_is_dominant_prep`); bar 36 is the retrieved Bach final | renderer (W3(d)) and the final (`unified_close`) |
| no 4-3, no trill | — | `_retrieved_final_spec` sets `tells=()` by design; `bach_finals.json` rows have no suspension or ornament field | `unified_close.md`; W3's grid cannot reach it |

**The W3(d) steps:**
1. Bob re-reads the close on current `master`. His S2b read predates #0490, but the post-#0490
   close has the same shape.
2. Measure Bach's last three body bars before the final in the 15 inventions: the bass attack
   rate, and whether a held dominant pedal of a bar or more occurs. Read `data/mined` first and
   `canonical.db` only as a fallback.
3. Find the root cause, then fix at the source: the pedal choice or the prep bar's snap targets.

It is a separate commit because it moves the close's notes, which the seam arm's locality stop
forbids. The 4-3 and trill half needs new design: a derived suspension field on the finals and an
ornament carrier on the retrieved penultimate. It is a question for the operator: does that become a
`unified_close` stage? It is not filed.

---

## 13 · What the build corrected, and what is left open

**Corrections to the earlier draft:**
1. The grading is re-derived from `cleaned.by_station`, not pinned by `interior_cadence_confirmation.md`
   §5.
2. The two owed rulings are answered by §5.1 item 8, with the D1 bound.
3. Phrygian maps to `dwell`, not `light`.
4. The station rule extends `development_stations` with the pitch-class rule. There is no second
   rule (`journey_station_of`) and no exposition refusal.
5. The planner imports no `analysis`: the vocabularies moved to `common`, as `JOURNEY_STATIONS` and
   `CORPUS_CADENCE_TYPES` (not `CADENCE_TYPES`, which is taken).
6. The draw uses `axis_rng` and `SEAM_GRADES` iteration order, and has no `home` parameter. The
   specs index's hand-list note was stale.
7. The path refusal is `brief_slice.slice_name`'s, at resolve time, not the loader's.
8. The sizes: `domain_brief` 71 → 72, `brief_resolver` 99 (grandfathered, not 90), `domain_harmony`
   26 → 27 (not 20), and `harmonic_planner` stays 76.
9. The refusal lives in the imitative pass, not in `plan_harmonic_grid` (D8).
10. The stamp takes both episode halves (`stamp_episode_seam`); the earlier draft's `stamp_seam` had
    no half parameter.
11. "Already a functioning dominant" was silent before this build; tracing it is new.
12. Cadence-joint seams are skipped and traced. The earlier draft's stop is narrowed to entry-owned
    approaches.
13. The earlier draft's §5 example lines and its duetto "light V/V" alternative cannot occur under
    the inventions table. The far point's `dwell` is reachable only from the sinfonias.
14. The five-seed "pooled shares" test became the per-station D018 test.
15. #0467 is closed. The arrival-bar warnings come from the arrival-tonic rule in
    `harmonic_planner_windows`.
16. The stale "~0 in the two-part inventions" caveat was also in `cadence_mine_report.py`, which
    emits it into the artefacts. Both are fixed, and the four tables were re-mined for the caveat
    line alone.
17. W3(c) is withdrawn. `MIN_SEVENTH_SPAN` and the close are W3's (§11, §12).
18. `applied_dominant_numeral` is public, and reads plain `V` for an approach into IV/iv.
19. The loader carries three refusals beyond the earlier draft: a table with no rows, a non-mapping
    station, and a non-list `per_work` value.
20. `MINED_DIR` is the one engine-side name for `data/mined`, re-exported through the facade.

**Open (outstanding, not findings):**
- `MINED_DIR`: thirteen other modules re-derive `data/mined`. Converting them is mechanical and
  goes on the outstanding list. W3 added no fourteenth.
- **Operator:** the invention cells' E011 share (§7).
- **Operator:** a `unified_close` stage for the 4-3 and the trill (§12).
- **A design question for the operator's ear**, to raise at Bob's read: a seam behind a carried
  cadence gets no V/incoming, because the carried cadence is in the outgoing key (a PAC in G, then
  Dm enters bare). [2026-09-23: still open. Bob's read of invention C/1000 names exactly this --
  *"Straight from the G cadence to D3 ... Nothing prepares D minor"* (bar 18) -- as unprepared but
  "acceptable right after a cadence"; not a refusal. The two ruled questions are §14.]

---

## 14 · The two rulings, built (2026-09-23, `s/w3-land`)

The imitative arm was built on `s/w3-seams`, confirmed on paper, refused by blind Bob at two of its
own seams and parked on two questions (charter §4 W3, *Outcome*). The operator ruled both as
recommended on 2026-09-23 (charter §5.1 items 17 and 18). The arm is re-based onto `master`
(`2ec349827`: W1's layout settle, ruling (b), W6 §3-§3.4 and W4 all landed underneath it) as
`s/w3-land`, and the two rulings are built on top, designed here before code.

**Q1 (L010) -- ALLOW: an approach's first half declares the raises of the chord it moves into.**
- **The fault.** Invention C/1000 bar 12 (the parked build): the first half is V/II (A C♯ E) and
  declares only C♯, so a support voice under it takes C major's F natural -- D MINOR's collection --
  and the second half's V/V (D F♯ A) reverses it inside a beat. Systematic on every approach into a
  major key but IV.
- **The rule.** The stamp marks an approach's first half with `Proto.leads_into = incoming` (a
  dwell's first half already IS V/incoming; light never touches it). `resolve_protos` at its
  `raised` line declares `alterations_from_chord(V/incoming) - chord_pcs` beside the half's own
  raises (`_forward_raises`). C→G: V/II declares {C, F} (C♯, F♯), V/V declares {F}. The collection
  under the first half is D major, of which A major is V.
- **The guard.** A forward raise the first chord itself SOUNDS is not declared: re-spelling it would
  break the chord. Dm→Em: V/Bm (F♯ A♯ C♯) sounds pc 10, the diatonic B♭ that V/Em raises; the first
  half declares {C, D, F}, never pc 10. Tested exactly
  (`check_an_approach_first_half_never_respells_its_own_chord_tone`). On the journeys the imitative
  planner draws (diatonic degrees of home), only a minor-to-supertonic seam reaches it.
- **Partial, as ruled.** The declaration has no chord tone behind it, so the line speller's descent
  clause (`spell_line`, pass 1) keeps a stepwise-FALLING F natural there. Its docstring said that
  clause was unreachable under the one producer; it now names this second producer. The episode
  solver's own path (`counterpoint_spelling.realised_midi`) has no descent clause and raises every F.
- **Law.** L010 gains the seam-approach amendment (`laws.md`). It is the grid declaring a function's
  chord, so it is L010's warrant, not a figural licence.

**Q2 -- the woven sinfonia GOES LIGHT until W8 §5.**
- **The fault.** Sinfonia C/1000 bar 23: a `dwell` stamp reached the woven surface only as a
  respelling (B♭ → B in the drawn block), *"bass leaps a tritone (F2 to B2)"*. The weave sounds its
  own blocks and reads the grid only for alterations (P6), so the natural that happens to be in the
  block decides the outcome.
- **The rule.** The draw record names its surface: `SeamGrade.woven`, set from
  `composition_model.woven.is_woven` at the one call site (`imitative.build_spans`, a keyword inside
  the existing call; `build_spans` stays at 18). `SeamGrade.stamp` is what the stamp WRITES: the
  drawn grade, `deceptive` → `light` (D7, moved here from the stamp module), and on a woven surface
  every grade → `light`. The draw never reads the surface, so a seed draws the same grades on
  either (tested). `L1 SeamGrades` stays the pure draw (D9) with a `[woven: ...]` suffix; the
  stamped `L2h` line reads `grade=approach->light`.
- **Cost, accepted by the ruling.** Bob's one credit (sinfonia bar 17's applied-dominant chain) goes
  with the bar-23 class.

**Predictions for the one confirming compose** (the matrix of §7, seed 1000 × C/G/Am/Dm × invention,
duetto, sinfonia, plus duetto G/1; before = `master` `2ec349827`, and the parked arm re-based):
- **P10. The sinfonia's notes are byte-identical to `master`** in every cell. Under Q2 every woven
  seam stamps `light`, which is master's own pivot (fact (c)); nothing else in the arm reaches the
  weave's sound. Only the `Mod` label text differs, and the lean census writes no annotation.
- **P11. Against the parked arm, Q1 moves notes only inside an episode whose outgoing bar carries an
  `approach` stamp**, and inside it only toward the incoming key's collection (a natural of V/incoming
  raised in the first half). A `light` or `dwell` seam, and every cell whose seams draw neither,
  is identical to the parked arm.
- **P12. The error count of every cell is unchanged** from `master` (E010). No `unwarranted_chromatic`
  can appear at a first half: its new raises are declared on the grid.
- **P13.** The duetto and invention cells keep the parked arm's stamped seams (same draw, same
  stations), since `woven` is False there.

**Tests added** (§6's files): `seam_grade_draw_test` -- the woven surface draws the same grades and
stamps every seam light, the ordinary surface stamps the drawn grade but deceptive, a grade outside
the vocabulary has no stamp (must-reject), the woven draw's trace suffix; `seam_pivot_test` -- an
approach's first half leads into the arrival and the last does not, a dwell's first half leads
nowhere, a woven approach or dwell stamps light; `harmonic_planner_test` -- the approach's first half
declares {C, F} exactly, and the Dm→Em must-reject (its own chord tone is never re-spelled).

**Confirmed at the one compose, 2026-09-23** (the thirteen cells, on `master` `2ec349827`; before =
`master` and the parked arm re-based, each exported with `git archive` and composed in this checkout).
- **P10 holds exactly.** All four sinfonia cells are byte-identical to `master`. The parked arm had
  moved 0-5 notes there (bars 14 and 23, its approach and dwell seams).
- **P11 holds exactly.** Against the parked arm, Q1 moves 0-2 notes per cell, 17 of 8,842 in all, and
  every one is the incoming key's leading tone raised in an approach's first half, on beat 2 or 2.75:
  invention C/1000 bar 6 F3 → F♯3 (C→G, the bar Bob refused on the parked arm), invention G and
  duetto G bar 6 C → C♯ (G→D), duetto C bar 6 F2 → F♯2, duetto Am bar 36 G → G♯ in both voices
  (C→Am), duetto Dm bar 36 C → C♯, duetto G/1 bar 7 C4 → C♯4. Invention Am and Dm are identical
  (their approaches' first halves sound no natural that V/incoming raises).
- **P12 holds.** Every cell's error count equals `master`'s: 12 of 13 error-clean. The one error is
  invention G/1000 bar 35, `literal_repeat`, and it is `master`'s own (the dominant-prep pedal-tail
  loop that `s/prep-loop2` owns); the notes there are identical to master.
- **The arm against `master` (the E011 screen):** 187 of 8,842 notes moved (2.11 %), every one in a
  stamped approach bar: invention 2.69-3.43 % per cell (bar 6), duetto 1.93-4.39 % (bars 6 and 36, or
  7 on G/1), sinfonia 0. Ruling (b) moved the journeys, so the invention cells now sit above the
  2 % bar on their own; the provenance is a named fault either way (§7).
- **Targeted tests:** §6's files, the 2026-08-07 guards and the resolve-pass tests, 581 passed.

**Blind Bob** (rubric and `.note` only, asked "where does the music arrive somewhere?") on invention
C/1000, duetto G/1 and duetto Am/1000:
- **Invention C/1000: FIT.** Bar 6, the approach Q1 repaired, is credited: *"The chain of secondary
  dominants (A7 to D7/C to D6 to G) into bar 7 is clear and well paced"*, the arrival heard as
  prepared and landing.
- **Duetto G/1 and duetto Am/1000: NOT FIT**, each on faults on notes identical to `master`:
  parallel octaves at bars 28-29, the peroration's octave shadow at bar 43 (ruling (a)'s register,
  charter §5.1 item 15), the B-minor stagnation (bars 24-37); the recycled bars 22-35 and the
  dominant that slumps D♯ → D (bars 6-7, 10, 20-21) in the Am piece.
- **Chaz's attribution at W3's own seams: every stamp that moves notes is credited.** Duetto G/1 bar
  7: *"the key change is heard as a key change"*. Duetto Am bar 6: *"The pivot is audible"*. Duetto
  Am bar 36: *"Bar 36 prepares A minor"*. The parked arm's two refusals are gone: the F/F♯ reversal
  (Q1) and the woven respelling (Q2).
- **Two small things at W3's seams, neither a refusal.**
  - Duetto Am bar 36, beat 2.75: Q1's G♯3 under a held A4 is a passing major seventh (it was a ninth
    against G3). It is the trade Q1 makes: the bass now steps A3-G♯3 into the E-major half instead of
    G3 then G♯3 a sixteenth later, the reversal Bob refused on the parked arm.
  - Invention C/1000 bar 7: *"the octave G4/G3 is reached by leaps in both voices in the same
    direction (D4 up to G4 against B2 up to G3)"*. The approach's last notes are new (master reached
    the same downbeat by F♯4 → G4). The class is not W3's: nothing costs an episode's last vertical
    against the next ENTRY's first. The solver's `direct_perfect` term lives inside the episode
    (`solver_path`), and `_clears_seams` checked only parallels at a rep seam (since 2026-10-07 the
    rep seams are priced faults, `render_certified_seams.seam_faults`). Bob hears the same class
    on `master` (duetto G/1 bar 29, *"a hidden octave with a leap"* at a cadence). It is homed on the
    link/episode join work (`fingerprints_w6_episodes.md` §3.5), which owns that join.

**Landed** on the W4/W1 precedent: W3's own locus is credited at every seam it moves, the faults Bob
refused on the parked arm are cured, and the error count equals `master`'s.
