# v1.2 plan — functional harmony + rhetoric calibration

Status: RATIFIED in chat 2026-06-11; EXECUTED 2026-06-11 (commits
M1-M7, see workflow/completed.md). Batch in output/v1_2 awaiting the
third listening. One scoping deviation for operator review: Phase R
item 6 (anacrusis) was realised at the PLACEMENT layer (genre-level
entrance breath applied by the renderers) rather than inside
km_rhythm_templates.yaml — the formal plan pins statements to bar
starts (R016/coverage), so an upbeat is a property of placement, and
the template route would have required surgery through the frozen v8
generator. The audible gesture (rest + off-beat entrance at every
statement) is delivered. Operator rulings:
- **OD-1 = option B2** (function-warranted chromaticism): a chromatic
  inflection is legal exactly where the HarmonicGrid declares a
  function whose chord requires it — the leading tone under dominant
  function, including the leading tone of a tonicised degree
  (secondary dominants), in both modes. Inside D spans the melodic
  convention applies: raised 6 only ascending 6-7-1, natural 6/7
  descending. Under T/PD the L007 natural-minor rule stands
  untouched. The laws.md amendment lands in the same commit as the
  grid-aware checker.
- **OD-2 = harpsichord**: the .mid stamps the General MIDI
  harpsichord program (score-level instrument designation, S001
  compatible). Tempo/dynamics shaping remains out of scope.
- **Batch composition**: 3 C major + 2 A minor. Seeds 42/7/13 stay on
  briefs/v1_freude_c.yaml (C major, Freude, arch); seeds 99/2026 move
  to a new A minor brief (Klage — the minor affect whose key_set
  contains Am; episodic curve per ruling 4). Output: output/v1_2.
  The A minor pieces exercise the OD-1 leading-tone machinery.

Trigger: second listening verdict on output/v1_1 (recorded with full
diagnosis in workflow/bob_chaz_v1_batch.md, 2026-06-11): "None could
be Bach, barely baroque... new-age... plodding, lack punch...
suspensions not daring... syncopation out of character." The v1.1
rhetoric devices landed but the ceiling the operator hears is
harmonic: aeolian modality (L007/L010 as written) plus pandiatonic
drift (ruling 5's harmony-by-transposition). This is precisely the
evidence ruling 5 and v1_1_plan.md item 5 deferred the HarmonicGrid
for. Phase H executes that item; Phase R is the small rhetoric
calibration pass running alongside.

Design base: docs/Tier5_Guides/harmony_design.md (schema-annotated
block harmony — the harmony is data declared upstream, not inferred
from pitches; A003).

## Phase H — HarmonicGrid

1. **Functional grid.** The planner produces a per-bar/half-bar grid
   of harmonic functions (T/PD/D, plus secondary dominants V/V and
   V/vi), one ChordLabel per slot. The episode and entry solvers
   consume the grid as chord-tone context, replacing the current
   per-repetition transposed numerals
   (episode_renderer._harmonic_context_for_repetition). Harmony
   becomes planned and functional rather than emergent from
   sequential transposition. Grid in the trace (D003).

2. **Leading tone under dominant function.** Wherever the grid says
   dominant function in a minor key, the raised 7th (and raised 6th
   ascending toward it) is the correct scale inflection — not only at
   cadence stamps. REQUIRES the L007/L010 amendment (decision OD-1
   below). Without it this item is illegal and the aeolian wash
   stays.

3. **Functional bass at phrase joints.** At function changes (grid
   slot boundaries coinciding with phrase joints), the lower voice
   takes root motion in fifths. Between joints it remains a free
   contrapuntal line — this is a joint constraint, not a continuo
   reduction.

4. **Dominant preparation.** 1-2 bars of D-prolongation before every
   PAC and before the final close, realised via the pedal_dominant
   treatment (data/treatments/treatments.yaml — currently defined but
   unreachable). Closes stop arriving cold.

5. **Harmonic-rhythm acceleration.** Grid slot duration shortens
   approaching cadences (whole-bar -> half-bar functions), giving the
   drive into the close that uniform harmonic rhythm denies. Selection
   is data (constants table / YAML), not if-chains (A001).

## Phase R — rhetoric calibration (alongside, small)

6. **Anacrusis.** Add upbeat-start kopfmotiv templates to
   data/rhetoric/km_rhythm_templates.yaml and handle non-zero first
   onsets through the consumers (subject generator rhythm skeleton,
   entry/exordium placement). Today every template starts on the
   downbeat — the batch-wide flat-footedness is this single fact.
   NOTE: anacrusis templates change which rhythms seeds select — this
   does NOT touch the frozen v8 selection logic (templates are data
   the generator already reads), but new template rows alter output
   for seeds that select them. Flagged so ratification is informed;
   ruling 3 freezes behaviour, and adding data rows is a behaviour
   change for affected seeds.

7. **Suspension chains + tie discipline.** Reward consecutive
   suspensions (7-6 chains over consecutive strong beats) in the
   episode solver; concentrate them pre-cadentially; restrict the HC1
   tie license to pre-cadential zones and chain contexts (kills the
   out-of-character free syncopation); move the CS suspension weights
   in data/rules/cs_weights.yaml off zero. The weight move is the
   designed wire-but-zeroed calibration step from ruling 3 /
   v1_1_plan.md item 1 — it ends byte-identical v8 CS output by
   design. The subject line itself stays frozen.

8. **Harpsichord program in the .mid.** Stamp General MIDI program 6
   (harpsichord) in _write_mid (src/exordium/exordium_writer.py)
   instead of the default piano. Proposed S001 reading: program
   designation is score-level instrumentation (the brief already
   names an instrument), not performance practice. Tempo shaping,
   dynamics, rubato remain out of scope regardless. Decision OD-2.

## Operator decisions — RULED 2026-06-11 (see Status block)

- **OD-1 — L007/L010 amendment: option B2 ratified.** The warrant for
  chromatic inflection moves from position-in-phrase to
  declared-function. Amended law text (lands with the grid-aware
  checker commit): chromatic tones are permitted exactly where the
  HarmonicGrid declares a function whose chord requires them; the
  melodic minor convention (raised ascending toward the tonicised
  tonic, natural descending) governs non-chord tones inside D spans;
  everywhere else natural minor stands.

- **OD-2 — harpsichord program: ratified as score notation.** GM
  program 7 (harpsichord; program_change value 6) stamped per
  channel. Tempo/dynamics shaping stays out of scope.

### Carried over, still pending (not blocking v1.2 start)

- **D013 pair gate location** (workflow/todo.md): driver-side
  selection vs amending the frozen generator. Decision deferred to
  after a listening session by the standing note; remains open.
- **Finding #0008 fault backlog**: 65 faults in the v1_1 batch,
  taxonomised. Phase H moves the dashboard again (new devices, new
  seams); the backlog strategy should be ruled with or after v1.2.
- **Criterion-2 zero-fault gate**: still unresolved; current default
  is listening with the dashboard visible.

## Acceptance

1. Deterministic: same brief + seed -> byte-identical .note/.mid
   (changes to output across versions are by design; determinism
   within a version is the invariant).
2. Regenerated 5-seed batch in output/v1_2 (v1 and v1_1 batches kept
   for A/B/C listening), with dashboard.
3. Traces show the grid, leading tones under D function, dominant
   preparation bars, anacrusis onsets, and suspension chains actually
   occurring (D003).
4. Bob -> Chaz checkpoint appended to workflow/bob_chaz_v1_batch.md.
5. Gate: third operator listening (criterion 5).

## Ground rules (unchanged)

- Subject generator frozen at v8 (ruling 3); items 6-7 touch only
  data files and the CS/episode solvers, with the freeze caveats
  stated inline above.
- One commit per milestone; workflow/tools/validate.py + full pytest
  green before every commit; doc drift fixed in-commit (laws.md and
  the Tier4/Tier5 docs touched by OD-1 and the grid update in the
  same commits as the behaviour).
