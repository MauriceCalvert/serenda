# Canon engine — module specifications

**Status: SPEC, 2026-09-02, for the design `docs/Tier3_Design/canon_engine.md`. Stages 0-1 built
2026-09-02. Stage 0: the v2 loader `canon_spec` + splits `canon_spec_{v1,parse,time,refuse}`, the
`canon_map` crossing predicate, `CANON_SOLVER_DEFAULTS`, the `octave_below` preset, `CanonSpec` on
the brief. Stage 1: the map algebra (`canon_map.image_time`/`image_position`/`compose`), image
minting (`canon_image`), `CanonSolution` (`canon_solution`), and the general derivation invariant
(`canon_invariant.derivation_breaches`). `canon_map.twisted` is DEFERRED to Stage 6 (spiral: it
needs a real semitone shift `TransportMap` does not yet carry) and the enigma solver
(`canon_enigma`) to Stage 7 (its acceptance fixture needs the Stage 2 solver).**

**Stages 2-3 built (2026-09-02 / 2026-09-03), plus the Stage-4 accompanied-octave slice.** Stage 2:
the cell solver (`canon_vocab`/`order`/`cost`/`generator`/`window`/`candidate`/`solver`), draw-time
`admits`, and the `canon_engine` Form — auditioned against the shipped canon (design §11.1). Stage 4
slice: the accompanied octave canon's free bass (`canon_bass`/`canon_bass_plan`), operator-approved.
Stage 3 (this session): **non-octave tonal intervals** and **diatonic inversion (contrary motion)** —
`canon_third` (the interval carries the pair's harmony) and `canon_contrary` (the follower mirrors the
leader), on **distinct-body consorts** so the voices keep their own registers. New: `canon_compass`
(§21) derives the per-voice notional compass from the brief (keyboard split, or a consort's per-voice
instrument compass) at both the draw and the render, so the two solves agree; the octave keyboard canon
stays byte-identical. `canon_candidate.cell_images`' anchor gains the contour SIGN FLIP the inversion
mirror needs (exact for tonal maps; a real map gates approximately via `_real_semitones`, the shipped
octave). The `key_plan: journey` (the harmonic journey — the unanimous next step, §22) and the close's
per-voice register clamp (a narrow treble overflows the appended final, §22) are NOT built. Stages 5-7
(scale/reverse; spiral/twist; two generators/enigma) not built.
A Tier 4 spec states what each module must do, not why (`docs/tier_structure.md`); the why is the
design. Every module below is NEW (M006 unique names; M008 ≤ 80 SLOC per module, ≤ 30 per
function — the package is deliberately many small modules), pure (A008), typed, assert-not-raise,
refusing at source with a message naming the fix (L021). Degrees 1-based; durations, onsets and
delays in whole-note units; voices 0-based (definitions §6, §10, §14). Pitch geometry is the
weaver's `WeaveLine` (`src/weave/weave_line.py`): staff positions (`pitch_levels`), realised by
`weave_place.realize_line` through `diatonic_pos_to_midi` (L025). No second pitch model.

Package: `src/canon/` (technique name, M009-legal per `data/lawcheck/technique_names.yaml`).
Stage numbers refer to the design §11.

---

## 1 · `common/domain_canon.py` — the domain types (Stage 0)

Frozen dataclasses only; no imports from `canon/` (A009). `CanonLock` is retained through Stage 2
for the v1 translation and deleted at the design's deletion gate.

```python
@dataclass(frozen=True)
class TransportMap:
    delay: Fraction            # >= 0, whole-note units
    scale: Fraction            # > 0
    reverse: bool
    level: int                 # diatonic steps
    inversion: bool
    axis: int                  # 1-based degree the inversion mirrors about; 1 when not inverted
    mode: str                  # "tonal" | "real"

@dataclass(frozen=True)
class GeneratorSpec:
    id: str
    material: str              # "subject" | "cantus"
    cantus: str | None         # data/cantus/<stem>.yaml when material == "cantus"
    span: str                  # "body" | "cycle"

@dataclass(frozen=True)
class VoiceSpec:
    voice: int
    kind: str                  # "image" | "free"
    source: str | None         # generator id when kind == "image"
    map: TransportMap | None   # when kind == "image"
    rhythm: str | None         # free voices: mined rhythm family stem

@dataclass(frozen=True)
class TimeStructure:
    mode: str                  # "open" | "periodic" | "spiral"
    cycle_bars: int            # 0 for open
    step_semitones: int        # 0 unless spiral
    cycles: int                # 1 for open
    sections: int              # >= 1; > 1 only for open (design §3.3, the midpoint exchange)
    exchange: tuple[tuple[int, ...], ...]   # one image-voice permutation per section after the first

@dataclass(frozen=True)
class SolverWeights:
    node_budget: int
    w_clash: float
    w_arch: float
    w_fidelity: float

@dataclass(frozen=True)
class CanonSpec:
    generators: tuple[GeneratorSpec, ...]
    voices: tuple[VoiceSpec, ...]          # sorted by voice; exactly voice_count entries
    time_structure: TimeStructure
    key_plan: str                          # "single" | "journey" | "spiral"
    harmonic_grid: str                     # "ground" | "inferred"
    close: str                             # "follower_completes" | "appended" | "free_coda" | "perpetual"
    coda_bars: int                         # 0 unless close == "free_coda"
    presentation: str                      # "plain" | "enigma"
    solver: SolverWeights
```

Invariants (asserted in `__post_init__`, each with a fix-naming message): `delay >= 0`;
`scale > 0`; `mode in {"tonal", "real"}`; `axis in 1..7`; voices' indices are exactly
`range(len(voices))`; every image's `source` names a generator; every generator has ≥ 1 image.
`CanonSpec` is hashable so it rides the frozen `ResolvedBrief` (`ResolvedBrief.canon: CanonSpec |
None`).

---

## 2 · `canon/canon_spec.py` — loader and refusals (Stage 0)

```python
def spec_from_block(
    *, block: object, presets_dir: Path, voice_count: int, bar_length: Fraction,
    voice_bodies: dict[int, str], ground: tuple[int, ...] | None,
) -> CanonSpec
```

- `block` is the genre's merged `canon:` value (a mapping) after the brief overlay. When it carries
  `preset:`, the preset file `presets_dir / f"{preset}.yaml"` is loaded and the remaining block keys
  overlay it (a key in both: the block wins). Unknown keys are a refusal.
- **v1 translation**: a block with exactly `{distance_bars, interval_semitones}` becomes one
  generator `dux` with images `voice 0: {delay: distance_bars * bar_length, level: 0}` and
  `voice 1: {delay: 0, level: 7 * interval_semitones // 12, mode: "real"}`, `open`, `single`,
  `ground`, `close: appended`. `interval_semitones % 12 != 0` is still refused (it always was).
- `mode: "real"` is accepted iff `inversion`, or `level in {0, ±4}` or `level % 7 == 0`, or the
  time structure is a spiral (design §3.2, corpus §2.4); otherwise refused naming the tonal fix.
- Refusals (one assert each, one reject fixture each): every clause of the design §10.1 plus:
  `harmonic_grid == "ground"` with `ground is None`; `presentation == "enigma"` with
  `close == "appended"`; a `structural` crossing class (`canon_map.crossing_class`) between two
  images whose `voice_bodies` are equal, unless the block carries `crossing_exempt: true`
  (design R-4).
- Output is fully resolved: defaults filled (`scale 1`, `reverse false`, `level 0`, `inversion
  false`, `axis 1`, `mode tonal`, solver weights from `common/constants.py` `CANON_SOLVER_DEFAULTS`).

---

## 3 · `canon/canon_map.py` — the map algebra (Stage 1)

```python
def image_time(*, m: TransportMap, onset: Fraction, duration: Fraction, span: Fraction) -> tuple[Fraction, Fraction]
def image_position(*, m: TransportMap, pos: int) -> int
def compose(*, outer: TransportMap, inner: TransportMap) -> TransportMap
def crossing_class(*, m: TransportMap) -> str            # "structural" | "seatable"
def twisted(*, m: TransportMap, turn: int, step_semitones: int) -> TransportMap   # spiral wrap copies
```

- `image_time` returns `(delay + scale*onset, scale*duration)` or, when `reverse`,
  `(delay + scale*(span - onset - duration), scale*duration)`; `span` is the generator's total.
- `image_position` returns `level + pos` or `level + (2*(axis - 1) - pos)` when `inversion`
  (mirror about the axis degree's staff position in the reference octave).
- `compose` is exact on the affine parts; `mode` composes as `real` iff either is `real`.
- `crossing_class` is `"seatable"` iff `not inversion and not reverse and scale == 1 and abs(level) >= 7`.
- `twisted` adds `turn * cycle span` to `delay` and `turn * step_semitones` to a `real` shift
  carried alongside `level` (a spiral image is realised in the turn's key; `mode` becomes `real`).
- Fixtures: associativity of `compose`; `image_time` under `reverse` applied twice is the identity;
  `crossing_class` on each design §6 case.

---

## 4 · `canon/canon_image.py` — image minting (Stage 1)

```python
def images(
    *, line: WeaveLine, key: str, seat_octave: int, m: TransportMap, voice: int,
    span: Fraction, role: str, body_end: Fraction | None,
) -> list[Placed]
```

Applies `image_time` / `image_position` to every note of `line`, realises through
`weave_place.realize_line` (with `level` folded into its `level` argument and the seat into
`seat_octave`), truncates at `body_end` per R016 (`duration = body_end - onset`; a note at or after
`body_end` is dropped), and stamps `role` (e.g. `"comes@+4/1"`) and `prov`. Pure. Fixture: an
image under the identity map equals `realize_line` of the line.

---

## 5 · `canon/canon_order.py` — placement order (Stage 2, extended Stage 5)

```python
def placement_order(*, spec: CanonSpec, span_count: int) -> tuple[int, ...]
```

Returns a permutation of `range(span_count)`: index order when no image map has `reverse`;
outside-in (`0, n-1, 1, n-2, …`) when any has. Asserts the result is a permutation. Fixtures: both
strategies; a non-permutation is rejected by the assert.

---

## 6 · `canon/canon_vocab.py` — the cell vocabulary (Stage 2)

```python
def cell_vocabulary(
    *, subject: WeaveLine, extras: tuple[WeaveLine, ...] = (), min_notes: int = 2, run_cap: int = 0,
) -> tuple[WeaveLine, ...]
def cell_family(name: str) -> str        # "head" | "tail" | "cs", read off the slice name
```

Every contiguous slice of `subject` with ≥ `min_notes` notes (`weave_line.sliced`), then each of
`extras` (the CS1 / CS2 lines, which `canon_engine.countersubject_lines` builds from the pair),
names carrying their origin (`S[2:5]`, `CS1[0:3]`). `run_cap` drops a slice whose own fast run
exceeds the breathing cap (design 11.5). Deterministic order. AS BUILT the lines are passed
directly rather than the pair, so the vocabulary needs no subject-domain import (A009). Fixtures:
the count of slices for a 4-note subject is 6 at `min_notes 2`; a 4-note subject plus a 3-note CS
gives 9, covering all three families.

---

## 7 · `canon/canon_schedule.py` — the span schedule (planner, Stage 2)

```python
@dataclass(frozen=True)
class SpanSlot:                                            # canon_schedule.py
    start: Fraction; end: Fraction; key: str; family: str = ""   # "head" | "tail" | "cs"

def span_schedule(                                         # canon_span_plan.py
    *, keys: tuple[SpanSlot, ...], opening_end: Fraction, body_end: Fraction,
    bar_length: Fraction, families: tuple[str, ...], rng: RngSource,
) -> tuple[SpanSlot, ...]
def span_at(*, schedule: tuple[SpanSlot, ...], onset: Fraction) -> SpanSlot
```

The ONE RNG use of the engine (A005): draws each span's cell family from the spec's
`cell_families` (an `archetype_bias`-style list, multiplicity = weight, defaulted at the domain and
overridable per preset) and the span lengths from a whole-bar / half-bar grid so that spans tile
`[opening_end, body_end)` exactly, each inside one key station of `keys`. Asserts tiling. Fixtures:
two runs with the same seed tile identically; a schedule leaves no gap; an opening that fills the
body refuses; an empty family distribution refuses.

**AS BUILT (design 11.8) a span is a REGION, not a one-cell slot.** The solver fills it with one or
more cells, the last optionally link-padded to its end. Requiring one cell to fill a span exactly
was built first and measured: it terminates only when the vocabulary's DURATIONS are dense (the real
19-note audition subject solves a 16-bar body in 21 nodes with no backtracking; an 8-note
all-quarter line thrashes at a clean branching factor of 1.9 over 16 spans). The equality buys no
music — the family preference that breaks the limit cycle works the same over a region — and costs
feasibility. `span_at` is how the solver reads the region a generator-time onset falls in.

---

## 8 · `canon/canon_window.py` — the windowed gate (Stage 2)

```python
def window_faults(
    *, fixed: list[Placed], candidate: list[Placed], key: str, metre: tuple[int, int],
    compass: dict[int, Band], lookback: Fraction,
) -> list
```

Selects from `fixed` every note overlapping `[min(candidate onsets) - lookback, max(candidate offs))`,
converts with `weave_note.to_notes`, and returns `weave_gate.gate_faults(...)` (hard kinds only).
The lookback is one bar (D013 common offsets across the seam). Fixture: a candidate forming a
parallel fifth with a fixed note attacking inside the previous bar is caught.

---

## 9 · `canon/canon_cost.py` — candidate cost (Stage 2)

```python
def candidate_cost(
    *, weights: SolverWeights, soft_clashes: int, unisons: int, seat_distance: int, in_family: bool,
) -> float
def soft_counts(*, candidate: list[Note], fixed: list[Note], metre) -> tuple[int, int]  # canon_gate
```

`w_clash * (soft_clashes + unisons) + w_arch * seat_distance + w_fidelity * (0 if in_family else 1)`.
`soft_clashes` and `unisons` come from `canon_gate.soft_counts` — the shipped `_clashes` soft count,
generalised over all fixed voices, plus the same-pitch verticals a unison is. Pure arithmetic;
fixtures on the ordering of two candidates and on a clash costing more than none.

**`in_family` replaces `is_head` (design 11.8).** The fidelity term was written as "a head cell over
a tail" before the span schedule existed, which is its DEGENERATE case: one family for the whole
body never varies with position, so it cannot break a walk out of a repeated cell. Read against the
span's own drawn family it is the same term made position-dependent — the engine's only lever on
which material sounds where.

---

## 10 · `canon/canon_solver.py` — the search (Stage 2; Stage 5 adds scale/reverse; Stage 6 the twist)

```python
@dataclass(frozen=True)
class CanonSolution:
    generators: dict[str, WeaveLine]         # the solved lines (opening + cells + links)
    seats: dict[int, int]                    # voice -> seat_octave
    placed: tuple[Placed, ...]               # every image voice, strict body only
    nodes: int                               # search effort, for the trace

def solve(
    *, spec: CanonSpec, opening: dict[str, WeaveLine], cantus: dict[str, WeaveLine],
    vocab: dict[str, tuple[WeaveLine, ...]], schedule: dict[str, tuple[SpanSlot, ...]],
    key: str, metre: tuple[int, int], compass: dict[int, Band], apex: dict[int, int] | None,
    body_end: Fraction,
) -> CanonSolution | None
```

- Depth-first over spans in `placement_order`, generators in declaration order, candidates by
  ascending `candidate_cost`; forward check by `window_faults`; backtrack on an empty domain; stop
  at `spec.solver.node_budget` nodes → `None` (the honest refuse; the caller redraws). Deterministic.
- The opening of each subject generator is placed first with no choice; cantus lines before any
  generator.
- `periodic` / `spiral`: the last span also checks the images of the span against the wrapped
  (twisted) images of the first spans.
- Every placed image is minted by `canon_image.images` — the solver never edits a pitch (D008).
- Fixtures: a 4-bar hand subject at the octave over 8 bars solves and is byte-identical across two
  runs; an over-constrained spec refuses within the budget; a solution's `placed` passes
  `canon_invariant.derivation_breaches` with zero breaches.

---

## 11 · `canon/canon_admit.py` — draw-time feasibility (Stage 2)

```python
def admits(*, subject: WeaveLine, spec: CanonSpec, key: str, metre: tuple[int, int], compass: dict[int, Band]) -> bool
```

True iff the subject's own images under every image map, over the subject's span (seated by
`weave_place.seat_octave_for` toward each compass centre), are `weave_gate.is_clean`. Generalises
`weave_stretto.stretto_entries` to arbitrary maps. Fixture: a subject known to stretto with itself
at the fifth admits `{delay: 1/2, level: 4}` and refuses `{delay: 1/4, level: 1}`.

## 12 · `canon/canon_draw.py` — the draw loop (kept; Stage 2)

Unchanged contract (`draw_canon_pair(*, brief, subject_source, spec, tracer) ->
GeneratedSubjectPair`), the rehearsal replaced by `admits`; the attempt budget and seed stride
stay; the refusal message names the map set and the fix.

---

## 13 · `canon/canon_free.py` — free voices (Stage 4)

```python
def solve_free_voice(
    *, voice: VoiceSpec, fixed: list[Placed], grid: HarmonicGrid, rhythm: list[tuple[Fraction, Fraction]],
    key: str, metre: tuple[int, int], compass: Band, solver: CounterpointSolver, config: SolverConfig,
) -> list[Placed]
```

Builds an `ExistingVoiceGrid` from the nearest fixed voice and a `FrozenNeighbour` per other fixed
voice (`episode/solver_types_data.py`), `chord_tones_per_beat` from `grid`, and calls
`solver.solve_voice(...)`; a `None` result is a refusal naming the voice and the span. Output is
`Placed` with `role="free"`. Fixture: a bass under two fixed consonant voices is gate-clean.

## 14 · `canon/canon_grid_infer.py` — the inferred grid (Stage 4)

```python
def infer_grid(*, placed: list[Placed], key_journey: list[tuple[int, str]], harmonic_rhythm: str, metre: tuple[int, int], total: Fraction) -> HarmonicGrid
```

One `HarmonicSlot` per `slots_per_bar(harmonic_rhythm, metre)` slot: `local_key` from the journey,
the root and numeral by the checker's own harmony reading (`piece_checker_harmony` authorities —
never a private chord detector, L017), `raised_natural_pcs` from the leading tone under a dominant.
Asserts the grid is contiguous over `[0, total)`. Fixture: two voices spelling I–V–I yield those
numerals.

---

## 15 · `canon/canon_invariant.py` — the derivation invariant (Stage 1, kept name)

```python
def derivation_breaches(
    *, notes: list[Note], solution: CanonSolution, spec: CanonSpec, key: str, bar_length: Fraction,
    body_end: Fraction | None,
) -> list[CanonBreach]
```

For each image voice: the multiset of re-derived sounds (`canon_image.images` of the solution's
generator line under the voice's map, with wrapped copies for `periodic`/`spiral`) versus the
multiset of that voice's notes before `body_end`; cantus voices versus their line; free voices
skipped. Exact Fractions, no tolerance. Reject fixtures: one per map term (design §9), cantus
altered, image dropped, image added; negative control on a mutated free note. `canon_model.
render_model_body` asserts zero breaches on every compose (kept).

## 16 · `canon/canon_enigma.py` — the riddle solver (Stage 1; used Stage 7)

```python
def solve_enigma(*, leader: WeaveLine, key: str, metre: tuple[int, int], compass: dict[int, Band], candidates: tuple[TransportMap, ...]) -> tuple[TransportMap, ...]
def candidate_maps(*, span: Fraction, beat: Fraction, levels: range, scales: tuple[Fraction, ...]) -> tuple[TransportMap, ...]
```

`solve_enigma` returns, in candidate order, every map whose images of `leader` (seated toward the
compass centres) are `weave_gate.is_clean` against the leader. Fixtures: recovers the map of a
solver-built canon; empty for a leader that is dissonant with itself at every candidate.

---

## 17 · `composition_model/canon_model.py` — the Form (rewritten across Stages 2–6)

Keeps `name = "canon"` and the `ImitativeModel` base (material seam). Overrides:

- `generate_pair` → `canon_draw.draw_canon_pair` with `admits`.
- `body_bars` → `open`: the request minus the appended bars (`appended` / `free_coda`), else the
  request; `periodic`/`spiral`: `cycles * cycle_bars`.
- `plan_spine` → key journey per `key_plan`; `close in {"appended", "free_coda"}`: one final
  `CadenceSpec` at `body_bars` passed through `close_append.append_final_cadence`;
  `follower_completes`: one final `CadenceSpec` at `body_bars` NOT appended (the bass carries it
  inside the body, design §7.1); `perpetual`: `[]`.
- Sections (`sections > 1`): the solver's span schedule is built per section with the section's
  image-voice permutation applied to the maps; the invariant is checked per section.
- `build_spans` → `span_schedule` (RNG), `solve` (deterministic), the `CanonSolution` stored on the
  plan (`FormalPlan.canon: CanonSolution | None`, a new optional field on `common/domain_form.py`),
  `entries` = one `EntrySpec` per image entry with `delay` = the map's delay and `treatment` from
  `TREATMENT_VOCABULARY`, `harmonic_grid` = the ground grid or `infer_grid`.
- `render_model_body` → images from the solution, `solve_free_voice` per free voice,
  `derivation_breaches == []`, `tracer.trace_render_span` per entry.

## 18 · Readers outside the package

- `brief/brief_resolver._resolve_canon_lock` → `_resolve_canon_spec` calling `canon_spec.spec_from_block`.
- `planner/register_driver_step._canon_plan` → a `RegisterFrame` with one `HomeBand` per voice from
  the solution's seats (report-only, regime `legacy`); the `brief.canon` guards unchanged.
- `annotation/build_canon_spans.py` (new): one `Span(voice, start_bar, end_bar, LAYER_THEMATIC,
  label)` per image/cantus/free voice from the solution; validated like every other label.
- `driver_pipeline._gate_and_score`: unchanged.

## 19 · Data files

- `data/canon/presets/<stem>.yaml` — the design §10.2 rows, grammar §10.1; a `_readme.md`.
- `data/cantus/<stem>.yaml` — `{name, metre, key, degrees: [...], durations: [...], pitch_levels: [...],
  source: "canonical.db BWV …"}`, mined (ruling R-8); a `_readme.md`.
- `data/genres/canon.yaml` — `canon: {preset: octave_below}` (the v2 form of today's block) once
  Stage 2 lands; new genre files per auditioned row thereafter (each is a genre named after the
  technique, the M009-legal direction).
- `common/constants.py` — `CANON_SOLVER_DEFAULTS`, the enigma candidate grid bounds, the window
  lookback (cross-module constants; nothing inline).

## 20 · Documents to update in the landing commits (doc drift is a defect)

`src/canon/_readme.md`; `docs/Tier1_Normative/grammar.md` § `data/genres/*.yaml` (already stale —
add `canon:`, `ground:`, `consort:` … in the same commit); `docs/Tier1_Normative/laws.md` M009
justification text for `canon`; `docs/Tier3_Design/unified_close.md` (the canon row: appended, not
exempt); `docs/Tier3_Design/register_authority.md` item 8 and `register_authority_specs.md` §4.7
(per-voice frame; and the "canon subclasses the imitative model" line is correct — keep);
`docs/Tier3_Design/genre_taxonomy.md` canon rows; `workflow/todo.md` § *Canon needs a subject
stricter than stretto* (re-based on the audit, design §1.4); finding #0340's operator-note
paragraph (cite the audit).

---

## 21 · `canon/canon_compass.py` — the notional compass (Stage 3)

```python
def notional_compass(*, brief: ResolvedBrief) -> dict[int, Band]
```

The per-voice band the solver **seats and gates in**, derived from the brief so the draw (which cannot
see the seated scoring) and the render build it identically (a byte-for-byte agreement, else the
draw's solution fails to re-solve at render). A keyboard (`brief.instrumentation is None`, one shared
body) DERIVES a two-hand split from the instrument's right-hand **tessitura** — voice 0 in the
comfortable upper register (a fixed span below `tessitura_high`), voice 1 an octave below — read from
the consort's keyboard or the harpsichord default (`_resolve_scoring`). A fixed absolute split (the
first cut, `{0: (48, 84), 1: (36, 72)}`) was a footgun: it overflows a tighter keyboard and seated the
octave canon an octave too low (operator ear, 2026-09-03); anchoring to the instrument's own tessitura
tracks a narrower compass down and lifts the octave canon into its singing register. A distinct-body consort
returns `{v: voice_compasses(brief.instrumentation)[v]}` — each voice its own instrument's real
sounding compass, which **is** the render gate's per-voice compass (`Scoring.voice_compass`), so a
solution clean at the draw is clean at the render. The offset instruments give the two canon voices
their own registers: the treble/bass separation a non-octave interval canon needs (a shared keyboard
seats both voices at one octave and they FUSE — the seat moves in whole octaves toward each band's
centre, and one keyboard's two bands admit the subject at the same octave). Bach's own reason for
scoring his interval canons on two manuals or two instruments (design §6, R-4). Pure. `build_ctx` /
`draw_engine_pair` / `solve_pair` all call it; the `range` hard fault keeps the generator inside the
band, so a narrow-compass consort over-constrains rather than overflowing. Fixture: keyboard returns
the split; a consort returns each voice's instrument compass, and it equals `Scoring.voice_compass`.

## 22 · The next step — the harmonic journey, and the close's register clamp (NOT built)

**The harmonic journey (`key_plan: journey`) is the unanimous next step.** Across the operator's ear
and Bob's isolated read of every Stage-2/3 canon (octave, third, contrary), one verdict repeats: the
counterpoint is clean and the interval carries real *vertical* harmony, but the piece "never leaves the
room" — **not one accidental, no tonicisation, no modulation, no leading-tone doing real work**. The
vertical harmony (the interval) is solved; the *horizontal* harmonic direction is absent because the
generator is composed in ONE key with `journey_labels` returning `[tonic]`. The design's answer is
§3.3's `key_plan: journey` — the dux composed span-by-span toward each station's harmonic goal, minted
in that station's LOCAL KEY. For a **non-octave tonal** canon this is self-consonance-safe: both voices
mint each span in the same local key, so the verticals between them are preserved under the re-key
(unlike the octave pair, where the journey must live in a free bass — R-5, §11.1). This RE-KEYS the
solve (a per-span key on `SolveCtx`), the minting (`canon_image` already takes `key`), the derivation
invariant (re-derive per span with the span's key) and the window gate (a cross-key seam) — an
invariant-touching, ear-gated layer (build it with the operator's steer, per `way_of_working`; a soft
register/weight cost is a DEAD lever here and the mole-whack trap). **The module contracts for the
build are §23.** **The close's per-voice register
clamp is a smaller open gap:** the retrieved appended final seats the soprano from a fixed template
octave and is not clamped to the treble instrument's compass (`cadence_render_pipeline` clamps only the
deceptive-cadence bass, #0079), so a narrow treble (recorder, flute — top G6) overflows on a high final
while a wide one (violin — top C7) holds it. Fix at the cadence realiser, not the canon.

---

## 23 · `key_plan: journey` — the module contracts (the priority build, ear-gated)

The harmonic journey is the unanimous next step (design §11.3; feasibility measured @`7929f28e`). What
EXISTS: `planner/journey_planner.plan_journey` → `journey_plan.HarmonicJourney` → `as_key_journey`
(a validated tonic→excursions→tonic itinerary, deterministic per seed); `canon_image.images` already
takes a `key` per call, so minting a span in a station's key needs no new pitch path (L025). What is
SINGLE-KEY today and must become per-span: `SolveCtx.key: str`, the solver, the gate, the invariant.
The generator's `pitch_levels` are key-AGNOSTIC staff positions — the local key enters only at MINTING,
so both image voices mint a span in the SAME key and the vertical between them is preserved under the
re-key (design §11.3, self-consonance-safe for the non-octave tonal pair). The contracts:

- **`canon/canon_schedule.py` (spec §7, build it).** `span_schedule(...)` draws `SpanSlot(start, end,
  key, family)` tiling `[opening_end, body_end)`, each slot's `key` a station of `as_key_journey(...)`
  (the itinerary allocated over the bar budget). It is the ONE RNG use (A005: the family draw); the keys
  are deterministic from the journey. Assert the tiling and that each slot lies inside one station.
- **`SolveCtx` gains the schedule** (`spans: tuple[SpanSlot, ...]`) and a `key_at(onset) -> str` reading
  it; `key: str` stays as the fallback/home key for `single`. `build_ctx` fills `spans` from the plan's
  key journey (`[(home, ...)]` for `single` — byte-unchanged).
- **Mint per span key.** `canon_candidate.cell_images` / `image_notes` call `canon_image.images` with
  `key = ctx.key_at(onset)` for each note's span (a cell is padded so it never straddles a station seam,
  R016 at the boundary — the schedule's slot ends are the cell-length filter). `canon_admit.admits` and
  `canon_window.window_faults` gate in the local key(s) the window spans.
- **The seam is a real vertical (design §11.3).** Across a station boundary the lagging follower is still
  in the old key while the leader is in the new — the window gate sees the cross-relation and the solver
  composes around it or backtracks. Tractable only when phases exceed the lag, hence the ear-gated
  lag/length retune is step 1 (a longer body; the non-octave pair carries it, measured).
- **`canon_invariant.derivation_breaches` re-derives per span** with each span's key (today one `key`);
  it is the LOUD safety net — a mismatched re-key fails the assert on every compose, so a wrong seam
  cannot ship silently.
- **`canon_engine_model.journey_labels`** returns `plan_journey(...)`'s itinerary (today `[tonic]`);
  `body_bars_for` takes the retuned lag/length (step 1).

Fixtures (E007): a 2-station C→G journey composes strict (invariant clean per span) and the G station's
F# actually sounds (a modulation appears); `single` is byte-identical to Stage 3; a journey whose phase
is shorter than the lag is refused or gates to a seam-clean solve, never a smeared cross-relation. Gate:
A/B by ear on the retuned length — the operator's instrument (R-1, ear-gated); Bob confirms correctness
(the modulation is real and clean), the operator judges the taste.
