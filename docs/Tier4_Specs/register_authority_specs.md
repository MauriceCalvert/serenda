# Spec: register_authority — frame · events · script · ledger · close

**Status:** APPROVED with the design — operator ruling 2026-08-27 ("design and spec
approved"; design @4f9dc2ba, this spec @2316cc6d). Nothing is built yet; **S0 is unblocked**
and the build-order table below governs. Rationale lives in the design; this file states
only WHAT to build. Where the two disagree, the design wins and this file is the defect
(fix it in the same commit).

**Responsibility:** give the design's stages a contract precise enough to transcribe into
code without a further decision: module paths, frozen dataclasses, keyword-only signatures,
constants with homes, deterministic algorithms, assertions, data grammars, and the fixtures
every checker must reject (E007). Stages S0–S3 and S5 (the committed prefix plus the
resequenced close, design §9.1.1–.2) are specified to transcription precision. S4, S6, S7,
S8 are specified as **contracts only** (§8): each is individually re-approved (design
§9.1.1), so expanding them now would be speculative; expanding a contract to transcription
precision is the FIRST deliverable of that stage's own session, appended to this file.

**Supersedes:** `planner_authority_specs.md` §6.8's register rows — the AR(1) register WALK
specified there (blocked on §7.9 item 3) is **retired unbuilt**: the design rejects a
generative register walk (`planner_authority_rejected.md` §8) and replaces the register axis
with frame + events + script. §7.9 item 3 (within-movement register sd) is likewise retired;
M1–M5 (§3 here) are the register axis's measurements now. The same commit as this spec adds
the superseding banner to that file's §6.8 AND rewrites its §10.2 artefact comment (§11):
§10.2 currently instructs that adding the two register rows "IS the step that turns the
register walk on", and M1 mines exactly the within-movement sd that was the only missing
switch — left unedited, §10.2 is a standing instruction to arm a rejected mechanism the
moment S0 files. The density walk and every non-register row of `planner_authority_specs.md`
are untouched.

**Read before building any stage:** `register_authority.md` §4 (the objects), §9.1 (campaign
governance — binding), §12 (risk register); `way_of_working.md`; this file's §2.

**New packages:** none. **New modules:** §10 manifest. **Data:**
`data/mined/<slice>/register_frame.yaml` (S0 artefact, grammar §9) ·
`data/register/expected_faults.yaml` (the §2.6 stage table).

**Depends on (existing, verified):** `common.domain` (`Scoring`, `VoiceCapability`,
`FigurationSpec`, `EntrySpec`, `EpisodeSpec`, `GaitVariant`, `HarmonicGrid`, `HarmonicSlot`,
`DramaturgicArc`), `common.voice_layout.VoiceLayout`, `register.seat_window`
(`cell_reach`, `fig_seat_window`), `register.skeleton.octave_seats`,
`register.span_frame` (`SpanRoles`, `span_roles`, `fig_register_target`, `handover_bars`),
`planner.climax_placement`, `planner.plan_invariants`, `axis_draw` (`axis_hull.blend_vectors`,
`axis_resolve`, `axis_streams`), `common.constants_planner_axes`
(`SEED_AXIS_REGISTER_SALT = 617`, `HULL_BLEND_K`, `HULL_MIN_POPULATION`),
`checker.piece_checker_crossing` (the body-scoped pair selector), `Scoring.voice_bodies()`,
`Scoring.voice_capabilities()`, `theory.metre.bar_length`, `theory.grid_harmony.slot_at`.

**Build order** (design §9 + §9.1.2 resequencing):

| stage | section | may begin |
|---|---|---|
| S0 mining + owed ears | §3 | on design approval |
| S1 frame + script + ledger, dark | §4 | after S0 files (its numbers feed the draw) |
| S2 prelude reads the script | §5 | after S1's wiring gate |
| S5 the close (resequenced) | §6 | after S2 lands |
| S3 the episode path | §7 | after S5 lands AND the formal-joint definition lands (post-M4, design §4.2) |
| S4 / S6 / S7 / S8 | §8 | each individually re-approved; contract-only here |

---

## 1 · Scope

### 1.1 In scope

S0–S3+S5 transcription contracts; the campaign-governance mechanics (§2); the S0 instrument
protocol (§3); the artefact grammar (§9); the module manifest with SLOC budgets (§10); the
supersession edit (§11).

### 1.2 Out of scope, deliberately (each named per D014)

1. S4/S6/S7/S8 transcription detail — expanded at each stage's re-approval (header).
2. The formal-joint definition — post-M4, pre-S3, its own paper design (design §4.2).
3. Everything `register_authority.md` §6 dispositions as follow-up (canon exemption is IN
   scope: §4.7; the exemption is one frame row, not a campaign).
4. N-voice / ensemble migration (design §6.8/§6.9) — door-keeping shapes only (§4).
5. Registration/stops, echo event, carriers campaign (design §12 opportunities).

---

## 2 · Campaign governance mechanics (design §9.1, made executable)

Binding on every stage session. Violations are stage-gate failures.

1. **Worktree**: `wt.cmd register-s<K>` per stage; branch lifetime ≤ its build+gate session
   pair; S(k+1)'s worktree cut only after S(k)'s ff lands (git_sop.md governs mechanics). A
   stage outgrowing two sessions is split S1-style (land dark, flip the reader in a short
   follow-up worktree). A stage failing its gate is discarded the SAME session — worktree
   pruned, this file's stage section updated with the gate's verdict — never parked.
2. **Wiring gate**: `tests/register_wiring_test.py` (one `check_` per stage object, S1 §4.8)
   fails while a stage's named object has zero non-test callers. A stage does not land red.
3. **Moratorium**: a register/seam fault on an unmigrated path is FILED
   (`workflow/findings/`, tagged `blocked_by: []`, prose names the owning stage) — never
   patched into a module on the design §5 deletion table.
4. **Trailing deletions**: a stage's §5 deletions land as a separate commit at the NEXT
   stage's opening, after this stage's operator-ear verdict. Interim: dead-wire the mechanism
   behind `assert False, "<name> retired by register_authority S<K>; resurrection is a bug"`
   at its call site (tombstone), leaving the module in place.
5. **Baseline**: before each stage lands, render the standard battery (prelude Bb seeds 1–24;
   invention C seeds 1–8; duetto seed 1) to `d:\downloads\serenda\baseline-S<K>\` (flac+mid,
   the audition condition). Reference listening only — never acceptance comparison (E008).
   A seed that refuses or carries error-class faults is captured via the diagnostic compose
   path (E010's `--out` carve-out, D015 — the publisher's `assert_audition_clean` would
   rightly throw) or recorded as REFUSED in the baseline manifest; the publisher path is used
   only for error-clean seeds.
6. **Expected-fault table**: `data/register/expected_faults.yaml` (grammar §9.3) lists, per
   stage, the fault classes still expected and their owning stage. Each stage session updates
   it; the audition gate consults it under the operator's E010 ruling (obtain at S1). The
   gate change itself is real code: a `checker.audition_gate` amendment with a §10 manifest
   row and an E007 reject fixture (a fault class NOT in the table must still refuse), and the
   recorded operator ruling is written into laws.md E010 in the same commit (doc-drift rule).
7. **Dark-code expiry**: if S2 has not landed within 6 mainline sessions of S1, S1 is
   reverted or the campaign re-approved (design §9.1.3).
8. **Ear budget**: full operator evenings at S3, S5, S6; S2/S4/S8 ride normal audition nights
   (spot-check + the batch-distinctness ranking, §5.4 and §7.5). Confirm with the operator
   at S1.
9. **Regime fence (design §9.1.6 + §12 risk 8 — binding S2 onward)**: every script↔legacy
   seam is ADVISORY in the ledger (report-only, never plan-gating; the legacy side imported
   as a realized-tail boundary constant via the seam-state unification, §7.2); a surviving
   legacy repair may NOT move notes belonging or adjacent to a script-governed span (a
   one-line guard per repair, deleted with it); `_search_anchor_grid`'s objective is frozen
   to entry-local faults for the S3–S4 interim; each stage session enumerates the
   cross-regime boundaries its stage creates, into the stage section here. The trace's
   regime tag (§4.6) is the observable.
10. **Ladder telemetry**: every ladder rung firing and every plan-time refusal is reviewed
   as one number at EVERY stage gate S2–S6 (design §11.7's bounded-rate prediction), not
   only at S3.

---

## 3 · S0 — the mining run (M1–M5) and the owed ears

### 3.1 Protocol (design §8 governance — binding)

- Tool: `tools/mine_register_frame.py` (CLI; A010). May import `analysis.io.*`; nothing in
  `src/` imports it. Instrument functions live in the tool's siblings
  `tools/mine_register_m1.py` … `_m5.py` (top-of-file `# lawcheck: M008 analysis tool`).
- **Pre-registration**: before running, append to `planner_authority_measurements.md` a §11
  header per instrument: population, unit, cell, test-matched-to-cell. The adversarial pass
  (three independent reviewers over instruments AND tables) gates FILING; the measured-once
  freeze starts at filing, never at first output.
- Population: per-slice, preferred movements, canonical.db for every instrument here —
  design §8 M1 VERIFIED that the mined `features.json` carries no opening-register column
  (its §6.6 predates that verification and stands uncorrected; do not follow it), and M2–M5
  need note/tHarmony surfaces `data/mined` does not hold. Voice = upper/lower by median
  pitch, never `tActuator.ordinal`. Slices: prelude, invention, dance families as the
  analyse pipeline already cuts them; the under-floor invention slice (15 < 16) needs the
  named operator decision (design §8) BEFORE S1 — its "explicit floor exception" outcome is
  representable in the artefact (§9.1 `floor_exception`).
- Output: tables filed in `planner_authority_measurements.md` §11 — including the
  between/within-slice variance decomposition (design §8) — + the per-movement vector
  artefact `data/mined/<slice>/register_frame.yaml` (§9.1). Vectors carry the corpus stamp
  and voice-ROLE keys.

### 3.2 The instruments (columns are the contract; rationale = design §8)

| id | measures | mandatory columns / rules |
|---|---|---|
| M1 | homes, shape, apex, opening, sectional shift, gap | per voice: home centre + within-movement sd; shape-class tag (first-attain fraction, attain-bar count, last-attain fraction → `early_corridor` / `mid_crest` / `late_singleton` / `flat`); apex height above own centre conditioned on log(bar count); mined twice — whole movement AND body-only (close window from measurements §2 excluded; the delta = the gather crest); singleton-ness = bar-diameter of the within-1-st-of-max set; opening seat over the first 2 bars relative to centre (FRESH mine — no `features.json` input); half-split home delta (`home_shift` gate); per-bar inter-voice gap quantiles |
| M2 | entry displacement | breath = IOI gap ≥ threshold (NEVER release_tick-derived); entry detector hand-audited on a ~30-entry gold sample with a pre-committed precision floor before the split is read; stratified by cadence proximity (tHarmony) |
| M3 | bass-function line | lowest-voice chord member (root/third/fifth) by context (sequence-interior vs arrival); label from UPPER-voice pcs + run context (the bass never testifies for itself); mandatory withheld/tied-rate column split by context; hand-validated on known 6-3 chains first |
| M4 | seam-by-type | all FIVE events incl. sequence-walk (walk-opening displacement, intra-hand vs at-swap — the ±12 lift's replacement distribution); classifier uses register-FREE observables only; UNCLASSIFIED bin rate + dumped examples (> a few % blocks the S1 event-enum freeze); shuffle-null over type labels; ~50-boundary gold sample; consecutive-delta transition stats within voice; cross-voice simultaneous-delta correlation; per-inter-event-stretch signed slope + reset size (declination) |
| M5 | gather | window per movement from the mined close boundary (never fixed 2–6); BOTH columns — the design's per-voice slope AND the hinge event size (the design's gather-as-destination note licenses preferring the hinge; report both, interpret per that note); per-voice final-bar register relative to home (the S5 admission target distribution); walk shape conditioned on gap size |

### 3.3 Owed ears + baseline zero

Same session, no engine change: audition batch of the CURRENT baseline (the weave, #0331,
#0333 P1+P2 — Bob-approved only, design §10) **plus the S6 revoicing ear-probe** (one
passage hand-revoiced per design §4.3's bass-function vocabulary, auditioned informally —
design §9.1.11; its verdict is the S6 contract's entry gate, §8). Capture `baseline-S0\`
per §2.5. The operator's verdicts become the S2 predictions.

---

## 4 · S1 — frame, script, ledger: built dark

Everything below is planner-side except §4.5's read accessor and §4.6's trace emit. A005: all
draws in the planner; renderers deterministic. No renderer reads any of it at S1 (dark);
`validate_register_plan` runs report-only. L020 keyword-only throughout; L022 frozen; M008
budgets in §10.

### 4.1 Domain types — `src/common/domain_register.py`

```python
REGISTER_EVENT_KINDS = ("continuation", "entry", "sequence_walk", "exchange", "gather")
REGISTER_SHAPE_CLASSES = ("early_corridor", "mid_crest", "late_singleton", "flat")

@dataclass(frozen=True)
class HomeBand:
    centre: float        # sounding-centre space (the mined 54.0/71.5 space); rounded
    half_width: int      # half-to-nearest st only at window construction, never at draw

@dataclass(frozen=True)
class ApexSpan:
    bar_lo: int
    bar_hi: int
    midi_by_voice: Mapping[int, int]

@dataclass(frozen=True)
class GatherSpec:
    bars_from_end: int
    target_by_voice: Mapping[int, int]

@dataclass(frozen=True)
class HomeShift:
    joint_bar: int
    delta_by_voice: Mapping[int, int]

@dataclass(frozen=True)
class RegisterFrame:
    home: Mapping[int, HomeBand]                 # voice -> band
    shape: Mapping[int, str]                     # voice -> shape class
    apex: ApexSpan
    opening: Mapping[int, int]                   # voice -> disposition st vs home
    gather: GatherSpec
    home_shift: HomeShift | None                 # None unless M1 attests bimodality

@dataclass(frozen=True)
class RegisterEvent:
    kind: str                                    # in REGISTER_EVENT_KINDS
    onset: Fraction                              # event onset, absolute
    carriage: Mapping[int, tuple[str, str]]      # voice -> (material_before, material_after)
                                                 # — exchange = the permutation MAPPING (the
                                                 # ledger's exchange row references it; never
                                                 # a swap flag); non-exchange kinds have
                                                 # before == after

@dataclass(frozen=True)
class BarWindow:
    target: int          # SEAT space (root-anchor), converted from the home per §4.4
    lo: int
    hi: int              # SOUNDING-SURFACE space: reserves CHROMATIC_RAISE_SEMITONES (+1)
                         # on raised-pc slots and ORNAMENT_HEADROOM_ST (+2) on
                         # ornament-bearing slots (design §12 risk 5) — both promoted to
                         # common/constants_figuration.py (L002 cross-module homes; today
                         # the raise is spun_parallel-private and the ornament reserve has
                         # no named home)

@dataclass(frozen=True)
class RegisterScript:
    bars: Mapping[int, tuple[BarWindow | None, ...]]  # voice -> per-bar, 1-based, whole
                                                 # piece; None = TACET, never forward-filled
    events: tuple[RegisterEvent, ...]
    def window(self, *, voice: int, bar: int,
               onset: Fraction | None = None) -> BarWindow | None: ...
                                                 # onset REQUIRED at an event bar (asserts);
                                                 # event bars are keyed to the event's side
```

Asserts at construction: every voice covers `1..total_bars`; a `home_shift` joint bar is a
span boundary; windows ⊂ the voice's `VoiceCapability` compass; no `None`-adjacent
continuation event (re-entry after tacet must be an `entry`).

`SeamRow` — `src/common/domain_register_ledger.py`:

```python
@dataclass(frozen=True)
class SeamRow:
    kind: str            # open set; S1 ships: reach | order | compass | clearance |
                         #   apex_supremacy (the design §4.1 row name)
    boundary: Fraction   # anchored at the EVENT onset, not the barline
    seam_type: str       # in REGISTER_EVENT_KINDS
    voice: int | None    # reach/compass: the voice; order/clearance: None
    pair: tuple[int, int] | None   # order/clearance rows only; shared-body pairs only
    proof: str           # "geometry" | "solver"
    exit_mode: str       # "pinned" | "hull"
    bound: int           # reach: per-type bound (entry = max_leap; continuation = mined
                         # M4 p99, read from the artefact, never a constant); others: st
```

Row POLICY per pair class from `Scoring.voice_bodies()` (design §4.2): distinct-body pairs
get NO order row. Canon: §4.7.

### 4.2 The frame draw — `src/planner/register_frame_draw.py`

```python
def draw_frame(*, scoring: Scoring, slice_name: str, total_bars: int,
               seed: int) -> RegisterFrame
```

- Streams: one per field × voice, six FRESH DISTINCT PRIMES registered in
  `common/constants_planner_axes.py` and appended to `AXIS_SALTS`:
  `SEED_REG_HOME_SALT = 659`, `_SHAPE_SALT = 661`, `_APEX_SALT = 673`,
  `_OPENING_SALT = 677`, `_GATHER_SALT = 683`, `_SHIFT_SALT = 691`; voice offset ×2 (so
  derived values stay between the primes). NOT base+k arithmetic off
  `SEED_AXIS_REGISTER_SALT` — +1..+6 collides with live streams (619 = CLOSE_LENGTH,
  631 = HULL, 641/643 = QUALITY_*; `axis_rng` is `random.Random(seed + salt)`, so an equal
  salt is an IDENTICAL stream). Extend the `AXIS_SALTS` distinctness test to cover
  salt + voice×2 over voices 0..3. Truncated draws are inverse-CDF over the artefact's
  quantiles — NEVER rejection sampling.
- Hull: the frame REUSES the piece's existing axis-blend source rows AND weights (one piece
  = one hull point — design §12 risk 4). `blend_vectors` today returns only
  `(vector, rows)` — the simplex weights are a local variable — so **S1 extends
  `blend_vectors`/`resolve_blend` to also return the weights** (signature change,
  E002-documented; all existing callers ignore the new element). Where S0's dispersion
  report shows contraction, the axis is `draw: quantile` (operator ruling at S1).
- Every home draw is truncated into `Scoring.voice_planning_band()[voice]`; assert
  `home ± half_width ⊂ band` naming the voice, instrument, band.
- Apex per shape class: `late_singleton` draws (bar_range from M1 position quantiles ∩
  climax_placement where it fires, heights from M1); corridor classes: apex = the corridor
  ceiling, `bar_lo, bar_hi = 1, total_bars`.
- Rung 0 (design §4.2): `assert frame_feasible(...)` — apex attainable within the form,
  clearance satisfiable; failure = conditioned redraw (bounded, then throw naming the field).

### 4.3 The event classifier — `src/planner/register_events.py`

Pure plan-side function; E001 paper design in the S1 session appends its derivation table to
this file BEFORE code:

```python
def classify_events(*, figurations: Sequence[FigurationSpec],
                    entries: Sequence[EntrySpec], episodes: Sequence[EpisodeSpec],
                    grid: HarmonicGrid, scoring: Scoring,
                    total_bars: int, bar_length: Fraction) -> tuple[RegisterEvent, ...]
```

Fixed derivations (design §4.2): carriage from `lead_voice`/`treatment`/`exchange_at`/
`SpanRoles`; dominant-prep swap from the GRID's prep stamps (never
`harmonic_progression`); a `span_frame.handover_bars` carrier swap = `entry`, never
`exchange`; gather = the close's lead-in (S5). No new spec fields.

### 4.4 The DP — `src/planner/register_script_solve.py`

```python
def solve_register_script(*, frame: RegisterFrame, events: tuple[RegisterEvent, ...],
                          figurations: Sequence[FigurationSpec],
                          entries: Sequence[EntrySpec], episodes: Sequence[EpisodeSpec],
                          grid: HarmonicGrid, scoring: Scoring, total_bars: int,
                          bar_length: Fraction) -> RegisterScript
```

- Input is the FULL span chain (the quadruple `classify_events` receives): the imitative
  model passes `figurations=[]` and its chain is entries + episodes + cadence bars — a
  `FigurationSpec`-only solver cannot script an invention. Each span kind yields candidates
  from `octave_seats` over its own material's reach (figuration: `spec.spun_cell` via
  `cell_reach`; entry: the pair's pitch-level span; episode: the skeleton's).
- **Space conversion, stated once:** frame homes are SOUNDING-CENTRE space; candidates are
  SEAT space. Per span, the home is converted to seat space through the existing
  seat-window/cell-reach machinery (`fig_seat_window` for figuration spans; the analogous
  material-reach budget for entry/episode spans) BEFORE costing and window construction —
  the DP never compares across spaces. `BarWindow.target` is seat space; `lo/hi` are
  sounding-surface space (§4.1).
- State = per-span placement VECTOR (one seat per sounding voice); 2-voice disjoint case
  factorises to threads.
- Costs: **co-equal unit costs in semitones** — node `|seat − home_seat|` (+ event-target
  term at event spans), edge = seam displacement. No weights. Switching to M4-quantile costs
  is a recorded option; any numeric ratio needs an operator ruling (D016).
- Tie-break, total: nearer home → lower seat → earlier candidate.
- Deterministic, integer, RNG-free (A005).
- Tests (S1, named): `check_dp_matches_bruteforce` (randomized ≤6 spans × ≤4 candidates,
  exchange joins + tacet gaps; equal cost AND identical chain), `check_tie_break_is_total`
  (a genuine tie fixture), `check_rosalia_does_not_lock` (seed-23 shape).

### 4.4b The co-selection ladder — `src/planner/register_ladder.py`

```python
def apply_ladder(*, frame: RegisterFrame, events: tuple[RegisterEvent, ...],
                 figurations: ..., entries: ..., episodes: ..., grid: HarmonicGrid,
                 scoring: Scoring, total_bars: int, bar_length: Fraction,
                 violations: tuple[str, ...]) -> RegisterScript
```

Runs when `validate_register_plan` reports violations; built at S1 (dark), live from S2.
Rungs, in order (design §4.2 — semantics binding):

| rung | move |
|---|---|
| 0 | frame feasibility redraw (§4.2 `frame_feasible` — runs BEFORE material draws) |
| 1 | re-place the span (remove the violating candidate) |
| 2 | insert a breath → the seam becomes an `entry` event |
| 3 | re-schedule or drop the exchange (it was not at a joint) |
| 4 | shorten / re-step the sequence-walk |
| 5 | reject the cell (figuration draw) — or, on committed-subject paths (the DCP library is
      a deterministic seed/stem-keyed draw with NO retry), a **named L030 plan-time refusal**:
      `assert False, "register plan infeasible at <seam>: subject <stem> admits no placement
      (rungs 0-4 exhausted); L030 — the seed refuses, the pool is never walked"` |

Every rung is a change to the DP's INPUT followed by a **full re-solve of the chain** — the
ladder never edits a placement chain in place. Each firing is trace-logged (rung id + seam,
§4.6) and the per-stage rate is reviewed at every gate (§2.10). Tests: a fixture per rung
transition (a violation that rung k resolves and rung k−1 cannot), the DCP refusal fixture,
and `check_ladder_never_edits_in_place` (the re-solve is observable: the returned script is
solved from the mutated input, not patched).

### 4.5 The ledger + validator — `src/planner/register_ledger_build.py`,
`src/planner/plan_invariants_register.py`

```python
def build_seam_ledger(*, script: RegisterScript, events: ..., scoring: Scoring,
                      m4_bounds: Mapping[str, int]) -> tuple[SeamRow, ...]
def validate_register_plan(*, ledger: tuple[SeamRow, ...], script: RegisterScript,
                           frame: RegisterFrame, scoring: Scoring,
                           report_only: bool) -> tuple[str, ...]   # violations
```

Checks per row kind: reach (|planned exit − entry| ≤ row.bound, per exit_mode), order
(shared-body adjacent pairs at the boundary vertical; an exchange row proves against the
event's `carriage` permutation mapping), compass (sounding-surface windows ⊂ capability),
clearance (`FIGURATION_SUPPORT_CLEARANCE` between concurrent home windows),
apex_supremacy (design §4.1: **late_singleton class** — every span outside `apex.bar_lo..hi`
keeps its seat-window CUSHIONED budget (`fig_seat_window`, never raw `cell_reach`) below
`apex.midi_by_voice`, and an attainment event is scheduled inside the range;
**corridor classes** — the invariant inverts to the ceiling-corridor: any span whose
cushioned budget exceeds the ceiling must coincide with a scheduled attainment event).
Report-only at S1; rows promote to throwing per stage as coverage goes live (§2; S7 is then
a formality). **Reject fixtures shipped at S1** (`tests/register_ledger_test.py`): an
unreachable continuation seam; an exchange with no joint; a non-apex span topping a
late_singleton apex; a corridor-class span exceeding the ceiling outside an attainment
event; an unattainable apex; a clearance-breaching frame; a forward-filled tacet; a
raised-pc slot seated at the compass ceiling with no raise reservation (design §12 risk 5).

### 4.6 Trace + telemetry — `src/planner/register_trace.py` + one driver hook

- Plan table into the `.trace` (tree mode and flat): per bar per voice
  `planned(target, lo, hi) | TACET`, event kinds, regime tag (`script` | `legacy`).
- REALIZED columns stamped after the `all_notes.sort` in `driver.py` (the driver hook,
  `driver.py:290`): median sounding MIDI per bar per voice + delta. Diagnostics only — never
  a seat input (design §12 risk 1).
- One cheap assert in `output/ornament_realise.py`: a realized ornament auxiliary stays
  within the carrying actuator's compass ceiling (design §12 risk 5's sounding-surface half).
- Ladder/refusal log lines: rung id + seam. Bars print in engraved numbering if
  `brief.engrave_metre` is ever set (design §12 risk 7).

### 4.7 Canon — degenerate frame row

`canon` pieces: frame = the canon band (`src/canon/canon_band.py` values) for both voices,
no events, script = band verbatim, ledger emits zero rows, `validate_register_plan` returns
OK-by-exemption (a named verdict, not an absent path).

### 4.8 S1 gate

- Wiring test green: `draw_frame`, `classify_events`, `solve_register_script`,
  `build_seam_ledger`, `validate_register_plan`, `RegisterScript.window` each have ≥1
  production caller (the driver plan path calls them dark and traces).
- Dark-by-construction, verified on the construction side (E008 forbids any output diff,
  even once): an import/grep check that no renderer module reaches the script (the wiring
  test's inverse — the ONLY production readers at S1 are the driver's dark plan path and the
  tracer), all six salts are fresh registry entries (no existing stream is consumed), and
  the predicted output delta is exactly the new .trace table.
- The trace table is predictable on paper from the plan (operator/Chaz read).
- Distribution check: over seeds 1–24, drawn frame parameters span the mined quantiles
  (planner_authority §7 distribution test; no clustering).

---

## 5 · S2 — the prelude path reads the script

### 5.1 Rewiring (exact consumers)

| site | change |
|---|---|
| `realizer/spun_seat.py::_bar_bases` (reads `fig_register_target`) | reads `script.window(voice=roles.fig_voice, bar=...)` — target exact, window bounds the seat |
| `register/span_frame.py::fig_register_target` | reimplemented as a thin adapter over `RegisterScript.window`; direct-tuple sibling reads (`melody_skeleton.py:137-138`, `spun_dialogue.py:76`) migrate to it; `melody_skeleton`'s silent constant fallback becomes the accessor's assert |
| bass voice | windows PRODUCED at last (today `bass_targets` is never written); `melody_skeleton.build_frame` reads them |
| `realizer/spun_dialogue.py` `approach_midi` | reads the next entry's script target |
| `planner/figure_register_trajectory.py` | retired from the plan path (kept dead-wired per §2.4 until S5's opening — S5 is S2's next stage in the resequenced order); its four behaviours become the §5.2 predictions |
| the spun second-voice families (`spun_support`/`spun_peer`/`spun_parallel`/`spun_suspension`) + the weave envelope | candidate pitches drawn WITHIN the script window for their voice (design §4.4 bullet 4 — the mechanism that makes L004/L003 impossible where windows are disjoint); interior ranking untouched |

### 5.2 Predictions (verified at the gate, per case)

leash ≡ stationary frame + continuation costs; `_DEVELOP_HOME_LIFT` ≡ sequence-walk event
entry (M4-drawn); swap suppression ≡ entry event in the incoming voice's neighbourhood;
#0331 joint cost ≡ the DP at one boundary. Plus: per-bar sounding centres of unchanged spans
preserved; per-voice |seat − home| sd within 3.4–3.9; seed-23 no `literal_repeat`; **the
#0207 pre-cadence chromatic gather still fires and its summit is admitted** by the gather
event on seeds that deploy one (design §10 — the one ear-approved carrier drive whose bars
this stage rewires).

### 5.3 Deletions (trailing, §2.4; gates in the design §5 table)

At S5's opening commit — **S2-consumer deletions only**: `_seam_shift`/`_seat_shadow`
(gate: within-bar contour-envelope proof + Bb/22 b22 fixture), `_bar_opens_on_root` (gate:
per-bar opening-reach check), the trajectory special cases, and `span_frame`/
`melody_skeleton`'s READS of `FIGURATION_*_TARGET_MIDI`/`GAIT_MELODY_TARGET_MIDI`. The
CONSTANTS themselves survive until their LAST consumer migrates (design §5 "S2-S4 as each
consumer moves"): `SUBJECT_MIDI_FLOOR` + the exordium YAML re-read delete with S4 (the
exordium's stage, §9.1.6); `GAIT_MELODY_TARGET_MIDI` + `FIGURATION_LOWER_TARGET_MIDI`
delete with S8 (gait/periodic/arioso still read them — deleting earlier is an ImportError
on live paths). S2's deletion commit also edits the docs still stating the trajectory as
current (`vm_implementation.md` seat rows, `vm_migration.md` trajectory rows) — doc-drift
rule.

### 5.4 Gate

Checker: error table not worse per `expected_faults.yaml`. Bob. Operator spot-check riding a
normal audition night + **batch ranking**: 4 seeds ranked for distinctness. **Finals
included** in the listening set (the S2→S5 window rides `reseat_cadence_seams`
out-of-distribution — design §9.1.2). Baseline `baseline-S2\` captured first. Cross-regime
boundaries this stage creates enumerated per §2.9 (prelude body = script; its final cadence
= legacy until S5).

---

## 6 · S5 — the close (resequenced after S2)

1. **Handover**: wire the existing `src/close/close_context.py` (built, tested, uncalled —
   read its test file for the API, then wire; any API change is E002-documented here first).
   Input: realized tail per voice + `frame.gather`.
2. **Gather walk**: the lead-in bars walk each voice from tail register to
   `gather.target` — owned by the close engine, event kind `gather`, ledger rows proven.
3. **Retrieved-final admission**: `draw_retrieved_final` today is `(*, mode, metre,
   subdivision, variant)` called at PLAN time (`cadence_planner.py:131`) — before any tail
   exists. S5 moves the draw into the close-engine wiring (re-run from the handover,
   replacing that call; the SAME variant walk, so the seed→final map is preserved) with new
   keyword-only parameters `tail_midi: Mapping[int, int]`, `gather: GatherSpec`,
   `reach_bound: Mapping[int, int]`; variants whose seat breaches the final seam's reach row
   are filtered at the draw (`cell_seats_spans` pattern). Empty candidate set = L030 refusal
   naming the seam. **E007 fixture** (`tests/close_admission_test.py`): a tail + gather
   under which every variant breaches — asserts the refusal fires and names the seam.
4. **Delete** `driver_cadence_reseat.py` (trailing, at S3's opening).
5. Gate: full operator evening — finals across genres, incl. ≥1 periodic seed
   (gait-vs-gather distance read from the trace); duetto seed 1 bar-44 class must be dead.

---

## 7 · S3 — the episode path

Prerequisite: the formal-joint definition landed (post-M4 paper design, appended here).

1. Episode register planned per-span from the script — `episode_planner_register.py` /
   `episode_planner_octaves.py` stop sampling one band at `gap_start`;
   `EpisodeSpec.opening_octave` is derived from the script placement.
2. `render_grids_register.seat_voice` reads the script window; `_pl_range_and_octave`'s
   silent re-anchor becomes a ledger-visible placement.
3. Ledger rows for every rep seam and boundary; episode-terminal seams get their
   `exit_mode` decided here (pinned exit vs hull — the stage's first analysis item);
   **pedal spans get the concurrent-window clearance row** or the pedal line routes through
   the crossing veto (design §6.5) — one of the two, decided before code.
4. **Seam-state unification** (design §4.4): `SpunCarry` and `ctx.prev_seam` unify into one
   realized-tail contract (the SpunCarry shape — per-voice tails), threaded through every
   boundary; consumers are exact-pitch concerns only. This is also §2.9's legacy-boundary
   import mechanism. **Compass door**: the episode seat/solve/check layers converge on
   `VoiceCapability` here (the design §4.4 unification — `voice_compass()` survives only
   where a body fact is genuinely meant).
5. Delete `render_rep_reseat.py` (trailing, at S4's opening).
6. Acceptance: `compose --genre duetto --seed 1 --subject prize_C_314_168` → zero
   `physical_leap`/`voice_crossing` errors OR plan-time refusal naming the seam. Plus
   (design §6.5): **duetto seeds 1–5 re-measured**, every survivor classified by owner
   (plan-time ledger rejection / render-time L030 content throw / residual checker error),
   and the content-class developability finding FILED (blocked_by `[]`, prose names S6's
   post-gate design slot). Gate: full operator evening (invention + duetto + one
   distinct-body consort render, `--consort violin_cello`, same seeds) + the
   batch-distinctness ranking (§2.8); ladder-rate number reported; cross-regime boundaries
   enumerated per §2.9 (episodes = script; entries = legacy until S4).

---

## 8 · S4 / S6 / S7 / S8 — contracts

- **S4 entries-as-events**: pre-code analysis of what `_search_anchor_grid` buys beyond
  register (CS anchor, stretto delay, GRAIL device coupling — design §9 S4); entry event
  gains the device-coupled variant; exordium migrates here (§9.1.6); delete entry reseat +
  render-ahead search (trailing) **+ `SUBJECT_MIDI_FLOOR` and the exordium YAML re-read**
  (their last consumers migrate here); the deletion commit also edits
  `docs/Tier4_Specs/entry_planner.md`'s realisation-gate section (doc-drift). One canon
  compose in the gate.
- **S6 obligations**: bass-function line (per-slot `HarmonicSlot` field), arrival pins wire
  `plan_root_pins`, solver obligation term, `solver_pair._pick`'s relaxable boundary veto
  becomes a ledger-visible decision (design §4.6), delete `complete_understated_slots`,
  unify the D013 dialect. Full evening; the S0 revoicing ear-probe's verdict gates entry
  (design §9.1.11 names the amputation fallback).
- **S7 law + promotion**: remaining ledger rows throw; D-series law filed; postconditions
  throw; one canon compose.
- **S8 periodic + continuo**: gait reads the frame; `arioso_voicing`'s
  `_ARIOSO_BASS_TARGET_MIDI` (read by `surface_continuo`/`surface_accompany`) + the
  hard-coded voice indices absorbed; `GAIT_MELODY_TARGET_MIDI` +
  `FIGURATION_LOWER_TARGET_MIDI` deleted here (last consumers).

---

## 9 · Data grammars

### 9.1 `data/mined/<slice>/register_frame.yaml`

```yaml
corpus_stamp: <canonical.db stamp>
slice: <name>
population: <int>              # movements; >= HULL_MIN_POPULATION or the loader throws
floor_exception: <ruling ref>  # OPTIONAL: the design §8 operator ruling that licenses an
                               # under-floor slice; present => the loader accepts the
                               # population and stamps the ruling into the trace
apex_h_log_slope: <float>      # OLS slope of apex_h ~ ln(bars) over the mine population; S1
                               # de-trends the length-biased raw apex_h with it (S0 add,
                               # design §3.2 "conditioned on log(bar count)"). Corpus-wide.
movements:
  - id: <tMovement.ID>
    work: <catalogue name>     # "BWV 772" — human-readable; ids are corpus-generation-scoped
    bars: <int>
    voices:                    # keyed by ROLE, mined by median pitch
      upper: {home: <float>, home_sd: <float>, shape: <class>, apex_h: <float>,
              apex_frac: <float>, opening: <float>, gather: <float>, half_delta: <float>}
      lower: {...}
    gap_q: [<p10>, <p50>, <p90>]
seam_bounds:                   # M4, per event kind: the ledger's reach bounds. Corpus-wide
                               # (reach is physical). n = SAMPLE SIZE in voice-moves;
                               # trusted = n >= the min-seam floor: when false S1 must use a
                               # robust default, not the thin-tail p95/p99 (S0 add).
  continuation: {p50: <float>, p95: <float>, p99: <float>, n: <int>, trusted: <bool>}
  entry: {...}
  sequence_walk: {...}
  exchange: {...}
  gather: {...}
dispersion:                    # per frame field: blend-sd / corpus-sd (design §12 risk 3)
  home_upper: <float>
  ...
```

Loader (`src/planner/register_frame_load.py`) is absolutely defensive: unknown keys, missing
roles, population under floor, dispersion absent → throw naming the file and key.

### 9.2 Tables filed in `planner_authority_measurements.md` §11 (adversarial-passed).

### 9.3 `data/register/expected_faults.yaml`

```yaml
- stage: S2
  path: prelude
  authority: script            # script | legacy — the design §9.1.5 table's 4th dimension
  expected: []                 # fault kinds still expected on this path at this stage
- stage: S2
  path: imitative
  authority: legacy
  expected: [physical_leap]    # entry+cadence seams until S4/S5
  owner: S4
```

---

## 10 · Module manifest (`src/` modules ≤ 80 SLOC, functions ≤ 30 — M008, measured DIRECTLY
at the stage gate since lawcheck fails open on uncommitted files; the `tools/` instruments
are exempt-by-marker per §3.1; a `register_script_solve` / `register_script_costs` split is
pre-authorized if the DP measures over cap; technique names — M009)

| module | contents | tests |
|---|---|---|
| `src/common/domain_register.py` | frame/event/window/script types | `tests/register_frame_test.py` |
| `src/common/domain_register_ledger.py` | `SeamRow` | `tests/register_ledger_test.py` |
| `src/planner/register_frame_draw.py` | `draw_frame`, rung-0 feasibility | frame tests + reject fixtures |
| `src/planner/register_frame_load.py` | artefact loader | loader reject fixtures |
| `src/planner/register_events.py` | `classify_events` | `tests/register_events_test.py` |
| `src/planner/register_script_solve.py` | the DP | brute-force/tie/rosalia checks |
| `src/planner/register_ladder.py` | `apply_ladder`, rungs 0–5, L030 refusal | per-rung fixtures + DCP refusal + never-in-place check |
| `src/planner/register_ledger_build.py` | `build_seam_ledger` | ledger tests |
| `src/planner/plan_invariants_register.py` | `validate_register_plan` | the §4.5 reject fixtures |
| `src/planner/register_trace.py` | plan/realized trace table | trace shape check |
| `tools/mine_register_frame.py` + `_m1.._m5` | S0 instruments | gold-sample checks in-tool |
| `tests/register_wiring_test.py` | per-stage production-caller gates | itself |

Constants: the six `SEED_REG_*` salts in `common/constants_planner_axes.py` (§4.2, appended
to `AXIS_SALTS`), plus two L002 promotions to `common/constants_figuration.py`:
`CHROMATIC_RAISE_SEMITONES = 1` (today `spun_parallel`-private `_CHROMATIC_RAISE_SEMITONES`)
and `ORNAMENT_HEADROOM_ST = 2` (no named home today) — both are feasibility bounds
(D018-legal), read by `register_script_solve` window construction AND `ornament_realise`'s
assert. No other new constant: musical bounds come from the artefact (D018), clearance
reuses `FIGURATION_SUPPORT_CLEARANCE`.

---

## 11 · Supersession edit (same commit as this file)

`planner_authority_specs.md`, two edits in the same commit as this file:

1. §6.8: banner over the register rows — *"Register walk superseded 2026-08-27 by
   `register_authority_specs.md` (frame + events + script; a generative register walk is
   rejected, `planner_authority_rejected.md` §8). §7.9 item 3 retired with it. Density rows
   untouched."*
2. §10.2's artefact comment (the live tripwire): its "adding the two rows … IS the step that
   turns the register walk on" is replaced by — *"register rows stay undeclared PERMANENTLY:
   the register walk is superseded by `register_authority_specs.md`; the within-movement sd
   now exists (M1) and still must not declare these rows — `planner_authority_rejected.md`
   §8."*
