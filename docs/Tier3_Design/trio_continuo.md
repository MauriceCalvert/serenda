# trio_continuo -- two intertwined leads over a continuo (2026-10-03)

**DELETED 2026-10-07 (the operator's approved deletion, `workflow/survey_2026-10-07_constraints.md` S4-S5): the genre,
its formation, consort and temperament certificate, the accompany stage and its producers are gone (S11). This file is
the record.** The walk solver the partite kept is `src/accompany/` (`src/accompany/_readme.md`; S11's last list).

**PARKED by the operator 2026-10-04 ("park it"), after S10: the accompaniment cannot release the genre while the
duetto core's faults stand (lead collisions, no breath, 8 of 16 seeds refused). Reopen only with the core: the two
leads as a real pair first, then the walk's combined design (S10.2's diagnosis: Bach's frame + hard root + bass prices
together).**

**Status: BUILT (TC1 and TC2 together), landed DARK -- Bob refused it (S7, again after TC4, S9.5). TC4 (2026-10-04)
cured the beat-to-beat octaves and the unfiltered knots; the walk's circling inside a fifth is ABANDONED at its wall
after two refuted attempts (TC2b, TC4a).** Operator 2026-10-03, after `fugue4` on the new
`florence` consort (soprano, alto, bass recorder, bass viol): *"4 voices all working off the subject is just too
complicated for the ear"*; *"fugue4 works with 4 recorders -- just -- because they all have the same timbre. 4 voices
with different timbres just fails. new genre with 2 leads voices intertwined, a supporting lower voice and some sort
of continuous bass to keep the rhythm audible"*; the bass: WALKING (agreed over drum bass, octave-leaping, thematic,
held, ground). He chose the GENERAL part-role contract (Chaz) over a narrow build.

## 1. The target, measured (canonical.db, fast movements)

`trio_measure` over BWV 1039/2, 1039/4, 1079/2, 1079/4 (trio sonatas with a REALISED continuo actuator) and the
organ trios 525/1, 526/1, 527/1, 529/3, 530/1, 530/3:

| role | Bach | `fugue4` C 6 on florence (refused by ear) |
|---|---|---|
| two leads | IOI a 16th 58-77% (the organ trios), 36-45% (527, 1079/4); steps <= 2 semitones 55-75%; INTERLOCKED: of the 16th points either attacks, both attack 30-46% (530/1: 52%) | every part 1/8 ~40%, 1/16 ~35% |
| inner support | NO BACH TARGET. BWV 1039's actuator 3 (median 67) is an EDITOR's written-out harpsichord realisation, CHORDS (2-4 notes at ~80% of its onsets), not Bach's and not a line; its "leaps 55-60%" were read across chord members and are void. Its actuator 5 (cello) doubles actuator 4 (harpsichord LH) note for note in /2 and /4. Bach writes THREE lines (two flutes, figured bass); the fourth layer is harmony. | -- |
| bass | IOI an 8th 46-86%; steps 33-65%, leaps >= 5 22-54% (octaves, fifths at the harmony); 8th points attacked 55-90% | same rhythm as the leads; carries the subject |
| register | the bass's median sits 12-22 semitones (median 17) under the LOWER lead's, over 15 fast movements (1039/2 21, 1079/2 20, 525/1 17, 530/1 12, ...) | -- |
| texture | all parts' 16th-point coverage 49-98% | 72% |

Rule shape (spine + partners, stated n/n): the leads RUN and trade (never both running for long); the support
STRIKES chord tones at the beat; the bass WALKS 8ths, stepping between harmonies and leaping at them.

## 2. The parts

| part | instrument (florence_continuo) | role | composed by |
|---|---|---|---|
| line_1 | soprano recorder | lead, thematic | the duetto core |
| line_2 | alto recorder | lead, thematic, crosses line_1 | the duetto core |
| line_3 | bass recorder | SUPPORT (continuo right hand), never thematic (`accompany: support`) | the accompany stage |
| line_4 | bass viol | WALKING BASS, the foundation, never thematic (`accompany: walk`) | the accompany stage |

## 3. Architecture, as built

1. **Part roles are formation data** (`data/formations/trio_continuo.yaml`). A part outside `eligible` names exactly one
   producer, `accompany: support | walk` (`common/formation_rules._accompany`; refused on an eligible part, required on
   any other). The imitative part rules run over the THEMATIC set (`common/imitative_parts.py`): the first part's
   companion and the episode lead are the thematic foundation -- the foundation where it is eligible, else the last
   eligible part -- and an accompanying part is refused as a lead. Item 62 (the foundation is the last part) stands.
2. **Two counts on the brief.** `voice_count` is the PART count (4: the scoring, the final close, the checker, the mix,
   the render); `thematic_voices` (`brief_voice_count.thematic_voices_of`, the consort formation's `eligible`, 2) is what
   the imitative Form plans: the inversion distances, the exposition length, the journey reservation, the development
   start, the entry/episode planners, the owner turns, the sounding split, the exordium's recipe range, the subject
   frame (`min(thematic, 3)` lines: a two-line frame, so the piece stays on the block path, never woven), the subject
   draw's consort gates (`FormationBinding.thematic_line_stems`) and the episode carrier gate (`carrier_texture`).
   A `thematic_voices` field is RECORDED in every `.brief` (`brief_keys.RECORDED_KEYS`); on every other formation it
   equals `voice_count`, so no other piece moves.
3. **The core is the duetto's**, composed exactly as today on the two leads (`data/genres/trio_continuo.yaml`), with its
   exchanges and strettos but neither the pseudo-third voice nor implied polyphony (each makes two leads sound as
   three; here the third and fourth layers are the continuo's). Its length is the duetto's authored body range, now
   genre DATA (`body_bars_range: [44, 50]`, read through `ResolvedBrief.body_bars_range`; the duetto's moved out of
   `formal_planner.GENRE_BARS_RANGE` the same day): the imitative default (30-40) seats too few key-area bars for three
   exchange panels.
4. **The accompany stage** (`src/accompany/`), called once in `driver.compose` after the body and its close are
   rendered, before the breaths and the checker: it reads the finished thematic piece as FIXED layers (permitted by
   planner_authority_rejected.md S8), refuses a core note in an accompanied part inside the body, and composes the
   walk, then the support voiced over it. Both start at the first bar line once both leads have sounded (bar 2).
   - **Key areas.** The core mints each line in its own local key, so an accompanying line is solved one key area (a
     run of slots sharing `local_key`) at a time in that key's frame -- solved in the home key, a G-major area's F#
     would sound F. Each area opens on the pitch the previous one closed on and closes, with a SOFT knot (the episodes'
     own window and pull), toward the next area's first seat; the last toward the stamped close's first note.
   - **The solve** is the accompanied canon's (`canon/canon_free_line.py` over `canon/canon_free_neighbours.py`, lifted
     out of `canon_bass.py`; the canon's `mixed_grid` is its caller's grid, so its bass is unchanged). Four ADDITIVE
     solver keywords, each off for every other caller: `hard_chord_tones` (per position, only chord degrees are
     candidates), `free_repeats` (a repeat is a held common tone, not a suspension), the soft close, and the existing
     `forbid_figure_loops` (the checker's literal_repeat: a steady walk otherwise circles), and `forbidden_degrees`:
     at each onset a line may not sound a degree in another form than a line sounding over it then (the lead's
     melodic-minor F# over the walk's F; a support's declared G# under the alto's G) -- the false relation Bob named,
     the accompaniment's form of the joint spelling's one mode per slot (`accompany_frame.false_relations`).
   - **The support** (composed FIRST): one attack per beat, every one a hard chord tone, never a 16th, resting on a
     beat neither lead attacks; a common tone may repeat once, never a third strike; anchored midway between the walk's
     home and the lower lead's median.
   - **The walk** (composed second, so every 8th is checked against the support held over it): steady 8ths, no
     subject, no figure; a hard chord tone on every beat, a pull to the root at each harmony change. Anchored on its
     part's DRAWN home, the formation's `bound` (trio_sonata's Bach bass position .29-.37 of its compass, about C3-E♭3
     on the bass viol), which the close seats on too.
5. **The close**: the shared N-voice retrieved close stamps all four parts. Two shared-close gaps this genre surfaced,
   fixed at source: the foundation's seat is chosen jointly with the upper lines (`final_seat._foundation_and_options`:
   its ideal first, so every close that seats today is unchanged, else its nearest seat under which every upper line can
   stand -- a bass viol's compass-centred C4 left the bass recorder no room); and a minor retrieved final ending on its
   major third plans its resolution half as the Picardy tonic (`harmonic_planner_cadence._ends_picardy`), so the
   checker no longer refuses Bach's own F# in D minor.
6. **The episode carriers on two players.** The certified arpeggio and exchange gated crossing and unison only on a
   SAME-body pair; on two distinct players nothing checked the collision/fusion rule the emit gate then refused the
   piece for. `render_certified_context.clears_part_faults` gates the candidate by that rule, against the reps already
   placed (inert on a same-body pair).

## 4. The walls (ruled 2026-10-03, built as ruled)

- **W1 one voice count** -- resolved by (2): no genre key; the thematic count is the formation's `eligible`.
- **W2 the foundation carries a line** -- resolved by (1): the foundation may accompany; the rules read the thematic set.
- **W3 continuo realisation excluded** (nvoice_parts.md S2.4 ex. 4, S12 item 7) -- reversed for this formation only.

## 5. Measured (one batch, 16 seeds: C 1-8, Dm 1-8; 2026-10-03)

**8 of 16 compose, every one error-clean** (C 2, 3, 4, 5; Dm 1, 4, 5, 7). Against the registered predictions:

| measure | predicted | measured (8 pieces) | Bach |
|---|---|---|---|
| bass IOI an 8th | >= 60% | 99-100% | 46-86% |
| bass 8th points attacked | >= 60% | 98-100% | 55-90% |
| bass steps <= 2 | ~50% | **78-85%** (missed: too scalar) | 33-65% |
| bass leaps >= 5 | -- | **4-8%** | 22-54% |
| support median | 64-69 | 67-70 | (no target) |
| support IOI beat + 8th | >= 80% | 98-100%, no 16ths | (no target) |
| leads' interlock (both attack) | measured | 35-50% | 30-46% (530/1 52%) |

The leads' interlock sits in Bach's range, so TC3 (the leads' trading) is not owed. The bass's step share is a
DIAGNOSTIC, not a target (his 2026-09-19 ruling); Bob reads it (S7).

## 6. The wall (recorded 2026-10-03, not attempted)

**The duetto core on two DISTINCT players a fourth apart refuses most seeds by itself.** The two-lead twin (the same
genre, its continuo removed: a temporary formation, deleted) refused 14 of 16 seeds before any accompaniment existed:
episode collisions on the certified carriers, the free tail, the transform reps and the dominant pedal, and one
entry at bar 10 that fuses on every candidate. The carrier gate (S3 item 6) cleared the carrier class; the other
paths remain: 7 of 16 seeds still refuse inside the core (6 collisions, 1 entry). They are the M4 distinct-body
episode paths, inherited (the duetto composes on one keyboard, where no collision rule applies, and on `recorder_duo`,
whose alto and bass recorders sit an octave apart). One failed attempt is the rule's limit; the seeds that compose are
the deliverable.

**After Bob's first read (the one fold, S7):** the walk on its Bach home (median 46-48, range 40-57; it had walked F3-A4,
median 55-60), the support at median 60-64, no support pitch struck three times running in 7 of 8 pieces. The walk is
still 81-86% stepwise with 5-10% leaps >= 5: the PREDICTION (50-65%, 15-25%) MISSED -- a hard chord tone on every beat
is reachable by scale steps through the passing 8th (C-D-E-F-G hits C, E, G), which the prediction did not see. Not
re-tuned (no knob after a missed prediction): Bob reads it.

## 7. Bob -- REFUSED; the genre lands DARK (2026-10-03)

Three blind reads of the same two seeds (C 4, Dm 5): the first, the read after the one fold, and the read after one
listener-named fix. Every read: NOT FIT. Each named fault by provenance:

| fault | provenance | status |
|---|---|---|
| the bass recorder and the viol never lead | RULED (his "1. yes") | discounted |
| soprano/alto unisons and fusion; the soprano leaping onto unresolved clashes (stamped cells, bars 12/17/18); the alto's 14th (bar 15); stamped repeats, the F-major block, static bars | INHERITED: the leads are the duetto core's, byte for byte (the stage only appends parts 2 and 3) | discounted |
| no breath, no interior cadence | INHERITED from the genre's `continuous_flow: true` (the duetto's); breathing needs the stage to compose around 4-voice interior stamps -- not built | open |
| the viol in the tenor (F3-A4), plunging into the close | MINE | FIXED (the drawn Bach bass home) |
| the support striking one pitch a whole bar | MINE | FIXED (one common tone, never a third strike) |
| the viol's passing 8ths rubbing the support's held crotchets | MINE | FIXED (support first, walk checked at every 8th) |
| false relations: the lead's raised F#/B over the viol's F/B-flat; the support's G# under the alto's G | MINE | FIXED (`forbidden_degrees`): real false relations 143 -> 105 over 8 pieces, 0-9 per piece outside the F-major areas (where B-flat against A is diatonic and the count overstates) |
| **the viol wriggles inside a fifth, no direction (G2-E3)** | MINE | **ABANDONED at the wall (S9.5)**: TC2b (frame) and TC4a (spacing) both refuted. Original note -- root: the walk's solve FRAME is its root targets' span +- 2 steps (the canon's rule, `canon_free_line._RANGE_MARGIN`), and every root is seated nearest one anchor, so the frame collapses to about a seventh; Bach's trio bass spans about two octaves (36-62). The cure is a frame from Bach's bass range, not a margin: the next stage's first item |
| **the bass recorder doubles the viol in octaves on the beat** (bars 8-9, 37) | MINE | **FIXED (TC4b, S9)**: beat-to-beat octaves 4-7% -> <= 0.6%. Original note -- the support's seat is the third, but its hard chord tones admit the root, and the walk's solve sees the support only position by position, never a beat-to-beat octave |

The fix-read (Dm 5) still names two false relations at bars 2-3: both on a line's PINNED opening knot, which
`forbidden_degrees` does not reach (a knot is pinned before the filter) -- the seat should be chosen clear of the lines
sounding over it; open with the two above. Also named there: the viol's major-seventh leap onto bar 29's downbeat (an
area seam: the next area's pinned opening).

Released: nothing. His hard stops end the tuning here (one fold, then one named fix); the build lands DARK on master
(no render, no delivery, no FOUR_README entry): every shipped piece is byte-identical (S8), and the shared fixes stand
on their own.

### 7.1 TC2b -- the walk's frame from Bach's span: REFUTED, reverted (2026-10-03)

The open "wriggles in a fifth" was diagnosed as the walk's solve FRAME (its root targets +- 2 steps). Measured: Bach's
trio bass p10-p90 is 43-57 around a median 50-52 (8 below, 6 above; the 15 fast movements); ours was 43-52 around 47.
Built: the walk's frame set to its home -8/+6 semitones. Registered prediction: p10-p90 widens to about 42-56, median
48-50; leads and support unmoved. Measured on the 8 composing seeds: leads and support byte-identical (as predicted),
2.29% of notes moved, but the walk's p10-p90 stayed 43-52 (41-50 to 45-53): the prediction MISSED, so the frame is
not what holds the walk -- reverted, never landed. Hypothesis for the next session, untested: the solver's spacing
cost to the ADJACENT upper neighbour (ideal 7-14 diatonic steps, `solver_config.yaml`) prices the walk under the
support (median 60-64), which caps the walk's top near 50. A cure would move the support or the walk's spacing
reading, not the frame.

## 9. TC4 -- the three open accompaniment faults (2026-10-04)

### 9.1 Measured before code (master `a84a2089d`; C 2-5, Dm 1/4/5/7 compose; C 4 and Dm 5 byte-identical to Bob's last read)

| measure | ours (8 pieces) | Bach |
|---|---|---|
| walk p10-p50-p90 | 41-43 / 46-48 / 50-53 | 41-45 / 50-52 / 56-59 (the 15 fast trio movements) |
| span of 16 bass attacks (two 4/4 bars of 8ths), median | 8-11 | 12-17 |
| share of those windows inside a fifth (<= 7) | 9-25% | 0-8% (527/1 24%) |
| bass within 8 semitones of the part above it | 5-10% (the support) | trios 1-30% (the lower lead); CHORALES 59% (the tenor) |
| at the bass's top decile, the gap to the part above (median) | 10-12.5 | trios 5-16; chorales 0.5-7 (median 3) |
| upper part on the bass's pitch class at a beat | support 27-35%, uniform over beats 1-4 | 6-17% |
| beat-to-beat parallel octaves (consecutive beats both octaves, a voice moved) | support 4.1-7.3%; alto 2.3-4.2%; soprano 2.1-5.2% | 0-3.0% |
| the walk's sevenths (10-11 semitones) | 0-2 per piece | -- |

Bach's chorales: BWV 137/5, ten BWV 245 settings, BWV 604, 608, 657, 706, 727 -- the bass-to-TENOR gap at every bass
attack.

### 9.2 Three roots, not one

1. **The walk is priced as an OUTER voice under an INNER one.** The solver's spacing cost (`solver_config.yaml`: ideal
   7-14 diatonic steps, 2/step from 6 steps, 10/step from 5, 25+20 under 4) is read against the ADJACENT upper
   neighbour, and the walk's is the support. That band is Bach's OUTER pair (his trio bass sits a median 15-22
   semitones under the lower lead: 9-13 steps, inside it); a bass under an INNER voice is not held to it (his chorale
   bass sits a median FIFTH under the tenor, within 8 semitones 59% of the time, and at its highest a third under it).
   With the support at 60-64 the walk pays 10-45 per position above about 52: every high run turns back, the top
   decile sits exactly 10-12 under the support, and the walk circles inside a fifth. TC2b's wider frame could not move
   it (S7.1). The seam sevenths (Dm 5 bar 29: F2 to E3) share the root: the support dropped to G3 in bar 28, the
   spacing cost pushed the walk to G2/F2 under it, and the next area's soft knot (pulled 100/step to its seat) leapt
   back.
2. **The single-line solve never sees a beat-to-beat octave.** It vetoes parallel perfects between CONSECUTIVE
   positions, and the walk's positions are 8ths: a walk and a support landing an octave apart on beat 4 and again on
   beat 1 (C 4 bars 8-9: A2/A4 then C3/C4; bar 37: E3/E4 then F3/F4) have a passing 8th between them, and nothing
   prices it. The joint pair solve has the fact (`beat_octave_cost`, W4 2026-09-18: an octave/unison on two
   consecutive beats with a voice moving between them, priced 90, above a hidden octave and below an unprepared strong
   dissonance); the single-line solve does not read it. A single octave beat is NOT the fault (Bach's chorale tenor
   doubles the bass's root as a matter of course); the consecutive pair is.
3. **A knot is chosen without the false-relation filter.** `forbidden_degrees` reaches every free position, never a
   knot: the first area's opening seat (Dm 5 bar 2: the support's F4 under the soprano's F#6) and every seam's soft
   closing knot (the next area opens pinned on it) are chosen nearest the anchor alone.

Bob's second "false relation" at Dm 5 bar 3 -- the support's A3 under the alto's A#5 -- is the `.note`'s sharp-only
spelling of a passing B-flat over A, two degrees apart: a passing dissonance Bach writes, not a false relation.

### 9.3 Design (three additive changes, screened in this order)

- **TC4a -- the walk's spacing reading.** The walk is solved with the spacing band opened to the whole legal span
  (`FreeLine.inner_above`: the ideal band is `[0, max_spacing]`, so no spacing cost; the hard ceiling and the
  voice-crossing cost still stand). Its register is its frame's and its seats' (the drawn home), as Bach's bass's is.
  `canon_free_line` only; the canon's bass and the support are unchanged.
- **TC4b -- the beat octave in the single-line solve.** A solver keyword `beat_octaves` (one flag per position: a beat
  whose previous beat is two positions back, the walk's 8th grid in a quarter beat) charges `beat_octave_cost` where the
  solved line and a frozen neighbour sound an octave/unison on this beat and on the previous one, either having moved --
  W4's fact, read from the state the DP already holds. None for every other caller: byte-identical. The walk sets it;
  the support (one attack per beat) has no beat between its positions to miss.
- **TC4c -- knots chosen clear.** The opening seat of the first area and the seat each area closes toward are the
  first chord member, in the line's order (the walk: root, third, fifth; the support: third, fifth, root), whose degree
  no line sounding over its first attack holds in another form; and the soft closing knot's window honours
  `forbidden_degrees` (the knot's set is the false relations over the next area's first attack). A seat with no clear
  member is a loud refusal.

### 9.4 Registered prediction (written before code)

| stage | moves | prediction | must NOT appear |
|---|---|---|---|
| TC4a | the walk only (leads and support byte-identical: composed before it) | walk p90 50-53 -> 55-57, median 46-48 -> 48-50, p10 unchanged; span16 median 8-11 -> 11-14; windows <= 7 at most 10%; gap <= 8 from 5-10% to 15-30%; sevenths fewer; >= 10% of notes moved | a crossing or held unison of the walk over the support; a checker error; a seed that composed now refusing (removing a cost cannot make a solve infeasible) |
| TC4b | the walk only | beat parallels with the support 4-7% -> <= 1%; with each lead -> <= 1%; single octave beats with the support stay 20-30% | an error; a refused seed (a cost, never a veto) |
| TC4c | the line whose opening or knot was forbidden, from that area's opening on | Dm 5 bar 2: the support opens on a clear member (not F4); no degree false relation at any area opening | an error; a refused seed |

Hard stops: TC4a's p90 not moving refutes root 1 (the seats, not the spacing, cap the walk: stop and record). The
walk's stepwise share (78-85% vs Bach 33-65%) is addressed by none of the three: Bob's solo-part read decides whether
it is the next fault.

### 9.5 Measured, and Bob (2026-10-04)

**TC4a -- REFUTED, reverted (never landed).** Leads and support byte-identical as predicted; 8.9% of notes moved (the
walk). But the walk moved as a BLOCK, not wider: p10 43 -> 45 (predicted unchanged), median 47-48 -> 48-50, p90 50-53 ->
53-55 (predicted 55-57); span16 8-11 -> 10-12 (predicted 11-14); windows inside a fifth 8-21% (predicted <= 10%);
sevenths 0-4 (predicted fewer). And a FOLLOW-ON FAULT: real unisons and crossings with the sounding support 0-1 -> 2-16
per piece, many on the leading tone (Dm 7 G#3=G#3). The spacing cost WAS capping the walk's register, but it is not
what holds it in a fifth, and it was the walk's only guard against the support's unisons. With TC2b (the frame), two
hypotheses on this fault are refuted: per the hard stop, the line is ABANDONED here. The remaining, untested candidate
for the record (not to be attempted without a new basis): the walk's seats are each the root NEAREST ONE FIXED ANCHOR
(`accompany_frame.seat`), pulled 5/step at every harmony change (each half bar or bar), so the walk returns to the
anchor's +-6 semitones every 4-8 notes; Bach's bass takes the root in either octave and travels (sequences, octave
leaps at the harmony). The cure would be a seat PLAN for the walk, a design of its own.

**TC4b -- as predicted.** Only the walk moved (4.5% of notes). Beat-to-beat parallel octaves with the support 4.1-7.3% ->
0-0.6%, with each lead 2-5% -> 0-0.6%; single octave beats with the support 24-30% (stay, as predicted); 0 errors, the
same 8 seeds compose; checker warnings fell (C 4 69 -> 47, Dm 5 81 -> 57); no crossing or unison added.

**TC4c -- as predicted.** 0.7% of notes moved (listener-named: E011's 2% bar does not apply). Dm 5 bar 2's support opens
on A3 (the fifth), clear of the soprano's F#6; 0 errors, the same 8 seeds compose.

Identity (the patch recipe, same checkout): duetto C 1, canon_fifth_accompanied C 1, trio_sonata C 1, fugue4 Dm 3
byte-identical. Targeted tests green (`accompany_test`, `solver_accompany_keywords_test`, the episode solver and canon
bass suites: 131 passed).

**Bob, blind, C 4 and Dm 5: NOT FIT, both.** Fault by provenance:

| fault named | provenance |
|---|---|
| the walk circles G2-C3 / inside a fifth; rocking two-note figures; arrives at cadences by the third or fifth, never the root (C 4 bars 12-13, 22-23, 28-31) | MINE, PRE-EXISTING (measured in 9.1): abandoned above |
| the support is chord-tone filler, restrikes common tones, sits an octave over the walk on single beats (~25 beats; 28% of its notes) | MINE, PRE-EXISTING: single octave beats were 27-35% before (the support's role, S3, ruled). Bach's trio upper parts share the bass's pitch class on 6-17% of beats, so Bach precedent does NOT cover it: OPEN |
| the support's octaves with a LEAD reached through a 16th (Dm 5 bars 6, 16, 34, 35, 42) | MINE, PRE-EXISTING (the support is byte-identical but for its openings): the support's quarter grid reads a lead's 16th move as the parallel's "previous" vertical. OPEN |
| bar 6 (Dm 5) F2-G#2 augmented second in the walk; bar 28 (C 4) the support's hidden octave | MINE, PRE-EXISTING (byte-identical bars before TC4) |
| the leads' unisons and collisions, flickering lead, the soprano's peak, copied bars, the alto's 14th, tritone leaps | INHERITED (the duetto core, byte for byte) |
| no breath, no interior cadence | INHERITED (`continuous_flow: true`) |

Neither the beat-to-beat walk/support octaves nor the opening false relations are named any more; Bob reads "few
move into the octave in parallel". No named fault was introduced by TC4. TC4b and TC4c land DARK with the genre (no
render: Bob's verdict stands on the piece).

## 10. TC5 -- the operator's go-ahead on both remaining accompaniment faults (2026-10-04)

His ruling, after S9.5: *"go ahead, both, support first"* -- the new basis for the walk (S9.5's seat plan) and the
support's role. TC5a the support, then TC5b the walk.

### 10.1 TC5a -- the support supplies what the bass lacks

Measured on the TC4 tree (8 pieces): the support sounds the walk's pitch class on 25-31% of its attacks (Bach's trio
upper parts: the bass's on 6-17% of beats); it doubles a lead in octaves on two consecutive beats, a lead's 16th
between them, on 0-4.3% of beat pairs (Bach 0-3%; Bob's Dm 5 bars 6, 16, 34, 35, 42); it rests 1-5 beats a piece
(Bob: "a wind part with nowhere to breathe"); C 3 strikes one pitch three times running in 3 places.

Root: the support picks ANY chord member (a hard chord tone), so it lands on the bass's root a third of the time --
thoroughbass's right hand plays the figures OVER the bass (the 3 and 5 of a 5/3), never the bass's own note as its one
line. Its beat-to-beat octaves with a lead are W4's beat octave on a one-attack-per-beat grid, which the consecutive
parallel veto reads against the lead's 16th just before the beat.

Design (all in `src/accompany` but one generalisation of TC4b's keyword):
1. **The support never sounds its slot's root** (`Voicing.complements`): the root's degree joins every attack's
   forbidden set, and a knot's seat skips it (third, then fifth). The walk owns the root.
2. **The beat octave on the support's grid**: `beat_octaves` becomes, per position, how many positions back the
   previous beat lies (2 for the walk's 8ths, 1 for the support's beats, 0 none); the cost and its reading are TC4b's.
3. **A breath at each joint**: the support is silent on the last beat of every key area (the core's key changes, the
   piece's joints), voice-led through as its other rests are.

Registered prediction: the support moves on most attacks and the walk re-solves under it (>= 20% of notes moved; the
leads byte-identical); the support on the walk's pitch class 25-31% -> 5-15% (only where the walk passes through the
third or fifth on a beat); support/lead beat octaves -> <= 1%; rests +1 per key area (5-8 a piece); 0 errors and the
same 8 seeds composing. Must NOT appear: a support root on any attack; a triple strike; new walk/support unisons or
crossings; a refused seed (two members stay for every triad; a slot whose third and fifth are both false relations
would refuse loudly).

**Measured: REFUTED, reverted (never landed).** 5 more seeds refused (C 2, C 4, Dm 4, Dm 7: "no accompany.support line
solves"; Dm 1: the breath silenced the support's only attack before the walk's first onset, "voice silent at 1"). On the
3 that composed, the support still sounded the walk's pitch class on 27-34% of its attacks (predicted 5-15%). The
prediction's arithmetic was wrong: the walk sits on the chord's third or fifth on about half its beats, so a support
confined to the third and fifth meets it there as often as before; and two members, after the false relations, the
lead parallels and the no-third-strike rule, empty the support's column. The support's octaves with the walk need the
two lines solved against each other beat by beat, not a member taken away from one of them. Left open, carried to his
next ruling with S9.5's support rows.

### 10.2 TC5b -- the walk's own grammar (registered before code)

Measured on the TC4 tree against Bach's 15 fast trio basses:

| measure | ours | Bach |
|---|---|---|
| intervals, diatonic steps: 1 / 2 / 3 / 4 / 5 / 6 / octave | .80 / .09 / .036 / .031 / .015 / .003 / .003 | .49 / .16 / .10 / .07 / .03 / .02 / .076 |
| (Bach's inventions, the line `step_costs` were tuned on) | | .63 / .19 / .06 / .04 / .03 / .02 / .021 |
| the bass returns to the same pitch on the next beat (one 8th between) | 35-42% | 0-22%, median 13% (525/3 40%) |
| at the harmony seat (each half bar / bar): continues the previous direction | 24-38% | 30-51% |
| octave leaps between seats | 0-4% | 2-14% |

Root (Bob's "three-note turn opening half the bars", "rocking", "notes that fill"): the walk is priced as an INVENTION
MELODY -- `step_costs` 0 / 1.5 / 5 / 8 / 12 / 20 / 25 for a second .. an octave -- and its harmony-change pull is a
soft target on the root NEAREST ONE FIXED ANCHOR (5/step: an octave leap at the harmony costs 25 + 35). So within a
harmony the cheapest line steps away and back, and it can never take the root in the other octave. Bach's bass leaps
a fourth or more on a quarter of its notes and an octave on 8%: at the harmony.

Design (all reads of the free-line solve; the leads and the support are untouched):
1. **The root at every harmony change, in the octave the line chooses** (`Voicing.roots`): where a harmony begins, the
   walk's forbidden set is every degree but the root's (a hard root, the bass's root-position floor, Bob's "cadences
   have no floor"), and the soft pull to one anchored octave is dropped. The solve's FRAME is unchanged (the seats'
   span +-2 steps, as today), so the register stays the drawn home's.
2. **A bass's interval prices** (`Voicing.step_costs`): each interval's cost is the invention cost scaled by how rare
   Bach makes it in the trio bass relative to the invention line, `cost_k * ln(p1/pk)_bass / ln(p1/pk)_inventions`:
   a third 1.5 -> 1.35, a fourth 5 -> 3.3, a fifth 8 -> 5.6, a sixth 12 -> 11.3, a seventh 20 -> 19.1, an octave 25 ->
   13.7 (the repeat's 15 unchanged).

Registered prediction (8 pieces): only the walk moves (>= 15% of notes; leads and support byte-identical); steps .80
-> .55-.68; leaps >= 5 semitones 5-11% -> 12-25%; octaves .003 -> .02-.06; same pitch on the next beat 35-42% -> 15-28%;
continuation at the seats -> 32-45%; octave leaps between seats -> 3-10%; span16 8-11 -> 11-15; every harmony change on
its root; TC4b's beat octaves stay <= 1%. Must NOT appear: an error; a refused seed (a root a lead contradicts would
refuse loudly -- none expected); walk/support unisons or crossings above TC4's 0-1; sevenths more than 0-2 a piece.

**Measured: REFUTED, reverted (never landed).** 0 errors, the same 8 seeds, only the walk moved (14.6%). Toward Bach:
leaps >= 5 semitones 5-11% -> 14-19%; two-bar windows inside a fifth 9-25% -> 0-10% (Bach 0-8%); span16 -> 10-12; the
same pitch on the next beat 35-42% -> 24-38%. Missed: steps only .80 -> .71; octaves .009 (predicted .02-.06);
continuation at the seats unchanged (24-38%); octave leaps between seats 0-2%. And two follow-on faults: the walk's
SEVENTHS rose to 0-7 a piece (C 4 7, Dm 4 6), and its beat octaves with the support came back to 1.1-2.6%.

Diagnosis: the hard root was taken in the octave the line chose, but only inside the old FRAME (the seats nearest one
anchor, +-2 steps -- about a ninth). Where the root's near octave lies outside it, the walk must leap a seventh to the
other; and no octave leap fits inside a ninth with room to approach it. TC2b changed the frame alone (the pull still
held the walk), TC5b changed the pull alone (the frame still held it): the two are one mechanism, and the next design
would change both at once (Bach's bass frame, home -8/+6, with the hard root and the bass prices). That is a third
design on this fault after the hard stop -- not built without his word.

## 8. What else moved, and what did not

Identity screen, pristine HEAD against the change, same seeds: duetto C 1 and Dm 2, sinfonia Am 1, fugue4 C 2 and Dm 3,
canon_fifth_accompanied C 1 and trio_sonata C 1 are byte-identical; invention C 3 refuses on both trees. Pre-existing on
master and untouched here: `development_ruler_test[fugue4]` (an entry fusion at seed 1000) and
`solo_line_engines_test`'s build_spans hook (its stub passes no `register_frame`).

The balance (C 4 performed, `measure_consort_balance --consort florence_continuo`): the leads at -1.3 / 0.0 dB, the
support -2.8, the walking bass -3.9 against the patch mean -- the leads forward of the continuo. The temperament
certificate is written (`data/tuning/certificates/florence_continuo.yaml`).

## 11. DELETED (2026-10-07)

Parked by the operator 2026-10-04 and listed for deletion by the constraints survey (S4: "only reader is
`driver.py`"); his approval is the survey's S5 item 8. Deleted on branch `s/episode-rut`:

- **the stage:** `src/accompany/accompany_stage.py` (`accompany_parts`) and its hook in `driver.compose`;
  `accompany_producers.py` (the walk and the support); `accompany_grids.support_grid`;
- **the formation key:** a part's `accompany:` producer (`PartSpec.accompany`, `constants_formation.ACCOMPANY_*`,
  `formation_rules._accompany`) and the `eligible_ruling` that let `eligible` be shorter. `formation_rules` now refuses
  a part outside `eligible`, since nothing would compose it;
- **the data:** `data/genres/trio_continuo.yaml`, `data/formations/trio_continuo.yaml`,
  `data/consorts/florence_continuo.yaml` and its temperament certificate; the guide's rows
  (`tools/composition_guide`, rebuilt);
- **the tests** that exercised only the stage, the support or the key. The generic subset rules
  (`common/imitative_parts`, `episode_planner_schedule.carrier_texture`) keep their tests on a hand-built formation
  (`consort_4` / `florence` cut to two eligible parts).

**Kept, because the partite reads them:** `accompany_frame.py`, `accompany_line.py`, `accompany_grids.walk_grid`
(`composition_model/cantus_variation_render.py`, `cantus_joint`, `cantus_ties`, `cantus_answer_rhythm`), the solver
keywords `beat_octaves`, `hard_chord_tones`, `forbidden_degrees`, `forbid_figure_loops`, and the `thematic_voices`
brief plumbing (equal to `voice_count` on every shipped formation now). `free_repeats` is kept by the brief that
ordered the deletion though it now has no caller (the support was its only one).

Before deleting, the same day's ruling turned the stage's two refusal sites into costs (survey S7): on HEAD,
trio_continuo C/1007 of seeds 1000-1015 was refused by the episode's part-fault emit gate; on the softened branch it
composed, its collision priced and traced, and showed 2 `range` errors (bars 15, 19) the refusal had hidden.
