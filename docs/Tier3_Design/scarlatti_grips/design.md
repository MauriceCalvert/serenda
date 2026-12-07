# G3d -- Scarlatti's hand chords (grips): the build-ready design

**Current state (2026-12-07).** The genre is `essercizio` since 2026-10-11 (renamed from `scarlatti`; its YAML is
`data/genres/essercizio.yaml`, where `grip: lockstep` stands); "scarlatti" below names the genre as it was called
when this record was written. Grips are placed BY PHRASE since 2026-10-10 (`../scarlatti_phrase_design.md` S2.3, P3;
`planner.grip_plan` step 8): S6.4's per-bar chain walk and the G3d.2a left-hand passage cap no longer run on the
compose path (see the G3d.2 block and S6.4). The capriccio's sequence idiom, listed below as a same-voice chord
producer, was deleted on 2026-10-09 (commit "capriccio: cleanups -- the sequence idiom deleted";
`toccata/toccata_implement.md` S4i).

2026-10-09. The G3d design for the `scarlatti` genre (`docs/Tier3_Design/scarlatti_genre.md`), from a judge panel
of three competing designs (architecture, music and build-risk judges) and one synthesis. Every number is cited to
its study, kept beside this file in `studies/`: `W1-NN` is `studies/W1-NN_agentK.md` (code readers 01, 03-06; corpus
studies 02, 07-09; verifiers 10-13; completeness critic 14), `W2-01` the release study (verified by `W2-02`), `W3-01`
the line-plus-layer coverage (UNVERIFIED: its verifier never ran), `A`/`B`/`C` the three designs
(`studies/design_*.md`). The measuring scripts (`c01`/`c04` C's, `bE` B's `b_corpus_eligible.py`, `s_m008.py`,
`s_g3c_room.py`) were session scratch and are not kept; each study states how it measured.

**Operator rulings, 2026-10-09** (Appendix A has the questions as asked):
- **Hand span 12** (the octave) for the harpsichord hand, R8's precedent.
- **R1 allowed:** the shared chord-path fixes and the span may move the duetto and capriccio, every move attributed
  by its step's Q1.
- **R2: no finding.** Device D's one-hand tenth and the two legacy WARNING vetoes are recorded in the duetto and
  capriccio design docs and the log.
- **R3: chord-using sonatas only.** Each hand's per-sonata row is drawn only from the 3/8 sonatas whose rate in THAT
  hand is at least 0.05 per eligible onset (the S11.2 "near-chordless" line); S11.2's figures are restated from the
  filtered rows in B0b.
- **R4: Scarlatti precedent overrides Bob in this genre**, fault by fault, when demonstrated from `scarlatti.db`
  (never argued), as Bach precedent does elsewhere.

**Orchestrator rulings, 2026-10-09** (taken under the operator's unattended mandate, "make sensible decisions
yourself", on the B7+B8 rehearsal's OUTSTANDING 9 and 10; built in step B8b, `build_log.md`):
- **D1: the chain walk is conditioned on at least one grip onset per hand** (S6.4 step 2). *Reason:* the drawn rows
  are chord-using sonatas only (R3), so a piece of this genre uses chords; but a row's floor (0.05 per eligible onset)
  is a SONATA's long-run rate, and a piece has about a third of a sonata's chain, so a low-enter row could walk a
  whole piece without entering (the rehearsal's C/1 gripped in neither hand: P(no entry) ~0.27 RH, ~0.08 LH). A walk
  that grips nowhere is REDRAWN with the next derived stream (deterministic in the seed), the drawn row kept, at most
  64 times -- an assert, never a fallback or a forced entry. The redraw count is traced per hand in `L1 Grips`.
- **D2: the left hand's shape is SAMPLED in the planner, not mode-sought at the surface** (S6.4 step 6, S6.6 S).
  *Reason:* the search minimises -log P(shape | band) per onset, so each band's mode always wins and the measured mix
  (corpus 3/8 LH: 3rd 32%, 8ve 28%, 3+ 21%, 6th 7%, 5th 7%) cannot appear (the rehearsal struck 0 triads in 119 LH
  grips). The PLANNER draws one seeded uniform u in [0, 1) per planned LH grip onset, carried on the `GripPlan` (A005:
  randomness in the planner, the surface reads no RNG); the surface maps u through the cumulative P(shape | band) at
  that onset's band (the mined table's order, the classes of `common.grip_classes`) to a TARGET shape. In the style
  term the target costs 0 (its class relation included) and every other shape keeps its cost, so a target that is
  illegal, or loses on W or U, yields to the next best exactly as before. The cost stays lexicographic (W, U, S);
  hard constraints and warnings are unchanged. The right hand is unchanged (its role table already gives a mix).

**ORCHESTRATOR RULINGS, 2026-10-09 -- B9's close** (taken under the operator's unattended mandate of 2026-10-09,
*"continue unattended as far as possible ... if you need musical opinion, ask Bob. Make sensible decisions
yourself"*, on B9's stop and the build log's OUTSTANDING 10-14; applied in `build_log.md` *B9-close*):
- **R-a: S11.4 item 6 restated** -- the "none" line counts the planned onsets left unstruck EXCLUDING the `key`
  refusals against the other hand's LINE. *Reason:* the line exists to detect a wrong REGISTER MODEL; a refusal
  because the other hand's line already sounds the key is a playability refusal forced by G3c's line geometry (both
  lines are G3c's byte for byte, S11.1), not a register-model error. B9 thereby PASSES on the same four pieces, with
  no recompose (the measurement is re-read; the pieces are unchanged). Measured (B9-close, the `key` refusals
  attributed by a probe of the same compose): RH 2 / 42 = **4.8%** (of the five `key` refusals, four are against
  the LH line and one, Dm/4 bar 59, against the LH's GRIP tone; the first reading, all five excluded, gave 1 / 42 =
  2.4%), LH 25 / 211 = **11.8%** (all four LH `key` refusals are against the RH line). Both under the line (RH 10%,
  LH 30%).
- **R-b: Bob read G/2 and Dm/4 in the dark, under the new mandate** (superseding, for the ship decision, the
  operator's earlier *"no need for bob"*): **NO BLOCKER on either.** His FLAWs, and which the grips cause, are in the
  build log's *B9-close*; the grip-caused one that recurs is Dm/4's chordal hammering at bars 57-60 (LH density,
  G3d.2's scope, B10 below).
- **R-c: LH triads and the `member` drop.** D2 was the one attempt against a structural wall (one bass role per close
  triad, members only, the LH compass at 65) and failed (1 triad of 182 LH grips): per CLAUDE.md (*after one failed
  attempt against a structural wall, abandon it*) it is CLOSED on this change, and its analysis is moved into B10
  below as G3d.2's scope (LH chords: triads by bass role). The `member` drop is RULED an explicit construction rule
  (S6.5): grip tones are chord members, as Scarlatti's are -- beside `class` and `unmeasured`, a rule of how the
  candidate set is built, not a checker-severity veto.
- **R-d: the LH struck-2nd boundary** at a span's last attack (S6.6 hard rule 4) is stricter than the checker in the
  SAFE direction -- it can only yield "none", never a fault. Accepted as built; closed (wontfix, with that reason).
- **R-e: the pre-existing suite failures** (B9's gate table) are other lanes' files and fail identically on HEAD (or
  need `imageio_ffmpeg`, absent from the venv): recorded, not this change's list.
- **R-f: re-stage the two N-voice censuses** at this close. *Outcome (B9-close): STOPPED, not re-staged* -- the
  live `canonical.db` was rebuilt 2026-10-08 (derivations `load@2.4.0`, `pin@2.2.0`, `select@2.2.0`,
  `decorate@2.1.0`), and every committed N-voice artefact (this branch's and master's) carries the 2026-09-29 stamp;
  the seat census refuses to census the frame across the rebuild (*"never census a frame across a rebuild"*), so a
  re-stage first needs the frame ranks re-mined and every dependent artefact re-stamped -- a cross-lane re-stamp,
  not this change's. Left to the orchestrator (build log *B9-close*, OUTSTANDING).

**Status (2026-10-09):** BUILT and AUDIBLE -- `grip: lockstep` in `data/genres/scarlatti.yaml` (now
`data/genres/essercizio.yaml`); B9 passed on ruling
R-a, Bob (R-b) found no BLOCKER, the four delivered to `d:\downloads\serenda\scarlatti_g3d\`. *As built:* S14.
G3d.2 (B10) is the next change.

**G3d.2 (2026-10-10): the design is `design_g3d2.md`** beside this file; operator rulings: **G-1** the passage cap on
the LEFT hand only; **G-2** a row with no measured re-strike (`rows_restrike` `[0, 0]`) is NONE MEASURED and re-strikes
nothing; **G-3** "price them first": `beat_bass` prices `beat_octaves` and `metric_parallels` (G3d.2p) before the
re-strikes (G3d.2b). Build order C0 (mine, dark), C1 (loader and carriers, dark), C2 (G3d.2a), C3 (G3d.2p), C4
(re-strike plumbing, dark), C5 (G3d.2b); S6.4 below carries the draws as each step builds them.
*Closed after C3 (2026-10-10):* C0-C3 are built and stay; C4/C5 were never built (superseded by the phrase plan's P3,
`../scarlatti_phrase_design.md` S2.3), and the G3d.2a passage cap is superseded by the phrase boundaries
(`build_log.md` *G3d.2 CLOSED after C3*).

**Base.** Design C (two of three judges' winner; highest total). Grafted from A: the explicit line marker's
discipline, the fourth producer, the per-step Q1 table and dark census, per-cell-signature subsets, per-sonata chain
rows, member letters for bII, stems, the publish allow-list, the per-part reach reading, cross_relation and
exposed_second on the sonority. Grafted from B: the joint DP with "unstruck" a priced state ranked after warnings,
the shared checker predicates module, the LH shape by bass register, eligible-chain persistence, the census-test
premise, the additivity check, the marker-survival asserts. Moved out of G3d's first compose: C's `prefer_hold`
(both other judges; it re-orders a Bob-named fix and moves a line), now **G3d.2**, a separate change (build step B10).

---

## 0. Verdict

1. **Representation (one authority, L017).** A hand chord stays what four live producers already emit: sibling
   `Note`s of one voice, same onset, same duration. One defaulted field, `Note.grip: bool = False`, marks a member
   that is NOT the line. One function names the line: **a group with no marked member reads its lowest (today's
   reading, so every legacy producer and every committed corpus-chord test is unchanged); a group with any marked
   member has exactly one unmarked member, and that is the line.** Right hand: line on top, grip tones below. Left
   hand: bass at the bottom, grip tones above.
2. **Naming.** *Grip* (one part's lockstep simultaneity), *grip tone* (each added pitch), *line note* (the grip's
   line member). "Chord tone" and "chord member" keep their slot-chord meaning.
3. **Spelling.** Lines are spelled by today's `spell_lines` call on today's input, so **no line pitch can move**. A
   grip tone takes its slot window's MODE from that coordinated spelling (the OD-3 "one mode per slot" law, with the
   lines' mode authoritative), else the slot's own raise rule; an octave grip copies its line note. Its degree is
   its chord LETTER (stacked thirds over the slot's root), so bII spells D-flat. `grid_harmony_spelling.py` (79/80)
   is not edited.
4. **Checker.** Line kinds (parallels, beat octaves, metric parallels, literal repeat, R015, masked resolution,
   exposed second over sustain) stay on lines. The sonority kinds read line + members through one accessor,
   `voice_members`: `range`, `unwarranted_chromatic`, `unresolved_struck_second` (ERRORs); `voice_crossing` and
   `voice_unison` on the hand envelope, `cross_relation`, `exposed_second`, and per-part `hand_reach` (WARNINGs).
   One predicates module, `checker/piece_checker_sonority.py`, serves the checker and the grip search.
5. **Playability.** `harpsichord.yaml` hand span 10 -> 12 as ruled; `ActuatorReach.can_hold` (count <= 3, span <= 12,
   the hand's compass) and "no key in two hands" are hard in the grip search; the checker reads per-part reach for
   `keyboard_2` (warning). `Instrument.monophonic` is derived.
6. **The plan.** WHERE in the planner, per piece, per hand, on two new salts (923, 929): one anonymous per-sonata
   row per hand (its own chain persistence and entry rate on ELIGIBLE bars), a per-cell-signature subset table for
   which onsets of a grip bar, restated bars copying their slots, a per-passage RH class; at least one grip onset
   per hand (ruling D1) and one LH target uniform per LH grip onset (ruling D2, salt 937). WHICH PITCHES in a sixth
   surface family `grip:` after `beat_bass`: a joint exact DP over both hands per span, hard only on ERROR kinds and
   playability, ranked (warnings, unstruck planned onsets, measured style in nats). `beat_bass` never sees a grip,
   so **the RH line and the LH bass are G3c's, byte for byte.**
7. **Writers.** Grips are extra `.note` rows; a `<stem>.lines` sidecar names the line row where it is not the
   lowest (scarlatti RH only). Shared-path fixes: member accidentals, stems from the farthest member, one staff per
   chord, member spelling without neighbour rules, line-only humanisation with members copying their line, played
   length for every member.
8. **Byte-identity.** Every genre without same-voice chords is byte-identical at every step. The capriccio and the
   duetto move only by the listed shared-path fixes and the ruled span, each attributed by its own step's Q1 (R1).
9. **Prediction.** Lines identical to G3c; RH grips on ~4.5-8% of RH onsets at the median draw (3-10.5% quartile
   range), LH on ~17-20.5% (10-28%) -- *restated for R3* (S11.2); zero checker errors, zero new warnings of any kind
   on the four pieces; hard stops in S11.4.
10. **Not addressed** (S13): held tones with their own release (next stage), LH rests, the arpeggiating LH outside
    chord passages, repeated LH chords (G3d.2), RH 3-note chords, acciaccature, the final LH octave, and the
    non-chord gaps W1-09 ranks above chords. A listener will hear "G3c with Scarlatti's chords", not yet Scarlatti.

### 0.1 The judges' fatals and majors, resolved

| Finding | Verified? | Resolution here |
|---|---|---|
| **B fatal:** a fourth live co-onset producer, the capriccio sequence stacks | **Yes.** `common/domain_sequence.py:9` ("a two-note attack is two notes at one onset"), `Stack` at :18; `planner/sequence_lines.py:28-32` (`link_line` flattens each stack); `realizer/realize_sequence.py:27-32`; `data/mined/toccata/seq.yaml:185-198` holds two-note stacks (`[[36,0],[34,1]]`); `data/genres/capriccio.yaml:19` makes `sequence` the default idiom | No migration, no refusal: an unmarked group keeps its lowest-line reading. The stacks are in the B0a census and the G3D Q1 set |
| **A fatal:** "exactly one unmarked member" breaks committed tests that feed UNMARKED chords to `check_piece` | **Yes.** `tests/piece_checker_parts_test.py:78-86, 173-178`; `tests/piece_checker_repeat_runs_test.py:142-153` (BWV 1008/1); `tests/analysis/checker_bowed_preludes_test.py:89-112` (every multi-pitch onset of the twelve bowed preludes, unmarked, `voice=0`) | The rule refuses only a MARKED group without exactly one unmarked member; an unmarked group reads its lowest, as today |
| **B fatal (same):** the `voice_lines` refusal breaks the same tests | Yes | Same cure; no refusal of co-onset groups anywhere |
| **C major:** a positional default can silently revert a lost RH marker to head = lowest | Partly: a PARTIAL loss is now refused (any mark -> exactly one unmarked). A TOTAL loss in a group would read lowest | Three nets: (a) on the scarlatti path no `Note(...)` rebuild runs after emission (verified: `surface_render.py:115` and `playability/breath.py:130` use `replace`, which keeps the field; `realise_ornaments` rebuilds only ornamented notes, and a grip cannot be ornamented); (b) per-path marker-survival tests and a `tie_suspensions` assert; (c) the gate's additivity check: strip the non-line rows named by `.lines` and the remainder must equal G3c's `.note` byte for byte |
| A major: the census test falsified by span 12 | **Yes**, `tools/research/census_nvoice_seats_test.py:162-164` | Restated in step B6 |
| A/B major: `grammar.md` surface_block "all five required" | **Yes**, `grammar.md:381-385` | Updated in step B7, with `tests/surface_fixtures.py:25-29` |
| A major: LH-first then RH, not joint | Yes (A S8.3) | Joint DP over both hands (S6.6) |
| A major: moving `spell_lines` out of `grid_harmony_spelling.py` | Yes | Not moved; grips never enter `spell_lines` (S3.2) |
| A/C/B: grips as one-note lines or runs inside `spell_lines` can move a LINE | **Yes.** Suppression (`grid_harmony_spelling.py:316-330`, `_sounds_natural` :334-344) reverts ANY raise of a pc in the slot window when another line sounds the natural, including pass 2's ascending-submediant raise (:97-117), whose pc is not in `raised_natural_pcs`. A run-line also receives pass-2 raises the grip's harmonic warrant cannot license (music judge) | Grips are spelled from the lines' finished spelling (window mode), never inside the call (S3.2). Lines cannot move |
| A major: widest checker scope (cadence-scoped kinds on legacy riders) | Yes | Cadence-scoped kinds stay on lines (S4.2). Grips live only in body spans |
| A major: `breath_report.surface_of` change contradicts "trace identical" | Yes | Dropped. The breath report is unchanged (S7.6) |
| C major: no per-hand reach in the checker | Yes | Per-part reach reported as `hand_reach` (S5.3) |
| C major: span 12 read from `keyboard_3` instead of the instrument | Yes (the ruling names the harpsichord hand) | `harpsichord.yaml` span 12 (step B6); collateral listed (R1) |
| C major: `cross_relation` and `exposed_second` blind to grips | **Yes**: `_check_cross_relations` and `_check_exposed_seconds` read `by_voice` (`piece_checker.py:221, 254`) | Both read the sonority (S4.3) |
| C wrong claim: `chord_not_stated`, `unrooted_arrival`, `monotone_pitch_field` read lines | **False**: `check_pitch_field(notes=...)` :232, `check_chord_stated(notes=...)` :262, `check_rooted_arrivals(notes=...)` :266 read raw notes | Stated correctly in S4.2: they already see every grip |
| C major: `prefer_hold` inside the first compose | Yes; it reverses G3's Bob-named motion preference (`scarlatti_genre.md` G3 `beat_bass`: "the one-pitch drum Bob named") and a two-pitch held cell is not exempt from `literal_repeat` (`piece_checker_repetition.py:3`, "a single held pitch / pedal is exempt") | Separate change G3d.2 (step B10), its own prediction |
| C major: persistence measured with ineligible bars as breaks (0.672) | Yes (music judge, `bE` 78.0% / 78.8% on eligible bars) | Per-sonata chain rows mined on the ELIGIBLE chain (S6.3) |
| C wrong claim: repeated-chord share 8.8% vs 15.4% "of 3-chord bars" | Yes: they are shares of the 857 three-onset bars (`W1-02` line 78); among three-chord bars 36% repeat | Used correctly in G3d.2 |
| C major: LH class drawn regardless of register | Yes | LH shape chosen at the surface from the measured `shape_by_band` (`bE`) with class keeping (S6.5) |
| C major: crossings written rather than dropping | Yes | Lexicographic (warnings, unstruck, style): a warning-making grip loses to "none" (S6.6) |
| B major: bII deferred | Yes | Member letters (S3.3) |
| B major: one joint row for RH and LH | Yes (corr -0.06, `c01`) | Independent rows per hand |
| B major: required `FigurePlan` fields | Yes (6 constructors in tests) | a defaulted `grips` field (a `GripPlan` or None, default None) |
| B/A major: `.struck` refuses old chorded files / `.chords` disk default | B refuses existing capriccio/duetto `.note` in the CLI | `.lines` is written only when a line is not the lowest; an unnamed group reads lowest (backward compatible) |
| A major: realizers returning `Emission` break `tests/capriccio_sweep_test.py:37, 92` | **Yes** | No realizer return type changes |
| A wrong claim: `sectional.py` grandfathered | It is capped (add-date 2026-07-06) | Not touched here |
| B wrong claims: `arioso_struck.py:89`; crossing relation at :136 | Double built at `arioso_struck.py:50`; relation at `piece_checker_crossing.py:138` | Cited correctly |
| Shared gap: `output/spelling.spell_voice` reads co-onset members as neighbours | **Yes**: the i-1 repeated-pitch shortcut (`spelling.py:102-108`) and `_resolves_up_semitone`'s nearest note at the next onset (:53-66) | Lines through `spell_voice`, members by their own letter (S7.3) |

---

## 1. Representation and the head / line convention (L017)

### 1.1 The data shape

`src/common/domain_note.py` (30/80, capped; `__post_init__` 5/30) gains one trailing defaulted field:

```python
    # A GRIP TONE: struck WITH its part's line note -- same voice, same onset, same duration (lockstep, G3d) -- and
    # never a step of the line. A co-onset group with any grip tone has exactly one unmarked member, its LINE NOTE
    # (theory.voice_line). Minted only by the emission tail's grip channel; vocabulary.md S5 "grip".
    grip: bool = False
```

`__post_init__` gains `assert not (self.grip and self.ornament is not None)` (a grip tone carries no sign). A trailing
defaulted field keeps equality, `replace()` and pickling byte-identical for every existing Note (W1-05 measured it).
No writer names the field, so `.note`, `.mid`, sidecar and trace bytes are unchanged.

### 1.2 The line rule -- one function

`src/theory/voice_line.py` (21/80, capped). `_chord_head` (:23-35, 4 statements) becomes `_line_note`:

```python
def _line_note(*, group: list[Note], voice: int) -> Note:
    """The line note of a co-onset group. An UNMARKED group (no grip tone) reads its lowest member, the reading every
    producer before G3d declares by placement (Device D, the struck support, the arioso octaves, the sequence stacks)
    and the corpus readers rely on. A MARKED group has exactly one unmarked member, which is its line: a lost or
    doubled marker is refused here, naming the producer to fix. All members share one duration (D008, as today)."""
```

- Refused: a marked group with zero unmarked members, or with two or more; unequal durations (exists).
- `_line` (:38-54) and its monophony assert are unchanged.
- **New accessor, built from the same grouping in the same pass** (a private `_groups(notes)` serves both, so the
  two readings can never disagree, #0378):

```python
def voice_members(*, notes: list[Note]) -> dict[int, dict[int, tuple[Note, ...]]]:
    """voice -> line note onset tick -> the group's NON-line members in pitch order (marked or not: the physical
    sonority). Empty for a chordless voice."""
```

Module 21 -> ~34; `_line_note` ~8; `voice_members` ~6; `_groups` ~5.

### 1.3 The convention per hand, and per producer

| Producer | Members | Line note | Reading vs today |
|---|---|---|---|
| **G3d RH** (`surface_grip`) | grip tones BELOW the line, marked | the TOP (the `sequence_head` line) | new |
| **G3d LH** | grip tones ABOVE the bass, marked | the bass (lowest) | new |
| Device D (`episode/pseudo_third.py:181`) | the tenth-above double, unmarked | lowest = the lower line | unchanged |
| Struck support (`realizer/realize_support.py:94-97`) | members above the bass, unmarked | lowest = bass | unchanged |
| Sequence stacks (`realizer/realize_sequence.py:27-32`; *deleted 2026-10-09 with the capriccio's sequence idiom*) | the stack's upper notes, unmarked | lowest | unchanged (no longer produced) |
| Arioso struck arrivals (`planner/arioso_struck.py:50`, `realizer/realize_chordal.py:30-33`) | the planned bass, unmarked | lowest = the octave-below double | unchanged |

**Why the arioso is left.** Its docstring says the double "moves no line" (`arioso_struck.py:12-13`); the checker
reads the double as the line. Once crossing and unison read the hand ENVELOPE (S4.3), the bass part's envelope
includes the planned bass, so the one place where the reading could hide a fault (a crossing) is covered; the
parallel kinds compare pitch classes of compound intervals, which an octave shift does not change. Marking the double
would move the capriccio's checker reading and write `.lines` files for it -- a subsystem the ruling does not name.
`toccata_implement.md` S4f item 5 gains one sentence recording the reading (step B1).

**The "real bass".** `unrooted_arrival` and `final_sonority` read the lowest SOUNDING pitch from raw notes
(`piece_checker.py:241, 266`). LH grips lie above the bass; RH grips lie above the LH envelope or are refused as
crossing (cost). So the bass stays the lowest.

### 1.4 Not precluded: the next stage

- **A held tone with its own release (R2, W2-01).** A grip tone whose duration exceeds its line note's: relax
  `_line_note`'s equal-duration assert for MARKED members only (a marked member still starts with its line note; it
  releases at or before its voice's next attack), and teach `chord_group` and LilyPond a second voice.
- **A layer with its own rhythm (M2, W3, unverified).** Widen `grip: bool` to a role enum (`line`, `grip`, `layer`)
  and let a `layer` note stand without a co-onset line note. The line rule still reads "exactly one line member per
  group". Neither stage needs a second representation of sounding pitch.

### 1.5 What S1 does not address

In-hand two-voice writing (RH 36% of simultaneities, W2-01); an RH grip ABOVE its line (W2-02: 47-58% of R2 holds sit
above); the engraving anchor stays the lowest member (`output/chord_group.py:13`, a notation fact, S7.3).

---

## 2. Naming (vocabulary.md wins)

`chord tone` (slot-chord member: `assert_accompaniment_chord_tones`, `chord_tone_degrees`) and `chord member` /
`opening member` (vocabulary.md, a spun window's offset) are taken. `grip` and `line note` occur nowhere in `src/`,
`tools/`, `data/` or `docs/Tier1_Normative/` (grep; the one hit is a bowing comment, `data/humanisation/mix/cello.yaml:17`).

New entries in `docs/Tier1_Normative/vocabulary.md` S5, after **Part** (:171):

- **Grip** (2026-10-09, G3d) -- one part's lockstep simultaneity: its LINE NOTE struck together with one or more
  GRIP TONES, all released together. One harmonic gesture of one part (*"a chord is one harmonic gesture, not N
  voices"*, the operator 2026-10-09), never a voice, never two parts. NOT the slot's chord (a *chord tone* is a
  member of that), and NOT the engraver's notational chord (`output.chord_group`, whose anchor is the lowest member).
- **Grip tone** -- each pitch a part strikes with its line note: same voice, same onset, same duration. `Note.grip`.
  Line readers skip it; sonority readers include it.
- **Line note** -- the one unmarked member of a grip: what every line reader reads (`theory.voice_line`). In the
  scarlatti genre "head" also means the subject's Kopfmotiv, so documents say "line note".

Surface family key: `grip:` (values `none`, `lockstep`). Sidecar: `<stem>.lines`. Trace lines: `L1 Grips`, `L2g`.
"Double-stop" stays the bowed and corpus term (`analysis/*`).

---

## 3. Degree and spelling

### 3.1 The lines are spelled exactly as today

`emission/emit.py` (12/80, grandfathered; `spell_and_emit` 11/30). Refactor without changing bytes: the line-list
construction and `spell_lines` call (:36-47) move into

```python
def spelled_lines(raw: RawVoices, harmonic_grid: HarmonicGrid) -> list[tuple[int, list[RawNote], list[int]]]:
    """(voice, its onset-sorted raw tuples, their spelled pitches) per voice, ascending -- the ONE coordinated
    spelling every line gets (today's spell_and_emit body)."""

def spell_and_emit(raw: RawVoices, harmonic_grid: HarmonicGrid, grips: RawVoices | None = None) -> list[Note]:
```

With `grips` None or empty the output is today's, byte for byte (a test compares two calls). With grips,
`emission/grip_emit.py` (new, ~15 statements) mints each grip tone `Note(..., grip=True)` at the pitch
`theory.grip_spelling.grip_pitch` gives, then the list is sorted `(onset, voice)` as today.

`grid_harmony_spelling.py` (79/80, capped) is **not edited**; `spell_lines` (:264) receives exactly today's input.

### 3.2 A grip tone's pitch: the window mode (`theory/grip_spelling.py`, new, ~25)

```python
def grip_pitch(*, natural: int, onset: Fraction, slot: HarmonicSlot,
               window_lines: tuple[tuple[Fraction, int, int], ...]) -> int:
    """The sounding pitch of a grip tone of natural MIDI *natural* at *onset* (window_lines: (onset, natural,
    spelled) of every LINE note, any voice, attacked in *slot*'s window). If some line note of the same natural
    pitch class sounds in the window, the grip takes the form (natural or raised) of the latest such note at or before
    *onset*, else the earliest after it -- the mode in force. Otherwise the slot's own rule: raised iff the pc is in
    raised_natural_pcs. An OCTAVE grip (same natural pc as its own line note) therefore always copies its line."""
```

Why this and not "extra lines in the same `spell_lines` call" (the handoff's wording, B's and C's choice):

- The call's purpose is OD-3 (one mode per slot) and no neighbour logic. The window mode delivers both: a grip
  joins the mode the lines set and is never anyone's neighbour.
- Inside the call, a grip's NATURAL suppresses a line's raise in the window -- including pass 2's
  ascending-submediant raise (`grid_harmony_spelling.py:97-117`, then the fixpoint :316-330), whose pc is not in
  `raised_natural_pcs`. A grip would then rewrite the melody (A minor: the line's F#->G# becomes F->G#). Outside the
  call it cannot.
- A grip RUN spelled as a line takes pass-2 raises a grip's harmonic warrant does not license (music judge), which
  would be an `unwarranted_chromatic` ERROR.
- A grip whose window mode is a raise its own warrant does not license (the F# a line's pass 2 set, under a grip
  whose line note does not ascend into the next slot) is an ERROR, so the search never chooses it (S6.6). That is
  OD-3 plus the ERROR rule, not a new veto.

What the window mode does NOT do: let a grip's natural override a line's raise (by design: lines are the stage's
inputs, "additive, never replacing"). Not addressed: an inner augmented second between consecutive grips of a run
in minor (F under A in iv, then G# under B in V); the checker reads no grip-to-grip motion, and Bob may name it
(S13.2).

### 3.3 A grip tone's degree: its chord letter (`theory/chord_letters.py`, new, ~25)

```python
def member_letters(*, slot: HarmonicSlot) -> dict[int, int]:
    """Each slot chord pc -> its LETTER index (0=C .. 6=B): the root letter is the one that stacks every member in
    thirds above it (interval above the root 3-4 st -> +2 letters, 6-8 -> +4, 9-11 -> +6, 1-2 -> +1, 5 -> +3) with
    each member within one semitone of its letter's natural; among valid root letters, the fewest altered members,
    then the sharp side. A chord no letter stacks is refused (a numeral the grammar does not admit)."""

def letter_degree(*, letter: int, local_key: str) -> int:
    """The 1-based degree of *letter* in *local_key* (spell_voice reads (degree, local_key) back to the letter)."""
```

- Member grip tone: degree = `letter_degree(member_letters(slot)[pc])`. Worked: bII in C (Db F Ab): root letter D
  needs 2 alterations, C needs 3 (C# E# G#) -> D: **Db**, degree 2; `spell_voice` folds 61 against D to alter -1
  (`output/spelling.py` docstring: "a lowered one -1 (a flat) automatically"). bII in A minor (Bb D F): **Bb**. V/V
  in C (D F# A): **F#**. V of A minor (E G# B): **G#**. vii°7 of A minor: **G#** B D F.
- Passing grip tone (a non-member under a non-member line note, S6.5): its position letter, the line note's letter
  minus 2 (3rd) or minus 5 (6th), at the window-mode pitch.
- Octave grip: its line note's degree.
- Key: a grip is minted in `frame.melody_frame.local_keys[i]`, the line's own minting key, and stamped
  `spec.from_key` with the line (`surface_render.py:115`). A grip contract asserts the two agree where a grip is
  minted; a mismatch can arise only where the line itself would engrave against the wrong key (W1-04 risk 7).
- Today's G3c grids draw no applied or flat-prefixed numeral (B verified, the four traces); the letter rule is the
  one path every grip takes, so it has callers now and handles bII when G2 draws one.

### 3.4 M008 here

`emit.py` 12 -> ~20 (grandfathered); `spell_and_emit` 11 -> ~9 + `spelled_lines` ~8; `emission/grip_emit.py` ~15;
`theory/grip_spelling.py` ~25; `theory/chord_letters.py` ~25; `grid_harmony_spelling.py` 79/80 untouched.

---

## 4. Checker -- lines and sonority

### 4.1 Two readings, one grouping

`check_piece` (`piece_checker.py:105`; module grandfathered 38/80, `check_piece` 28/30, its comments treat 30 as
the cap) gains one statement: `members = voice_members(notes=notes)` after `by_voice` (:192) -> **29/30**. Every
sonority kind receives `members=members` as a keyword in its existing call (0 statements).
`unresolved_struck_second` already takes `notes` and builds its own (`piece_checker_struck_second.py:33`).

### 4.2 Kinds that stay on LINES, and why

| Kind | Why |
|---|---|
| `parallel_perfect` (D013), `beat_octaves` (W4), `metric_parallels` | D013 is defined between voices (`laws.md`); a grip tone is not a voice. Scarlatti keeps line-to-line perfects at 0.4% and writes member-made perfects at 4.5% across hands and 5.4% in one hand, 79-87% of them octave doublings moving as one gesture (W1-08 h, W1-13 claim 7) |
| `literal_repeat`, `bar_shape_repeat` | A melodic loop is a loop whatever its grips do; folding grips into the cell only makes the gate more lenient (W1-01) |
| `unprepared_dissonance` (R015), `masked_resolution`, `exposed_second_over_sustain` (cadence-scoped) | Grips exist only in body spans; cadence stamps sound soprano plus bass (`cadence_render_pipeline.py:302-306`, W1-04), so no grip falls in a cadence window. A grip tone is a chord member (LH always; RH unless its line note is itself a non-member, when it moves in parallel with it), so it adds no dissonance its line note does not already carry (asserted by the grip contract). Legacy members in cadence windows stay as today |
| `chord_not_stated`, `unrooted_arrival`, `monotone_pitch_field`, `final_sonority`, `span_boundary`, part kinds | Already read RAW notes (`piece_checker.py:232, 241, 244, 262, 266, 279-285`), so they already see every grip. Grips can only state a root, never hide one |

### 4.3 Kinds that read the SONORITY

The new module `checker/piece_checker_sonority.py` (~25) holds the predicates both the checker and the grip search
call (L017, one authority):

```python
def sounding(note: Note, members: dict[int, dict[int, tuple[Note, ...]]]) -> tuple[int, ...]: ...  # line + members
def hands_cross(upper: tuple[int, ...], lower: tuple[int, ...]) -> bool:   # min(upper) < max(lower)
def shared_key(a: tuple[int, ...], b: tuple[int, ...]) -> bool:            # a set intersection
def steps_on_any(*, nxt: tuple[int, ...], pitch: int) -> bool:              # a pitch of the next attack within a step
```

*As built after review R:* the module also holds every PER-VERTICAL rule the search prices or vetoes, so neither side
keeps a copy -- `SECOND_CLASSES` / `struck_second` (the literal 2nd of `unresolved_struck_second` and
`exposed_second_over_sustain`), `raised_natural(pitch, slot, into_slot)` (the cross relation's raise, with the line's
ascent), `leap_isolated` and `exposed_second(...)` (the whole weak-beat test at one vertical). The checker kinds and
`surface.surface_grip_cost` call these functions.

| Kind (tier) | Module / function (statements now) | Rule for members |
|---|---|---|
| `range` (ERROR) | `piece_checker_geometry._check_ranges` (10) -> ~13 | every member inside `PairScope.range_of(voice)` |
| `unwarranted_chromatic` (ERROR) | `piece_checker_chromatic._check_chromatic_warrant` (16) -> ~20 | `pitch_is_licit(member, slot, into_slot=_ascent_slot(line, i))` (`theory/grid_harmony_warrant.py:93`): the HARMONIC warrant with its line note's ascent (the gesture moves as one); no figural warrant (a member has no stepwise neighbour of its own) |
| `unresolved_struck_second` (ERROR) | `piece_checker_struck_second._pair_faults` (14) -> ~19; `_steps_on` (5) via `steps_on_any` | every sounding pitch of va against every sounding pitch of vb struck together a literal 2nd apart (`_SECOND_CLASSES` {1, 2}); a pitch steps on when its voice's next CONTIGUOUS attack sounds a pitch within a step. A 2nd inside one hand is not this kind |
| `voice_crossing` (WARNING) | `piece_checker_crossing.voice_crossing_faults` (2) -> 3; relation at :138 | `hands_cross(sounding(na), sounding(nb))`; `_persistent_relation_faults` (26/30) untouched (the relation is its parameter) |
| `voice_unison` (WARNING) | `voice_unison_faults` (2) -> 3; relation at :170 | `shared_key(...)`. Its docstring's "a single voice's double-stop ... is never paired against itself" still holds |
| `cross_relation` (WARNING) | `_check_cross_relations` (22) -> ~25 | members join both the raised and the natural candidates, across voices only |
| `exposed_second` (WARNING) | `piece_checker_exposed_seconds._check_exposed_pair` (19); the per-pitch-pair test moves to a helper `_exposed_at` (~6) so the function stays ~21 (*as built after review R:* the test is `checker.piece_checker_sonority.exposed_second`) | a literal weak-beat 2nd between any sounding pitches of the two voices; a member's leap isolation is its line note's |
| `hand_reach` (WARNING) | `piece_checker_hand_reach.hand_reach_faults` (2) -> ~4; new `playability/playability_part_reach.py` (S5.3) | per part of a body stating no `hand_span`: its sounding pitches must fit its own hand |

**Legacy effect.** `voice_members` is physical: Device D's double, support members, stack members and arioso doubles
are judged too. Predicted: no new ERROR (support members are never raised naturals, `support_plan.chord_members`;
Device D spells its double against the grid; stacks carry the witness's raises with their line's ascent). Possible new
WARNINGs on the duetto and capriccio: envelope crossings where Device D's tenth rises over the upper part, and
`hand_reach` where Device D puts a tenth (15-16 st) in one hand (`pseudo_third.py:53`, `DIATONIC_TENTH_STEPS = 9`). A
new ERROR in any other genre is a hard stop (S8, S11).

### 4.4 Pricing a grip-made parallel or doubling

Not priced in G3d, and that is the rule working. `fault_cost` prices only what the checker reports
(`checker/fault_cost.py:1-15`), and no checker kind reads a grip's parallel (S4.2), on the corpus evidence. The grip
choice follows Scarlatti's measured interval-by-role table, which carries his doubling rate. If a listener names
grip-made parallels as a cause recurring across seeds, the cure is a new WARNING kind (e.g. `grip_parallel`, cross-hand,
excluding a grip's octave of its own line) registered in `PIECE_FAULT_KINDS` / `PIECE_WARNING_KINDS` (the partition
assert in `constants_piece.py`), which `fault_cost.cost` then prices -- no per-module list. The two legacy producers
that VETO a parallel (`pseudo_third._drop_parallels` :224, `realize_support.certify` :45) are not copied (R2).

### 4.5 Intra-hand

Grips never strike a 2nd, 7th or tritone inside one hand (candidates are 3rds, 6ths, octaves, 5ths and close triads,
S6.5); acciaccature (LH 6.0%, RH 1.4%, W1-01) are not built and no ERROR kind is added for them. An intra-hand
cross relation inside a slot cannot be written: the grip takes the window's mode (S3.2).

### 4.6 The `.note` re-read parity

`tools/check_piece_cli.load_note_csv` (`check_piece_cli.py:33-50`, grandfathered, 6 statements -> 7) passes its rows
through `output.note_lines.mark_lines(notes, lines_path)` (S7.1). The CLI has never matched the compose gate in full
(no grid, no spans, `PAIR_DEFAULT`, default ranges, :72-73), so **parity means: for any argument set A,
`check_piece(N, A) == check_piece(R, A)`, N the in-memory notes and R the re-read of their written `.note` +
`.lines`.** `degree` differs (the CLI fills 1); no checker kind reads it (L025, #0179). `hand_reach` is computed in
`driver_pipeline` (:336), not in `check_piece`, so it is outside the CLI today and stays so.

`tools/research/repetition_load` (the pre-audition loop gate) keeps its documented "chords intact" reading (a lenient superset
of the line gate) -- runbook S5 says so.

---

## 5. Playability

### 5.1 The rule (hard in the grip search)

| Constraint | Search | Checker |
|---|---|---|
| Per hand: line + grip tones `<= max_simultaneous` (3, `harpsichord.yaml:30, 43`), spread `<= span` (12), inside the hand's own range (RH 53-89, LH 29-65; L003, `range_guard.assert_in_range` already refuses a note outside it) | HARD: `ActuatorReach.can_hold` (`playability_reach_model.py:33`) on the part's actuator | per-part `hand_reach` WARNING (S5.3) |
| No key struck or held by both hands at one instant | HARD (playability, `fault_cost.py:12-14`) | `voice_unison` WARNING on the envelope |
| ERROR kinds (range, unwarranted chromatic, unresolved struck second) | HARD (`fault_cost.is_hard_kind`) | ERRORs |
| Envelope crossing | COST (L004: a cost, never a veto) | `voice_crossing` WARNING |
| Gap between the hands | not ruled; measured only (LH chord top a median 9 st under the RH, W1-02 e) | -- |

### 5.2 The span: 12, as ruled

`data/instruments/harpsichord.yaml:33, 46` `span: 10 -> 12`, and its header (:4-11) restated: R8's ruled 12 is now the
general harpsichord hand span; `body_reach` (`playability_body_reach.py:44-61`) still replaces it with a formation's
stated `hand_span` where one exists. Consequences, verified:

- **The capriccio's chordal body.** The raw instrument span has exactly one composing reader,
  `composition_model/sectional_chordal.bass_window` (:63-71, `ceiling = compass[1] - hand.span`, `reach = hand.span`).
  Its bass ceiling drops by 2 and its reach rises by 2, so capriccio struck-support and chordal-body notes move. The
  capriccio rides `keyboard_4_hands`, whose body already states `hand_span: 12` (its playability judge used 12 while
  its bass window used 10); the ruling makes the two agree. Listed under R1.
- **`tools/research/census_nvoice_seats_test.py:162-164`** asserts the instrument file's span differs from R8's 12 ("or it
  states nothing"). Restated: the ruling of 2026-10-09 made them equal; the test keeps the `body_reach` identity and
  asserts the instrument's span equals `R8_HAND_SPAN`.
- No other COMPOSING `load_instrument_reach` caller reads `span` (`certificate_key.py:63`, `subject_source_admits.py:50`,
  `subject_source_exposition_seats.py:34` read compass only; verified). *Corrected by review R:* one tool does --
  `tools/research/nvoice_finals_census.py`'s `instrument_file_span` hold model is the file's own span, so since B6 it equals
  the `r8_span12` model; its test (`tools/research/nvoice_finals_census_test.py`, which no suite ran until R added the tools
  root to `runtests.cmd`) was restated in R, and the staged finals census still carries that column measured at 10
  until it is re-staged (build log, OUTSTANDING).
- Other keyboards (organ, clavichord, piano) keep their files: the ruling names the harpsichord.

### 5.3 Per-part reach in the checker (`playability/playability_part_reach.py`, new, ~30)

```python
def part_reaches(scoring: Scoring) -> tuple[PartReach, ...]:
    """Every part riding ONE hand of a keyboard body that states no hand_span (keyboard_2): its voice and its hand's
    ActuatorReach -- the actuator whose compass is the part's (the bass_window precedent, sectional_chordal.py:67),
    the instrument's span and max_simultaneous."""

def part_reach_faults(*, notes: list[Note], parts: tuple[PartReach, ...]) -> tuple[tuple[Ticks, int, tuple[int, ...]], ...]:
    """(onset, voice, pitches) at every attack where a part's own sounding pitches (line + members) cannot be held."""
```

`piece_checker_hand_reach.hand_reach_faults` gains `parts=` and files these as `hand_reach` (the existing WARNING
kind; the `constants_piece` partition is untouched). `driver_pipeline._gate_and_score` (module 78/80, capped) changes
one call's arguments (`:336`), 0 statements. `keyboard_2.yaml:15 hand_span: null` stays (its meaning: several parts per
hand; `formation_rules` admits it only for 3+ parts). A chordless `keyboard_2` piece has one pitch per attack, which
always fits: byte-identical.

### 5.4 `Instrument.monophonic`

Hard-coded `True` at `driver_capability.py:113`; no reader (grep). Derived:
`monophonic=fields["max_simultaneous"] == 1` with `fields = _capability_fields(block)` (`:157`: default 1).
`part_instrument` 8 -> 9. Byte-identical (no reader). `playability.md` S7's "Declared but inert" note updated.

### 5.5 Not addressed

RH tenths (3.6% of 3/8 struck RH chords; 98 of 112 wide cases with the LH silent, W1-08 b); 4-note chords (LH 3.3%);
the total two-hand span (G3c already sits inside it).

---

## 6. The plan -- the music

### 6.1 Division of labour (A005)

| Decision | Who | When |
|---|---|---|
| Each hand's chord habit (persistence, entry, RH class mix) | `planner/grip_plan.py` | once per piece, beside the figure plan (`periodic.py:371`), on salts 923 (RH) and 929 (LH) |
| Which bars are grip bars (passages) | same | same, over the piece's BODY bars (the `figurations` spans, `periodic.py:343`) |
| Which eligible onsets of a grip bar | same | same, from the per-cell-signature subset table |
| The RH passage's class (third / sixth / octave) | same | at each passage's first bar |
| The LH target shape's uniform (ruling D2) | same | per LH grip onset, on salt 937 |
| The PITCHES (and the LH shape, preferring its target) | `surface/surface_grip*.py`, family `grip: lockstep` | render, after `beat_bass`, before `spell_and_emit` |

Pre-grid is enough: grips are planned only on body bars, eligibility is a property of the drawn cells, and
restatement is the figure plan's role. Cadence arrivals and finals carry no grip by construction (one note per hand,
as 62-64% of Scarlatti's halves end, W1-08 f). The approach bar inside the body is not thinned, as measured (W1-07:
16.8% vs 15.4%).

### 6.2 The facts the plan obeys

| Fact (3/8) | Number | Source |
|---|---|---|
| RH chords on the 8th grid; rate on 8th IOIs vs 16ths | 92.8%; 32.9% vs 7.6% | W1-07 a-b |
| LH chords on the 8th grid; six-16th bars | 95.7%; 1/1722, an artefact | W1-02 b, W1-10 |
| Lockstep share of simultaneities (LH sounding) | RH 66%, LH 93% | W2-01 |
| Grip rate per ELIGIBLE onset, per sonata | RH median 0.169 [Q1 0.039, Q3 0.239; 0..0.81]; LH 0.229 [0.109, 0.362; 0..0.68]. R3's rows (B0b): RH 16, 0.212 [0.143, 0.273; 0.051..0.807]; LH 18, 0.276 [0.170, 0.373; 0.085..0.663] | c01, bE; B0b mine |
| RH and LH density per sonata | independent (corr -0.06) | c01 |
| Persistence on the eligible-bar chain | RH 78.0% vs 7.6%; LH 78.8% vs 10.5% (adjacent eligible bars). On S6.3's chain (a skipped bar carries the state, the planner's walk), B0b: all 22 RH 75.5% vs 9.3%, LH 75.6% vs 10.0%; R3's rows pooled RH 76.0% vs 12.6%, LH 76.1% vs 11.8% | bE; B0b mine |
| Passage lengths | RH median 1 bar (53% single-bar); LH median 2 (39% single) -- heterogeneous across sonatas | c04 |
| Within a grip bar | three 8th dyads = 19.3% of RH chord bars; LH downbeat chorded 92% | W1-07 d, W1-02 b |
| Restated figure keeps its chord slots | 75.4% (135/179) | W1-07 e |
| RH passage class | third 54%, sixth 24%, octave 6%, other 16%; grips following their passage class 82% | c04 |
| RH tone by line role | R: 6th 60.2%, 8ve 24.8%; 3: 3rd 62.5%, 6th 21.2%; 5: 3rd 69.4%; 7: 3rd 82%; non-member: 3rd 58.6%, 6th 33.3% (n=1038) | W1-07 c |
| LH shape by bass register | <48: 8ve 91%; 48-54: 3+ 36%, 8ve 30%, 3rd 12%, 5th 11%, 6th 9%; 55-59: 3rd 44%, 3+ 32%, 6th 12%; >=60: 3rd 56%, 3+ 24% | bE |
| LH class kept chord to chord | 83.4% | W1-02 f |
| LH chord to chord | hold-hold 28.7%, step-step 32.1%, third-third 11.1%; bottom note holds 37.0% | W1-02 f |
| Both hands at one onset | 1.2% of onsets, x3.2 on downbeats; 2.8% of common 8th-grid onsets | W1-08 d, bE |
| Crossing at a chord onset; shared key | 2/1886; 0/1874 | W1-08 c |
| One-hand span | struck RH <= 12 96.6%, LH 99.4% | W1-08 b |

### 6.3 The mining (R10: study -> rules -> compose; composing never reads a named sonata)

`tools/research/mine_keyboard_texture._staff_bars` (:35-49) keeps one pitch per onset (`max`/`min` ... `group by onset_tick`).
It stays the figure's reader: `figure_plan.yaml` must re-mine byte for byte (step B0b's proof).

- The staff choice (`max`/`min` by mean pitch, :39-42) is factored into `_staff(conn, movement, upper)`, used by
  `_staff_bars` and a new `_staff_onsets(conn, movement, upper) -> {onset_tick: {pitch: release_tick}}` (every pitch,
  gate > 0, zero-gate duplicates dropped: the 215 artefacts, W1-10..13). One staff selection, one tool (A007).
- `main` gains `--grips-out` (default `data/mined/scarlatti_binary/grip_plan.yaml`) and writes both tables in one run.
- New pure analysis `analysis/keyboard_grips.py` (~55): per movement and staff, the line (upper TOP, lower BOTTOM,
  the `_staff_bars` convention), eligible onsets, LOCKSTEP grips (>= 2 distinct pitches, one shared release, 0-tick
  tolerance, W2-01), HAND-SAFE upper facts (only where the lower staff sounds: staff is not hand, W1-11, W2-01), span
  <= 12, the chain bars and their transitions, the chorded subset of each bar, restatement (`analysis.keyboard_texture`'s
  classify), the RH interval below the line by line role (role from the expert label's root and chord type), the LH
  shape above the bass by band.
- New `analysis/keyboard_grips_table.py` (~50): the per-metre fold.
- Eligibility is ONE definition, `common/grip_eligibility.py` (~12), read by the miner, the planner and `FigurePlan`:

```python
def eligible_indices(cell: tuple[Fraction, ...], *, grid: Fraction, shortest: Fraction) -> tuple[int, ...]:
    """Indices of *cell*'s onsets on *grid* whose value is at least *shortest* (3/8: the 8th, both)."""
```

The table (exact keys, validated by `planner/grip_plan_load.py`; `figure_plan_load.py` is untouched):

```yaml
corpus_stamp: {...}
metres:
  3/8:
    movements: 22
    eligible: {grid: 1/8, shortest: 1/8}           # the metre's beat unit; read back by planner and FigurePlan
    upper:
      # one anonymous row per sonata, sorted: [chain_bars, stay_n, stay_hits, enter_n, enter_hits, third, sixth, octave]
      rows: [[...], ...]
      rows_excluded: {unobserved_stay: k, no_built_class: k}   # see below
      subsets:  {"0,1/8,1/4": {"0": n, "0,1": n, "0,1,2": n, ...}, ...}   # per eligible-onset signature, chord bars only
      restate:  {n: 179, kept: 135}
      class_kept: {n: ..., kept: ...}             # grips following their passage class
      interval_by_role: {root: {third: n, sixth: n, octave: n, fifth: n}, third: {...}, fifth: {...},
                         seventh: {...}, other: {...}}
    lower:
      rows: [[chain_bars, stay_n, stay_hits, enter_n, enter_hits], ...]
      rows_excluded: {unobserved_stay: k}
      subsets: {...}
      class_kept: {n: 981, kept: 818}
      shape_by_band: {edges: [48, 55, 60],
                      "<48":   {octave: n, third: n, fifth: n, sixth: n, triad_53: n, triad_63: n, triad_64: n},
                      "48-54": {...}, "55-59": {...}, ">=60": {...}}
```

- **The chain** is the hand's bars with at least one eligible onset whose signature was ever chorded (a non-empty
  `subsets` entry). Miner and planner walk the same chain (one definition), so `stay`/`enter` mean the same thing.
- **Rows** carry no K number (R10; a test asserts the format). A row whose stay is unobserved (its only chord bar is
  its last chain bar) or (RH) whose chords are all unbuilt classes is excluded and COUNTED, never defaulted.
- **Coverage, no fallback:** the loader asserts every cell of `figure_plan.yaml` (both hands) with an eligible onset
  has a `subsets` entry (possibly empty = never chorded, which keeps that bar off the chain).

### 6.4 The draw (`planner/grip_plan.py`, new, ~55; each function <= 20)

Per hand, on its own `random.Random(seed + salt)`:

*Superseded in part (2026-10-10):* the essercizio's plan names its phrases (`composition_model/periodic.py` passes
`phrases=` to `figure_plan_for_piece`), so step 2's chain walk is replaced by the phrase walk
`planner.grip_plan_phrases.phrase_walk` (`../scarlatti_phrase_design.md` S2.3, P3; `planner.grip_plan` step 8) and the
G3d.2a passage cap retires; the row (step 1), restatement, onsets, RH class, LH targets and ruling D1's conditioning
still apply as written. Step 6a's re-strike flags stay all False (C5 was never built).

1. **Row.** `row = rng.choice(table.rows[hand])`: the piece's habit is one measured sonata's persistence and entry,
   hence its density and its passage lengths (the heterogeneity a pooled chain loses: 53% single-bar RH passages
   pooled with a 78% stay). The RH and LH rows are independent draws.
2. **Chain.** Walk the hand's chain bars inside the piece's body bars in order; the first is a grip bar with
   P(enter); each later one with P(stay) after a grip bar, P(enter) after a plain one. A body bar not on the chain is
   skipped and the state carries across it. *Ruling D1:* the walk is CONDITIONED on at least one grip onset in the
   hand -- a walk that grips nowhere is redrawn, the row kept, on the next derived stream (`random.Random(
   "grip-redraw:<seed>:<salt>:<k>")`, k = 1, 2, ...), at most 64 times, then refused by an assert (a row that never
   enters, or a chain too short for it, is a table/planner fault, never forced).
3. **Restatement (RH).** A RESTATE bar (`domain_figure_plan.py:47`: it repeats the bar before's cell) after a grip
   bar copies that bar's gripped indices with P(`restate.kept / restate.n`); otherwise step 2 decides it.
4. **Onsets.** A grip bar draws its gripped subset from `subsets[signature]`, weighted by count.
5. **RH class.** At each RH passage's first bar, draw third / sixth / octave from the row's class counts; it holds
   through the passage. The LH has no plan-level class: its shape follows the bass's register at the surface.
6. **LH targets** (*ruling D2*): one uniform u in [0, 1) per planned LH grip onset, in bar and index order, on its own
   stream (salt 937, so the walks are untouched); the surface maps it to the onset's target shape (S6.6; G3d.2a:
   through P(shape | bass role, band) over the legal shapes).
   *G3d.2a, step 2's cap:* the row is drawn as an index (`choice(range(n))`, the same draw), and a LEFT-hand passage
   is capped at the row's `rows_longest` (ruling G-1): the uniform is drawn as before, a capped bar is plain, so the
   stream is unchanged until a cap fires; `GripHabit.longest` / `capped` traced (`L1 Grips` LH `longest 18 (capped
   1x)`).
6a. **G3d.2 (C1, dark; `design_g3d2.md` S2.2, S4.2):** one KEEP uniform per planned LH grip onset (salt 947,
   `planner.grip_plan_lower.keep_uniforms`; the surface's class chain, read from C2) and a RESTRIKE flag per piece bar
   (`lower_restrike`, all False until C5); `GripStyle` carries the role table `shape_by_role_band` and each class's
   chance-corrected persistence `class_keep` (k_c), loaded by `planner.grip_plan_lower_load`, with `lower_cell` /
   `lower_target` (read from C2). No existing stream moves.
7. **Trace (D003):** `L1 Grips: RH row (stay 0.81, enter 0.09, share 0.32) -> 14 grip onsets in 6 passages over 31
   chain bars, 0 redraws (class bars: third 4 sixth 2 octave 0); LH row (...) -> 27 grip onsets in 7 passages over 44
   chain bars, 1 redraws` -- once per piece, through
   `planner.grip_plan.trace_grip_plan(tracer, figure_plan)` (returns at once when no grips: 1 statement in
   `periodic.build_spans`, grandfathered).

**Data shape** (`common/domain_grip_plan.py`, new, ~25):

```python
GRIP_CLASSES_UPPER: frozenset[str] = frozenset({"third", "sixth", "octave"})

@dataclass(frozen=True)
class GripPlan:
    upper: tuple[tuple[int, ...], ...]   # per piece-bar: indices into FigurePlan.cells[bar] that carry a grip
    lower: tuple[tuple[int, ...], ...]   # per piece-bar: indices into FigurePlan.lower_cells[bar]
    upper_class: tuple[str, ...]         # per piece-bar: the RH passage class, "" where the bar has no RH grip
    lower_u: tuple[tuple[float, ...], ...]   # ruling D2: per piece-bar, one target uniform in [0, 1) per LH grip
    upper_rate: float                    # the drawn rows' measured rates per eligible onset (traced)
    lower_rate: float
```

*As built (B7, B8b):* the two rates are `upper_habit` / `lower_habit` (`GripHabit`: stay, enter, the stationary share,
chain bars, onsets, passages and, ruling D1, `redraws`), with the eligibility `grid` / `shortest` and the `style`
tables beside them (build log B7+B8). `grips_fit` also refuses a `lower_u` misaligned with `lower` (a count per bar
other than the LH grip count) or a u outside [0, 1).

- `FigurePlan` (`domain_figure_plan.py:22`) gains `grips: GripPlan | None = None`; `__post_init__` (13 -> 14) adds
  one assert calling `grips_fit(plan)`: aligned lengths, every index an `eligible_indices` index of its cell, a class
  exactly on bars with RH grips. A plan cannot schedule a grip on a 16th.
- `figure_plan_for_piece` (`figure_plan.py:97`, 2 -> 4) gains `grip_bars: frozenset[int]` (empty = draw nothing) and
  returns `replace(plan, grips=draw_grip_plan(...))` when non-empty. `draw_figure_plan` (23/30) and the salts 911/919
  are untouched, so roles, cells, shifts and lower cells are bit-identical.
- `periodic.py:371` passes `grip_bars=grip_body_bars(recipe=brief.surface, figurations=figurations)` (a planner helper
  returning the body bars when `brief.surface.grip != "none"`, else empty): 0 new statements at the call.

### 6.5 Which pitches: candidates (`surface/surface_grip_candidates.py`, new, ~55)

Inputs, all already in `render_surface` (`surface_render.py:83-98`): `lead`, `lower` (RawVoices), `frame`
(`melody_frame.local_keys[i]`, the lines' minting keys), `harmonic_grid` (`slot_at`), `spec.figure_plan.grips`,
`scoring` (each hand's `ActuatorReach`), `departure` (the RH's first note after the span).

A planned onset must be a line note with exactly that onset and that cell value (asserted, naming the plan/line
disagreement). A line note's diatonic position comes from `theory/harmony_scale.diatonic_pos_of_midi` in its frame
key; `beat_bass` already holds the bass's (`surface_beat_bass.py:62`). For each candidate: natural MIDI at the
position, sounding pitch by `grip_pitch` (S3.2) against the lines' coordinated spelling (`emission.emit.spelled_lines`,
the call `spell_and_emit` will make), degree by S3.3.

**RH, below the line** (dyads only): third (2 positions below), sixth (5), octave (7), fifth (4).
- A candidate whose sounding pc is a member of the slot chord is admitted.
- A non-member is admitted only when the LINE note is itself a non-member: the parallel passing 3rd or 6th (W1-07
  implication 6: "harmony member first, diatonic interval second").
- Never at or above the line; never the line's pitch.

**LH, above the bass, members only** (90% of LH added tones are members, W1-02 a): octave (+7), third (+2), fifth
(+4), sixth (+5), close triads 5/3 (+2, +4), 6/3 (+2, +5), 6/4 (+3, +5), every tone a member, span <= 12 (close
position 92.9%, W1-02 a).

**"none"** is a candidate at every planned onset.

**Construction rules, not vetoes** (as built, `surface_grip_candidates`; *ORCHESTRATOR RULING R-c, 2026-10-09*): a
candidate is dropped, and the drop counted, by three rules of how the candidate SET is built -- `member` (a grip tone
is a chord member, as Scarlatti's are: the LH's added tones are 90% members, W1-02 a; the RH's one exception is the
parallel passing 3rd or 6th above), `class` (a diatonic interval that sounds as no mined class after the window mode)
and `unmeasured` (P = 0 in the mined table: the corpus never wrote it). They are construction, like "below the line",
not checker-severity vetoes, so the 2026-10-07 *Out of the rut* rule (warnings are costs) is not engaged; `warrant`
and `reach` are the checker's ERROR kind and playability. The member rule is also the wall D2's triad targets met
(one bass role per close triad); its cure is G3d.2's (B10), not a relaxation here.

### 6.6 The search (`surface/surface_grip_search.py`, new, ~60; no function over 25)

An exact dynamic programme per span over the union timeline of both hands' planned onsets. It never completes
greedily past a budget: the state space is small (<= 5 RH x <= 8 LH choices) and the DP is exhaustive (2026-10-08).

- **State:** each hand's last grip choice (and its onset and end), plus the pending struck-second obligations.
- **HARD** (a path that breaks one is dropped; only checker ERROR kinds and playability, CLAUDE.md *Out of the rut*):
  1. `can_hold` per hand on line + grip (count, span 12, the hand's range).
  2. No shared key: a grip pitch is not any pitch the other hand sounds (line or grip, held included) during it.
  3. `unwarranted_chromatic`: `pitch_is_licit(grip, slot, into_slot=_ascent_slot(line, i))`, the checker's own
     warrant (`_ascent_slot` exported from `piece_checker_chromatic`).
  4. `unresolved_struck_second`: a grip struck a literal 2nd from an other-hand pitch attacked at the same onset
     opens an OBLIGATION, discharged when either side's next contiguous attack sounds a pitch within a step
     (`steps_on_any`). A side whose next attack carries no planned grip is decided at once (its line note is known);
     a side whose next attack is planned is decided at that transition. Both sides failing drops the path. A side
     whose next attack lies beyond the span is decided by the next note known at plan time (`departure` for the RH
     when a cadence follows) and otherwise counts as failed -- the one conservative boundary (at most the span's
     last attack). *ORCHESTRATOR RULING R-d (2026-10-09): accepted as built and closed* -- stricter than the checker
     in the safe direction only (it can yield "none", never a fault); plumbing the cadence's first bass pitch as an
     LH `departure` would change the render path's signature for at most one attack per span.
  5. By construction, asserted after emission: RH grips below their line, LH above their bass, members (S6.5), on
     eligible onsets of body spans, sounding pitch == preview.
- **Objective, lexicographic** (every term read from the checker's own severity or a measured table; no weight):
  1. **W** -- WARNING units the grips ADD, through the shared predicates: envelope crossing per vertical,
     `exposed_second` per weak-beat vertical, `cross_relation` per slot window.
  2. **U** -- planned onsets left "none". A likelihood term (the plan's measured density), so it ranks below a
     checker verdict, as every style term does.
  3. **S** -- style, in nats:
     - RH: `-log P(interval | line role)` (`interval_by_role`) `- log P(class relation)`, P = `class_kept` when the
       interval is the passage class, `1 - class_kept` otherwise. Worked: a third-class passage over C-E-G gives E/C,
       F/D (passing), G/E -- parallel thirds -- and over the root C the sixth E/C below (C's S2.9 table, reproduced).
     - LH: `-log P(shape | band(bass))` (`shape_by_band`) `- log P(LH class relation)` to the previous grip of the
       run (`class_kept` 83.4%) -- except the onset's TARGET (*ruling D2*): the planner's u for that onset mapped
       through the cumulative P(shape | band(bass)) in the mined table's order (`GripStyle.target`) names one shape,
       which costs 0 in all (its class relation included); every other shape keeps the cost above. Minimising alone
       made each band's mode win every onset (B7+B8 rehearsal: no triad in 119 LH grips); the target makes the struck
       shapes follow the measured mix. A target dropped by S6.5 (member, reach, warrant, class) or losing on W or U
       yields to the next best by these costs, exactly as before. Consequence: consecutive LH grips' shapes are drawn
       independently given the band, so the measured class keeping (79-83%) is no longer reproduced where the targets
       are legal.
       *Restated by G3d.2a* (`design_g3d2.md` S2.2): the target is marked after the candidates are built
       (`surface.surface_grip_target`), drawn from P(shape | bass role, band) over the onset's LEGAL shapes
       (`GripStyle.lower_target`; the band row when the role cell holds under 10 grips), or kept by the gated class
       chain (the previous target's class at its chance-corrected persistence k_c, only on a shape holding >= 5% of
       the new cell). The cost above is unchanged, so the candidate set is today's.
  Ties: candidate order (deterministic).
- **Is a dropped grip a fallback?** No substitute is constructed: "none" is a legal state the ranking compares,
  priced by U. **Is warnings-before-unstruck a veto?** No: a warning-making grip stays in the search and wins
  whenever every alternative costs more warnings; it loses to "none" because "none" adds no warning, and a checker
  verdict outranks a likelihood. That is Scarlatti's own choice (2 crossings in 1886 chord onsets).
- **Trace:** `L2g grips bars a-b: RH planned P struck S (3rd x, 6th y, 8ve z, 5th w), none U (crossing k, reach j,
  struck 2nd i, warrant h); LH planned ... (8ve, 3rd, 5th, 6th, 5/3, 6/3, 6/4)`. Scarlatti only.

### 6.7 Where it runs: the sixth surface family

- `common/domain_surface.py`: `SurfaceRecipe` gains `grip: str` (11 -> 12); `_FAMILIES` (:15) gains `"grip"`.
- `surface/surface_recipe.py`: `_FAMILIES` follows `fields()` (:18); the constructor call (:46-49) gains
  `grip=block["grip"]` (11 statements, unchanged).
- `data/genres/scarlatti.yaml:28-33` (now `data/genres/essercizio.yaml`) gains `grip: none` (step B7) then `grip: lockstep` (step B9). Only scarlatti declares
  `surface:` (grep).
- `surface/surface_grip.py` (new, ~35): `GRIP = {"none": no_grips, "lockstep": lockstep_grips}`.
- `render_surface` (`surface_render.py:67`, 20 -> 22): after the contracts (:99-100),
  `grips = _select(table=GRIP, key=recipe.grip, family="grip")(lead=lead, lower=lower, span=spec, frame=frame,
  grid=harmonic_grid, scoring=scoring, departure=departure, tracer=tracer)` and
  `spell_and_emit(raw=raw, harmonic_grid=harmonic_grid, grips=grips)` (:104). The `L2s` line (:109-113) is NOT
  extended, so a `grip: none` scarlatti trace is byte-identical.
- **`beat_bass` is untouched** (`surface_beat_bass.py:44`: `events = sorted(lead)` reads one RH pitch per onset);
  grips are never in `lead`, so the bass search sees G3c's RH and returns G3c's bass. `introduced_parallels`,
  `assert_lead_in_band` and `assert_accompaniment_chord_tones` read the lines, unchanged.
- New contract `surface_contract.assert_grips(...)` (module 18 -> ~30).

### 6.8 What the plan does not address

Both hands chording on downbeats (x3.2: the streams are independent); RH triads and 4-note chords (7-8%); RH 5ths
beyond the role table, tritones and in-hand 7ths; LH acciaccature; repeated LH chords (G3d.2); grips at cadence
arrivals (Scarlatti 12-19%) and the final LH octave (25/30 of his final LH chords), both on the shared cadence stamp
(`driver_pipeline.cadence_notes`, every genre); the LH-silent textures where half his pooled RH chords sound (G3c's
LH never rests).

---

## 7. Writers, engraving, performance, counts

### 7.1 `.note`, `.mid` and `<stem>.lines`

- **`.note`**: a grip tone is one more row, same offset, track and duration -- the existing chord form
  (`exordium_buildmid._write_note`, :286). No column is added. **`.mid`**: one note pair per grip tone; unchanged code.
- **`output/note_lines.py`** (new, ~30): `write_lines(notes, path)` writes CSV `offset,track,midi` (offsets by the
  writer's own `common/note_event.note_decimal`, so they match the `.note` rows character for character), one row
  per co-onset same-track group whose line note is NOT its lowest member. **No such group, no file** -- every other
  genre writes none (`q1_diff` counts a one-sided file as moved, `tools/q1_diff.py:71-73`). `mark_lines(notes,
  lines_path)`: in each co-onset same-track group the named row is the line, else the lowest; every other row gets
  `grip=True`. Refused: a `.lines` row inside no group of 2+ rows, two named rows in one group, an offset matching no
  row.
- Called from `driver_outputs._write_outputs` (`:353`, beside `_write_formation`): module 76 -> 77/80, function
  18 -> 19.
- Carried: `publisher/publish.py:52-55 _BUNDLE_SUFFIXES` gains `.lines` (a literal); `tools/q1_diff.py:26
  TEXT_SUFFIXES` gains `.lines`. `assembly/section_join` and `tools/capriccio_fugue` join capriccio pieces, which can
  never write `.lines` (no marks); `section_join`'s docstring records that a joined genre that ever grips must carry it.
- Readers documented: `check_piece_cli` (S4.6); `tools/research/repetition_load`, `tools/research/breath_census`, `tools/bob_sheet`
  read rows (Bob reads the gesture).

### 7.2 LilyPond / MusicXML (the shared chord path)

1. **Member accidentals (live bug).** `ly_note_tokens.note_token` (:49-58, 16/30) suffixes every member with the
   HEAD's tag, and `autoAccidentals` is off (`ly_score_frame.py:57`), so a G# grip under an unaltered B prints G.
   `ly_voice._chord_members` (:25, 8 -> 9; module 73 -> 74/80) returns `(note, tag)` pairs; `note_token` (16 -> 17)
   suffixes each member from its own tag.
2. **Stems (S3.10).** `stem_assign._solo` (3 -> 5), `_group_direction` (13 -> 15) read the member farthest from the
   middle line; `_opposed` (7 -> 8) compares the chord's top/bottom, as `layout_check_rules` REJECT 2 does. Module
   54 -> ~60/80.
3. **One staff per chord.** `staff_assign._grand_staff` is 29/30 (module 74/80): untouched. New `output/chord_staff.py`
   (~12) runs in `staff_layout.resolve_layout` (19 -> 20) after `assign_staves` (:135): every member takes its anchor's
   staff and clef via `member_of`, as A2/A3 already copy stem and beam. `cross_staff.flag_cross_staff` (18 -> 19)
   skips members when choosing a beam group's first and last notes. RH sixths below a low line reach ~56, under the
   split, so this is load-bearing for scarlatti.
4. **The anchor stays the lowest member** (`chord_group.py:13`): it is the stem/beam/cursor carrier, a notation fact;
   its docstring says it is not the line. The artefact annotation reads `voice_lines` (line notes), unchanged.

### 7.3 Member spelling in the score (`output/spelling.py`, the shared gap)

`score_source.build_score_source` (:139-156, 24/30) passes every note of a voice to `spell_voice`, whose i-1
repeated-pitch shortcut (`spelling.py:102-108`) and `_resolves_up_semitone` nearest-note read (:53-66) see co-onset
members as neighbours: a member between two equal line notes breaks the shortcut, and a member a semitone above can
respell a flat-folded line note sharp (a bII grip Db before a chord holding D natural would print C#). New
`output/score_spelling.py` (~18): `spell_part(notes_of_voice)` sends the LINE notes (`voice_lines`) through
`spell_voice` and each member through `spell_member` (new in `spelling.py`, ~3: its letter from its degree, its alter
folded, no neighbour rule). `build_score_source` calls it (24 -> 23).

### 7.4 Humanisation and the consort render

The walks (`analysis_melodic_voice`, `timing_inegales` at 1.5 on the 8th that grips sit on, `timing_offsets`,
`analysis_phrase` peak) and `snap_chord_onsets` (lowest-member timing, `humanisation/chords.py:33`) see members as
melodic neighbours. Fix at the one replay seam:

1. `driver_sidecar.build_humanise_sidecar` (:114, 6/30) writes `"grip": true` on a marked note only (the key is absent
   otherwise, so a chordless or legacy sidecar is byte-identical).
2. `humanise_events_and_articulation_from_sidecar` (:172, 10 -> 12) splits each voice's notes by the line rule
   (`voice_lines` / `voice_members` on the sidecar notes: marked groups by the mark, unmarked by lowest), humanises the
   LINES only, and calls new `humanisation/grip_perform.py` (~20): each member takes its line note's performed onset,
   duration and velocity and keeps its own pitch. Pairing: within a voice, the k-th line note by composed onset with
   the k-th performed note of that voice by performed onset, pitches asserted equal (a humaniser does not promise
   index order: `engine.py` re-sorts).
3. Articulation records are keyed `(voice, humanised tick)`, so members share their line's record.
4. **Played length.** `exordium_played_length._performed_note` (:125, 11 -> 12): `inter` is measured to the voice's
   next STRICTLY later onset (today `inter <= 0: return ev`, :146-147, leaves every member but one unphrased), and
   every member of a group takes the group's fill, so a chord releases together.
5. `snap_chord_onsets` becomes a no-op on the compose path; kept for `tools/humanise_midi.py` (a bare `.mid` returns
   chords as unmarked siblings -- its lowest-line reading of an RH chord is a documented limitation).
6. **Parity for `publish --video`:** `.mid` and `.human.mid` carry the same `(channel, pitch)` multiset
   (`video_beatmap.quarter_anchors`); a test asserts it.
7. **Struck, not rolled** (the scarlatti consort's target does not roll; rolling is the operator's taste).
8. **Mix:** LH octaves and triads sum on the LH channel. Bob cannot judge balance; the render is delivered and the
   duck depth (`mix/consort_keyboard_seat.py`) re-tuned only on his word.

Physical rule, so the capriccio's and duetto's `.human.mid` move where they hold same-voice chords (R1).

### 7.5 Ornaments

`output/ornament_realise.realise_ornaments` (:59, 9 -> 11) asserts that no ornamented note has a co-onset grip in its
voice (a set of grip `(voice, onset)` built once). `_trill` (:37) rebuilds Notes and would drop the field; scarlatti's
only ornament is the cadence stamp's trill, which carries no grip. With the Note invariant (S1.1) and a must-reject test.

### 7.6 Trace, counts, reports

- `L3 N notes`, `L3 Total` and `batch_summary notes=` keep counting Notes (sounding pitches), their meaning for the
  capriccio and duetto chords today; scarlatti's counts rise by its grip tones.
- New lines `L1 Grips` and `L2g`, scarlatti only, absent at `grip: none`.
- **Breath report: unchanged.** Scarlatti declares no texture preset, so each bar's runner is the voice with most
  attacks (`breath_report_stops.py:35`); an LH triad counts three. Report-only; recorded, not changed (changing
  `surface_of` would move the capriccio's and duetto's traces for a report).
- `tools/research/probe_notes_moved.compare` (:72, 4 -> 5) counts ADDED notes too, so an additive change does not read "0%
  moved, revert it" (E011 does not bind this change: the operator named the fault).

---

## 8. Byte-identity

### 8.1 The proof sets

- **New Q1 set `G3D`** in `data/selection/q1_sets.yaml` (data, M010): the four scarlatti pieces (C/1, G/2, Am/2, Dm/4);
  duetto C, G, Am, Dm x 1000-1001 (Device D is on: `duetto.yaml:97`); capriccio `idiom` sequence (default), chordal
  and arioso, keys C and Dm, seeds 1000-1001 (the struck support, the chordal body, the arioso arrivals, the stacks).
  *Since 2026-10-09 the sequence idiom is deleted: the set's unpinned capriccio items draw their idiom from the
  palette (chordal, arioso or fast_arioso, `data/genres/capriccio.yaml`), so no item composes a stack.*
  *B0a census (2026-10-09, `tools/research/grip_scan.py census` over the BEFORE root):* same-voice groups only in the capriccio
  (81 dyads: 80 sequence-stack thirds in the runner, 1 arioso octave; no span over 12) and the duetto (10 Device D
  tenths, spans 15 and 16, in sets SQ's and DA's duetto pieces -- G3D's own duetto seeds draw none); none elsewhere;
  no octave split. The struck support strikes members only on a sectional
  piece with no inner part (`sectional_sections._opening`: `with_members=not roles.inner`), and every capriccio, alone
  or in a suite, is four parts, so its members never sound: the set's LIVE same-voice chords are the stacks, the arioso
  octaves and Device D's tenths, and the chordal items carry none (they still measure B6's bass window).
- **Item key `idiom`** (optional): `tools/q1_sets.py:18 _OPTIONAL` gains it (load_sets 16, unchanged);
  `tools/q1_compose._item_job` (:66, 9 -> 10) passes `--idiom` (the compose CLI has it); the dest name gains it
  (`jobs_of` 17 -> 18).
- **The screen at each step:** `tools/q1.py compose` of `N2,X,SQ,DA,CS,T,K,C,V,G3D` on the tree BEFORE the step and
  AFTER it, then `tools/q1.py diff` (performed: `--performed` for the steps that move `.human.mid`). `B` (the published
  bundles, incl. `004_Duetto_A_Major_Harpsichord`) at the final gate, reported, never frozen.

### 8.2 Per step: must be identical, may move, and why

| Step | Must be byte-identical | Allowed to move, and why it is in scope |
|---|---|---|
| B0a census, G3D set; B0b mining | everything (no reader); `figure_plan.yaml` re-mined byte for byte | -- |
| B1 marker, line rule, `voice_members` | everything (nothing marks; the unmarked rule is today's) | -- |
| B2 emission, window mode, letters | everything (`grips=None` is today's path) | -- |
| B3 `.lines`, CLI, publish, q1_diff | everything (no `.lines` written) | -- |
| B4 engraving + performance fixes | `.note`, `.mid`, `.trace` everywhere; every file of every piece WITHOUT a same-voice chord (B0a census) | capriccio and duetto `.ly`/`.mxl`/`.pdf` (member accidentals, stems, one staff per chord, member spelling) and `.human.mid` (line-only humanisation, played length). Each is a defect on the one chord path scarlatti's density makes audible and visible every chordal bar; gating by provenance would keep two behaviours for one fact (R1) |
| B5 checker sonority, per-part reach, `monophonic` | `.note`, `.mid`, `.ly`, `.human.mid` everywhere; `.trace` of every chordless piece | capriccio and duetto `.trace`: new WARNING lines only (envelope crossing/unison, cross relation, exposed second, per-part `hand_reach` -- Device D's tenths), each listed. **A new ERROR anywhere is a hard stop** |
| B6 span 12 | everything but the capriccio | capriccio struck-support / chordal-body notes, via `bass_window` only (the ruling's object, R1) |
| B7 recipe key, plan, `grip: none` | everything, **including scarlatti** (the `grip: none` proof: its four `.note`, `.mid`, `.trace`, `.human.mid` equal B6's) | -- |
| B8 lockstep family (dark, yaml still `none`) | everything including scarlatti | -- |
| B9 `grip: lockstep` (audible) | every genre but scarlatti | scarlatti: grip rows, `.lines`, `L1 Grips`/`L2g`, counts; its line rows unchanged (S11) |

Every moved file is attributed to its step's cause by the diff; an unlisted move is a surprise and a hard stop.

---

## 9. Tests (E008: properties, no golden files; must-reject fixtures for every new validator and assert)

Written with each step; run at the gate only (E009).

| Area (file) | Must reject | Accept |
|---|---|---|
| `Note` (`tests/domain_note_test.py`) | a grip with an ornament | defaults keep equality and `replace` |
| Line rule (`tests/voice_line_test.py`) | a marked group with 0 unmarked members; with 2 unmarked + 1 marked; unequal durations (exists) | an RH group whose top is unmarked reads the top; an unmarked group reads its lowest; the committed corpus-chord tests (`piece_checker_parts_test`, `piece_checker_repeat_runs_test`, `checker_bowed_preludes_test`) unchanged |
| `voice_members` | -- | members = group minus line, pitch order; empty without chords; built from the same grouping as `voice_lines` |
| Marker survival (`tests/grip_marker_test.py`) | `tie_suspensions` merging a grip or a gripped note (assert, `harmony_realise.py`) | each step of the scarlatti tail (`render_surface` stamp, the driver sort, `apply_breaths`) keeps `grip` |
| Emission (`tests/emit_test.py`) | a grip with no line note at its (onset, duration); a grip at its line's natural MIDI | `grips=None` and `grips={}` equal today's Notes for the same raw (two calls) |
| Window mode (`tests/grip_spelling_test.py`) | -- (pure) | A minor: a grip F under a line whose F# (pass 2) sounds in the window is previewed F#; the lines' spelled pitches with and without grips are equal (a line F->G# keeps F#); an octave grip of a raised line note is raised; no line in the window -> the slot rule |
| Letters (`tests/chord_letters_test.py`) | a chord no letter stacks | bII in C -> Db F Ab and `spell_voice` "Db" (rejects "C#"); V/V in C -> F#; vii°7 in A minor -> G# |
| `.lines` (`tests/note_lines_test.py`) | a row in no group; two named rows in one group; an unmatched offset | write+read reproduces `(pitch, onset, duration, voice, grip)`; a lowest-line piece writes no file |
| CLI parity (`tests/check_piece_cli_test.py`) | the twin: the same `.note` WITHOUT `.lines` gives a different RH line (the sidecar is load-bearing) | `check_piece(N, A) == check_piece(reread, A)` on a fixture with RH top-line dyad runs and LH grips |
| Checker sonority (`tests/piece_checker_grip_test.py`) | each fires where today's checker is silent: a grip out of compass -> `range`; an unlicensed raised grip -> `unwarranted_chromatic`; an RH grip a 2nd from the LH bass, neither stepping on -> `unresolved_struck_second`; an RH grip below the LH top -> `voice_crossing`; a shared key -> `voice_unison`; a grip raised against the other hand's natural in the slot -> `cross_relation`; a weak-beat literal 2nd between a grip and a leap-isolated note -> `exposed_second` | the struck-second twin that steps on through its next grip is silent; an LH octave grip in parallel octaves with the RH line is NOT `parallel_perfect` (D013 between voices) |
| Per-part reach (`tests/playability_part_reach_test.py`) | an LH dyad of 13 st; 4 notes in one hand; a keyboard_2 tenth (Device D's) | an octave (12) passes (would have failed at 10); a chordless keyboard_2 piece reports nothing |
| Span ruling (`tools/research/census_nvoice_seats_test.py:162-164`, restated) | -- | the instrument span equals `R8_HAND_SPAN`; `body_reach` identity kept |
| `monophonic` | -- | harpsichord hand False; recorder True |
| Plan loader (`tests/grip_plan_load_test.py`) | a missing or extra key; a negative count; a row with stay_hits > stay_n; a figure-plan cell with an eligible onset and no `subsets` entry; a row carrying a movement identifier | the mined file loads |
| Plan draw (`tests/grip_plan_test.py`) | `FigurePlan` with a grip index on a 16th, off the 8th grid, misaligned, or a class on a bar without RH grips; (D2) a `lower_u` outside [0, 1) or of another count than the LH grips; (D1) a row that never enters hits the redraw bound's assert | (D1) a sparse row on a short chain whose first walk enters nowhere is redrawn until each hand grips, deterministically; RESTATE copies the bar before's indices; ineligible onsets never gripped; same seed same plan; the figure plan's roles/cells/shifts/lower cells identical with and without grips |
| Recipe (`tests/surface_recipe_test.py`) | a `surface:` block without `grip`; an unknown `grip` key at dispatch | `tests/surface_fixtures.py:25-29` gain `grip="none"` |
| Candidates and search (`tests/surface_grip_test.py`; separate from `surface_figure_test` 132-191, whose line fixtures stay) | (contract) an RH grip above its line; an LH grip below its bass; a grip at its line's pitch; span 13; 4 notes; a grip on a 16th; a key in both hands; a grip in a cadence span | a third-class passage over C-E-G yields E/C F/D G/E; over the root, the sixth; an octave above a bass of 54 is refused by compass and a member taken; a candidate making an unresolved struck 2nd is never chosen; "none" traced with its reason when every candidate is hard-illegal; a crossing grip loses to "none" |
| Engraving (`tests/ly_chord_test.py`) | a raised member over an unaltered head printed without its sharp (fails on today's code); a chord split across an excursion edge | stems from the farthest member |
| Member spelling (`tests/score_spelling_test.py`) | a Db member respelled C# by the next chord's D | a line's repeated pitch held across a co-onset member |
| Performance (`tests/grip_perform_test.py`) | a member released earlier or later than its line in `.human.mid`; inégales swinging a chord's members apart | N grip tones -> N `.human.mid` notes at their line's onset, duration, velocity; equal `(channel, pitch)` multisets in `.mid` and `.human.mid`; played length phrases every member alike |
| Ornament | an ornamented note with a grip | -- |
| Miner (`tests/keyboard_grips_test.py`, hand-built onset groups) | -- | unequal release is not lockstep; a zero-gate duplicate is dropped; span 13 excluded; an off-8th onset ineligible; an RH grip with the LH silent excluded |
| `probe_notes_moved` | an additions-only diff reading 0 moved | -- |
| Q1 item key (`tools/q1_test.py`) | an unknown item key (exists) | `idiom` accepted and passed as `--idiom` |

---

## 10. Docs, in the same commit as the behaviour (doc drift is a defect)

| Doc | Change | Step |
|---|---|---|
| `docs/Tier1_Normative/vocabulary.md` S5 | grip, grip tone, line note (S2) | B1 |
| `docs/Tier4_Specs/domain.md` Note spec (:248-252, already stale: Fraction timings, no `local_key`/`ornament`) | rewritten from `domain_note.py`, with `grip` and its invariants | B1 |
| `theory/voice_line.py:1-18`, `checker/piece_checker_timeline.py:28-38`, `common/domain_note.py:33-35` (stale ornament comment) docstrings | the line rule; lines vs sonority | B1 |
| `docs/Tier3_Design/surface_algebra.md` S3-4 | the tail's grip channel (S3); the sixth family `grip` (S6.7) | B2, B7 |
| `docs/Tier4_Specs/piece_checker.md:273` | input invariants (one line per voice; marked groups; lockstep); which kinds read lines, which the sonority | B5 |
| `docs/Tier1_Normative/laws.md` L004 (:68) | crossing between one body's voices is read on their sounding envelope -- **normative text: the operator's, flagged in R1** | B5 |
| `docs/Tier2_Architecture/playability.md` S7 (:385-397), S10 (:514) | per-part reach; span 12; `monophonic` derived; "no chords today" removed | B5, B6 |
| `data/instruments/harpsichord.yaml:4-11` header | span 12 is general now | B6 |
| `docs/Tier4_Specs/notation_output.md` S3.10 (:674-694) | anchor vs line; member accidentals; stems as implemented; one staff per chord; the stale `close_pac` sentence deleted (no `close_pac` in `src/`, grep); also `prelude_planner.md:244` | B4 |
| `docs/Tier5_Guides/humanisation.md:37` | "lines are monophonic; a grip tone performs as its line note" | B4 |
| `humanisation/chords.py`, `playability/playability.py:1-12` ("nothing triggers it yet"), `output/chord_group.py:1-8`, `realizer/realize_support.py`, `episode/pseudo_third.py`, `planner/arioso_struck.py`, `assembly/section_join.py` docstrings | the grip reading; legacy members unmarked | B4, B5 |
| `docs/Tier3_Design/toccata/toccata_implement.md` S4f item 5 | the arioso arrival's line reading (S1.3) | B1 |
| `docs/Tier3_Design/duetto_genre.md` S3.3a | Device D's double is an unmarked member; its tenth is reported by per-part reach | B5 |
| `docs/Tier1_Normative/grammar.md:381-385` | `surface_block` gains `grip: STRING`, "all six required" | B7 |
| `corpus/samples/README.md` (:60-70), `workflow/bob.md:32`, `workflow/runbook.md` S5 | rows sharing a track and offset are ONE hand's grip; the RH line is its top row (named in `<stem>.lines`), the LH line its bottom; `.lines` in the publish bundle list | B3 |
| `data/mined/_readme.md`, `checker/_readme.md`, `surface/_readme.md`, `theory/_readme.md`, `output/_readme.md`, `playability/_readme.md` | `grip_plan.yaml`; new modules | per step |
| `docs/Tier3_Design/scarlatti_genre.md` | S2.8 the chord study (S6.2's table); S4 G3d: this design, the prediction (S11); G3's "What G3 does not address" (:249-251) updated; *As built* after the compose; G3d.2 recorded | B0b, B9 |

The design and prediction go into `scarlatti_genre.md` before code (CLAUDE.md: designs live under `docs/`, never
`output/`). *As done (review R):* S2.8 went in at B0b; S4's G3d entry (this design's pointer, the rulings R1-R4, D1,
D2, and S11's prediction as restated) went in at R, after the DARK steps B1-B8b -- which moved no scarlatti note, each
proved by its Q1 -- and before B9, the one step that makes grips sound. B9's "prediction committed to the doc first"
is that entry.

---

## 11. Written prediction -- the four-piece recompose (C/1, G/2, Am/2, Dm/4; 3/8; seeds as G3c)

Baseline `output/g3c_base/`. Body-eligible onsets (`s_g3c_room.py`): RH 75 / 70 / 70 / 95; LH 81 / 134 / 134 / 129.
G/2 and Am/2 share seed 2, so they share the figure plan AND the grip plan (same onsets, different pitches): three
plans in four pieces.

### 11.1 What does not move

- **Every G3c line row** -- the RH line, the LH bass, the cadence stamps -- in all four pieces. Check: decode each
  `.note` with its `.lines` (`note_lines.mark_lines`), drop the grip rows, and the remainder equals G3c's `.note` byte
  for byte. Nothing in G3d can move a line (S3.2, S6.7), so **0 line rows move; one moved row is a hard stop.**
- Line-reading warning counts (`parallel_perfect`, `beat_octaves`, `metric_parallels`, `bar_shape_repeat`) equal
  G3c's per piece; `literal_repeat` 0.

### 11.2 How many grips (drawn per piece: a range; middle figure at the median row)

*Restated for R3 (B0b, 2026-10-09).* The rows are the chord-using sonatas only: RH 16 of 22 (rate per eligible onset
median 0.212 [Q1 0.143, Q3 0.273; 0.051 to 0.807]), LH 18 of 22 (0.276 [0.170, 0.373; 0.085 to 0.663]), mined into
`grip_plan.yaml`. The figures are those rates times each piece's body-eligible onsets (above), shares of its RH / LH
onsets (C/1 208 / 134, G/2 and Am/2 334 / 180, Dm/4 247 / 181). The design's first table (all 22 rows: RH 13 [3-18]
6% [1.5-9] for C/1 ...) is superseded by the ruling.

| Piece | RH grip onsets | RH share of RH onsets | LH grip onsets | LH share of LH onsets |
|---|---|---|---|---|
| C/1 | 16 [Q1-Q3 11-21] | 8% [5-10] | 22 [14-30] | 17% [10-23] |
| G/2, Am/2 (one plan) | 15 [10-19] | 4.5% [3-6] | 37 [23-50] | 20.5% [13-28] |
| Dm/4 | 20 [14-26] | 8% [5.5-10.5] | 36 [22-48] | 20% [12-27] |

Scarlatti, lockstep: RH 9.9% of onsets pooled (per sonata median 6.6%, W1-07/W1-11); LH 16.8% (W1-08). *Restated for
R3:* no drawn row is near-chordless -- the floor of both tables is 0.05 per eligible onset (RH 0.051, LH 0.085 at the
lowest); the spread between plans stays wide (RH 0.05 to 0.81). *Restated for D1:* a sonata's rate does not make a
50-bar piece grip (the B7+B8 rehearsal's C/1 drew none); the walk is conditioned on an entry, so every plan grips in
both hands BY CONSTRUCTION, and a sparse row's piece reads as at least one passage (its count pulled slightly up from
the unconditioned figures above, which stand for the rows that enter unaided).

Grip tones added: RH dyads, LH ~1.2 tones per grip onset (triads ~20-30%): *restated for R3*, about 40-65 notes per
piece at the median (C/1 ~42, G/2 and Am/2 ~59, Dm/4 ~63), 11-15% of each piece's notes (G3c: 342, 514, 514, 428).
Realised = planned - traced "none", exactly (an accounting identity on the trace).

### 11.3 Where and what

- Every grip on the 8th grid, on a line note of an 8th or longer, in a body span; none in a six-16th bar, none in a
  cadence stamp; final arrivals one note per hand.
- RH grips on three-8th, quarter-plus-8th and held bars; passages per the drawn row (typically 1-4 bars); restated
  bars keep their slots ~3 in 4.
- RH intervals: thirds most, then sixths; octaves on roots in octave-class passages. C/1 and Dm/4 (8ths moving by
  step) give parallel thirds by step; G/2 and Am/2 (8ths moving by thirds and leaps) give dyads on broken-chord lines.
- LH shapes by G3c's bass bands (per piece 12-30% below 48, 26-37% at 48-54, 14-28% at 55-59, 12-26% at 60+): octaves
  low (~15-30% of LH grips), thirds and triads above 55 (~25-40% and ~15-30%), 5ths/6ths ~10-20%. Corpus 3/8: 3rd 32%,
  8ve 28%, 3+ 21%, 6th 7%, 5th 7%. LH thirds sit lower than Scarlatti's (his third bottoms 62 [58, 65]; G3c's basses
  median 52-55). *Restated for D2:* the targets are drawn from P(shape | band) itself, so where they are legal the
  struck mix follows the per-band table; the struck mix departs from it only by the targets S6.5 drops (a sixth or
  triad tone off the chord, an octave or a triad past the LH compass of 65) and the few that lose on W or U, each of
  which yields to the next best -- the commonest legal shape, usually the third. Predicted: triads (3+) among the LH
  grips, not 0; octaves on the low basses as before; class keeping between consecutive LH grips below the corpus's
  79-83% (independent targets).
- Both hands gripping one onset: 0-5 per piece (~2-4% of common eligible onsets; corpus 2.8%), not concentrated on
  downbeats.
- **"none" share** (the register room bounds it, `s_g3c_room.py`: a clean candidate exists at 96-97% of RH and 84-93%
  of LH body-eligible onsets before membership): RH <= 5%, LH <= 15% of planned onsets, pooled.

### 11.4 Faults that must NOT appear, and the hard stops

1. Any checker ERROR in the four (`range`, `unwarranted_chromatic`, `unresolved_struck_second`, `final_sonority`,
   `literal_repeat`, `span_boundary`).
2. Any NEW warning on the four, of any kind, against G3c's per-piece counts -- the search ranks every warning a grip
   could add before an unstruck grip, and "none" adds none. (`chord_not_stated` may only fall.)
3. In the built tree (`tools/research/grip_scan.py`, step B0a): a grip off the 8th grid, on a line note shorter than an
   8th, or in a cadence span; an RH grip at or above its line or an LH grip at or below its bass; a hand over 12 st or
   more than 3 notes; a key in both hands.
4. A G3c line row moved (11.1).
5. `check_piece_cli` on a G3d `.note` + `.lines` giving a fault the in-process check did not, or the reverse, for the
   kinds it computes.
6. "none" above twice the prediction pooled (RH > 10%, LH > 30% of planned): the register model is wrong.
   *Restated by ORCHESTRATOR RULING R-a (2026-10-09):* "none" here EXCLUDES the `key` refusals against the other
   hand's LINE -- a playability refusal G3c's line geometry forces, not a register-model error; a `key` refusal
   against the other hand's GRIP tone still counts (the joint search chose that grip). B9's four: RH 2 / 42 = 4.8%,
   LH 25 / 211 = 11.8% (unrestated: RH 6 / 42 = 14.3%, LH 29 / 211 = 13.7%).
7. A piece composing no grip (*restated for R3*: every drawn row is >= 0.05 in its hand, so this binds every piece;
   *restated for D1*: the plan holds at least one grip onset per hand by construction, so a piece striking none in a
   hand means every planned onset of that hand went "none").
8. A Q1 move outside S8.2's list; a new ERROR in any other genre.
9. A second recompose on this change, or any surprise (way_of_working).

### 11.5 Bob

*Superseded for B9 by the operator (2026-10-09): "no need for bob, i'll audition"* -- the four go to his ear once
error-clean and free of every S11.4 stop; the paragraph below stands as the record of what a read was to look for.
*Reinstated for the ship decision by ORCHESTRATOR RULING R-b (2026-10-09):* Bob read G/2 and Dm/4 in the dark --
**no BLOCKER on either**; his FLAWs are in the build log (*B9-close*).

Two pieces, one major and one minor, DIFFERENT seeds (never G/2 with Am/2): after the compose, the major and the minor
piece with the most grip onsets. He should hear RH thirds and sixths in passages, LH chords, plain cadences.
- **FLAWs expected:** LH chord passages climbing by thirds (G3c's arpeggiating bass: LH moves a third 43.8% vs 15.8%,
  repeats 0.1% vs 10.1%, W1-09) -- G3d.2's cause; dyads on leaping 8ths (G/2, Am/2); low LH thirds; a possible inner
  augmented second between consecutive grips in minor; one figure per piece (every read since G3).
- **A BLOCKER** would be a grip clashing with the other hand, an unplayable stretch or a wrong note; all three are
  hard in the search.
- Delivery to `d:\downloads\serenda\scarlatti_g3d\` once 0 errors and no BLOCKER. Composes run in parallel under one
  machine-lock job (`tools/compose.py` batch).

**E011:** the operator named the fault ("there are no chords"); the 2% bar does not apply.

---

## 12. Ordered build steps

Statement counts measured with `s_m008.py` (module/80, function/30; "Gf" = grandfathered, added before 2026-06-29).
Estimates after the change are marked ~. Each step is independently testable; tests are written with the step and run
at the gate (E009). Docs per S10's table.

| Step | What | Files and M008 (now -> after) | Tests | Proof |
|---|---|---|---|---|
| **B0a** census + proof set | the `G3D` Q1 set and `idiom` item key; BEFORE compose of `N2,X,SQ,DA,CS,T,K,C,V,G3D`; census of co-onset same-track groups per genre in the BEFORE `.note`s (sizes, one-hand spans > 12, raised members, octave pairs of differing pc) | `data/selection/q1_sets.yaml` (+set); `tools/q1_sets.py` 20 (`_OPTIONAL` literal); `tools/q1_compose.py` 68 -> 69 (`_item_job` 9 -> 10, `jobs_of` 17 -> 18); new `tools/research/grip_scan.py` (census + the S11.4 scan; reporting tool, M008 opt-out with its reason) | q1 item key | predicted: groups only in capriccio (support, chordal, arioso, stacks) and duetto (Device D, one-hand spans 15-16); none elsewhere; no octave split. Anything else is a surprise: stop |
| **B0b** mining (dark) | grip table | `tools/research/mine_keyboard_texture.py` 47 -> ~62 (`_staff_bars` 8 -> ~6, new `_staff` ~4, `_staff_onsets` ~10, `main` 17 -> ~21); new `analysis/keyboard_grips.py` ~55, `analysis/keyboard_grips_table.py` ~50, `common/grip_eligibility.py` ~12; new `data/mined/scarlatti_binary/grip_plan.yaml`; `keyboard_texture_table.py` (64) untouched | miner fixtures | `figure_plan.yaml` byte-identical after re-mine; the table reproduces c01/bE (RH 0.169, LH 0.229 medians; stay 78.0/78.8) and W1-07 c's role table; `scarlatti_genre.md` S2.8 written |
| **B1** representation | `Note.grip`; `_line_note`; `voice_members`; Note invariant; `tie_suspensions` assert | `common/domain_note.py` 30 -> 32 (`__post_init__` 5 -> 6); `theory/voice_line.py` 21 -> ~34 (`_chord_head` 4 -> `_line_note` ~8, `_line` 12, `voice_lines` 5 -> ~4, `_groups` ~5, `voice_members` ~6); `theory/harmony_realise.py` 47 -> 48 (`tie_suspensions` 18 -> 19) | line rule, `voice_members`, marker survival | Q1 identical |
| **B2** spelling channel | `spelled_lines`; `spell_and_emit(grips=)`; window mode; letters | `emission/emit.py` (Gf) 12 -> ~20 (`spell_and_emit` 11 -> ~9, `spelled_lines` ~8); new `emission/grip_emit.py` ~15, `theory/grip_spelling.py` ~25, `theory/chord_letters.py` ~25; `grid_harmony_spelling.py` 79/80 **untouched** | emission, window mode, letters | Q1 identical |
| **B3** round trip | `.lines` writer/decoder; CLI; publish; q1_diff | new `output/note_lines.py` ~30; `driver_outputs.py` 76 -> 77/80 (`_write_outputs` 18 -> 19) **tight**; `tools/check_piece_cli.py` (Gf) `load_note_csv` 6 -> 7; `publisher/publish.py` 58 (literal); `tools/q1_diff.py` (literal) | `.lines`, CLI parity | Q1 identical |
| **B4** shared writer + performance fixes | S7.2-S7.5, S7.6's probe | `ly_note_tokens.py` 36 -> 37 (`note_token` 16 -> 17); `ly_voice.py` 73 -> 74 (`_chord_members` 8 -> 9; `voice_music` 25); `stem_assign.py` 54 -> ~60 (`_solo` 3 -> 5, `_group_direction` 13 -> 15, `_opposed` 7 -> 8; `assign_stems` 26 untouched); new `output/chord_staff.py` ~12; `staff_layout.py` 50 -> 51 (`resolve_layout` 19 -> 20); `staff_assign.py` 74 (`_grand_staff` 29/30 **untouched**); `cross_staff.py` 21 -> 22 (`flag_cross_staff` 18 -> 19); new `output/score_spelling.py` ~18; `score_source.py` 47 (`build_score_source` 24 -> 23); `spelling.py` 30 -> 33; `driver_sidecar.py` 63 -> 66 (`build_humanise_sidecar` 6, `humanise_events_and_articulation_from_sidecar` 10 -> 12); new `humanisation/grip_perform.py` ~20; `exordium_played_length.py` 53 -> 55 (`_performed_note` 11 -> 12); `ornament_realise.py` 28 -> 30 (`realise_ornaments` 9 -> 11); `humanisation/chords.py` (docstring); `tools/research/probe_notes_moved.py` 51 -> 52 (`compare` 4 -> 5) | engraving, member spelling, performance, ornament, probe | Q1 `--performed`: `.note`/`.mid`/`.trace` identical everywhere; `.ly`/`.mxl`/`.pdf`/`.human.mid` move only in B0a's chord-carrying pieces, attributed |
| **B5** checker sonority + per-part reach | S4.3, S5.3, S5.4 | `piece_checker.py` (Gf) 38 -> 39 (`check_piece` 28 -> **29/30**); new `checker/piece_checker_sonority.py` ~25; `piece_checker_geometry.py` 10 -> 13; `piece_checker_chromatic.py` 58 -> ~66 (`_check_chromatic_warrant` 16 -> ~20, `_check_cross_relations` 22 -> ~25; `_ascent_slot` exported); `piece_checker_struck_second.py` 29 -> ~36 (`_pair_faults` 14 -> ~19); `piece_checker_crossing.py` 36 -> ~38 (`_persistent_relation_faults` 26 untouched); `piece_checker_exposed_seconds.py` 38 -> ~44 (`_check_exposed_pair` 19 -> ~21 + `_exposed_at` ~6); `piece_checker_hand_reach.py` 6 -> ~9; new `playability/playability_part_reach.py` ~30; `driver_pipeline.py` 78/80 (+0) **tight**; `driver_capability.py` 53 -> 54 (`part_instrument` 8 -> 9) | checker sonority, per-part reach, `monophonic` | Q1: chordless `.trace` identical; capriccio/duetto `.trace` new WARNING lines only, listed (the dark census); **a new ERROR = stop** |
| **B6** span 12 | the ruling | `data/instruments/harpsichord.yaml:33, 46` + header; `tools/research/census_nvoice_seats_test.py:162-164`; `sectional_chordal.bass_window` (7) untouched | span fixtures | Q1: capriccio body notes move via `bass_window` only; duetto per-part reach lines for 11-12 st spans (if any) vanish; nothing else |
| **B7** recipe key + plan (dark) | `grip` family key; plan, loader, draw, carrier, trace; `GRIP = {"none": ...}`; render wiring | `common/domain_surface.py` 11 -> 12; `surface/surface_recipe.py` 12 (call +1 kwarg); `tests/surface_fixtures.py:25-29`; `data/genres/scarlatti.yaml` `grip: none`; new `common/domain_grip_plan.py` ~25, `planner/grip_plan_load.py` ~55, `planner/grip_plan.py` ~55; `common/domain_figure_plan.py` 22 -> 24 (`__post_init__` 13 -> 14); `planner/figure_plan.py` 48 -> ~50 (`figure_plan_for_piece` 2 -> 4; `draw_figure_plan` 23 untouched); `composition_model/periodic.py` (Gf, 102) `build_spans` 17 -> 18; new `surface/surface_grip.py` (table, `no_grips`); `surface_render.py` 29 -> 31 (`render_surface` 20 -> 22) | loader, draw, recipe | Q1 identical **including scarlatti** (the `grip: none` proof) |
| **B8** the lockstep family (dark) | candidates, DP, contract, trace | new `surface/surface_grip_candidates.py` ~55, `surface/surface_grip_search.py` ~60 (DP functions <= 25); `surface/surface_grip.py` -> ~35 (`lockstep_grips`); `surface/surface_contract.py` 18 -> ~30 (`assert_grips` ~11) | candidates and search | Q1 identical (yaml still `none`) |
| **B9** audible | `scarlatti.yaml` `grip: lockstep`; `scarlatti_genre.md` G3d prediction committed to the doc first | yaml | the gate: all tests; lawcheck + `s_m008.py` re-run on every new and edited module (CLAUDE.md Testing); final Q1 incl. `B` | the four composes (S11), the scan, CLI parity on the four, Bob (S11.5), delivery, *As built*, the log; then ask to commit |
| **B10** G3d.2 (a separate change) | LH chords: triads by bass role, repeated LH chords, LH density (ruling R-c) | below | its own | its own prediction and compose |

**Tight spots:** `check_piece` 29/30, `driver_outputs` 77/80, `driver_pipeline` 78/80 (+0), `ly_voice` 74/80,
`_grand_staff` 29/30 and `_persistent_relation_faults` 26/30 untouched, `grid_harmony_spelling` 79/80 untouched,
`gait_bass._gait_bass_candidates` 25/30 (B10 only). Anything that would cross a cap goes into a new module.

### B10 -- G3d.2: repeated LH chords (outline; its own design pass, prediction and compose after G3d's Bob pass)

*Record:* the design pass is `design_g3d2.md`; its HOLD flag became RESTRIKE (`prefer_restrike`), which was never
built (C4/C5 superseded, see the G3d.2 block at the top). `gait_bass.py` is `src/gait/gait_bass.py`.

- **The fact:** LH chord to chord, the bottom note HOLDS 37.0% and the whole chord repeats 28.7% (W1-02 f); among
  three-chord bars, 36% repeat and 64% move (8.8% vs 15.4% of the 857 three-onset bars, W1-02:78). G3d's LH grips ride
  G3c's moving bass, so its chord passages hold ~0%.
- **The shape:** a per-bar HOLD flag on LH grip bars, drawn in the planner at the measured rate on its own salt
  (A005), read by `beat_bass` as a ranking preference on that bar's non-downbeat pulses (`GaitBassBeat.prefer_hold`;
  `gait_bass.py` 72/80, `_gait_bass_candidates` 25/30, `gait_span._bass_beats` 13, `surface_beat_bass.beat_bass` 20).
  Legality unchanged (the same `_gait_bass_line` search).
- **Named risks, to be analysed before code:** Bob's "one-pitch drum" (G1/G3, the reason `beat_bass` prefers motion);
  `literal_repeat` on a held I/V alternation (two pitches, not exempt: `piece_checker_repetition.py:3`) -- whether the
  bass search sees that ERROR must be checked first; line parallels and contract shifts the moved bass may bring.
  It moves the LH line, so it is a change of its own.

**Scope added by ORCHESTRATOR RULING R-c (2026-10-09): the LH's chords themselves.** G3d's LH strikes the measured
dyads but almost no triad, and its density can run far over the measured rate. Both move here, beside the repeated
chords above, because all three are the left hand's CHORD TEXTURE and Bob's one recurring grip-caused FLAW ties them.
- **Triads by bass role -- the wall D2 met** (build log B8b, B9). D2's targets follow P(shape | band) (corpus 3/8 LH:
  3rd 32%, 8ve 28%, 3+ 21%, 6th 7%, 5th 7%), and 32 of 211 B9 targets were triads (15%) -- but 31 of them were dropped
  by S6.5 and yielded to a third or an octave, and the four pieces struck **1 triad in 182 LH grips** (struck mix 8ve
  44%, 3rd 43%, 6th 9%, 5th 3%, 3+ 0.5%). The cause is structural: each close triad is legal on ONE bass role only
  (5/3 on the root, 6/3 on the third, 6/4 on the fifth: every tone a member, ruling R-c keeps that rule) and under the
  LH compass (top <= 65, so a 5/3 needs a bass <= 58, a 6/3 or 6/4 <= 56-57), while `shape_by_band` is conditioned on
  the band alone. Likewise 19 of 23 fifth and 11 of 17 sixth targets dropped. The target distribution must be
  conditioned on what the onset can take. Two candidate designs, to be predicted before code: (a) **mine the LH shape
  by bass ROLE** (and band) -- `shape_by_role_band` from the DCML labels, as `interval_by_role` is mined for the RH
  (`common.grip_classes.chord_role`, the one role reading since review R, reads any pitch's role in its chord) -- so a target is drawn from what
  Scarlatti strikes on that role; (b) **renormalise the drawn target over the onset's LEGAL shapes** -- the planner's
  u mapped at the surface through P(shape | band) restricted to the S6.5 survivors (still one u per onset, A005).
  (a) reproduces his practice where (b) only redistributes the band's mass; (a) needs a re-mine of a dark table and a
  loader change. Also: LH class keeping fell to 43-73% (corpus 79-83%) with independent targets -- a role-conditioned
  draw keyed to the previous grip may restore it.
- **LH density.** Dm/4's drawn LH row (stay 0.90, enter 0.06, over 57 chain bars) planned 101 LH grip onsets and
  struck 88 -- 48.6% of its LH onsets, against S11.2's 36 [22-48] -- one long passage; 12 onsets grip in both hands
  (S11.3: 0-5). Bob (R-b) heard it: Dm/4 bars 57-60, *"both hands strike two-note grips on every quaver"* ("chordal
  hammering"). The plan follows S6.4 exactly; a sonata's long-run stay (0.90) over a piece's short chain makes one
  passage cover most of the body. G3d.2 owes the piece-length reading of a row (a passage-length cap or a stay
  scaled to the piece's chain, measured from the corpus's passage lengths) and the both-hands rate (corpus 2.8% of
  common eligible onsets, design S6.8 "the streams are independent").
- **Order inside G3d.2:** density and triads first (they change only grip rows, so G3c's lines stay byte-identical
  and S11.1's proof still holds); the repeated chords last (they move the LH line).

---

## 13. What the goal requires that this design does not address, and the risks

### 13.1 Not addressed (CLAUDE.md, *Designing*)

The operator's goal is "spoof Scarlatti". G3d removes the gap he named; these remain:

1. **Non-lockstep writing in one hand:** a held tone under moving 16ths (R2, 25-35% of RH simultaneities, W2-01) --
   the next stage, not precluded (S1.4); the M2 layer, mostly where the LH staff is silent (W3, unverified).
2. **The ranked non-chord gaps** (W1-09): the LH arpeggiates triads (gap 1.00, the loudest tell; G3d touches only
   its chord passages' tones, G3d.2 their motion); no RH octave leaps (0.6% vs 6.5%) or long scales; the LH never
   rests and changes texture half as often (12.7% of his bars have a silent LH, where half his RH chords sound); a
   narrow compass (LH tops 64.5 vs 72); length (52-70 vs 114.5 bars); triplets, ties, syncopation; hand crossing; one
   figure per piece, a LH that never takes the figure.
3. **Chord kinds:** RH triads and 4-note chords (7-8%), in-hand 5ths beyond the role table, tritones, sevenths;
   acciaccature; grips at cadence arrivals and the final LH octave (the shared cadence stamp); both hands chording on
   downbeats; repeated LH chords (G3d.2).
4. **Spelling:** a LINE note on a lowered chord still letters sharp (the line's minting, G2's harmony); an inner
   augmented second between consecutive grips in minor.
5. **Pricing grip parallels/doublings** (S4.4) and a within-hand cross relation across slots (unmeasured).
6. **Mix balance** (Bob cannot measure it).
7. **The breath report's runner** counts grip tones as attacks (report-only).

### 13.2 Risks, biggest first

1. **A line-walking reader that ignores the marker** (A's dominant risk): any reader that walks a voice's notes
   without `voice_lines` reads a grip tone as the next melodic note. Audited: the checker, the engraver, the speller,
   the humaniser and the played-length pass are fixed here; `analysis/device/device_recover.py` and
   `mix/duo_trades_plan._seat_move` are off the scarlatti path (recorded in `src/analysis/device/_readme.md` and
   `src/mix/_readme.md`), and so are the two measuring tools `tools/texture_gate.py` and `tools/bach_ruler.py` (two-voice
   Bach rulers over a `.note`, recorded here: tools carry no `_readme`). *Corrected by review R (build log):* the
   SCORER was missing from this audit and read raw notes -- `evaluation_scorer_smoothness._melodic_intervals` walked a
   voice's grip tones as melodic steps, `_harmonic_quality` took whichever co-onset member it met first, and
   `tension_measure`'s register carrier averaged every note of the top voice. All three now read the LINE
   (`theory.voice_line.voice_lines`); the tension curve's density and dissonance carriers and `_key_correlation` read
   every sounding note on purpose (a chord is denser, sounds against the other part, and states its key). The move
   this made in the capriccio and duetto score lines is attributed in R's Q1.
2. **Legacy collateral** (steps B4-B6): the duetto's and capriccio's PDFs, performances and traces move; the checker's new
   readings may surface a latent ERROR there (Device D's double, a sequence stack). B0a's census and each step's Q1
   catch it before the audible step; a new ERROR stops the step for diagnosis, never a fix-on-the-fly. R1 asks him.
3. **G3c's register:** LH thirds sit ~7 st under Scarlatti's; octaves only on low basses; LH grips near the RH line are
   dropped rather than crossed. The "none" hard stop (11.4.6) catches a wrong register model.
4. **The density draw:** *restated for R3* -- no plan draws a near-chordless hand (the rows are the chord-using
   sonatas, RH from 0.051, LH from 0.085 per eligible onset); one plan may still draw a sparse right hand (RH Q1 0.143:
   ~10-14 grip onsets a piece) beside a dense one (up to 0.81).
5. **The arpeggiating LH under its own chords** will likely be Bob's first FLAW; G3d.2 is its cure, deliberately not
   in this compose.
6. **Musical surprises Bob may name that are Scarlatti's own:** grip-to-bass octaves, dyads on leaps, low thirds (R4).
7. **The window mode is new spelling law** (S3.2): a grip never sets a slot's mode. If a listener names a grip that
   "should" have been natural against a raised line, the answer is a cost term, not a return to suppression inside the
   call.
8. **Size:** ~16 new modules, ~35 edited; the tight spots are listed (S12).

---

## 14. As built (2026-10-09; the record is `build_log.md`, B0a-B9 and B9-close)

- **Built as designed** through steps B0a-B9, with orchestrator rulings D1/D2 (B8b), review R's 13 fixes, and the
  close's rulings R-a..R-f (top). `data/genres/scarlatti.yaml` (now `data/genres/essercizio.yaml`) says `grip: lockstep`; every other genre is
  byte-identical to before G3d except the duetto and capriccio moves R1 allowed (each attributed in its step's Q1).
- **The four (C/1, G/2, Am/2, Dm/4; seeds as G3c), against S11:** every G3c line row unchanged; 0 checker errors; the
  warning lists equal G3c's (12 / 15 / 20 / 13); `grip_scan` clean; CLI parity on `.note` + `.lines`. Grip onsets
  struck (planned): RH 6 (7) / 5 (6) / 6 (6) / 19 (23) against S11.2's 16 / 15 / 15 / 20 -- three pieces below their
  quartiles (sparse drawn rows), Dm/4 inside; LH 23 (26) / 33 (42) / 38 (42) / 88 (101) against 22 / 37 / 37 / 36 --
  three inside, Dm/4 2.4x the median (its row: stay 0.90 over 57 chain bars). RH intervals third 25, sixth 9, octave
  1, fifth 1; LH mix octave 44%, third 43%, sixth 9%, fifth 3%, triad 1 grip (S11.3's "triads appear" NOT met: the
  member wall, R-c, moved to G3d.2). "None" (S11.4 item 6 as restated by R-a): RH 4.8%, LH 11.8%.
- **Bob (R-b):** no BLOCKER on G/2 or Dm/4; one grip-caused FLAW recurs as a cause -- Dm/4's chordal hammering at
  bars 57-60, the LH density G3d.2 owns.
- **Known shortfalls, carried to G3d.2 (B10):** no LH triads; Dm/4's LH density and both-hands onsets; LH class
  keeping 43-73% (corpus 79-83%); repeated LH chords.

---

## Appendix A -- operator rulings genuinely needed (the span 12 is ruled)

- **R1 -- legacy moves and the span's reach.** G3d fixes the ONE same-voice chord path the duetto and the capriccio
  already use, and writes your 12 into `harpsichord.yaml`. That moves, in those genres only: their `.ly`/`.pdf`
  (member accidentals -- today's PDFs print wrong notes; stems; one staff per chord), their `.human.mid` (chord
  members played and released with their line), their `.trace` (warnings their members were hiding, incl. Device D's
  one-hand tenth as `hand_reach`), and the capriccio's chordal body (its bass window reads the harpsichord span). Their
  `.note`/`.mid` are otherwise unchanged; every move is attributed by its step's Q1. Also: `laws.md` L004 gains "read
  on the sounding envelope" (normative text). **Default: allow.** The alternative gates each fix on the grip marker
  (scarlatti only): two behaviours for one fact, and the latent defects then need findings.
- **R2 -- a finding for the legacy chord producers?** Device D puts a tenth (15-16 st) in one harpsichord hand, beyond
  your ruled 12; G3d reports it, and cannot fix it without changing the duetto's music. The capriccio's support
  `certify` and Device D's `_drop_parallels` veto a WARNING kind against the 2026-10-07 ruling (documented as designed
  in `toccata.md:255`). CLAUDE.md asks before filing: file one finding for the duetto/capriccio lanes, or leave them
  recorded in their genre docs?
- **R3 -- density per piece.** The plan draws each hand's habit from all 22 measured 3/8 sonatas, so a piece may have
  an almost chordless right hand (6 of 22 sonatas do). Faithful, but it could reproduce "there are no chords" on one
  audition piece. **Default: the full spread, the drawn rates reported per piece.** The alternative draws only from
  the chord-using sonatas.
- **R4 -- (conditional) Scarlatti precedent over Bob in this genre.** "Bach overrides Bob, if demonstrated" names
  Bach. Should `scarlatti.db` precedent override Bob in the scarlatti genre? Needed only if Bob grades one of
  Scarlatti's own habits a BLOCKER.

## Appendix B -- the critic's design questions (W1-14), answered

| # | Question | Answer |
|---|---|---|
| 1 | Representation | marked siblings, one field, no migration (S1) |
| 2 | Head/line; arioso; real bass | unmarked -> lowest, marked -> the one unmarked; RH top, LH bottom; arioso unchanged and why; real bass = lowest sounding (S1.3) |
| 3 | Naming | grip, grip tone, line note (S2) |
| 4 | Degree; bII; local_key | chord letters (stacked thirds), so bII spells flat; the line's minting key, asserted (S3.3) |
| 5 | Spelling in the same call; M008 | lines spelled by today's call; grips take its window mode; `grid_harmony_spelling` untouched; why not inside the call (S3.2) |
| 6 | Intra-hand cross relation | cannot arise within a slot (window mode); across slots unmeasured, not a fault kind (S4.5) |
| 7 | Checker scope | S4.2-S4.3; parallels/literal_repeat on lines; crossing/unison on the envelope; struck second across hands |
| 8 | Intra-hand dissonance | never produced; no ERROR kind without a ruling (S4.5) |
| 9 | Playability | `can_hold` hard, span 12 in the instrument, no shared key, per-part reach reported, keyboard_2 null kept, `monophonic` derived (S5) |
| 10 | Duration; hand attribution | lockstep only; miner hand-safe (S6.3) |
| 11 | Where planned | planner on salts 923/929, carried on `FigurePlan.grips`; the sixth family after `beat_bass` (S6) |
| 12 | Fallbacks | "none" a priced state of a complete DP, traced; warnings before unstruck (S6.6) |
| 13 | `.note` parity | `.lines` only when a line is not the lowest; parity test with a load-bearing twin (S4.6, S7.1) |
| 14 | Humanisation | lines humanised, members copy; struck not rolled; `.mid`/`.human.mid` parity (S7.4) |
| 15 | Mix | delivered; duck re-tuned only on his word |
| 16 | Ornament + chord | refused (Note invariant, `realise_ornaments` assert) (S7.5) |
| 17 | Final chord | not addressed (shared stamp) |
| 18 | Counts and trace | Notes counted as today; `L1 Grips`/`L2g` scarlatti only (S7.6) |
| 19 | Shared chord-path bugs | fixed once, moves listed (S7.2-S7.4, S8, R1) |
| 20 | E011 | not binding (named fault); `probe_notes_moved` counts additions |
| 21 | Doc drift | S10 |
