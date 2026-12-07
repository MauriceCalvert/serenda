# Spec: register_authority — frame · events · script · ledger · close

**Status:** APPROVED with the design — operator ruling 2026-08-27 ("design and spec
approved"; design @4f9dc2ba, this spec @2316cc6d). (Corrected 2026-09-15: this read "Nothing is built yet; S0 is unblocked". S0 @f7aad9fe, S1 @bf453a4b, S2 @70ff702f (§13.8) and S5 Phase 1 @ee4fd6a2 (§13.9) landed 2026-08-27. S5 Phase 2 was built and shelved (§13.11), and §13.12 landed @2574a34a. S3–S8 were re-scoped at §13.14. Corrected again 2026-09-22: that read "with no build outcome recorded", which this file's own §4.4 contradicts — **S3 is DONE (#0518, 2026-09-21)**, the planned-stamp-pitch carrier, and §4.4's asymmetric line/band seats landed with #0515 on 2026-09-22. S4, S6, S7 and S8 remain without a build outcome.) The build-order table below governs. Rationale lives in the design; this file states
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
`DramaturgicArc`), `register.seat_window`
(`cell_reach`, `fig_seat_window`), `register.skeleton.octave_seats`,
`register.span_frame` (`SpanRoles`, `span_roles`, `fig_register_target`, `handover_bars`),
`planner.climax_placement`, `planner.plan_invariants`, `axis_draw` (`axis_hull.blend_vectors`,
`axis_streams`; `axis_resolve` was deleted 2026-09-15), `common.constants_planner_axes`
(`SEED_AXIS_REGISTER_SALT = 617`, `HULL_BLEND_K`, `HULL_MIN_POPULATION`),
`checker.piece_checker_crossing` (the body-scoped pair selector), `Scoring.voice_bodies()`,
`Scoring.voice_capabilities()`, `theory.metre.bar_length`, `theory.grid_harmony.slot_at`.
*(Since the N-voice parts core's K5, `nvoice_parts.md` S10.6 items 52-60: `SpanRoles` / `span_roles` are
retired -- a span is read through its planned texture, `register.span_frame.texture_of` (runner, principal and
`SpanTexture.runner_above`, the side), or before the texture is planned through `FigurationSpec.lead_part` --
and the ledger's order pairs are `Formation.order_pairs()`, not `Scoring.voice_bodies()`. Since K9a the
checker's body-scoped pair selector is its pair input, `checker.pair_scope` (`formation_scope` at the final gate:
every same-body pair, oriented by `BodySpec.order`; S10.6 items 85-86).)*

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
   reverted or the campaign re-approved (design §9.1.3). (Met, noted 2026-09-15: S2 landed @70ff702f on 2026-08-27, the same day as S1 @bf453a4b.)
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

- Tool: `tools/research/mine_register_frame.py` (CLI; A010). May import `analysis.io.*`; nothing in
  `src/` imports it. Instrument functions live in the tool's siblings
  `tools/research/mine_register_m1.py` … `_m5.py` (top-of-file `# lawcheck: M008 analysis tool`).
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
    # companion geometry (KB3.8a.1), empty on every 2-row frame:
    pair_floors: Mapping[tuple[int, int], float] = {}   # R7(b) per within-body adjacent pair
    companion_floor: Mapping[int, float] = {}           # A2 per outer runner part
    member_band: Mapping[int, tuple[float, float]] = {} # part -> (lo, hi) MIDI about its home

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
                                                 # piece; None = TACET, never forward-filled;
                                                 # each bar's FIRST chord window (w=0)
    events: tuple[RegisterEvent, ...]
    later: Mapping[tuple[int, int, int], BarWindow] = {}  # (voice, bar, w>=1): a split bar's
                                                 # later windows (prelude_voices.md S1.0 C12)
    def window(self, *, voice: int, bar: int, bar_length: Fraction,
               onset: Fraction | None = None, w: int = 0) -> BarWindow | None: ...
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
    kind: str            # open set; ships: reach | order | compass | apex_supremacy (the
                         #   design §4.1 row name); S1's unread `clearance` row folded into
                         #   `order` at prelude_voices.md S1.0 C13
    boundary: Fraction   # anchored at the EVENT onset, not the barline
    seam_type: str       # in REGISTER_EVENT_KINDS
    voice: int | None    # reach/compass: the voice; order: None
    pair: tuple[int, int] | None   # order rows only, (upper, lower); line_line: Formation.order_pairs() only
    proof: str           # "geometry" | "solver"
    exit_mode: str       # "pinned" | "hull"
    bound: int           # reach: per-type bound (entry = the continuation bound; continuation =
                         # mined M4 p99, read from the artefact, never a constant); others: st
    pair_class: str | None = None  # order rows: principal_runner | companion_runner |
                                   #   companion_companion | line_line (S1.0 emits line_line, bound 8)
    bar: int | None = None         # order rows: the bar judged -- one row per (pair, bar, window)
    window: int = 0                # order rows: the chord window (0 = the bar's first)
    runner: int | None = None      # anchored rows (principal_runner, companion_runner): the unscripted runner
    anchor: int | None = None      # anchored rows: the runner's planned root or lane extreme
```

Row POLICY per pair class (design §4.2; `nvoice_parts.md` §5.1-§5.2, the parts core's K5): a `line_line`
order row only for an ORDER pair, `Formation.order_pairs()` (adjacent parts in a body's declared order, upper
first), so distinct-body pairs get NO line_line row. The `principal_runner` rows (and the A1 clearance hook)
stay on every spun span's runner/principal pair whatever its pair class, oriented by the planned texture's side
(`SpanTexture.runner_above`): their shared-body gate is M4's, the distinct-body ruled move (`nvoice_parts.md`
S10.6 items 52, 68; the home-window geometry it was once to wait for is T1's). *(KB3.8b's companion rows for a pair holding a bar's sounding SECONDARY went with KB3's dark code, WONTFIX 2026-10-06, deleted 2026-10-07: no span seats a secondary.)* Canon: §4.7.

### 4.2 The frame draw — `src/planner/register_frame_draw.py`

```python
def draw_frame(*, scoring: Scoring, slice_name: str, total_bars: int,
               seed: int) -> RegisterFrame
```

- Streams: one per field × voice, six FRESH DISTINCT PRIMES registered in
  `common/constants_planner_axes.py` and appended to `AXIS_SALTS`:
  `SEED_REG_HOME_SALT = 659`, `_SHAPE_SALT = 673`, `_APEX_SALT = 683`,
  `_OPENING_SALT = 691`, `_GATHER_SALT = 701`, `_SHIFT_SALT = 709` (as built, §12.0.6: the first
  bases 659/661/673/677/683/691 collided under the voice offset); voice offset ×2
  (`REG_VOICE_SALT_STRIDE`, so each base..base+6 window stays disjoint). NOT base+k arithmetic off
  `SEED_AXIS_REGISTER_SALT` — +1..+6 collides with live streams (619 = CLOSE_LENGTH,
  631 = HULL, 641/643 = QUALITY_*; `axis_rng` is `random.Random(seed + salt)`, so an equal
  salt is an IDENTICAL stream). Extend the `AXIS_SALTS` distinctness test to cover
  salt + voice×2 over voices 0..3. Truncated draws are inverse-CDF over the artefact's
  quantiles — NEVER rejection sampling.
- Hull: the frame REUSES the piece's existing axis-blend source rows AND weights (one piece
  = one hull point — design §12 risk 4). `blend_vectors` today returns only
  `(vector, rows)` — the simplex weights are a local variable — so **S1 extends
  `blend_vectors`/`resolve_blend` to also return the weights** (signature change,
  E002-documented; all existing callers ignore the new element; `resolve_blend` itself was deleted
  2026-09-15, §12.0.1). Where S0's dispersion
  report shows contraction, the axis is `draw: quantile` (operator ruling at S1).
- Every home draw is truncated into the part's OWN instrument planning band
  (`instrument.planning_low()..planning_high()`, never the shared-body union; §12.2 B.3), via
  `register_home_admission.draw_home_centre`; `home ± half_width` lies inside that band.
- Apex per shape class: `late_singleton` draws (bar_range from M1 position quantiles ∩
  climax_placement where it fires, heights from M1); corridor classes: apex = the corridor
  ceiling, `bar_lo, bar_hi = 1, total_bars`.
- Rung 0 (design §4.2): `_feasibility_violations(...)` inside `draw_frame`'s redraw loop — apex
  attainable within the form, clearance satisfiable; failure = conditioned redraw on a sub-seed
  (`_FRAME_REDRAW_LIMIT = 8` attempts), then throw naming the violations.
- By PART (as built since the parts core's K7, `nvoice_parts.md` §3.1 and S10.6 items 69-72): the draw
  loops the scoring formation's parts, each on the artefact ROW its home names (`home: {kind: artefact_row,
  row}`, §9.1), the stream offset its part index (the rank index it replaced, so the draw is unchanged); the
  apex span and the quantile-drawn `apex_h`/`opening` go to the part on the artefact's first row; the rung-0
  home clearance binds each `Formation.order_pairs()` pair, never two players. A scoring with no formation, a
  home of another kind, a row the artefact lacks, or a formation whose rows do not match the artefact's one to
  one is refused by name. A 3-row artefact (preludes_3v) is drawn like any other since KB3.5: its middle row is
  the middle part's own `artefact_row` home (the S2 `RegisterFrame.inner` meant for it, always empty, was
  deleted at K8, S10.6 items 77, 81), and its companion geometry is projected onto the frame
  (`register_companion_floors.companion_geometry`). No shipped genre binds a 3-row slice
  (`data/genres/prelude.yaml` `register_slice:`).

### 4.3 The event classifier — `src/planner/register_events.py`

Pure plan-side function; E001 paper design in the S1 session appends its derivation table to
this file BEFORE code:

```python
def classify_events(*, figurations: Sequence[FigurationSpec],
                    entries: Sequence[EntrySpec], episodes: Sequence[EpisodeSpec],
                    grid: HarmonicGrid,
                    total_bars: int, bar_length: Fraction) -> tuple[RegisterEvent, ...]
```

*(As built (K10, `nvoice_parts.md` S10.6 item 122): `scoring` left the signature at the N-voice parts core's
K10. It was read only to name an episode's follower as the voice left over beside the lead; the follower is now
planned once, `EpisodeSpec.follower_voice`, and the classifier reads that field.)*

Fixed derivations (design §4.2): carriage from `lead_voice`/`follower_voice`/`treatment`/`exchange_at`, a figuration
span's planned runner (`span_frame.texture_of`; `SpanRoles` until the parts core's K5), and (A7,
prelude_voices.md S1.4 B2) from the adjacent spans' planned-texture seats
(`FigurationSpec.texture`, stamped by `planner.texture_plan`); dominant-prep swap from the GRID's
prep stamps (never `harmonic_progression`); a `span_frame.handover_bars` carrier swap = `entry`,
never `exchange`; a voice back from a tacet = `entry` (A7, `tacet_reentries`); gather = the close's
lead-in (S5). No new spec fields of its own (`EpisodeSpec.follower_voice` is the episode planner's, K10).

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
  SEAT space. Per span, the home is converted to seat space BEFORE costing and window
  construction — the DP never compares across spaces. `BarWindow.target` is seat space; `lo/hi`
  are sounding-surface space (§4.1).
- **CORRECTED 2026-09-21 (#0514): an ENTRY span converts through its LINE, not through a
  reach budget.** The sentence above used to say "the analogous material-reach budget for
  entry/episode spans". There is no analogue: `fig_seat_window` reserves
  `2 * (down_reach + cushion)` semitones above the instrument floor for a SNAP that may round a
  tiled cell's note up to the next triad member, and a melodic line has no snap. Handing it a
  line is infeasible, not merely imprecise — a subject descending eight diatonic steps asks for
  twenty semitones of floor reserve where the line spans thirteen, and on the harpsichord's
  right hand no root octave survives. An entry span therefore takes its candidates and its
  window from `planner.entry_line_seats.line_seats`: the octaves at which the line's own
  pitches sit inside the hand, and their exact extent. The SEAT stays the chord root (one seat
  space, or a seam between an entry and an episode measures a change of anchor convention
  rather than a register move); only the WINDOW is the line's, and
  `entry_line_seats.line_home_seat` is the home conversion, through the line's own centre
  offset.
- **An EPISODE span's unit is the BAND, not the material** (#0515, 2026-09-21). Building its
  window from the skeleton across its reps was tried and MEASURED: 5 semitones wide against a
  9-semitone realised span, 63% of notes outside — no better than the `_DEFAULT_REACH`
  placeholder's 65%. The skeleton does not predict an episode's register; the figuration does,
  and it is drawn at render time from a vocabulary the plan cannot enumerate. The nearest plan-time bound is
  `EpisodeSpec.register` — the band `render_grids_register` and `render_seams` seat into, and the
  certified arpeggio's FALLBACK — so `planner.episode_band_seats` carries that width to a
  chord-root seat. 65% outside → 35%. The asymmetry with the entry (line) is the materials', not
  an inconsistency.
- **DONE at S3 (#0518, 2026-09-21).** The certified arpeggio — 330 of 356 apportioned episode
  bar-voices — does not follow the band at all: it seats itself between the voice's arrival and
  departure pitches (`episode.render_carrier_frame.interpolated_centre`), and those endpoints were built from `all_notes` in
  `driver_pipeline`, which is S7's rejected alternative 5, "realized-feedback seating", live
  since 2026-09-02 on its own ear evidence. S3 was never "place the band better" — a better-placed
  band moves only the fallback. It was to **state that interpolation in the PLAN**, and it now is:
  `driver_spans.planned_stamp_pitches` states what the adjacent spans' own specs sound —
  `entries_sounding` for the entries, `render_cadence` for the cadence — so the endpoints are
  authored (L025) and an episode's window is statable before a note exists. **Not from the DP
  chain**, which this bullet used to name: it covers only `register_slice` genres (the duetto
  renders the same carrier and declares none) and holds no cadence span against 39% of episodes
  running into one. Six pieces byte-identical, so the 2026-09-02 seating the ear approved is
  reproduced exactly. The band's borrowed width
  (`episode_planner_register._compute_register`, a second arc interpolation) is #0515's.
- **The apex ceiling is priced in the node cost** (#0514): the semitones a candidate's window
  sounds above `frame.apex.midi_by_voice`, for corridor-shaped voices only (a `late_singleton`
  is allowed to reach its apex inside the apex bars, §4.5). A PRICE, co-equal in semitones
  (D016), not a bound — a one-semitone breach can still be the cheapest seat and the report
  names it. Settled 2026-09-21 (#0516, closed `wontfix`): the drawn apex IS bounded, by
  `register_frame_draw._feasibility_violations` against the COMPASS ceiling (89 on the
  harpsichord's right hand), which is the right bound — the arc's 78, the instrument's tessitura
  84 and the frame's drawn 85 are three JOBS, not three values of one thing, and must not be
  unified. The residual 1-semitone breaches stand; the ceiling-or-target ruling they need is
  S7's and is recorded there (§8).
- **The figuration walk's apex is a ROW, not a price** (prelude_voices.md S1.0 C29, 2026-09-24).
  Each per-bar walk DPSpan (`register_script_costs_spans.figuration_bars`) carries an `admissible` hook refusing a seat whose
  window passes the apex by `RegisterFrame.breaks_apex` -- the rule's one statement, which the
  validator's `apex_supremacy` row (§4.5) reads too. The script regime gates that row already
  (§4.4b: the ladder, then the step's gate), so this moves WHERE the rule is decided, not whether
  it holds: a breach used to reach the ladder, whose rung 1 drops every bar's top seat (the #0517
  drift below) and so moved bars that never broke the apex. The walk's `ceiling` stays empty; the
  price above is the imitative path's, pending S7's ruling. A lower seat's window never sounds
  higher, so a bar's admissible seats are its lowest: rung 1 never empties them, rung 4 (which
  drops the lowest seat too) would refuse at that rung, and a walk bar with no seat under the apex
  refuses at the solve (L030, naming the row).
- **An entry span covers every voice the entry SOUNDS**, not its lead alone: the pair is one
  register decision (#0466). The voice set is the entry's own `octaves` keys.
- State = per-span placement VECTOR (one seat per sounding voice); 2-voice disjoint case
  factorises to threads.
- Costs: **co-equal unit costs in semitones** — node `|seat − home_seat|` (+ event-target
  term at event spans, + the apex-ceiling excess above), edge = seam displacement. No weights.
  Switching to M4-quantile costs is a recorded option; any numeric ratio needs an operator
  ruling (D016). **REFUTED and not to be re-proposed (#0514):** an edge term pricing the change
  in two voices' SEPARATION — the literal reading of Bob's *"nothing keeps the gap between the
  hands steady"*. Seats quantise to root octaves, so a gap can only be 12 or 24 while the mined
  homes are 15.5 apart; in a key whose roots fall either side the hands round in opposite
  directions and the natural gap is 12. Forcing 24 cost the upper voice a whole octave and put
  its subject through the apex ceiling. The gap is an OUTCOME of where each hand lives, never an
  input. **And the follow-on claim — "the steadiness the ear asks for comes from the SEAT obeying
  the plan (S4)" — is itself now REFUTED (#0521, 2026-09-21):** measured against the slice's own
  `gap_q`, master's fault-ranked grid already lands inside half a semitone of Bach at p10 and p50
  (1.8 narrow at p90), and seating the entries from the plan moves p10/p50 about 2 semitones
  WIDER. There is no steadiness for S4 to deliver — Bach's own gap swings ~14 semitones inside
  one piece — so S4 must be justified on something other than the spacing. The residual 1-2
  semitones point in opposite directions for the two candidates, so the statistic cannot rank
  them; #0521 carries the direction ruling.
- Tie-break, total: nearer home → lower seat → earlier candidate.
- Deterministic, integer, RNG-free (A005).
- Tests (S1, named): `check_dp_matches_bruteforce` (randomized ≤6 spans × ≤4 candidates,
  exchange joins + tacet gaps; equal cost AND identical chain), `check_tie_break_is_total`
  (a genuine tie fixture), `check_rosalia_does_not_lock_to_prev` (seed-23 shape).

### 4.4b The co-selection ladder — `src/planner/register_ladder.py`

```python
def apply_ladder(*, frame: RegisterFrame, events: tuple[RegisterEvent, ...],
                 figurations: ..., entries: ..., episodes: ..., grid: HarmonicGrid,
                 scoring: Scoring, total_bars: int, bar_length: Fraction,
                 violations: tuple[str, ...]) -> RegisterScript
```

Runs when `validate_register_plan` reports violations **and the regime GATES** (#0517). The
ladder belongs to the script regime: its rungs change the DP's input and its terminal rung throws
the seed away, which is proportionate for a plan a renderer reads and indefensible for a
diagnostic. The dark imitative regime reports instead — `R4 Ladder entry: N violations -- <each
named>` — per the operator's Q1 ruling. Built at S1 (dark), live from S2. Rungs, in order
(design §4.2 — semantics binding):

**Doc drift recorded, not silently carried (#0517):** the table below says rung 1 removes *the
violating candidate*; `_rung_replace` removes the TOP candidate from EVERY span, and
`apply_ladder` takes `violations` but never reads it, so no rung can see which span failed. That was invisible
while an imitative span had one candidate (`_trim` skips a singleton) and became a demolition the
moment they had several. Confined to the figuration path for now; making the rungs act on the
named span is its own work. Since prelude_voices.md S1.0 C29 a figuration walk's apex breach no
longer reaches it: the DP refuses the seat where it is chosen (§4.4).

| rung | move |
|---|---|
| 0 | frame feasibility redraw (§4.2 `_feasibility_violations` in `draw_frame` — runs BEFORE material draws) |
| 1 | re-place the span (remove the violating candidate) |
| 2 | relax the seam as an entry → it becomes an `entry` event (carriage `breath`: a looser reach bound, no rest written -- not the phrase breath) |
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
and `check_ladder_returns_a_fresh_resolve_not_an_in_place_patch` (the re-solve is observable: the returned script is
solved from the mutated input, not patched).

### 4.5 The ledger + validator — `src/planner/register_ledger_build.py`,
`src/planner/plan_invariants_register.py`

```python
def build_seam_ledger(*, script: RegisterScript, events: ..., scoring: Scoring,
                      m4_bounds: Mapping[int, Mapping[str, int]]) -> tuple[SeamRow, ...]   # voice -> kind -> bound (KB3.8b)
def validate_register_plan(*, ledger: tuple[SeamRow, ...], script: RegisterScript,
                           frame: RegisterFrame, scoring: Scoring,
                           report_only: bool) -> tuple[str, ...]   # violations
```

Checks per row kind: reach (|planned exit − entry| ≤ row.bound, per exit_mode), order
(shared-body adjacent pairs at the boundary vertical; an exchange row proves against the
event's `carriage` permutation mapping), compass (sounding-surface windows ⊂ capability),
clearance (`FIGURATION_SUPPORT_CLEARANCE` between concurrent home windows -- since
prelude_voices.md S1.0 C13 the bound of each line_line `order` row, the validator reading
`row.bound` and judging a crossing before a short gap, at each bar's first window),
apex_supremacy (design §4.1: **late_singleton class** — every span outside `apex.bar_lo..hi`
keeps its seat-window CUSHIONED budget (`fig_seat_window`, never raw `cell_reach`) below
`apex.midi_by_voice`, and an attainment event is scheduled inside the range;
**corridor classes** — the invariant inverts to the ceiling-corridor: any span whose
cushioned budget exceeds the ceiling must coincide with a scheduled attainment event).
Report-only at S1; rows promote to throwing per stage as coverage goes live (§2; S7 is then
a formality). As built, the apex row reads `RegisterFrame.breaks_apex` (a window's top above the
voice's apex, a late singleton exempt inside its apex bars), the same predicate the figuration
walk's DP hook refuses a seat by (§4.4, S1.0 C29). **Reject fixtures shipped at S1** (`tests/register_ledger_test.py`): an
unreachable continuation seam; an exchange with no joint; a non-apex span topping a
late_singleton apex; a corridor-class span exceeding the ceiling outside an attainment
event; an unattainable apex; a clearance-breaching frame; a forward-filled tacet; a
raised-pc slot seated at the compass ceiling with no raise reservation (design §12 risk 5).

### 4.6 Trace + telemetry — `src/planner/register_trace.py` + one driver hook

- Plan table into the `.trace` (tree mode and flat): per bar per voice
  `planned(target, lo, hi) | TACET`, event kinds, regime tag (`script` | `legacy`).
- REALIZED columns stamped on the final note stream by `register_trace.trace_realized_register`, called
  from the driver hook `driver_pipeline._gate_and_score` (§13.5): median sounding MIDI per bar per voice + delta -- per chord window, each against
  its own planned window, on a split bar the script carries later windows for (`R3 Realized bar B wW`,
  prelude_voices.md S1.0 C24). Diagnostics only — never a seat input (design §12 risk 1).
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
  production caller (the driver plan path calls them dark and traces). Since prelude_voices.md S1.0 C8
  `draw_frame`'s caller is `formal_planner.plan`, before the spans are built, and the frame rides
  `FormalPlan.register_frame` into the register step.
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
| `register/span_frame.py::fig_register_target` | reimplemented as a thin adapter over `RegisterScript.window`; direct-tuple sibling reads (`melody_skeleton.py:137-138`, `spun_dialogue.py:76`) migrate to it; `melody_skeleton`'s silent constant fallback becomes the accessor's assert *(done at the parts core's K11: `build_frame` asserts a register and a bass target for every bar, as `fig_register_target` does, and the fallback is gone -- `nvoice_parts.md` §10.6 item 133)* |
| bass voice | windows PRODUCED at last (today `bass_targets` is never written); `melody_skeleton.build_frame` reads them |
| `realizer/spun_dialogue.py` `approach_midi` | reads the next entry's script target |
| `planner/figure_register_trajectory.py` | retired from the plan path (kept dead-wired per §2.4 until S5's opening — S5 is S2's next stage in the resequenced order); its four behaviours become the §5.2 predictions |
| the spun second-voice families (`spun_support`/`spun_peer`/`spun_parallel`/`spun_suspension`) + the weave envelope | candidate pitches drawn WITHIN the script window for their voice (design §4.4 bullet 4 — the mechanism that makes L004/L003 impossible where windows are disjoint); interior ranking untouched |

### 5.2 Predictions (verified at the gate, per case)

leash ≡ stationary frame + continuation costs; `DEVELOP_HOME_LIFT` ≡ sequence-walk event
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
rule. *(As built: `span_frame`'s read went at the N-voice parts core's K4, with
`FIGURATION_UPPER_TARGET_MIDI`, the rank map and `BASS_LED_SUPPORT_LIFT`; the values did not join the
frame but became the Form's seat-target data, `data/seat_targets/` -- `nvoice_parts.md` §3.3.
`FIGURATION_LOWER_TARGET_MIDI` and `GAIT_MELODY_TARGET_MIDI` left `src/` at the core's K11, ahead of S8: the gait's
67/52 are its own seat-target file, `data/seat_targets/gait_2v.yaml` (by owner selector, lift 0), read through
`gait.gait_parts`, and `melody_skeleton`'s READ went too: its per-bar default became an assert (a register and a bass
target for every bar) -- `nvoice_parts.md` §10.6 items 133-134.)*
*(As built (K10, `nvoice_parts.md` item 120): the floor, the ceiling and the YAML re-read left `src/` at the
N-voice parts core's K10, ahead of S4 and without it: `SUBJECT_MIDI_FLOOR`, `SUBJECT_MIDI_CEILING` and
`_load_tessitura_ceiling` became `exordium.exordium_octave.shared_body_frame()`, the planning band of the
DEFAULT binding's first part (`data/formations/_defaults.yaml`), read through the scoring's one Instrument
builder, for every exordium voice that shares a body.)*

### 5.4 Gate

Checker: error table not worse per `expected_faults.yaml`. Bob. Operator spot-check riding a
normal audition night + **batch ranking**: 4 seeds ranked for distinctness. **Finals
included** in the listening set (the S2→S5 window rode `reseat_cadence_seams`
out-of-distribution — design §9.1.2; the reseat was deleted 2026-08-31, commit c87fa7b3f). Baseline `baseline-S2\` captured first. Cross-regime
boundaries this stage creates enumerated per §2.9 (prelude body = script; its final cadence
= legacy until S5).

---

## 6 · S5 — the close (resequenced after S2)

> **RE-SCOPED at build — read §13.9 (Phase 1) and §13.10 (Phase 2) first.** Step 1's cited object is
> WRONG (`close_context.py` is a rhythm resolver, not the register handover, which did not exist);
> **Phase 1 (§13.9, LANDED @ee4fd6a2)** builds the handover as a gather-target octave-seat, not variant
> admission (step 3). **Phase 2 (§13.10, design approved 2026-08-27, BUILT & SHELVED 2026-08-28 — see §13.11)** is step 2's gather
> WALK — the walk voice descends toward the gather over the last 3 body bars. Neither deletes
> `reseat_cadence_seams` (step 4); it was deleted separately on 2026-08-31 (commit c87fa7b3f, the excision
> of the per-instrument leap ceiling), so step 4 is DONE. §13.9/§13.10 govern; the steps below are the
> superseded starting point.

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
4. **Delete** `driver_cadence_reseat.py` (trailing, at S3's opening). *(DONE 2026-08-31, commit c87fa7b3f.)*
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
   where a body fact is genuinely meant). *(The figuration half is built: at `prelude_voices.md` §10
   S1.5b R0 the spun and pedal carries became one voice-keyed `realizer.seam_carry.SeamCarry`. The
   `ctx.prev_seam` half is still owed.)*
5. Delete `render_rep_reseat.py` (trailing, at S4's opening). *(DONE 2026-08-31, commit c87fa7b3f.)*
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
  gains the device-coupled variant; exordium migrates here (§9.1.6); delete entry reseat
  (DONE 2026-08-31, `imitative._reseat_entry`, commit c87fa7b3f) +
  render-ahead search (trailing) **+ `SUBJECT_MIDI_FLOOR` and the exordium YAML re-read**
  (their last consumers migrate here); the deletion commit also edits
  `docs/Tier4_Specs/entry_planner.md`'s realisation-gate section (doc-drift). One canon
  compose in the gate. *(As built (K10, `nvoice_parts.md` item 120): `SUBJECT_MIDI_FLOOR`, its ceiling and the
  exordium YAML re-read already left `src/` at the N-voice parts core's K10 -- the shared-body frame is
  `exordium_octave.shared_body_frame()`, the default binding's first part's planning band -- so S4 has no
  deletion of them left.)*
- **S6 obligations**: bass-function line (per-slot `HarmonicSlot` field), arrival pins wire
  `plan_root_pins` — still unwired after #0381, which carried the spun families' OWN onset
  rule as a `RootPinRule` instead; the every-slot policy moves notes and is what S6 adopts
  (the function itself was DELETED at the parts core's K6, 2026-09-29, never having had a
  production caller: S6 builds its arrival pins afresh on the `RootPin` type, on the foundation) —
  solver obligation term, `solver_pair._pick`'s relaxable boundary veto
  becomes a ledger-visible decision (design §4.6), delete `complete_understated_slots`,
  unify the D013 dialect. Full evening; the S0 revoicing ear-probe's verdict gates entry
  (design §9.1.11 names the amputation fallback).
- **S7 law + promotion**: remaining ledger rows throw; D-series law filed; postconditions
  throw; one canon compose. **Owed ruling, inherited from #0516 (closed `wontfix` 2026-09-21)
  so it is not lost:** is a MINED apex a hard CEILING or a TARGET? Promoting `apex_supremacy`
  to throwing decides it, and the residue it decides on is measured — 6 rows over 12 swept
  inventions, every one the upper voice, every breach exactly 1 semitone, each already priced
  by the node cost (§4.4) and unable to seat lower without dropping a whole octave. A hard
  ceiling refuses those seeds (L030); a target keeps pricing them. Do not re-open the
  arithmetic: the drawn apex is bounded by the compass and the arc's 78 / tessitura 84 / frame
  85 are three jobs, not one number.
- **S8 periodic + continuo**: gait reads the frame; `arioso_voicing`'s
  `_ARIOSO_BASS_TARGET_MIDI` (read by `surface_continuo`/`surface_accompany`) + the
  hard-coded voice indices absorbed; `GAIT_MELODY_TARGET_MIDI` +
  `FIGURATION_LOWER_TARGET_MIDI` deleted here (last consumers) -- they went instead at the parts
  core's K11, 2026-09-29, values unchanged, as the gait's seat-target file `data/seat_targets/gait_2v.yaml`
  (§5.3's as-built note).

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
# As built since the parts core's K7 (nvoice_parts.md S10.6 items 70-71): the ROW schema -- `schema: rows` and
# `rows: [upper, lower]` (the artefact's own ordered row names; the 3-row preludes_3v `[upper, middle, lower]`)
# sit beside `slice`. Each movement's parameter sets are keyed by ROW (`rows: {upper: {...}, lower: {...}}`), the
# names a formation's parts read their homes by (`home: {kind: artefact_row, row: upper}`); `gap_q` by adjacent
# pair (`{upper_lower: [...]}`; at three rows `upper_middle` and `middle_lower`), and `dispersion` by row
# (`home_upper`, `home_lower`, `apex_h_upper`, `opening_upper`). The FIRST row carries the frame's apex span and
# its quantile-drawn fields (apex_h, opening): the dispersion states those for that row alone, and the loader
# enforces it. One schema at every row count; the one thing that differs is `seam_bounds`, corpus-wide by kind at
# two rows and per ROW from three (row -> kind). The S2 rank fields the 3-row artefact carried until the parts
# core's K8 (a movement's metre, runner-state bars and homes, phi; a row's bar_median_home and reach; the `outer`
# gap; the `floors` table) were split out then, values unchanged, into the staged
# `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml` (`schema: frame_ranks`), which production never
# reads (the kept census tools read it through `tools/research/register_frame_ranks_load.py`; nvoice_parts.md S10.6 items
# 77-78); here they are refused as unknown keys. Two RETURNED at KB3.8a.1 (nvoice_parts.md S10.6 item 224), the
# ones the N>=3 register DP's secondary rows read: each row's `member_band` and the top-level `companion_floors`
# (below) -- stated from three rows, refused at two as unknown keys. The draw draws a 3-row artefact like any other
# since KB3.5 (§4.2). A file still carrying `ranks:` is refused by name. History: S1.0 C9 (prelude_voices.md) keyed
# the rows by RANK (`schema: ranks`, `ranks: [top, bass]`, formerly `voices: {upper, lower}`); K7 re-keyed them by
# name (top -> upper, mid -> middle, bass -> lower), every value unchanged.
movements:
  - movement: [BWV, '806', 1]  # exactly one of `movement` (a catalogue triple [catalog, number, ordinal], #0484;
                               # preludes and preludes_3v, re-mined 2026-10-08) or `id: <tMovement.ID>` (the
                               # pre-#0484 id a hand re-keyed 2-row artefact keeps as provenance, RQ14: inventions)
    work: <catalogue name>     # "BWV 772" — human-readable; ids are corpus-generation-scoped
    bars: <int>
    rows:                      # keyed by ROW name (the file's `rows:`), mined by median pitch
      upper: {home: <float>, home_sd: <float>, shape: <class>, apex_h: <float>,
              apex_frac: <float>, opening: <float>, gather: <float>, half_delta: <float>}
                               # + `member_band: [<lo>, <hi>]` (about the row's home) from three rows only
      lower: {...}
    gap_q: {upper_lower: [<p10>, <p50>, <p90>]}   # the JOINT fact: per-bar (upper - lower) quantiles.
                               # Loaded (`RegisterMovement.gap_q` since S1.0 C9) and READ by
                               # nothing: the frame keeps only the per-row marginals and the DP
                               # places each voice from its own. Two marginals cannot reproduce a
                               # joint distribution (#0521, which owns the decision about wiring it).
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
companion_floors: {...}        # from three rows only (KB3.8a.1): the ruled R7(b) runner row -> adjacent
                               # companion row floors and A2 per lone outer runner row, parsed by
                               # planner.register_companion_floors.parse_companion_floors
```

Loader (`src/planner/register_frame_load.py`) is absolutely defensive: unknown keys, missing
rows, population under floor, dispersion absent → throw naming the file and key.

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
at the stage gate: since #0279 a module absent from HEAD is NEW, but lawcheck still fails open on
unknown provenance (no resolvable HEAD, a dateless shallow clone); the `tools/` instruments
are exempt-by-marker per §3.1; a `register_script_solve` / `register_script_costs` split is
pre-authorized if the DP measures over cap; technique names — M009)

| module | contents | tests |
|---|---|---|
| `src/common/domain_register.py` | frame/event/window/script types (59 stmts) | `tests/register_frame_test.py` |
| `src/common/domain_register_ledger.py` | `SeamRow` | `tests/register_ledger_test.py` |
| `src/planner/register_frame_draw.py` | `draw_frame` (by part since nvoice_parts K7: each part on its declared `artefact_row`), rung-0 feasibility (60) | frame tests + reject fixtures |
| `src/planner/register_frame_axes.py` | artefact→PlannerAxes adapter + de-trend (14) — **M008 split of the draw (§12.2 B.2), doc-drift add** | frame tests |
| `src/planner/register_frame_quantile.py` | band-conditioned quantile + mode split (28) — **M008 split (§12.2 B.3)** | frame tests |
| `src/planner/register_frame_load.py` | artefact loader (69) | loader reject fixtures |
| `src/planner/register_events.py` | `classify_events` (44); `tacet_reentries`, row A7 (57 — prelude_voices.md S1.4 B2, doc-drift add) | `tests/register_events_test.py` |
| `src/planner/register_script_solve.py` | the DP (Viterbi) + `assemble_script` (54) | brute-force/tie/rosalia checks |
| `src/planner/register_script_costs.py` | candidate generation + windows (48) — **pre-authorized split** | DP tests |
| `src/planner/register_ladder.py` | `apply_ladder`, rungs 1–4 + L030 (35) | per-rung fixtures + DCP refusal + never-in-place check |
| `src/planner/register_ledger_build.py` | `build_seam_ledger` (the reach bounds moved to `register_rank_bounds.reach_bounds_by_voice` at KB3.8b; its companion rows were deleted with KB3's dark code 2026-10-07) | ledger tests |
| `src/planner/plan_invariants_register.py` | `validate_register_plan` (61) | the §4.5 reject fixtures |
| `src/planner/register_trace.py` | plan/realized trace table; R3 per chord window on a split bar (prelude_voices S1.0 C24) | trace shape check |
| `src/planner/register_rank_rows.py` | the frame artefact's row list and movement entries, one `schema: rows` reader at every N (prelude_voices S1.0 C9; keyed by row name since nvoice_parts K7; the 3-row inner-row fields, split off into `register_rows_inner.py` at K7, left the schema with that module at K8, staged for the census tools in `data/mined/nvoice/frame_ranks_3v/`) | frame tests |
| `src/planner/register_later_windows.py` | `with_later_windows`: a split spun bar's derived later principal windows (S1.0 C12) | later-window tests |
| `src/planner/register_lanes.py` | `plan_lanes` / `stamp_lanes`: the script's walk seats onto the lane door (S1.0 C14) | lane tests |
| `src/common/domain_lane.py` | `WindowLane`, `LaneDoor` -- the lane door's types (S1.0 C14) | lane tests |
| `src/register/support_seat.py` | `support_target`, `planned_runner_root` (the line plan's planned runner seat, shift included), `planned_support_seat` / `planned_support_seat_at` (`pair_seats` / `pair_seats_at` until the parts core's M1, whose figure half died: `figure_memory.md` S3.4), `figure_seat`, `support_octave`: the spun seats the planner's fills and the register plan share (S1.0 C10) | seat tests |
| `src/register/chord_window.py` | `bar_windows`, `ChordWindow`: the sub-bar chord window (S1.0 C10) | window tests |
| `src/planner/register_driver_step.py` | `run_register_plan` — the §4.8 production caller (its script READ by the lane door and the close handover since prelude_voices S1.0 C14/C17) + canon §4.7 (32) — **doc-drift add**; it reads the plan's frame (`FormalPlan.register_frame`, drawn in `formal_planner.plan` since prelude_voices.md S1.0 C8) | wiring test |
| `src/planner/register_script_costs_spans.py` | `build_dp_spans`, `figuration_bars` (the walk's apex `admissible` hook, S1.0 C29), `pedal_nodes`, `tacet_nodes`: the DP's span nodes | DP tests |
| `src/planner/register_rank_bounds.py` | `reach_bounds_by_voice` / `reach_bounds`: the ledger's reach bounds by voice, corpus-wide at two rows, per row from three (KB3.8b, §12.2 B.4) | ledger tests |
| `src/planner/register_home_admission.py` | `home_sample`, `draw_home_centre`: a part's home drawn from the mode nearest its own band (§12.0.3) | frame tests |
| `src/planner/register_frame_floors.py` | `pair_clearance`: the rung-0 home clearance per order pair (house clearance, or Bach's tightest home gap where tighter) | frame tests |
| `src/planner/register_companion_floors.py` | `parse_companion_floors`, `population_bands`, `companion_geometry`: the 3-row companion geometry (KB3.8a.1) | frame tests |
| `src/planner/entry_line_seats.py` | `line_seats`, `line_home_seat`: an entry span's candidates and window from its line (§4.4, #0514) | `tests/entry_line_seats_test.py` |
| `src/planner/episode_band_seats.py` | `band_seats`, `episode_bands`: an episode span's window from `EpisodeSpec.register` (§4.4, #0515) | `tests/episode_band_seats_test.py` |
| `tools/research/mine_register_frame.py` + `_m1.._m5` | S0 instruments | gold-sample checks in-tool |
| `tests/register_wiring_test.py` | per-stage production-caller gates | itself |

Signature refinements over §4/§4.5 (S1, recorded per doc-drift, transcription needed them):
`build_seam_ledger` and `validate_register_plan` gained `bar_length` (anchor seams to event
onsets); `build_seam_ledger` gained `frame` (parity) and, later, `figurations`/`grid` (they place
the runners the script does not seat); `solve_register_script` gained the optional `pair`
(`GeneratedSubjectPair`) and `reach_bounds`, and `apply_ladder` `pair`; `grid` is
`HarmonicGrid | None` throughout; `m4_bounds` is a `ReachBounds` (voice -> kind -> bound, KB3.8b);
`apply_ladder` gained `m4_bounds` (re-validate between rungs) and `tracer`; the tracer gained a `trace_register` port (survives
tree mode — the planned/realized table would otherwise be dropped by the device-schedule tree).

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

---

## 12 · S1 paper designs (E001) — appended before code (this session)

The two E001 paper designs §4 requires before S1 code: the event-classifier derivation table
(§4.3) and the hull draw (§4.2). Authored 2026-08-27 in worktree `s/register-s1`. They record
the derivations AND the S1-session design decisions the code transcribes. Four decisions refine
the spec bodies above against **verified tree state** and the operator's S1 rulings; where a
decision and a §4 body disagree, the §4 body is the defect and this section governs (fix in the
same commit — done inline where cheap, flagged where structural).

### 12.0 · S1 design decisions (operator rulings + verified-state refinements)

1. **[verified] The density/rhythm hull point is DARK; the register frame draws its OWN.**
   `resolve_blend` / `resolve_rates` / `axes_for` / `contextual_rates` have **zero production
   callers** (tree-wide grep), and `data/grammars/planner_axes/` does not exist, so no piece
   draws a density hull point at plan time and `axes_for` would assert-fail. §4.2's "the frame
   REUSES the piece's existing axis-blend source rows AND weights" is therefore **not reachable
   at S1**. S1 instead draws the register frame's OWN hull point from `register_frame.yaml`
   (adapted into a `PlannerAxes`, blended through the extended `blend_vectors`). The chimera
   guard (design §12 risk 4) is moot while the density draw is dark — there is no second blend
   to clash with. Reuse becomes a one-line swap once the density draw is wired (draw
   `resolve_blend(seed, axes_for(brief))`, pass its rows+weights to `draw_frame`); the
   `blend_vectors`→weights extension built this session is exactly what that swap needs.
   *(As built 2026-09-15: `resolve_blend`, `resolve_rates`, `axes_for`, `contextual_rates` and
   `blend_conditioned` were deleted with the refused planner-axis artefact (`axis_hull.blend_vectors`
   docstring), so this swap path is gone; the register frame's own hull point is the only one drawn.)*

2. **[operator ruling 2026-08-27, Q1] Contracted axes → band-conditioned quantile override.**
   S0 dispersion (all four measured axes 0.583–0.612×) contracts variety under k=3 blend.
   Ruling: `home_upper`, `home_lower`, `apex_h_upper`, `opening_upper` (named by rank from
   prelude_voices.md S1.0 C9, `home_top`, `home_bass`, `apex_h_top`, `opening_top`, and by row name
   again since nvoice_parts.md K7, the apex pair on the artefact's first row) draw by
   **band-conditioned inverse-CDF quantile** over the per-slice marginal; every other frame
   field reuses the register hull point (blend for numerics, categorical from the max-weight
   row for `shape`). Restores the marginal variety the owed-ears verdict said to preserve
   (distinctness GOOD); scalar register params carry no quote risk (D018). Encoded as
   `AxisDecl.draw` per register field (`quantile` for the four, `blend` for the rest);
   `_combine` already takes row 0 for non-blend columns, so `draw_frame` overrides exactly the
   `quantile` columns after the blend.

3. **[verified] Band-conditioning is MODE-SEPARATION, not a band filter.** §11.8's guard
   (prelude hull bimodal: lute BWV 995–999 upper home 59.6–62.3 vs harpsichord 67.3–76.7)
   cannot be honoured by filtering the marginal to `voice_planning_band`: the harpsichord's
   per-hand bands are RH [53,84] / LH [41,65] (verified `data/instruments/harpsichord.yaml`),
   and the lute upper homes (~60) sit INSIDE the RH band — a `planning_band` filter does not
   separate the modes on the shared-body keyboard. `draw_homes` instead separates the per-voice
   home marginal into modes at its valley and keeps the mode nearest the composing instrument's
   per-voice planning-band CENTRE, then quantile-draws within it (§12.2). Split rule: sort the
   marginal; split at the largest adjacent gap iff it is ≥ `HOME_MODE_SPLIT_MIN_ST` (3 st —
   below the observed 5–11 st valley, above within-mode ~2 st spacing; a "different register
   world" feasibility bound, D018-legal) AND ≥ `HOME_MODE_SPLIT_GAP_RATIO` (3×) the median
   adjacent gap; else the marginal is unimodal and used whole (the invention slice, n=15, is
   unimodal → no-op). *(As built: `draw_homes` is `register_frame_quantile.band_nearest_mode`, called
   through `register_home_admission.draw_home_centre`; the constants are its private
   `_MODE_SPLIT_MIN_ST = 2.0` (lowered from 3.0 for the 2.14 st prelude-bass valley, §13.8 item 3) and
   `_MODE_SPLIT_GAP_RATIO = 3.0`.)* No per-work hardcoding — the design §4.1/§6.9 keyboard-vs-consort band
   fix realised inside one slice. *(Since 2026-10-09 the "largest adjacent gap" is the largest that
   leaves at least `_MODE_MIN_MEMBERS` (2) movements on each side: a gap isolating one movement is an
   outlier, not a register world. The DCML re-mine's BWV 924a (upper home 66.0) narrowed the lute
   valley to 3.73 st under BWV 847's lone 76.7 (3.84 st above the rest), and the unguarded split cut
   847 off and drew lute homes for the harpsichord. A no-op on every frame live before it.)*

4. **[operator rulings 2026-08-27, Q2/Q3] E010 gate + ear budget.** Q2: the per-stage audition
   gate consults `expected_faults.yaml`; classes a later stage owns pass, all others still
   refuse. `data/register/expected_faults.yaml` shipped with an empty S1 tier (S1 stays
   byte-inert). **DEFERRED (status 2026-08-28):** the gate CODE amendment and the `laws.md` E010
   recording were BOTH deferred — S2 landed byte-identical (§13.8: no new error or warning on any
   of the 24 seeds) and every stage migrated so far is clean, so no stage yet produces an expected
   fault for the gate to consult; the code and the E010 record land with the first stage that
   actually does. Q3: full evenings S3/S5/S6; S2/S4/S8 spot-check + batch-distinctness ranking.

5. **[S1 decision] `home_shift = None` at S1.** M1's within-movement bimodality attestation
   (T4 Hartigan dip, gate finding #17) is still owed, so M1 does not attest a home split;
   `draw_frame` emits `home_shift=None`. `HomeShift` and `_SHIFT_SALT` exist for when it does.

6. **[verified] Salt fix.** §4.2's salts 659/661/673/677/683/691 collide under +2·voice (6
   collisions, e.g. 659+2=661=SHAPE base). Replaced by six prime bases spaced ≥8 apart so every
   +2·voice window (v=0..3) is disjoint: `SEED_REG_HOME_SALT=659`, `_SHAPE_SALT=673`,
   `_APEX_SALT=683`, `_OPENING_SALT=691`, `_GATHER_SALT=701`, `_SHIFT_SALT=709`. All 24 derived
   salts (6 bases × 4 voices) distinct and disjoint from `AXIS_SALTS`; the distinctness test
   extends to the derived set (§12.2).

### 12.1 · Paper design A — the event classifier (§4.3 derivation table)

```
classify_events(*, figurations, entries, episodes, grid,
                total_bars, bar_length) -> tuple[RegisterEvent, ...]
```

Pure, plan-side, RNG-free; reads only existing spec fields + `grid` (no new fields — design
§4.2; `scoring` left the signature at the N-voice parts core's K10, when the episode follower became the
planned `EpisodeSpec.follower_voice`, `nvoice_parts.md` S10.6 item 122). It emits ONE `RegisterEvent` per **motivated** register move. `continuation` is the
stationary default and is NOT emitted as an object — a span boundary carrying no event is a
continuation seam, typed so by the ledger (§4.5); this keeps "between events register is
stationary" (design §4.2) in the object model. So the emitted `kind` is in
{`entry`, `sequence_walk`, `exchange`, `gather`}; `continuation` stays in the enum for the
`SeamRow.seam_type` of an un-eventful boundary.

The chain is genre-branched (verified: figuration genres populate `figurations` and leave
`entries`/`episodes` empty; imitative genres the reverse — never both, `FormalPlan`). `carriage`
is `Mapping[int, tuple[str, str]]` (voice → (material_before, material_after)); materials are
opaque stream tags (`"fig:<family>"`, `"walk"`, `"subject"`, `"epi_lead"`, `"epi_follow"`, and A7's
seat materials, `"peer"`, `"held"`, ...).
Non-`exchange` kinds have `before == after` per voice.

| # | source & condition | kind | onset | carriage |
|---|---|---|---|---|
| A1 | `FigurationSpec` span with `spun_develop ∈ {descend, ascend}` | `sequence_walk` | `(start_bar-1)·bl` | `{runner:(fam,fam)}` (the span's planned runner, `span_frame.texture_of`) — the marching rosalia; planned displacement = `(bars-1) × rosalia_step` |
| A2 | adjacent boundary `fg_i→fg_{i+1}` where the carrier changes (`span_frame.carrier_changes`: the two spans' `lead_part`s differ, since the parts core's K5); every adjacent pair counts, a spun span into a pedal as much as a spun->spun `handover_bars` swap (S1.0 C28) | `entry` | boundary onset | the incoming span's planned runner `runner:("fig:"+new_family, "fig:"+new_family)` — `before == after` (`entry` is non-exchange, so the domain assert forbids a permuting carriage; the KIND, not the carriage, marks the swap); the carrier-swap rest is the breath (design §4.2: a `handover_bars` swap = `entry`, never `exchange`) |
| A3 | `EntrySpec` (imitative) | `entry` | `(bar-1)·bl + (delay or 0)` | `{lead_voice:("subject", "subject")}` — `before == after` (non-exchange; the KIND marks the new statement); the pre-entry rest is the breath |
| A4 | `EpisodeSpec` with `exchange_at is None` | `sequence_walk` | `(start_bar-1)·bl` | `{lead_voice:(m,m), follower:(m,m)}`; planned displacement = `repetition_count × transposition_interval` (diatonic steps) |
| A5 | `EpisodeSpec` with `exchange_at not None` | `exchange` | onset of rep `exchange_at` = `(start_bar-1)·bl + exchange_at × (bars/repetition_count)·bl` | permutation: `{lead_voice:("epi_lead","epi_follow"), follower:("epi_follow","epi_lead")}` — `before ≠ after` (design §4.2: the mapping IS the row, never a swap flag) |
| A6 | grid slot with `is_dominant_prep` inside the final-cadence lead-in (`slot.start ≥ (total_bars − CLOSE_LEAD_IN_BARS)·bl`) | `gather` | `slot.start` | close lead-in; `before == after` (S5 owns the walk, §6) |
| A7 | boundary `fg_i→fg_{i+1}` (adjacent) where a voice `fg_i.texture` seats T SOUNDS in `fg_{i+1}.texture` — a voice back from a D.solo's tacet (prelude_voices.md S4.5 Events, S1.4 B2) | `entry` | boundary onset | one event per re-entering voice: `{voice:(m,m)}`, `m` its seat's material in `fg_{i+1}` (`SEAT_MATERIALS`); never the runner, which is never scripted: a voice back from a tacet that takes the figure is a carrier change, entered once by A2 (the S4.4 next-runner rule, withdrawn 2026-09-24, no longer makes this vacuous); the tacet is the breath. Both spans must carry a planned texture (L021) |

Fixed derivations (design §4.2, verified against the domain map):
- **carriage source**: a figuration span's planned texture, `runner`/`principal` (`span_frame.texture_of`,
  stamped by `planner.texture_plan` from the span's `FigurationSpec.lead_part`, the owner part; `lead_role` until
  the parts core's K3, `SpanRoles.fig_voice`/`walk_voice` over `span_roles` until its K5), the carrier comparison
  over the spans' `lead_part`s; `EntrySpec.lead_voice`/`treatment`;
  `EpisodeSpec.lead_voice`/`follower_voice`/`exchange_at` (the planned follower since the parts core's K10);
  A7 reads the adjacent spans' `FigurationSpec.texture` seats
  (S1.4 B2). No `harmonic_progression` read.
- **dominant-prep leader swap** reads `slot.is_dominant_prep` via `slot_at(grid, onset)` (NOT
  `EpisodeSpec.harmonic_progression`, which does not encode prep). At a figuration boundary that
  coincides with an `is_dominant_prep` slot, the post-boundary leader is the prep's incoming
  hand — this decides the A2 carriage `after` tag, it does not add an event kind. Verified: on
  the grid `is_dominant_prep` is the only prep stamp (`HarmonicSlot`), set True only by
  `_prep_stamps`; other dominant slots leave it False — so the classifier tests the flag, never
  `function`. (The counter-example this line cited, `_apply_seam_tonicisation`, which forced
  `function=='D'` with the flag False, was deleted 2026-09-15.)
- **formal-joint definition (A5) is deferred** post-M4/pre-S3 (design §4.2). At S1 the classifier
  takes `exchange_at` as given and emits the exchange; S3 tightens what counts as a joint. This
  is recorded, not resolved here.
- **onset units**: whole-note `Fraction`; `bl = bar_length(metre)`; `EntrySpec.delay` is a beat
  `Fraction | None`. Bars 1-based; the event bar is keyed to the event's side (design §4.3).

E007 fixtures (`tests/register_events_test.py`): a descend figuration → one `sequence_walk`
with the right displacement sign; a `handover_bars` carrier swap → `entry` not `exchange`
(reject the mislabel); an episode with `exchange_at=k` → one `exchange` whose carriage is the
permutation (before≠after) and NOT a swap flag; an episode with `exchange_at=None` → `sequence_walk`;
a prep slot in the lead-in → `gather`; a same-family same-voice figuration boundary → NO event
(continuation is implicit — assert the boundary produces none). A7 (prelude_voices.md S1.4 B2): a
solo span (its principal T) meeting a same-runner span where that voice sounds → exactly one `entry`,
the voice carrying its seat's material; reject a re-entry where the voice sounded through, where it is
seated T again (a solo turn tiled by two spans) and across a gap; a span with an adjacent predecessor
and no planned texture is refused, before the boundary and after it (L021); and the falsifier pair —
one script, v1 TACET through a solo and scripted after it, reports `reentry v1` under the events of the
plan without the solo and nothing under the solo plan's events.

### 12.2 · Paper design B — the hull draw (§4.2)

**B.1 — extend `blend_vectors` / `resolve_blend` to return the weights (E002).** Today
`blend_vectors(*, rng, axes, k) -> (vector, rows)` computes `weights = simplex_weights(...)` as
a LOCAL (axis_hull.py:54) and discards it; `resolve_blend` returns it verbatim; `resolve_rates`
unpacks `vector, _rows = …`. S1 changes the return to `(vector, rows, weights)` so the register
frame can (a) reuse the same weights on the register parameters of the same rows, and (b) pick
the max-weight row for the categorical `shape` draw. **E002 (documented breaking change).** Full
blast radius (verified — tiny): the sole `blend_vectors` caller is `resolve_blend` (passthrough
`return`); `resolve_blend`'s sole caller is `resolve_rates` (`vector, _rows, _weights =`); the
only test unpack is `tests/axis_draw_test.py:228` (`_vector, drawn, _weights =`). `blend_conditioned`
is untouched (it builds `weights` itself and returns only a vector; not on the register path).
The `weights` are the k simplex weights over the k source rows, already asserted `max < 1.0`.
*(As built 2026-09-15: `resolve_blend`, `resolve_rates` and `blend_conditioned` were deleted with the
refused planner-axis artefact; `blend_vectors` returns `(vector, rows, weights)` and the register frame
is its production caller.)*

**B.2 — draw the register frame's own hull point.** `register_frame_load.py` loads
`register_frame.yaml` (grammar §9.1) into a `RegisterArtefact` (absolutely defensive: unknown
keys / missing roles / population < `HULL_MIN_POPULATION` unless `floor_exception` present /
absent `dispersion` → throw naming file+key; `opening`/`gather` `null` → `0.0`, the AR(1)
open-at-home stationary null, design §6.6). `register_frame_draw.py` ADAPTS the artefact into a
`PlannerAxes` — one `MovementRow` per movement, `vector` = the per-field register params in a
fixed order, with **`apex_h` stored as its length-detrended residual** `apex_h_i −
apex_h_log_slope·ln(bars_i)` (so the blend blends residuals; the piece's trend is added back
after — §11.8 guard, corpus-wide slope) — and calls the extended `blend_vectors` to get
`(blended, rows, weights)`. `AxisDecl.draw` is `quantile` for the four contracted axes and
`blend` for the rest; `AxisDecl.lo/hi` are the field's observed min/max (a convex blend stays in
range → the existing `blend_vectors` assert holds). This satisfies "S1 is the hull's named
owner" and keeps the extension live even while the density reuse (12.0.1) is deferred.

**B.3 — per-field assembly of `RegisterFrame`:**
- **`home` (both voices) — quantile override, band-conditioned (12.0.3).** For voice `v`: take
  the per-slice marginal of `home_v`; separate modes at the valley; keep the mode whose centroid
  is nearest `centre(assignments[v] planning band)` — using the voice's OWN instrument band
  (`assignments[v].planning_low()/planning_high()`), NOT the shared-body union
  `voice_planning_band[v]` (verified: the union does not separate the modes). Inverse-CDF draw
  on `axis_rng(seed, SEED_REG_HOME_SALT + 2·v)` over that mode's empirical quantiles (NEVER
  rejection sampling). `half_width` = `round(home_sd_drawn / 2)` at window construction only.
  Assert `home ± half_width ⊂ voice_compass[v]` naming voice/instrument/band; a draw outside is
  truncated into the band by inverse-CDF clamp, never re-rolled.
- **`apex_h` — upper quantile-override, lower blend; both de-trended.** Draw/blend the RESIDUAL,
  then `apex_h_midi_delta = residual + apex_h_log_slope·ln(total_bars)`;
  `apex.midi_by_voice[v] = round(home[v].centre + apex_h_delta_v)`. Upper on
  `SEED_REG_APEX_SALT + 0`; lower reads the blended residual column.
- **`opening` — upper quantile-override, lower blend.** `opening[v]` = disposition st vs home;
  `null`→0 already imputed at load. Salt `SEED_REG_OPENING_SALT + 2·v` (upper only; lower
  blended).
- **`shape` (both voices) — categorical from the max-weight row.** `shape[v]` = the shape-class
  tag of `rows[argmax(weights)]` for voice `v` (categorical cannot blend). `SEED_REG_SHAPE_SALT`
  is reserved for a future empirical categorical draw; at S1 the max-weight row is deterministic
  given the hull point, so `_SHAPE_SALT` is registered but unconsumed (documented).
- **`apex.bar_lo/bar_hi`** per `shape[upper]`: `late_singleton` → draw `apex_frac` (blended
  position) ∩ `climax_block`/`widen_climax_panel` where it fires (`climax_block` returns None on
  the majority incl. inventions — verified; then the bar range is the `apex_frac` quantile
  window `[round(apex_frac·total_bars) ± 1]`); corridor/`flat` classes → `bar_lo, bar_hi = 1,
  total_bars` (the ceiling-corridor, design §4.1).
  **S1 LIMITATION (deliberate, #0341, 2026-08-28):** `_apex_span` implements ONLY the `apex_frac`
  quantile window — the `climax_block`/`widen_climax_panel` intersection is NOT performed. The S1
  frame draw is schedule-blind by construction (`draw_frame` takes no device schedule; the schedule
  is a separate mechanism owned by `run_register_plan`), and the intersection is a no-op on every
  current slice (`climax_block` returns None on inventions/preludes — the only live register
  slices), so the omission changes no draw today. When a slice whose schedule FIRES a `climax_block`
  is drawn, the block must be threaded from `run_register_plan` (which holds the plan) into
  `_apex_span` and intersected there — tracked on #0341's re-scope, not a silent deviation.
- **`gather`** = `GatherSpec(bars_from_end=CLOSE_LEAD_IN_BARS,
  target_by_voice={v: round(home[v].centre + gather_delta_v)})`; `gather_delta` blended (null→0).
- **`home_shift = None`** (12.0.5).

**B.4 — seam bounds → `m4_bounds` for the ledger (§4.5, robust defaults).** `entry` bound =
the `continuation` bound (the artefact `p99`). `continuation`/`sequence_walk`/`gather` = the
artefact `p99` (trusted). `exchange` is thin-tail (`n=52` moves ≈ 26 seams, p95≈p99 — §11.8):
use `max(exchange.p99, continuation.p99)` as a robust physical floor (an exchange is at least as
free as a continuation; never bound it by the degenerate 7.5). A `trusted:false` kind (none in
the S0 artefacts) → `continuation.p99` robust default. *(Since KB3.8b the bounds are BY VOICE, `planner.register_rank_bounds.reach_bounds_by_voice`: a 2-row artefact's one corpus-wide table for every voice, a 3-row artefact's per-row table for each part's row, an unmeasured or untrusted kind falling to that row's continuation.)*

**B.5 — rung-0 feasibility (`frame_feasible`, design §4.2).** Before material draws: assert the
apex is attainable within the form (`apex.bar_range ⊂ [1, total_bars]`, `apex.midi_by_voice[v] ≤
voice_compass[v].hi`), and the home windows respect `FIGURATION_SUPPORT_CLEARANCE` between
concurrent voices. Failure = a bounded conditioned redraw (re-draw the offending field on its
salted stream, capped attempts), then throw naming the field — never silent. *(As built:
`register_frame_draw._feasibility_violations`, run by `draw_frame`'s loop, which redraws the whole
frame on a sub-seed (`seed + attempt × _REDRAW_STRIDE`, `_FRAME_REDRAW_LIMIT = 8`) and then throws
naming the violations; the clearance is per order pair, `register_frame_floors.pair_clearance`.)*

**B.6 — salts + distinctness.** Register the six bases in `constants_planner_axes.py`
(`SEED_REG_HOME_SALT=659`, `_SHAPE_SALT=673`, `_APEX_SALT=683`, `_OPENING_SALT=691`,
`_GATHER_SALT=701`, `_SHIFT_SALT=709`), append them to `AXIS_SALTS`, and extend
`check_every_axis_salt_is_distinct` (tests/axis_draw_test.py) to also assert the expanded set
`{base + 2·v : base ∈ the six frame bases, v ∈ 0..3}` (24 salts) is internally distinct and
disjoint from `AXIS_SALTS`+`_EXISTING_SALTS` — derived FROM the constants module, never a doc
list (the fixture's own discipline).

E007 fixtures (frame + reject): a home draw outside the planning band refuses/clamps naming the
voice; a bimodal marginal draws from the band-nearest mode (assert never the far mode); a
`floor_exception`-less under-floor artefact refuses; a `dispersion`-absent artefact refuses; the
`apex_h` de-trend is applied (a long piece draws a higher apex_h than a short one at the same
residual quantile); `home_shift is None`.

---

## 13 · S2 paper design (the render reads the script) — appended before code (this session)

> **REVISED 2026-08-27 by §13.7 — READ IT FIRST.** An adversarial pre-mortem (three skeptics over
> the load-bearing claims) REFUTED the plan to retire the figure trajectory via the co-equal DP: it
> regresses #0244/#0333/the 2026-07-15 ruling on the *marching figure*. The frame's walk-voice fix
> SURVIVED. **Operator direction ruling 2026-08-27: "script the WALK voice, keep the figure
> trajectory."** So §13.7 governs; the trajectory-retirement parts below (§13.0.5, §13.3's tombstone
> row, §13.4's verification, §13.6's audits-first) are SUPERSEDED — kept as the rejected route's
> record. The threading (§13.1), the doc-drift corrections (§13.0.1-4), and the walk-voice mechanism
> stand.

Authored 2026-08-27 in worktree `s/register-s2`. The two design items §5.1 item 1 names — the
script-threading mechanism and event-driven placement — worked out on paper, with every §5.2 case
predicted, BEFORE the render is touched (`way_of_working.md`). Where a decision here refines a §5
body against **verified tree state** (S1's landed code + the render map), the §5 body is the defect
and this section governs (fix in the same commit). Four decisions are doc-drift corrections the
transcription forced; the rest transcribes the mechanism.

### 13.0 · S2 decisions (verified-state refinements + doc-drift corrections)

1. **[verified — CORRECTS the whole §5 model] The `prelude` genre is `form: device_schedule`, not
   `prelude_arch`.** `data/genres/prelude.yaml` → `form: device_schedule`, `schedule_type:
   motion_preludes`. So the baseline "prelude Bb seeds 1-24" is composed by `device_schedule_model`
   (not the phase-bank `prelude_arch`, which is a separate model). Consequences that bind S2:
   - The device-schedule prelude sets `spun_develop` (`device_isa._develop_specs` →
     `_spun_spec(..., develop=develop)`, `device_isa.py:264-286`): the prelude has BOTH **develop
     (marching) spans** (`spun_develop ∈ {descend, ascend}`) AND **state spans** (`spun_develop is
     None`). So the prelude exercises `sequence_walk` (A1), `entry` (A2 carrier swap), and `gather`
     (A6) events — the full figuration event set (only `exchange` is episode-only). The design §4.3
     table's four trajectory behaviours (joint cost, marching+leash, `DEVELOP_HOME_LIFT`, swap
     suppression) are ALL live on the prelude and ALL must be reproduced at S2.
   - Prelude spun spans are `elaborate=True` (device schedule), so the seam carry (`SpunCarry`; the
     voice-keyed `SeamCarry` since `prelude_voices.md` §10 S1.5b R0, and read on every spun Form since
     S1.1b), the
     `raised_pcs`/`quality_pcs` exclusion, and the finding-0177 cross-span D013 veto are LIVE — the
     render path is `spun_dialogue` (moving peer) sharing `render_spun_span`/`_bar_bases` (verified).

2. **[verified — CORRECTS §5.1] `melody_skeleton.py:137-138` is NOT on the prelude path — it is the
   gait/arioso melody-core sibling; its migration is S8, not S2.** `build_frame` is called only from
   `surface/surface_frame.py`, `surface/melody_fill.py`, `surface/arioso_*` (verified grep) — never
   from the spun/figuration render. It reads `GAIT_MELODY_TARGET_MIDI` (S8 constant) and
   `FIGURATION_LOWER_TARGET_MIDI` with a **silent constant fallback**. Because the register script
   only covers prelude+invention genres (`register_driver_step._REGISTER_SLICE`; as built, genre data:
   each genre's `register_slice:` key, `data/genres/prelude.yaml`, `invention.yaml`) and returns None on
   the gait path, migrating `melody_skeleton` to the script at S2 would strand it with no script.
   **So S2 does NOT touch `melody_skeleton`**; it migrates at S8 with `GAIT_MELODY_TARGET_MIDI`
   (design §5 deletion table's "gait/periodic still read them"). §5.1's `melody_skeleton.py:137-138`
   row and §5.3's `melody_skeleton` READ deletion move to S8. The "silent constant fallback becomes
   the accessor's assert" holds — but for the SPUN accessor (`fig_register_target`, which already
   asserts), realized S2-side; `melody_skeleton`'s own fallback is an S8 concern.

3. **[verified — REFINES §5.1] The pedal GATHER/PEDAL phases stay LEGACY at S2 (cross-regime), owned
   by S5.** The prelude's close phases (the `pedal` family, `FIGURE_FAMILY_PEDAL` since S1.0 C6b; `F.arpeggio` over a held pedal) seat through
   `span_frame._bar_base_positions` at the constant `roles.fig_target` (the trajectory override is
   NOT passed at `realize_span.py:118` — verified). *(Since the N-voice parts core's K4 that seat is the
   planned texture's runner seat target, `SpanTexture.runner_target` -- the same 64/52, now Form data,
   `nvoice_parts.md` §3.3 -- and the holder's is `principal_target`; still no trajectory.)* The gather/close register is S5's engine (design
   §4.5, §9.1.2). So S2 scripts the **HEAD/SPIN spun body** (`spun_dialogue`); the GATHER/PEDAL close
   is the legacy regime until S5. The `gather` event (A6) still shapes the SCRIPT (the DP places the
   pre-gather spun bars toward `gather.target_by_voice`), but the pedal RENDER is not rewired here.
   The #0207 pre-cadence chromatic gather is an arc-carrier drive on the pedal/gather path; S2 must
   not break it and does not rewire it (§5.2's "still fires" prediction = a no-regression check).

4. **[verified — CONSTRAINS the wiring] `compose` is at the M008 magnitude grandfather.** `compose`
   (`driver.py:113`) is 36 statements against a 30-statement function cap; it passes only because
   `driver.py` predates the gate (`gitdate.is_new` False). Adding a net statement to `compose` trips
   `baseline.introduced`. So the S2 capture is **net-statement-neutral**: the bare
   `run_register_plan(plan=plan, ...)` (`driver.py:253`, one statement) is replaced by one
   assignment `plan = attach_register_plan(plan=plan, scoring=scoring, brief=brief, tracer=tracer)`
   — `attach_register_plan` (a new `register_driver_step` helper) calls `run_register_plan` and
   returns `dataclasses.replace(plan, register_script=result.script if result else None)`. Statement
   count unchanged. The realized-register trace at SEAM 2 (`all_notes.sort`, now `driver.py:298`, not
   the design's stale 290) is likewise folded into an existing helper on the write path, not added to
   `compose` (§13.5).

5. **[operator ruling owed — Q_scope] Retire the trajectory now, verified against it.** The DP is a
   PREDICTION that it reproduces `figure_register_trajectory`'s four behaviours (design §4.3). S2
   builds the per-bar DP, reads BOTH voices from the script, and tombstones the trajectory
   (`stamp_figure_register` call dead-wired) — but the retirement is GATED on a trace-comparison at
   the first compose (§13.4): the DP's per-bar figure seats must match the trajectory's on seeds 1-24
   (unchanged spans preserved; `|seat-home|` sd 3.4-3.9; seed-23 no `literal_repeat`; #0331/#0333
   seams). Divergence on the delicate marching/swap behaviours is a **hard stop** — re-analyse, do
   not tune. This is the campaign's stop-loss made concrete.

### 13.1 · The threading mechanism (§5.1 item 1) — script via `FormalPlan`, per-bar DP

**Threading — Option A (thread as a parameter), realised via `FormalPlan`.** The renderer receives
`spec` + `plan.harmonic_grid`, but `render_model_body` receives the whole frozen `plan: FormalPlan`
(verified). So: add `register_script: RegisterScript | None = None` to `FormalPlan` (frozen; loaded
type — `domain_form` may import `domain_register`, no cycle: `domain_register` imports only stdlib).
`compose` captures it net-neutrally (13.0.4). `render_model_body` reads `plan.register_script` and
threads it, additive `register_script=None`, down the spun stack: `realize_span` → `spun_span_notes`
→ `render_spun_span` → `_bar_bases`/`fig_register_target`, and into the `spun_dialogue` family for
`approach_midi`. Non-migrated genres and every existing test caller pass None → the legacy path,
byte-unchanged. **Rejected — Option B (stamp onto `GaitVariant.register_targets/bass_targets`):** the
carrier holds only `tuple[int, ...]` targets, NOT the window `(lo,hi)` the second-voice bounding and
the compass proof need; threading the script object carries target AND window and makes
`fig_register_target` a genuine adapter over `RegisterScript.window` (§5.1 row 2). `bass_targets`
(the GaitVariant field) is therefore NOT produced — the walk placement comes from the script
directly; "produce bass_targets at last" (§5.1) is realised as the script's walk-voice window, the
same fact in the authoritative object.

**Per-bar DP (the load-bearing refactor).** S1's `build_dp_spans` emits ONE `DPSpan` per
`FigurationSpec` (multi-bar) → one seat per span → `assemble_script` fills every bar of the span with
that one window. A prelude figuration body is one long span, so the S1 DP does NOT control the
within-span b→b+1 boundary — render re-seats each bar's actual chord root by argmin to the fixed span
target, exactly the octave-flip `figure_register_trajectory` exists to fix. So **S2 refactors
`build_dp_spans` to emit one `DPSpan` per BAR within figuration bodies**, so the DP's per-bar node +
edge cost IS the #0331 state joint cost:
- node cost `|seat - home_seat[voice]|` (+ event target at event bars) ≡ `|m - home|`;
- edge cost `|seat_bar - seat_{bar-1}|` (same voice, adjacent bars) ≡ `|m - prev|`;
- co-equal, integer, RNG-free (D016, A005) — the S1 `solve_placements` already computes exactly this;
  only the SPAN GRANULARITY changes (per-bar nodes), plus per-bar candidates (below). This is GLOBAL
  (Viterbi), which SUBSUMES the trajectory's greedy left-to-right `prev_by_voice` walk and removes
  its one blindness (a locally-best seat cornering the next bar — the #0331 class), design §4.3.

**Per-bar actual-root candidates (the exact space reconciliation).** S1's `voice_candidates` seats
`octave_seats(1, frame_key, ...)` — root_degree hardcoded to TONIC — a fixed reference grid. Render's
`voice_base_pos` seats the ACTUAL per-bar chord root nearest the target. To make the DP seat exactly
what render places (A007, zero-distance winner, no argmin left), S2 wires `grid`+`bar_length` into
the per-bar candidate build (S1 `del grid, bar_length`) and generates candidates from
`octave_seats(_root_degree_in_frame(slot_at(grid, bar)), frame_key, ...)` — the bar's OWN chord root.
Then `BarWindow.target` = the exact chosen root MIDI for that bar, and `fig_register_target` →
`script.window(...).target` gives `voice_base_pos` a zero-distance winner — the trajectory's mechanism
reproduced exactly. `home_seat` stays `voice_candidates`' sounding-centre→root-anchor offset
(reconciled: the seat and the home are both root-anchor). `lo/hi` stay sounding-surface.

### 13.2 · Event-driven placement (§5.2 predicted per case)

The DP's `event_target` (empty at S1 — spans placed at home only) is wired so the classified events
shape placement. Per the prelude's event set (13.0.1):

- **state boundary (no event) ≡ leash retired.** A bar with no event carries only node `|seat-home|`
  + edge `|seat-prev|`. This IS "stationary frame + continuation costs" (§5.2). The home term anchors
  the register (a seat far from home wins only while prev is far from home — the one or two bars a
  line takes to settle), so seam-smoothness cannot buy the wandering register #0244 refused; the
  edge term removes the argmin octave-flip. **Prediction: the Bb_15 b11→12 bass-octave seam (C2→C3)
  becomes a continuation** — voice 1 (the walk/bass, whose target was the constant
  `FIGURATION_LOWER_TARGET_MIDI` and so flipped octaves as the root moved) is now DP-continuous. This
  is the owed-ears defect and the whole premise (#0331's Bob-approved figure patch was ear-insufficient
  because it never touched the walk voice).
- **`DEVELOP_HOME_LIFT` ≡ the `sequence_walk` event's entry.** A develop (marching) span is one
  `sequence_walk` event. Its per-bar `event_target` opens at the frame home lifted by the span's
  opening disposition (`frame.opening` / the ±12 lift: descend +12, ascend −12) and DESCENDS/ascends
  per bar following the harmony (the rosalia re-seats to the chord root each barline — `spun_rosalia`;
  displacement is instalments, not a leap — M4 `sequence_walk` p99 10.2). So the DP places the entry
  high and the body marches down within the reach bound: "opens high, marches down". **Prediction:
  the develop span's opening height and descent reproduce the trajectory's `DEVELOP_HOME_LIFT` +
  marching leash** (verified §13.4).
- **swap suppression (#0333) ≡ the `entry` event in the incoming voice's own home neighbourhood.** A
  carrier swap fires an `entry` event (A2). The incoming voice is ALREADY anchored at ITS OWN frame
  home by the node cost, so the develop-at-swap span opens in the incoming hand's neighbourhood, not
  a register above — #0333 Part 1's suppression falls out of per-voice home anchoring for free. The
  `entry` event's role at the DP is to admit the deliberate register EVENT at the joint (entry bound
  now equals the continuation bound, the physical leap ceiling having been excised) — a hard swap is
  legitimate at a formal joint with material changing hands (Bob Q3). **Prediction: no swap re-states the
  +12 lift in the incoming hand** (§5.2 "swap suppression ≡ entry event in the incoming voice's
  neighbourhood").
- **#0331 joint cost ≡ the DP at one boundary** — the co-equal node+edge cost above, now GLOBAL.
- **`gather` (A6) ≡ the close lead-in target.** The gather event pulls the pre-close spun bars toward
  `frame.gather.target_by_voice` (the mined floored bass drop, M5). At S2 the pedal RENDER is legacy
  (13.0.3), so this shapes the SCRIPT's pre-gather bars only; S5 wires the close engine to the walk.

### 13.3 · The render rewiring (exact, over §5.1 against verified state)

| site | change |
|---|---|
| `driver.py:253` | `plan = attach_register_plan(plan=plan, scoring=scoring, brief=brief, tracer=tracer)` — one statement, net-neutral (13.0.4); helper in `register_driver_step` |
| `common/domain_form.py` `FormalPlan` | + `register_script: RegisterScript \| None = None` (frozen field, default None) |
| `register_script_costs.voice_candidates` / `build_dp_spans` | per-BAR `DPSpan`s within figuration bodies; candidates from the bar's actual chord root (`grid`+`bar_length` wired); `event_target` populated per 13.2 |
| `realizer/realize_span.py`, `realize_spun_delegate.py`, `spun_gesture.render_spun_span` | thread `register_script=None` (additive) to `_bar_bases` and the second-voice families |
| `register/span_frame.py::fig_register_target` | thin adapter: `script.window(voice=roles.fig_voice, bar=bar, onset=(bar-1)*bl).target` when script present; the empty-`register_targets` legacy fallback is kept for the non-migrated path until S5's deletion (§5.3) but the prelude never reaches it (assert on a covered bar returning None) |
| `realizer/spun_seat.py::_bar_bases` | `fig_target` ← script (fig voice); `sup_target` ← `script.window(voice=roles.walk_voice, bar).target` (the walk placement, "bass_targets at last"); the develop-span assert (`spun_seat.py:135-142`) checks the SCRIPT covers the bar, not `register_targets` |
| `realizer/spun_dialogue.py::approach_midi` | ← `script.window(voice=<incoming fig_voice>, bar=entry_bar).target` (the next entry's script target) |
| second-voice families (`spun_support`/`spun_peer`/`spun_suspension`; `spun_parallel` tracks) + weave envelope | candidate scan bounded to the walk voice's `script.window(...).(lo,hi)` (replacing the full-compass `_SUPPORT_OCTAVES`/`_PEER_BAND` clamp); interior ranking untouched. `spun_parallel` has no seat of its own — its window is the FIGURE's scripted window (it tracks the figure at a 6th); `_seam_shift`/`_seat_shadow` stay until S5 (§5.3, per-note within-bar contour not covered by a per-bar window) |
| `planner/figure_register_trajectory.py` | tombstoned: `stamp_figure_register`'s callers (`device_schedule_model`, `prelude_arch`) stop calling it; the module stays behind `assert False, "figure_register_trajectory retired by register_authority S2; resurrection is a bug"` at its entry (§2.4); §5 deletion at S5's opening |

### 13.4 · The verification (predict → one confirming compose → hard-stop)

The trajectory-retirement is gated, not assumed. First compose of the standard battery (`baseline-S2`
captured FIRST, §2.5), then the `.trace` REGISTER table read against the prediction, per case:
- **figure unchanged-span preservation**: the DP's per-bar figure seats match the trajectory's on the
  state spans of seeds 1-24 (read R2 lines vs the `baseline-S0` trace); divergence > 0 on a non-event
  bar is a hard stop.
- **`|seat-home|` sd within 3.4-3.9** per voice (the home-spread guard, §11 prediction 4).
- **seed-23 no `literal_repeat`** (the rosalia-lock regression fixture — the co-equal home term must
  not let the register lock onto prev).
- **marching**: the develop spans open at the lift and march (not a per-bar argmin).
- **#0207 pre-cadence chromatic gather still fires**, its summit admitted by the `gather` event.
- Then the checker (E010, per `expected_faults.yaml`), Bob, operator ear incl. FINALS + the
  batch-distinctness ranking of 4 seeds (§5.4). A surprising trace or a follow-on fault is a full
  stop (`way_of_working.md`) — the design/analysis was wrong, re-analyse, never a knob.

### 13.5 · The ladder, the deferred S1 items, cross-regime boundaries, owed rulings

- **Ladder LIVE (§4.4b, §9.1.3).** `validate_register_plan`'s PRELUDE-path rows promote report-only →
  throwing (`report_only=False` for the prelude regime); `apply_ladder` runs on any violation. Rungs 2
  (relax the seam as an entry → it becomes an `entry` event, carriage `breath`, relaxing its reach; no rest is
  written) and 4 (shorten/re-step the
  walk → trim the candidate set) are made real over the S1 scaffolds. Per-stage firing rate reported
  as ONE number at the gate (§2.10; §11.7 predicts rung 2 < ~5%, refusal < ~2%).
- **Realized-register trace (design §12 risk 1).** `trace_realized_register` (built+tested, unwired at
  S1) called at SEAM 2 (`all_notes.sort`, `driver.py:298`) — folded into an existing write-path helper,
  NOT added to `compose` (M008, 13.0.4). Diagnostics only; the drift-within-window observable.
  (Wired 2026-09-15: `driver_pipeline._gate_and_score` calls it on the final stream, reading the
  script `attach_register_plan` carries on `FormalPlan.register_script`; the canon path carries none.)
- **Audition-gate E010 amendment (§2.6).** A `checker.audition_gate` amendment consults a new
  defensive `expected_faults.yaml` loader (none exists — verified); classes a later stage OWNS pass,
  all others still refuse; E007 reject fixture (an unlisted class still refuses); the ruling written
  into `laws.md` E010 in the SAME commit; `expected_faults.yaml` gains the S2 rows
  (`path: prelude, authority: script, expected: []`; `path: imitative, authority: legacy,
  expected: [physical_leap], owner: S4`). §10 manifest gains the loader row.
- **Cross-regime boundaries S2 creates (§2.9).** (a) prelude spun body = `script`; its GATHER/PEDAL
  close + final cadence = `legacy` until S5 (the seam is the last spun bar → first pedal bar —
  advisory in the ledger, the legacy tail imported as a boundary constant). (b) every OTHER genre
  (imitative, gait, periodic, arioso, dance) = `legacy` (script None). The trace's regime tag is the
  observable.
- **Operator rulings (obtained 2026-08-27, this session):**
  - **(Q1) THROW at S2 — promote-as-you-go.** `validate_register_plan`'s prelude-path rows gate the
    plan: a plan whose seams cannot be proved after `apply_ladder` refuses at plan time (named L030).
    So the S2 landing carries a real plan-time gate on the prelude regime; the DP+ladder must produce
    a provable plan for every prelude seed 1-24 (a surviving violation is a hard stop, re-analyse).
  - **(Q2) Audition-gate E010 amendment lands at S2** (S1 ruling §12.0.4, unchanged).
  - **(Q3) AUDITS FIRST.** The M4 Bob-consult (echo-vs-slack for the 5.36% UNCLASSIFIED + the
    weak type-separation) AND the gold audits (M4 ~50-boundary; M2 ≥0.90-precision entry) land and
    the event-enum + per-type reach bounds FREEZE **before** the event-driven placement is wired.
    So S2 SPLITS: **S2-pre** (the S0-completion audits + freeze, §13.6) precedes **S2-build** (the
    per-bar DP + event targets + render reads + trajectory retirement). The state-bar wandering fix
    does not depend on the enum, but the `sequence_walk`/`entry`/`gather` event TARGETS — hence the
    develop/marching reproduction and the trajectory retirement — do, so the whole build waits on the
    freeze per the ruling.
  - **(Q_scope, 13.0.5)** retire the trajectory now (full S2, verified §13.4) — confirmed intent.

### 13.6 · S2-pre — the owed S0-completion audits (operator ruling Q3, audits-first)

Before any event-driven placement, complete the PROVISIONAL S0 instruments (measurements §11.8's
FILED PROVISIONAL M2/M4) and freeze the enum + reach bounds:
1. **M4 gold audit** — hand-audit the ~50-boundary gold sample the tool emits (`--gold`), scoring the
   event classifier (continuation/entry/sequence_walk/gather) against a corpus reading; report
   precision against a pre-committed floor. Blocks the reach-bound freeze.
2. **M2 gold audit** — hand-audit the ~30-entry gold sample against a pre-committed ≥0.90 precision
   floor (the breath/entry-displacement detector); + cadence-proximity stratification (#12). Blocks
   the entry-displacement split freeze.
3. **Bob consult (echo vs slack)** — the 5.36% UNCLASSIFIED (continuation beyond the Tukey fence) and
   the weak type-separation (p=0.176) survive the harmonic-root detector; ask Bob whether the residue
   is an `echo` event (±12 literal restatement — terrace-as-notes, BWV 831/Italian Concerto) or
   residual slack. His verdict decides the enum: a 5-event freeze (slack) or a 6th `echo` entry.
4. **Freeze** — record the frozen enum + per-type reach bounds in §11.8 (a new operator ruling lifts
   the PROVISIONAL flag), then S2-build proceeds on frozen numbers.

### 13.7 · S2 REVISED — script the WALK voice, keep the figure trajectory (GOVERNING)

**Why revised.** The adversarial pre-mortem (three independent skeptics, results in the session
record) returned: (1) **retiring the figure trajectory via the co-equal DP — REFUTED**, four concrete
divergences each re-introducing an ear-refused fault: marching drifts DOWN (the co-equal sum breaks
ties downward where the trajectory's hard leash `|m-home|<=7` + home-first excludes the octave-down
seat — #0244); "opens high marches down" collapses (the un-lifted home penalises every high bar → the
global optimum sits the descend span low — the 2026-07-15 ruling); #0333 swap-suppression is
unexpressible by a static register-free event schedule (it needs sequential `prev_carrier` state);
seed-23's literal-loop lock is WORSE under a global edge-sum minimiser. (2) **the frame's walk-voice
fix — SURVIVED**: voice 1 anchored at its ~53 home cannot pick the C2 octave-drop, and every
divergence is about the *marching FIGURE* — **the walk/support voice is never marching**, so the
co-equal cost is sound for it. (3) threading — SURVIVED. **Operator ruling 2026-08-27: script the
WALK voice; keep the figure trajectory.**

**Scope.** The register authority takes over the **walk/support voice** (the slow line — never the
marching figure); the **figure keeps `figure_register_trajectory`** (its marching/lift/#0333 swap
are ear-tuned and the DP cannot reproduce them). Additive: nothing the figure does is replaced. S1's
frame + script + ledger are WIRED (for the walk voice) — S1 is not a dark corpse. The trajectory is
NOT tombstoned; §5.3's deletions do not run at S2.

**Q3 (audits-first) is MOOT for this scope.** The walk voice is non-marching → it uses the state
joint cost `|seat-home|+|seat-prev|` with NO event target (the event enum drives the *figure's*
sequence_walk/entry, which S2 no longer wires). The M4 event-enum freeze therefore does not gate the
walk-voice fix. The M4/M2 gold audits + Bob consult remain owed S0-completion (kept for whenever the
figure path is attempted), but they no longer block S2. The ledger's WALK-voice seams are
predominantly `continuation` (trusted M4 p99 13.2, n=24930) with `entry` at swaps and `gather` at the
close — trusted/robust-default bounds, no provisional-number dependency.

**Mechanism (transcription contract).**
1. **Per-bar DP, walk voice read.** Refactor `register_script_costs`/`register_script_solve` to place
   PER BAR within figuration bodies (wire `grid`+`bar_length`, S1's `del`; candidates from the bar's
   actual chord root `_root_degree_in_frame(slot_at(grid, bar))`; node `|seat-home_seat[voice]|`, edge
   `|seat_bar-seat_{bar-1}|`). The DP's voices are INDEPENDENT threads (S1's cost factorises per voice
   — no cross-voice term), so the figure thread's placement is computed but UNUSED (the trajectory is
   authoritative for the figure) and its divergences cannot corrupt the walk thread. `event_target`
   stays empty for the walk (non-marching) — NO event wiring at S2. `home_seat[walk]` = the frame's
   walk-voice home (the band-conditioned quantile draw), converted sounding-centre→seat.
2. **Threading** per §13.1 (script on `FormalPlan`, `attach_register_plan` net-neutral, additive
   `register_script=None` through the spun stack) — UNCHANGED.
3. **Render read (the ONE figure-side change is NOT made).** `fig_register_target` stays reading the
   trajectory's `register_targets` (figure UNCHANGED, no adapter, no tombstone). Only
   `spun_seat._bar_bases`'s `sup_target` changes: `roles.walk_target + (0|_BASS_LED_SUPPORT_LIFT)` →
   `script.window(voice=roles.walk_voice, bar=bar).target`. `_support_octave` still runs (clears the
   figure; disjoint homes make it a safety no-op). The second-voice families' `base_pos` is then the
   scripted seat; candidate bounding to the walk window `(lo,hi)` is applied (interior ranking
   untouched). `spun_dialogue.approach_midi` and the develop-span assert stay on `register_targets`
   (figure regime, unchanged). `stamp_figure_register` still runs (figure trajectory KEPT).
4. **Ledger scoped to the walk voice (THROW, Q1).** `validate_register_plan` gates the WALK-voice
   rows (script regime) — `report_only=False` for the walk; the figure rows stay report-only (legacy
   regime, trajectory-owned). `apply_ladder` runs on a walk violation. The walk is home-anchored +
   continuous, so violations should be rare; a surviving one after the ladder is a hard stop.
5. **Governance:** realized-register trace at SEAM 2 (walk delta observable); audition-gate E010
   amendment + `expected_faults.yaml` (`path: prelude, authority: script` names the WALK voice;
   the figure stays legacy) + laws.md E010 edit (Q2, lands at S2). Regime tag: walk = `script`,
   figure + pedal close + all other genres = `legacy`.

**The ear-change to watch (agent-2 flag).** The bass-led walk (upper voice) moves from the ear-tuned
`walk_target+lift` = ~76 to the frame home ~70 (still a genuine upper register, ~17 st over the
bass-led figure); the soprano-led walk 52→~53 is negligible. This is the S2 gate's ear question. If
the operator's ear rejects the frame home for the walk, the fallback is to anchor the walk DP at the
ear-tuned `walk_target(+lift)` instead of the frame home — keeping the register, adding only the
continuity that fixes the flip (a one-line home source swap, no structural change). *(Taken: §13.8
item 2 anchors the walk at the ear-tuned home. Since the N-voice parts core's K4 that home is the planned
texture's principal seat target, `register_script_costs.walk_home_centre(spec)`, the same 52 / 76 from
the Form's seat-target data -- `nvoice_parts.md` §3.3.)*

**S2 predictions (revised, verified at the gate).** Bb_15 b11→12 bass seam becomes a continuation
(the walk no longer argmin-flips); the figure is byte-identical to baseline-S0 (trajectory untouched
— verify via the trace/notes on the figure voice); per-voice |seat-home| sd for the WALK within the
corpus band; distinctness preserved (frame mode-conditioned draw); #0207 gather + finals unaffected
(pedal close legacy). A figure-voice change is a wiring bug (the figure must not move).

### 13.8 · Build outcome (2026-08-27, worktree s/register-s2)

Built and verified on the distinctness set (Bb seeds 1, 8, 15, 23). Decisions the build settled,
against the pre-S2 baseline (main checkout @bf453a4b):

1. **Threading = Option B (the carrier), not the script object.** The renderer receives `spec`, not
   the plan, so `attach_register_plan` (the net-neutral `driver.py:253` swap) stamps the walk voice's
   per-bar SEAT onto a DEDICATED `GaitVariant.walk_targets` and the per-bar WINDOW onto
   `GaitVariant.walk_window` (`domain_plan.py`) — a dedicated pair, NOT the gait `bass_targets` (Chaz
   S2 review: `melody_skeleton` reads `bass_targets` on the surface/periodic path with a different
   contract; overloading it would seat a future figuration+surface genre's bass at MIDI 0).
   `spun_seat._bar_bases` reads `walk_targets` for the support's `sup_target` (asserting a scripted
   spun bar is covered, never seat at 0), and the moving peer prefers `walk_window` as a ranked key
   (2b). One render seam changed (`_bar_bases` `sup_target`); the figure path is untouched.
   *(Since prelude_voices.md S1.0 C14 the pair is ONE voice-keyed lane door, `GaitVariant.lanes`
   (voice -> (bar, chord window) -> `WindowLane`), written by `planner/register_lanes.py` and read by
   `register.support_seat.support_target` and the moving peer per chord window; the dedicated-field
   rule and the never-seat-at-0 refusal stand. Since prelude_voices.md S1.1a every spun-path genre is
   on the plan -- prelude_arch declares `register_slice: preludes` -- so the plan-less regime is
   RETIRED: a spun span with no lane door is refused by the seat and the peer, never seated on
   `walk_target` + lift.)*
2. **The DP places ONLY the walk voice** -- at every N (KB3.8a.2's JOINT secondary nodes went with KB3's dark code,
   deleted 2026-10-07; the runner is never placed) -- (`register_script_costs_spans.figuration_bars`), per bar, at the
   walk's EAR-TUNED home (`walk_target` + the bass-led lift — operator ruling: the frame's per-voice
   home is the FIGURE home and sits the bass-led walk too low to clear the figure; and placing the
   unused figure thread edge-couples its seat into the walk's, dragging the bass-led walk off its
   home). Placing only the walk gives ROLE-based continuity for free: the DP's edge couples bars that
   share the walk's voice INDEX (continuous WITHIN a carrier-tenure = the flip fix), and drops at a
   carrier swap (the walk changes index → the incoming walk seats at its own ear-tuned home = the
   deliberate swap register event). `grid`+`bar_length` wired for per-bar actual-root candidates.
   *(Since the N-voice parts core's K4 the same home is read off the planned texture:
   `register_script_costs.walk_home_centre(spec)` is the texture's PRINCIPAL seat target, the Form's
   target plus its `principal_lift` when the walk sits above the runner (`register.span_frame.seat_target`,
   `data/seat_targets/ear_approved_2v.yaml`: 52 under a top runner, 64 + 12 = 76 under a bass runner --
   `nvoice_parts.md` §3.3). `SpanRoles.walk_target` and the constant are gone; every value is unchanged.)*

2b. **The peer window is a RANKED PREFERENCE, not a hard bound** (`spun_peer._ranked_peer_positions`
   `in_window` key, threaded via `spun_dialogue`). The first cut hard-narrowed the peer's compass to
   `bass_window`, which EMPTIED the parallel-veto's candidate set → `parallel_perfect` ERRORS on
   seeds 2/5 and an `exposed_second` on seed 8 (the coupled-space signal). The fix is the #0278
   pattern: `in_window` ranks UNDER the safety keys (a consonant strong beat, clear of the figure)
   and OVER the melodic line, so the peer stays in the planned register (the Bb_15 seam) BUT
   `_first_parallel_free` still walks OUT of it when every in-window candidate parallels (a wider
   leap beats a parallel). `window=None` off the scripted path → the key is a constant → byte-identical.
   *(Until S1.1a, which retired the unscripted spun path: `window` is required, the lane's bounds.)*
   Since prelude_voices.md S1.0 C30 a `rub` key sits between the safety keys and `in_window`: a note a
   semitone off any figure note sounding while it sounds (`spun_vertical.semitone_rub_pcs` -- struck
   with it or struck under it while it is held) ranks below every note that is not, so the window can
   no longer hold the peer where the figure's inner strand steps across it.
   *(Since the N-voice parts core's M1w the peer is solved per span (`figure_memory.md` S4.2 "M1w"): the lane is
   the solve's `lane` tier on SKELETON notes only, still under the safety tiers; fill notes may leave it; and an
   upper peer is capped at its part's planned apex, hard.)*
3. **Frame mode-split recalibrated** (`register_frame_quantile._MODE_SPLIT_MIN_ST` 3.0→2.0): the
   design's 3.0 floor was the upper voice's 5 st lute/harpsichord valley; the BASS valley is 2.1 st
   (lute BWV 995/997/998/999 basses at 43.8-45.1), so 3.0 silently pooled them. 2.0 splits the bass
   (2.14) and stays below the invention-lower 1.6 st widest gap (no spurious split). NOT load-bearing
   for the ear-tuned walk (which no longer reads the frame home) but corrects the traced frame.
4. `BASS_LED_SUPPORT_LIFT` promoted `spun_seat`-private → `common/constants_figuration` (L002), read
   by both the DP walk home and the legacy seat fallback (A007). *(The legacy seat fallback was deleted
   at prelude_voices.md S1.1a; the DP walk home is its one engine reader. At the N-voice parts core's K4
   the constant was deleted: the lift is the seat-target file's `principal_lift`, applied by
   `register.span_frame.seat_target` -- `nvoice_parts.md` §3.3.)*

**Verified (full Bb battery, seeds 1-24 vs the pre-S2 baseline):** EVERY seed matches the baseline
error+warning count EXACTLY — S2 introduces NO new error or warning on any of the 24 preludes. The
FIGURE voice is BYTE-IDENTICAL to the baseline on every seed (trajectory fully preserved, across
carrier swaps). The Bb_15 b11→12 owed-ears seam is a continuation (baseline C2→C3 +12 → S2
A#2→C3 +2; the peer stays in-window, no octave escape). The bass-led walk clears the figure
(seed 8 bar 9: the baseline-clash class gone, walk lifts to F5). The Q1 ledger throw refuses NO seed
(the walk plan is provable on all 24). The ladder fires 0 times. Cross-genre: invention C/1 matches
baseline (0 err/7 warn); duetto/1 crashes on baseline too (pre-existing, not S2). M008 clean (new
register modules within cap; touched render functions ≤ 28 statements). Register + spun tests green.

**OPERATOR EAR — PASS (2026-08-27, Bb 1/8/15/23 .mid, hard-window build):** "1,8,15,23 remain
different" (distinctness PRESERVED); "Bb_15 b11→12 good" (the owed-ears seam FIXED to the ear —
confirms the premise); "Bb_8 b21 residual is novel but not bad". The soft-window build (2b) then
REMOVED that residual (seed 8 now matches baseline) while keeping the seam fix — strictly better than
what the ear approved, so the pass carries and improves. The walk-voice fix is ear-approved.

**Done for commit:** Q1 throw wired (figuration path gates, imitative dark; 0 refusals on Bb 1-24);
register + wiring + ladder tests updated for the per-bar walk-only DP (green); M008 measured clean.

**Chaz architectural review — SOUND-WITH-NOTES (none blocking).** Clean: plan/render separation
(renderer reads only the stamped carrier, zero script-module imports), canonical `replace` threading,
off-path byte-inertness (`in_window`/`window` default to constant 0/None), no L001/L025/A005; the
`BASS_LED_SUPPORT_LIFT` promotion fixed a latent A007. Note 1 (carrier overloading) + Note 2
(0-sentinel) APPLIED before commit: `bass_targets`/`bass_window` → dedicated `walk_targets`/
`walk_window`, and the spun seat asserts a scripted spun bar is covered (never seats at 0). Note 3
(the frame walk-home is now cosmetic for placement — the DP uses the ear-tuned home, the frame feeds
only ledger/trace/dark-imitative) is the documented §13.7 tension, accepted under the operator ear
PASS; the frame is over-built relative to what the render consumes (follow-on work if the ear ever
rejects the ear-tuned home). The rename is a pure refactor (byte-identical output, verified).

**DEFERRED (governance, no trigger at the revised scope — noted, not blocking):** the realized-column
trace (design §12 risk 1, diagnostic; needs the script threaded to the write path, more than the
net-neutral compose budget allows cheaply) and the audition-gate E010 amendment + `expected_faults`
loader — the revised S2 produces NO expected error fault (all 24 preludes clean, the imitative path
is unmigrated/dark), so §2.6's trigger ("the first stage that produces an expected fault") has not
fired; both land with the first stage that migrates a path carrying an expected fault. `laws.md` E010
unchanged (no amendment yet). Still owed at THIS commit: full battery rendered to `baseline-S2\`;
Bob→Chaz; log; operator approval.

### 13.9 · S5 Phase 1 — the close register handover (build outcome, 2026-08-27, worktree s/register-s5-close)

**§6 (S5) is re-scoped; step 1's target was wrong.** An understand pass verified §6.1/§4.5 against
the tree: they instruct S5 to "wire the existing `src/close/close_context.py` (built, tested,
uncalled)" as the register handover. That identification is **incorrect** — `close_context.py` is
`resolve_bar_context`, the RHYTHM motion-rate bar-context resolver from the *planner_authority*
campaign; it carries no realized tail and no gather API, and its test file tests rhythm multipliers,
not register. The register handover object §4.5 describes (realized tail + gather → seated close)
**did not exist anywhere in the tree.** The design's own §9.1 lists `close_context` "narrated-as-wired
by an assert while called only by tests" as a *corpse pattern the campaign exists to break* — so
wiring it would have been the very anti-pattern §9.1 forbids. **S5 BUILDS the handover; it does not
wire a corpse.** (§6.1's wording and §4.5's "wire the engine that already exists" are corrected in
`register_authority.md` §4.5 in this same commit; doc-drift.)

**What Phase 1 builds (the register close handover).** The retrieved final was seated from the
INSTRUMENT COMPASS alone (`cadence_gesture_render._octave_shift` grounded the top line at
`top_floor`), blind to the body and to `frame.gather`. Phase 1 seats it toward the frame's gather
register instead:
- `CadenceSpec.gather_target: dict[int,int] | None` (new field, default None) carries the frame's
  per-voice gather target (SOUNDING-CENTRE MIDI, part-index keys).
- `register_driver_step._stamp_close_handover` (planner) stamps it onto the final RETRIEVED cadence
  from the plan's frame (`plan.register_frame.gather.target_by_voice`, drawn in formal_planner since
  prelude_voices.md S1.0 C8), before the lane stamp and before the figuration-path gate -- the invention,
  which scripts no figuration, gets it too. A
  no-op on a template final or when the frame omits an outer voice (any seated part, `scoring.assignments`, since
  prelude_voices.md S1.0 C17, where the shift also became the MEAN over every line); byte-inert on every
  other genre.
- `_octave_shift`, given a gather target, chooses the whole-gesture octave that centres the resolving
  sonority on the per-voice targets (the gesture's internal spacing is Bach's and fixed, so one shift
  serves both voices), then applies two RAISE-only safeties: bass never below its floor, soprano never
  below `top_floor` (finding 0316 preserved). Given no target (S1/legacy/non-prelude) the former
  compass-floor rule stands, byte-identical.
- Plan/render separation kept: the renderer reads the stamped `CadenceSpec.gather_target`, never a
  frame/script module (wiring test green). Deterministic (A005; the gather target is a seeded draw).

**Phase 1b -- the BOUND the gather target cannot express (#0417, 2026-09-21).** The gather is a
CENTRE-relative marginal (`mine_register_m5.VoiceM5.final_rel_home`: the close bar's centre against
the body bars' mean), so a close can land exactly on it and still speak far below a floor the body
never broke -- measured at +12 on `praeludium C/2` and +9 on `praeludium Bb/1003` and
`prelude C/1000`, against a corpus whose close goes under at all in 10 movements of 82 and by at
most +7. A marginal cannot reproduce a joint fact. So the seat gains a WINDOW beside its target:
- `CadenceSpec.body_floor: int | None` (new field, default None) carries the lowest per-bar window
  low the solved script gives the LOWER voice over bars 1..`body_bars` -- the plan's own statement
  of the register the piece lived in. Stamped by `_stamp_close_handover` beside `gather_target`,
  for a retrieved final only; None wherever no script was solved (duetto, sinfonia). *(Since the
  parts core's K6 the voice is the formation's FOUNDATION, `Formation.foundation()`, never the
  register-low seat; `nvoice_parts.md` S39.)*
- `final_seat.floored_compasses` raises the BOTTOM line's compass low *(the last compass of the
  close order, the foundation's, K6)* to
  `body_floor - _CLOSE_UNDER_FLOOR_MAX` (7, the corpus maximum), and `render_retrieved` hands that
  window to `_octave_shift`. The legal seat set becomes the seats that respect the body's floor;
  `nearest_seat` still takes the one nearest the gather-chosen shift, so **a close already inside
  the window keeps the seat it has** -- 14 of 17 pieces byte-identical, the 3 offenders each moved
  one octave to `under_floor` 0 / -3 / -3.
- No floored seat means the drawn gesture cannot be deployed in this body: `render_retrieved`
  throws (L030, "certify what you deploy"). The DRAW cannot pre-empt it -- the final is drawn
  before the register plan exists (#0346: its span sizes the body) -- which is exactly why the
  refusal is stated here and names that circularity.

**Deviation from §6.2/§6.3 (recorded).** Phase 1 is an OCTAVE-SEAT toward the gather, NOT the
variant-admission of §6.3 (re-draw `draw_retrieved_final` filtered by the final seam's reach row via
the `cell_seats_spans` pattern). The octave-seat is the minimal mechanism that reaches the goal
(seat toward the gather register); variant-admission + the reach-row filter are deferred — they are
only needed where no octave of the drawn variant is legal, and no such case arises on Bb 1–24
(zero refusals, zero new faults). `reseat_cadence_seams` was NOT deleted here (§6.4 deferred): its
retrieved-final early-return was then moot for the seat, but template finals still used it. *(Since
2026-08-31 it is gone: `driver_cadence_reseat.py` was deleted with the per-instrument leap ceiling,
commit c87fa7b3f.)*

**Results (Bb prelude, seeds 1–24, mechanical).** 15 of 24 closes change; **all 24 match the
pre-stage baseline's error+warning counts exactly (zero regression)**; the FIGURE + walk body is
byte-identical every seed (only the final cadence seat moves; git-archive A/B); the sole warning that
exists (`bar_shape_repeat`, a body warning) is unchanged in kind and location. The change is a
consistent one-octave RAISE of the close toward the gather register — correcting closes the
compass-floor rule seated an octave too low (e.g. seed 8/12/13/20: top A#3→A#4, bass into home−7),
and on the already-high seed 22 raising the soprano to A#5. 12 new tests (`close_handover_register_test.py`)
+ the touched-path regression set green; lawcheck clean; M008 measured directly
(register_driver_step 72/80, `_stamp_close_handover` 13/30; cadence_gesture_render 48/80,
`_octave_shift` 15/30, `render_retrieved` 28/30).

**Operator ear — ACCEPTED (2026-08-27, A/B seeds 8/12/22, `.mid`).** Verdict **keep-as-is**: the
octave-raise is fit to the ear, including seed 22 at A#5. The averaging seat stands; the Bob
"floor-the-top" refinement was offered and declined.

**Deferred (noted, not blocking).** Phase 2 — the lead-in gather WALK over the close bars (the drop
as a prepared conclusion, not an ambush; §6.2's true "flow into the cadence"), re-scope with the
operator first. Also deferred: the variant-admission reach-row filter (§6.3); the physical deletion
of `reseat_cadence_seams` (§6.4; done 2026-08-31, commit c87fa7b3f); and the pre-existing dead close scaffolding the understand pass
surfaced — `CloseShape.dominant_upper` (parsed, unread), `FormalPlan.close_plan` (set, unread; since
#0346 no longer set at plan time either — its two length consumers read the final's own span), and
the dangling `close_harmony`/`close_handover`/`CLOSE_TAIL_BARS` references — wire-or-delete, its own
housekeeping.

### 13.10 · S5 Phase 2 — the lead-in gather WALK (E001 paper design; APPROVED 2026-08-27 — BUILT & SHELVED, see §13.11)

> **SHELVED 2026-08-28 (§13.11): the walk-bass descent is unrealizable** — where safe (low-opening
> gestures) the pre-cadence bass is TACET (D.solo) or figure-clearance-pinned so it does not render;
> where it renders it is counterproductive (up-leap into a high-opening gesture). The paper design
> below is kept for the record; read §13.11 for the build finding and the corrected mechanism notes.

**Goal.** Make the final's bass-drop a prepared **conclusion, not an ambush** (Bob Q4): over the
lead-in bars the walk/support voice **descends toward the gather register**, so the body arrives at
the close's low register instead of stepping to it at the barline. This is §6.2's true "flow into
the cadence" and the last untouched part of the owed-ears verdict ("endings — almost none flow").

**Approved scope (operator ruling 2026-08-27): LAST 3 BODY BARS, ALWAYS.** The descent applies over
the last `CLOSE_LEAD_IN_BARS` (=3) figuration/body bars before the retrieved final, on every prelude
where the walk voice is the bass — NOT window-gated (the corpus close-run is ~30% of pieces; median
close = 1 bar) and NOT ambush-gated. The lead-in is the last three BODY bars (always present), never
the reserved cadence bars.

**The gap over Phase 1.** Phase 1 (§13.9) placed the final's OCTAVE toward the gather; the body still
runs at the ear-tuned walk home and steps to that register at the barline. Phase 2 walks the body
down to meet it.

**Mechanism (S2-consistent — extends the walk DP, no new render path).**
1. **Consume the inert `gather` event.** The `RegisterEvent(kind="gather")` is classified since S1 but
   pulls nothing: `DPSpan.event_target` is populated by no code (understand-pass finding). Phase 2 is
   the first consumer. Re-key the gather target to the last 3 SPUN body bars (the event today fires at
   the first `is_dominant_prep` slot within `CLOSE_LEAD_IN_BARS` of the end, which can land in the
   reserved cadence region where the walk is TACET — apply the target to the last three bars that
   carry a walk span, not to the reserved bars).
2. **Descending per-bar target.** Over those 3 bars the walk voice's DP node target transitions from
   its ear-tuned home to `frame.gather.target_by_voice[walk_voice]` — a smooth descent (corpus slope
   ≈ −2.17 st/bar; "instalments, not a leap"). The DP's edge-continuity cost interpolates; set the
   per-bar home target descending (home → mid → gather) so the placed walk is a walk, not a step.
3. **Threading unchanged.** Reuses `walk_targets`/`walk_window` (`attach_register_plan`; the lane door
   `GaitVariant.lanes` since prelude_voices.md S1.0 C14); the renderer reads the stamped carrier;
   byte-inert off the prelude/figuration path.

**Corpus grounding.** Slope −2.17 st/bar; bass floor −5.7 (corpus) / −6.2 (prelude) below home is the
destination; the voices SPREAD at the close (bass drops ~6, treble ~2.5) — the descent pulls the
WALK voice only. Close length median 1 bar → the lead-in is the last 3 BODY bars, always available.

**What the goal requires that this design does NOT address (the honest limits).**
1. **Voice-role limit.** The walk is the bass only on SOPRANO-LED spans. On BASS-LED spans the bass IS
   the figure (S2-protected, `figure_register_trajectory`) — Phase 2 must NOT touch it. Design
   decision: script the descent on the walk voice where `walk == bass`; where the bass is the figure,
   rely on the figure's own trajectory into the close (do not reopen the S2 boundary). So the prepared
   descent is not universal even at "always" scope — it is "always, where the bass is walkable."
2. **The walk prepares, the final completes.** Phase 1 seats the final toward the gather (~home−6),
   but Bach's wide gesture can drop the final's bass further (seed 1: final bass 34 vs gather 51). So
   the walk descends to ~gather, then the retrieved final completes the octave-plus signature drop.
   That is arguably correct (prepare, then the idiomatic drop) — but the walk does NOT reach the
   final's actual floor; it reaches the gather target. Verify by ear this reads as one gesture.
3. **The texture seam is inherent, not closed.** Even with a flowing register, the last body note
   (figuration) → the retrieved final's first note (Bach gesture) is a TEXTURE change. Phase 2 gets
   the REGISTER flowing; the figuration→gesture texture seam is a property of the retrieved-final
   architecture and is out of scope.
4. **Treble spread is emergent, not enforced.** Pulling only the walk down leaves the figure (often
   the treble on soprano-led spans) at its trajectory → the voices spread. Verify the figure does not
   also descend at the close (it should not — the trajectory is unchanged).

**Gate (§6.5).** Full operator evening — finals across seeds; A/B baseline-Phase1 vs Phase2 on the
changed seeds; the ear judges whether the descent makes the ending flow. Expect FEWER changed seeds
than Phase 1 (many bodies already descend into the close, e.g. seed 1's walk 41→41→34 — Phase 2 only
bites where they do not).

**Coupled-space risk (E006).** S2 tripped the coupled-space signal 3× (a hard window bound spawned
`parallel_perfect`). Pulling the walk down at the close may spawn D013 parallels or a `physical_leap`
at the walk-figure interaction or the last-body→final seam; use the S2 SOFT-window approach and STOP
on any new fault (even a warning).

**Still deferred after Phase 2.** Variant-admission reach filter (§6.3); `reseat_cadence_seams`
delete (§6.4; done 2026-08-31, commit c87fa7b3f); dead close scaffolding (`task_da2c4e9a`); the retrieved-final texture seam.

### 13.11 · S5 Phase 2 — SHELVED: the walk-bass descent is unrealizable (build finding, 2026-08-28)

**Verdict (operator ruling 2026-08-28): SHELVE the walk-bass descent; code reverted to the
committed design @a3a53dad; direction to be reconsidered.** Built on worktree `s/register-s5-phase2`,
verified against the Phase-1 baseline (Bb 1–24, mechanical), and found structurally unable to reach
its goal. The build was correct where it could be measured, and the analysis is the deliverable.

**What was built and settled (kept for the record).**
- The descent is a per-bar descending `home_seat` on the last `CLOSE_LEAD_IN_BARS` walk-bearing spun
  bars — NOT the design's `DPSpan.event_target`. `event_target` is ADDITIVE in the node cost
  (`register_script_solve._span_value`: `|seat-home| + |seat-event|`), a SECOND anchor on top of
  home; populating it while home stays fixed cannot move the node target, and duplicating both would
  be a 2:1 node:edge weight (D016). The only co-equal, goal-shaped encoding is a retargeted home. So
  §13.10 item 1 ("consume the inert event_target") is CORRECTED: the field stays inert; item 2 ("the
  node target transitions from home to gather") is what governs.
- The gather RegisterEvent is NOT the trigger: its onset can land in the reserved cadence region
  (§13.10), so the descent bars are computed from the spun figurations, and the event marker stays a
  ledger/trace object (unchanged from S1).

**Finding 1 — octave quantisation makes "a walk, not a step" impossible.** The walk seat is a chord
ROOT at whole octaves (`octave_seats`), so "descend" is a one-octave JUMP, never the corpus-slope
(−2.17 st/bar) gradient §13.10 imagined. A graded home (home→mid→gather) is self-defeating: the early
window bars stay near home, and the S2 continuity edge from those un-dropped bars holds the last bar
up too. Proven at the DP directly (`register_close_descent_test`): graded ⇒ no change; only a FLAT
low target moves the octave — a single-bar step relocated a bar or two earlier, not a gradient.

**Finding 2 — the target was wrong; the seam is body→gesture OPENING, not the gather.** The retrieved
final's bass OPENS at a register that VARIES by seed (F4≈65 on some, ~F2/39–42 on others) and then
drops internally to the low tonic. The seam that governs "flow" is the body's last note → the
gesture's FIRST note. Targeting the GATHER (where the gesture CENTRES/ENDS) widens the up-leap into a
HIGH opening → `physical_leap` on seed 11. Corrected (operator ruling 2026-08-28) to target the
gesture's seated OPENING bass (`retrieved.lo[0]` + the same seat the renderer applies, extracted as
`cadence_gesture_render.retrieved_seat_transpose` — a light §6.3: the walk reads the gesture's fixed
seat, the gesture is NOT re-drawn). Descend-only: a high-opening gesture is left for the body to meet
from home. This removed the fault (seed 11 byte-identical) and restricted the descent to the 3
low-opening seeds (9, 23, 24).

**Finding 3 (DECISIVE) — the pre-cadence bass register is not a free variable of the register plan;
the descent does not RENDER.** The two conditions the descent needs — safe (low-opening) AND
render-realizable — do not overlap:
- Where SAFE (low-opening gestures 9/23/24), the pre-cadence bass is unavailable: seed 9's last body
  device is a `D.solo` (bass TACET — nothing to descend); seed 23's bass sounds but the render's
  `spun_seat._support_octave` PINS its octave by the figure-clearance rule (bass a sixth below the
  high pre-cadence figure) — the planned 41 is unrealizable, only 53 clears, so the target is ignored.
- Where it RENDERS (the bass sounds and clears — the high-LAST-BAR seeds), the gesture opens HIGH, so
  descending is counterproductive (the Finding-2 up-leap).
Net over Bb 1–24: 3 seeds change the SEAT, exactly **1** (seed 24) changes the rendered notes, by 2
lines — inaudible. Zero new faults; byte-identical on 23/24 seeds. The operator heard the identity.

**What it revealed (the useful residue).** The ending's register is owned by the FIGURE trajectory
(S2-protected), the SOLO/GATHERING (which sheds the accompanying voice entirely before the close -- the bass in most pieces, the soprano where the solo is bass-led, #0359), and the CADENCE
GESTURE (Phase 1) — never the support walk. Bob (isolated, no context) named the real ending defect on
seed 9: the final is a bare Bb-octave sixteenth with NO held/broadened tonic — a non-arrival, a
cadence-gesture/duration concern, out of any walk-voice reach. Any future "endings flow" work aims
there, not at the pre-cadence walk. §6.3 variant-admission stays deferred and is NOT needed by this
(now shelved) path.

### 13.12 · The cadence non-arrival — retrieved finals must LAND (build outcome, 2026-08-28, worktree s/register-final-lands)

**Direction A of the post-Phase-2 decision point (`NEXT_CHAT_PROMPT.md`, a session hand-off file no longer in the repository): the cadence gesture's
NON-ARRIVAL.** §13.11 named it (Bob, isolated, seed 9): the retrieved final is a bare Bb-octave
sixteenth with NO held/broadened tonic — the close halts rather than lands. This is a cadence-gesture
/ duration concern (Phase-1 family, the retrieved final), NOT the support walk. Selected and worked
analysis-first under the overnight operator directive (unattended; Bob as the musical oracle).

**Root cause (diagnosis, not a symptom).** The retrieved final is a REAL Bach gesture drawn from the
mined vocabulary (`data/cadences/bach_finals.json`), and `render_retrieved` holds each outer voice's
last note to the barline — so the rendered final-note length REPRODUCES Bach's own final-note duration
in the source movement (the extraction window ends exactly at that note's end; `bl==bar_whole`). The
vocabulary carries a minority of `is_final` cadences that do not ARRIVE: the resolving tonic octave is
held no longer than the running surface (BWV 988/592, a Goldberg variation ending on a single
sixteenth — the last note of the run). `_appropriate` filtered on mode/metre/motion/rooted/distinct/
ambit but NEVER on whether the final broadens, so a non-arrival could be drawn. That is the defect.

**Corpus grounding (the finals ARE mined Bach — read directly, `data/cadences`).** Bach's own finals
overwhelmingly BROADEN: over the 607-final library the min-held resolving sonority (both outer voices
resolved) is >= 1 beat for 83% and >= 2x the surface for 80%; the mode is a half note (2–4 beats). The
non-arrivals cluster precisely at held == 1x the surface subdivision (the running motion passing
straight through the barline). Bach's landed close is a broadened tonic; the run-through is the rare
exception the ear rejects.

**The fix (minimal, additive, corpus-grounded, gesture- and render-preserving).** A draw-time predicate
`_lands(entry, metre, subdivision)` (as built: `_lands(lines, *, metre, subdivision, bars)`): the resolving tonic octave (held to the barline = `bl*bars -
max(hi_last_onset, lo_last_onset)`) must be held STRICTLY LONGER than the piece's running_subdivision —
it must broaden to land. Placed in the draw WALK alongside `_composable_on_grid` and `_two_voice_fit`
(since renamed `_lines_fit`, `src/cadence/cadence_retrieval.py`) (NOT in `_appropriate`), exactly the module's STAMPABILITY pattern: the seed->final map stays stable,
so a piece that already drew a landing final is UNCHANGED and only a would-be non-arrival draw is
redirected to the next landing final. No fallback (L030): a slice with no landing survivor throws with
a clear message, never degrades.

**Prediction, then one confirming compose (way-of-working).** The 3/8-major-sixteenth slice (the Bb
preludes' running metre) has exactly 3 survivors: idx0 BWV 988/579 (held an eighth — lands), idx1 BWV
988/592 (held a sixteenth — the non-arrival), idx2 BWV 972/861 (held a dotted-quarter — lands). Seeds
7/9/10/21 all draw idx1; the walk skips it forward to idx2. PREDICTION: exactly seeds 7,9,10,21 change
(idx1->idx2, sixteenth -> a dotted-quarter Bb-octave held a full 3/8 bar); all 20 other seeds
byte-identical. CONFIRMED exactly on the Bb 1–24 mechanical battery: only 7,9,10,21 changed; each final
went held 0.0625 -> 0.375; bar counts unchanged (body preserved); error+warning counts identical to the
Phase-1 baseline on every one of the 24 (0 new faults). The redirect target was pre-validated: seeds 13
and 23 ALREADY draw idx2 in the baseline and render clean. Cross-slice safety checked: at the realistic
running subdivisions (1/16, 1/8) every drawable slice retains a landing final; the single throw-risk
(major 12/16 at a quarter-note surface) is unreachable by any running brief (base_subdivision default
16; 12/16 implies fast sixteenths) and would in any case be the correct L030 no-fallback throw.

**Gates.** E010 checker: PASS (0 errors on all 24; warning counts unchanged). Targeted tests green
(cadence_retrieval +6 `_lands` tests with must-reject fixtures; cadence-path suite 89 passed). lawcheck
`--new-only` exit 0; M008 measured directly (module ~56 stmts, `_lands` ~5 — under the 80/30 caps).

**Bob — isolated before/after (seed 9, two independent blind reads, neither told anything changed).**
BASELINE: "It does not conclude, it simply stops: a bare B-flat octave, one sixteenth long... an
evaded/weightless cadence — the harmony resolves while the rhythm refuses to... broaden the tonic, hold
the final sonority." FIXED: "it arrives, yes; it does not resolve... a bare B-flat octave... held a
FULL 3/8 bar, then silence." So Bob independently confirms the fix moved the ending from NO ARRIVAL to
IT ARRIVES (held a full bar) — the exact §13.11 defect, resolved on the duration axis.

**Bob's RESIDUAL concern (for the operator's ear — NOT fixed here).** On the fixed version Bob still
calls the close "hollow" for a DIFFERENT reason: the bare, third-less octave and the absence of a
leading tone at the cadence (and, on this specific gesture, a hammered repeated-note penult forming a
passing 9th). Two parts: (1) the bare octave / no third is the STRICT-2-VOICE IDIOM the operator has
chosen — Bach's own 2-voice finals are bare octaves (14/15; `_appropriate` requires the rooted octave
close), and the operator ratified bare-octave closes at Phase 1 (keep-as-is) — so it is authentic, not
a defect. (2) the no-leading-tone / hammered penult is a property of the specific drawn gesture (BWV
972/861) and of a THIN 3/8-major vocabulary (only 3 survivors). Whether a fuller / leading-tone /
non-hammered cadence would sound better is a TASTE + VOCABULARY question — the operator's ear call, and
a larger separate effort (a cadence-strength draw filter and/or re-mining), out of scope for the
non-arrival duration fix. Recorded here so it is not silently dropped.

**Chaz — architectural review (SOUND).** The change is a single entry-scoped draw-time predicate in the
same family as `_composable_on_grid`/`_two_voice_fit`; no new render path, no plan/render coupling, no
dead code, single source of truth (the held length is computed the same way `render_retrieved` holds
the last note to the barline). Seed->final map stability preserved (kept out of `_appropriate`). Bob's
residual findings trace to (a) the rooted-octave `_appropriate` clause = the 2-voice idiom (by design)
and (b) the drawn vocabulary entry (a real Bach final), NOT to this change. No L001/L025/A005 issue.

**Status: LANDED @2574a34a (master + maurice, 2026-08-28) — operator RATIFIED by audition
("approved,yes"); worktree `s/register-final-lands` pruned.** The overnight A/B (baseline vs fixed,
seeds 7/9/10/21) was staged to `d:\downloads\serenda\final-lands\`; the ear confirmed the fix moved
the ending from a perpetual-motion "runs off the edge" (no arrival) to a held dotted-quarter Bb-octave
that arrives. Bob's RESIDUAL — the bare-octave voicing still reads "hollow" — is NOT a defect of this
change: it is the 2-voice idiom (the rooted-octave `_appropriate` clause) plus a thin 3/8-major final
vocabulary. A fuller/stronger cadence is the separate cadence-strength/vocabulary follow-on (the
"A-residual"), **PARKED** per operator ruling 2026-08-28 ("consider cadence work completed for now").

### 13.13 · Direction B — the gathering — SHELVED at design (adversarial pre-mortem, 2026-08-28)

**Verdict (operator ruling 2026-08-28): SHELVE.** Direction B (the pre-cadence "gathering" — the
bass thins/drops and the surface slows before the close, `NEXT_CHAT_PROMPT.md`, a session hand-off file no longer in the repository) was designed
corpus-honest and adversarially pre-mortemed; the pre-mortem shelved it (one FATAL, two WOUNDED,
converging on the same wall §13.11 hit). Never built. With A landed (§13.12) and B shelved, the close
arc is **parked** ("cadence work completed for now").

**Premise correction (data/mined/motion_preludes/form/, n=20 — the slice the Bb preludes draw from).**
The handoff's "the gathering is the shape of MOST endings" is an overstatement. Final-window texture:
thinning-or-tacet ≈ **0.50**, tacet-only ≈ **0.20**, strict bass=0 (what `D.solo` renders) ≈ 0.05–0.10;
counter-shapes ≈ **0.50** (balanced run-through + held chord + INVERTED, where the bass takes over and
the *treble* thins: 1577 11:20, 1683 9:21). The robust signal is **density-SLOW** (16/20 = 80%): the
surface slows into the last 1–4 bars — "top broadens" is note DURATION, not register (no piece pushes
its top note higher at the close). The bass-drop is confounded with the slow, not an independent gesture.

**What was designed (paper only).** A rate-calibrated `D.solo` injection at the pre-close body slot —
a `deploy_pre_cadence_thin` sibling of the landed `deploy_pre_cadence_gather`
(`composition_model/device_schedule_gather.py`), called from `device_schedule_geometry.plan_devices`,
swapping `devices[-2] → "D.solo"` behind a device-identity gate + a per-seed draw
(`_THIN_RATE ≈ 0.20`). It correctly clears §13.11's pin-wall (a tacet has no seat to quantise and no
`spun_seat._support_octave` pin to fight, so — unlike Phase 2 — it WOULD render audibly) and is clean
against S5 Phase 1 (final octave) and Direction A (final duration): B acts on the pre-close BODY span,
neither reads the other's target.

**Why shelved — three convergent kill-shots, all the §13.7 fixed-figure wall.**
1. **Premise (FATAL).** The identity gate declines exactly the two corpus members that gather via a
   pre-close solo (1103, 1533 — both `devices[-2]==D.solo`), so every imposed tacet lands on the
   COMPLEMENT of the corpus set: fabrication, not an incidence match. And which pieces gather is
   **emergent, not planner-knowable** (into-close device × rendered shape scatters; `features.json`/
   `detected_raw.json` carry no close/texture key) — the same physics wall as §13.11, from the corpus
   side. No gate tuning reaches the right set.
2. **Render (WOUNDED).** A length-2 walk `[D.trade, D.close]` passes the gate and drops the SOLE ground
   device → a whole-piece monophonic bass-drop (texture thickens INTO the close — the inverse of a
   gather); and on the emergent-length battery, swapping `D.trade` (span 15) → `D.solo` (span 2) shrinks
   the piece to the `MIN_BODY_BARS=8` floor, not a re-proportioned same length.
3. **Architecture (WOUNDED).** B is a DEVICE SUBSTITUTION, not a surgical bass-drop: forcing
   `devices[-2]=D.solo` re-realizes that span from D.solo's recipe (`spun_dialogue`, `state`), so the
   retained FIGURE (voice 0) changes texture and motion and a trade slot loses its swap — the design's
   "figure byte-identical" S13.7 proof is false.

**The useful residue.** Both body-side ending attempts now die on the same S13.7 fixed-figure wall:
Phase 2 (register descent, §13.11) and B (texture thin). The body surface has NO rhythm lever (fixed
1/16 figure, S13.7-protected), so the corpus's dominant density-SLOW is unreachable there; Direction A
already captured the one reachable part (the final note's duration). **The ending's only remaining
improvable lever is the cadence GESTURE's own vocabulary/strength** — the A-residual (§13.12), parked.
C (S3–S8 re-scope vs the refuted co-equal DP, §13.7) remains the campaign's untouched body.

**Provenance.** Designed + pre-mortemed by a 7-agent workflow (measure corpus/render/walk → synthesize
→ 3-lens adversarial pre-mortem), 2026-08-28. Anchors verified: `device_schedule_gather.py`,
`device_schedule_geometry.plan_devices`, `device_schedule/device_schedule_walk.py` (terminal drops the into-close
conditional), `device_schedule_model.py:386-388` (solo bass-drop), `base_recipes.yaml` (D.solo recipe),
`data/mined/motion_preludes/grammars/motion_preludes.yaml` (members). No code touched.

### 13.14 · S3–S8 re-scoped under §13.7 (APPROVED 2026-08-28 — operator ratified at Gate R1a; nvoice_readiness.md R0.1)

**Status: APPROVED 2026-08-28** (corrected 2026-09-15: this line read "PROPOSAL, not approved"; the heading above and the closing paragraph record the grant). Answers `nvoice_readiness.md` R0.1 ("S3–S8 = Direction C must be
re-scoped **and re-approved** against the §13.7 ruling, or formally closed"). Operator chose re-scope
(2026-08-28). This restates the §7 (S3) and §8 (S4/S6/S7/S8) contracts against §13.7; it does **not**
authorise a build — each stage still gets its own paper design + gate at its own re-approval (§8 "each
individually re-approved"). Contract-level only.

**Why a re-scope is owed.** §7 and §8 were written before the 2026-08-27 pre-mortem, under the premise
that a **co-equal register DP governs (and retires) every voice's placement, the figure included** —
the plan §13.7 REFUTED. The surviving model is a hard split:

> **AUTHORITY voice(s)** — the walk / support / bass (the slow line): governed by the frame + per-bar
> script + ledger, `report_only=False` (throws), home-anchored + continuous. **TRAJECTORY voice(s)** —
> the figure / subject / gait melody: keep their ear-tuned register (`figure_register_trajectory`,
> `GaitVariant.register_targets`), `report_only=True` (report only), **never replaced, never
> tombstoned** (§13.7: additive). The DP's per-voice threads factorise (S1's cost has no cross-voice
> term), so the authority computes a figure thread too but **does not use it** — the trajectory wins.

The one re-scoping rule, applied to every remaining stage: **wherever a stage's original contract wired
the FIGURE/subject/melody into the script, DP, event-enum, or a throwing ledger row, that part is
VOIDED; wherever it governs the support/bass/walk voice, it SURVIVES** (as walk-voice work). The
`exchange`/`entry`/`sequence_walk` events remain in the enum but drive only **walk-voice seam typing**
(which bound a seam takes), never a figure placement — the figure's marching/lift/#0333-swap stay
trajectory-owned. §5.3's trajectory deletions do not run at any stage.

**S3 — the episode path (§7).** Re-scope, not void.
- *Survives:* episode **support/walk-voice** register from the script (§7.1–.2 `seat_voice` reads the
  script window **for the walk voice**); ledger rows for rep seams + boundaries as WALK-voice rows
  (§7.3); the SpunCarry / `ctx.prev_seam` seam-state unification (its figuration half built at
  `prelude_voices.md` §10 S1.5b R0, the one `SeamCarry`; `ctx.prev_seam` still owed) and the `VoiceCapability` compass door
  (§7.4 — voice-agnostic plumbing, untouched by the split); `render_rep_reseat.py` deletion (§7.5;
  done 2026-08-31, commit c87fa7b3f).
- *Re-scoped:* `EpisodeSpec.opening_octave` derives from the script **for the walk voice**; the
  episode FIGURE keeps its trajectory/episode-figure register (the episode figure is not scripted).
  The episode-only `exchange` event stays a **carrier-swap of the FIGURE** → trajectory-owned
  (`prev_carrier` state, per §13.7's #0333 argument), so S3 does **not** wire `exchange` into the
  script; it may still TYPE the walk-voice seam at an exchange bar. Pedal-span clearance (§7.3) is a
  walk/second-voice-vs-pedal concern → survives.
- *Acceptance (§7.6):* unchanged in shape (duetto zero physical_leap/voice_crossing or a named
  refusal), but the ledger throw is WALK-voice-scoped; the figure-voice rows report only.

**S4 — entries-as-events (§8).** The **most affected**; largely re-scoped.
- The original "entry event gains the device-coupled variant" wired the **figure/subject entry** into
  the event-driven placement — the exact co-equal-DP route §13.7 refuted (an entry/carrier-swap is a
  figure concern; #0333 swap-suppression needs sequential state the static enum cannot express). So the
  figure's entry placement is **VOIDED** from S4 — it stays trajectory-owned.
- *What S4 becomes:* the entry event drives **walk-voice seam typing only** (an entry seam takes the
  looser `entry` bound, already the S1/S2 behaviour) plus the **non-register** value `_search_anchor_grid`
  buys — CS anchor, stretto delay, GRAIL device coupling (design §9 S4) — which are subject/CS placement,
  NOT register, and were always a separate concern. The pre-code analysis (§8's "what `_search_anchor_grid`
  buys beyond register") is still owed and now frames the whole stage: S4 is a **subject/entry-placement**
  stage, with register contributing only the walk-voice seam bound. Exordium migration + the trailing
  deletions (`SUBJECT_MIDI_FLOOR`, exordium YAML re-read, entry reseat) are unaffected by the split.
  *(As built (K10, `nvoice_parts.md` item 120): the first two left `src/` at the N-voice parts core's K10 --
  `exordium_octave.shared_body_frame()`, the default binding's first part's planning band -- and the entry
  reseat, `imitative._reseat_entry`, went on 2026-08-31 with the per-instrument leap ceiling, commit c87fa7b3f,
  so none of these deletions is left to S4.)*

**S6 — obligations (§8).** Aligned; minor re-scope.
- The **bass-function line** (per-slot `HarmonicSlot` field, §4.3) IS the authority/support voice's
  line → survives intact and is core §13.7 work. Arrival pins (`plan_root_pins`, deleted at the
  parts core's K6 without ever gaining a caller; before that still unwired
  after #0381 — that wire carried the per-family onset RULE, not the every-slot pins), the solver obligation
  term, and `solver_pair._pick`'s relaxable boundary veto (design §4.6) govern the bass/support → survive.
- *Re-scope:* the D013 dialect unification and `complete_understated_slots` deletion are voice-agnostic.
  The S0 revoicing ear-probe (design §9.1.11) gates entry as before. Nothing here wired the figure into
  the DP, so S6 needs only the label clarification that its ledger rows are AUTHORITY-voice rows.

**S7 — law + promotion (§8).** Re-scope the promotion scope.
- "remaining ledger rows throw" is re-scoped to **AUTHORITY-voice rows throw**; the **figure/trajectory
  rows stay `report_only=True` permanently** under this model (the figure is never brought under the
  throwing authority unless a *future, separate* decision — with new evidence — retires the trajectory,
  which §13.7 forbids on the current evidence). The D-series law + postcondition throws promote only the
  walk/support obligations. One canon compose in the gate (now that #0340 lets canon compose).

**S8 — periodic + continuo (§8).** Aligned; it mirrors §13.7's split by construction.
- gait/periodic genres already carry a TRAJECTORY voice (the tune, `GaitVariant.register_targets`) and a
  SUPPORT voice (bass/accompaniment). So "gait reads the frame" re-scopes cleanly: the gait **support/bass
  reads the frame + script**; the gait **melody keeps its trajectory** — the same authority/trajectory
  split, no new refutation. `arioso_voicing._ARIOSO_BASS_TARGET_MIDI`, `GAIT_MELODY_TARGET_MIDI`,
  `FIGURATION_LOWER_TARGET_MIDI`, and the hard-coded voice indices are absorbed as the support-side
  migration (their last consumers, §5 deletion table). The continuo (`surface_continuo`/`surface_accompany`)
  is inherently support → reads the frame.

**Dependencies preserved.** Obbligato (the cheapest 3-voice entry) still "rides S8's continuo frame
work" (§6.9) — the re-scope keeps S8 building that support-side frame, so the dependency stands. The
formal-joint definition (post-M4, pre-S3, design §4.2) is still S3's prerequisite and is unaffected by
the split.

**Net effect.** No stage is deleted; the campaign body survives as a **walk/support-voice** register
programme with subject/figure placement handled alongside (S4) rather than by the register DP. The two
stages that were genuinely premised on the refuted route — **S3's episode-figure and S4's figure-entry**
placement — lose their figure-side scope; the rest was support-voice work all along. Sequencing is
unchanged (S5 landed → S3 → S4 → S6/S7/S8, each re-approved).

**The re-approval ask (operator) — GRANTED 2026-08-28.** The operator approved this contract-level
re-scope as the direction for S3–S8 at Gate R1a; each stage now gets its own paper design + gate
under this scope. The S3–S8 register body is cleared to build (S5 landed → S3 → S4 → S6/S7/S8).

