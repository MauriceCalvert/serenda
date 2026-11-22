# Whole-movement grammar audit

This is the fixed-metre measurement record. See [Automatic analyser](automatic_analyser.md)
for the follow-up profile and its movement verdicts.

Freeze the scope before running the audit. The first profile has one metre per movement,
fixed transformations of named material, and a finite independent note vocabulary of
scalar runs, arpeggios, repeated notes and alternating neighbours. Recurring figures with six
or more attacks can supply a model when a separate occurrence matches its timing and pitch
intervals exactly. The corpus coordinates
are attack times and MIDI pitches. Gates support explicit sounding relationships where the
source warrants them. This profile is an executable target for the audit.

Predictions

- Named material and the constructed local vocabulary will prove more of BWV 772 and
  BWV 847 than the earlier witness inventory. An unexplained voice passage must stay
  visible even if the other voice has a completely checked statement at the same time.
- A named structural witness can constrain an already constructed passage. A successful
  sonority or overlap assertion cannot silently take ownership of its notes.
- A sounding, metrically explicit change in a movement is a counterexample to the
  one-metre profile. An initial unknown metre followed by the first known signature is
  insufficient evidence of a change.
- Failed fitting within the declared bounds supplies an unresolved verdict. Report the
  smallest failing coordinate and the bounds. A proved counterexample supplies its
  evidence and the precise rule it exceeds.

All jobs use the canonical preferred score and run offline. This work changes analysis
only.

The focal pass also checks complete opening counterpoint where possible, and constructs
the final chord across parts. The Invention's upper notes roll on exact subdivisions.
The fugue keeps the already established pedal through its last C-major chord. Both
continuations are checked using the canonical attack and release evidence.

## Derivation and verdicts

The local cells range from 4 to 16 attacks. The recurrence search tries lengths from 6 to
16 attacks using the earliest matching model and its longest admissible image. A repeated
model stays distinct from hand-named source material. The partition takes at most one
operation per attack. Named transforms can contribute a target only after their source
attacks have a construction. Sonority and sounding checks supply corroborating evidence.
An explicit chord voicing can supply a construction if it predicts all attacks and any
declared MIDI pedal release.

A verified movement requires a complete attack partition and passing declared
whole-movement relationships. A fixed-clock counterexample takes precedence when the
evidence proves it, including in movements with unrelated source limitations.
Insufficient source evidence means a required source fact is missing. This includes an
unknown initial metre or a doubtful gate on which a declared relation depends. Every
remaining case is unresolved within the stated bounds.

## Results

After the initial derivation and candidate review, both focal verdicts remained
unresolved. BWV 772 derives 399 of 478 attacks. The opening accompaniment now has a
complete recurrence in the dominant, and the final four attacks come from the chord
voicing. Its first residual is the upper D5 on the downbeat of bar 2, between the preceding
C5 and the G4 that starts the next entry. The current construction needs a connector
that reads both neighbours.

BWV 847 derives 627 of 751 attacks. The initial subject, the answer with its accompanying
line, and the first three-part entry are covered at attack level. Its first residual is
D5 at bar 6 beat 3.5. The scalar C5–D5–E-flat5–F5 line has eighth, sixteenth and sixteenth
attack intervals and its final F carries into the next entry. A uniform-rate step cell
does not explain that fit. These examples identify the remaining work. They do not prove
a universal grammar limit.

The 24-worker run returned one verdict per preferred movement.

| Population | Verified | Confirmed grammar gap | Insufficient source evidence | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| 1,318 preferred Bach movements | 0 | 67 | 29 | 1,222 |
| 1,338 including BWV Anh | 0 | 67 | 31 | 1,240 |

The 67 movements have 208 counterexamples to a single metre for a complete movement.
Each example supplies the exact transition and nearby attacks in both active spans.
In BWV 1011/1 the cello prelude moves from 4/4 to 3/8 at the start of the corpus bar 27,
after G3 at offset 415/16 and before G2 at offset 26. This calls for metre as local span
context over a shared exact time axis. A change of metre need not create another attack
for a note that is already sounding. The source MIDI's time-signature event is at tick
39,936 with 384 ticks per quarter note.

The counts and counterexamples describe the fixed-metre audit profile. They say which
observed requirement exceeds it. Other features found by the detectors, such as
transposed figures at twice the attack rate, remain candidates until an independent
relationship or a profile rule verifies the relevant claim.

All 208 incoming signatures in the report also matched their source MIDI event at its
exact tick, with each inspected file's SHA-256 matching the corpus record. The preceding
signature matched directly in 192 examples. In the remaining 16, it matched after omitting
a numerator-one pickup marker, as the canonical reader does.
