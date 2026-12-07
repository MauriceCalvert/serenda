# G3d design C -- grips: Scarlatti's hand chords, music first, minimum blast radius

*Record (2026-12-07):* one of three competing G3d proposals, the base of the built design `../design.md` (which
differs in places: e.g. grips spelled by window mode, not inside `spell_lines`; `prefer_hold` moved out). Its
citation keys point at session scratch that was not kept; the studies are kept beside this file: `wf1/NN` (or
`NN_agentK`) is `W1-NN_agentK.md` (K = NN - 1), `wf2/01` / `wf2/02` are `W2-01_release.md` / `W2-02_release_verify.md`,
`wf3/01` is `W3-01_layer_UNVERIFIED.md`; the `c0*.py` scratch scripts were not kept. The genre is `essercizio` since
2026-10-11.

Designer C, 2026-10-09. Read-only design. No file under `src/`, `tests/`, `data/`, `docs/` or `workflow/` was
edited. Four scratch measurements (all read-only on `scarlatti.db` or the G3c `.note` files) are in
`output/chords_study/design_scratch/`: `c01_lockstep_plan_facts.py`, `c02_g3c_eligible.py`, `c03_m008.py` and
`c04_passage_classes.py`. They measure only what the studies did not measure in the form the plan needs: lockstep
grips per ELIGIBLE onset, bar persistence and passage classes for lockstep grips, what G3c offers a grip plan, and
M008 headroom. Every other number is cited to its study (`wf1/NN`, `wf2/01`, `wf3/01`).

## 0. Verdict

**The goal is the operator's sentence: G3c "sounds nothing like scarlatti, there are no chords".** What makes the
four pieces sound like Scarlatti with chords:

- a RIGHT hand that, in passages of about three bars, adds a third or a sixth under its 8th-note line notes, moving
  in parallel;
- a LEFT hand that, in its own passages, strikes thirds, close triads or (low down) octaves on its 8ths;
- a left hand that, in its third and triad passages, RE-STRIKES the chord instead of arpeggiating it;
- cadences left exactly as thin as they are now.

**The representation is the one the engine already has: sibling Notes in one voice, same onset, same duration.** It
carries one new defaulted field, `Note.grip: bool = False`. The line of a co-onset group is **its lowest member that
is not a grip tone**. That rule is one function. It reads exactly as today wherever nothing is marked, so the duetto,
the capriccio and every chordless genre keep their line reading with no migration. The right hand's line is its TOP;
its grip tones are marked below it.

**Where the decisions live:**
- WHERE: in the PLANNER. A grip plan is drawn per piece from a newly mined table on two new salts, carried on the
  figure plan.
- WHICH PITCHES: in a sixth SURFACE FAMILY, `grip:`. It runs after both lines exist and before spelling, so
  `beat_bass` (which reads one RH pitch per onset) and `sequence_head` are untouched and the RH line stays
  byte-identical to G3c.

**Grip tones are spelled in the same `spell_lines` call as the lines, as their own short lines** (a parallel run, or a
singleton). They are never a line's neighbour. `grid_harmony_spelling.py` (79/80) is not edited.

**Checker:** five rules learn the sonority -- `range`, `unwarranted_chromatic`, `unresolved_struck_second`,
`voice_crossing`, `voice_unison`. The parallel kinds stay line-only, because D013 is defined between voices.

**Playability** is hard at the producer through `ActuatorReach.can_hold`, with R8's ruled span of 12 read from its one
home (`playability_body_reach.ruled_hand_span`). `harpsichord.yaml` is not edited; see operator question Q1.

**Honest ceiling.** G3d makes the pieces chordal in Scarlatti's places and proportions. It does not touch the gaps
`09_agent8` ranks above chords:
- the left hand still arpeggiates outside its chord passages;
- the right hand still has no octave leaps or long scales;
- the left hand never rests;
- the compass is narrow;
- the pieces are about 60% of a 3/8 sonata's length.

A listener will hear "G3c with Scarlatti's chords", not yet Scarlatti (S14).

---

## 1. What the four pieces must do -- the target texture (music first)

The corpus facts (3/8, the genre's metre). Only **lockstep** grips are built (the stage scope), so the numbers below
are lockstep wherever a lockstep version exists.

| Fact | Number | Source |
|---|---|---|
| RH lockstep chords, share of RH onsets | 9.9% pooled; per sonata median 6.6% [Q1 1.4, Q3 11.1] | wf1/07 (s71), wf1/11 |
| LH lockstep chords, share of LH onsets | 16.8% (1109/6604) | wf1/08 |
| Where (RH) | 92.8% on the 8th grid; rate 24.1% there vs 3.9% on off-8th 16ths; line note an 8th 65% | wf1/07, wf1/11 |
| Where (LH) | 95.7% on the 8th grid; six-16th bars carry 0 chords (1/1722, and that one is not a chord) | wf1/02, wf1/10 |
| **Per ELIGIBLE onset** (on the 8th grid, next onset >= an 8th later; RH only where the LH staff sounds; span <= 12) | RH 658/2684, per sonata median **0.169** [Q1 0.039, Q3 0.239; 0..0.81]; LH 1034/4033, median **0.229** [0.109, 0.361; 0..0.66] | c01 (new) |
| Sonatas nearly chordless | RH 6/22 under 5% (3 at 0); LH 4/22 under 5% (2 at 0) | c01 |
| RH and LH density per sonata | independent: correlation -0.06 | c01 |
| Bar persistence, lockstep | RH P(grip bar \| grip bar before) 0.672 vs 0.053 after none (base 0.139); LH 0.754 vs 0.081 (base 0.246) | c01; wf1/07 all chords 0.735 |
| Within a grip bar, eligible onsets gripped | RH downbeat 0.859, other 0.826; LH 0.909, 0.837 | c01 |
| Restated figure keeps its chord slots | 75.4% (all chords) | wf1/07, wf1/11 |
| Passage class (majority) | RH third 54%, sixth 24%, octave 6%, other 16%; LH third 38%, octave 32%, triad 18%, sixth 7% | c04 (new) |
| Grips following their passage's class | RH 82%, LH 77% | c04 |
| RH tone by the line note's role (gesture dyads) | R: 6th 60%, 8ve 25%. 3: 3rd 62.5%, 6th 21%. 5: 3rd 69%, 5th 14%. 7: 3rd 82%. Non-member: 3rd 59%, 6th 33% (parallel passing) | wf1/07 |
| RH parallel 3rd runs | top moves by step 83.9%, same direction 87.3% | wf1/07, wf1/11 |
| LH chord register (bottom pitch) | octave 43 [41, 46]; third 62 [58, 65]; triad 58 [52, 62]; sixth 56 [51, 58] | c04; wf1/02 |
| LH chord to chord | hold-hold (repeated chord) 28.7%, step-step 32.1%, third-third 11.1% | wf1/02 |
| LH bars of three chords | "C.C.C." 8.1% of bars in 15/22 sonatas; repeated-chord share of 3-chord bars 8.8%, moving 15.4% | wf1/02, wf1/10 |
| Oom-pah-pah in 3/8 | 0.3-0.4% of bars | wf1/02, wf1/10 |
| Both hands chording at the same bar | 3.4% of bars (independence predicts 2.9%) | c01 |
| Both hands chording at the same onset | 1.2% of onsets, x3.2 on downbeats, 33/66 sonatas never | wf1/08, wf1/13 |
| Cadence arrival | LH chord 12.4% vs 25.4% at downbeats; RH 14.4-19% (no reduction in the approach bar) | wf1/02, wf1/07 |
| Final arrival of each half | one note per hand 63.6% (3/8); LH chords there are octaves 25/30 | wf1/08, wf1/13 |
| Parallel perfects | line-to-line 0.4%; member-involved 4.5% cross-hand and 5.4% in-hand, 79-87% of them octave doublings moving as one | wf1/08, wf1/13 |
| One-hand span | struck RH <= 12 96.6%, LH 99.4% | wf1/08 |

What G3c offers (c02, the four baseline pieces):

| Piece | RH onsets / eligible | LH onsets / eligible | RH motion between eligible 8ths | LH bass at eligible onsets |
|---|---|---|---|---|
| C/1 | 208 / 79 | 134 / 86 | step 21, third 12, leap 3 | median 54; <=50: 35 |
| G/2 | 334 / 74 | 180 / 139 | third 14, leap 9, repeat 12, step 6 | median 54; <=50: 45 |
| Am/2 | 334 / 74 | 180 / 139 | third 16, leap 20, step 5 | median 55; <=50: 37 |
| Dm/4 | 247 / 101 | 181 / 134 | step 25, third 16, leap 7, repeat 3 | median 52; <=50: 59 |

G/2 and Am/2 share seed 2, so they share a figure plan (wf1/09, wf1/12) and will share a grip plan too. The four
pieces are three plans.

**Four musical consequences, before any code:**

1. **The RH has enough room for Scarlatti's density.** At his median eligible rate, 12-17 RH grips per piece is 4-7%
   of RH onsets. His lockstep median is 6.6%.
2. **C/1 and Dm/4 will make Scarlatti's parallel thirds** (their 8ths move by step). G/2 and Am/2 will make
   chords on a line that moves by thirds and leaps: broken-chord dyads. Scarlatti writes those too ("most chords
   stand where the line leaps", wf1/07 (a)), but not as runs.
3. **G3c's bass sits too high for octaves and too low for thirds**, measured against where Scarlatti puts each.
   - An octave above a bass of 54 reaches 66, beyond the LH compass (65), and lands within 2 semitones of the RH
     line at 28-51 of the eligible LH onsets (c02).
   - So octaves will be found only on basses <= 53, and LH thirds will sit about 7 semitones under Scarlatti's.
   - Sixths and triads fit our register.
4. **The bass must stop arpeggiating where the left hand chords.** With one chord per bar (the scarlatti grid has
   one whole-bar slot per figuration bar, wf1/04), struck chords on an arpeggiating bass are C/E, E/G, G/C. Of the
   motions this grid allows, Scarlatti's commonest is the re-struck chord (hold-hold 28.7% vs third-third 11.1%).

---

## 2. THE PLAN -- where grips go, how many, which tones (the bulk of this design)

### 2.1 Division of labour (A005)

| Decision | Who | When | Why there |
|---|---|---|---|
| The piece's density per hand, its class mix | `planner.grip_plan` (new) | Once per piece, beside the figure plan (`periodic.py:371`) | RNG lives in the planner (A005). The figure plan's cells -- which onsets are eligible -- are known there. |
| Which bars are grip bars (passages) | same | same | Passages are a property of the figure, not of harmony (wf1/07 (e): no phrase-position effect). No grid is needed. |
| Which eligible onsets in a grip bar | same | same | A measured within-bar fill. |
| The passage's class (third / sixth / octave; LH third / sixth / octave / triad) | same | same | Persistence per passage (c04: 77-82% of grips follow their passage's class). |
| The PITCH of each grip tone | `surface.surface_grip` (new GRIP family) | Render, after `beat_bass`, before `spell_and_emit` | Needs both lines, the slot (`slot_at`) and the frame's key. Deterministic. |
| The bass's re-strike in LH chord passages | `surface_beat_bass` reading the plan | Render, inside the existing bass search (a preference, not a legality) | The bass is one legal line over the span (`gait_bass._gait_bass_line`, full lookahead). |

**Pre-grid is enough.** The plan needs only the cells (for eligibility) and the roles (RESTATE copies the bar
before's grips). Cadence thinning needs no grid: **grips are only ever planned on figuration (body) spans**. The
cadence stamp sounds one soprano and one bass note per onset (`cadence_render_pipeline.py:302-306`, wf1/04), so cadence
arrivals and finals carry no grips by construction. The approach bar inside the body is not thinned, as measured
(wf1/07: approach 16.8% vs elsewhere 15.4%).

### 2.2 The mining (R10: study -> rules -> compose)

`tools/research/mine_keyboard_texture.py:_staff_bars` (line 35) reduces each staff onset to one pitch -- `max` (upper) or
`min` (lower) per `onset_tick`. Every chord tone and every release is thrown away. **Leave it as it is.** It is the
figure's reading, and the figure plan stays byte-identical. **Add a second reader of the same staves in the same tool.**
It returns full onset groups, `{onset_tick: {pitch: release_tick}}`, with zero-gate duplicates dropped (wf1/11,
wf1/13: the 215 unison artefacts). One staff selection serves both tables (A007). The tool then writes a second file,
`data/mined/scarlatti_binary/grip_plan.yaml`.

New modules:
- `src/analysis/keyboard_grips.py` -- per movement, per staff: the eligible onsets; the lockstep grips; their class;
  bar flags.
- `src/analysis/keyboard_grips_table.py` -- the per-metre fold.

`keyboard_texture_table.py` is not touched: `movement_figures` is at 29/30 (c03).

The definitions are exactly those of `c01` and `c04`:
- **eligible** = on the 8th grid and the staff's next onset at least an 8th later;
- **lockstep** = every distinct pitch of the group releases on one tick (wf2/01: 0-tick tolerance is exact);
- **hand-safe** = the RH counted only where the lower staff sounds at the onset (staff is not hand: wf1/11, wf2/01),
  and spans <= 12;
- **RH class** = dyad interval mod 12: third {3,4}, sixth {8,9}, octave {0}, else other;
- **LH class** = octave (exactly 12), third {3,4}, sixth {8,9}, triad (3+ pitches), else other.

Table shape, per metre (exact keys, validated by a new `planner/grip_plan_load.py`; the existing
`figure_plan_load.py`'s exact-key sets are untouched):

```yaml
metres:
  3/8:
    movements: 22
    eligible: {grid: 1/8, shortest: 1/8}
    upper:
      # one per movement, anonymous, sorted by rate: [rate per eligible onset, third, sixth, octave] shares
      profiles: [[0.0, 0.0, 0.0, 0.0], ..., [0.807, ...]]
      stay:   {n: 348, kept: 234}          # P(grip bar | grip bar before)
      fill:   {downbeat: {n: 213, gripped: 183}, other: {n: 575, gripped: 475}}
      copy:   {n: ..., copied: ...}        # restated figure keeps the bar before's grip slots
    lower:
      profiles: [[rate, octave, third, sixth, triad], ...]
      stay:   {n: 525, kept: 396}
      fill:   {downbeat: {n: 527, gripped: 479}, other: {n: 663, gripped: 555}}
```

**R10 holds.** The profiles are anonymous per-movement numbers with no K number, the same way `binary_plan.yaml`
stores its samples (`first_half`, `settle`, `regain`). Composing draws a number from the measured distribution. It
never reads a named sonata's notes.

**Class shares are renormalised over the built classes.**
- RH "other" (5ths, tritones, 3+ notes: 16% of passages, c04) and LH "other" (5% of passages) are not built (S14).
- The profile's RATE is kept, because density is what the ear hears.
- A profile whose built classes are all zero, and whose rate is above zero, is refused by the loader as a malformed
  table.

### 2.3 Per-piece density -- the profile draw

On the right hand's grip salt (`_GRIP_SALT = 923`) and the left's (`_LOWER_GRIP_SALT = 929`), new module-private
constants in `planner/grip_plan.py`:

1. `profile = rng.choice(table.upper.profiles)` (uniform over the 22 movements). The LH has its own stream and its
   own draw: they are independent, as measured (c01, correlation -0.06).
2. The target share of eligible bars that are grip bars is `pi = min(1, rate / fill_mean)`. `fill_mean` is the
   table's pooled within-bar fill (RH about 0.835, LH about 0.87).
3. The chain's stay probability is `p = max(stay_measured, 2 - 1/pi)` for `pi > 0`. This is the smallest stay that
   lets `pi` be stationary. It binds only for very dense profiles: RH rate 0.81 gives `pi` 0.97 and `p` 0.97, a
   piece that is chordal throughout, as K96 is.
   - It is derived, not tuned.
   - The entry probability is `a = pi (1 - p) / (1 - pi)`, so the mean passage lasts `1/(1-p)` bars: about 3 bars
     for the RH and 4 for the LH, matching wf1/09's 3.63 / 3.75.

**What this means for the audition.** A piece may draw a nearly chordless hand, as 6 of 22 sonatas' right hands and
4 of 22 left hands are. P(both hands under 5%) is about 5%. That is faithful, but it can fail his complaint on one of
the four pieces: **operator question Q2**.

### 2.4 Passages -- the bar chain and restatement

Walk the piece's bars in order, per hand. **Only bars with at least one eligible onset for that hand are in the
chain.** A bar with none -- an RH six-16th bar, an LH six-16th bar -- is skipped, and the state carries across it. The
measured persistence counted only bars where the hand plays.

- The first chain bar is a grip bar with probability `pi` (the stationary start).
- After that, the bar is a grip bar with probability `p` if the bar before was one, else `a`.
- **RH restatement** (wf1/07: a restated figure keeps its chord slots 75.4%): if the figure plan's role is RESTATE
  and the bar before was a grip bar, the bar copies the bar before's per-onset grips verbatim with the mined `copy`
  probability. A RESTATE bar repeats the bar before's cell (`domain_figure_plan.py:47`), so the copy is well
  defined. Otherwise the chain decides. This keeps a restated figure sounding like a restatement, with its thirds,
  and it is what makes `fill_line`'s literal-triple guard (`melody_fill.py`, the third-statement refusal) still read
  the right thing: the line decides literalness, and grips follow it.
- **LH** has no restate copy (its cells are drawn on their own stream, `figure_plan.py:59`). The chain alone decides.

### 2.5 Within a grip bar -- which onsets

Each ELIGIBLE onset of a grip bar is gripped with the mined fill probability: RH 0.859 on the downbeat, 0.826
elsewhere; LH 0.909 and 0.837. Ineligible onsets never carry a grip:
- off the 8th grid (the 16th between two 8ths);
- shorter than an 8th (every note of a six-16th bar).

That makes "never on running 16ths" a property of the plan's data, asserted again at the realiser.

| Cell | What a grip bar becomes |
|---|---|
| RH three 8ths | up to three dyads. Scarlatti's commonest chord bar is three 8th-note dyads, 19.3% of chord bars (wf1/07) |
| RH quarter + 8th | up to two |
| RH held bar | one held dyad |
| RH six 16ths | never |
| LH three 8ths | "C.C.C." |
| LH held bar | one held chord ("C....."), concentrated in K97 / K62 / K96 (wf1/10) |
| LH quarter + 8th | "C...C." |
| LH six 16ths | never |

### 2.6 The passage's class

At each passage's first bar, draw the class from the piece's profile shares (renormalised). It stays constant through
the passage.

| Hand | Classes |
|---|---|
| RH | third, sixth, octave. Pooled passage shares 54 / 24 / 6 (c04); the profile decides per piece, so an "octave sonata" (K96's habit, wf1/07 (f)) is a minority draw |
| LH | third, sixth, octave, triad. Pooled 38 / 7 / 32 / 18 |

The class is a PREFERENCE at the realiser, not an order. Scarlatti's own passages are 77-82% one class. The
realiser's member-first rule (S2.7) yields the rest: a third-led run over a line on the chord's root becomes a sixth,
as he writes it.

### 2.7 Realisation -- the pitches (deterministic, `surface/surface_grip.py`)

**Inputs at the grip step (all already in `render_surface`, `surface_render.py:83-98`):**
- `lead` -- RH RawNotes (onset, dur, natural midi, degree);
- `lower` -- the LH bass RawNotes;
- `frame.melody_frame.local_keys[i]` -- the key the lines were minted in;
- `slot_at(grid, onset)` -- chord_pcs, raised_natural_pcs;
- `spec.figure_plan.grips` -- the plan;
- `scoring` -- each hand's compass via `realizer/line_steps.hand_range` (`line_steps.py:24`) and `max_simultaneous`.

A line note's diatonic POSITION is recovered from its natural midi in the frame key, with
`theory/harmony_scale.diatonic_pos_of_midi` (`harmony_scale.py:42`). A candidate grip is a position. Its natural midi
is `key_pos_midi(key)(pos)`. Its SOUNDING pc is that natural, raised by one if the slot declares the raise
(`raised_natural_pcs`). "Member" means the sounding pc is in `slot.chord_pcs`.

**Right hand: grips BELOW the line, by the line note's role.** Candidate order per class (deduplicated):

| Passage class | Ranked candidates (position offsets below the line note p) |
|---|---|
| third | p-2 if member; p-5 if member; p-2 (passing parallel 3rd); p-5 |
| sixth | p-5 if member; p-2 if member; p-5; p-2 |
| octave | p-7; p-2 if member; p-5 if member |

The order reproduces wf1/07's role table without drawing it per note.

| Line note | third-led | sixth-led | Scarlatti (wf1/07) |
|---|---|---|---|
| on the root (C over C major) | 3rd below is A, not a member, so the 6th E | 6th E | 6th 60%, 8ve 25% |
| on the 3rd (E) | C | G | 3rd 62.5%, 6th 21% |
| on the 5th (G) | E | B is not a member, so the 3rd E | 3rd 69% |
| on the 7th (F of G7) | D | -- | 3rd 82% |
| passing (non-member) | parallel 3rd | parallel 6th | the 10-15% of passing dyads; neither note a member |

RH dyads only. RH 3-note chords (7% of RH lockstep chords, c01) are not built.

**Left hand: grips ABOVE the bass, members only** (wf1/02: added tones are members 90%). The octave is always a
member.

| Passage class | Ranked candidates (offsets above the bass position q) |
|---|---|
| octave | q+7; q+2 if member; q+5 if member |
| third | q+2 if member; q+5 if member; q+4 if member |
| sixth | q+5 if member; q+2 if member |
| triad (close, span <= 12) | (q+2, q+4) both members (5/3); (q+2, q+5) both members (6/3); q+2; q+5 |

The LH compass (29-65, `harpsichord.yaml:36`) refuses an octave on a bass above 53. So octaves land only on low
basses, where Scarlatti puts them (bottom 43 [41, 46], c04).

**The left hand as a bass line with struck chords.** In a bar whose LH grips are of class third, sixth or triad,
`beat_bass` ranks a RE-STRIKE of the previous pulse's pitch first on every non-downbeat pulse. This is a new
`GaitBassBeat.prefer_hold` (S6.6). The downbeat keeps the root preference. The bar becomes root-position chords struck
on the beat, which is the repeated chord, Scarlatti's commonest chord-to-chord motion on a one-chord bar. Legality is
unchanged: the same `_gait_bass_line` forward search with full lookahead re-ranks only.

- **Octave passages keep G3c's moving bass.** Scarlatti's octave lines move by third 37%, leap 26%, step 22% (wf1/02
  (d)), which is close to what `prefer_motion` already does.
- **literal_repeat is not provoked.** A bass on one pitch is exempt: "a single held pitch / pedal is exempt",
  `piece_checker_repetition.py:3-4`.

**Both hands at once.** The chains are independent, so co-onset grips arise at about the measured rate (S12). Where
both hands grip the same onset, the search treats the onset jointly (S2.8). No rule is added for downbeats.

**Cadences.** There are no grips in cadence spans (by plan: only figuration spans carry grip plans). The final arrival
stays one note per hand, as 62-64% of Scarlatti's halves end. **Not built:** the optional LH octave at the final
(25/30 of his final LH chords). It needs the shared cadence stamp (`driver_pipeline.cadence_notes`, every genre).

### 2.8 The search -- hard, cost, complete, traced

Per span, the grip search walks the span's planned grip onsets in time order (both hands, on the union timeline). It
is a dynamic programme whose state is the grip pitches chosen at the previous planned onset of each hand. That state
is needed because `unresolved_struck_second`'s "steps on" reads the hand's NEXT attack. The candidate sets are tiny
(at most 4 per hand, joint at most 16), so the DP is exhaustive. **It is complete, not greedy** (the 2026-10-08
ruling).

**HARD (vetoes) -- only ERROR kinds and playability (CLAUDE.md, Out of the rut):**

1. **The hand can hold it.** `ActuatorReach(lo, hi, "span", max_simultaneous, span=ruled_hand_span(), ...).can_hold`
   (`playability_reach_model.py:33`) over line plus grips. It checks count <= 3, the hand's compass and span <= 12.
   The span is read from its one home (`playability_body_reach.py:40`).
2. **No key is struck by both hands** at the instant, held notes of the other hand included. This is playability, and
   `fault_cost.py:12-14` rules it hard whatever the checker's tier.
3. **No `unresolved_struck_second` across hands.** The checker's own predicate is called on the local window,
   `is_hard_kind("unresolved_struck_second") == True` (`fault_cost.py:36`).
4. **By construction, asserted, never searched:**
   - an RH grip lies below its line note, an LH grip above its bass;
   - no grip equals its line note's pitch;
   - a grip's pitch is a natural or a slot-declared raise, so `unwarranted_chromatic` cannot arise;
   - the onset is eligible.

**COST** -- read through the checker's own severity: every WARNING kind the checker reads on grips (S6). In practice
that is `voice_crossing` on the hand envelope. `voice_unison` is subsumed by hard rule 2.

**Ordering.** Lexicographic: first the number of warning faults, then the sum of candidate ranks. There are no weights
and no knobs: the rank is the measured order of S2.7.

**A grip planned where every candidate is hard-illegal is not realised.** The reason is traced:
`L2g grips bars a-b: RH planned P, realised R, unrealised U (reason by kind)`.

**Is this a fallback?** No substitute construction is put in its place. The plan's intent met a hard rule at a
granularity the plan cannot see (pitches), and the single note is the only legal result. The prediction makes a high
unrealised share a hard stop (S12): over 10% of planned grips in any piece means the design is wrong, not the seed.

### 2.9 A worked bar (C/1-like, C major, one C-major slot)

- **RH, third-led passage, three 8ths E5 F5 G5:**
  - E5 is the 3rd of the chord: C5 below (member).
  - F5 is not a member: a passing parallel 3rd, D5.
  - G5 is the 5th: E5 below.
  - Result: E/C, F/D, G/E -- parallel thirds by step. This is wf1/07's commonest chord bar.
- **LH, triad passage, three 8ths with `prefer_hold`:** the bass is C3, C3, C3, each with E3 and G3 (close 5/3, span
  7). That is "C.C.C." struck.
  - Without `prefer_hold` the bass would be C3, E3, G3 (G3c), and the triads would run up the chord.
- **LH, octave passage, three 8ths C3 E3 G3 (moving bass):**
  - C3/C4 (60 <= 65).
  - E3/E4 (64).
  - G3 + 12 = 67 is above the compass, so the next candidate: B3 above G3 is not a member, so the 6th above, E4.
  - The octave line opens in octaves and closes on a sixth.

### 2.10 Data shapes

`src/common/domain_grip_plan.py` (new):

```python
GRIP_NONE: str = ""
UPPER_GRIP_CLASSES: frozenset[str] = frozenset({"third", "sixth", "octave"})
LOWER_GRIP_CLASSES: frozenset[str] = frozenset({"third", "sixth", "octave", "triad"})
HOLD_CLASSES: frozenset[str] = frozenset({"third", "sixth", "triad"})   # LH classes whose bass re-strikes

@dataclass(frozen=True)
class GripPlan:
    """Per piece-bar, per onset of the bar's planned cell: the grip class that onset carries (GRIP_NONE: none)."""
    upper: tuple[tuple[str, ...], ...]     # aligned to FigurePlan.cells
    lower: tuple[tuple[str, ...], ...]     # aligned to FigurePlan.lower_cells
    upper_rate: float                       # the drawn profile rates (traced, D003)
    lower_rate: float
```

**Carrier.**
- `FigurePlan` (`domain_figure_plan.py:22`) gains `grips: GripPlan | None = None`.
- Its `__post_init__` asserts alignment and eligibility when `grips` is present. It is at 13 statements; this adds 4.
- `figure_plan_for_piece(..., grips: bool)` (`figure_plan.py:97`) draws the grip plan with
  `replace(plan, grips=draw_grip_plan(...))` when asked. `draw_figure_plan` (23/30) is not touched.
- `periodic.py:371` passes `grips=brief.surface.grip != GRIP_FAMILY_NONE`: one keyword in an existing call, 0 new
  statements.
- A genre with no surface or `grip: none` draws nothing, and its figure plan is bit-identical.

**Traced at plan time (D003)**, once per piece:
`L1 Grips: RH profile rate 0.17 (third 0.6 / sixth 0.3 / octave 0.1), passages 7 over 19 bars; LH ...`

---

## 3. Representation and the head / line convention (L017)

**ONE representation (unchanged): a hand chord is sibling `Note`s in ONE voice, same onset, same duration.** It is
already live:
- Device D, `episode/pseudo_third.py:181`;
- the capriccio's struck support, `realizer/realize_support.py` and `sectional.py:133`;
- the arioso's struck octaves, `realizer/realize_chordal.py:31-33`.

It already flows through:
- `voice_line`;
- `chord_group`;
- `snap_chord_onsets`;
- the `.note` writer (rows);
- the `.mid` writer (note pairs).

It meets his rule: one voice, one gesture.

- **REFUSED here: a `Note.chord` field.** It would be a second representation of the same fact beside three live
  producers (L017, wf1/01 risk 1). Every writer and reader would have to learn it or silently drop it, which is
  exactly the hidden-from-Bob failure he refused (wf1/05).
- **REFUSED (never re-proposed): sub-voices.**

**The one addition: `Note.grip: bool = False`** (`domain_note.py:21`). It means: "this Note sounds with its voice's
line note at this onset and is released with it; it is never the line."

**The line rule -- one function, one authority.** `theory/voice_line.py:_chord_head` (line 23) becomes `_line_note`:
the group's **lowest member whose `grip` is False**. It asserts at least one such member and, as today, equal
durations (D008, lines 29-34).
- Where nothing is marked, this IS today's rule (lowest). So:
  - Device D, the struck support and the struck octaves read exactly as today, with **no migration**;
  - every chordless genre is identical.
- `arioso_struck` (`realize_chordal.py:31-33`), where the added octave-BELOW is the head today, keeps that head: it is
  the lowest unmarked member.
  - Under this design's convention (a foundation line is its bottom with tones above), the lowest sounding note being
    the bass line is the consistent reading, and nothing moves.
  - Marking its planned bass instead would raise the checker's line an octave and change literal-second and crossing
    geometry in the capriccio: not in scope.

**The sonority -- a second reading from the same grouping.** `voice_line.voice_members(*, notes)` (new) maps
`(voice, onset_ticks)` to the group's NON-line members, tuple-ordered by pitch. It is built in the same pass as the
lines, so the two readings can never disagree (#0378). It is **physical**: every non-line member, marked or not. The
checker's sonority readers (S6) and the performance (S8) read it, so a struck support member and a scarlatti grip are
judged and played alike: one fact, one behaviour.

**Convention per hand (asserted by the grip family, not by Note):**
- right hand (a `line` part): line on TOP, grip tones strictly below;
- left hand (the `foundation` part, `keyboard_2.yaml`): bass at the BOTTOM, grip tones strictly above.

Device D's double may sit on either side of its line, so the Note-level rule takes no direction. **The "real bass"**
for `unrooted_arrival` and `final_sonority` is the lowest sounding pitch, which those rules already read from all
notes (`piece_checker_final.py:56`). LH grips lie above the bass, so the bass is the lowest; RH grips lie above the LH.

**Not precluded -- the next stage.**
- A grip with its own release (R2, wf2/01) is the same sibling Note with `grip=True` and a longer duration. The
  equal-duration assert relaxes for grip members only: a grip's onset is a line onset, and its release falls at or
  before the next gesture.
- The M2 layer (own rhythm, wf3/01) is a different role. It would widen the bool to a role enum, a one-field change.

**What S3 does not address:**
- in-hand two-voice writing (RH 36% of simultaneities; wf2/01, wf1/07);
- an RH grip ABOVE its line (wf2/02 notes 47-58% of R2 holds sit above);
- the engraving head, which stays "lowest" in `chord_group.py:32` (an engraving anchor, not the line; S8.3).

---

## 4. Naming (vocabulary.md wins)

"Chord tone" is a slot-chord member (`assert_accompaniment_chord_tones`, `_nearest_chord_tone`, `chord_tone_degrees`).
"Chord member" and "opening member" are a spun window's diatonic offset (`vocabulary.md:264`). Both are taken.

**New terms**, added to `vocabulary.md` §5 under *Part*:
- **Grip** -- one part's lockstep simultaneity: a line note together with the pitches struck and released with it by
  the same actuator. One gesture of one part, never a voice. The operator's words go with it: *"a chord is one
  harmonic gesture, not N voices"*.
- **Grip tone** -- each added pitch of a grip. `Note.grip` marks it.
- **Line note** -- the grip's member that is the part's line: its lowest unmarked member.

"Grip" (Griff, the keyboard hand's chord shape) is unused in `src/`, `tools/`, `data/` and `docs/Tier1_Normative/`;
the one hit is a bowing comment in `data/humanisation/mix/cello.yaml:17`. The surface family is `grip:`, and the
`.note` sidecar is `<stem>.lines` (S8.1).

---

## 5. Degree and spelling

**Minting.**
- A grip tone's natural midi and its POSITION degree come from its diatonic position in `frame.local_keys[i]`, the
  same key and the same rule its line note was minted by (`surface_beat_bass.py:62` writes `(p % 7) + 1` for the
  bass).
- It is spelled (raised or not) by the same raise engine as the lines. Its final DEGREE is minted **at emission,
  after spelling**, by one rule in a new `theory/chord_letters.py`:
  - **a member of the slot chord** takes the letter that stacks the chord in thirds over its root (each member within
    one semitone of its letter's natural; on a tie, the sharp side, the engine's internal reading);
  - **a non-member** (a passing parallel grip) keeps its position degree.

This is the S4.1-1 convention -- "a chromatic note carries its TARGET's degree" (`output/spelling.py:21-27`) -- applied
where a chord defines the target.

| Case (A minor unless stated) | Engine | Spelled |
|---|---|---|
| bII = B♭-D-F | sharp-only: B♭ is "raised A" (`alterations_from_chord`, `grid_harmony.py:74`), so the grip's sounding pitch is 70 | stacking D-F gives the root the letter B, degree 2. `spell_voice` folds 70 against B to -1: **B♭**. Not A♯, which is what `degree_in_key` (`realize_degree.py:17`) or `chord_tone_degrees` (`arioso_voicing.py:26`) would give |
| V/V in C = D-F♯-A | F♯ is raised F | **F♯**, degree 4 |
| V of A minor = E-G♯-B | -- | **G♯**, degree 7 |
| vii°7 = G♯-B-D-F | -- | **G♯** |

- **An octave grip copies its line note's spelled pitch +/- 12 and its degree.** It is never spelled separately, so a
  raised leading tone in octaves is raised in both. This answers wf1/14's arioso-octave worry for grips.
- **Every grip shares its line note's `local_key`.** `render_surface` stamps `spec.from_key` on every note
  (`surface_render.py:115`). Grip degrees are minted in `frame.local_keys[i]` exactly as the line's are, so grips and
  lines are wrong or right together.
  - A construction contract asserts `frame.local_keys[i] == spec.from_key` wherever a grip is minted (wf1/04 risk 7).
  - It can fire only where the line itself would already engrave against the wrong key.

**Spelling: same call, never a neighbour, no edit to `grid_harmony_spelling.py` (79/80, the wall in wf1/14).**
`emission/emit.py:spell_and_emit` (line 29, 11 statements) gains `grips: RawVoices | None = None`. With `None` the
code path is today's, byte for byte. With grips it delegates to a new `emission/grip_emit.py`:

1. **The lines list given to `spell_lines`** (`grid_harmony_spelling.py:264`) is today's per-voice lines, unchanged,
   followed by the grip RUNS as extra lines:
   - a run is a maximal sequence of a voice's non-octave grip tones of the same rank (lowest grip, next grip) on
     consecutive line onsets of that voice;
   - an isolated grip is a one-note run.
2. **A parallel run gets the melodic-minor treatment of a line** (pass 1's descent clause, pass 2's ascending
   submediant, the augmented-second revert, lines 88-113, 152-261), because a parallel third under a line is itself a
   line (wf1/11: 98% same direction).
   - Example: an inner F -> G♯ -> A under A -> B -> C in A minor becomes F♯ -> G♯ -> A, as a line would.
3. **A grip is never a neighbour of its hand's line notes.** The wf1/04 bug cannot occur: a G♯ grip under B, followed
   by the line's F, is no longer read as an augmented second and reverted.
4. **Cross-voice suppression (`_sounds_natural`, `grid_harmony_spelling.py:334`) sees every grip run and every line**,
   because they are in the same call. No false relation is minted inside a slot between a hand's grip and any line --
   its own included, since the run is a separate line index.
   - Device D's separate call (`pseudo_third.py:178`) is the hole this closes for grips. It is not copied.
5. **Notes are minted** with `grip=True`, each with the S5 degree. The return is sorted by `(onset, voice)` as today.
   `.note` rows are re-sorted `(onset, -pitch)` by the writer anyway.

**What S5 does not address:**
- The LINE's own flat-side spelling. A bII root in the line still engraves sharp-side (the sharp-only #0360 encoding,
  engine-wide).
- **Legacy producers keep their own spelling paths.**
  - The struck support's members go through `spell_and_emit` as line neighbours. The defect is latent: support
    members are never raised naturals (`support_plan.chord_members`).
  - `realize_chordal`'s octave doubling of a raised bass may be spelled differently from its partner (wf1/14). There
    is no repro.
  - Routing them through the grip channel is the cure. It may move capriccio pitches: operator question Q3.

---

## 6. Checker -- lines vs sonority

`check_piece` (`piece_checker.py:105`, `check_piece` 28/30 statements, grandfathered module) builds
`members = voice_members(notes=notes)` once: +1 statement, 29/30. It passes `members=members` as a keyword into four
existing calls (0 new statements). `unresolved_struck_second` already receives `notes` and builds its own.

| Kind (tier) | Reads | Change | Legacy effect (predicted) |
|---|---|---|---|
| `range` (ERROR) | line + grips | `_check_ranges` (`piece_checker_geometry.py:21`, 10 statements) iterates members too, against `range_of(voice)` | none: Device D and the support certify compass at source (wf1/01) |
| `unwarranted_chromatic` (ERROR) | line + grips | `_check_chromatic_warrant` (`piece_checker_chromatic.py:102`, 16 statements): members checked with the HARMONIC warrant only, `pitch_is_licit` (`grid_harmony_warrant.py:93`). A grip has no stepwise neighbour of its own, so the figural warrant does not apply | none: support members are never raised; Device D raises only declared pcs |
| `unresolved_struck_second` (ERROR) | sonority, cross-voice | `_pair_faults` (`piece_checker_struck_second.py:45`, 14 statements) pairs every member of va with every member of vb struck on the same onset. A member "steps on" when its voice's next contiguous attack holds any pitch (line or grip) within a step, the chord moving as voices | none expected. A new ERROR on a duetto or capriccio is a hidden fault surfacing, and is a SURPRISE: hard stop |
| `final_sonority` (ERROR) | all notes | none: it already reads every pitch (`piece_checker_final.py:56`). Grips never reach a final | none |
| `literal_repeat` (ERROR) | line only (`by_voice`, `piece_checker.py:200-201`) | **none, deliberately**. A literal line loop is caught whatever its grips. A re-struck chord over a held bass is a one-pitch line, exempt as a pedal is (`piece_checker_repetition.py:3-4`). Folding grips into the cell would only make the gate more lenient (wf1/01) | none |
| `voice_crossing` (WARNING, cost) | hand ENVELOPE | `voice_crossing_faults` relation (`piece_checker_crossing.py:138`): `min(sonority(na)) < max(sonority(nb))` | possible new warnings only where a legacy member genuinely crosses another part. Allowed and listed (S9) |
| `voice_unison` (WARNING; shared key is hard at the generator) | sonorities share a pitch | relation (`piece_checker_crossing.py:170`): `set(sonority(na)) & set(sonority(nb))`. The docstring's "a chord is never a unison" still holds within one voice | as above |
| `parallel_perfect` (D013), `beat_octaves` (W4), `metric_parallels` (WARNINGS) | **lines only, unchanged** | none | none |
| `unprepared_dissonance`, `masked_resolution`, `exposed_second_over_sustain` (cadence-scoped) | lines, unchanged | none needed. Grips exist only in body spans, outside every cadence window (`piece_checker_spans.py:93-110`), where the first two are dropped and the third is a warning | none |
| `chord_not_stated`, `unrooted_arrival`, `cross_relation`, `exposed_second`, `monotone_pitch_field` (WARNINGS) | lines, unchanged | **not taught at G3d** (S14). Each can only OVER-report with grips unseen, never hide a fault: a grip states its slot's chord or passes in parallel | none |
| `hand_reach` (WARNING) | body-scoped (`reach_bodies` skips `keyboard_2`, `hand_span: null`) | not taught (S7) | none |

**Why the parallel kinds stay line-only.** D013 is defined between voices (wf1/01). Scarlatti's member-involved
parallels are 79-87% octave doublings moving as one gesture (wf1/13), which is his rule.

**How a grip's parallel or doubling is priced: it is not, at G3d, and that is a decision.**
- Under Out of the rut, a generator prices only what the checker reports (`fault_cost.py:1-3`, L017), and the checker
  defines parallels between parts.
- The grip choice instead follows Scarlatti's measured role order (S2.7), which carries his doubling rate. Every grip
  parallel the pieces will have is one his own tone choices make.
- If Bob names grip-made parallels as a cause recurring across seeds, the cure is a new WARNING kind (for example
  `grip_parallel`, cross-hand only, excluding a grip's octave of its own line). Registering it in
  `PIECE_FAULT_KINDS` / `PIECE_WARNING_KINDS` (the partition assert) makes `fault_cost.cost` price it, with no
  per-module list.

**Intra-hand dissonance and intra-hand cross relation.**
- Grips never make one: the candidates are 3rds, 6ths, octaves and close triads, with no 2nds, 7ths or tritones.
- A grip and its own line in one slot cannot sound G♯ against G: the same `spell_lines` call suppresses it (S5, item
  4).
- Scarlatti's acciaccature (6% of LH chords) and in-hand sevenths are not built. No ERROR kind is added for them.

**`.note` re-read parity.**
- `tools/check_piece_cli.load_note_csv` (line 33, grandfathered module, 6 statements) applies the `.lines` convention
  (S8.1): +2 statements.
- Re-read Notes therefore carry the same line and the same members as in memory. Re-read grips are marked by
  convention; in-memory legacy members are unmarked, and both give the same lowest-unmarked line and the same
  physical sonority.
- `check_piece` reads degree nowhere, and the CLI fills it with 1.
- **Parity means the grip reading introduces no divergence.** The CLI already differs from the compose gate for
  reasons that are not grips: no spans, no grid, default pairs.
- **Test:** a composed grip fixture's in-memory faults equal its re-read faults, for every kind the CLI can compute.
- `tools/research/repetition_cli` reads rows chords intact (`repetition.py:101-131`) and stays as documented. It is a stricter
  pre-audition aid: an LH dyad drumming for 3 or more bars reads there as an oscillation that compose spares
  (`_one_cell_drones`). This is stated in the runbook, not changed.

---

## 7. Playability

| Aspect | Design |
|---|---|
| **Per-hand reach (span 12, his 2026-10-09 ruling)** | Hard at the producer: `ActuatorReach.can_hold` on line + grips. The span is read from `playability_body_reach.ruled_hand_span()` (line 40), R8's ruled 12, which already has one home (`keyboard_3.yaml:20`). This is R8's mechanism exactly: the caller states the ruled span (`harpsichord.yaml:4-11`, "the 10 here is not changed"). **`harpsichord.yaml` stays 10.** |
| Why not raise `harpsichord.yaml:33,46` to 12 | `sectional_chordal.py:69-71` reads the hand span to set the capriccio chordal body's bass window (`ceiling=compass[1] - hand.span, reach=hand.span`), so raising it moves the capriccio. **Q1** asks which he meant |
| Max simultaneous | 3 per hand (`harpsichord.yaml:30,43`), through `can_hold`. RH grips are dyads; LH at most a triad |
| Gap between hands | Crossing on the envelope is a COST (S6). Shared key is HARD. A minimum gap is not ruled (Scarlatti's LH chord top is 9 [6, 13.8] below the RH's lowest note, wf1/02), so no rule is added |
| `keyboard_2.yaml:15 hand_span: null` | **Kept.** Its meaning is "several parts per hand"; formation rules allow `hand_span` only for 3+ parts (wf1/01). The checker's `hand_reach` stays body-scoped, so keyboard_2 grips are producer-certified only. The S12 prediction asserts span and count on the built tree instead. A per-part checker reading is listed under S14 |
| `Instrument.monophonic=True` hard-coded (`driver_capability.py:113`) | Derived: `monophonic = max_simultaneous == 1` from the same actuator block (`_capability_fields`). It has no reader in `src/` (grep), so nothing moves. `playability.md` §7 (line 395, "Declared but inert") is updated |

---

## 8. Writers, performance, engraving, counts

### 8.1 `.note` and `<stem>.lines`

**`.note`: grips are extra rows** with the same offset, track and duration. This is the existing form: Device D and
the capriccio's chords are written this way (`exordium_buildmid._write_note`). No column is added, so no other genre's
`.note` moves (wf1/06 risk 1).

**The line, when it is not the lowest row, is named in a sidecar `<stem>.lines`:** CSV `offset,track,midi`, one row
per co-onset same-track group whose line note is not its lowest member.
- It is written only when that list is non-empty, which today means only scarlatti RH grips.
- So no other genre gains a file. `q1_diff` counts a one-sided file as moved (`q1_diff.py:71-73`), which is why this
  matters.
- **The re-read convention lives in one function** (`output/note_lines.py`, new): in each co-onset same-track group,
  the line is the row named in `.lines`, else the lowest; every other row is marked `grip=True`.
- Readers: `check_piece_cli`, and later any re-reader that reaches `voice_lines`.
- The writer is called from `driver_outputs._write_outputs` with +1 statement (module 76 -> 77/80).

`corpus/samples/README.md`, `bob.md` (line 32, "A part is a track") and runbook §5 each gain one sentence: rows sharing
a track and an offset are one hand's grip; the right hand's line is its top row, the left hand's its bottom row.

### 8.2 `.mid`

Unchanged. One note pair per grip tone on the hand's channel. Temperament is tuned into the patch so that a hand's
double-stop is in tune (#0469).

### 8.3 LilyPond and MusicXML (shared-path bugs Scarlatti's density will expose)

1. **Member accidentals.** `ly_note_tokens.note_token` (line 49, 16 statements) suffixes every member with the HEAD's
   tag (lines 53-58).
   - With autoAccidentals off, a G♯ grip under an unaltered B line loses its sharp in the PDF: a wrong note in the
     score.
   - **Fix:** `ly_voice._chord_members` (line 25) returns each member with its own `LayoutTag`, and `note_token`
     suffixes each member from its own tag. +2 statements.
   - Allowed to move the capriccio and duetto `.ly` / `.pdf` wherever a member's accidental differs from its head's.
     It is a bug fix in the published PDFs.
   - The reject fixture fails on today's code.
2. **A chord split across staves at an excursion edge** (wf1/03).
   - RH sixths below a low line reach about 56, below middle C, so Scarlatti's RH grips will straddle the split.
   - `_grand_staff` is at 29/30 and its module at 74/80, so it cannot hold the fix. A new `output/chord_staff.py` adds
     a post-pass in `staff_layout.resolve_layout` (19 statements): members take their chord head's staff and clef via
     `member_of`, as A2 and A3 already copy stem and beam.
   - Moves legacy `.ly` only where a legacy chord straddled the split, which today crashes or flickers.
3. **The engraving head stays the LOWEST member** (`chord_group.py:32`). It is an engraving anchor (stem, beam,
   cursor), not the line, and S3.10 says so. Legacy engraving bytes are untouched.
   - **Not fixed: stem direction from the head only** (`stem_assign`), which departs from S3.10's
     "farthest member". It is cosmetic for two-stave Scarlatti. It is listed as doc drift that predates G3d.

### 8.4 Humanisation and the consort render

The defect: co-onset members are walked as melodic neighbours.
- The melodic analysis, motor offsets and inégales (on at 1.5 in the baroque style) all walk them.
- Inégales gives a chord's members different lengths.
- `snap_chord_onsets` re-unites onsets on the LOWEST member (`chords.py:33`), so an RH chord takes the timing of the
  tone under the melody.

**Fix (physical, one rule): a non-line member performs exactly as its line note.**
1. **Sidecar.** `driver_sidecar.build_humanise_sidecar` (line 114) writes `"grip": true` on marked grip notes only.
   Chordless sidecars are byte-identical.
2. **Replay.** In `humanise_events_and_articulation_from_sidecar` (line 172, 10 statements), the notes are split by
   the line rule (lowest unmarked = line, every other member a grip). The humaniser runs on the LINES ONLY. A new
   `humanisation/grip_perform.py` then gives each member its line's humanised onset, duration and velocity, matched
   per voice by composed onset. A line is monophonic, so the per-voice order is preserved. +3 statements.
   - Every walk sees the line only: the phrase peak (`analysis_phrase`), inégales, motor offsets and the melodic
     contexts.
   - Articulation records are keyed by `(voice, humanised tick)`, so members share their line's record.
   - `snap_chord_onsets` becomes a no-op guard. It is kept (additive) and its docstring updated.
3. **Played length.** `exordium_played_length._performed_note` (line 125): `inter <= 0: return ev` (line 146-147)
   leaves every member but the last unphrased, so a chord releases unevenly. Each member now measures `inter` to its
   voice's next STRICTLY LATER onset and takes the group's fill, so all members release together. +1 statement.
4. **Parity.** `.mid` (`score_events`) and `.human.mid` (lines plus members) carry the same notes per
   `(channel, pitch)`, so `video_beatmap.quarter_anchors` holds (wf1/14).
5. **Struck together, never rolled.** The scarlatti consort's target does not roll (wf1/03). Rolling is his taste: it
   is not offered.

**These are physical, so they move every co-onset group's performance:** the capriccio's and duetto's `.human.mid`.
Those pieces' `.note` / `.mid` / `.trace` do not move. Operator question **Q3**.

**Mix.** LH octaves and triads sum on the LH channel, so the LH gets louder where it chords. Bob cannot judge balance
(CLAUDE.md). The render is delivered, and the duck depth (`mix/consort_keyboard_seat.py`) is retuned only if he names
it.

**Ornament + grip.** No grip is planned on an ornamented note: scarlatti's only ornament is the cadence stamp's
trill, and the stamp carries no grips. `output/ornament_realise.realise_ornaments` (line 59) asserts that an
ornamented note has no co-onset grip. `_trill` rebuilds Notes (line 37), and a held grip under 32nds is refused by
`assert_performable`. This comes with a must-reject fixture.

### 8.5 Counts and trace

- `L3 N notes` (`tracer_plan_lines.render_span_line:67`), `L3 Total` and `batch_summary notes=` keep counting Notes,
  that is, sounding pitches. Legacy chords are counted that way today, so their `.trace` does not move. No new
  tally is printed on shared lines.
- The grip family traces its own lines, scarlatti only: `L1 Grips ...` and `L2g grips bars ...` (S2.8, S2.10).
- **Breath report** (`driver_breath`, `breath_census`): a scarlatti bar's runner is the voice with the most attacks,
  and grips count as attacks. In LH chord bars the report may name the LH runner. It is report-only and consistent
  with how legacy chords are counted. Not changed (S14).

---

## 9. Byte-identity

**Proof method.** Run `tools/q1.py compose` on master `9630dcaee` and on the built tree, then `tools/q1_diff.py`.
This runs once, at the gate (E009), with the allowed list below. Any other moved file is a surprise and a hard stop.

| Change | Other genres |
|---|---|
| `Note.grip` (default False), line rule, `voice_members` | identical: lowest unmarked = lowest |
| `spell_and_emit(grips=None)`, grip family, grip plan, `prefer_hold`, `.lines` | identical: scarlatti only (only scarlatti declares `surface:`; `prefer_hold` defaults to False; `.lines` is written only for non-lowest lines) |
| `figure_plan.yaml` re-mined | identical: `_staff_bars` is untouched. The re-mine must reproduce it byte for byte, a sub-proof |
| Checker sonority (range, chromatic, struck second, crossing, unison) | `.trace` of capriccio / duetto: **allowed** only as new crossing or unison WARNING lines where a struck member genuinely crosses or meets another part. **Any new ERROR = stop** |
| Performance (S8.4) | **allowed:** the `.human.mid` of pieces containing co-onset groups (capriccio struck support or chordal or arioso, duetto Device D) |
| LilyPond member accidentals, chord staff unit (S8.3) | **allowed:** the `.ly` / `.pdf` of those pieces, where a member's glyph differs from its head's or a chord straddled an excursion |
| `monophonic` derivation | identical: no reader |

**The scarlatti G3c baseline as its own proof.** Compose C/1 with `grip: none` on the built tree. Its `.note`,
`.mid`, `.trace` and `.human.mid` must equal `output/g3c_base/`. This proves:
- the salts are clear;
- the plan's absence leaves G3c exactly;
- the emission with no grips is today's.

**Why each allowed move is in scope.**
- **Performance and engraving:** Scarlatti's density (wf1/09: 15-18% of onsets) turns these latent defects into
  audible and visible ones on every chordal bar. Each is fixed at its one source, and gating per producer would make
  two behaviours for one fact.
- **Checker sonority:** the checker must see grips (his "hidden from the checker" refusal). Seeing them only when
  marked would leave a physically sounding legacy note invisible, which is the refused pattern.

**Q3** asks him to confirm these moves. The alternative (scope each fix to marked grips) is costed there.

---

## 10. Tests (E008: properties, no golden files; must-reject for every new validator and assert)

| Area | Must-reject fixtures | Accept fixtures |
|---|---|---|
| `voice_line` | a co-onset group whose members are ALL grips; unequal durations (exists) | a grip below a higher unmarked note: the line is the upper note; an unmarked group reads as before (lowest) |
| `voice_members` | -- | the members are the group minus the line, in pitch order; with no chords it is empty |
| `GripPlan` / `FigurePlan` | misaligned lengths; an unknown class; a class on an off-8th or 16th onset; an RH class in `lower` | -- |
| `grip_plan_load` | missing or extra key; a profile with a rate above 0 and all built shares 0; a negative count | the mined file loads |
| `grip_plan` draw | -- | a rate-0 profile draws no grips; a RESTATE copy repeats the bar before's tuple; ineligible onsets never carry a class; the same seed gives the same plan; the figure plan is identical with and without grips |
| Grip contract (`surface_contract.assert_grips`) | an RH grip above its line; an LH grip below its bass; a grip at its line's pitch; a hand span of 13; 4 notes in a hand; a grip on a 16th; a key shared by both hands; a grip in a non-figuration span | -- |
| Grip search | -- | the third-led role order of S2.7 (root -> 6th, 3rd -> 3rd, 5th -> 3rd, passing -> parallel 3rd); an octave above a bass of 54 is refused by compass and a member is taken; a candidate that would strike an unresolved 2nd with the other hand is never chosen |
| `prefer_hold` | -- | a hold bar re-strikes on non-downbeat pulses; `prefer_hold=False` ranks exactly as `prefer_motion` |
| Emission (`grip_emit`) | -- | a G♯ grip under B before the line's F stays G♯ (today's line-neighbour path reverts it); a bII grip engraves B♭; an octave grip copies its raised line; `grips=None` returns exactly `spell_and_emit`'s Notes |
| `chord_letters` | a slot whose chord cannot be stacked within one semitone per letter | -- |
| Checker | range: an out-of-compass grip is reported `range`; chromatic: an unwarranted chromatic grip is reported; struck second: an RH grip a 2nd from the LH bass, neither stepping on, is reported; envelope: an RH grip below an LH grip is reported `voice_crossing`; shared key: `voice_unison` | a grip resolving by step is not reported |
| `.lines` | a `.lines` row naming a pitch absent from its group | round trip: write, re-read, equal faults on a grip fixture |
| LilyPond | a raised member over an unaltered head must print its own sharp (fails on today's code) | -- |
| Staff unit | a chord straddling an excursion edge must engrave on one staff | -- |
| Performance | a grip member released earlier or later than its line in `.human.mid`; inégales swinging a chord's members apart | N grip tones give N `.human.mid` notes with the line's onset and duration |
| Ornament | an ornamented note with a grip -> assert | -- |
| `monophonic` | -- | harpsichord hand False; recorder True |
| Miner (`analysis.keyboard_grips`, on hand-built onset groups) | -- | unequal release is not lockstep; a zero-gate duplicate is dropped; span 13 is excluded; an off-8th onset is ineligible; an RH grip with the LH silent is excluded |
| `probe_notes_moved` | an additive-only diff must not read 0 moved | -- |

---

## 11. Docs to change in the same commit (doc drift is a defect)

1. `docs/Tier1_Normative/vocabulary.md` -- grip, grip tone, line note (S4).
2. `docs/Tier1_Normative/grammar.md:362-386` -- the `surface_block` gains `grip: STRING`.
3. `docs/Tier3_Design/surface_algebra.md` -- a sixth family `GRIP` (S3, S4 interfaces); the REVIVED note gains G3d.
4. `docs/Tier3_Design/scarlatti_genre.md` -- §4 G3d: §2 study numbers (S1 table), the design, the prediction (S12).
   The G3 "does not address" list (line 249-251) is updated. *As built* is written after the compose.
5. `docs/Tier4_Specs/domain.md` -- §Note (line 248). It is already stale (Fraction onset, no local_key or ornament) and
   is rewritten from `domain_note.py` with `grip` and its invariants.
6. `docs/Tier4_Specs/piece_checker.md:273` -- "monophonic voices" is restated as one line per voice (lowest unmarked
   member), the sonority readers, and which kinds read which.
7. `docs/Tier2_Architecture/playability.md` -- §7 (line 385, "no chords today"), the inert-monophonic note (line 395),
   and the producer-certified per-hand reach.
8. `docs/Tier5_Guides/humanisation.md:37` -- "composed voices are monophonic" becomes "lines are monophonic; a grip
   performs as its line".
9. `docs/Tier4_Specs/notation_output.md` S3.10 (line 674) -- the head is the engraving anchor; members spell and print
   their own accidentals; a chord stays on one staff; the stem rule is unimplemented (pre-existing drift, recorded);
   the `close_pac` producer it names has no code in `src/` (grep).
10. `corpus/samples/README.md`, `workflow/bob.md:32`, `workflow/runbook.md` §5 -- one sentence each (S8.1).
11. Docstrings: `theory/voice_line.py:1-18`, `checker/piece_checker_timeline.py:28-37`, `humanisation/chords.py`,
    `playability/playability.py` (stale "nothing triggers it"), `common/domain_note.py:33-35` (the stale ornament
    comment, wf1/05), `checker/_readme.md` (lines vs sonority), `data/mined/_readme.md` (`grip_plan.yaml`).

---

## 12. Written prediction -- the four-piece recompose (C/1, G/2, Am/2, Dm/4; 3/8; seeds as G3c)

**What moves:**
- **The RH line is byte-identical to G3c in every piece.** The figure plan and its salts are untouched, and the grip
  step follows the lines. The only exception is where a grip's spelling suppresses a line raise in its slot; 0 are
  predicted.
- **The LH line is identical except** in LH third, sixth and triad passages (re-struck basses) and possibly the
  following bars of the same span (the line search's lookahead).
- Grips are added rows.

**How many** -- per piece, drawn, so a range. The middle figures are at Scarlatti's median profile; the brackets are
his per-sonata Q1..Q3.

| Piece | RH grip onsets | RH share of onsets | LH grip onsets | LH share |
|---|---|---|---|---|
| C/1 | 13 [3..19] | 6% [1.5..9] | 20 [9..31] | 15% [7..23] |
| G/2, Am/2 (same plan) | 13 [3..18] | 4% [1..5] | 32 [15..50] | 18% [8..28] |
| Dm/4 | 17 [4..24] | 7% [1.6..10] | 31 [15..48] | 17% [8..27] |

Scarlatti, lockstep: RH 9.9% of onsets pooled (median 6.6%); LH 16.8%.

**Where:**
- Every grip sits on the 8th grid, on a line note of at least an 8th, in a figuration span.
- Grips come in passages of mostly 2-4 bars.
- RH grips sit almost entirely in three-8th, quarter + 8th and held bars, the 22-41% of RH onsets that are eligible.
  There are none in six-16th bars.
- LH grips sit in three-8th ("C.C.C."), held and quarter + 8th bars.

**Kind:**
- **RH:** thirds most, then sixths, octaves only in an octave-profile piece.
  - C/1 and Dm/4: parallel thirds moving by step (their 8ths step, c02).
  - G/2 and Am/2: dyads on leaping 8ths.
- **LH:** thirds, sixths and close triads re-struck within the bar. Octaves only on basses <= 53, so fewer than the
  profile's share. LH thirds sit about 7 semitones below Scarlatti's.
- **Both hands at one onset:** 0-5 per piece.
- **Cadences:** arrivals and finals unchanged (one note per hand).

**Faults that must NOT appear (hard stops):**
1. Any checker ERROR in the four pieces -- `range`, `unwarranted_chromatic`, `unresolved_struck_second`,
   `final_sonority`, `literal_repeat`, `span_boundary`.
2. In the built tree:
   - any grip off the 8th grid, on a line note shorter than an 8th, or in a cadence span;
   - an RH grip at or above its line, or an LH grip at or below its bass;
   - a hand span over 12, or more than 3 notes in a hand;
   - a key shared by both hands.

   These are asserted by a scan of the four `.note` files plus `.lines`.
3. The RH line rows differing from G3c's (via the `.lines` convention).
4. `check_piece_cli` on a G3d `.note` giving a fault the in-process check did not, or the reverse, for the kinds it
   computes.
5. More than 10% of planned grips unrealised in any piece (traced `L2g`).
6. A piece whose drawn rates are both >= 0.05 composing no grip at all.
7. Any Q1 move outside S9's allowed list. Any new ERROR in another genre.
8. A second recompose on this change (way_of_working), or any surprise.

**Warnings expected:**
- a few `voice_crossing` on the envelope, where an LH grip has no non-crossing legal candidate;
- line `parallel_perfect` within about +/-2 of G3c per piece (the RH line is unchanged; the LH changes only in hold
  passages).

**Bob** -- two pieces, one major and one minor, DIFFERENT seeds (memory: audition two pieces). Chosen after the compose
for risk, as the two with the most grips. G/2 and Am/2 are one plan, so the pair is C/1 or G/2 with Dm/4.

- He should hear right-hand thirds and sixths in passages, left-hand struck chords, and plain cadences.
- FLAWs expected:
  - dyads on leaping 8ths sound like broken chords (G/2, Am/2);
  - low LH thirds;
  - the LH still arpeggiates outside its chord passages, never rests and never takes the figure;
  - one figure per piece.
- A BLOCKER would be a clash between a grip and the other hand, or an unplayable stretch. Both are designed out.

**E011.** The operator named the fault ("there are no chords"), so the 2% bar does not apply (CLAUDE.md, Pipeline 3).
`probe_notes_moved` counts only removals (`compare`, line 72) and would print "Revert it" on an additive change; it is
fixed in step S9.4.

**Delivery:** `d:\downloads\serenda\scarlatti_g3d\` once there are zero errors and no BLOCKER. Composes run in
parallel under one machine-lock job (memory).

---

## 13. Ordered build steps

Each step is independently testable (its tests are written with it). They run at the gate (E009). Statement counts
are measured with the lawcheck's own `_statement_lines` (`c03_m008.py`): module / function, "capped" = M008 applies.

| Step | What | Files (current -> after, estimated) |
|---|---|---|
| **S1 Representation** | `Note.grip`; `_line_note`; `voice_members` | `common/domain_note.py` 30 -> 31 (capped 80); `theory/voice_line.py` 21 -> about 30 (`_chord_head` 4 -> 6, `_line` 12 -> 14, new `voice_members` about 8) |
| **S2 Checker sonority** | five rules (S6) | `piece_checker.py` `check_piece` 28 -> 29 (cap 30, tight); `piece_checker_geometry._check_ranges` 10 -> 12; `piece_checker_chromatic._check_chromatic_warrant` 16 -> 19 (module 58 -> 61); `piece_checker_struck_second._pair_faults` 14 -> 19 (module 29 -> 35); `piece_checker_crossing` relations +2 (module 36 -> 38) |
| **S3 Emission** | grip channel; chord letters | `emission/emit.py` `spell_and_emit` 11 -> 14 (grandfathered); **new** `emission/grip_emit.py` about 35; **new** `theory/chord_letters.py` about 20; `grid_harmony_spelling.py` **untouched** (79/80) |
| **S4 `.lines`** | sidecar, re-read convention | **new** `output/note_lines.py` about 25; `driver_outputs.py` 76 -> 77 (cap 80, tight); `tools/check_piece_cli.py` `load_note_csv` 6 -> 8 |
| **S5 Mining and plan** | -- | **new** `analysis/keyboard_grips.py` about 45 and `analysis/keyboard_grips_table.py` about 30; `tools/research/mine_keyboard_texture.py` 47 -> about 55 (`main` 17 -> 21); **new** `data/mined/scarlatti_binary/grip_plan.yaml`; **new** `planner/grip_plan_load.py` about 45; **new** `planner/grip_plan.py` about 40 (each function <= 15); **new** `common/domain_grip_plan.py` about 15; `common/domain_figure_plan.py` 22 -> 27 (`__post_init__` 13 -> 17); `planner/figure_plan.py` `figure_plan_for_piece` 2 -> 5 (module 48 -> 51); `composition_model/periodic.py:371` +1 keyword (grandfathered, `build_spans` 17) |
| **S6 Surface** | grip family; search; contract; `prefer_hold`; recipe | **new** `surface/surface_grip.py` about 35 and `surface/surface_grip_search.py` about 60 (DP <= 25); `surface/surface_contract.py` 18 -> about 30 (`assert_grips` about 10); `surface/surface_render.py` `render_surface` 20 -> 23 (module 29 -> 32); `common/domain_surface.py` 11 -> 12; `surface/surface_recipe.py` 12 (follows `fields()`; a fixture for the closed key set); `surface/surface_beat_bass.py` `beat_bass` 20 -> 22; `gait/gait_bass.py` 72 -> 73 (field; two ranking-key terms in existing lambdas; `_swept` gated; `_gait_bass_candidates` 25 -> 25-26); `gait/gait_span.py` 75 -> 76 (`_bass_beats` 13 -> 13, a pass-through keyword); `data/genres/scarlatti.yaml` `grip: lockstep` |
| **S7 Performance** | sidecar flag; line-only humanising; members phrase alike | `driver_sidecar.py` 63 -> 66 (`humanise_events_and_articulation_from_sidecar` 10 -> 13); **new** `humanisation/grip_perform.py` about 15; `exordium/exordium_played_length.py` 53 -> 54 (`_performed_note` 11 -> 12); `humanisation/chords.py` docstring |
| **S8 Engraving** | member accidentals; chord staff unit | `output/ly_note_tokens.py` `note_token` 16 -> 18; `output/ly_voice.py` 73 -> 75 (`_chord_members` 8 -> 9, `voice_music` 25 -> 25); **new** `output/chord_staff.py` about 12; `output/staff_layout.py` `resolve_layout` 19 -> 20; `staff_assign._grand_staff` 29/30 **untouched** |
| **S9 Small** | four items | (1) `driver_capability.py` `part_instrument` 8 -> 8 (monophonic derived). (2) `output/ornament_realise.realise_ornaments` 9 -> 11 (grip assert). (3) docs (S11). (4) `tools/research/probe_notes_moved.compare` 4 -> 5 (counts additions; opt-out tool) |
| **S10 Gate** | -- | tests (S10 table); lawcheck plus the direct M008 measurement of every new and edited module (CLAUDE.md Testing); the Q1 byte-identity run against master with S9's allowed list; the C/1 `grip: none` proof; the four-piece compose; the S12 scan; Bob; delivery; the scarlatti_genre.md *As built*; the log |

**Tight spots:** `check_piece` 29/30, `driver_outputs` 77/80, `gait_bass._gait_bass_candidates` 25-26/30,
`pseudo_third` (75/80) is not touched. Anything that would exceed a cap is placed in a new module instead.

---

## 14. What the goal requires that this design does not address (CLAUDE.md, Designing), and the risks

**Chord facts not built (all measured, all left):**
- held tones with their own release, R2 (the next stage; RH 25-35% of simultaneities, wf2/01);
- the M2 layer, mostly where the LH staff is silent (wf3/01);
- RH 3-note chords (7%), 5ths, tritones and 7ths in a hand (RH "other" 16% of passages);
- LH 5ths and 4ths;
- acciaccature (LH 6%);
- the final LH octave (shared cadence stamp);
- grips at cadence arrivals at all (Scarlatti 12-19%; ours 0, since the stamps are shared);
- the RH line moving by step to make long parallel runs where it now leaps (G/2, Am/2);
- re-seating the LH higher for third dyads (Scarlatti's LH thirds sit at C4; ours about G3).

**Non-chord gaps that will still make it sound unlike Scarlatti** (wf1/09's ranking, by gap):
1. The LH arpeggiates triads (3rds 43.8% of moves vs 15.8%; repeats 0.1% vs 10.1%). G3d touches only its chord
   passages (re-strikes). Outside them the LH still arpeggiates. **This remains the loudest tell.**
2. The RH has no octave leaps (0.6% vs 6.5%) and no scale runs longer than 5 moves (corpus median 9).
3. The LH never rests and changes texture half as often. Grip passages add some texture change, but no LH rests are
   planned (Scarlatti 12.7% of bars), and that is exactly where half his RH chords sound (wf1/09).
4. A narrow compass: the LH tops out at 64.5 vs 72.
5. Length: 52-70 bars vs 114.5.
6. No arpeggiated RH bars, no late-starting bars.
7. Triplets, ties and syncopations.
8. Hand crossing, the LH taking the figure, one figure per piece (every Bob read since G3).

**Risks:**
1. **The density draw** can make a piece nearly chordless in a hand (S2.3): Q2.
2. **Legacy moves** (S9) depend on his acceptance: Q3. The checker sonority readers may surface a hidden ERROR in a
   duetto or capriccio piece. That is a stop, not a fix-on-the-fly.
3. **The ruled span:** if he meant `harpsichord.yaml`, the capriccio's chordal bass window moves (Q1).
4. **The register clash between LH grips and the RH line** on G3c's bass (c02: RH line - (bass + 12) <= 2 at 28-51 of
   86-139 eligible onsets). It is handled by cost and compass. If the unrealised share exceeds 10%, the cause is the
   bass register, which is G2's or G4's work, not a knob.
5. **The prediction's ranges are wide** because the density is drawn. The hard stops are structural, not numeric.
6. **Bob precedent:** Bob may name Scarlatti's own habits -- grip-to-bass parallel octaves, low thirds, dyads on
   leaps. The Bach-overrides-Bob ruling names Bach: Q4.
7. **`_staff_bars`' staff is not hand.** RH rates are mined only where the LH sounds (hand-safe) and only lockstep. Two
   hands on one staff stay out of the table by construction (wf1/11, wf2/01).
8. **Unknown co-onset producers.** The line rule is total, so an unknown producer reads as today. No crash can come
   from it. The census is the Q1 run.

---

## 15. wf1/14's design questions, each answered

| Question | Answer |
|---|---|
| REPRESENTATION | S3: siblings + `Note.grip`; no field; no migration |
| HEAD / LINE | S3: the lowest unmarked member. RH top, LH bottom by the family's convention. `arioso_struck` is unchanged |
| NAMING | S4: grip, grip tone, line note |
| DEGREE | S5: position degree, then chord-letter at emission. bII is spelled flat. It shares the line's key; asserted |
| SPELLING | S5: the same `spell_lines` call, as runs; never a neighbour; `grid_harmony_spelling.py` untouched; legacy producers unchanged (Q3) |
| INTRA-HAND CROSS RELATION | S6: in-slot cross relations are prevented by the same call; cross-slot cases are not measured and not reported (S14) |
| CHECKER SCOPE | S6 table |
| INTRA-HAND DISSONANCE | S6: never produced; no ERROR kind added |
| PLAYABILITY | S7: hard `can_hold` with the ruled 12; shared key hard; crossing a cost; keyboard_2 stays null; `monophonic` derived; 4-note chords not built |
| DURATION / HAND ATTRIBUTION | S3 and S2.2: lockstep only; mined only where the LH sounds |
| WHERE PLANNED | S2.1: planner pre-grid on new salts; the GRIP surface family after `beat_bass` |
| FALLBACKS | S2.8: a complete DP; unrealised grips are traced and capped as a hard stop |
| `.NOTE` PARITY | S6, S8.1: `.lines` sidecar plus the one convention function; a round-trip test |
| HUMANISATION | S8.4: line-only; members copy their line; struck, not rolled |
| MIX | S8.4: render delivered; duck retuned only on his word |
| ORNAMENT + CHORD | S8.4: refused, asserted |
| FINAL CHORD | S2.7: not in scope; the final is already one note per hand, as Scarlatti's usually is |
| COUNTS AND TRACE | S8.5: Notes counted as today; grip trace lines are scarlatti only |
| SHARED-PATH BUGS | S8.3, S8.4, S9: fixed with deliberate, listed moves (Q3); the stem rule is not fixed |
| E011 | S12: not applicable (named fault); the tool is fixed (S9.4) |
| DOC DRIFT | S11 |

## 16. Operator questions (genuine rulings only)

- **Q1 -- span ruling scope.**
  - The question: is your "harpsichord hand span 12" (2026-10-09) the general `harpsichord.yaml` span
    (`harpsichord.yaml:33,46`) for every genre, or an R8-style ruled span stated for this genre's hand chords?
  - Why it matters: the general span would also move the capriccio's chordal body, whose bass window reads it
    (`sectional_chordal.py:69-71`).
  - Default: R8-style, `harpsichord.yaml` untouched.
- **Q2 -- density per piece.**
  - The question: should a piece's chord density be drawn from Scarlatti's full per-sonata spread, or only from the
    chord-using sonatas?
  - Why it matters: the full spread lets a piece draw a nearly chordless hand, as 6 of 22 sonatas' right hands and 4
    of 22 left hands are. That is faithful, but on the audition set it could reproduce "there are no chords" for one
    piece.
  - Default: the full spread, with the drawn rates reported per piece.
- **Q3 -- legacy moves.** May G3d deliberately move:
  - the capriccio's and duetto's `.human.mid` (chord members performed and released with their line);
  - their `.ly` / `.pdf` where a member's accidental differs from its head's, which is a wrong note in today's PDFs;
  - their `.trace` where a struck member was hiding a crossing or unison warning?

  The `.note`, `.mid` and `.trace` ERRORs are unchanged. The alternative is to scope each fix to scarlatti's marked
  grips: two behaviours for one fact, and the latent defects then need a finding.
  - Also: should the struck support's and the arioso octaves' members be routed through the grip spelling channel
    now? That may move capriccio pitches wherever a member was spelled as a line neighbour.
- **Q4 -- precedent.** Does "corpus precedent overrides Bob, if demonstrated" (ruled for Bach) also apply to
  `scarlatti.db` for this genre? It matters when Bob names Scarlatti's own habits: grip-to-bass parallel octaves,
  dyads on leaps, low LH thirds.
