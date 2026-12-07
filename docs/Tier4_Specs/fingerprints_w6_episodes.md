# Spec: fingerprints W6 — the episode alphabet, and one episode that breathes

W6 studies how an imitative episode joins the surrounding spans. Its sequence panels, links and texture experiments were built in stages. Read the dated status beside each stage before applying its proposal to the current planner.

**Status (2026-09-28):** §3.6, the SEQUENCE UNIT, was built to B6 on its own branch and DROPPED by the operator; the branch and every parked W6 attempt were deleted (§3.6 below is the record).
**Status (2026-09-24, restated 2026-09-29):** §3.5 is not built on `master`: two attempts were built and refused by blind Bob (3.5.R; both branches deleted 2026-09-28). The operator has answered its open question: links become shorter (charter §5.1 item 20) and are designed WITH THE KEY PLAN (item 33, ruled 2026-09-28), so §3.5's link texture goes with the key-plan design, not with a W6 step. §3.6, the sequence unit it was to follow, was DROPPED 2026-09-28.
**Status (2026-09-23):** §3 (the `D.sequence` panel as a sequence) BUILT on `s/w6-sequence` under
its settled §3.1; the rest as below. **Status (2026-09-22):** NOT BUILT, save two sub-parts absorbed elsewhere and on `master`: the
skeleton source chosen by the walked device, then by the gap's two seams (W1 `d757106fb`, S2b
`68437bdce`, 2026-09-19; §2 records it), and "the fill made honest" (#0499, `a001d03e6`,
2026-09-21; item 5 below and §4 record it). None of §2's CS-led sources, §3's sequence draw, §4's
release augment, §5's carrier and ladder, §6's follower rule, §7's invariants or §8's tests is on
`master` (`4680697a4`). Session S6, the LAST of the campaign: after W7 and after the W1/W2 gate — a
blind Bob read of the form, which discharges "the ear has heard W1/W2"
(`algorithmic_fingerprints.md` §5.1 item 2). Original status: specification, nothing built
(2026-09-18); its reason for following W7, "the tail zones are unviable on a 1-bar subject", is
qualified by #0496 (see Prerequisites). The common contract is `docs/Tier4_Specs/algorithmic_fingerprints_specs.md`.

**Rulings (2026-09-18, approved):** the suspension-chain / held-note release episode is wanted — yes,
last, ear-gated on whole pieces before merge. The follower transform schedule stays mirrored (the
2026-09-15 ruling comment in `episode_planner_build.py`) unless S0's item 6 says Bach's differs (§6).

**What the extraction corrected (read before anything else):**
1. The transform loop is `render_repetition_solve.py` (`_run_transform_loop`, `_transform_iteration`,
   `_joint_solve`), not "lines 220–300 of `render_repetition.py`" (228 lines at the extraction, 303
   today; `_render_repetition` is AT the 30-statement function cap; the `_realised` wrapper exists
   because of it).
2. `spun_suspension` had ONE importer at the extraction, `realize_spun_delegate`. Today its one
   importer is `planner.spun_line_families` (`spin_bar_suspension`), the fixed suspension window step
   of the spun second voices; `spun_bar`, `spun_request` and `spun_weave` do not reference it.
3. `TransformSpec.scope` is validated and NEVER read by selection: `select_transform` rule 3 reads its
   own `scope` PARAMETER — the genre's `scope:` (`duetto.yaml` `extended`; invention/sinfonia `medium`).
   The YAML `scope: extended` on the two augment entries is inert data.
4. "The countersubject is every skeleton's lower line" is true of MATERIAL ROLE, not register: the CS
   material is always the FOLLOWER's line, seated in whichever voice follows. "CS as lead" means the
   CS material becomes the skeleton's UPPER line.
5. ~~Augment carries a latent overfill~~ — **LANDED, and item (3)'s "the fill made honest" below is
   SUPERSEDED by the operator's ruling on #0499 (2026-09-21).** The middle section now ALWAYS ends
   with a directed free run-on that soaks up whatever the repetitions leave over, so nothing forces
   the last rep full and nothing relies on R016 clipping to close a gap. `_compute_total_planned` is
   gone; `_max_planned` replaces it and its only job is to size the count so the statements cannot
   overrun. **Augment can NOT be widened freely (2026-09-23):** an over-charge is not free, it
   becomes the run-on, and a run-on of a bar or more loops a three-degree cell (`literal_repeat`).
   In a two-voice texture a certified carrier takes every non-prep rep in ONE span, so an augment
   scheduled there was charged two and sounded on 9 of 2097 reps; W1's longer links turned that
   charge into `literal_repeat` in 7 of 17 composed duetti (0 of 20 on `master`). The planner now admits a transform only where
   the realising path sounds it (`episode_planner_schedule.admitted_transforms`, gated on
   `carrier_texture`, the predicate the renderer's carrier branch reads): a carrier texture
   schedules no augment, and `_max_planned` is exact there. **§4's release augment therefore owes a
   path that SOUNDS it** -- the release's reps taken off the carrier ladder, or a release carrier
   that realises the augmented rhythm -- before it may be admitted in the invention or duetto.
6. Step 0 item 6's data is not in hand until S0's T6 (`episode_material.yaml`) is promoted.
   [2026-09-22: in hand — `data/mined/{inventions,duetti}/episode_material.yaml` on `master` since
   `b5c6baace`, re-mined `f6e59269d`; PROVISIONAL until `algorithmic_fingerprints.md` §5.1 item 10's
   last rebuild. Its reading (charter §3.6): Bach mirrors 8.3 % of invention and 0.9 % of duetto
   episode bars, below §6's one half; the 2026-09-15 ruling owes a re-reading, not ruled in §5.1.]

**Responsibility:** (1) the CS-led skeleton sources and their place in W1's preference lists; (2) a
`D.sequence` panel that is a real 3–5-bar sequence (a drawn diatonic interval, the drift cap kept);
(3) augment admitted on the RELEASE for every imitative genre, the fill made honest; (4) ONE
suspension-chain release carrier, placed per piece at the corpus rate, seated in the carrier ladder;
(5) the follower-transform reading from T6; tests, docs, #0381 kept honest. [2026-09-22: charter
§3.6 reading 2 homes a diatonic matcher on W6 ('a diatonic matcher is W6's to specify': T6 matches
exact semitone intervals, so its `free` share is an upper bound); this spec does not yet carry it.]

**Prerequisites:** W1 (`EpisodeSpec.device`, `skeleton_for`, `lead_for_gap`, the causes and stations;
*as built 2026-09-29, the N-voice parts core's K10, nvoice_parts.md S10.6 item 122: `lead_for_gap` is
deleted -- the episode's pair is `episode_planner_material.planned_pair` over `common.imitative_parts`
`episode_lead` / `companion`, planned as `EpisodeSpec.lead_voice` / `follower_voice`*),
W2 (the ledger), W7 (2-bar subjects reach the duetto; the tail zones are viable), S0 T5/T6 promoted,
the corpus frozen. W4 landed (the carrier's seat ranking reads `find_pair_beat_octaves`).
[2026-09-22: W1/W2 are on `master` (`d757106fb`, `68437bdce`). Zone poverty is per ROW, not
universal on 1-bar subjects: #0496 measured invention C/1000's drawn 1-bar row with all four zones
viable (3 materials); the poverty lies in the 1-bar two-voice frames (10 of 33 and 8 of 13 prizes
give one material) and in no 2-bar frame. The freeze was granted 2026-09-21 (#0405); the last rebuild is
owed (`algorithmic_fingerprints.md` §5.1 item 10).]

**Depends on:** `episode.episode_planner_skeleton`, `.episode_planner_zone`, `.episode_planner_build`,
`.episode_planner_schedule`, `.episode_planner_transposition`, `.rhythm_transform_*`,
`.render_repetition`, `.render_repetition_frame`, `.render_certified_exchange` (`_seat`, `_positions`,
`_sig`, `_voice_ranges`), `.render_certified_seams` (`seam_faults`: the rep seams, priced faults since
2026-10-07; they were `render_certified_exchange._clears_seams`), `.render_refusal.CarrierDecline`, `.render_types`,
`realizer.spun_suspension._suspension`, `register.skeleton.PosMidi`, `planner.progression_planner`,
`common.constants_form`, `common.domain_plan`.

---

## 1 · Scope

### 1.1 In scope

The four skeleton sources plus two CS-led ones; the sequence interval draw; the augment gate, its
precedence on the release and the fill; the release carrier; the follower schedule rule; the ladder
refactor that makes room for the carrier; invariants; tests; docs.

### 1.2 Out of scope, deliberately

- The woven sinfonia (W8): its episodes are the weave's marches; `EpisodeSpec` reaches its plan, not
  its sound. W6 changes the invention and duetto in sound.
- `#0381`: the release carrier re-derives NO root pin (it reads each slot's `root_pc` from
  `ctx.harmonic_grid`, as the arpeggio's `_chord_at` does); `plan_root_pins` stays unwired (deleted
  at the parts core's K6, 2026-09-29) and its
  finding's scope stays `RootPin`. Say so in the finding.
- The prelude's `spun_suspension` family: its docstring gains the second consumer; its behaviour is
  untouched (the n-voice preludes campaign owns the realizer).
- `cs2` as a skeleton source (the sinfonia's third line); `codetta` as a zone.

---

## 2 · The CS-led sources — `episode_planner_skeleton.py` (40/80), `episode_planner_zone.py` (56/80)

```python
_VALID_SKELETON_SOURCES = frozenset({"kopfmotiv", "kadenz", "fortspinnung", "inverted_kopfmotiv",
                                     "cs_kopfmotiv", "cs_fortspinnung"})
def extract_paired_skeleton(pair: GeneratedSubjectPair, source: str) -> PairedSkeleton
    """Unchanged for the four subject-led sources. For a `cs_*` source: the zone is the base zone's
    (`_zone_indices` maps cs_kopfmotiv -> the kopfmotiv span, cs_fortspinnung -> the fortspinnung
    span); the extraction is the base extraction with the two lines EXCHANGED -- the concurrent CS
    notes become upper_*, the subject-zone notes lower_*, pitch levels rebased on the new upper line's
    first note, `lower_onset_offset` recomputed by `_best_rhythmic_offset(upper_durations=<cs>,
    lower_durations=<subject>, metre=pair.metre)` (metre is required there). `source` records the
    cs_ name. `_zone_viable` for a cs_ source is the base zone's viability (>= 2 notes in each line)."""
```
`_SKELETON_CYCLE` and `_select_skeleton` are deleted by W1; `extract_all_skeletons` iterates
`_VALID_SKELETON_SOURCES` in a fixed tuple order (the six names, documented). `PairedSkeleton.source`'s
comment lists the six; the truncated `lower_onset_offset` comment is completed.

**W1's preference lists gain the CS-led sources** (`episode_planner_material.skeleton_for(*, device,
skeletons, previous_entry, next_entry, layout)` — W1 §4.8 carries `previous_entry`, `next_entry`
and `layout` as this hook): a LINK gap after a `statement` entry whose
`previous_entry.lead_voice == layout.top`: `("cs_kopfmotiv", "kopfmotiv", "inverted_kopfmotiv",
"kadenz", "fortspinnung")` — the countersubject answers where the subject just led; a panel
(`D.sequence.*`): `("kadenz", "fortspinnung", "cs_fortspinnung", "kopfmotiv", "inverted_kopfmotiv")`.
The other lists are W1's. The preference is by device and previous entry; no index, no parity.
*(As built 2026-09-29, the N-voice parts core's K10, nvoice_parts.md S10.6 items 122, 129: `layout` is no
longer a hook -- `skeleton_for(*, device, skeletons, previous_entry, next_entry)`; nothing read it, so it was
deleted, and a CS-led source adds its own formation argument when it is built. `layout.top` reads as the UPPER
member of the episode's planned pair (`EpisodeSpec.lead_voice` / `follower_voice`) by `Formation.partner_side`,
which is `Formation.first_in_order()` on every shipped formation.)*

**Session S2b (2026-09-19) moved the CONDITION, not the lists.** `preference_for` now takes
`GapSeams` and selects a list by the gap's two SEAMS in four ordered rules (W1 §4.8): an inversion
touched on either side, then driving into a key arrival, then departing one or being a panel, then
the head. W6 adds SOURCES to those four lists; it does not need a fifth condition, and the CS-led
list above slots into rule 4 (the plain link) with the same `previous_entry.lead_voice` test.
`_SPUN_FIRST` — `("fortspinnung", "kadenz", "kopfmotiv", "inverted_kopfmotiv")` — is the new list
rule 2 names, and `cs_fortspinnung` is its natural CS-led member.
`_realised`'s trace line already names `spec.skeleton.source`.

---

## 3 · The `D.sequence` panel as a sequence — built as `src/planner/sequence_progression.py` and `src/common/episode_transposition.py` (§3.1)

**Root.** `transposition_for(from_key, to_key, bars)` returns 0 for a same-key gap, so a `D.sequence`
panel inside one key has no per-rep drift; its "sequence" is only the moving-bass progression.

**[2026-09-23: #0496 axis 3 proves this section is the cure it needs, and is PARKED here.]** The ruled
carrier inversion (charter §5.1 item 6) was built and works as specified -- invention C/1000's
broken-chord reps fall from 50/58 to 18/58, eight pieces at 0 errors, `chord_not_stated` 38 -> 35 --
and blind Bob REFUSED it: *"Each is the subject's opening repeated in place as an ostinato."* With
the carrier out of the way, every same-key rep sounds the root this section names (`transposition_for`
-> 0); only the carrier had ever moved. A second attempt re-rooted each rep on the grammar walk's
half-bar root (`render_rep_harmony`) and Bob refused both pieces: *"The cells are never moved by a
fixed interval, so this is not a sequence ... It just shuffles four cells"*, and on the duetto *"a
two-note shake ... in fourteen bars"*. So the inversion is not buildable before a `D.sequence` panel
is a sequence whose roots follow ONE drawn interval -- this section. Both builds were
parked for W6 and DELETED 2026-09-28 with the sequence unit (§3.6); the inversion waits on a sequence
that exists.

**[2026-09-23: W1's layout settle makes this section owe error-cleanliness, not only the ear.]**
Once panels are Bach's drawn 3-5 bars instead of the 2-bar floor, a same-key `D.sequence` panel
whose repetitions do not move loops (`literal_repeat`). Over seeds 1 and 1000-1019 (invention C,
duetto G), four of the settle's five new checker errors sit in such a panel: invention C/1 at bar
10, duetto G/1001 at bars 14 and 36, and duetto G/1014 at bar 33. The fifth is duetto C/1004's 12-bar
home-key link at bars 4-15 (campaign doc §4 W1, LS9). These seeds are this section's MUST-CLEAR set.
The error-clean count stands at 16 of 18 inventions and 16 of 19 duetti, against master's 18 and 18
before the settle. Ruling (b), which landed with the settle (LS10), moves every journey, so those
bars no longer hold those panels. On the same seeds the one W6-class error left is duetto G/1001 at
bar 36, a same-key `D.sequence.up` panel. That seed is this section's must-clear set now. The root
is unchanged: any same-key sequence panel of 3-5 bars can loop until it steps.

```python
SEED_EPISODE_SEQUENCE_SALT: int = 467      # common/constants_form.py; re-exported by common.constants
def sequence_interval(*, device: str, seed: int, gap_index: int, table: SequenceSteps,
                      statement_span: Fraction, bar_length: Fraction) -> int
    """The signed diatonic interval per STATEMENT for a D.sequence panel. T5 records the step per
    BAR (`data/mined/<slice>/sequence_spans.yaml`: `pooled.2.<direction>.steps`, a {step: count}
    histogram at min_bars=2 -- S0 §4.5; D.sequence.down draws from the descending direction,
    D.sequence.up from the ascending). Drawn per bar by random.Random(seed +
    SEED_EPISODE_SEQUENCE_SALT + gap_index).choices(steps, weights), then converted ONCE to the
    statement: interval = round_half_away(step * statement_span / bar_length) with |interval| floored
    at 1 and the sign kept (a kadenz/fortspinnung statement of a 1-bar subject is sub-bar) -- marked
    `# lawcheck: L028 a per-bar step converted to a per-statement interval`. Never 0."""
def load_sequence_steps(*, slice_name: str) -> SequenceSteps
    """Reads the artefact; refuses a table without a non-empty step histogram for both directions,
    naming the file and the regenerate line."""
```
`_plan_one_episode`: for a gap whose `device` starts with `D.sequence`, `trans_interval =
sequence_interval(...)`. (Every gap is single-key after `split_gaps_at_journeys`, so
`transposition_for` returns 0 on every episode today; there is no key-crossing branch to keep.)
`EPISODE_DRIFT_CAP_DIATONIC = 4` stays: `n_reps = min(n_reps, cap // |interval| + 1)`; a step of ±1
admits 5 statements, ±2 admits 3, ±3 admits 2. **Two ladder consequences the session decides before
code** (into the campaign doc): a non-zero interval switches the arpeggio carrier's whole-chord gate
on (`_all_slots_diatonic(..., whole_chord=interval != 0)` GATES — it returns `None`, no assert — and
a slot whose `chord_pcs` carries an altered tone, a minor-key V, then declines the arpeggio: counted
per cell), and `arpeggiate_leader` becomes True on every rep (no per-bar role exchange on a sequence
panel). The panel's progression (`assign_episode_progressions` → `plan_episode_progression`, a
grammar walk with `max_root_run=1`) draws from the root-motion grammar independently of the interval
— the session READS it first; the spec's position is that a sequence panel's roots FOLLOW the interval
(`root_r = root_0 + interval·r`; one authority for the sequence), the walk supplying only the
within-statement half-bar motion, and that coupling is settled into the campaign doc before code.

### 3.1 · SETTLED 2026-09-23, before code: the unit is the BAR, not the statement

**The per-statement conversion above is REFUTED, and the code block is superseded.** Three facts:

1. **The corpus step is per BAR.** A run is constant root motion over ADJACENT BARS
   (`sequence_spans.yaml` caveat 1; `detect_seq_runs`), so Bach's sequence model is one bar.
2. **The LINE follows the root.** New measurement, `tools/research/probe_sequence_line_step.py`: the floor-3
   runs of all three slices, adjacent bars aligned note for note, each voice's per-bar diatonic step.
   - At root step -1 the line moves -1 in 35 aligned pairs (18 of them exact), with no rival.
   - At +1 it moves +1 (10 pairs). At -2 it moves -2 (5 pairs, thin).
   - At the folded fifth +3 it moves +3 (19 pairs) or -4 (17), its octave complement. The line
     alternates to stay in register; this is Bach's falling-fifths sequence written in a line.
   - Many pairs do not align note for note, so Bach varies his repetitions often.
3. **Converting to the statement multiplies the drift.** A quarter-bar statement at a per-bar step
   of -1 moves -1 per QUARTER, which is -4 per bar. The drift cap then stops the sequence after
   five statements (1 1/4 bars), and the rest becomes the run-on this section exists to remove.

**The design.**
- **The draw** (planner layer, `planner/sequence_progression.py`, called from
  `assign_episode_progressions`, which already owns the episode harmony's RNG).
  - Scope: a same-key `D.sequence.down` / `.up` episode (`from_key == to_key`).
  - The step is drawn from the slice's FLOOR-3 histogram for its direction (`pooled.min_bars_3`):
    the audible runs, the same population W1's panel spans are drawn from. Inventions: down
    {-2: 4, -1: 9, 3: 8}; up {-3: 4, 1: 5, 2: 3}.
  - It is drawn by `random.Random(seed + SEED_EPISODE_SEQUENCE_SALT + i)`, the salt 467 W1 reserved
    for W6.
  - **Conditioned, never clamped.** A step of |1| or |2| is admissible only if
    `|step| * (units - 1) <= EPISODE_DRIFT_CAP_DIATONIC`. A fifth is always admissible, because the
    fold keeps its drift within 3.
- **The unit.** It is `ceil(statement_span / bar_length)` bars: one bar for every sub-bar statement.
  A statement longer than a bar is transposed whole, so its unit is its own bars.
- **The line's offset per unit is a pure function**, `common/episode_transposition.sequence_offset`.
  - For |step| <= 2 it is `step * u`.
  - For a folded fifth, each unit takes whichever of `step` and `step - 7*sign(step)` leaves the
    cumulative offset nearer 0. For +3 that gives 0, 3, -1, 2, -2: the even units descend by a step,
    which is Bach's alternation.
- **The harmony follows the line.** The model is one unit's half-bar roots, drawn from the SAME
  grammar walk as every episode (`plan_grammar_progression`, `max_root_run=1`, `close=()`). Unit `u`
  sounds the model shifted by `sequence_offset(u)` (degrees mod 7), so the roots follow ONE interval.
  Two conditions apply to the model draw:
  - It must not hold a root across a unit seam, where its last root plus the unit's step equals its
    first. It is redrawn; the walk's own `max_root_run` rule is applied at the seam.
  - The two-voice diminished-degree withholding does NOT apply to a sequence. Bach's sequences pass
    through vii and ii in two voices, and `chord_not_stated` is a warning (demoted 2026-08-26),
    never a gate.
- **The transposition of a repetition** is `transposition_interval * r + sequence_offset(unit of
  its onset) + pl_offset`. That is one function, read by every site that transposed by
  `transposition_interval * r`: the rep frame, the cross-rep boundary, the lines' and follower's
  tail aim (as the delta to the NEXT rep's transposition), and the checker's exchange recovery.
  Statements inside one unit share its transposition: the model is the unit, not the statement.
- **`EpisodeSpec.sequence_step: int = 0`** is the one new field. `PairedSkeleton` moved to
  `common/domain_skeleton.py` first, because `domain_plan.py` was at 80 of 80 statements
  (`domain_plan` re-exports it).
  `transposition_interval` keeps its meaning (per repetition, 0 on a same-key gap), so the drift
  cap on `_fill_schedule`'s count is untouched.
- **The two ladder consequences.**
  - `arpeggiate_leader` is True on a sequence panel: the roles stay fixed, because a role exchange
    per bar would break the unit's identity.
  - The whole-chord gate stays keyed on `transposition_interval`, so a same-key sequence is not
    gated. Every chord it sounds is diatonic in its one key, spelled by its grid.

**Predictions, for the one confirming compose.**
- Duetto G/1001's bar-36 loop (a `D.sequence.up` panel in Am, bars 35-37) disappears.
- Every `D.sequence` episode's trace names its step and unit, and its progression is the model
  shifted by the offsets.
- Seeds 1 and 1000-1019 (invention C, duetto G, sinfonia C) stay at least as error-clean as
  master at `ba4d788e6`: 18 of 18, 19 of 21 and 21 of 21.
- The sinfonia is unaffected in SOUND: its episodes are the weave's (LS8 item 7). Its plan changes.

**Hard stops.** A follow-on fault at the first compose; a surprise; a loop inside a single unit.
The last is not this section's: it is the within-unit variety of the carriers and the transforms.

### 3.2 · As built, 2026-09-23 (`s/w6-sequence`)

- **The first compose hit a hard stop, and its root was a latent bug.** Five of 21 duetti carried
  `range` errors (G6/A6 over an F6 ceiling), always at the end of a panel stepping +1 or +2. The
  cause was `episode.render_grids_pitch._transpose_voice`: it moved the wrapped degrees AND the
  pitch levels, but a pitch level is RELATIVE to the opening degree (the skeleton stores
  `pl - base_pl`, and a note sounds at `anchor_octave * 7 + (opening_degree - 1) + pl`). So every
  transposed repetition sounded TWICE its step, and its declared degrees disagreed with its sounded
  ones. It was invisible on master, where every same-key episode had t = 0. The v1_5 N4 drift that
  "dove a fifth past the instrument's bottom key" is probably the same doubling on the old
  key-crossing episodes. Fixed at source: a transposition moves the degrees only. The must-reject
  is `tests/episode_transposition_test.py::check_a_transposed_voice_sounds_every_note_the_step_away`.
- **The census, over seeds 1 and 1000-1019.** Error-clean of composed pieces:
  - invention C: 18 of 18 (master 18 of 18);
  - duetto G: 20 of 21 (master 19 of 21). Duetto G/1001's bar-36 loop is gone; the one error left
    is G/1017 bar 45, master's own dominant-prep loop, which the master-faults session owns
    [fixed 2026-09-23: the pedal tail's solve vetoes a figure loop, `episode_renderer_v2.md` §4.6a];
  - sinfonia C: 21 of 21. Its sound barely moves: C/1001-1003 are byte-identical to master and
    C/1000 differs by 4 lines, because the weave reads little of the episode plan.
- **Blind Bob on the episodes of duetto G/1001 and invention C/1000: REFUSED**, but the sequence
  panels are the parts he approves. On the step -1 panel (duetto bars 18-22): *"Competent, the only
  one that is ... The ear hears a pattern moved to new pitches, and it stops at three, as it
  should."* On the step -2 panel (invention bars 14-17): *"the one pattern in the piece really
  moved to new pitches"*. The rising-fifths panel (duetto 35-37) is *"passable"*. The weight of his
  refusal is the LINK episodes, which change no key and rock on one texture (*"the worst: eight bars
  of the bar-4 texture"*). They are §3's neighbours in this spec (§2 sources, §5 the ladder), not
  §3. Landed as a step on the W4/W1 precedent.
- **§3's own residue, named by Bob, is the next increment.** Both halves come from one principle:
  a sequence repeats its MODEL, one unit realised once, at a new pitch.
  - **The unit echoes itself.** A half-bar statement is said twice inside its bar before the
    sequence moves. Duetto bar 15 plays `D4 D4 E4 F#4 D5 C#5` twice in the upper voice: *"a
    stammer, not an episode"* (bars 13-16).
  - **Each unit is realised afresh.** The carrier ladder chooses per repetition, so unit 2 is not
    unit 1 moved: *"One chord per bar, each broken up differently"* (invention bars 25-28, a
    folded-fifth panel).
  - Bach's model is one bar-long figure. `tools/research/probe_sequence_line_step.py` finds half of his
    aligned step -1 pairs EXACT (18 of 35) and the rest varied, so the model is repeated, often
    literally.

### 3.3 · The unit's two halves differ (settled 2026-09-23, before code)

**The corpus fact.** The probe's second statistic splits every bar of a floor-3 run (4/4 works) at
its half and aligns the halves. The results:
- **The halves are different material.** They are unaligned in 55 of 84 voice-bars (inventions)
  and 60 of 74 (sinfonias).
- **Bach never echoes at the same pitch.** Only 2 of 84 halves sit at the same pitch, and neither
  is exact. Across all three slices there is no exact same-pitch half.

So a unit of one statement said twice at one pitch is the fault. Duetto bar 15 plays
`D4 D4 E4 F#4 D5 C#5` twice.

**First attempt, REFUTED at its compose and reverted: exchange the voices in the second half of
each unit.**
- The duetto's echo went. Bob on bars 13-16: *"the first real episode ... heard as a pattern moved
  to new pitches"*, where he had heard *"a stammer"*.
- The prediction failed in invention C/1000 bar 15. Two certified-exchange statements of a
  two-note fortspinnung still sounded `D4 B3 D4 G4` twice. A carrier's seat is set by register and
  diminution ranking, not by which voice nominally leads, so the flip did not reach the pitches.

**The root.** Inside a unit the HARMONY already moves: the model is two half-bar roots [r0, r1],
with r1 != r0 guaranteed by the walk's `max_root_run=1`. The LINE ignored that change, held at one
transposition for the whole unit.

**The rule, settled.**
- **Each statement is transposed to its half-bar's model root.** The offset is
  `sequence_offset(unit) + fold(model[h] - model[0])`, folded into [-3, 3]
  (`common.episode_transposition.model_offset`, read by `rep_transposition`).
- The unit's halves are therefore always different pitches, and each fits its chord.
- The unit moves as a whole: a model of two transposed cells, repeated at one step. That is a
  sequence whose cells move by FIXED intervals, the thing Bob found missing when #0496 axis 3
  re-rooted on a random walk.

**Second fault, same compose: the octave did not carry.**
- Bob: *"at every link both voices fall back a ninth, so the climb is a sawtooth"*, and *"the
  same pitches an octave away"*.
- A transposed opening degree wraps into [1, 7]. The certified exchange and the arpeggio seat at
  the planner's `opening_octave`, so each wrap dropped the line almost an octave. The joint solve
  was spared because it re-anchors in the band.
- Fixed: both carriers add `octave_carry(degree, steps)` (`episode.render_grids_pitch`) from the
  rep's transposition, which the frame now carries on the slice (`_RepSlice.trans`). It is 0 at
  t = 0, so nothing off a sequence panel moves.
- [Measured 2026-09-30, the imitative-errors lane -- a known defect in the carry's BASE, built,
  measured and WITHHELD for its reach. The certified exchange reads the planner's `opening_octave` of
  the VOICE, the octave chosen for that voice's own line's opening degree. From `exchange_at` on each
  voice plays the OTHER line, so an exchanged line is anchored up to a seventh from where the
  planner's rule would put it before the carry adds its octave: duetto Dm/1009 bars 15-16 sit an
  octave over their band (A5-F#6 against 62-75). Seating each line at the planner's rule for ITS
  opening degree in the playing voice's band, then carrying, was built and screened (duetto and
  invention, Dm/Am/Em/Gm/C, seeds 1000-1019, 177 pieces): 107 pieces move (2.49% of notes), every
  moved bar inside an exchange panel -- the invention too, whose ledger owes it an exchange@8 --
  and the panel notes outside their planned band fall from 30.6% to 28.0% (28379 to 24132 semitones
  beyond). No listener has named it, it did not cure C/1018 (the exchange's compass gate does,
  `counterpoint_solver_legal_set.md` §16.2), and the
  reach was ruled too wide for an error lane, so it is not on `master`. A future step owes it a
  blind Bob read of an exchange panel before and after; the arpeggio carrier's octave is inert (it
  reads the line's pitch levels alone), so only the exchange would move.]

**Prediction.** Invention C/1000 bar 15 and duetto G/1001 bars 13-16 carry no same-pitch half-bar,
and the sequence panels climb or fall without an octave fold-back at a unit seam. The census stays
at least as error-clean as §3.2's (18/18, 20/21, 21/21).

**Confirmed 2026-09-23, and landed.**
- **Notes.** The halves differ: invention bar 15 `D4 B3 D4 G4 | F#4 A4 D5 A4 F#4`, duetto bar 15
  `D5 D5 E5 F#5 D6 C#6 | E5 A4 C#5 A4`, and duetto bar 16 is bar 15 exactly one step up.
- **Census.** 18/18, 20/21, 21/21, unchanged.
- **Blind Bob approves the panels.** Duetto G/1001 bars 13-16: *"it climbs, and means it ... It
  goes somewhere"*. Bars 18-22: *"you clearly hear a pattern moved. It is used three times and
  broken off the third time, not flogged."* Invention C/1000 bars 14-17: *"the best ... it goes"*.
- **Residue, the folded fifth over three units.** Invention bars 25-28, a rising-fifths panel of
  three units, read as *"a plateau of see-sawing"*. The alternation 0, -3, +1 only turns into a
  descent over more units (Bach's runs); over three it zig-zags. Measure before changing: the
  length distribution of Bach's fifth runs against his step runs.
- **Both episode reads still REFUSE, now wholly on the LINK episodes.** *"each bar, one voice
  drums repeated notes while the other breaks the chord, then they swap"* (duetto bars 4-11,
  26-33, 42-46); *"five bars going round one spot"* (invention bars 8-12). That is the link's
  realisation (the arpeggio carrier's per-bar role exchange over a free half-bar walk), W6's next
  item after §3.

### 3.4 · A link that hands on to its own key closes on the dominant (2026-09-23, landed)

- **The fault.** Across three blind reads Bob named entries that simply appear: *"it gets there
  from IV, not V"*, *"arrives off a C chord, not a D"*, *"no dominant before the bar 33 entry"*.
- **The root.** A link's harmony was an OPEN walk (`plan_episode_progression`, `close=()`), so it
  stopped wherever the walk happened to stop.
- **The rule.** A `link` whose next bar is still in its key (`key_journey`) closes on the key's
  dominant: `close=(5,)`, the grammar's own delivering close
  (`progression_planner.assign_episode_progressions`).
  - A link into a NEW key keeps its open walk: that approach is the arrival's to prepare (W3).
  - Panels, the dominant-prep episode and the modulating device keep their own harmony.
- **Confirmed.**
  - The census is unchanged (18/18, 20/21, 21/21), and every same-key link in duetto G/1001 ends
    on V (bars 11 1/2, 33 1/2 and 46 1/2).
  - Blind Bob on the approaches: RELEASE. *"Every entry outside a stretto has a dominant or a
    leading-tone run in the half-bar before it, so nothing drops in cold."*
- **Named next, the link's own texture.** Duetto G/1001 bars 26-33: *"in 14 of 16 half-bars the
  upper voice repeats one pitch three or four times ... harmony filled in, not a melody"*. Bars
  5-8 and 42-46: *"one hand plays semiquaver broken chords while the other taps a single chord
  tone, then they swap"*, every bar.

### 3.5 · The link's texture, and its join into the next entry (OWED; two attempts refused, 3.5.R)

The next W6 item after §3.4 (charter §5.1 item 2's gate names it: Bob's LS10 re-read heard the links as
*"harmony filled in, not a melody"*). Nothing here is built. It holds what the design must answer, so
nothing named is lost.

- **The carrier support line.** Duetto G/1001 bars 26-33: *"in 14 of 16 half-bars the upper voice
  repeats one pitch three or four times"*. The arpeggio carrier's support voice taps a chord tone
  while the other voice breaks the chord.
- **The per-bar role swap.** Bars 5-8 and 42-46: *"one hand plays semiquaver broken chords while the
  other taps a single chord tone, then they swap"*, every bar. That is the carrier's per-bar role
  exchange over a free half-bar walk (§3.3's residue).
- **Long same-key links.** A long link in one key should be sequenced at Bach's rate (the task list's
  item 4), not rocked on one texture: invention C/1000 bars 8-12, *"five bars going round one spot"*.
- **The join into the next entry.** Nothing costs an episode's LAST vertical against the next entry's
  FIRST. The episode solver's `direct_perfect` term lives inside the episode's own path
  (`solver_path`), and the rep-seam faults (`render_certified_seams.seam_faults`, priced since
  2026-10-07; formerly `render_certified_exchange._clears_seams`) read only a rep's own seams: a
  parallel perfect into either one, and the entry-seam law's hand-over. So an episode can reach an entry's downbeat octave by leaps in both voices. Blind Bob named
  it at invention C/1000 bar 7 on W3's landing read (*"the octave G4/G3 is reached by leaps in both
  voices in the same direction"*), and on `master` at duetto G/1 bar 29 (*"a hidden octave with a
  leap"*). `laws.md`'s relaxation ladder already ranks the hidden octave (item 6.5); the join is
  simply outside every cost that reads it.

#### 3.5.R · Two attempts, both refused by blind Bob -- the record (2026-09-23/24)

Neither attempt is on `master`; both branches, their full specs (3.5.1-3.5.4b) and their probes were
DELETED 2026-09-28 -- this section is the record. `master`'s links are still the carrier path.

**The measurements that stand** (their probes, `probe_link_texture`, `probe_our_link_texture`,
`probe_gap_sequencing`, `probe_link_material`, `probe_link_geometry`, went with the branches):
- Bach's entry-free bars (13 inventions + 4 duetti, 295 bars): SEQUENCE 0.56 (a model of 3/8 to 9/8 of a
  whole note -- our half-bar or bar -- moved once or twice, 43/65 runs at most 2 units; longer gaps take
  MORE run groups, not longer models, the step changing between groups 7/10), FREE counterpoint 0.37,
  cross-voice restatement 0.05. Subject material leads a sequence only in BWV 772 (the SEQUENCE is his
  constant; the thematic requirement is Bob's and the operator's). Free bars do not cluster at a gap's
  edges (a null model refutes it).
- What Bob hears as a sequence (calibration on every span he judged): a recognisable, non-scale cell
  moved EXACTLY at a step or a third and continued on that interval, 2-3 units, then broken off; the
  surface decides, not a fixed root frame.

**Attempt 1, Stage A: the planned two-voice texture** -- planner-owned role spans
from Bach's entry-free spans, a carrier sweep / running line and a moving support that never taps.
Every mechanical prediction held (taps 0.50 -> 0.03; role swap 0.92 -> 0.54). Blind Bob REFUSED both
pieces: two moving lines built apart clash (parallel ninths, sevenths, fourths; octaves on eighths),
and *"The episodes are made of scales and shakes, not the subject"*. He credited only sequences.

**Attempt 2, thematic links (operator's pivot 2026-09-23): every half-bar of a
same-key link is ONE half-bar cell of the subject pair on the certified exchange** -- runs of three
(the model and two EXACT copies at a second or a third, the harmony following the line), joints on the
walk, an approach on V or the seam stamp's roots; groups alternate voices; no carrier, no free tail.
Four questions were decided under the operator's delegation (Device E retired from links; a role span
is a group; coverage 0.59; Bob per passage). Designed by a judged three-design panel, built in five
staged steps, reviewed. The confirming compose held its plan, identity and texture predictions
(certified share 0.70 / 0.73, exact copies 210 of 244, taps 154 -> 10, no floor-3 run in a link) but
refused two pieces: the frame's octaves came from each line's first note alone (fixed on the branch:
the planner seats each leader configuration from its planned statements, I9). Blind Bob REFUSED both
error-clean pieces for the DESIGN: *"Two half-bar cells make 41 statements, about 20 1/2 of 51
bars"*, *"over-sequenced"*, *"flogged"*; the joints replay earlier statements at pitch (*"a literal
restart"*, *"bar 30 is 28:3-29:2 verbatim"*); *"Repetition is a virtue only when each copy moves the
harmony a fixed step towards somewhere new, and stops before the ear gets ahead of it."* He credited
the runs that travel (*"the one sustained, purposeful descent"*, *"the only purposeful stretch"*).

**What the two refusals isolate -- the operator's question.** A run of the subject's cell, moved
exactly and broken off, is credited wherever it travels; the certified pair seats about 0.7 of such
statements and exact copies hold. What no attempt has solved is **what realises the NON-sequenced half
of a link** (Bach's free counterpoint): master's tapping carrier, Stage A's lines built apart, the cell
at one pitch, the cell re-rooted on the walk, and the cell as joints have each been refused. Two causes
sit outside W6: our links are long and same-key where Bach's long gaps modulate (W1's layout, 3.5.3 on
the deleted branches), and entries repeat at pitch. [Answered: charter §5.1 items 20 and 33 -- the links
shrink, with the key plan.]

**Cross-reference, 2026-09-29 -- two `literal_repeat` ERRORS on `master` are this texture, LEFT for item
33** (the imitative-errors lane; no code changed for them). A screen of the duetto and the invention in
Dm, Am, Em, Gm and C, seeds 1000-1019 (177 pieces compose), carries two:
- **Duetto Am/1014 bars 10-11.** The bass loops C3 D3 E3 (1/8, 1/16, 1/16) four times while the upper
  voice taps E4 E4 A3 A3 -- the tapping texture of the first bullet above.
- **Invention Am/1014 bar 12.** The soprano loops E4 F#4 E4 D4 three times.

Both sit in a same-key LINK (E minor to E minor, 3 and 7 bars) at transposition 0. Every looping rep is
realised by the transform loop (`diminish_one/diminish_one (scheduled)` in the trace) on an all-sixteenth
`inverted_kopfmotiv` fragment that no diminish can subdivide. That is #0413's residue exactly. Its
resolution measured the loop under an unvaryable fragment as a MATERIAL fact of a long same-key link.
It refuted a render-time context gate (its direction (a): the pinned solo solve has nothing to choose, so
it could only refuse) and a statement cap (direction (c): the run-on then oscillates a cell instead, 0 to
2-3 errors on duetto C/1002-1004). It built only the schedule's honesty (b). What removes the loop is what
realises a link's non-sequenced half, this section's open question, and item 33's key plan owns it: the
links shrink. No gate or cap is added for these two; #0413's measurements refuse both.

### 3.6 · The sequence unit -- built to B6, DROPPED 2026-09-28 (the record)

Settled 2026-09-25 under delegation (rulings numbered 33-35 only in the branch's copy of
`algorithmic_fingerprints.md` §5.1, gone with it; master's §5.1 item 33 is a later, different ruling), built on `s/seq-unit`, stopped at B6, and dropped by the operator on 2026-09-28 with the branch deleted
(*"archiving is just creating debt. either we address or delete"*). Its 1,000-line spec went with the
branch; this is what stands.

**The root it answered.** §3.1 gave the unit a STEP per bar and never any CONTENT: the renderer loops
over the STATEMENT (one zone of the subject pair, rounded to the beat), 39 of 41 census subjects are one
bar, so a sub-bar statement is restated bar/span times and realised afresh each time -- 507 statements in
263 bars of master's same-key panels, the crossing's 8-16 in 4 bars (LS12). That is the saturation Bob
keeps naming.

**The corpus facts** (`canonical.db`, preferred movements, the 59 `runs_3` extents read by hand, 20
inventions and 18 duets; bars are the movement's own):
1. The unit is ONE BAR: inventions 16/20, duets 17/18 (partners: two short bars; half a 4/4 bar).
2. 2-4 statements: inventions 19/20 (mode 3, 10/20), duets 16/18.
3. No sub-bar cell three times inside one unit: inventions 18/20 (779's same-pitch bariolage), duets 18/18.
4. The head appears once per voice per bar, paired with a DIFFERENT half (countersubject, long note,
   scale tail, inversion), 7 of 8 head-based units; never restated inside its unit.
5. Material -- duets: subject's later bars 8/18, countersubject cell 6/18, free 3/18, upright head at
   the start 0/18; inventions: subject 13/20 (head at the start 8/20), countersubject 2/20, free 5/20.
6. Later statements are exact in the leading voice (17/20, 14/18); a change falls at the last statement
   or a voice exchange.
7. The run breaks off into something different: a cadence, an entry, another sequence, new figuration.
8. The voices do different jobs -- one runs, the other moves slower or holds: 13/20, 15/18; parallels
   only in 6ths/10ths; successive octaves on shared attacks at most 1, 33/33 extents.

**What was built, and why it stopped.** B0-B4 (the unit type, planner, certification gates, unit
harmony), A6 (the holder attacks only on beats), A7 (roots read from the lines as played; probe 52/76
admitted, all four stops clear) and B6 (the unit renderer). B6's confirming compose tripped the named
stop "both voices sustaining together" in 3 of 6 panels (invention C/1000 bars 25-27, duetto G/1001
13-15, G/1013 36-37): the runner could still draw crotchets once A6 had slowed the holder. The drafted
cure (A8, reading (c): the runner draws only values below the beat; an over-full segment never lands on
the next structural pitch; P8 and a fill-made re-strike gate in certification) measured 54/76 admitted,
no stop, on paper. It was never built and never heard.

---

## 4 · Augment on the release — `rhythm_transform_select.py` (51/80; `select_transform` 30/30)

**[2026-09-23: PRECONDITION -- the span one augment rep occupies has no owner.]** Root-caused and
adversarially verified by the parallel master-faults session on master's duetto G/1016 (the
`Need >= 2 knots` crash in `render_knots_build.py`). `render_repetition_frame._build_rep_frame`
sets `rep_end = min(rep_onset + statement_span, episode_end)` whatever the transform, while the
generic path realises an AUGMENT rep over two spans. The doubling is re-derived separately in four
places: `_finalise_repetition`, `_next_rep_boundary`, the underfill assert and `_max_planned`. The
follower grid is truncated to the one-span window, so an augmented two-note follower keeps one knot
and asserts, and elsewhere both voices fall silent after an augment rep. It is unreachable since
`4ba6bfa74` (a carrier texture schedules no augment). **Whoever admits augment on the release first
gives the span one owner**, which takes the advance the REALISING path makes. The certified paths
share `_next_rep_boundary` and advance one span. `window_end <= episode_end` is asserted only for
augment windows: a one-rep episode shorter than a span after #0500's `start_offset` clamps
legitimately.

**The release** = the last episode before the peroration (W1's `DevelopmentPlan`: the gap whose end
is the `peroration` cause). ONE field, declared here and referred to by §5.1: `EpisodeSpec.release:
str = ""` with values `""` (not the release), `"plain"`, `"suspension_chain"`, stamped by the planner
(`domain_plan.py` measured 74 when this was written, 2026-09-18; re-measure at session start.
`PairedSkeleton` already lives in `common/domain_skeleton.py`, moved there by §3.1).

```python
def select_transform(repetition_index, total_repetitions, base_durations, *, release: bool,
                     other_voice_onsets=None, used_transforms=frozenset(), transforms=None, tension=None) -> TransformSpec
```
**`previous_transform` is GONE as of S2b (2026-09-19)**: "never the same as the previous one" over a
static weight ranking is a 2-cycle, and a 2-cycle across a long gap is a `literal_repeat` (invention
G/1000, bars 31-32). Rule 2 is now a LEDGER over the admissible set (`used_transforms`), placed
AFTER the augment gate and the tension preference — a ledger over the raw set exhausts into the
scope-gated augments and lands on the "original" fallback. W6's `release` rework inherits that
ordering; the rules renumber 1-7 in `rhythm_transform.md` §4.2.
- `scope` is REMOVED from the signature (its only reader was rule 3); `_build_transform_schedule`
  passes `release=spec_release`. Rule 3 becomes `_augment_admitted(candidates, *, release,
  total_repetitions)` in a sibling helper (statement-neutral inside the capped function): augment
  admitted iff `release and total_repetitions >= 2`.
- Rule 4 (last rep prefers the diminution accelerators) is inverted on the release: the last rep of
  the release prefers `augment` (the breath before the return). Both are one function
  `_last_rep_preference(*, release) -> frozenset[str]`.
- `TransformSpec.scope`, `_VALID_SCOPES` and the YAML `scope:` key are retired (the loader stops
  requiring the key; every entry in `data/episode/rhythm_transforms.yaml` drops it; `augment_head`,
  functionally identical to `augment`, is deleted — one augment). `brief.scope` (the genre's) is
  untouched: other readers keep it.
- `_compute_fragmentation_schedule(skeleton, repetition_count, *, release, tension)`: the
  `scope != "extended"` branch that fragments the penultimate rep becomes `not release` (the
  penultimate stays full for augmentation on the release).

**The fill made honest** — **SUPERSEDED AND LANDED (operator ruling on #0499, 2026-09-21).** What
this section planned is what shipped, minus its name: `_fill_schedule` stays in
`episode_planner_build.py` and descends `n_reps` while `_max_planned(...) > available`, rebuilding
both schedules per candidate (`_schedules`). The differences that matter:

- `_compute_total_planned` is **deleted**. `_max_planned` is its successor. It was first documented
  as an UPPER bound on the advance, not a forecast — a certified exchange or arpeggio advances ONE
  span whatever its transform, so no plan could predict the realised advance, only bound it. That
  bound over-charged every augment a carrier took, and the over-charge grew the run-on into loops
  (item 5 above). **Since 2026-09-23 the schedule names only transforms the realising path sounds**
  (`admitted_transforms`): a two-voice texture schedules no augment, every rep advances one span
  whichever path takes it, and `_max_planned` is EXACT there — an upper bound only on a thicker
  texture's certified exchange (`exchange_at`) carrying an augment-scheduled rep, which no shipped
  genre reaches (augment needs `scope: extended`, which only the two-voice duetto has);
- the descent is safe only BECAUSE the run-on always exists. The same descent was implemented and
  swept BEFORE the ruling and it halved the duetto's yield (24 produced / 16 refused → 12 / 28),
  every new refusal an UNDERFILL — the failure the always-present tail now makes impossible;
- the underfill guard in `render_repetition.py` stands but is unreachable from the planner, which
  never again plans a short last statement. It still protects a hand-built spec.

---

## 5 · The release carrier — `src/episode/render_certified_suspension.py` (new) and the ladder

### 5.1 Placement (planner, D010)

`SEED_EPISODE_RELEASE_SALT: int = 469`. Once per piece: `random.Random(seed +
SEED_EPISODE_RELEASE_SALT).random() < held_share` where `held_share` is T6's pooled held-EPISODE
share for the genre's slice (`episode_material.yaml`: `held` episodes / episodes — S0 §4.6's
per-episode flag, the rate at which one of Bach's episodes carries a held voice; the per-beat
`held_beats / beats_counted` share is NOT the rate of a per-piece draw). When drawn, the release
episode's `release` field (§4) is `"suspension_chain"` (else `"plain"`), its lead voice is
`layout.top` (the suspending voice is the upper; a bass suspension is not this carrier; *as built
2026-09-29, the parts core's K10: the upper member of the planned pair by `Formation.partner_side`,
`first_in_order()` on every shipped formation -- `voice_layout` no longer reaches the episode path*), and its
progression is the chain's own: a STEPWISE root line whose direction is drawn from T6's pooled
`held_bass_steps` histogram (the bass's motion under a held voice, in SIGNED SEMITONES — not
diatonic steps, since the core is not given the local key: the artefact's own caveat and
`algorithmic_fingerprints.md` §3.6; unit corrected here 2026-09-22 — S0 §4.6 records it; an
absent or empty histogram is a stop, never a guessed direction), supplied to
`assign_episode_progressions` as that episode's fixed progression (a new keyword `fixed: dict[int,
tuple[int, ...]]`, index → progression; the grid builder's L021 assert unchanged). Restricted to
DUPLE metres (§5.3): on a triple metre the draw still happens but the field is `"plain"` and the
trace says why.

### 5.2 The ladder — new `src/episode/render_carrier_ladder.py`

`_render_repetition` (30 statements; the module is grandfathered, the cap is self-imposed and the
code's own comment states it) replaces its carrier block (the four attempts between `declines = []`
and the transform loop: scheduled exchange → compound → plain arpeggio → D3 exchange) with ONE call
`certified_carriers(ctx=, frame=, sl=, r=, prev_close=, prev_exchange_sig=, prior_notes=, tracer=)
-> _RepetitionOutput | tuple[CarrierDecline, ...]`. The ladder module runs the same steps in the same
order, with one rule in front: on an episode with `ctx.spec.release == "suspension_chain"` the
suspension carrier is tried FIRST — the plain certified arpeggio seats on every rep of a two-voice
texture whose slots are frame-diatonic, which a stepwise diatonic release progression always is, so a
carrier placed after it would never be reached and §9's prediction could not hold. On any other
episode the suspension step does not run. The function shrinks; the decline record is unchanged;
`reject_infeasible_rep` names the new path.

> [2026-09-22: `algorithmic_fingerprints.md` §5.1 item 6 APPROVED #0496 axis 3 — the broken-chord
> carrier is offered only where the rep's ordinary realisation would leave the grid chord unstated,
> so the cascade this section keeps (exchange → compound → arpeggio → D3) inverts. This ladder is
> reconciled to that ruling when W6 is built. Axis 3 is not built on `master`: `render_repetition.py`
> is unchanged since `f62328c1f`.]

### 5.3 The carrier

```python
_PATH: str = "certified suspension chain"
def _suspension_chain_output(*, ctx: _EpisodeContext, frame: _RepFrame, sl: _RepSlice, r: int,
                             prev_close: _Vertical | None, prior_notes: list[Note]) -> _RepetitionOutput | CarrierDecline
```
The episode grid is HALF-BAR in every metre (`_episode_bar_protos` builds two protos per episode
bar unconditionally; B3's bar-clock exception is the prelude's). Per slot of `ctx.harmonic_grid`
inside `[frame.rep_onset, frame.rep_end)`:
- **slot 0 is the PREPARATION** (consonant): the UPPER (leader voice) states its arrival pitch over
  slot 0 — `prev = nearest_diatonic_pos(target_midi=m, root_pc=ctx.root_pc, scale=ctx.scale)` with
  `m = ctx.arrival.get(leader)` at `r == 0` (a voice silent at the seam → decline, traced) or
  `prev_close[leader]` for `r > 0` (both are MIDI; `_suspension`'s `prev` is a diatonic POSITION —
  reuse `_voice_near`'s pattern from `render_certified_arpeggio`, never a second conversion); a
  must-reject when that pitch is already dissonant against slot 0's root (no preparation).
- every later slot: the BASS (follower voice) states the slot's root for the slot's length — one
  note at the root's ladder position in the follower's band (`_register_frame`-style interpolation
  from `render_certified_arpeggio`, imported, not copied); the UPPER calls
  `spun_suspension._suspension(onset=slot.start, end=slot.end, prev=<position>, fig_midi=<the bass
  note>, base_pos=<root position>, fig_is_upper=False, clear_midi=<the bass note>, inst_low/high=
  <compass>, pos_midi=key_pos_midi(ctx.key))` — the held tone dissonant over the new bass on the
  strong half, resolving DOWN by step to a chord tone on the weak half. `_suspension` FILTERS both the
  preparation and the resolution by `FIGURATION_SUPPORT_CLEARANCE` (≥ 8 semitones above
  `clear_midi`, the one-note bass here), so the chain is a COMPOUND one — 11–10 / 9–8 / 7–6 over a
  descending bass, never a close-spaced 4–3 (a 4th resolving to a 3rd is always `None`): the
  follower's band is seated at least an octave-and-a-third below the upper's arrival.
- `None` from `_suspension` — any of its seven causes: prep out of compass, prep fails the
  clearance, prep consonant, resolution not a chord tone, resolution out of compass, resolution fails
  the clearance, resolution still dissonant → `CarrierDecline(path=_PATH, candidates=k,
  unspellable=False, refusals=((f"chain broken at slot {k}: <cause>", 1),))` — the `(gate, count)`
  shape `render_refusal` renders (a bare string raises in `refusal_detail`): the ladder falls to the
  next carrier (L021: no forced dissonance).
- The pair is then gated as the certified carriers are (cross-rep, crossing, unison), its rep seams
  priced as theirs are (`render_certified_seams.seam_faults`, never a gate since 2026-10-07),
  and ranked by W4's `find_pair_beat_octaves` count if more than one register seat is admissible.
- Output: `_RepetitionOutput(result=_seat(subject=<upper SliceVoice>, cs=<bass SliceVoice>, frame=frame),
  leader_voice=frame.leader_voice, advance=ctx.statement_span, exchange_sig=None)`.

**Emit.** `render_finalise._finalise_notes` routes the episode's notes through
`theory.harmony.tie_suspensions` (`harmony_realise.py`), which merges the re-struck preparation into
a tie ONLY when the re-strike's onset is a strong beat: both half-bar slots in 4/4, 2/4 and 2/2; the
downbeat slot only in 3/4 and 3/8 (a mid-bar onset is not strong there, so the second slot's
preparation would re-attack). Hence the carrier is admitted on DUPLE metres only (§5.1); on a triple
metre it declines, traced, and the release is `"plain"`. On a duple metre the episode sounds a held
voice across every chord change — the texture Bob missed ("nothing tied across a barline"). The
harpsichord re-strike stays the prelude family's own choice.

**Trace.** `_realised(..., path=_PATH)`; the planner traces `L2 Episode bars a-b ... device=D.x
release=suspension_chain`.

---

## 6 · The follower schedule — a reading, then one rule

T6's pooled `mirrored_bars / bars_counted` for the slice is the share of episode bars whose two
voices carry the same duration multiset. **Rule:** if that share is at least one half, the follower
mirrors (today's code, the 2026-09-15 comment kept and dated); if below, the follower schedule is
`("original",) * n_reps` (only the leader diminishes) — `_build_transform_schedule` reads the share
off the promoted artefact through `episode_planner_material` (data, never a literal — the index's
"thresholds are data" clause). The
majority rule is the design; the share is the measurement. Written into the campaign doc §4 W6
before the code.

---

## 7 · Invariants (`plan_invariants_development.py`, W1's module, or a sibling if at cap)

- `OneRelease`: exactly one episode has `release != ""` and it is the last before the peroration.
- `ChainProgression`: a `suspension_chain` release's progression is stepwise (each consecutive root
  differs by one diatonic step in one direction) and its lead voice is `layout.top` (*as built
  2026-09-29, the parts core's K10: the upper member of the planned pair by `Formation.partner_side`,
  `first_in_order()` on every shipped formation*).
- `SequencePanelDrifts` (restated on §3.1's settled design): a same-key `D.sequence.*` episode has
  `sequence_step != 0`, and a step of |1| or |2| satisfies
  `|sequence_step| * (units - 1) <= EPISODE_DRIFT_CAP_DIATONIC` (a folded fifth is always
  admissible); `transposition_interval` stays 0 on a same-key gap.
- `AugmentOnlyOnRelease`: no `augment` in a non-release episode's schedules; the fill's
  `total_planned <= available`.

---

## 8 · Tests (`check_*`; must-rejects; authored fixtures)

- `tests/episode_planner_form_test.py`: `cs_kopfmotiv` extraction exchanges the lines and recomputes
  the offset; a pair whose CS zone has one note refuses the cs_ source; `skeleton_for` prefers the cs_
  source after a top-led statement and falls through when unviable.
- `tests/episode_sequence_draw_test.py` (new): the draw is deterministic, never 0, signed by
  direction; a table without steps is refused; the drift cap bounds reps.
- `tests/rhythm_transform_select_test.py` (NEW — none exists): augment refused off the release
  (must-reject), admitted on it with ≥ 2 reps, preferred on the release's last rep, never on rep 0;
  the loader refuses an entry with the retired `scope` key (or ignores it — decide once, test it).
- `tests/episode_planner_fill_test.py` (new): a release whose augment overfills drops one rep; a
  1-rep episode never augments; `total_planned <= available` always.
- `tests/render_certified_suspension_test.py` (new, authored grid, 4/4, concrete registers that
  clear `FIGURATION_SUPPORT_CLEARANCE`): four half-bar slots with roots C3, B2, A2, G2 and an upper
  arriving on E5 — slot 0 the preparation (E5 over C3, consonant), then the compound chain E5 held
  over B2 → D5, D5 over A2 → C5, C5 over G2 → B4, the bass stating each root; must-reject: roots
  C-G-C-G (no step: declines at slot 1, the decline's `(gate, count)` names the slot and cause);
  must-reject: a compass that excludes the resolution; must-reject: an arrival already dissonant
  against slot 0; must-reject: a 3/4 grid (declines, traced); the tie appears after
  `tie_suspensions` at every slot start in 4/4.
- `tests/render_repetition_ladder_test.py` (new): on a chain release the suspension carrier is tried
  FIRST and the arpeggio never runs when it seats; elsewhere the order is exchange → compound →
  arpeggio → D3 exchange and the suspension step never runs; the declines list names every declined
  path in order (`reject_infeasible_rep`).
- `tests/episode_renderer_solo_test.py::check_underfilled_episode_is_rejected_loudly` re-run (the
  R016 assert must still fire on an authored underfill).
- `tests/spun_request_contract_test.py` (the spun second voices' shared contract) unchanged;
  `tests/root_pin_test.py` unchanged (#0381's scope untouched).

---

## 9 · Predictions

- Duetto G/1 on a 2-bar subject (W7): the trace names ≥ 3 skeleton sources across the episodes,
  including one `cs_*`; the `D.sequence` panel shows `transposition_interval = -1` or `-2` with 3–5
  statements (and the arpeggio carrier's whole-chord declines counted); the release's last rep is
  `augment`; for seeds drawn in (share = T6's held-episode share) the release is `realised by
  certified suspension chain` — the FIRST carrier tried — and the `.note` carries a note held across
  every chord change in the upper voice.
- Invention C/1000 and Am/1000: same shape; the 1-bar seeds still fall through the tail sources (a
  capability, traced). [2026-09-22: not on C/1000 — its drawn 1-bar row has all four zones viable
  (#0496); see Prerequisites.]
- Matrix: error-clean counts never worse; the chain's declines are counted per cell; a cell where the
  carrier declines on EVERY seed drawn in is a stop (the chain's progression or seat is wrong, not the
  draw).
- Bob blind on the episodes describes each in different words; the release named as a breath.

---

## 10 · Gate and docs

The index matrix; the tests above; lawcheck `--new-only`; M008 measured directly on
`rhythm_transform_select.py` (the function must be ≤ 30 after the edit), `render_repetition.py`
(`_render_repetition` shrinks), the new modules; Bob blind (episodes, one seed per genre); **the ear on
whole pieces before merge** (invention and duetto; the release texture explicitly). Docs:
`episode_planner_v2.md` §1 (fields), §2 (six sources), §3.1 steps 2/4/6/7, §3.2 (deleted), §5 (the
two alternation tests retired); `episode_renderer_v2.md` §3.2 (the ladder described at last, the
suspension step), §5 (`exchange_at`); `rhythm_transform.md` §3 (no `scope`), §4.2 rules 3/4, §6 ("the
planner accounts for this" made true), §8.2 (tests now real); `src/episode/_readme.md` (the certified
carriers listed, the ladder, the new modules); `episode_planner_skeleton.py` / `extract_all_skeletons`
docstrings; `episode_planner_build.py` comments (lead alternation gone with W1; the follower rule
dated); `domain_plan.py` comments; `spun_suspension.py` docstring (second consumer);
`spun_request.py` docstring ("five second voices"); `duetto_genre.md` §9 (Device E's home after
W1/W6); `#0381` (the carrier re-derives no pin; scope stays `RootPin`); `domain_harmony.py` RootPin
docstring (the re-derivation sites list: none added); `algorithmic_fingerprints.md` §4 W6 (the settled
design, T6's numbers, the follower rule's reading); `data/episode/rhythm_transforms.yaml` header;
`data/episode/_readme.md` (its augment gate "`scope == "extended"` and ≥ 4 repetitions" retired,
`augment_head` deleted, the release rule stated).

---

## 11 · Hard stops

- A held tone forced dissonant, or a chain continued past a `None` (L021).
- A carrier reading a `RootPin` or re-deriving `state_root`.
- A statement added to `_render_repetition` or `select_transform` above their caps.
- A progression for the chain invented without the mined direction.
- The one confirming compose per cell; a surprise is a stop.
