## 2026-07-29 (11:43) — Voice and tVoice excised from the analysis pipeline

Operator ruling 2026-07-29, superseding the 2026-07-28 interim ("`tVoice` stays
defined and empty"). Phase 3 was written off the day before after being built and
measured; this removes the surface it would have written into.

## Removed

Schema: `tVoice`, `tNote.voice`, `tNote.voice_stamp`, `tEncoding.voices`,
`iVoice_encoding`. Views: `vMovement.voices`, `vNoteStrict.voice`. Selection: the
`most_voices` rule, its kind, `_most_voices`, and `voices` from `RANKABLE` /
`_COUNT_COLUMNS` / the certify reason roster. Certify: invariant 8 (voice locality)
and the `voices`-vs-`tVoice`-rows clause of invariant 6; `voice_stamp` and
`tVoice.derivation` out of the staleness roster; `tVoice` out of the row report.
Phase 3 itself, from the build chain and the phase table.

Numbers are NOT renumbered -- invariant 8 and phase 3 stay gaps. Both are cited by
number across the spec, POP, the build modules and every certify message, so a
recycled number silently re-points every citation.

## Replaced by

The `(track, channel)` STREAM, which is given rather than inferred, and which the
docstrings no longer call a "line proxy until phase 3 lands". Where a stream is
polyphonic, the held note's truncated IOI is NAMED (`durationDoubt = 1`) rather than
separated away; `durationDoubt = 0` is the standing recipe for anyone who needs length,
and it is what makes axes.md S3a's gait measurement work.

## Why, in the specs

SPEC S4a is rewritten from "the honest voice table, designed" to "why the surface was
removed, not fixed", carrying the three measurements: gait's beat-2 tell falling
4/12 -> 1/8 -> 0/8 as the reading narrowed to claimed lines; contour/surface-rhythm
identical across all 5,049 streams in every overlap bucket; imitation separating fugues
from dances better at stream level (84% vs 35%) while losing 35 of 91 dance encodings.
The argument for removal over an empty socket is finding 0209's own: an empty column
invites the filter, and a docstring warning is a weaker guard than the column not
existing. S15's first open item is closed BY REMOVAL, with the entry condition for
reopening stated (a measurement showing lines beat streams for a named axis) so the
next reader does not reopen it because a document lists it.

Also updated: S3 given/derived, S7 DDL + the tDerivation pass roster, S8 phases and
"what the loader must NOT do", S10.5/S10.6/S10.8, S11 reject fixtures, S13 vMovement
columns; POP S2b/S3/S4d/S6/S9; axes.md S3a and S9; CLAUDE.md; todo.md item 1; finding
0209 (superseded bullets struck, not deleted).

## Gates

Full rebuild from source + certify: GREEN, 0 violations. 1,884 sources / 3.87M notes
/ 1,397 works / 1,233 movements / 1,642 encodings / 1,226 canonical -- every figure
identical to the pre-excision build, so nothing selected differently. gestures suite
210 passed. lawcheck clean on every file this change authored.

New gate: `canonical_excision_test.py` -- the schema must expose no table, view or
column whose name claims a voice, with a planted-surface REJECT fixture, because an
absence nothing checks decays back into a socket someone fills.

## Left undone

Two pre-existing M008 violations in `canonical_certify_test.py` (149 -> 137 here) and
`canonical_select_test.py` (184, untouched) -- filed as 0210 rather than split along a
seam this change has no opinion about. The one M008 breach this work caused was fixed
in place (the new gate moved to its own module).

The INSTALLED `gestures/corpus/canonical.db` in the main checkout still carries the old
schema: the rebuild proving this change ran in the worktree. Rebuild it with
`gestures\build_canonical.cmd` from the main checkout after this lands.
