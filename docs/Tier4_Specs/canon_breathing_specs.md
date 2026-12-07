# Canon breathing — module specifications (companion to `canon_engine_specs.md`)

**Status: SPEC, 2026-09-04, for the design `docs/Tier3_Design/canon_breathing_solution.md`. SUPERSEDED BY
FOLD (corrected 2026-09-15; this line read "Nothing built."): stages S0–S4 LANDED @`55af8e76` (2026-09-05)
except S3.3, which the operator's scope ruling of 2026-09-05 dropped; `canon_engine_specs.md`'s header
records this companion as folded into the sections it named and superseded by them.**
A companion, not a second authority: each section below names the `canon_engine_specs.md` section it
becomes (or the spec it extends) when its stage lands, and the landing commit folds it there (L017). A
Tier 4 spec states what each module must do, not why (`docs/tier_structure.md`); the why is the design.
Conventions as in `canon_engine_specs.md`: new modules ≤ 80 SLOC / ≤ 30 per function (M008), unique
filenames (M006), pure (A008), typed, assert-not-raise, refusing at source with a message naming the fix
(L021); degrees 1-based; durations, onsets and delays in whole-note units; voices 0-based. Every checker
ships the fixture it rejects (E007).

---

## S0 · Stage 0 — the breathing measurements and the corpus table

### S0.1 `canon/canon_metrics_rhythm.py` (→ `canon_engine_specs.md` §24)

```python
def ioi_events(rows: tuple[NoteRow, ...]) -> list[tuple[Fraction, Fraction, Fraction]]   # (onset, ioi, gap)
def value_shares(rows) -> tuple[float, float, float, Fraction, Fraction]  # >=1/4, >=1/2, <=1/16, longest, base
def rest_time_share(rows) -> float
def staggered_attack_share(a: tuple[NoteRow, ...], b: tuple[NoteRow, ...]) -> float
def dissonant_dyad_share(a, b) -> float
```

- `gap = next.onset − (onset + duration)`; a gap counts as a REST iff `gap >= REST_MIN` (1/32,
  `constants_canon`); `rest_time_share = Σ rests / Σ iois`. `base` is the modal IOI.
- `staggered_attack_share`: over the union of the two voices' onsets, the share at which exactly one
  voice attacks.
- `dissonant_dyad_share`: at every attack instant of either voice at which both sound, the sounding
  dyad is dissonant iff `abs(a − b) % 12 not in PIECE_CONSONANT_SEMITONE_CLASSES` (the checker's set,
  L017).
- Pure; `NoteRow` from `checker.note_stream_reader`. Fixtures: all-legato → rest 0.0; one minim →
  longest 1/2 and `>=1/2` share 1/n; two voices attacking together → stagger 0.0, apart → 1.0; a fifth
  reads consonant and a second dissonant; an empty voice refuses.

### S0.2 `tools/canon_measure.py`

Adds a `BREATHING (voice v)` block per voice — base, ≥ 1/4, ≥ 1/2, longest, rest share — and a `PAIR`
block — staggered attacks, dissonant dyads — each printed beside its band string from the design §2.1
(`_BAND_REST = "Bach pair 0.04-0.20 (Goldberg), 0.02-0.09 (AoF)"`, `_BAND_LONGEST_IOI = ">= 1/2 in every
canonic voice"`, `_BAND_GE_QUARTER = "0.08-0.18 (Goldberg 18: 0.55)"`, `_BAND_STAGGER = "0.75-0.79"`).

### S0.3 `tools/research/mine_canon_rhythm.py` + `analysis/device/extract_canon_rhythm.py` → `data/mined/_corpus/canon_rhythm.yaml`

The `mine_peer_rhythm.py` pattern: argv shell in `tools/` (A010), pure mine in `analysis/device/`, corpus
stamp via `analysis.io.corpus_provenance.stamp_of`, staged to `_corpus`, regenerable, `_readme.md` entry.

```python
def mine_canon_rhythm(conn: sqlite3.Connection, *, db_label: str) -> dict            # the YAML document
def canonic_voices(conn, movement_id: int) -> tuple[int, int, int | None]            # (pair a, pair b, bass or None)
```

- Population: `SELECT ID FROM vMovement WHERE genre = 'canon' AND actuators IN (2, 3) ORDER BY ID`.
  Canonic voices = actuator ordinals 1 and 2, free bass = ordinal 3 when present. **Asserted** per
  3-actuator movement: the bass's median MIDI is below both pair voices' medians (a mis-ordered file
  refuses, naming the movement).
- Metre classes: `simple` (denominator 4 or 2), `triple_simple` (3/8), `compound`
  (`theory.metre.is_compound_metre`). Per class × {`canonic`, `bass`}: `value_share` (IOI class →
  share), `long_value_share` (relative shares of 1/4, 3/8, 1/2, 3/4, 1 among IOIs ≥ 1/4),
  `rest_time_share {median_low, p10, p90, per_movement}`, `rest_length_share`, `two_bar_window
  {with_minim, with_quarter, with_rest}` (sliding 2-bar windows, step one bar, from the voice's first
  onset), `longest_ioi_per_voice`, `movements`. A class with `movements < 3` is written as
  `{insufficient_n: true, movements: n}` and no consumer may draw from it.
- Expected on the current corpus (design §2.1): pooled 2-bar windows with a minim ≈ 0.37, with a quarter
  ≈ 0.82, with a rest ≈ 0.37; rest lengths 1/4 ≈ 0.33, 1/16 ≈ 0.21, 1/8 ≈ 0.19.
- Fixtures: the extractor on a hand-built two-voice movement (known IOIs and gaps) reproduces its shares;
  a 3-actuator movement whose ordinal 3 is not lowest refuses; `insufficient_n` is written for a class
  with two movements.

---

## S1 · Stage A1 — the canon frame of product A

### S1.1 Genre and brief data (→ `grammar.md` § `data/genres/*.yaml`; `domain_brief.ResolvedBrief`)

- `subject_rhythm_source: "inventions" | "canon"` — a genre key, default `"inventions"`; resolved onto
  `ResolvedBrief.subject_rhythm_source: str = "inventions"` by `brief_resolver` exactly as `intricacy` is
  (genre YAML, no CLI flag). An unknown value refuses at the resolver naming the two legal values.
- The seven engine genre files (`canon_engine`, `canon_third`, `canon_fifth`, `canon_contrary`,
  `canon_third_accompanied`, `canon_fifth_accompanied`, `canon_contrary_accompanied`) declare
  `intricacy: solo` and `subject_rhythm_source: canon`. `canon.yaml` is untouched (R-1).
  [Paths as of 2026-09. The seven engine genre files have since been folded into `data/genres/canon.yaml`:
  its `octave_accompanied` and `contrary_accompanied` variants (form `canon_engine`) declare
  `intricacy: solo` and `subject_rhythm_source: canon`, and the canon variants are presets in
  `data/canon/presets/*.yaml`.]

### S1.2 `counterpoint/gesture_rhythm.py` (new)

```python
@dataclass(frozen=True)
class RhythmDraw:
    window: DurationWindow
    breath_cells: int          # the seam hold, in window cells
    close_final_cells: int     # the Kadenz arrival value, in window cells
    rest_cells: int            # 0 = legato (Stage A2 fills it for the canon source)

class RhythmSource:
    def __init__(self, *, name: str, metre: tuple[int, int]) -> None
    def draw(self, *, rng: random.Random) -> RhythmDraw
```

- `name == "inventions"`: `draw` returns `RhythmDraw(default_window(), 4, 4, 0)` for every rng — today's
  constants, so every non-canon caller is byte-identical (a fixture asserts this over 50 rngs).
- `name == "canon"`: reads `data/mined/_corpus/canon_rhythm.yaml` once (`lru_cache`), the `canonic` table
  of the metre's class; refuses an `insufficient_n` class or a missing file naming
  `tools/research/mine_canon_rhythm.py`. `window.longest` ∈ {1/4, 1/2}, P(1/2) = `two_bar_window.with_minim`;
  `ratiospan = (1/16) / longest` (the grid unit stays 1/16); `breath_cells` and `close_final_cells` each
  drawn from `long_value_share` restricted to values ≤ `window.longest`, in cells of the window unit.
  `rest_cells` is 0 in A1 (A2 below).
- Fixtures: over 200 rngs the canon source's minim share lies within the table value ± 0.1 and every
  drawn value is window-legal; a corrupted table (a share that does not sum to 1, a value off the 1/16
  grid) refuses; the inventions source is constant.

### S1.3 `counterpoint/gesture_compose.py` (extends `compose_subject`)

```python
def compose_subject(*, cls, metre, n_bars, home_key, opening_degree, rng, rhythm: RhythmSource,
                    attempts: int = 16) -> Subject | None
```

- `_draft` takes the `RhythmDraw`: `draw_head(cls, window=draw.window, …)`; the breath appends
  `draw.breath_cells` at the seam when the budget allows (as today's `_BREATH_CELLS` did); `close(…,
  final_cells=draw.close_final_cells)`; `_CLOSE_RESERVE` is `draw.close_final_cells`. `gesture_close.close`
  gains `final_cells: int` (asserted ≥ 1). The `gesture` string appends `+hold(<value>)+close(<value>)`.
- `DcpSubjectSource.generate_subject` constructs `RhythmSource(name=brief.subject_rhythm_source,
  metre=brief.metre)` and passes it; `compose_batch` takes a `rhythm` argument; `tools/gesture_subjects.py`
  gains `--rhythm {inventions,canon}` (default inventions). *(2026-09-30, `subject_quality_first.md` P6:
  `compose_batch` moved to the LIBRARY's composer, `counterpoint.subject_library_compose`, and
  `tools/gesture_subjects.py` now emits library subjects and LOST `--rhythm`: the library composer lays a legato
  line -- its hold is a lengthening, never a rest -- so it composes on the sweep's `inventions` table only. The
  canons' `compose_subject` keeps its `rhythm` argument and the canon table.)*
- Fixtures: with the inventions source every Session-1 fixture passes unchanged; with a canon source
  whose draw is a minim window and a minim breath, the composed subject carries a 1/2 in `durations`, still
  restates its head cell, still ends on the tonic on its largest value, and `is_legal` holds; a draw whose
  breath exceeds the frame budget is skipped, never truncated.

### S1.4 `canon/canon_engine.py` — the solo pair's material (→ `canon_engine_specs.md` §6/§7 notes)

- `countersubject_lines(pair)` returns `()` when `pair.cs1_transform == "solo"` (the marker
  `subject_source_dcp._pair_from_subject` stamps).
- `build_ctx`: `families = tuple(f for f in spec.cell_families if any(cell_family(c.name) == f for c in
  vocab))`; assert `families` non-empty naming the declared list and the vocabulary's families; pass
  `families` to `span_schedule`. (The schedule is drawn over the material that exists; a declared family
  with no material is traced, not drawn.)
- Fixtures: a solo pair yields a vocabulary with no `CS` name; its schedule never carries `cs`; a spec
  whose every family lacks material refuses.

---

## S2 · Stage A2 — the rest channel

### S2.1 `weave/weave_line.WeaveLine.sounding` (additive; → the weaver's line spec)

```python
sounding: tuple[Fraction, ...] | None = None    # per-note sounding length; None = legato (== durations)
```

- `__post_init__`: when present, `len(sounding) == len(durations)` and `0 < sounding[i] <= durations[i]`.
- `sliced` / `transposed` / `inverted` carry the field (`weave_line.transposed` deleted at the parts core's W, 2026-09-30: no caller); `total` is unchanged (IOIs).
- Fixtures: a legato line round-trips with `sounding is None`; a slice of a sounding line keeps the
  slice's sounding values; a sounding longer than its duration refuses.

### S2.2 The carriage (`common/domain_subject.Subject.sounding`, `GeneratedSubjectPair.subject_sounding`, `canon_generator`, `canon_image`)

- `Subject.sounding: tuple[Fraction, ...] | None = None`; `GeneratedSubjectPair.subject_sounding:
  list[Fraction] | None = None`; `_pair_from_subject` copies it; `canon_engine.subject_line` builds the
  `WeaveLine` with it.
- `Generator` carries a `sounding: list[Fraction]` beside `durations` (legato entries equal their IOI);
  `append_cell` appends the cell's; `pop` removes; `line()` emits `sounding` (None when every entry equals
  its IOI, so a legato line is byte-identical).
- `canon_image.images`: `onset, ioi = image_time(m, local, durations[i], span)`; `kept =
  _kept_duration(onset, m.scale * sounding_i, body_end)`; `Placed.duration = kept`. The link note
  (`canon_span_domain.linked`) is legato.
- `canon_admit`, `cell_images`, `image_notes`, `derivation_breaches` are unchanged in contract (they mint
  through `images`).
- Fixtures: a line with `sounding < durations` mints images with the shorter durations and unchanged
  onsets; `derivation_breaches` is empty on them and non-empty when one image's duration is lengthened
  to its IOI; `to_notes` durations equal the sounding lengths; the existing notation fixtures render a gap
  inside an active voice as a rest (no writer change).

### S2.3 `RhythmSource("canon").draw` — `rest_cells`

With probability `two_bar_window.with_rest` the breath note rests: `rest_cells` drawn from
`rest_length_share` (in window cells), clipped so `breath_cells − rest_cells >= 1`. The composer sets
`Subject.sounding` for the breath note to `(breath_cells − rest_cells) * unit`, every other note legato.
Fixtures: the rest share over 200 rngs within the table ± 0.1; a rest never leaves the breath note
shorter than one cell; the inventions source never rests.

---

## S3 · Stage B — the shared harmonic plan

### S3.1 `theory/harmony_infer.py` (new, neutral theory layer — the checker and the canon may both read it, A009)

```python
def implied_root(*, notes: list[Note], window: tuple[Fraction, Fraction], key: str,
                 previous_root: int | None, beat: Fraction) -> int
```

- Candidates: the seven diatonic triads of `key` (`theory.grid_harmony.triad_pcs`). Score = Σ over notes
  of the sounding overlap with `window` whose pitch class ∈ triad. Ties: the lowest note attacking on a
  `beat` multiple inside the window, if its degree roots a candidate; then `previous_root` if it is among
  the tied; then the lowest root degree.
- Refuses an empty `notes` (the caller inherits the previous slot instead — see S3.2).
- `canon_metrics.best_triad` is re-based on this reader (diatonic candidates; the augmented-triad
  exclusion it already states), so the measurement and the plan read chords with one function (L017).
- Fixtures: C–E with a passing G → 1; D–A → 2; a bare G–B → 5; a tie C–E–A (I vs vi) with A on the beat
  in the bass → 6; the same with `previous_root == 1` and nothing on the beat → 1; a chromatic pc scores
  no candidate.

### S3.2 `canon/canon_grid_infer.py` (→ `canon_engine_specs.md` §14, as built)

```python
def infer_grid(*, placed: list[Placed], key: str, unit: Fraction, metre: tuple[int, int],
               body_end: Fraction, cadences: list[CadenceSpec], total: Fraction) -> HarmonicGrid
```

- `unit` is the preset's `inferred_unit` resolved to whole notes (`beat` → `Fraction(1, metre[1])`, or a
  dotted beat under `is_compound_metre`; `half_bar`, `bar` as `slots_per_bar`). Windows tile
  `[0, body_end)`; per window the `placed` notes sounding inside it (`to_notes`, home key) →
  `implied_root` → `Proto(start, end, local_key=key, root_degree, force_dominant=False,
  secondary_target=None, numeral_override=None, is_dominant_prep=False)`. A window with no sounding note
  inherits the previous proto's root (the first window always has the leader's opening).
- The body stays in the home key (S3.3 dropped by ruling).
- The close's bars `[body_end, total)` take `harmonic_planner_cadence._cadence_bar_protos(bar, cadence,
  metre)` for the appended final (the planner's own cadence protos; the metre selects a stamped
  close's template, whose bass sets the slots, #0393). **No `_apply_dominant_prep` on body
  protos.**
- `harmonic_planner_resolve.resolve_protos(protos)` (the pass `_resolve`, made public by rename; likewise
  `Proto` for `_Proto` — no behaviour change) → `HarmonicGrid`. Assert contiguity over `[0, total)`.
- Fixtures (E007): a pair spelling I–V–I over three beats yields those numerals; a rest in both voices
  inherits; a minor-key degree-5 slot before a tonic slot carries the raised leading tone in
  `raised_natural_pcs` (the B2 rule, from the resolve pass); a non-tiling result refuses.

### S3.3 `canon/canon_grid_applied.py` — DROPPED by operator ruling 2026-09-05

Built as specified below, measured over a 16-bar body to declare ZERO applied dominants (the pair's
inferred progression never carried the ii→V adjacency the rule needed; design "Scope ruling"), and
removed with the journey it served. The contract is kept for the record; nothing implements it.

```python
def declare_applied_dominants(*, protos: list[Proto], placed: list[Placed], journey: HarmonicJourney,
                              key: str, body_end: Fraction) -> list[Proto]
```

- Phases scaled onto `[0, body_end)` as `canon_bass_plan.progression` scaled them (bars to bars — the
  same L028 justification). For each phase with `goal.tonicises and goal.key != key`: `target_root` =
  the degree in `key` of `parse_key(dominant(goal.key))`'s pitch class (refuse if not diatonic);
  `raised = dominant_triad_pcs(goal.key) − natural_scale_pcs(key)`.
- A body proto is re-stamped `replace(p, secondary_target=goal.key,
  numeral_override=applied_dominant_numeral(from_key=key, incoming=goal.key))` (the helper is public
  in `planner/harmonic_planner_seam_grade.py` since fingerprints W3, 2026-09-23; it was
  `harmonic_planner_seam._applied_dominant_numeral`) iff: it lies in the
  phase; `p.root_degree == target_root`; the NEXT proto's `root_degree` is the goal degree; and for every
  pc in `raised`, its natural `(pc − 1) % 12` is sounded by NO `placed` note overlapping `[p.start,
  p.end)` — the veto. `p.secondary_target` already set is left alone.
- Non-tonicising goals declare nothing. Pure.
- Fixtures: the three of the design §4 B.3; a tonicising goal whose dominant root is not diatonic to the
  home key refuses naming the goal.

### S3.4 `canon/canon_bass.py` on the grid (→ `canon_engine_specs.md` §13 as built; `canon_free` is the spec name — rename `solve_free_bass` to `solve_free_voice` at landing or record the kept name)

```python
def solve_free_voice(*, pair_placed: list[Placed], subject: WeaveLine, grid: HarmonicGrid, key: str,
                     metre, bar_length: Fraction, body_end: Fraction, seed: int, bass_band: Band,
                     bass_voice: int, enter_bar: int, solver: CounterpointSolver = ...) -> list[Placed]
```

- `mixed_grid(...)` is kept (the alternating motivic/running texture); its `root_off` per unit reads
  `slot_at(grid, t).root_pc` → degree in `key` → `_root_pos`. `canon_bass_plan.progression` and the
  prelude-vocabulary import are deleted; `triad` stays only if a caller remains.
- `chord_tones_per_beat = chord_context_at_onsets(grid, frame_key=key, onsets, declared_only=True)`;
  `leading_tone_per_beat = leading_tone_context_at_onsets(grid, key, onsets)`; `figure_targets` as today;
  `config = load_solver_config()` unchanged (`leading_tone_bonus` at its file value).
- Realisation: `midis = [pm(bass_base0 + pl) …]`; `spelled = spell_line(midis, onsets_abs, grid)`;
  `Placed(pitch=spelled[i], …)`. Degree stays the diatonic degree; `to_notes` stamps `local_key`.
- `theory/grid_harmony.chord_degrees_in_frame(slot, frame_key, declared_only: bool = False)`: with
  `declared_only`, a natural a semitone below a chord pc counts only when that natural ∈
  `slot.raised_natural_pcs`. Default False is byte-identical for every caller.
- Fixtures: a grid with one V/V slot and a bass on degree 4 there → the note is spelled +1 and
  `check_piece` files no `unwarranted_chromatic`; the same degree under a plain I slot is not raised;
  `chord_degrees_in_frame(declared_only=True)` on a plain tonic slot returns {1, 3, 5} (today {1, 3, 5, 7});
  the existing `canon_bass_test` fixtures pass with a hand grid.

### S3.5 `PlanSpans.canon`, `FormalPlan.canon`, `canon_engine_model` (→ `canon_engine_specs.md` §17)

- `composition_model.base.PlanSpans.canon: CanonSolution | None = None`;
  `common.domain_form.FormalPlan.canon: CanonSolution | None = None`; `planner.formal_planner` threads
  `canon=spans.canon` at its one `FormalPlan(...)` construction.
- `CanonEngineModel.build_spans`: `sol = solve_pair(...)` (deterministic — the draw already proved
  feasibility); `grid = infer_grid(placed=list(sol.placed), key=brief.home_key,
  unit=<inferred_unit>, metre, body_end, cadences, total)` when
  `spec.harmonic_grid == "inferred"`, else the ground grid as today; return `PlanSpans(entries=[],
  episodes=[], figurations=[], harmonic_grid=grid, canon=sol)`.
- `render_model_body`: `assert plan.canon is not None`; images from `plan.canon`; the free bass via
  S3.4 with `plan.harmonic_grid`; the invariant as today.
- Presets `octave_accompanied`, `third_accompanied`, `fifth_accompanied`, `contrary_accompanied`:
  `harmonic_grid: inferred`, `inferred_unit: beat`; `canon_spec_parse` reads `inferred_unit` (default
  `beat`; legal `bar | half_bar | beat`), `CanonSpec.inferred_unit: str`; the engine genres drop
  `ground:`. Grammar §10.1 gains the key.
- Fixtures: a plan without `canon` refuses at render; the stored solution equals a fresh `solve_pair` on
  the same brief (determinism); the report grid's slot count is `body_bars × slots_per_bar(beat)` plus
  the close's.

---

## S4 · Stage C — the `seq` family

### S4.1 `canon/canon_vocab_seq.py` (new) and `canon_vocab.cell_vocabulary` (→ `canon_engine_specs.md` §6)

```python
def sequenced(*, cell: WeaveLine, step: int, reps: int) -> WeaveLine
def cell_vocabulary(*, subject, extras=(), min_notes=2, run_cap=0,
                    sequences: tuple[tuple[int, int], ...] = ()) -> tuple[WeaveLine, ...]
```

- `sequenced`: restatement `r ∈ 0..reps−1` of `cell` with every pitch level shifted by `−step·r` and the
  degrees rotated to match (`weave_line.transposed`, since deleted at the parts core's W; the rotation a placement's `level` makes), durations and `sounding` kept, concatenated; name
  `f"{cell.name}~seq({-step:+d}x{reps})"`. Asserts `step >= 1`, `reps >= 2`.
- `cell_vocabulary` appends, for every HEAD cell (slice `[0:k]`, `2 <= k <= 5` notes) and every
  `(step, reps)` in `sequences`, the sequenced line — after the run-cap filter on the concatenation.
- `cell_family(name)`: `"seq"` when `"~seq(" in name` (tested before the head/tail rule).
- `common.domain_canon.CELL_FAMILIES = {"head", "tail", "cs", "seq"}`; `constants_canon.
  CANON_CELL_FAMILIES = ("head", "head", "tail", "cs", "seq")`; `CANON_SEQUENCE_SHAPES = ((1, 2), (1, 3),
  (2, 2))` — the descent MAGNITUDE (`sequenced` asserts `step >= 1` and shifts by `-step*r`); the
  minted name carries the sign, `~seq(-1x3)`. `build_ctx` passes `sequences=CANON_SEQUENCE_SHAPES`.
- Fixtures: `sequenced` of a 3-note head at (−1, 3) has 9 notes whose restatements are exact step-down
  copies; a `seq` cell's images under a direct and under an inverted map pass `derivation_breaches`; a
  span drawn `seq` orders a `seq` cell cheapest when soft counts tie; a sequenced line exceeding the run
  cap is absent from the vocabulary; a 4-note subject at `sequences=((−1, 2),)` gains exactly 3 `seq`
  cells (heads of 2, 3, 4 notes; a 5-note head does not exist).

---

## S5 · Measurements each stage prints (the harness, not new code)

`tools/canon_measure.py <piece>.note --pair 0,1 --leader 1 --bass 2 --key C --metre 4/4 --body-bars 16`
after every confirming compose; the design §4 prediction tables name the rows that must move and the
band each is judged against. A number outside its band or moving against its prediction is a stop
(design §5.4).
