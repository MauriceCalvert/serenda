## 2026-08-01 (05:25) — DETECT reads the anchored home key; the precedence now exists once

#0232 CLOSED. DETECT reads the corpus's anchored home key instead of guessing it, and the
precedence now exists exactly ONCE -- new analysis/io/corpus_key.stated_key, catalogue first,
Tier-2 opening area second, None where the corpus states nothing. gesture_regions was the
SECOND implementation of the same precedence and now delegates to it (A007).

Measured over the same 77 movements, before and after: precision vs tKeyArea 0.691 -> 0.847
(the clean-home reference was 0.805), key agreement 55.3% -> 67.0%, false positives 63 -> 17.
The artefact bucket this finding identified -- 'parallel minor of a major home', 47 bars -- is
down to 2. Recall falls 0.059 -> 0.039, the reported cost of removing false positives, not
tuned away.

THE FINDING'S BLAST RADIUS WAS OVERSTATED, and my own text said so wrongly. device_labels.deg
is chromatic distance from the tonic and takes NO mode argument, so a MODE-only re-key -- 10 of
the 17 -- changes not one degree token, only the header's mode word, which only detect_modulate
reads. Just the 7 TONIC changes re-spell anything. Measured radius: three device labels move,
zero figure labels. Still HIGH, but concentrated in the detectors that read the tonic as an
absolute rather than smeared everywhere.

A second defect fixed on the way: gesture_regions was LEAKING -- its Tier-2 leg was restricted
to the slice but never to the two-actuator set, so piece_tonics returned 1,234 movements where
the region is 284, making its own docstring false. Output-identical (zero of the 950 extra
yield a vector), and the delegation removed it.

The DB-free .txt route is untouched, which the fix required: it reads the key from the decorated
header and never opens a connection, so detect_eval still works with no corpus.

191 analysis checks. Reject fixture 1 proven to fail un-fixed across five checks including the
degree tokens themselves. Reject fixture 2 CANNOT fail against un-fixed code by construction
(code that always guesses passes every 'must still guess' assertion) so it was falsified against
a plausible WRONG fix instead, and that limit is written into the test rather than implied.
