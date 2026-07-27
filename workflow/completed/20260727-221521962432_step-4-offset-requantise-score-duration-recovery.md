## 2026-07-27 (22:15) — Step 4: offset requantise + score-duration recovery (D7/D8/D9)

Requantisation spec Step 4, built against the design the operator ruled after the S3.6 halt.

## The design that landed

Two axes, two granularity rules (D7), because their error structures differ:

- **Offsets** -- `requantise.py`. Exact rational recognition from `rawOffset`, whole-piece
  per D3, skipping the flagged set. 764 pieces, **642,130 offsets corrected**.
- **Durations** -- `durations.py` + pure `duration_recover.py`. `rawDuration` is a GATE TIME,
  so the score's duration is the INTER-ONSET INTERVAL where the note fills its span, and the
  gate serves only to reveal a following rest (D8). Four branches: fill / rest / F1 final
  sonority / F2 voice-drops-out. `Duration <= IOI` holds by construction, which eliminates
  the 0.53% overrun class that condemned gate-only recovery.

`provenance.py` now tests **onsets only**. Testing `rawDuration` against the grid was
measuring nothing: a gate time sits on the grid whenever the sequencer's tick does (1/192 and
1/480 both divide 3840). Dropping it moved coarse-exact 851 -> 869 and flagged 8 -> 6; the two
released pieces were never damaged, they had been condemned by their gate times.

`rational.py` holds the pure core -- grid recognition plus the notated-value vocabulary
(plain, dotted, triplet; NO double dots, since S2.2's double-dotted eighths were a gate
artefact). Standard library only, policy passed in, per S5.2b. Packaging boundary stays shut.

## D9 -- the 2% doubt budget, operator-ruled

No piece recovers 100% of its durations -- all 882 carry at least one questionable note --
so all-or-nothing yields nothing. A piece at or below 2% questionable has its Duration column
rewritten ENTIRELY; above 2% it keeps the binary ladder untouched. Whole-piece semantics
survive; the error inside a rewritten piece is bounded. Every questionable note carries
`tNote.durationDoubt`, so the residue is declared -- the status quo is not clean but
*uniformly wrong and unmarked* (S2.2), so a consumer ignoring the flag is no worse off.

## Measured (copy of the current bach_clean.db, 9.6s over 1.04M notes)

    provenance  882 scanned, 869 coarse, 7 fine-rescued, 6 flagged
    requantise  764 pieces, 642,130 offsets changed
    durations   599 rewritten, 165 over budget, 4,634 doubtful notes (0.72%)

599/764 eligible = **78.4%**, ahead of the 71.5% D9 predicted before the F1/F2 final-note
rules existed. Both new certify gates PASS: offset round-trip, and Duration <= IOI.

Vocabulary, previously seven binary values: 1/16 (42.8%), 1/8, 1/4, 1/32, **3/16 dotted-8th
10,687**, 1/2, **3/8 dotted-quarter 8,308**, 3/32, **1/24 and 1/12 triplets 10,798/10,857**,
dotted half 2,537. **Acceptance criterion 1 met.**

Counts understate the real build: the measured artefact carries 113 stale `bar_unreliable`
pieces from before `67a01a3` (a current build has 5), so ~110 more pieces become eligible.
Step 6's rebuild gives the true figure.

## Two bugs found and fixed during verification

- `duration_recover` scanned forward per note for the next onset -- quadratic, and on a
  6,000-note voice the difference between milliseconds and minutes. Replaced with one
  backward sweep.
- `p7_certify`'s `Duration <= IOI` gate was a correlated SQL join over 1M notes with no
  index; it did not terminate. Rewritten as a streamed per-voice check (1.0s).

## Incident

A killed probe process still held a scratch COPY of bach_clean.db when I re-copied over it,
corrupting the copy ("database disk image is malformed"). The SOURCE was verified intact
immediately -- integrity_check ok, 882 pieces, 1,040,073 notes, original binary ladder, mtime
unchanged. D6 held: nothing ever wrote to the source. Scratch copies deleted.

## Tests

`bach_clean_durations_test.py` (7 checks) + `bach_clean_requantise_test.py` (5), each with
reject fixtures for a specific wrong implementation: gate-trusting recovery (returns 11/192),
IOI-always recovery (swallows a real rest), missing IOI cap (sounds past the next onset),
F1-with-delta (over-extends the un-gated final), and an over-budget piece that must be left
ENTIRELY alone. Two fixture bugs found and fixed while writing them -- `delta` is the MODAL
gap, so a fixture needs enough legato pairs or the rest itself gets elected as the file's
articulation constant.

gestures 73 passed; analysis 118 passed/17 skipped; lawcheck clean; validate 189 valid.
No `src/` change, so no composition and no Bob/Chaz gate. Corpus NOT rebuilt -- Step 6.
