# fugue4: interior cadences and the close (design + prediction, step 6 of nvoice_remaining)

Session nvoice-remaining, 2026-10-03. One attempt.

## 1. Evidence (listeners)

- Bob, Dm 3 bar 24 (lane C's reads too): a DOUBLED LEADING TONE at the interior cadence.
- Lane C's notes: the stamp's held supports all release together -- "vary their release".
- Weak finals: a V6-I approach (C 6), "the closing stretto smeared over a held inner note", "the leading note leaps
  away", parallel octaves at the end (C 3).

## 2. Measured

J. S. Bach, 19 four-voice WTC fugues (canonical.db; scratchpad `closes.py`):
- The close carries no long pedal: the longest held/repeated bass pitch class in the last 8 bars is 0.5-1.6 bars
  (median 1.0 -- the final tonic itself). The outside critique's "no pedal" is NOT Bach's norm: no pedal is built.
- The last 4 bars sound 2.9-4.0 parts per 16th (mean 3.5).
- The leading tone in two parts at once anywhere in the bar before an authentic cadence: 4 of 48 cadences.

Ours, the landed tree (master 7c881a017; fugue4 C 1-3, Dm 3, Dm 5; scratchpad `stamp_measure.py`):
- Interior cadences: the leading tone doubled in 6 of 10 (each time a free SUPPORT holding V's third while the
  stamp's own top reaches the leading tone later in the span: C 1 b16, C 2 b28, C 3 b24, Dm 3 b24, Dm 5 b15, b29).
- Interior cadences: in 10 of 10 every part sounding at the arrival releases on the same 16th (beat 4.5 of the
  stamp's last bar) -- a three- or four-part halt before the next bar.
- Finals (the appended retrieved Bach close): 1 of 5 doubles the leading tone (C 3 bar 31, soprano B4 / alto B3) and
  its top leading tone leaps to E5. The close is Bach's own writing, reduced; not touched here (section 4).

## 3. Root

1. `weave_stamp._chord_support` prefers the chord's THIRD and reads only the parts sounding at the bass note's ONSET:
   on V the third is the leading tone, and a stamp part that sounds it later in the span is not seen.
2. Each support takes its bass note's duration: the supports, the bass and the stamp's top all end together.
3. The finals: TBD (the woven body's last bar against the appended retrieved close -- measure first).

## 4. Design

1. (REVISED in revision b, section 7.) `weave_stamp_chord.chord_support`: a support never takes the key's leading tone (`_scale(key)[6]`) when another
   part sounds it ANYWHERE in the support's span [onset, onset + duration) -- the stamp's own clausula included.
2. (WITHDRAWN in revision b, section 7.) Over the stamp's LAST bass note the UPPER free part (`parts.order`, top first) holds its support to the stamp's
   end when that stays gate-clean (else it releases with the bass, as today); every other free part releases with
   the bass. The arrival then thins (the stamp's two parts and the lower supports breathe) rather than halting.
3. The finals are not touched: the close is retrieved Bach writing, and the C 3 doubling is in it. If Bob names the
   close at this step's gate it is analysed against its Bach source.
4. The support code moves to `weave/weave_stamp_chord.py` (M008); `STAMP_ROLE` lives there and `weave_stamp`
   re-exports it.

What this does not address: a doubled leading tone in the WOVEN parts entering the stamp (none measured); the
final close.

## 5. Prediction (written before the confirming compose)

- fugue4 C 1-3, Dm 3, Dm 5: interior leading tone doubled in at most 1 of 10 (from 6); in at most 2 of 10 do all
  parts release on one 16th (from 10); 0 checker errors; each piece's .note first differs at or after its first stamp.
- trio_sonata and organ_trio stamps move the same way (one free part: it holds); sinfonia C 1 (no interior stamp)
  byte-identical.
- Bob (3 fugue4 seeds, blind): no doubled leading tone named at an interior cadence; the interior cadences heard as
  breaths, not halts; no new fault at the stamp bars.
- Hard stops: a seed that composes today refuses; a checker error; Bob names a new fault at a stamp bar.

## 6. Revision a (as designed, after the critique round) -- measured, then refused in part by Bob

The critique's two majors were folded (a seat's released block after its held one; the rest pass never clipping a
support). Confirming compose `D:\q1\nvr\s6\b`: interior leading tone doubled 1 of 10 (was 6); all parts releasing on
one 16th 0 of 10 (was 10); 0 errors; sinfonia C 1 byte-identical. Bob, blind:
- C 1 FIT (narrowly), but its WORST fault was this change: bar 16's dominant a "hollow bare fifth (E3, B3, B4) ... the
  leading note G#4 comes only as a quick off-beat dip in the soprano ... It halts". Excluding the leading tone outright
  took V's third away wherever the clausula touched it in passing.
- C 3 bar 13: the held alto alone through the quaver is "a hiccup, not a breath" (an earlier read praised the full
  breath: lane C's AT). Dm 5 bar 15 "breathes ... acceptable", bar 29 "hollow" (the same missing third).
So the HOLD is withdrawn (no read supports it) and the leading-tone rule revised.

## 7. Revision b (built)

- A support takes the leading tone only when no other part sounds it at the bass note's ONSET, and LEAVES it -- for
  the nearest other tone of the chord, gate-clean, else a rest -- where another part reaches it later in the span: V
  keeps its third on its downbeat and the leading tone never sounds in two parts at once.
- No hold; the stamp yields one block per seat as before; the rest pass is untouched.

Confirming compose `D:\q1\nvr\s6\c`: interior leading tone doubled 1 of 10 (the residue, Dm 3 bar 23, is in moving
parts at the stamp's first bar, not a support); every dominant keeps its third (C 1 b16 G#3 -> B3 at the soprano's
G#4; Dm 3 b24 B3 -> D4; Dm 5 b29 E4 -> G4); 0 checker errors in all nine pieces; sinfonia C 1 byte-identical.
