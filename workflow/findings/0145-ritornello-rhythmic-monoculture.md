---
id: 0145
slug: ritornello-rhythmic-monoculture
severity: medium
disposition: open
scope: ritornello
rules: [E003]
blocked_by: []
---

# Ritornello verbs: no tied suspensions -- motion without ache

Repro: any `--genre bwv1054` piece; inventory the duration values (five plain
values, no dotted notes crossing beats except the Y sighs, no syncopation).

Bob (2026-07-08, ranked problem 3): "the music spins admirably and aches
never" -- with no held-over notes there are no true suspensions anywhere in
146 bars; every dissonance is passing or struck. One tied dissonance per
paragraph would transform it.

Partial fix landed in the same session: the Y sigh chain now carries two
dotted-8th (3/16) sighs held across beats (`render_epilog._Y_CELLS`). The
remaining work is a real vocabulary extension, not a tweak: held preparations
across barlines in the B2 axis engine's upper strand (the witness's
inner-string suspension chains -- the dossier flagged their 2-voice loss as
untested, bwv1054_genre.md S10 risk 3) and suspension-bearing variants of the
P/K cells. VALID_DURATIONS already admits 3/8 and 3/16; the grid needs no
change -- this is renderer vocabulary.
