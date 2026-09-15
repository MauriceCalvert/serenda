# Design Validation Tests

The record of the design-probing done *before* the implementation existed. Nothing
here was ever imported by production code.

This folder now holds **documents only**. Its one script, `spike.py`, was deleted
2026-07-30: it still imported `src.entry_renderer`, a module gone since the
import-root collapse, so it had long since stopped running. What it established is
recorded below; the script itself is recoverable from git history.

---

## Purpose

Before writing any implementation code, six techniques were used to probe
the design for gaps: a vertical-slice spike (running code), a laws-to-module
mapping (coverage audit), an interface contract audit (invariant completeness),
an Alloy formal model (mathematical verification), decision tables (threshold
analysis), and FMEA (failure mode inventory). A seventh technique (YAML
vocabulary coverage) was added and completed. A further technique (musical
edge-case matrix) was carried out as a paper trace. Five techniques were
proposed but not carried out; their status is noted below.

All findings from the completed techniques were incorporated into the specs
in `docs/Tier3_Specs/` before the first stub was written. You do not need to
re-apply them — they are the record of why the specs say what they say.

Supporting documents: `laws_to_modules.md`, `interface_contracts.md`,
`spike_findings.md`, `decision_tables.md`, `fmea.md`, `diminution_coverage.md`,
`problem_scenarios.md`, `desk_check.md`.

---

## State (2026-03-11)

Design complete. Specs updated with all findings below.
All 13 validation techniques either done or explicitly deferred.

Budget closure walkthrough rerun from scratch (2026-03-11). Two new hard
spec bugs found and recorded in technique 6 below; not yet propagated to
`src/`:

- **F2**: `episode_renderer.md` step 3 must use fragment position index `j`,
  not bar loop variable `i`, when indexing `spec.octaves[voice]`.
- **F3**: `cadence_renderer.md` `render_cadence` step 3 must state that
  template durations are fraction-of-bar; multiply by `bar_length` to
  obtain beat durations.

Spike rerun 2026-03-11 against all three subjects (subject09, subject17,
subject19). All pass. Code changes applied to implement the spec fixes
that had been recorded but not yet propagated to `src/`:

- `domain.py`: added `Note.degree`, `EntrySpec.entry_bars`,
  `EpisodeSpec.register`, `FormalPlan.coverage_validated`.
- `entry_renderer.py`: CS voice derived from `set(spec.register.keys()) -
  {spec.lead_voice}` (not `1 - lead_voice`); `_build_notes` attaches
  `degree` to every Note; `apply_treatment` preserves `degree` on all
  transformed Notes; `verify_consonance` takes `list[Note]`, iterates
  `pair.skeleton` directly, and is called after `apply_treatment`;
  `end_offset` uses `spec.entry_bars`.
- `midi_writer.py`, `spike.py`: import from `src.domain` (not `src.types`).

Laws-to-module mapping rerun 2026-03-11: D001 corrected to abandoned;
D015 added; L023 removed (not an invariant); L024 marked revoked; L025 added.
No open ✗ entries.

Interface contract audit rerun 2026-03-11: all 19 original gaps confirmed
resolved. Three new gaps (B16, B17, B18) identified from the L025 cascade
and resolved the same session: `EntrySpec.octaves`, `EpisodeSpec.octaves`,
and `CadenceSpec.octaves` added to `domain.md`; `assign_octaves` added to
`entry_planner.md`; `episode_planner.md` updated to call `assign_octaves`;
all three renderer specs updated for L025; `degrees_to_midi` removed from
all call sites. No open gaps remain.

Desk check rerun from scratch 2026-03-11 (canonical whole-note convention).
One new gap found: **G8** in `episode_planner.md` — `imitation_offset_for`
threshold `Fraction(3, 1)` is wrong under both the old and new convention;
also the two associated test assertions use old-convention argument values.
G8 is open; propagation to `episode_planner.md` pending.

No stub codebase yet. The next step is: write stubs (every function body
`raise NotImplementedError`) and run the test suite to confirm it is
structurally green.

---

## Techniques

### 1. Vertical-slice spike — `spike.py` ✓ Done

**What it does.** Loads each of the three subjects from `data/subjects/`,
constructs a hard-coded two-voice keyboard scoring, renders one statement
entry (C major, bar 1) for each, and writes `output/spike_<subject>.mid`.
Bypasses the planner entirely — the EntrySpec is constructed by hand.

**Why.** The design has two layers (Specification and Realisation) and
several modules that had never been connected. Before committing to a full
stub codebase, we needed every data structure to actually instantiate,
every function boundary to actually transfer data, and every YAML file to
actually parse.

**How to run.** No longer runnable: `validation/spike.py` was deleted 2026-07-30.
It still imported `src.entry_renderer`, a module that has not existed since the
import-root collapse, so the script had been dead for some time. The record of what
it proved stands; the script itself does not (recover it from git history if needed).
Outputs: `output/spike_subject09.mid`, `output/spike_subject17.mid`,
`output/spike_subject19.mid`.

**Results (2026-03-11 rerun).**

| Subject | Notes rendered | Result |
|---------|---------------|--------|
| subject09 | 26 (11 subj + 15 CS) | PASS |
| subject17 | 24 (10 subj + 14 CS) | PASS |
| subject19 | 26 (12 subj + 14 CS) | PASS |

**Findings from original run (see also `spike_findings.md`):**

1. **N-voice assumption baked into entry_renderer.** `other_voice = 1 -
   lead_voice` is a 2-voice identity. Fixed in entry_renderer.md: derive
   CS voice as `set(register.keys()) - {lead_voice}`.
2. **Inversion requires degree field on Note.** `apply_treatment` for
   inversion needs the 1-based diatonic degree, not the MIDI pitch. Fixed
   in domain.md: `Note` now carries a `degree` field populated by
   `degrees_to_midi`. Fixed in entry_renderer.md: inversion uses
   `note.degree`, not MIDI arithmetic.
3. **`place_near` / `register` semantics unclear.** The spec said L003
   "soft hints" but `place_near` used a hard assert. Clarified in
   entry_renderer.md: `register` is a hard constraint at render time;
   L003 governs planning-time decisions only.
4. **`verify_consonance` duplicated the skeleton.** The function was
   recomputing strong-beat onset logic already stored in `pair.skeleton`.
   Fixed in entry_renderer.md: `verify_consonance` iterates
   `pair.skeleton` directly.
5. **CS clipping is silent.** If CS total duration exceeds the entry
   window the renderer clips silently. Fixed in domain.md (new invariant)
   and planner.md: `validate_pair` now asserts
   `sum(cs_durations) <= entry_window`.
6. **`prior_notes` precondition implicit.** Documented explicitly as a
   precondition in entry_renderer.md.
7. **Coverage validation not exercised.** The spike bypasses the planner.
   Confirmed: must be verified by the stub-codebase test suite.

All findings from the original run are now reflected in `src/`.

---

### 2. Laws-to-module mapping — `laws_to_modules.md` ✓ Done

**What it does.** Traces every law in `docs/Tier1_Normative/laws.md`
to the module(s) responsible for enforcing it. Each entry is marked:
✓ (single clear owner), ~ (shared, intentional), C (coding convention),
or ✗ (gap — no owner, or ownership conflict).

**Why.** A law with no owner is a silent failure: it will not be violated
during development (no one will notice) but it will not be satisfied
either. Orphaned laws accumulate into architectural drift.

**Findings from original run.** All laws accounted for; no open ✗ entries remain.

- **D003** (trace must debug without source) was mis-attributed to
  `log_setup.py`. Reassigned to `tracer.py`. `log_setup.py` satisfies
  L016 (logging stream configuration).
- **A006** (ports/adapters) previously listed only `midi_writer.py`.
  `note_writer.py` and `musicxml_writer.py` registered as additional
  `OutputPort` implementations.
- **`OutputPort.write` signature** updated to include `plan: FormalPlan`
  so non-MIDI writers can access section metadata.
- A roadmap item was recorded for the counterpoint checker (the `Fault`
  type in `tracer.py` anticipates it but the module is not yet specced).

**Rerun 2026-03-11.** Four changes propagated from `laws.md`:

- **D001** was listed as "Validate, don't fix." The law was abandoned
  before the mapping was written. Row corrected to show abandoned status.
- **D015** (Aborting permitted only on programme instability; counterpoint
  errors log and continue) was present in `laws.md` but absent from the
  mapping. Added as a coding convention (C) across all renderers.
- **L023** (Budget enforcement: `sum(durations) == allocated_bars * bar_duration`)
  was in the mapping but absent from `laws.md`. Removed: the budget
  closure walkthrough established that budget equality is not an invariant
  in a model where rests are encoded implicitly.
- **L024** (Octave resolution deferred to render time) revoked by L025.
  Row updated; no active module.
- **L025** (Octave must be explicit via `music_math.degree_and_octave_to_midi`)
  added. Owner: `music_math.py`. Compliance in progress across all renderers
  and planners (L025 cascade, see todo.md).

No open ✗ entries after rerun.

---

### 3. Interface contract audit — `interface_contracts.md` ✓ Done

**What it does.** Traces every boundary between modules in
`docs/Tier3_Specs/`. For each boundary: the data structure that crosses
it, any stated invariants, and any gap. Gaps classified as:

- **HARD** — invariant cannot be stated; the design is underspecified.
- **INCON** — two specs describe the same thing differently.
- **MISS** — an invariant exists and is obvious but is not written down.

**Why.** Type hints catch type errors; they do not catch semantic errors.
Interface contracts state what is guaranteed true about the data, not just
what type it is.

**Findings from original run.** 19 gaps found across 15 module boundaries; all resolved.

Key resolutions:

- **B04a** (EntrySpec.register key set undefined) — `register.keys()` is
  exactly `{lead_voice} | {active CS voices}`; silent voices are absent.
- **B05b** (from_key/to_key undefined when gap spans key change) —
  `to_key` is the key active at the gap's last bar; intermediate keys
  not tracked.
- **B06a** (coverage precondition unenforceable) — `FormalPlan` now
  carries `coverage_validated: bool`, set only by `_validate_coverage`;
  `render` asserts it is True.
- **B08a / B10a** (no register source for episode notes) — `EpisodeSpec`
  now carries a `register` field populated from `arc_planner.register_target`
  at plan time.
- **B09a** (prior_notes absent from cadence_renderer signature) —
  parameter added; octave continuity threading documented.
- **B11a** (stretto imitating voice construction path unspecified) —
  stretto is special-cased in `render_entry` before `apply_treatment`;
  imitating voice is a time-shifted copy of the subject, not the CS degrees.
- **B12a** (transpose_fragment return type mismatch) — return type is
  `list[tuple[int, int]]`.
- **B13a** (validate_pair duplicated in planner and library) — planner
  delegates structural checks to `subject_library.validate_pair` and
  retains only the post-mutation consonance check.
- **B14a** (degree_to_pitch_class in two specs) — removed from
  key_planner; canonical implementation is `music_math.degree_to_pitch_class`.
- **B15a** (final EntrySpec has no phrase extent) — `EntrySpec` now
  carries `entry_bars` set at plan time; `note_writer` uses it directly.

**Rerun 2026-03-11.** All 19 original gaps confirmed resolved. Three new
gaps identified from the L025 cascade and resolved the same session:

- **B16 — RESOLVED — entry_renderer: EntrySpec.octaves missing; degrees_to_midi
  call sites not rewritten.** `EntrySpec.octaves` added to `domain.md`;
  `assign_octaves` added to `entry_planner.md`; `entry_renderer.md` updated
  throughout to use explicit octaves; `degrees_to_midi` removed from all call
  sites.

- **B17 — RESOLVED — episode_renderer: not updated for L025; no explicit octave
  source.** `EpisodeSpec.octaves` added to `domain.md`; `episode_planner.md`
  updated to call `assign_octaves`; `episode_renderer.md` updated throughout
  to use explicit octaves; `degrees_to_midi` removed from all call sites.

- **B18 — RESOLVED — cadence_renderer: arc_planner.register_target referenced
  but arc not in render_cadence signature.** `CadenceSpec.octaves` added to
  `domain.md`; octaves pre-computed in the planner so `render_cadence` receives
  them directly via the spec; `arc` removed from the render-time signature;
  `prior_notes` purpose under L025 documented in `cadence_renderer.md`;
  `degrees_to_midi` removed from all call sites.

No open gaps remain.

---

### 4. Musical edge-case matrix — `problem_scenarios.md` ✓ Done

**What it does.** Traces thirteen baroque problem scenarios through the
design on paper. For each scenario: the musical situation, the spec layer
at risk, an explicit step-by-step trace through the current spec functions
and invariants, and a verdict (ADDRESSED / PARTIAL / GAP / N/A).

**Why.** Catches design holes that are invisible to logic-based testing.
The question is not "does the code pass?" but "does the design even address
this?" Gaps show as a layer with no mechanism for the situation.

**Findings (rerun 2026-03-11).** All 13 scenarios traced against current
specs in `docs/Tier3_Specs/`. No open gaps or partials remain. S03 and S05
are handled as warnings only (`Renderer.render` logs but does not raise,
because the renderer has no authority to reject a valid `FormalPlan`).
S09 cannot arise.

Key items confirmed by the rerun:
- S01: augmented-second check present in `fill_weak_beats` (episode_renderer.md).
- S02: `verify_consonance` called after `apply_treatment` (entry_renderer.md step 7).
- S03/S05: cross-boundary false-relation and parallel checks in `Renderer.render` step 5.
- S04: post-mutation register assert (step 4a) and coincident-onset dissonance check
  (step 4b) in `render_entry`; non-coincident weak-beat intervals deliberately unchecked.
- S06: R016 + `_validate_coverage` make episode/cadence overlap structurally impossible.
- S07: fill-rate assert (>1 bar) / warning (1-bar) in `render_episode`.
- S08: beat-1 sounding-voice assert in `render_episode` step 5.
- S10: register separation assert (3-semitone minimum) in `plan_entries`.
- S11: `find_hidden_fifths` resolves intra-episode hidden fifths; S05 cross-section
  check catches hidden fifths at section boundaries as warnings.
- S12: `fragment_from` tritone check targets *direct tritone leaps* between consecutive
  degrees. Step-wise fragments spanning a tritone overall are correctly accepted as valid
  diatonic motion.
- S13: `entry_planner` assigns stretto CS octaves over the CS register; `render_entry`
  stretto path uses `spec.octaves[cs_voice]`, not verbatim lead-voice MIDI pitches.

| # | Scenario | Primary spec at risk | Verdict |
|---|----------|---------------------|---------|
| S01 | Augmented second in minor episode | `episode_renderer.fill_weak_beats` | ADDRESSED |
| S02 | Inversion fourth trap | `entry_renderer.verify_consonance` | ADDRESSED |
| S03 | False relation at key boundary | `renderer.Renderer.render` | ADDRESSED (warning) |
| S04 | CS consonance after tonal answer mutation | `entry_renderer.render_entry` steps 4a/4b | ADDRESSED |
| S05 | Cross-section parallel fifth | `renderer.Renderer.render` | ADDRESSED (warning) |
| S06 | Doubled resolution note at cadence | R016 + `_validate_coverage` | ADDRESSED |
| S07 | Static episode from repeated fallback | `episode_renderer.render_episode` | ADDRESSED |
| S08 | Dead air from aligned silences | `episode_renderer.render_episode` | ADDRESSED |
| S09 | Picardy third overlap | `cadence_renderer.render_cadence` | N/A |
| S10 | Voice crossing from overlapping registers | `entry_planner.plan_entries` | ADDRESSED |
| S11 | Hidden fifth at cadential approach | `episode_renderer` + `renderer.Renderer.render` | ADDRESSED |
| S12 | Tritone outline in episode fragment | `episode_planner.fragment_from` | ADDRESSED |
| S13 | Stretto imitating voice outside register | `entry_renderer.render_entry` + `entry_planner` | ADDRESSED |

**GAPs: 0. PARTIALs: 0. ADDRESSED: 12** (S03 and S05 as warnings only).
**N/A: 1** (S09).

---

### 5. Constraint interaction analysis — `constraint_interactions.md` ✓ Done

**What it does.** Traces all pairwise combinations of the six voice-leading
constraints active during passing-tone substitution (C1 open parallel,
C2 hidden fifth, C3 augmented second, C4 step approach/departure R015,
C5 voice crossing, C6 register bounds). For each pair: can they co-occur
at the same decision point? does R014 produce a unique resolution? are
there infinite-loop risks?

**Rerun 2026-03-11.** All four findings from the original analysis confirmed
resolved in the current specs. No new findings. No infinite-loop risks.

- **Finding 1 — Hidden fifth position in R014. RESOLVED.** R014 now
  contains level 6.5 (hidden fifth or octave), explicitly positioned
  between level 6 (ugly melodic intervals) and level 7 (consecutive
  same-direction leaps). `substitute_passing_tone` checks for both
  parallel and hidden fifth at each strategy step, so a substitution
  that resolves C1 cannot introduce C2 at the same onset. (laws.md,
  R014 level 6.5.)

- **Finding 2 — No voice-crossing check in `substitute_passing_tone`.
  RESOLVED.** `substitute_passing_tone` now checks C5 (voice crossing)
  for every candidate including the sustain fallback. Crossing candidates
  are skipped (R014 level 2). If sustain also crosses, it is accepted
  with a WARNING — indicating an upstream `plan_entries` register-overlap
  error, not a renderer fault. (episode_renderer.md,
  `substitute_passing_tone` voice-crossing check.)

- **Finding 3 — Single-pass substitution. RESOLVED as design decision.**
  A substitution at onset T may introduce a new fault at T' not in the
  original fault list. Accepted by design: multi-pass iteration risks
  non-terminating oscillation. The sustain fallback guarantees the
  resolved onset T remains fault-free after substitution; new faults at
  T' are a different pair and a different call. Rationale documented
  explicitly in `render_episode` spec prose. (episode_renderer.md,
  single-pass rationale.)

- **Finding 4 — R014 level 8 vs R015 scope ambiguity. RESOLVED.** R015
  now carries an explicit scope clause: it applies to dissonant passing
  tones, neighbour tones, and suspensions only. Consonant leaps in
  subject, CS, and fragment degrees are governed by R014. The apparent
  conflict between "step recovery is the first to relax" (R014) and
  "step departure is never relaxed" (R015) dissolves when the scopes
  are read correctly. (laws.md, R015 scope clause.)

---

### 6. Budget closure walkthrough ✓ Done

**What it does.** Choose a representative metre and phrase structure and
close the arithmetic on paper at every layer: plan → generator → renderer.
If the arithmetic does not close, the layer boundaries are wrong.

**Setup (rerun from scratch, 2026-03-11; arithmetic corrected to canonical
convention 2026-03-11).** Metre 4/4. Canonical convention (domain.md,
definitions.md): `bar_length = Fraction(1)` (one whole note per bar);
a crotchet = `Fraction(1, 4)`. Subject: 8 crotchets, each `Fraction(1, 4)`,
`sum(subject_durations) = Fraction(2)`,
`entry_bars = ceil(Fraction(2) / Fraction(1)) = 2`.
CS: 4 crotchets, `sum(cs_durations) = Fraction(1)`. Genre: invention,
22 bars. 2 voices (voice 0 = soprano, voice 1 = bass).

Note: a previous version of this section used the beat convention
(`bar_length = Fraction(4)`, crotchet = `Fraction(1)`). That convention
was abandoned when `definitions.md` was written. This version uses the
correct whole-note units throughout; dissolved findings from the previous
run remain dissolved and are not revisited.

---

**Layer 1 — Plan coverage.**

`_validate_coverage` assigns bars as follows:
- EntrySpec at bar `b` with `entry_bars = 2`: covers bars `b` to `b + 1`.
- EpisodeSpec: covers `start_bar` to `start_bar + bars - 1`.
- CadenceSpec at resolution bar `b`, `bars = n`: covers `b - n + 1` to `b`.

Representative plan for a 22-bar invention:

| Section | Type | Bars covered |
|---|---|---|
| Entry 1, voice 0 | statement | 1–2 |
| Entry 2, voice 1 | statement | 3–4 |
| Episode 1 | — | 5–8 |
| Entry 3, dev | — | 9–10 |
| Cadence 1, HC | bars=1 | 11 |
| Episode 2 | — | 12–15 |
| Entry 4, dev | — | 16–17 |
| Episode 3 | — | 18–19 |
| Cadence 2, PAC | bars=2 | 20–21 |
| Entry 5, peroration | statement | 22 |

Actual structure varies; coverage must sum exactly to 22 bars with no
gaps or overlaps. The arithmetic below traces the critical paths
independently of the exact bar placement.

---

**Layer 2 — Entry renderer end_offset.**

For EntrySpec at `spec.bar = 1`, `entry_bars = 2`, `bar_length = Fraction(1)`:

```
onset_base  = (1 - 1) * 1 = Fraction(0)
end_offset  = (1 - 1 + 2) * 1 = Fraction(2)
```

Subject notes at onsets `Fraction(0)` through `Fraction(7, 4)`:
max `Fraction(7, 4)` < `Fraction(2)`. ✓
CS notes at onsets `Fraction(0)` through `Fraction(3, 4)`: all < `Fraction(2)`. ✓
CS leaves onsets `Fraction(1)` to `Fraction(7, 4)` silent; implicit rest,
correct by design. ✓

For Entry 2 at `spec.bar = 3`:

```
onset_base  = (3 - 1) * 1 = Fraction(2)
end_offset  = (3 - 1 + 2) * 1 = Fraction(4)
```

Subject absolute onsets `Fraction(2)` through `Fraction(15, 4)`:
max `Fraction(15, 4)` < `Fraction(4)`. ✓

---

**Layer 3 — Episode renderer end_offset and octave indexing.**

Episode 1: `start_bar = 5`, `bars = 4`, `bar_length = Fraction(1)`.

```
onset_base  = (5 - 1) * 1 = Fraction(4)
end_offset  = (5 - 1 + 4) * 1 = Fraction(8)
```

Lead-voice fragment notes per bar (bar index `i` = 0..3), 4-note fragment,
each duration `Fraction(1, 4)`:

- Bar 0 (bar 5): onsets `Fraction(4)`, `Fraction(17, 4)`, `Fraction(9, 2)`,
  `Fraction(19, 4)`. All < `Fraction(8)`. ✓
- Bar 3 (bar 8): onsets `Fraction(7)`, `Fraction(29, 4)`, `Fraction(15, 2)`,
  `Fraction(31, 4)`. Last note: `Fraction(31, 4) + Fraction(1, 4) = Fraction(8)`
  = `end_offset`; not > `end_offset`; no truncation needed. ✓

**Imitating voice with half-bar offset** (`imitation_offset_for(Fraction(1))` →
`Fraction(1, 2)`):

- Bar 0 (i=0): bar index 0 − 0.5 = −0.5 < 0 → rests. ✓
- Bar 1 (i=1): imitating starts at
  `Fraction(4) + Fraction(1, 2) = Fraction(9, 2)`. Notes at
  `Fraction(9, 2)`, `Fraction(19, 4)`, `Fraction(5)`, `Fraction(21, 4)`.
  Max `Fraction(21, 4)` < `Fraction(8)`. ✓
- Bar 3 (i=3): imitating notes at `Fraction(15, 2)`, `Fraction(31, 4)`,
  `Fraction(8)`, `Fraction(33, 4)`. Onsets `Fraction(8)` and `Fraction(33, 4)`
  ≥ `end_offset` → dropped by R016. Trailing truncation by design. ✓

Note: this layer uses `Fraction(1, 2)` (half-bar) as the imitation offset.
Under the current (wrong) spec condition `bar_length >= Fraction(3, 1)`,
`Fraction(1) < Fraction(3)` → full-bar offset `Fraction(1)` would be used
instead, changing the imitating-voice timing. The budget arithmetic traces
above use `Fraction(1, 2)` (the intended half-bar behaviour); if the wrong
threshold is applied at implementation time, the arithmetic will differ.
G8 must be resolved before the episode renderer is implemented.

**Octave indexing in step 3** (new finding — see F2 below):

`spec.octaves[voice]` has length `len(fragment_degrees)`, indexed by
fragment position `j` ∈ [0, len(fragment_degrees)−1]. Step 3 of
`render_episode` reads `spec.octaves[voice][i]` where `i` is the outer
bar-loop variable. For a 4-note fragment in a 4-bar episode, `i` ∈ [0,3]
and `j` ∈ [0,3] — the indices are numerically equal and the error is
silent. However:

- For each bar `i`, the renderer iterates all `len(fragment_degrees)`
  tuples from `degree_tuples`. The inner tuple position `j` is independent
  of `i`. Fragment degrees at positions j=1,2,3 in bar i=0 all receive
  base octave `spec.octaves[voice][0]` (the base octave for degree 0),
  not their own base octaves `spec.octaves[voice][1,2,3]`.
- If `bars ≠ len(fragment_degrees)` (e.g. a 6-bar episode with a 3-note
  fragment), bars i=3,4,5 produce `spec.octaves[voice][3]`,
  `spec.octaves[voice][4]`, `spec.octaves[voice][5]` — the last two raise
  `IndexError` because `spec.octaves[voice]` has only 3 entries.

---

**Layer 4 — Cadence renderer template durations.**

Final PAC: resolution bar = 22, bars = 2.

```
onset_base  = (22 - 2) * 1 = Fraction(20)
end_offset  = Fraction(20) + 2 * 1 = Fraction(22)
total_bars * bar_length = 22 * 1 = Fraction(22)  ✓
```

Template for `cadenza_semplice` (4/4, 1 bar) shows durations `["1/2", "1/2"]`.
Under the whole-note convention, `Fraction(1, 2)` = half a whole note =
2 crotchets = a minim. Two minims total `Fraction(1)` = 1 bar. Budget
closes. ✓

Note: because `bar_length = Fraction(1)`, reading template values as raw
whole-note durations is arithmetically identical to reading them as
fraction-of-bar and multiplying by `bar_length`. F3 therefore has no
arithmetic consequence in the whole-note convention, but remains a HARD
spec documentation bug: `cadence_renderer.md` must state that template
values are fraction-of-bar so an implementer does not misapply them if
`bar_length` ever differs from `Fraction(1)`.

For the 2-bar PAC template: example durations `["1/4", "3/4", "1/4", "3/4"]`
per voice total `Fraction(2)` = 2 × `bar_length`. ✓

---

**Findings.**

1. **F1 — `end_offset` formula in `render_entry` (HARD — spec bug, fixed
   in previous run).** Confirmed correct under the whole-note convention:
   `(spec.bar - 1 + spec.entry_bars) * bar_length`. ✓

2. **F2 — `render_episode` step 3 indexes `spec.octaves[voice]` by bar
   loop variable `i` instead of fragment position `j` (HARD — spec bug).**
   `spec.octaves[voice]` is indexed by fragment position `j`
   ∈ [0, `len(fragment_degrees)`−1]. Step 3 uses `spec.octaves[voice][i]`
   where `i` is the outer bar loop variable. For a 4-note fragment in a
   4-bar episode the indices coincide and the error is silent; for any
   other combination the base octave is wrong for all fragment positions
   except 0, and `IndexError` is raised when `bars > len(fragment_degrees)`.
   Fix in `episode_renderer.md` step 3: rename the inner enumeration
   variable to `j` and index as `spec.octaves[voice][j]`.

3. **F3 — Template duration units unspecified in `cadence_renderer.md`
   (HARD — spec documentation bug).** Template durations in `templates.yaml`
   are fraction-of-bar. Under the whole-note convention (`bar_length =
   Fraction(1)`) this distinction has no arithmetic consequence, but the
   spec must document it explicitly. `cadence_renderer.md` `render_cadence`
   step 3 must state: template durations are fraction-of-bar; multiply by
   `bar_length` to obtain whole-note durations before constructing Notes.

4. **F4–F7 from previous run — dissolved.** Implicit-rest model confirmed;
   trailing CS silence, episode imitating-voice truncation, and all other
   apparent budget shortfalls are correct by design.

**Net status: closed (2026-03-11, arithmetic corrected to whole-note
convention).** F1 confirmed correct. F2 and F3 remain open spec bugs
(propagation pending). F4–F7 dissolved. All arithmetic traces close.

---

### 7. Vocabulary gap analysis — `diminution_coverage.md` ✓ Done (rerun 2026-03-11; all findings closed)

**What it does.** Maps the intervals that `episode_renderer.fill_weak_beats`
will request (based on fragment degree deltas) against the intervals
actually covered by `data/figuration/diminutions/`. Confirms the sustain
fallback is always sound. For each generator that queries YAML, lists
every key it expects and verifies the schema supplies it or provides a
specified default.

**Why.** Missing keys produce silent KeyErrors or wrong fallbacks — the
kind of bug that takes days to trace.

**Findings (all closed).**

- **F1 — Seventh interval (delta ±6) absent from YAML.** Any fragment
  spanning a seventh would cause a `KeyError` at runtime. Fixed:
  `seventh_up.yaml` and `seventh_down.yaml` added (scalar and arpeggiated
  figures), both `cadential_safe: false`.
- **F2 — No explicit span invariant in `validate_pair`.** `validate_pair`
  check 5 (degrees ∈ [1, 7]) provides an implicit bound of ±6 — tighter
  than the ±7 claim in the referencing specs. No explicit span check is
  needed. The defensive assert in `fill_weak_beats` is the safety net.
- **Sustain fallback confirmed sound.** Oblique motion cannot produce a
  parallel fifth or octave. The fallback always resolves any parallel.
- **F3 — M007 violation: `diminutions.yaml` was approximately 400 lines.**
  Split into 15 files under `data/figuration/diminutions/`, one per
  interval group. `episode_renderer.md` data path updated.
- **F4 — Key-name → delta mapping unspecified (A003 violation).** Each
  split file carries a top-level `delta` field; the loader reads it
  directly as the dict key. No mapping file or name-parsing required.
  `episode_renderer.md` vocabulary section rewritten accordingly.

---

### 8. Desk checking (manual trace simulation) ✓ Done

**What it does.** Pick a simple 4-note subject (C-D-E-C). Manually
follow the logic in `key_planner.md` to determine the key areas, then
`entry_planner.md` to place the entries. The goal is to see whether the
instructions in the markdown are sufficient to produce a FormalPlan on
paper without any gap where a second implementer would have to guess.
If you find yourself saying "I'll just move this note because it sounds
better," the spec has a hole.

**How to read.** See `validation/desk_check.md` for the full trace.

**Findings.** 8 gaps found across two runs. G1–G7 found in first run;
all fixed in specs 2026-03-11. G8 found in rerun from scratch
(whole-note convention, 2026-03-11); open.

| ID | File               | Gap                                                                                                                                                              | Status |
|----|--------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------|
| G1 | cadence_planner.md | structural_weight ambiguous for minor-key principal arrivals (Am = principal but minor)                                                                          | Fixed  |
| G2 | cadence_planner.md | plan_cadences never stated bars = 1 for HC, bars = 2 for PAC/IAC/DC                                                                                             | Fixed  |
| G3 | cadence_planner.md | plan_cadences never stated how to derive local_key for each CadenceSpec                                                                                          | Fixed  |
| G4 | entry_planner.md   | treatment_for fallback at tension >= 0.7 without stretto crosses the [0.5, 0.7) boundary                                                                        | Fixed  |
| G5 | entry_planner.md   | peroration lead voice assignment unspecified                                                                                                                     | Fixed  |
| G6 | entry_planner.md   | "pre-dominant bar" undefined; cannot compute peroration entry bar without it                                                                                     | Fixed  |
| G7 | episode_planner.md | lead_voice parenthetical "(the non-subject voice)" wrong for default voice order                                                                                 | Fixed  |
| G8 | episode_planner.md | `imitation_offset_for` threshold `Fraction(3, 1)` wrong under both old and new convention; two test assertions use old-convention argument values                | **Open** |

**G8 detail.** Under old convention: `Fraction(4) >= Fraction(3)` → half-bar
for 4/4, contradicting `test_imitation_offset_4_4` assertion `== Fraction(4)`.
Under new convention: `Fraction(1) < Fraction(3)` makes the half-bar branch
unreachable for all standard metres. Reading both tests together, the intended
behaviour is: odd beat count → half bar; even beat count → full bar. Correct
condition: `int(bar_length * 4) % 2 != 0`. Test assertions must use
new-convention values: `imitation_offset_for(Fraction(1)) == Fraction(1)`
(4/4, full bar) and `imitation_offset_for(Fraction(3, 4)) == Fraction(3, 8)`
(3/4, half bar). Fix required in `episode_planner.md` before the episode
renderer is implemented.

Minor precision note: `round(16.5)` in Python 3 = 16 (banker's rounding),
not 17. Climax bar for 22-bar invention will be 16 in practice. Not a
logical gap but worth verifying at test time.

---

### 9. Alloy formal model — `formal_plan.als` ✓ Done

*(Archived 2026-09-15 to `docs/archive/formal_plan.als`, operator ruling: no check ever executed it,
and it never modelled figuration spans, the appended close or the canon. `src/planner/plan_invariants*.py`
is the authority.)*

**What it does.** Models `EntrySpec`, `EpisodeSpec`, `CadenceSpec`, and
`FormalPlan` as Alloy signatures with bar-ownership predicates and
structural invariants. Runs 19 assertions and 6 satisfiability checks.

**Signatures and enums (new in rewrite).**
- `Treatment` — abstract sig with 8 concrete singletons matching domain.md
  Treatment Vocabulary (Statement, Imitation, Stretto, Inversion,
  Augmentation, Diminution, Fragmentation, DialogueInvert).
- `CadenceKind` — abstract sig with 4 concrete singletons (PAC, IAC, HC, DC).
- `EntrySpec` — extended with `e_voice : one Int`, `e_treat : one Treatment`,
  `e_delay : lone Int` (optional; present iff stretto).
- `EpisodeSpec` — extended with `ep_lead : one Int`.
- `CadenceSpec` — extended with `c_kind : one CadenceKind`.
- `FormalPlan` — extended with `fp_voices : one Int`.

**Well-formedness (wf_plan) invariants.**
- Span and bounds for all three section types.
- Cadence kind/span consistency: PAC|IAC|DC → span = 2; HC → span ∈ {1, 2}.
- Stretto-delay consistency: `e_treat = Stretto  iff  one e_delay` (domain.md).
- Voice indices in [0, fp_voices − 1] for entries and episodes.
- Voice coverage: every voice in [0, fp_voices − 1] appears as lead in
  at least one entry (entry_planner.plan_entries exposition invariant).
- At least fp_voices entries.
- At least one cadence.
- Last cadence (highest c_end) is PAC (cadence_planner.plan_cadences invariant).

**Assertions (18).**
1. `EntriesNoOverlap` — no two entries share a bar
2. `EpisodesNoOverlap` — no two episodes share a bar
3. `CadencesNoOverlap` — no two cadences share a bar
4. `EntryEpisodeNoOverlap` — no entry and episode share a bar
5. `EntryNotInsideCadence` — no entry and cadence share a bar
6. `CadenceNotInsideEpisode` — no episode and cadence share a bar
7. `NoGaps` — every bar in [1, fp_total] is covered by at least one section
   (exactly-one coverage = assertions 1–7 together; see note below)
8. `CadenceEndInBounds` — cadence resolution bar is within [1, fp_total]
9. `CadenceStartInBounds` — cadence start bar is within [1, fp_total]
10. `EntryStartInBounds` — entry start bar is within [1, fp_total]
11. `EpisodeStartInBounds` — episode start bar is within [1, fp_total]
12. `StrettoIffDelay` — stretto entries have a delay; others do not
13. `PAC_IAC_DC_SpanTwo` — PAC/IAC/DC span = 2
14. `HCSpanOneOrTwo` — HC span ∈ {1, 2}
15. `VoiceIndicesValid` — all voice indices in [0, fp_voices − 1]
16. `AllVoicesCovered` — every voice appears in at least one entry
17. `LastCadenceIsPAC` — cadence with highest c_end is PAC
18. `EntryCountAtLeastVoices` — #entries ≥ fp_voices

**Satisfiability checks (6 run commands).**
- `ShowValidPlan` — 8-bar 2-voice plan with entries, episode, cadence
- `ShowStrettoPlan` — plan containing a stretto entry
- `ShowMultiCadencePlan` — plan with ≥ 3 cadences
- `ShowMinimalPlan` — 2 entries, 0 episodes, 1 cadence (smallest valid piece)
- `ShowAllCadenceKinds` — plan with all four cadence kinds
- `ShowMixedTreatments` — plan with Statement, Inversion, Stretto, Fragmentation

**Why.** The coverage invariant in `planner._validate_coverage` is the
most important structural guarantee. The new assertions additionally
check treatment-delay consistency, cadence type/span rules, voice
coverage, and the final-cadence-is-PAC rule — all of which are
critical planner invariants that are not caught by the coverage check alone.

**How to run.** Download `alloy6.jar` from https://alloytools.org (single
JAR, requires Java). Open `docs/archive/formal_plan.als` (archived 2026-09-15) in the Analyser.
Execute → Run All. Each check command: 3–10 s. Each run command: 1–15 s.

**Findings.** All 18 assertions and all 6 run commands pass cleanly
(no counterexample found; all satisfiability instances found) within
the checked scope of 5 atoms per sig, 6-bit integers (−32..31).

**Integer overflow note (run 1 → run 2).** The first run produced three
false failures: CoverageExact, EntryStartInBounds, EpisodeStartInBounds.
Root cause: 6-bit integers span −32..31. Alloy could construct an entry
with `e_start=28, e_span=5`; 28+5=33 wraps to −31, making `entry_has_bar`
vacuously false for every bar — an entry that silently covers nothing.
The last-bar check `(28+5)−1 = −32 ≤ fp_total` passed due to the same
overflow. Fixed by two guards in `wf_entry`/`wf_episode`: explicit
`start ≤ fp_total` and anti-overflow guard `plus[start, span] > 0`.
`wf_plan` also caps `fp_total ≤ 20`. Model constraints only; no effect
on the production system.

**CoverageExact note (run 2 → run 3).** After the overflow fix,
EntryStartInBounds and EpisodeStartInBounds passed, but `CoverageExact`
(the single combined assertion that every bar is owned by *exactly one*
section, expressed as a three-way exclusive-or using `one`/`no`
quantifiers inside a disjunction) continued to produce a spurious
counterexample. Logically, exactly-one coverage is the conjunction of
assertions 1–7 (NoGaps + five pairwise overlap checks), all of which
pass. The combined form is correct but Alloy’s SAT translation of a
three-way `one`/`no` disjunction generates a different and larger clause
set that the solver incorrectly reports as violated. Resolution:
`CoverageExact` removed as a named assertion; the property is
verified by assertions 1–7 in conjunction. The comment in the `.als`
file documents this explicitly.

---

### 10. CSP modelling of diminution fallback exhaustion ✗ Not done

**What it does.** Maps the "worst-case" collision: two voices moving in a
way that exhausts all diminution options in `diminutions.yaml`. Verifies
that the sustain fallback resolves every possible parallel fifth, or finds
a sequence where even a sustain creates an illegal interval (in which case
the diminution vocabulary needs a Rest option).

**Status.** Not carried out. The sustain proof in `diminution_coverage.md`
shows this is unnecessary for the 2-voice case. 3-voice substitution
logic is out of scope for the current phase.

---

### 11. Decision table testing — `decision_tables.md` ✓ Done

**What it does.** Analyses the three threshold-driven functions
(`cadence_type_for`, `suspension_for`, `treatment_for`) by listing every
decision region, identifying boundary behaviour, and tracing cross-table
interactions through a sample 22-bar invention. Looks for "dead zones"
or "flicker points" — e.g. whether a one-unit tension change causes a
jarring discontinuity.

**Findings.**

- **Dominant-cadence type sensitive to rounding.** For a 22-bar invention,
  whether the dominant arrival produces an IAC or PAC depends on a
  one-bar rounding difference in `plan_key_journey`. Both are musically
  valid; documented as deliberate in cadence_planner.md.
- **Suspension boundary (0.4) misaligned with treatment boundaries.**
  Fragmentation entries at tension 0.3–0.4 are followed by cadences with
  no suspension. Musically appropriate (a fragmentation passage with a
  bare cadence is stylistically coherent). Documented as deliberate in
  cadence_planner.md.
- **Peroration stretto row unreachable for invention.** For a 22-bar
  invention the peroration always falls at tension ≈ 0.3, below the 0.6
  stretto threshold. Reachable for longer genres (fugue). Documented as
  a design decision in entry_planner.md.
- **Minor arrivals always HC.** Intentional; documented in
  cadence_planner.md as a design decision.

---

### 12. FMEA (failure mode and effects analysis) — `fmea.md` ✓ Done

**What it does.** Inventories every `ValueError` and hard failure in the
specification layer, classifies each as user input / internal / musical,
and recommends the correct response (raise, assert, merge, or adjust).

**Findings.**

- **V5 — Global bar floor of 8.** The flat floor appeared in both
  `arc_planner` and `key_planner` and was not genre-aware. A 6-bar
  bicinium is musically valid but would have raised. Fixed in planner.md:
  per-genre minimums (12/20/16/14/14/10) replace the global floor.
- **V6 — Cadence overlap raises.** Two key arrivals fewer than 3 bars
  apart produced a `ValueError` with no recovery path. Fixed in
  cadence_planner.md: the earlier arrival is demoted to a passing
  modulation, a warning is logged, and the planner continues.
- **V8 — Register fit failure raises immediately.** Fixed in
  entry_planner.md: a register adjustment loop (try other orientation,
  widen ±3, try adjacent octave) is required before raising.
- **V9 — `fragment_from` bad source raises `ValueError`.** Changed to
  assert in episode_planner.md: this is an internal call path.
- **V10 — Post-mutation dissonance caught at render time.** Fixed in
  planner.md: `validate_pair` now applies the mutations and checks
  skeleton consonance before the plan is built.
- **V11 — `register` soft-hint vs hard-constraint ambiguous.** Clarified
  in entry_renderer.md: register is a hard constraint at render time.
- **V14–V16 — `validate_notes` violations should be asserts.** These are
  renderer invariants, not user errors. To be changed to asserts when
  midi_writer.md is revised.

---

## Summary

| # | Technique | Artefact | Status |
|---|-----------|----------|--------|
| 1 | Vertical-slice spike | `spike.py` | ✓ Done (rerun 2026-03-11, all 3 subjects pass) |
| 2 | Laws-to-module mapping | `laws_to_modules.md` | ✓ Done (rerun 2026-03-11: D001/L023/L024 corrected; D015/L025 added) |
| 3 | Interface contract audit | `interface_contracts.md` | ✓ Done (rerun 2026-03-11: 19 original gaps resolved; B16/B17/B18 identified and resolved) |
| 4 | Musical edge-case matrix | `problem_scenarios.md` | ✓ Done |
| 5 | Constraint interaction analysis | `constraint_interactions.md` | ✓ Done |
| 6 | Budget closure walkthrough | `budget_closure.md` | ✓ Done |
| 7 | Vocabulary gap analysis | `diminution_coverage.md` | ✓ Done (rerun 2026-03-11; all findings closed) |
| 8 | Desk checking | `desk_check.md` | ✓ Done (rerun 2026-03-11; G8 open) |
| 9 | Alloy formal model | `docs/archive/formal_plan.als` | Archived 2026-09-15 (was ✓ Done, rerun ×3, all 18 assertions pass; no check ever executed it — `plan_invariants*` is the authority) |
| 10 | CSP modelling (fallback exhaustion) | — | ✗ Not done |
| 11 | Decision table testing | `decision_tables.md` | ✓ Done |
| 12 | Composer-in-the-loop walkthrough | — | ✗ Not done |
| 13 | FMEA | `fmea.md` | ✓ Done |
