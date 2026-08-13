> **ARCHIVED 2026-08-13** — The knob diet was IMPLEMENTED (live in src/subject_generator/, src/theory/sg_constants.py). Historical design. Kept for history; not current direction.

# Subject-generator knob diet — implementation

Status: designed 2026-07-21, awaiting implementation approval.
Branch: `s/sg-knob-diet`.
Scope: `data/rules/sg_tunables.yaml`, `src/theory/sg_constants.py`,
`src/subject_generator/*`, `src/theory/gestures*.py`, tests, Tier4 docs.

**Acceptance gate: byte-identical output.** Every change below is either the
removal of a knob nothing consumes, the removal of a term that multiplies
zero, or the hardening of a knob at its current default. None is ear-gated.
The gate is mechanical: compose the reference set before and after in the
SAME checkout (never main-vs-worktree) and diff the `.note` files — they
must be identical to the byte.

Count correction against the session that ordered this doc: the survivor
count is **23**, not 19. The earlier figure subtracted all twelve removals
from the YAML's 31 keys, but four of the twelve are non-YAML knobs (two
Python literals, two env overrides). The YAML arithmetic is 31 − 7 deleted
− 1 lost to a merge = 23.

---

## 1. Summary

`sg_tunables.yaml` currently carries 31 keys. Seven are deleted (three dead,
one dead-in-practice, one settled Boolean, two misfiled diagnostics), two are
merged into one, leaving 23 — every one of which demonstrably changes
composed output. Alongside, four non-YAML knobs go: two dead `sg_constants`
literals and two per-knob env overrides that existed only for the retired
lab.

| # | Knob | Fate | Why |
|---|------|------|-----|
| 1 | `kopfmotiv_quality_threshold` | delete | zero consumers |
| 2 | `complementarity_min` | delete | zero consumers; the live gate is a different constant |
| 3 | `kopfmotiv_top_k` | delete | zero consumers (comments/docs only, which disagree on its value) |
| 4 | `KOPFMOTIV_EXHAUST_LIMIT` (literal) | delete | zero consumers |
| 5 | `gesture_mode_congruence_weight` (+ env) | delete + plumbing | multiplies habitat data that does not exist |
| 6 | `reject_crossed_minor_second` | harden | ear-settled 2026-06-20; the `0` position restores a rejected clash |
| 7 | `fugue_weights` / `invention_weights` | move out | consumed only by the diagnostic `subject_stats` CLI, never by composition |
| 8 | `subject_step_weight` + `stepwise_bonus` | merge | OD-2 ruling: "one lever, two voices"; both sit at 40 |
| 9 | `SEED_COUNT` (literal, =1) | inline | degenerate loop from retired multi-seed pooling |
| 10 | `SERENDA_KM_MAX_NOTES_OFFSET`, `SERENDA_GESTURE_POOL_BIAS` (env) | delete | lab sweep scaffolding; `SERENDA_SG_TUNABLES` (whole-file redirect) stays as the single override mechanism |

---

## 2. Removals — exact edits

### 2.1 `kopfmotiv_quality_threshold` (dead)

Loaded at `sg_constants.py:180` into `KOPFMOTIV_QUALITY_THRESHOLD`; no code
reads that name anywhere in `src/`, `tests/`, or `tools/` outside the load
line. It was the minimum quality score for pool admission in an earlier
pool design; the current pool admits by legality gates + interest filters
and selects positionally after a shuffle — no quality threshold exists on
any path.

Edits: delete the YAML key; delete the `sg_constants` load line.

### 2.2 `complementarity_min` (dead, with doc fiction)

Loaded at `sg_constants.py:143` into `COMPLEMENTARITY_MIN`; zero consumers.
The rhythmic-complementarity gate that actually runs is
`COMPLEMENTARITY_MIN_FRACTION = 0.7` in `cells_types.py:6`, applied in
`cell_tables_tick_geometry.py:178` to the fraction of non-coincident
attacks — a different quantity, a different value, a different constant.
`subject_generator/rules.md` (PR-026 row and the constants table) and
`docs/Tier4_Specs/subject_generator.md` / `subject_scorer.md` describe the
0.3 gate as live; that is doc drift onto a knob that stopped existing.

Edits: delete the YAML key; delete the `sg_constants` load line; in the
same commit fix `rules.md` PR-026 + its constants table and the two Tier4
specs to describe the real gate (`COMPLEMENTARITY_MIN_FRACTION`, 0.7,
attack-coincidence fraction).

### 2.3 `kopfmotiv_top_k` (dead)

Loaded at `sg_constants.py:177`; referenced only by a comment in
`continuation.py:30` and by `rules.md`, which say 10 while the YAML says 5 —
nobody noticed because nothing reads it. Selection actually flows through
the one-representative-per-rhythm pool, the shuffle, and the candidate
cascade; there is no top-K cut.

Edits: delete the YAML key; delete the load line; rewrite the
`continuation.py:30` comment (the true cap there is the rhythm pool); fix
`rules.md:136` and its constants table, and
`docs/Tier4_Specs/subject_generator.md:69`.

### 2.4 `KOPFMOTIV_EXHAUST_LIMIT` (dead literal)

`sg_constants.py:185`, value 100_000; zero consumers. Vestige of a former
enumeration guard. Delete the line.

### 2.5 `gesture_mode_congruence_weight` (cannot bite) — remove the feature

The affect/mode congruence steer is doubly dead: the weight defaults to 0.0
(wire-but-zeroed), **and** the congruence values it would multiply are all
0.0 because `data/subject_src/corpus/head_gestures.yaml` carries no
`habitat` block for any gesture (verified: zero occurrences). At ANY
weight the steer adds `0.0 × w` to every sort key. The env override
`SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT` doubles the dead surface.

Remove the whole feature, not just the knob — dead plumbing invites
"tuning" that does nothing:

- `sg_tunables.yaml`: delete the key and its comment block.
- `sg_constants.py:227-231`: delete `GESTURE_MODE_CONGRUENCE_WEIGHT` + env.
- `kopfmotiv.py`: drop the `mode_congruence_weight` threading and the
  `congruence_by_name` return from `_admit_gesture_seeds`' call site.
- `kopfmotiv_search_select.py`: `_apply_gesture_steer` loses
  `mode_congruence_weight` / `congruence_by_name`; the sort key becomes
  `i * (1.0 - fraction)` for gesture candidates. With every congruence 0.0
  the sort keys are numerically unchanged, so the selected pool is
  byte-identical.
- `theory/gestures.py` / `gestures_seed_build.py` / `gestures_vocab_load.py`:
  delete the congruence function and the `habitat` / `mode_distribution`
  parsing it fed.
- `tests/sg_gestures_test.py:248-289`: delete the congruence-steer checks
  (including the monkeypatched weight=5.0 case — the feature it exercises
  is gone).

If mined habitat data ever arrives, rebuild the steer against real data;
git has the reference implementation.

### 2.6 `reject_crossed_minor_second` (settled) — harden

Operator ear verdict 2026-06-20 (#0067): the crossed minor 2nd — the
countersubject sounding a semitone ABOVE the subject — is the clash the ear
rejects; the seed-44 replacement was ruled clean and all other seeds were
byte-identical. The knob's only remaining function is to restore a rejected
sound. A settled ruling should be law, not a setting.

Edits:

- `generate.py`: in `statement_pair_faults`, run the `_crossed_minor_seconds`
  walk unconditionally; drop the `REJECT_CROSSED_MINOR_SECOND` import.
- `sg_constants.py:151-153`: delete the flag.
- `sg_tunables.yaml`: delete the key; keep the musical explanation by moving
  its comment to `generate.py` at the walk site (the discriminator — crossed
  major 2nd tolerated, uncrossed minor 2nd tolerated, only the crossed
  semitone offends — is worth preserving where the code lives).
- `tests/sg_generate_test.py:527,553`: delete the now-redundant
  `monkeypatch.setattr(gen, "REJECT_CROSSED_MINOR_SECOND", 1)` lines; the
  assertions they enabled test the new unconditional behaviour directly.

Default is 1 today, so output is unchanged.

### 2.7 `fugue_weights` / `invention_weights` (misfiled) — move to the diagnostic

The five-element vectors feed `subject_scorer.score` exclusively, and
`subject_scorer` is imported by exactly two things: the `subject_stats`
diagnostic CLI and the retired lab. No composition path touches it — the
pair ranking that composition actually uses is `score_pair_quality`
(`objective_pair_quality`), which has its own internals. Ten numbers in a
file whose header claims "editing values here CHANGES generator output" is
a trap.

Edits:

- `subject_scorer.py`: replace the `tunable_floats(...)` loads with module
  literals carrying the same values, commented "diagnostic-only — ranks
  subjects in the `subject_stats` report; composition never reads this".
- `sg_constants.py`: delete `tunable_floats` (sole caller gone).
- `sg_tunables.yaml`: delete both keys and the vector comment block.
- Lab (`tools/lab/manifest.yaml`, `tests/lab_core_test.py`): NOT touched — the
  lab reads `sg_tunables.yaml` and its manifest/tests/MANUAL anchors encode the
  pre-diet knob taxonomy, so no lab state is consistent with both the old and
  new key set. Per the operator's "ignore lab, it will be rewritten" directive
  the lab is left pristine (un-migrated) and the required migration is filed as
  finding 0178 for the rewrite to fold in. Consequence: `lab_core_test` is
  expected-red until then.
- `docs/Tier4_Specs/subject_scorer.md`: state the scorer's diagnostic-only
  station.

### 2.8 `subject_step_weight` + `stepwise_bonus` — merge to `stepwise_weight`

The OD-2 verdict (2026-06-12) set both to 40 in one ruling — "one lever,
two voices" — and they have never moved independently. Two keys for one
decision is how they drift apart by accident.

Edits:

- `sg_tunables.yaml`: delete both; add `stepwise_weight: 40` with the OD-2
  provenance comment.
- `sg_constants.py`: one constant `STEPWISE_WEIGHT`.
- `generate_seed_setup.py:211`: subject's effective bonus stays
  `round(STEPWISE_WEIGHT * brief.interval_vocabulary.step_bias)` — the
  affect still scales how conjunct the subject is.
- `countersubject.py:101`: CS uses `STEPWISE_WEIGHT` flat, as it used
  `STEPWISE_BONUS` today.

At 40/40 the merged lever is numerically identical on both paths.

### 2.9 `SEED_COUNT` (=1) — inline

`generate_seed_setup.py:167-191` loops `for _ in range(SEED_COUNT)` with
`SEED_COUNT = 1` — a vestige of retired multi-seed pooling. Inline the
single iteration, keeping exactly one `base_rng.randint(0, 2**31 - 1)` draw
so the burned-seed sequence is untouched. Reword the "No subjects survived
across N seeds" assert to the single-seed reality.

### 2.10 Per-knob env overrides — delete

`SERENDA_KM_MAX_NOTES_OFFSET` (`sg_constants.py:82-86`) and
`SERENDA_GESTURE_POOL_BIAS` (`sg_constants.py:214-218`) exist only so lab
sweep subprocesses could shadow one value. The lab is being rewritten;
`SERENDA_SG_TUNABLES` (point the process at an alternate tunables FILE)
already covers every per-knob need and stays. Collapse both constants to
plain `tunable_int` / `tunable_float` reads.

---

## 3. Verification procedure

1. Baseline: at the branch point (master tip), compose the reference set in
   this worktree; keep the `.note` outputs. `OPENBLAS_NUM_THREADS=1`
   throughout (memory-pressure garbage guard).
2. Reference set — one per composition-model family that exercises the
   subject generator, two seeds each (≥1000): a stretto-required genre (the
   ranked path), an invention-type (first-passer path + the
   `span_bonus`-zeroed branch), fortspinnung, and prelude_arch. Seeds 1000
   and 2000.
3. Apply the edits; compose the same set in the same checkout; `fc /b` (or
   hash-compare) every `.note` against baseline. Any single differing byte
   = stop, find the cause (predict-before-run: the prediction is
   IDENTICAL).
4. Targeted tests once, at the end: `sg_generate_test.py`,
   `sg_gestures_test.py`, `subject_scorer_test.py`, `relaxation_test.py`
   (the R014 load-guard iterates the YAML keys), plus `validate.py`. Not
   the full suite.
5. Doc-drift sweep in the same commit: `rules.md`, the two Tier4 specs,
   `sg_tunables.yaml` header comments.

---

## 4. Survivor reference — the 23 keys, what each one really does

Layout of the machine, so the groups below make sense: the generator builds
a subject in stages. The **kopfmotiv** (head) — the opening motto, the part
you whistle — is enumerated combinatorially (plus curated corpus gestures),
gated, pooled, shuffled, and tried in order. The **continuation** — the
rest of the subject — is a CP-SAT solve whose objective is a weighted sum
of taste terms. The **countersubject** is a second solve against the fixed
subject. A finished pair must then survive the statement walk (parallels,
unprepared dissonance, the crossed minor 2nd) in every journey key.
"Diatonic step" everywhere = one scale degree; 7 ≈ one octave.

Extremes below are the lab-plausible ranges, not arbitrary numbers; "low"
and "high" describe what the music does as the knob approaches each end.

### 4.1 Head — enumeration and character (8 knobs)

**`kopfmotiv_span_fugue: 5`** — hard cap, in diatonic steps, on the head's
pitch span when the brief REQUIRES stretto. A stretto subject's head is
stacked against itself at close delay, so its width directly bounds how the
overlapping entries interlock; narrow heads keep the overlap within
consonant reach and inside two hands.
*Low (3):* every head fits inside a fourth — and since the characteristic-
leap gate demands an interval ≥ a fourth, the leap must BE the whole span:
the pool collapses to "one fourth-leap plus steps", every fugue opens with
the same gesture.
*High (12):* heads may span a twelfth — bold arpeggio mottos, but stretto
entries now collide registers, the statement walk rejects far more pairs
(retry churn), and the line-span cost fights every candidate.

**`kopfmotiv_span_inv: 9`** — the same cap for every non-stretto genre.
Wider than the fugue cap because a subject that never overlaps itself can
afford a broader opening.
*Low (3-4):* cramped, circling openings; gesture instantiations that need a
sixth get filtered before anyone hears them.
*High (16):* the head alone can occupy two octaves — it spends the whole
line-span budget (`line_span_soft_target` 13) before the continuation has
played a note, so the continuation is squeezed flat to compensate; top-heavy
subjects.

**`km_max_notes_offset: 3`** — head note-count ceiling: a head may carry at
most `subject_length_bars + 3` notes (floor is the structural
`KM_MIN_NOTES = 3`). This selects which rhythm templates are even
admissible for the head, i.e. how "wordy" the motto may be within its fixed
duration cap.
*Low (0):* a 2-bar subject caps the head at 2 notes — below the structural
minimum of 3, so the admissible template set is EMPTY and generation dies
loudly. Even at 1, only the tersest mottos survive: stark, signal-like
openings.
*High (6):* heads of up to bars+6 notes — since the head's total duration
is capped, more notes means faster values: busy, running, gigue-like
mottos that blur the motto/continuation boundary.

**`km_tonic_max_count: 1`** — at most one tonic-degree note in an
ENUMERATED head (curated gestures bypass all interest gates). The head
earns memorability by moving away from home; a tonic-hammering motto is the
classic dull machine candidate.
*Low (0):* the head may never touch the tonic — off-tonic openings are
harmonically ambiguous, the answer machinery (tonal answer maps degree 1 ↔
degree 5) loses its anchor, and the listener cannot tell what key the piece
is in until the continuation.
*High (4):* a 4-6 note head can be mostly tonic — anvil mottos
(do-do-mi-do), precisely the static opening the gate exists to kill.

**`km_min_characteristic_leaps: 1`** — an enumerated head must contain at
least this many realised intervals ≥ the leap floor. The leap is the head's
fingerprint — the asymmetry (D006) that makes it recognisable when it
returns in episodes and strettos.
*Low (0):* all-stepwise heads are admitted — scale-fragment openings,
anonymous; downstream, `figure_weight` then propagates a featureless cell
through the whole subject.
*High (3):* three leaps inside a span-5 head is nearly unsatisfiable — the
pool collapses to jagged fanfares, backfill pads it with weaker candidates,
and retry churn rises sharply.

**`km_leap_floor_diatonic: 3`** — does DOUBLE duty. (a) Defines "a leap":
an interval of ≥ 3 diatonic steps (= a fourth) counts as characteristic.
(b) Sets the enumeration alphabet: candidate heads are built from intervals
±1 … ±(floor+1), i.e. up to a fifth today. One knob is both the judge and
the vocabulary.
*Low (2):* a third now counts as a leap — the leap gate goes toothless
(nearly every head passes), while the alphabet shrinks to a fourth:
smoother, rounder, more interchangeable heads.
*High (5-6):* only a sixth/seventh counts — every head must contain one
(dramatic, angular mottos), the alphabet stretches to a seventh/octave, but
the span caps (5/9) barely contain such a leap: fugue-head enumeration
nearly empties, and wide leaps drag the statement into dissonance
rejections. Change this knob expecting BOTH effects at once.

**`kopfmotiv_min_pool: 20`** — after keeping one representative per
distinct head-rhythm, backfill the pool to at least 20 candidates before
the per-seed shuffle. The pool's size is the seed's room to differ from its
neighbours: the shuffle picks the try-order, so pool size ≈ head variety
across seeds.
*Low (1-5):* seed variance collapses toward one head family per genre —
the exact "seed-invariant melody" defect class of the 2026-07-20 ruling,
reintroduced by configuration.
*High (60):* the backfill digs deep into low-ranked candidates, and since
selection is positional AFTER the shuffle, a weak tail head wins as often
as a strong one: the average motto quality drops while variety gains little
(the rhythm dedup has usually saturated real variety well below 60).

**`gesture_pool_bias: 0.5`** — how strongly the curated, corpus-mined head
gestures dominate the machine-enumerated pool. Two mechanisms: the bias is
added to a gesture candidate's score BEFORE the per-rhythm dedup (so a
gesture tends to be the representative of its rhythm), and after the
shuffle each gesture at position i is re-keyed to `i × (1 − bias)` (so at
0.5 every gesture jumps half the pool toward the front).
*Low (0):* gestures are not instantiated at all — pure enumerated heads;
operator audition (2026-06-12) heard this as "acceptable but
pitch-circling". This is the one knob whose zero turns a whole input source
off.
*High (1.0):* every surviving gesture outranks every enumerated candidate —
original arpeggio character, but the audition found the tessitura ran too
wide. The 0.25-0.75 plateau sounded alike; 0.5 is the operator-ruled
midpoint. Treat it as three-position in practice: off / on / dominant.

### 4.2 Subject line — the continuation solve (9 knobs)

**`subject_max_span_diatonic: 14`** — HARD solver cap on the whole
subject's pitch span (~2 octaves). The absolute register box; on the
scored-consort re-span pass it tightens to the tightest voice's compass.
The exhaustive DCP search tool reads it too.
*Low (8):* subjects boxed inside one octave — safe, singable, but wide
gesture instantiations become infeasible, so the generator silently falls
back to enumerated heads (gesture character lost to a register rule).
*High (21):* three-octave sprawl is legal; the soft span machinery becomes
the only restraint and the pair-level safety ceiling (16) starts doing the
rejecting after the fact — more burned attempts, and subjects that only a
keyboard can play.

**`tonic_max_recurrence: 2`** — hard cap on tonic-degree notes within each
continuation zone's solve (the cadence zone is exempt — it may close home
freely). Keeps the subject's middle OFF the home pitch so the line keeps
driving toward the cadence rather than resolving early.
*Low (1):* one tonic touch per zone — arpeggiated tonic-chord figures
become infeasible mid-subject; feasibility drops noticeably in
triad-heavy affects.
*High (4+):* the solver may circle home — static lines that keep landing on
do, and every answer/stretto entry then hammers the same pitch class.

**`figure_weight: 100`** — reward for each placement of the head's interval
cell (original OR inverted) anywhere in the continuation. The largest
objective weight by 2.5× — deliberately the dominant term: it is the
Fortspinnung principle as a number, "the continuation is spun from the
motto, not appended to it".
*Low (0):* the continuation ignores the head — motto, then generic
noodling; the subject stops being "about" anything, and episodes (which
develop the cell) inherit nothing to develop.
*High (300):* cell-tiling — the line becomes the motto wallpapered edge to
edge; taste terms (steps, contour, span) become rounding errors, and the
output walks into the literal-repeat hard fault (identical note-set ×3 =
ERROR).

**`ascending_bonus: 10`** — small reward per rising adjacent pair. A tilt,
not a law: subjects that climb read as striving, and the answer's entry a
fifth up lands naturally above a line that rose to meet it.
*Low (0):* direction-neutral — descending openings as likely; slightly
darker, perfectly legitimate.
*High (50):* every interval wants to rise — ratchet lines that hit the span
ceiling fast, then must plunge to stay legal: sawtooth contours, the
opposite of the singing line the term exists to encourage.

**`span_bonus: 30`** — rewards DEGREE coverage (`d_max − d_min` over scale
degrees 1-7), not realised pitch width: a subject that touches six degrees
scores over one that circles three, even at equal tessitura. Zeroed in code
for the invention genre (inventions prize compactness).
*Low (0):* subjects may live on 3-4 degrees — chant-like, modest; more
character contrast between seeds (some narrow, some wide).
*High (100):* every subject is pushed to tour all seven degrees — complete
scale coverage as an obsession; subjects homogenise into scale-sweep +
arpeggio tours.

**`leap_bonus: 10`** — reward per non-step interval, in BOTH the subject
and CS solves. With `stepwise_weight` it sets the leap/step economy; OD-2
calibrated the pair (S=40/L=10) so every seed's subject stays ≥ 50%
stepwise.
*Low (0):* with stepwise at 40 both voices go almost fully conjunct —
flowing but featureless; only the head's mandated leap breaks the surface.
*High (80):* leap-dominated zigzag (hard oscillation bans and the
instrument's max-leap vocabulary still bound it) — instrumental, étude-like
writing that loses vocal coherence.

**`stepwise_weight: 40`** (merged) — the conjunct-motion lever for both
voices. Subject: effective bonus = `round(40 × affect step_bias)` — the
affect declares how songlike the piece is and the solve follows
proportionally. CS: flat 40.
*Low (0):* no conjunct pull anywhere — figure and leap terms shape
everything; angular, keyboard-machine lines.
*High (80):* legato obsession — leaps only where the figure cell forces
them; scale-wallpaper risk, and the CS loses the compensating leaps that
make two-voice texture read as two personalities.

**`span_soft_limit: 10`** — the realised pitch span (octave + third) where
the span penalty begins; below it, width is free (and rewarded via degree
coverage).
*Low (4):* the penalty fires from a fifth up — it fights `span_bonus`
head-on and nearly every candidate pays; the solve grinds toward tiny,
cramped lines while still being paid to cover degrees. Incoherent settings
territory.
*High (≥14):* at or above the hard cap (`subject_max_span_diatonic` 14) the
term can NEVER fire — the knob silently switches itself off. Keep strictly
below the hard cap (see §6).

**`span_excess_penalty: 40`** — price per diatonic step of realised span
beyond the soft limit. With the limit it forms the register envelope:
"free to 10, increasingly expensive to 14, illegal past 14".
*Low (0):* the soft limit is meaningless; span is shaped by reward only —
subjects drift wide toward the hard cap.
*High (120):* an effective hard wall at 10 — the 10-14 relief band the
soft/hard split exists to provide (a sanctioned wide gesture may buy width)
is priced out; wide gestures die again, which is the #0027 regression.

### 4.3 Pair coupling — the two-voice statement (3 knobs)

**`line_span_soft_target: 13`** — the coupled width the SOLVE steers each
line toward (octave + fifth): subject and CS should stay within a
two-hands-without-acrobatics band. This is the texture knob for how far
apart the pair may breathe. Marked PROVISIONAL pending your R014
calibration.
*Low (8):* both voices crowded into an octave — collision pressure against
the no-crossing and spacing rules turns into solver infeasibility and
retry churn; claustrophobic statements.
*High (≥16):* at/above the safety ceiling the cost never bites before the
hard reject does — the knob is again silently off (see §6).

**`line_span_excess_penalty: 25`** — price per step beyond the target. The
"softness" of the texture preference: this is what lets a sanctioned wide
gesture BUY width instead of being rejected for it (#0027 Move 4's whole
point).
*Low (0):* only the hard ceiling constrains — statements sprawl to 16 at
no cost; stretched hands.
*High (120):* effectively hard at 13 — re-creates the pre-#0027 hard
reject that dropped wide gesture heads to enumerated fallback; the gesture
character loss that motivated the redesign returns.

**`line_span_safety_ceiling: 16`** — the hard post-hoc reject: a pair
whose subject OR CS line exceeds 16 diatonic steps is discarded and the
attempt burned. Genuinely-unplayable backstop — verified still fireable:
the CS's span bound derives from the RH tessitura (not the subject's
14-cap), so a CS line can legally exceed 16 in the solve and must be
caught here.
*Low (13):* the ceiling collides with the soft target — every pair that
used the relief band is rejected after solving: the old hard-reject
behaviour, plus wasted solve time.
*High (24):* never fires — unplayable pairs sail through to the piece
checker, which rejects them later with worse diagnostics (or worse, seats
them across octaves).

### 4.4 Countersubject (2 knobs)

**`cs_max_descent_diatonic: 3`** — the CS may not sink more than 3 steps
below its opening pitch (hard floor in the solve). The CS enters as the
upper companion; this keeps it in the register it entered instead of
sagging into the subject's territory (crossings, mud).
*Low (0):* the CS may never dip below its first note — every phrase must
arch upward off a floor it keeps touching; stilted, fanfare-ish
countersubjects and frequent infeasibility when the harmony wants a lower
neighbour.
*High (8):* the CS plunges freely — it lands on and under the subject,
manufacturing exactly the crossed-semitone adjacencies the statement gate
then rejects post-hoc: the cost is paid as retry churn instead of being
prevented in the solve.

**`contrary_motion_bonus: 30`** — reward per strong beat where the CS moves
against the subject's direction. THE two-voice independence term: contrary
motion at the metrical spine is what makes the texture read as a
conversation rather than a harmonised melody.
*Low (0):* the CS shadows freely in similar motion — chains of parallel
thirds/sixths (literal parallels stay hard-banned): pretty, dependent,
galant rather than contrapuntal.
*High (100+):* mirror mania — direction reverses at every strong beat
whether the line wants it or not; combined with the dovetailing reward it
can force contrived seesawing. 30 sits deliberately below `figure_weight`
and level with the suspension bonuses' scale.

### 4.5 Search capacity (1 knob)

**`phase3_subject_cap: 30`** — how many continuations are enumerated per
kopfmotiv, split evenly across the rhythm strata (`max(2, 30 // n_strata)`
each). Not a taste knob: it is the breadth of the field from which the CS
stage and the pair gates pick a winner.
*Low (1-5):* near-greedy — first-feasible continuations win; with strata
floored at 2 the split is degenerate, and after the CS gates thin the
field, the eventual pair is chosen from almost nothing: audibly weaker
pairs, more total attempts.
*High (100):* 3× phase-3 work and — worse — 3× the CS-solve fan-out that
already dominates attempt cost, for a field the gates would have thinned
to the same winners; runtime balloons with no audible return.

---

## 5. Knobs that live elsewhere (kept, out of this diet's scope)

For the record, so this doc is the complete knob map of the subject
generator:

- `data/rules/cs_weights.yaml` — `suspension_chain_bonus: 60`,
  `suspension_individual_bonus: 40`, `strong_beat_dissonance_penalty: 25`.
  All three live (threaded into `CounterpointWeights`, consumed by
  `cs_contributions_*`), all ear-gated (#0092). Keep.
- `countersubject_rhythm_life.py` — `RHYTHM_VARIETY_WEIGHT: 10`,
  `DOVETAIL_WEIGHT: 15`. The current rhythm-life prototype, mid-audition.
  Keep untouched.
- `KM_ARCHETYPE_STEER_WEIGHT: 1000.0` — not really a knob: any value above
  the pool size saturates identically (it is a positional dominance
  constant for the pinned-archetype steer). Fine as a literal.
- Structural literals (`SOLVER_TIME_LIMIT_MS`, `CS_SOLVER_TIME_LIMIT_MS`,
  `CS_RHYTHM_CANDIDATES_MAX`, `CS_FEASIBLE_EARLY_EXIT`,
  `CELL_TABLE_MAX_CELLS`, `MAX_FORT_ORDERINGS`, `MAX_CS_FORT_ORDERINGS`,
  `KM_GESTURE_MAX_INSTANTIATIONS`, zone minima, chord tables) — capacity
  and correctness bounds, not calibration; correctly outside the YAML.

---

## 6. Post-diet hardening (same commit)

Three cross-knob invariants surfaced during this analysis; each has a
"knob silently off" failure mode. Add load-time asserts next to
`assert_r014_ordering` in `sg_constants.py`, message stating the fix:

1. `span_soft_limit < subject_max_span_diatonic` — else the span penalty
   can never fire (§4.2).
2. `line_span_soft_target < line_span_safety_ceiling` — else the texture
   cost never bites before the hard reject (§4.3).
3. `kopfmotiv_span_fugue >= km_leap_floor_diatonic` and
   `kopfmotiv_span_inv >= km_leap_floor_diatonic` — else the
   characteristic-leap gate is unsatisfiable and the enumerated pool is
   empty (§4.1).

Each assert ships with a falsifiable fixture (a doctored tunables mapping
the assert must reject), per E007/E008.
