# trio_continuo -- two intertwined leads over a continuo (2026-10-03)

**Status: BUILT (TC1 and TC2 together), landed DARK -- Bob refused it (S7); two accompaniment faults open.** Operator 2026-10-03, after `fugue4` on the new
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
| **the viol wriggles inside a fifth, no direction (G2-E3)** | MINE | **OPEN** -- root: the walk's solve FRAME is its root targets' span +- 2 steps (the canon's rule, `canon_free_line._RANGE_MARGIN`), and every root is seated nearest one anchor, so the frame collapses to about a seventh; Bach's trio bass spans about two octaves (36-62). The cure is a frame from Bach's bass range, not a margin: the next stage's first item |
| **the bass recorder doubles the viol in octaves on the beat** (bars 8-9, 37) | MINE | **OPEN** -- the support's seat is the third, but its hard chord tones admit the root, and the walk's solve sees the support only position by position, never a beat-to-beat octave |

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

## 8. What else moved, and what did not

Identity screen, pristine HEAD against the change, same seeds: duetto C 1 and Dm 2, sinfonia Am 1, fugue4 C 2 and Dm 3,
canon_fifth_accompanied C 1 and trio_sonata C 1 are byte-identical; invention C 3 refuses on both trees. Pre-existing on
master and untouched here: `development_ruler_test[fugue4]` (an entry fusion at seed 1000) and
`solo_line_engines_test`'s build_spans hook (its stub passes no `register_frame`).

The balance (C 4 performed, `measure_consort_balance --consort florence_continuo`): the leads at -1.3 / 0.0 dB, the
support -2.8, the walking bass -3.9 against the patch mean -- the leads forward of the continuo. The temperament
certificate is written (`data/tuning/certificates/florence_continuo.yaml`).
