## 2026-09-18 (00:43) — #0481 fixed at the draw: an unseatable Bach final is refused, and the span-work audition delivered

## #0481 -- root cause, and what the finding got wrong

All 122 range errors are in the two-bar APPENDED CLOSE, not in a body episode. The finding's own
diagnosis ("an episode's figuration", fix in `episode_planner_octaves") and its "above the planned
apex" clause are both wrong and are corrected IN the finding: the register frame plans TACET over
the appended close, so it states no apex there.

The cause: a retrieved Bach final is transposed by a pitch-class delta and then moved by WHOLE
OCTAVES only -- it must be, or the key changes and a two-voice frame's rigid spacing breaks. Its
seats are a LATTICE. `draw_retrieved_final` took (mode, metre, subdivision, variant, voice_count)
and NO compass, so it could draw a final no lattice point fits; the renderer then did its best and
left the overflow for the checker. Two shapes: BWV 595's two landing lines span 53 semitones
between them (inside a 60-semitone harpsichord, one octave down puts the bass under F1 and where it
stands the soprano sounds G6 over an F6 ceiling); BWV 636's inner line sits ONE semitone under the
bass recorder's F3 floor and an octave up clears E5.

## The fix

`cadence/finals_seat.py` -- the one statement of where a final sits: the piece's tonic + its voices'
compasses (`Scoring.voice_compass`, the bound the checker gates on), giving the contiguous BAND of
whole-octave shifts that hold every line in compass. The DRAW filters on it (`FinalSeat.admits`, a
reject beside STAMPABILITY/FIT/LANDING) and walks on to the next real Bach final -- D008, nothing
transposed afterwards; L030, never a degrade. The RENDERER makes its own musical choice exactly as
before (gather target, else the 0316 floor-seat, with the per-hand floor/ceiling safeties) and
CLAMPS it into that band. `final_coverage.final_drawable` + `metre_palette` take the seat too, so
the metre draw keeps PREVENTING rather than detecting (D010); both the resolver and the driver now
build their Scoring from one builder, `driver_scoring.scoring_for`.

The safeties are NOT the band, and conflating them was my one real coding error this session --
caught by `close_handover_register_test`'s 0316 fixture. On a keyboard the hands share one body, so
the band's floor is the instrument's (29) while 0316 reads the right hand's own (53).

## Measurement first, then one confirming compose

Over the whole vocabulary, every metre, all 24 keys: the seat filter removes at most ONE final from
any pool and empties five (metre, key) pools in all -- every one a 3-voice draw into the sinfonia
trio's 23-semitone inner recorder at 6/8 or 12/8, metres the sinfonia never draws. It is because it
CAN empty a pool that `final_drawable` had to take it.

The same measurement predicted, seed by seed, which pieces would change: invention/duetto G seeds
1002/1008/1009 (BWV 595 -> 794) and sinfonia Am seeds 1001/1004-1009 (BWV 636 -> 945). The 200-seed
re-compose confirms it EXACTLY: 16 pieces changed, those 16 and no others, 176 byte-identical.
122 range errors -> 0; the other error classes are unchanged to the count (1 literal_repeat,
8 span_boundary, 24 unwarranted_chromatic). No follow-on fault.

ONE prediction missed: I said the 16 changed pieces would keep a byte-identical BODY. Bars 1-34 are;
bar 35 beat 4 and bar 36 move by an octave. The driver renders cadence stamps AHEAD of the episodes,
so the last episode's directed free tail follows the new close through the #0008 end-side seam
contract. Not a defect -- the handover doing its job; on the repro it lands the close on the frame's
gather target (bar 37 v0 median 67 vs target 66) where the old close resolved at 79.

## The 200-seed set, before the span work vs after

                     refused        error-clean      errors
  canon              0  ->  0       40 -> 40          0 ->  0
  duetto             7  ->  2       29 -> 28          4 -> 12
  invention 1-bar    0  ->  2       29 -> 29         13 -> 11
  invention 2-bar    2  ->  4       30 -> 26         10 -> 10
  sinfonia          13  ->  0       27 -> 40          0 ->  0
  total             22  ->  8      155 -> 163

## The audition, delivered to d:\downloads\serenda\sg_span

6 before/after pairs (3 sinfonia, invention 1-bar + 2-bar, 1 duetto), flac + mid, Werckmeister III
at A4=415, composed on each genre's own consort, SOUND and .mid programs forced to harpsichord.
Every one of the twelve error-clean on both sides; none touched by #0481, so the ear hears the span
work alone. Temperament verified on a render (`measure_temperament`: IN TEMPERAMENT).

MEASURED, the change in one column: EVERY voice of EVERY pair comes out in a NARROWER realised span
than before (sinfonia G: 26/22/22 -> 19/15/19 semitones), and five of six carry MORE notes inside
it. Busier lines that roam less far. That is the trade the operator's ear prices.

## Blind Bob: 7 of 8 reports in, 7 NOT FIT -- and the same faults on BOTH sides

Bob read 8 pieces isolated (.note only, order swapped, no context). Sinfonia before AND after: the
inner voice is "a sustain pad wearing a voice's clothes" -- two notes a bar, often doubling the lead
at the octave or unison -- plus no modulation and no dominant answer. Invention before AND after:
wholesale literal repetition, one accidental in the piece, the ceiling reached in the first bars.

The span work does not move his verdict, and the objective count says why: the inner voice's
two-notes-a-bar bars are 19->18, 19->18, 29->26 of 33/33/41 -- essentially untouched. His binding
fault is #411 (the woven sinfonia is tonally static, open, HIGH), which this work never claimed to
reach. What the change DID move is the span, measurably, in every voice of every pair.

## Also

`data/rules/cs_weights.yaml` has no reader at all (its loader died with the old countersubject
engine; no module names any of its three keys). `data/rules/_readme.md` listed it as WIRED -- the
same defect the sg_tunables audit cleared. The readme now says DEAD and why; the FILE is kept
pending an operator ruling on deleting it. Noted in passing: its magnitude constant's shape lives on
as `sg_constants_tables.STRONG_BEAT_DISSONANCE_CLASS_WEIGHTS`, whose own liveness is unanswered.

Not committed -- awaiting approval.
