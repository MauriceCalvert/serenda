## 2026-08-01 (16:58) — Corpus rebuilt on the #0225 fix; certify green, grid verified

Rebuilt canonical.db on the completed #0225 fix and verified it.

BUILD GREEN, certify 0 violations. 1,790 files, 1,976 movements, 8,268 actuators,
3,532,494 notes. The certify pass now MEANS something for this defect: the strengthened
origin_tick rule checks the stamped grid against the origin on every movement, where the
old rule constrained the column only to itself.

VERIFIED: 0 of 1838 metred movements disagree between stored rawOffset and the
origin-derived value. 1,231 movements have a first note that is not at their origin, so
that is the population whose offsets were wrong before. Every one of the 15 two-part
Inventions now carries at least one interior cadence (772, 774 and 781 carry two) where 14
of 15 previously reported only a final PAC; corpus-wide the Tier-2 pass detects 2,696.

TWO OF MY OWN ERRORS, CAUGHT AND FIXED.

The first post-rebuild verification re-ran (MIN(onset_tick) - origin_tick) mod bar_ticks,
got an unchanged 443, and read as a failed fix. That expression measures whether a movement
HAS an anacrusis -- a property of the music no code change can move. It is a fine at-risk
population and a useless verification. canonical_grid shipped it as a function named
`rotation`, documented as "how far the STORED grid is rotated from the derived one", which
was wrong twice: it never compared the two grids. Renamed to `anacrusis`, documented
honestly, with the mistake recorded in its docstring so it is not repeated. The
stored-versus-derived invariant is certify's, and duplicating it in a reader would have been
a second gate free to disagree with the first.

And the blast-radius figure in #0225 understated the defect. 443 is the set whose
displacement is not a whole number of bars -- the set whose BAR and BEAT moved. The set
whose offsets moved at all is 1,231. Both are now in the finding, as a table, with what each
one means.

R6 RE-RUN: identical, 26 errors over 14 of 15 movements, same breakdown. I predicted the
dissonance warnings would move and they did not, for a reason worth keeping: the R6 harness
never reads the stored grid -- it derives offsets from onset_tick and origin_tick through
canonical_grid -- so it is anchor-independent by construction and the rebuild cannot touch
it. Which also means the ornament diagnosis behind those 26 errors was never contaminated by
the grid defect, and stood before the rebuild as it does after.

canonical_grid's module docstring described the corpus as currently rotated. It is not any
more, so it now says what happened, when it was fixed, and why the module stays: taking the
grid from the facts the corpus states rather than from columns something else derived is the
difference between a reader correct by luck for one build and one that cannot be wrong.

621 checks green, lawcheck clean, validate.py 227 findings.
