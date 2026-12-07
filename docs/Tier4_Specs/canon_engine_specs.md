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
(§21) derives the register from the brief at both the draw and the render, so the two solves agree; the
octave keyboard canon stays byte-identical. (Rewritten 2026-09-05 by #0354 into the gate compass and
the seat plan; the "keyboard split" it originally shipped is superseded.) `canon_candidate.cell_images` applies the generator anchor before the image transport. Tonal inversions and real chromatic shifts use the same mint as the completed canon. The `key_plan: journey` per-span key stations (§23) were built entire @`647bf774`, parked on the
operator's ear 2026-09-03/04 (design §11.3), and are LIVE since 2026-11-24 (`f626ea7d0`,
`3f6b4bc24`): both engine variants of `data/genres/canon.yaml` (`octave_accompanied`,
`contrary_accompanied`) write `canon: {preset: …, key_plan: journey}`, the block key overriding
the preset's `key_plan: single`. `CanonEngineModel.journey_labels` then plans a three-part arch
(tonic, the genre's development key, tonic; `src/composition_model/canon_engine_model.py:73-86`),
`canon_engine.build_ctx` turns the allocated key journey into `canon_schedule.key_spans`
(`src/canon/canon_engine.py:146`), `SolveCtx.spans`/`key_at` (`src/canon/canon_candidate.py:51`,
`:63`) mint each span in its station's key, `canon_invariant` re-derives per span, and
`canon_grid_infer.infer_grid` reads each slot in its station's key (`stations=`). What the
operator's scope ruling of 2026-09-05 dropped stays dropped: the applied-dominant pass on the
inferred grid (`canon_grid_applied`, deleted) — the grid declares the chords the pair sounds in
each station's key and nothing further. The close's per-voice register clamp, listed here as
open, landed with #0481 (2026-09-20): the appended final is clamped into each voice's checker
compass (`cadence/final_seat.py`, `cadence_gesture_render._seat_to_compass`). Stages 5-7
(scale/reverse; spiral/twist; two generators/enigma) not built.
**The BREATHING stages built 2026-09-05** (`docs/Tier3_Design/canon_breathing_solution.md`; the
companion spec `canon_breathing_specs.md` is folded into the sections it named and is superseded by
them). Stage 0: the breathing measurements (§24) and the canon rhythm mine
(`data/mined/_corpus/canon_rhythm.yaml`). Stage A1: the engine genres (today the two `canon_engine`
variants of `data/genres/canon.yaml`, `octave_accompanied` and `contrary_accompanied`; the
third/fifth/contrary genres of 2026-09 are retired, `data/canon/presets/_readme.md`) draw a COMPOSED
product-A subject (`intricacy: solo`) whose duration window, seam breath and close arrival come from
that mine (`subject_rhythm_source: canon`), and a solo pair's non-existent countersubject stops
being fed back as material (§6/§7). Stage A2: the REST channel -- `WeaveLine.sounding`, carried by
the slice, the transports, the generator and the image mint, so a canonic voice can stop. Stage B:
the INFERRED harmonic grid (§14) at the beat, in the home key (per station key on a journey
since 2026-11-24), the free bass solved and SPELLED
against it (§13), and the pair solved ONCE at plan time (§17). Stage C: SEQUENCED cells --
Fortspinnung as vocabulary (§6). **Scope ruling 2026-09-05** (`canon_breathing_solution.md`, "Scope
ruling"): harmonic travel in the accompanied canon (the journey's applied dominants on the inferred
grid) and a free-bass register trajectory are DROPPED, not parked; every preset runs the default four
lag-cycles; the audition set was the octave and the three `_accompanied` genres (2026-09-05). The
live engine set is the two accompanied variants above.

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

Frozen dataclasses only; no imports from `canon/` (A009). `CanonLock` lives in
`common/domain_canon_lock.py` (re-exported here) and is still live: the genre's `standard` variant
composes through the v1 `canon` Form, `brief_resolver._resolve_canon_lock` reads it and
`canon_draw.draw_canon_pair` draws against it. The design's deletion gate removes that file.
The block below is the module as of 2026-12 (`src/common/domain_canon.py`).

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
    cantus: str | None         # data/cantus/<stem>.yaml when material == "cantus" (NOT BUILT: no data/cantus/)
    span: str                  # "body" | "cycle"

@dataclass(frozen=True)
class VoiceSpec:
    voice: int
    kind: str                  # "image" | "free"
    source: str | None         # generator id when kind == "image"
    map: TransportMap | None   # when kind == "image"

@dataclass(frozen=True)
class TimeStructure:
    mode: str                  # "open" | "periodic" | "spiral"
    cycle_bars: int            # 0 for open
    step_semitones: int        # 0 unless spiral
    cycles: int                # 1 for open
    body_cycles: int           # >= 1; strict body length = widest image lag x this
    sections: int              # >= 1; > 1 only for open (design §3.3, the midpoint exchange)
    exchange: tuple[tuple[int, ...], ...]   # one image-voice permutation per section after the first

@dataclass(frozen=True)
class SolverWeights:
    node_budget: int
    w_clash: float
    w_arch: float
    w_fidelity: float
    max_fast_run: int          # no default; 0 = breathing cap off (design 11.5)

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
    cell_families: tuple[str, ...] = CANON_CELL_FAMILIES   # span-schedule draw, multiplicity = weight
    inferred_unit: str = "beat"                            # "beat" | "half_bar" | "bar"
    crossing_exempt: bool = False                          # planned crossing (R-4, #0356)
    phrasing: CanonPhrasing | None = None                  # the dux's phrase plan (design §11.14)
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
  (design R-4). The flag is parsed onto `CanonSpec.crossing_exempt` and read from there by the
  refusal, because it has a SECOND reader: `canon_map.planned_crossing_pairs` turns it into the
  image pairs the plan declares to the checker (#0356), so one declaration serves both halves.
- Output is fully resolved: defaults filled (`scale 1`, `reverse false`, `level 0`, `inversion
  false`, `axis 1`, `mode tonal`, solver weights from `common/constants_canon.py` `CANON_SOLVER_DEFAULTS`).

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
    sequences: tuple[tuple[int, int], ...] = (), reshape_rhythm: bool = False,
) -> tuple[WeaveLine, ...]
def cell_family(name: str) -> str        # "seq" | "head" | "tail" | "cs", read off the slice name

def sequenced(*, cell: WeaveLine, step: int, reps: int) -> WeaveLine        # canon_vocab_seq.py
def sequenced_cells(
    *, subject: WeaveLine, sequences: tuple[tuple[int, int], ...], min_notes: int, run_cap: int,
) -> tuple[WeaveLine, ...]
```

Every contiguous slice of `subject` with ≥ `min_notes` notes (`weave_line.sliced`), then each of
`extras` (the CS1 / CS2 lines, which `canon_engine.countersubject_lines` builds from the pair),
names carrying their origin (`S[2:5]`, `CS1[0:3]`). `run_cap` drops a slice whose own fast run
exceeds the breathing cap (design 11.5). Deterministic order. AS BUILT the lines are passed
directly rather than the pair, so the vocabulary needs no subject-domain import (A009).
`reshape_rhythm` (set by `canon_engine.build_ctx` when the spec has a free voice) adds, beside each
fully sounding slice, its rhythm-reversed copy (`~rhythm`) when that copy differs and keeps within
the run cap. Fixtures:
the count of slices for a 4-note subject is 6 at `min_notes 2`; a 4-note subject plus a 3-note CS
gives 9, covering all three families.

**SEQUENCED cells (Stage C, folded from `canon_breathing_specs.md` S4.1).** `sequenced` restates
`cell` `reps` times, restatement r seated `step * r` diatonic steps DOWN, durations and `sounding`
kept verbatim, name `f"{cell.name}~seq({-step:+d}x{reps})"`; asserts `step >= 1`, `reps >= 2`.
`sequenced_cells` spins every HEAD slice (`[0:k]`, `min_notes <= k <= 5`) through every
`(step, reps)`, applying the run cap to the CONCATENATION -- three restatements of a fast head make
one long fast run across their seams, which is the unbroken passage the breathing cap refuses.
`cell_vocabulary` appends them; `sequences=()` (the default) is byte-unchanged. `cell_family` tests
`~seq(` FIRST, because a sequenced head carries `[0:` too and what it IS is a sequence. The alphabet
is `constants_canon.CANON_SEQUENCE_SHAPES = ((1, 2), (1, 3), (2, 2))` -- written in the design with
the sign of the SHIFT (`(-1,2)`, `(-1,3)`, `(-2,2)`), which is what the minted NAMES read; the
`step >= 1` contract here takes the magnitude, and the two agree cell for cell. Without this family
nothing in the vocabulary restates a placed cell TRANSPOSED, so however the schedule is drawn the
idea can only recur at pitch or not at all (Bob: *"the idea disappears after bar 7"*). Fixtures:
a 3-note head at `(1, 3)` gives 9 notes whose restatements are exact step-down copies; a 4-note
subject at `((1, 2),)` gains exactly 3 `seq` cells; a sequence over the run cap is absent; a `seq`
cell's images pass `derivation_breaches` under a direct and an inverted map.

---

## 7 · `canon/canon_schedule.py` — the span schedule (planner, Stage 2)

```python
@dataclass(frozen=True)
class SpanSlot:                                            # canon_schedule.py
    start: Fraction; end: Fraction; key: str; family: str = ""   # "head" | "tail" | "cs" | "seq"
    role: str = ""; target_pl: int = 0      # a phrased canon's span role and register target (§11.14)

def key_spans(                                             # canon_schedule.py: the key stations
    *, key_journey: list[tuple[int, str]], body_end: Fraction, bar_length: Fraction,
) -> tuple[SpanSlot, ...]
def span_schedule(                                         # canon_span_plan.py
    *, keys: tuple[SpanSlot, ...], opening_end: Fraction, body_end: Fraction,
    bar_length: Fraction, families: tuple[str, ...], rng: RngSource,
    opening_sequences: tuple[Fraction, ...] = (),
) -> tuple[SpanSlot, ...]
def material_schedule(...)  -> tuple[SpanSlot, ...]       # canon_phrase_plan.py: phrased or drawn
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

**AS BUILT (Stage A1, folded from S1.4) the distribution is narrowed to the families that HAVE
material.** `canon_engine._families_with_material` filters the spec's declared `cell_families` to
those the drawn vocabulary classifies into. A solo pair has no countersubject, so `cs` names
nothing, and a span drawn `cs` would prefer a cell that cannot be found -- the fidelity term then
reads the same for every candidate there and that span contributes nothing to breaking the walk.
This is the distribution defined over its own support, not a fallback; an EMPTY result refuses,
because a vocabulary classifying into no declared family is a vocabulary bug. `SpanSlot.family` is
now `"head" | "tail" | "cs" | "seq"`.

---

## 8 · `canon/canon_window.py` — the windowed gate (Stage 2)

```python
def window_faults(
    *, fixed: list[Placed], candidate: list[Placed], key: str, metre: tuple[int, int],
    compass: dict[int, Band], lookback: Fraction,
) -> list
```

Selects from `fixed` every note overlapping `[min(candidate onsets) - lookback, max(candidate offs))`,
converts with `weave_note.to_notes`, and retains checker errors from `weave_gate.gate_faults(...)` plus the canon's cap on consecutive similar motion. The body has no authentic cadence span. Candidates use the same scheduled cutoff and image pitches as the rendered canon.

---

## 9 · `canon/canon_cost.py` — candidate cost (Stage 2)

```python
def candidate_cost(
    *, weights: SolverWeights, soft_clashes: int, unisons: int, seat_distance: int, in_family: bool,
) -> float
def candidate_bound(*, weights: SolverWeights, seat_distance: int, in_family: bool) -> float
def soft_counts(                                                                    # canon_gate
    *, candidate: list[Vertical], window: VerticalWindow, metre) -> tuple[int, int]
```

`w_clash * (soft_clashes + unisons) + w_arch * seat_distance + w_fidelity * (0 if in_family else 1)`.
`soft_clashes` and `unisons` come from `canon_gate.soft_counts` — the shipped `_clashes` soft count,
generalised over all fixed voices, plus the same-pitch verticals a unison is. Pure arithmetic;
fixtures on the ordering of two candidates and on a clash costing more than none.

**`candidate_bound` is the cost less its clash term, and therefore a LOWER BOUND on it** (soft counts
and `w_clash` are both non-negative). That is what lets `canon_span_domain.span_candidates` yield
lazily through `canon_span_order.ordered_candidates`: a candidate waits in a heap under its bound and
is minted and measured only when the bound alone brings it to the front, so a node that takes its
first clean candidate never costs the whole domain. **The yielded order is the full sort's exactly,
ties included**, which is why it is verified by recomposing and diffing the `.note` rather than by
any golden file (E008). Its ceiling is `w_arch * _DUX_ARCH_SPAN + w_fidelity` = 1.85 against a clash
weight of 1.0, so it prunes nothing at a node whose cheapest candidate already carries two clashes —
laziness helps material that breathes, and dense material still measures its whole domain.

`soft_counts` reads notes through the `Vertical` protocol (`pitch`/`onset`/`duration`/`voice`), which
both `Note` and `Placed` satisfy, so the solver measures its minted `Placed` directly. Its `window` is
a `VerticalWindow` — the fixed notes ordered by onset beside the longest duration among them — built
once per span and bisected per candidate note, the overlap query narrowed by `start - longest` as an
exact lower bracket. Same counts, same order; measured as the solve's hot loop before the change.

**`in_family` replaces `is_head` (design 11.8).** The fidelity term was written as "a head cell over
a tail" before the span schedule existed, which is its DEGENERATE case: one family for the whole
body never varies with position, so it cannot break a walk out of a repeated cell. Read against the
span's own drawn family it is the same term made position-dependent — the engine's only lever on
which material sounds where.

---

## 10 · `canon/canon_solver.py` — the search (Stage 2; Stage 5 adds scale/reverse; Stage 6 the twist)

```python
@dataclass(frozen=True)
class CanonSolution:                         # canon_solution.py
    generators: dict[str, WeaveLine]         # the solved lines (opening + cells + links)
    seats: dict[int, int]                    # voice -> seat_octave
    placed: tuple[Placed, ...]               # every image voice, strict body only
    nodes: int                               # search effort, for the trace
    bass: tuple[Placed, ...] = ()            # the free bass, filled at plan time (§17)

def solve(
    *, ctx: SolveCtx, subject: WeaveLine, tracer: Tracer = NULL_TRACER,
) -> CanonSolution | None
```

AS BUILT the solve's inputs ride one frozen `SolveCtx` (`canon_candidate.py`), which
`canon_engine.build_ctx` fills identically for the draw and the render: the spec, home key, metre,
compass, seats, vocabulary, weights, lookback, `body_end`, node budget, the key stations (`spans`)
and the material schedule (`schedule`).

- Depth-first over spans in onset order: each generator grows forward from its current end
  (`span_at(schedule, onset=gen.total())`, `canon_solver.py:70`; corrected 2026-09-15: this said
  `placement_order`, which `canon_order.py` builds and tests but the solver never calls), generators in declaration order, candidates by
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
def refusal(*, subject: WeaveLine, spec: CanonSpec, key: str, metre: tuple[int, int],
            compass: dict[int, Band], centres: dict[int, int]) -> str | None
```

The reason the subject cannot found this canon, or `None` when it admits: every image seats in its
voice's `compass` (§21) — toward that voice's `centres` entry, the register PLAN, not the band's
midpoint — and the images over the subject's span are `weave_gate.is_clean`. Generalises
`weave_stretto.stretto_entries` to arbitrary maps.

It returns a REASON rather than a bool (#0354) because a subject wider than the instrument and a
subject that clashes with its own image are different problems with different fixes, and one shared
"rejected by canon_admit" progress line named neither. The two strings are `"no seat -- …"` and
`"images clash -- …"`, and `draw_engine_pair` prints whichever it gets beside the breathing filter's
own refusal and the solve's, so a burnt draw says which of the three gates burnt it (L031's D003
corollary). Fixtures (`tests/canon_solver_test.py`): the octave subject returns `None`; a four-octave
line in a 36-semitone band returns a reason that `startswith("no seat")`. A clash fixture is owed.

## 12 · `canon/canon_draw.py` and `canon_engine.draw_engine_pair` — the draw loops (Stage 2)

`canon_draw.draw_canon_pair(*, brief, subject_source, lock: CanonLock, total_bars, tracer) ->
GeneratedSubjectPair` is kept unchanged as the v1 lock's draw (the `canon` Form). The engine draws
through its own loop in `canon/canon_engine.py`:

```python
def draw_engine_pair(
    *, brief: ResolvedBrief, subject_source: SubjectSource, spec: CanonSpec,
    key_journey: list[tuple[int, str]], body_end: Fraction, bar_length_: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> GeneratedSubjectPair
```

It screens each drawn subject with `canon_admit.refusal`, ranks the admitted ones against the corpus
bands (`canon_select`), and returns the first in rank order that solves; the attempt budget and seed
stride stay, and the refusal message names the gate that burnt the draws and the fix.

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

**AS BUILT (Stage B, folded from S3.4) the module is `canon/canon_bass.py` and the entry point is**

```python
def solve_free_voice(
    *, pair_placed: list[Placed], subject: WeaveLine, grid: HarmonicGrid, key: str,
    metre: tuple[int, int], bar_length: Fraction, body_end: Fraction, seed: int, bass_band: Band,
    bass_voice: int, enter_bar: int, solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
    tracer: Tracer = NULL_TRACER, complementary: bool = False,
    rhythm_rank: int = 0, refusal: list[str] | None = None,
) -> list[Placed]
```

`CanonEngineModel._plan_bass` calls it at up to three `rhythm_rank`s, collecting each refusal, and
refuses loudly when all three fail; `complementary` is set when no image map inverts. The running
line's solve (`solver.solve_voice`) lives in `canon/canon_free_line.py`.

The alternating motivic/running texture (`canon_bass_plan.mixed_grid`, operator-approved) is KEPT;
what changed is what it harmonises. Each motivic unit's `figure_targets` anchor to the INFERRED
grid's own root at that unit's start (`canon_bass_plan.slot_root_degree`), not to a private per-phase
surrogate; `chord_tones_per_beat = chord_context_at_onsets(grid, key, onsets, declared_only=True)`
and `leading_tone_per_beat = leading_tone_context_at_onsets(grid, key, onsets)` are the checker's own
authorities. `canon_bass_plan.progression` and `triad`, and the prelude-journey vocabulary import
they needed, are DELETED with the plan they served.

`theory/grid_harmony.chord_degrees_in_frame(slot, frame_key, declared_only=False)`: with
`declared_only`, a natural a semitone BELOW a chord pc counts only where the slot declares that
raise. Default False is byte-identical for every other caller. Without it a plain tonic makes
degree 7 a "chord tone" (B is a semitone under C), so a voice pulled toward chord tones is pulled
onto a leading tone under a chord that has none.

**Realisation goes through `spell_line(midis, onsets_abs, grid)`** -- the L025 raise component --
before `Placed` is built. This is the CHANNEL the free bass never had: every note used to realise
straight through a diatonic position map, so a declared accidental could not sound whatever the plan
said, and the bass's chromatic content was a structural zero rather than a musical one. The degree
stays the diatonic degree the solver chose; only the pitch is spelled.

Fixtures: a bass on degree 4 under a declared V/V is spelled a semitone up and the piece checker
files no `unwarranted_chromatic`; the same degree under a plain I slot is NOT raised;
`chord_degrees_in_frame(declared_only=True)` on a plain tonic returns `{1, 3, 5}` (today `{1, 3, 5, 7}`);
a slot root outside the key refuses rather than rounding.

## 14 · `canon/canon_grid_infer.py` — the inferred grid (Stage 4)

**AS BUILT (Stage B, folded from S3.2/S3.3).** The unit is not the genre's `harmonic_rhythm` (which
names the SUBJECT frame) but the preset's own `inferred_unit`, because the corpus implies harmony at
the BEAT: 82–94 % of Bach's canonic pair's on-beat notes are chord tones of ONE triad, while at the
bar the same pair sounds all seven degrees in 40 % of its bars (design §11.9). A bar-wide reading
finds nearly nothing; a beat-wide one finds the real chord.

```python
def inferred_unit_length(*, name: str, metre: tuple[int, int]) -> Fraction
def infer_grid(
    *, placed: list[Placed], key: str, unit: Fraction, metre: tuple[int, int], body_end: Fraction,
    cadences: list[CadenceSpec], total: Fraction,
    stations: tuple[tuple[Fraction, str], ...] = (),
) -> HarmonicGrid

def implied_root(                                          # theory/harmony_infer.py
    *, notes: list[Note], window: tuple[Fraction, Fraction], key: str, previous_root: int | None,
    beat: Fraction,
) -> int
def triad_scores(*, weights: dict[int, Fraction], key: str) -> dict[int, Fraction]
```

Windows of `unit` tile `[0, body_end)`; per window the sounding `placed` notes give a root through
`implied_root`, and a window in which NEITHER voice sounds inherits the previous root (the harmony
has not changed, the voices have stopped). The first window must sound: the leader states the
subject from the body's first instant, so an empty one is a refusal, not an inheritance. Each
window is read in its LOCAL KEY: the home key for a single-key canon, and on a journey the key of
the station covering it (`stations`, one `(start, key)` per key-journey arrival, which
`CanonEngineModel._grid` passes; a window opening a new station restarts root continuity at the
tonic). `src/canon/canon_grid_infer.py:20` states the rule. Then the appended close's bars take `harmonic_planner_cadence`'s own cadence
protos (the close is composed outside the canon); then `harmonic_planner_resolve.resolve_protos`
(the B2 forced dominant rides in with it, so a minor-key degree-5 slot before a tonic declares its
leading tone). **No dominant-prep override on body slots** -- the pair sounds what it sounds.
`_resolve` and `_Proto` are made PUBLIC in the planner (`resolve_protos`, `Proto`) rather than
copied (L017); the rename carries no behaviour. Asserts the grid tiles `[0, total)`.

`implied_root` scores the seven DIATONIC triads of the key and nothing else -- the restriction that
makes the reading falsifiable, since a chromatic pitch class then belongs to no candidate and can
never be explained away as a chord of its own. Score is sounding DURATION inside the window, so a
held minim states its chord and a passing semiquaver does not. Ties break by the lowest note
attacking on a beat, then by continuity with the previous slot, then by the lowest degree.
`canon_metrics.best_triad` is RE-BASED on the same scorer, so a printed number and a planned grid
read chords with one function; this narrows the measurement's candidate set from all twelve roots by
three qualities, and NCT figures printed before and after are not comparable.

An applied-dominant pass (`canon_grid_applied.declare_applied_dominants`, the planned journey's
tonicisations declared where the pair sounded no contradicting natural) was built on this grid,
measured over a 16-bar body to declare nothing -- a strict pair sounding the whole key leaves the
bass no beat to tonicise on -- and DROPPED by operator ruling 2026-09-05 with the journey it served
(`canon_breathing_solution.md`, "Scope ruling"). The grid declares the diatonic triads of each
window's local key and the close's cadence harmony; a journey's change of key comes from its
stations, never from an applied-dominant declaration.

Fixtures: a pair spelling I–V–I over three beats yields those numerals; a window with both voices
resting inherits; a silent opening window refuses; a minor-key degree-5 slot before a tonic carries
its raised leading tone; no body slot carries a secondary target.

---

## 15 · `canon/canon_invariant.py` — the derivation invariant (Stage 1, kept name)

```python
def derivation_breaches(
    *, notes: list[Note], solution: CanonSolution, spec: CanonSpec, key: str, bar_length: Fraction,
    body_end: Fraction | None, spans: tuple[SpanSlot, ...] | None = None,
) -> list[CanonBreach]
```

`spans` carries the key stations, so a journey's images are re-derived in each span's own key.

For each image voice: the multiset of re-derived sounds (`canon_image.images` of the solution's
generator line under the voice's map, with wrapped copies for `periodic`/`spiral`) versus the
multiset of that voice's notes before `body_end`; cantus voices versus their line; free voices
skipped. Exact Fractions, no tolerance. Reject fixtures: one per map term (design §9), cantus
altered, image dropped, image added; negative control on a mutated free note.
`canon_engine_model.render_model_body` asserts zero breaches on every compose.

## 16 · `canon/canon_enigma.py` — the riddle solver (NOT BUILT; deferred to Stage 7)

The contract below is the design's; no `canon_enigma` module, `solve_enigma` or `candidate_maps`
exists (see the status banner).

```python
def solve_enigma(*, leader: WeaveLine, key: str, metre: tuple[int, int], compass: dict[int, Band], candidates: tuple[TransportMap, ...]) -> tuple[TransportMap, ...]
def candidate_maps(*, span: Fraction, beat: Fraction, levels: range, scales: tuple[Fraction, ...]) -> tuple[TransportMap, ...]
```

`solve_enigma` returns, in candidate order, every map whose images of `leader` (seated toward the
compass centres) are `weave_gate.is_clean` against the leader. Fixtures: recovers the map of a
solver-built canon; empty for a leader that is dissonant with itself at every candidate.

---

## 17 · `composition_model/canon_engine_model.py` — the Form (Stages 2–6)

AS BUILT the engine is a SIBLING Form, `CanonEngineModel` (`name = "canon_engine"`, registered in
`composition_model/__init__.py`), on the `ImitativeModel` base (material seam). The v1 lock keeps
its own Form, `composition_model/canon_model.py` (`name = "canon"`, `canon_draw.draw_canon_pair`),
for the genre's `standard` variant. The design contract the engine Form follows:

- `generate_pair` → `canon_engine.draw_engine_pair` (§12), screened by `canon_admit.refusal`.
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

**AS BUILT (Stage B, folded from S3.5): the canon is SOLVED ONCE, at plan time.** The order is
forced -- an `inferred` grid is read off the notes the pair sounds, so the solve must precede the
grid, and the grid must precede the free bass that harmonises it. `CanonEngineModel.build_spans`
therefore calls `solve_pair`, builds the grid from `sol.placed`, and returns
`PlanSpans(..., canon=sol)`; `planner.formal_planner` threads it to `FormalPlan.canon` (both fields
typed `object | None` so `common.domain` keeps no dependency on `canon/`, A009);
`render_model_body` asserts the plan carries a `CanonSolution` and mints from it. The render's
re-solve is GONE -- with it goes the seam in which a render-time re-solve could disagree with the
grid the plan was built on and nothing would say so. The DRAW's feasibility solve stays
(infeasibility is settled at the draw, L021).

`build_spans` returns ONE body `FigurationSpec` (`start_bar=1`, the whole body, `from_key` the home
key) with `progression=()`: the span keeps the body's boundaries for the checker and the phrasing,
and the harmony itself lives on the grid, which carries the chords the pair sounds, chromatic roots
and changing local keys included (`canon_engine_model.py:149-153`). A preset that still declares
`harmonic_grid: ground` builds its report grid from the declared ground instead
(`CanonEngineModel._grid`, one root degree per body bar). The engine variants inherit the genre's
top-level `ground:` from `data/genres/canon.yaml`; their `inferred` presets never read it.

## 18 · Readers outside the package

- `brief/brief_resolver_canon.resolve_canon_spec` (called from `brief_resolver.py:330`) calls
  `canon_spec.spec_from_block` and fills `ResolvedBrief.canon_spec`; `brief_resolver._resolve_canon_lock`
  stays beside it for the v1 `ResolvedBrief.canon`.
- `planner/register_driver_step._canon_plan` → a `RegisterFrame` with one `HomeBand` per voice from
  the solution's seats (report-only, regime `legacy`); the `brief.canon` guards unchanged.
- `annotation/build_canon_spans.py` (NOT BUILT; `src/annotation/` builds through
  `annotation_build.py`): one `Span(voice, start_bar, end_bar, LAYER_THEMATIC, label)` per
  image/cantus/free voice from the solution; validated like every other label.
- `driver_pipeline._gate_and_score`: unchanged.

## 19 · Data files

- `data/canon/presets/<stem>.yaml` — the design §10.2 rows, grammar §10.1; a `_readme.md`.
- `data/cantus/<stem>.yaml` (NOT BUILT: cantus material is unimplemented and no `data/cantus/`
  exists) — `{name, metre, key, degrees: [...], durations: [...], pitch_levels: [...],
  source: "canonical.db BWV …"}`, mined (ruling R-8); a `_readme.md`.
- `data/genres/canon.yaml` — AS BUILT one genre file with `variants:`: `standard` keeps the v1
  `canon: {distance_bars, interval_semitones}` lock and its `ground:` on the `canon` Form;
  `octave_accompanied` and `contrary_accompanied` set `form: canon_engine` and
  `canon: {preset: <stem>, key_plan: journey}`. The per-row genre files of 2026-09 are retired.
- `common/constants_canon.py` — `CANON_SOLVER_DEFAULTS`, `CANON_SEQUENCE_SHAPES`,
  `CANON_LINK_MAX_BEATS` and the other cross-module canon constants. The window lookback is
  module-local (`canon_engine._LOOKBACK_BARS = 2`); the enigma candidate grid bounds belong to the
  unbuilt §16.
- `data/mined/_corpus/canon_rhythm.yaml` — the canon RHYTHM grammar (§24), read live by
  `counterpoint/gesture_rhythm_table.py`. Regenerable: `python tools/research/mine_canon_rhythm.py`.
- The two engine variants declare `intricacy: solo` and `subject_rhythm_source: canon`; each preset
  they use declares `harmonic_grid: inferred` and `inferred_unit: beat`. The `standard` variant's v1
  lock and `data/canon/presets/octave_below.yaml` stay the measurement baseline (R-1).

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

## 21 · `canon/canon_compass.py` — the gate compass and the seat plan (Stage 3; rewritten by #0354)

```python
def notional_compass(*, brief: ResolvedBrief) -> dict[int, Band]
def seat_centres(*, brief: ResolvedBrief, spec: CanonSpec) -> dict[int, int]
```

TWO decisions, and one function making both with one authored octave is what caged the keyboard
canons. Both are derived from the brief (and, for the seat, the spec) so the draw — which cannot see
the seated scoring — and the render build them identically; a byte-for-byte agreement, else the
draw's solution fails to re-solve at render.

**`notional_compass` — the hard GATE compass.** A keyboard (the binding seats no single-line player,
`FormationBinding.single_line_stems` None — nvoice_parts.md S10.6 item 158 — one
shared body) gates in the INSTRUMENT's own compass, and takes it from the very `Scoring` the render
gates through: `driver_scoring.scoring_from_formation` over the default binding
(`data/formations/_defaults.yaml`, two parts) or over a keyboard consort's formation binding —
`driver_resolve._resolve_scoring`'s own builder, called rather than re-derived, so the two cannot
drift (L017). A consort-less canon of three voices is refused: it names its keyboard consort. Harpsichord: `(29, 89)` for every scored voice, since both hands ride one
body and `Scoring.voice_compass` unions it (S001: a hand in the other's register is performance
practice, not a fault). A distinct-body consort returns `{v: voice_compasses(stems)[v]}` (`stems` = its
binding's `single_line_stems`)
— each voice its own instrument's real sounding compass, which likewise **is**
`Scoring.voice_compass`. The `range` hard fault then keeps the generator inside the instrument, so a
narrow-compass consort over-constrains rather than overflowing.

**`seat_centres` — the register PLAN.** The MIDI each image voice's seat octave is drawn toward. On a
keyboard the UPPER image voice centres on the **tessitura anchor** — `voice_planning_band`'s ceiling
(the right hand's `tessitura_high`) less `_KEYBOARD_ANCHOR_DROP` = 9, which is exactly where the
former upper band's centre sat — and every other image voice is TRANSPORTED from it by
`canon_image.real_semitones` of its offset difference, the offset being `image_position(m, pos=0)`:
that reads a direct map as its level and folds an inverted map's mirror about the axis into the same
number, so one rule serves both. A distinct-body consort keeps the band midpoint it always had.

The authored octave this replaced applied the OCTAVE canon's interval to every keyboard canon,
whatever its preset declared. It was a cage, not a collision: the two bands' intersection is 14
semitones for the third against 18 for the octave, and the subject already occupies 10 to 15, so
nearly every candidate failed the range gate and the search visited its whole domain at every node
(`canon_third_accompanied` never completed; #0354). Bach's canons at the second, third and fourth on
one manual keep the pair in ONE register and let it cross — which the presets already declare with
`crossing_exempt`.

Pure. `draw_engine_pair` and `solve_pair` call both and pass them into `build_ctx`, which receives
them. Fixtures (`tests/canon_compass_test.py`): the keyboard gate is `(29, 89)` on every voice and
equals the production-built keyboard scoring's `voice_compass()` (`a_keyboard_scoring`,
`common.testing.scoring_builders`); a consort's equals `Scoring.voice_compass`; a keyboard consort
resolves to the same keyboard as the no-consort default, and a consort-less three-voice brief is
refused; the octave
canon's centres are `{0: 75, 1: 63}` (unmoved); a third seats its pair 3–5 semitones apart; an
inverted `level: 4, axis: 1` map seats +7 and `axis: 3` seats +13, so the mirror is read, not ignored.

> **Closed, #0355** (implemented): the seat search no longer probes `line` transposed by `level`.
> `canon/canon_image_seat.py` owns it, realising the IMAGE through the same `canon_image` mint the
> piece sounds, so an inverted map's octave is chosen against the pitch set that actually sounds.
> `canon_engine.image_seats` is the single call site the solve context, `canon_admit`'s screen and
> the draw's selection ranking all read (L017).
>
> **What the seat plan is and is not warranted by** (measured 2026-09-14, §11.12 of the design):
> for a DIRECT map `seat_centres` aims at the canonic interval and Bach realises exactly that
> (residue ±2 over eleven canons). For an INVERTED map there is NO corpus target —
> `gap = axis − 2·median(leader)`, so a pitch sets the register and his eight inverted canons
> scatter over 27 semitones. The `+7` an inverted `level: 4, axis: 1` map seats at is therefore a
> centring hint, not a target, and `canon_select` does not rank toward it.

## 24 · The BREATHING measurements and the canon rhythm mine (Stage 0)

Folded from `canon_breathing_specs.md` S0.1–S0.3. Bob's *"fourteen bars without a rest, without a
long note"* had no band until the corpus was measured; this is the instrument that band is read
with, and the data the composer then DRAWS from (A003/D018 — never a constant).

### 24.1 `canon/canon_metrics_rhythm.py`

```python
def ioi_events(rows: tuple[NoteRow, ...]) -> list[tuple[Fraction, Fraction, Fraction]]  # (onset, ioi, gap)
def value_shares(rows) -> tuple[float, float, float, Fraction, Fraction]  # >=1/4, >=1/2, <=1/16, longest, base
def rest_time_share(rows) -> float
def staggered_attack_share(a: tuple[NoteRow, ...], b: tuple[NoteRow, ...]) -> float
def dissonant_dyad_share(a, b) -> float
```

An IOI is measured between CONSECUTIVE ONSETS, so a voice of n notes has n−1 and the final note's
length is never invented. `gap = next.onset − (onset + duration)`; a gap is a REST iff it reaches
`CANON_REST_MIN` (1/32 — below that it is a player's detache, not silence).
`rest_time_share = Σ rests / Σ iois`; `base` is the modal IOI. `staggered_attack_share` is, over the
union of two voices' attack instants, the share at which exactly ONE attacks — what a held note in
one voice against motion in the other produces. `dissonant_dyad_share` judges the sounding dyad at
each such instant by `PIECE_CONSONANT_SEMITONE_CLASSES`, the piece checker's own set (L017). Pure;
`tools/canon_measure.py` prints a BREATHING block per voice and a PAIR TEXTURE block, each beside
its corpus band. Fixtures: all-legato reads rest 0; a real minim interval reads as the longest and
in the ≥ 1/2 share; two voices attacking together read stagger 0 and apart 1; a fifth reads
consonant and a second dissonant; a voice too short to carry an interval refuses.

### 24.2 The mine → `data/mined/_corpus/canon_rhythm.yaml`

`tools/research/mine_canon_rhythm.py` (the argv shell, A010) over
`analysis/device/extract_canon_rhythm{,_table,_io,_emit}.py` and `canon_rhythm_types.py`.
Population: `SELECT ID FROM vMovement WHERE genre = 'canon' AND actuators IN (2, 3) ORDER BY ID`
(23 movements as at 2026-09-05) — `genre` here is the CORPUS's own column, a different namespace
from `data/genres` (M010). Canonic voices are actuator ordinals 1–2 and the free bass ordinal 3,
the bass **asserted by register** (its median MIDI below both), never taken from its ordinal, which
is MIDI order (CLAUDE.md). `Duration` in the corpus is the inter-onset interval and so can never
show a rest, so the sounding length comes from `release_tick − onset_tick` over the movement's
`ppq`; simultaneous notes of one actuator collapse to one attack sounding until the last releases.
A movement whose metre is absent or changes mid-piece is EXCLUDED and counted (its 2-bar windows
have no single bar length); nothing is substituted for it.

Metre classes: `simple` (denominator 2 or 4), `triple_simple` (3/8), `compound`
(`theory.metre.is_compound_metre`). Per class × {`canonic`, `bass`}: `value_share`,
`long_value_share` (the relative mix of `CANON_LONG_VALUES` = 1/4, 3/8, 1/2, 3/4, 1, with
`long_unlisted` counting the ≥ 1/4 intervals outside that alphabet), `rest_time_share`
(median_low/p10/p90), `rest_length_share` (quantised to the 1/16 grid — a release is a MIDI gate
time, so a raw rest length carries articulation, not a notated value), `two_bar_window`
(`with_minim`/`with_quarter`/`with_rest` over sliding 2-bar windows stepping ONE bar — the unit the
composer draws at), and the per-voice census behind them. A table below
`CANON_MINE_MIN_MOVEMENTS` (3) is written `{insufficient_n: true, movements: n}` and REFUSES at the
draw. Every share is rounded to `CANON_MINE_SHARE_PRECISION` (6) decimals, and the reader's
sum-to-one tolerance is DERIVED from that (`N × 10⁻⁶`) rather than authored beside it — an absolute
1e-6 is tighter than the file the emitter can write.

**Measured on the current corpus (2026-09-05), `simple/canonic` — the class the 4/4 canon genres
draw at:** 17 movements, 34 voices; 2-bar windows with a minim **0.365**, with a crotchet 0.851,
with a rest **0.346**; `long_value_share` `{1/4: 0.696, 3/8: 0.120, 1/2: 0.080, 3/4: 0.065, 1:
0.039}`. `triple_simple` (one movement) and `compound/bass` (two) are `insufficient_n`.

The run prints one row per movement and voice — base value, ≥ 1/4, ≥ 1/2, longest, rest share —
which reproduces the design's own §2.1 table; reading it IS the Stage-0 gate.

---

## 22 · The next step — the harmonic journey, and the close's register clamp (both BUILT)

> **Record of 2026-09-04; both halves now built.** The `key_plan: journey` layer this section
> argues for was built @`647bf774`, parked 2026-09-03/04 (design §11.3), and is LIVE since
> 2026-11-24: both engine variants of `data/genres/canon.yaml` write `key_plan: journey`, and the
> inferred grid reads each slot in its station's key (`src/canon/canon_grid_infer.py:20`, §14). The
> applied-dominant pass on the inferred grid (`canon_grid_applied`) stays deleted by the operator's
> scope ruling of 2026-09-05 (design §11.11; `canon_breathing_solution.md` § "Scope ruling"). The
> close's per-voice register clamp landed with #0481 (2026-09-20): the appended final is clamped
> into each voice's checker compass (`cadence/final_seat.py`). The text below is the verdict that
> motivated both.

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

> **BUILT @`647bf774`, parked 2026-09-03/04, LIVE since 2026-11-24.** Every contract below
> shipped: `canon_schedule.key_spans` (called by `canon_engine.build_ctx`, `canon_engine.py:146`)
> and `key_at` (imported by `canon_candidate.py:23` and `canon_invariant.py:22`), `SolveCtx.spans`
> and `key_at` (`src/canon/canon_candidate.py:51`, `:63`), the per-span mint in
> `canon_candidate.cell_images`, the per-span re-derivation in `canon_invariant`, and
> `CanonEngineModel.journey_labels`' three-part arch. Data reaches it through the genre: both
> engine variants of `data/genres/canon.yaml` write `canon: {preset: …, key_plan: journey}`, the
> block key overriding the presets' `key_plan: single`. The applied-dominant pass is the one part
> of the 2026-09 plan the scope ruling dropped (design §11.11). **Read this as the record of the
> contracts the build followed.**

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
  R016 at the boundary — the schedule's slot ends are the cell-length filter). `canon_admit.refusal` and
  `canon_window.window_faults` gate in the local key(s) the window spans.
- **The seam is a real vertical (design §11.3).** Across a station boundary the lagging follower is still
  in the old key while the leader is in the new — the window gate sees the cross-relation and the solver
  composes around it or backtracks. Tractable only when phases exceed the lag, hence the ear-gated
  lag/length retune is step 1 (a longer body; the non-octave pair carries it, measured).
- **`canon_invariant.derivation_breaches` re-derives per span** with each span's key (today one `key`);
  it is the LOUD safety net — a mismatched re-key fails the assert on every compose, so a wrong seam
  cannot ship silently.
- **`canon_engine_model.journey_labels`** returns `plan_journey(...)`'s itinerary (today `[tonic]`;
  AS BUILT it returns `[tonic, *development_journey_<mode>, tonic]` from the genre, not
  `plan_journey`, and `[tonic]` for `single`);
  `body_bars_for` takes the retuned lag/length (step 1).

Fixtures (E007): a 2-station C→G journey composes strict (invariant clean per span) and the G station's
F# actually sounds (a modulation appears); `single` is byte-identical to Stage 3; a journey whose phase
is shorter than the lag is refused or gates to a seam-clean solve, never a smeared cross-relation. Gate:
A/B by ear on the retuned length — the operator's instrument (R-1, ear-gated); Bob confirms correctness
(the modulation is real and clean), the operator judges the taste.
