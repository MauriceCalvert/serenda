# Corpus grammar audit

This verifier runs offline against the preferred Bach movements in `corpus/canonical.db`.
It reads pitch and exact attack coordinates by actuator, with the canonical movement's origin.
MIDI releases support claims about what sounds together. Score durations, ties, wording,
tempo, and voice separation need separate evidence. The compose path receives no data from
this tool.

See [Automatic analyser](automatic_analyser.md) for the local-metre profile and current
measurements. [Whole-movement audit](whole_movement.md) records the earlier fixed-metre profile.

The [genre comparison pilot](genre_comparison.md) measures attacks, role changes and
returns across a matched WTC sample, organ and keyboard toccatas, and the invention baseline.
The [blinded holdout](genre_holdout.md) compares the same relational cues against a pulse-only
control on a distinct set of calibration-held-out movements.
The [nine-genre blind test](genre_holdout_expanded.md) adds neighboring genre labels and
compares the original summary with a richer structural feature packet.
The [remaining-corpus blind test](genre_corpus_run.md) scores 38 exact genre labels
and 16 predeclared families. [The frozen protocol](genre_corpus_protocol.md) records the map.
The [catalogue reassessment](genre_catalogue_reassessment.md) checks work-level labels
and distinguishes encoded spans that contain more than one form.
The [movement genre review](movement_genre_coverage.md) records the subsequent additions
and the handling of the combined BWV 582/1 encoding.

## Run

From the main checkout in PowerShell:

```powershell
.venv\Scripts\python.exe tools\analysis\audit_grammar.py --witnesses-only --show-spans
.venv\Scripts\python.exe tools\analysis\audit_grammar.py --automatic --no-witnesses --workers 24 --json output\grammar-audit\automatic-bach.json
```

Omit `--automatic` to reproduce the earlier fixed-metre audit. Add `--attributed` to include
the separately attributed movements. From an external worktree,
pass `--corpus D:\projects\serenda\corpus\canonical.db`. `--numbers 772 847` narrows the
catalogue selection. `--witnesses-only` selects the exact ordinal in the manifest, excluding
the BWV 847 prelude. `--manifest` accepts another version-1 witness file. Add `--no-witnesses` to fit without
using declared material or claims. With `--witnesses-only` it still selects the manifest's
movement ordinals. The JSON includes
one row per movement with an exclusive verdict, the derived attack count, source limitations,
and the evidence for each confirmed grammar gap. The command returns 1 on a witness mismatch
with adequate evidence. A confirmed grammar gap is a report result.

## Evidence and coverage

The checked-in [manifest](../../../data/grammar_audit/witnesses.json) keys its witnesses by
BWV number and movement ordinal. Each entry pins the preferred MIDI hash. Each source and
destination window is `[actuator ordinal, start, stop]` in exact whole-note units relative to
the movement origin. The window is half-open. Transformed attacks are checked as a multiset,
including pitch, time, and duplicates. A witness's evidence counts towards the unique attacks
touched by supported relationships.

The current operations cover exact transposition, diatonic transposition and inversion with
explicit scales, segmented pitch shifts, a position-specific tonal answer, a certified sounding
hold against an onset, and a sonority over an arrival window. An arrival window can collect the
notes of a short roll. The witness owns only its stated pitch-class assertion there.

The excerpt validation predicted the following:

- BWV 540's return agrees through corpus bar 113. Extending the same operation into bar 114 fails.
- BWV 565's echo transposes the moving part while preserving the repeated anchor.
- BWV 772's head inverts at four stated anchors with explicit destination scales. A fixed
  chromatic mirror gives two wrong pitches at the second anchor.
- BWV 847's first answer changes the fourth attack at the fourth while the other attacks
  transpose by a fifth. Its three later parts preserve different things.

The BWV 772 and 847 section maps delimit the entire movements. They report witnessed and
uncovered attacks in each section. An uncovered span is an unresolved explanation. A complete
section map and a collection of exact relationships still leave the task of building a
generative plan for the residual. In a new encoding with a different source hash, the old witness
cannot certify the preferred record.

## Requirements reported by the corpus sweep

The first inventory detects source attacks that require one actuator to carry several notes
at once, overlapping releases after a new attack on the same actuator, explicit changes of
metre, and exact recurring attack patterns at half or double the rate. Each category reports
the number of affected movements and concrete locations. The rate detector requires eight
attacks with at least four pitches and excludes overlapping same-actuator windows. Its claim
concerns attack patterns. Interpreting such a match as an intentional augmentation or
diminution calls for a musical reading.

A detector identifies a fact to account for or a candidate musical relationship. A confirmed
grammar gap needs a reviewed example and a reason the supported operations cannot express it.
An unresolved row or a missing source field supplies neither claim.


The first full-movement pass also exposed a local rhythmic change. In BWV 772 bar 13,
six notes of the opening head are transposed regularly. The terminal note is an octave above
its normal transposition and attacks one sixteenth later. The witness predicts this delay
at the terminal attack only. In BWV 847 bars 22-24, the bass puts half-bar cells from bars
9-10 next to one another and develops them by diatonic sequence. This is separate from the
subject's returns and the revoicing of its countersubjects.


## First corpus run

The 24-worker run read 1,318 preferred movements. It found 76 with an explicit metre
change, 141 with an exact eight-attack shape at half or double the rate, 867 with
simultaneous pitches in an actuator, and 829 where one pitch's MIDI release extends past
a later attack of another pitch in that actuator. These are overlapping populations.

All 56 declared witnesses passed. The two complete timelines have partial symbolic
coverage. BWV 772 has 215 of 478 attacks involved in verified relationships. BWV 847 has
291 of 751. In BWV 772 the first uncovered event is the upper G at bar 1 beat 3, as the
music turns from the statement toward a continuation over the answering part. A complete
plan has to account for that continuing counterline and its ornamented rhythm. In BWV
847 the first extended uncovered span is the episode starting bar 5. Some later episode
bass lines have exact model and sequence witnesses, while accompanying lines and their
joins still need a derivation.

The target of the next design pass is a constructive vocabulary for those continuations.
The audit keeps their residual visible in every section rather than crediting a passage
because it falls inside a named form.
