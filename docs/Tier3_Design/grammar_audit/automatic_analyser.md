# Automatic corpus analyser

The automatic profile fits the preferred movements in the canonical Bach corpus. It constructs
candidate attacks from bounded musical operations, then reconciles their exact pitches, actuator
ordinals, and whole-note coordinates with the source. It can run with the existing hand-authored
witnesses or entirely without them. The fixed-metre profile remains available for reproducing
the earlier audit.

## Run

From the main checkout in PowerShell:

```powershell
.venv\Scripts\python.exe tools\analysis\audit_grammar.py --automatic --numbers 772 847 --witnesses-only --no-witnesses --json output\grammar-audit\automatic-blind-focal.json
.venv\Scripts\python.exe tools\analysis\audit_grammar.py --automatic --no-witnesses --workers 24 --json output\grammar-audit\automatic-bach.json
```

The first command uses the manifest only to select BWV 772/1 and BWV 847/2. It fits both
movements without declared material or claims. Omit `--no-witnesses` to test those claims
alongside the automatic derivation. Add `--attributed` to include BWV Anh in the corpus run.
An external worktree needs `--corpus D:\projects\serenda\corpus\canonical.db`.

## Executable profile

A movement binds an ordered map of metre declarations and a parallel collection of actuator
streams. The movement has one time origin. A new metre declaration governs its local span
and leaves any earlier attack or concurrent hold at its existing coordinate. Where the opening
signature is absent, later declarations still bind their own spans. A complete movement clock
requires a signature at its origin. An actuator
stream has an ordered partition of attack events. An operation can read a previously bound
event and emit only the attacks it owns. A new construction can use existing attacks on either
side of a passage. A motif return points back to its earlier occurrence.

| Operation family | Inputs | Emitted attacks and references |
| --- | --- | --- |
| Scalar and broken-sonority cells | Initial pitch and time, pitch-class frame, directed steps or chord degrees, attack spacings | Scale runs, mixed-rate runs, turns, repeated pulses, arpeggios and semitone arrivals |
| Motif returns | Earlier figure, destination anchor, register or scale-degree mapping, orientation and rate | Exact transpositions, diatonic changes, contrary motion, half- or double-rate copies. Four-attack periodic figures need at least three separate placements at the same bar phase |
| Vertical sonorities | Chord vocabulary, pitch-class degrees, octave seats and actuator allocation | Measured voicings, rolled chords, and overlapping chord strands. Sounding support retains the supporting attack coordinates |
| Connections and articulations | Independently fitted neighbours, trusted sounding support or an established pitch, and bounded spacing | Step and leap connectors, chord-tone connectors, octave transfers, doublings, reattacks and pitch handoffs |
| Shared anchors | An already fitted musical shape and attacks assigned to other operations | Its contiguous uncovered span, with the shared attacks recorded as dependencies |

The fitter chooses an exact non-overlapping attack partition where available. It proposes new
relations around independently bound events while coverage increases. A separate attestation
checks the attack multiset, the metre map and the presence of declared attack dependencies.
Optional manifest claims are checked against their own evidence. The report includes one
exclusive verdict per movement, the derived and witnessed counts, an example for each selected
operation, and unresolved coordinates by actuator. The operation examples are a sample of the
partition. A part can contribute to the derived count in an unresolved movement.

A `verified` verdict establishes the complete attack surface within this vocabulary. The profile
only checks releases where a construction or a witness needs trustworthy sounding evidence.
It provides a bounded derivation and leaves score duration, ties, performance articulation,
internal voice identity, and rhetorical form to further evidence. Compose does not read the audit.

## Evidence

Both focal movements verify without hand-authored witnesses. BWV 772 derives 478 of 478 attacks
and BWV 847/2 derives 751 of 751. With witnesses enabled, relationships touch 237 and 296 attacks
respectively. In BWV 772 bar 22 the bass C2 sounds while E4, G4 and C5 enter at successive
1/96-whole-note offsets. The final C5 attacks at 21 + 3/96. The bass and final C survive
the inner strokes. In BWV 847 bar 6, the rise C5–D5–E♭5–F5 uses one eighth and two sixteenths.

The old profile had 208 confirmed metre conflicts in 67 movements. The local map represents
each of those boundaries without moving its neighbouring attacks. A confirmed gap disappears
from the new report when the bound map contains the exact incoming signature and coordinate.
Thirty-three boundaries are in eight movements with unknown opening metre. Those boundaries
are present in the partial maps and the movements retain an insufficient-source-evidence verdict. For BWV 1011/1, 3/8 begins
at offset 26 after 4/4. The source G3 at 415/16 precedes the change and G2 at 26 begins the new span.
The earlier [fixed-metre audit](whole_movement.md) records the evidence and source provenance.

The BWV 1011 Sarabande also gives a distinct solo example. The opening G3–E♭3–B2 descends
through an augmented sonority and resolves its B2 up a semitone to C3. In bar 2,
C4–A♭3–E3–F3 repeats the device at a new anchor. The same operation constructs both
four-attack passages at eighth-note intervals.

## Corpus results

| Profile | Verified | Confirmed grammar gap | Insufficient source evidence | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| Fixed metre | 0 | 67 | 29 | 1,222 |
| Automatic, without witnesses | 287 | 0 | 37 | 994 |

Each run covers the 1,318 preferred BWV movements with 24 worker processes. The automatic
run derives 2,125,728 of 2,159,188 attacks (98.45%). Of the 994 unresolved movements, 102 have
one unexplained attack, 425 have at most five, and 575 derive at least 99% of their attacks.
All 37 source-evidence verdicts have an unknown opening metre. BWV 540/1 derives 6,570 of
6,581 attacks and BWV 565/1 derives 4,604 of 4,636. The BWV 1011 Sarabande derives 54 of 108.

The automatic passes with witnesses enabled went from 25 fully derived movements after the
first pass to 190 with shared anchors, 203 with varied returns, 250 with ensemble relations,
272 with periodic figures and 283 with rearticulations and handoffs. Broken-chord resolutions
and interior shared anchors brought that pass to 287. The final blind run reaches the same
movement count.

The corpus run still exposes cases that need stronger inference. In BWV 81/1 bar 1, attacks
around the first eighth fall at movement-relative ticks 239, 242 and 246 at 480 ticks per
quarter. A score-level interpretation would have to establish which onsets share a metrical
coordinate while preserving the recorded times. Counts of unparsed attacks do not establish
that a specific musical construction exceeds the grammar.

## Priorities for further vocabulary work

Use the 80/20 rule to prioritize relationships that recur across distinct pieces and
operations that add a general capability, such as binding local metre. For each proposed
addition, compare how many movements it fully explains and how many uncovered attacks it
accounts for. Review the examples to confirm that the same musical relationship explains
the gain. Keep individual residuals in the report as evidence, with full-attack reconciliation
still required for a verified verdict. Rare examples can teach a general requirement, as
when a return constrains material already bound elsewhere in the piece.
