# checker

The **hard-fault gate** over a finished piece. Not a taste judgement — a falsifiable check
that the notes do not break a law. Each rule is its own module with its own fixtures, so a
check that has never rejected anything is visibly untested.

**The piece checker**

- `piece_checker.py` — the driver; `piece_checker_faults.py` its domain records (fault, span,
  vertical pair); `piece_checker_timeline.py` the voice-timeline primitives;
  `piece_checker_applicator.py` the simultaneous-pair applicator.
- Rules: `piece_checker_parallels.py` (parallel perfects at common offsets),
  `piece_checker_dissonance.py` (unprepared strong-beat dissonance),
  `piece_checker_exposed_seconds.py`, `piece_checker_crossing.py` (persistent voice crossing),
  `piece_checker_chromatic.py` (chromatic warrant and cross-relations),
  `piece_checker_geometry.py` (range and physical leaps),
  `piece_checker_spans.py` (span boundaries and severity assignment),
  `piece_checker_repetition.py` (the literal-repeat hard fault).

**Repetition and plagiarism**

- `repetition.py`, `repetition_scan.py` — the repetition gate: warn before an audition when a
  piece collapses into a literal loop. An identical note-set recurring three or more times is
  an error, not a texture; pedals are exempt.
- `interval_ngram.py`, `figuration_whitelist.py`, `note_stream_reader.py` — the plagiarism
  gate: interval n-grams against the corpus, with the figuration machinery whitelisted so
  shared idiom is not mistaken for copying.

## Outputs

A list of faults with spans and severities — the acceptance verdict on a composed piece, and
the warning surface before an audition.
