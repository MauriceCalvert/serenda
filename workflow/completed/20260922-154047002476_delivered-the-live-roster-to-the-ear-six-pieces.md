## 2026-09-22 (15:40) — Delivered the live roster to the ear -- six pieces, all error-clean, first audition since the drain

The operator: "we're stuck in a rut. let me audition to decide." Nothing had reached
`d:\downloads\serenda` all day while sixteen commits moved notes -- the newest there was `canon`
from before the overnight drain began.

DELIVERED, off master `d4898ef2c`, fresh seeds at 2001:

  prelude       C/2001    31 bars, 282 notes, 0 errors, 0 warnings
  prelude       Am/2002   48 bars, 720 notes, 0 errors, 3 warnings
  invention     C/2003    34 bars, 537 notes, 0 errors, 2 warnings
  sinfonia      G/2004    23 bars, 539 notes, 0 errors, 1 warning
  duetto        G/2005    49 bars, 854 notes, 0 errors, 2 warnings
  cello_prelude C/2006    42 bars, 659 notes, 0 errors, 0 warnings

E010 passes on all six -- every one composed error-clean, so every one is fit to audition. Full
seven-file bundle each (flac, mid, human.mid, note, trace, pdf, mxl, brief); the .rpp is removed,
per the runbook.

CONDITIONS. Composed with each genre's OWN consort (the notes) and rendered forced to HARPSICHORD
(the sound), per the 2026-09-04 rule -- except the cello prelude, which is a one-voice solo genre
where a uniform keyboard timbre would destroy the piece's identity, so it is on `cello_solo`. The
sinfonia is 3-voice and the plain `harpsichord` consort binds 2, so it went through `harpsichord3`
-- same instrument, three note-streams. Humanised at the genre default, not --mechanical.

TWO RENDER FACTS WORTH KEEPING, both learned the hard way:
1. A harpsichord render needs `--allow-flat-dynamics`: the guard refuses a flat CC1 stream, and
its own message names the exception ("a true velocity/plucked render"). The Sforzando harpsichord
ignores velocity entirely, so the flag is correct and not a bypass.
2. A BOWED consort needs `--target vpo` AT COMPOSE TIME so the humaniser writes the CC1 stream;
rendering without it fails the same guard. Verified the `.note` is byte-identical with and without
`--target`, so it changes the performance and not the composition.

TEMPERAMENT IS IN THE AUDIO, and I checked rather than asserting it. `measure_temperament.py`
exits non-zero on these pieces, but on its OWN precondition -- "voice 2: only 4 pitch classes
carry 8+ measurable notes; a verdict needs 6" -- not on a tuning failure. The mix measurement on
the duetto (741 notes) reads A4 = 414.70 Hz against a 415 target and a plainly non-equal pattern
tracking the declared Werckmeister III within a few cents (C +12.95 against +11.73, F +11.42
against +9.78, G +5.25 against +7.82). Equal temperament would read 0.00 across the board. The
render log also certifies it per patch ("2 patch slot(s) tuned to werck3 on C", #0469).

NOT an A/B: B alone, six independent pieces.
