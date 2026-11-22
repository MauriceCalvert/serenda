# Corpus genre test protocol

Frozen before classification on 22 November 2026. The primary endpoint is exact
agreement with a nonblank canonical movement genre. The secondary endpoint gives
credit when both labels fall in the same predeclared family below. An abstention
on a labelled, analysable movement is incorrect on both endpoints. Report both
micro totals and per-genre and per-family counts. Source failures are counted
separately and also included as misses in an all-labelled coverage-adjusted score.

The population is every preferred movement in the canonical `BWV` catalogue
attributed to J. S. Bach. Exclude the 27 calibration movements and the 27 movements
already tested in the nine-genre experiment. The reference examples remain those
same 27 calibration movements. If a batch includes another movement from a
calibration work, withhold that work's calibration examples from the batch.
There are no newly labelled calibration examples for genres outside the nine
already studied. Keep all remaining movements with blank movement-genre labels
in the classification run and summarize their proposals separately. A blank label
supplies no truth for either score. The `BWV Anh` population is out of this corpus
definition.

The classifier sees only a random anonymous case ID and the richer test features.
The candidate menu contains all canonical nonblank movement genre labels and
`unclassified`. Classify cases independently, using the fixed reference and
musical evidence. Use `unclassified` if the evidence is inadequate for a defensible
genre assignment or suggests the menu omits the appropriate genre. The family map
is used in scoring and is withheld from the classifier.

Use raw canonical attacks and gates without release doubt. Drop flagged junk attacks
and collapse exact whole-stream octave doublings as in the nine-genre test.
Movements with fewer than eight distinct usable attack times are withheld for
insufficient evidence. Unusable metre withholds bar-dependent features and keeps
the independent order, overlap, material, texture, and closure evidence. Honour
reliable changes of metre by using the canonical segment map for those bar
features. Use no default metre. Numerical or transport errors are logged separately
and are eligible for recovery before closing the run.

| Family | Exact labels |
| --- | --- |
| Imitative counterpoint | canon, duet, fugue, fughetta, invention, sinfonia |
| Free sectional | capriccio, fantasia, toccata |
| Prelude | prelude |
| Chorale | chorale |
| Lyric and pastoral | air, aria, siciliano |
| Duple suite dance | allemande, anglaise, badinerie, bourree, gavotte |
| Measured triple dance | menuet, passepied, polonaise, sarabande |
| Running dance | courante, forlane, gigue, loure |
| Ceremonial opening or display | entree, overture, rejouissance |
| Ground variations | ciacona, passacaglia |
| Written double | double |
| Refrain form | rondeau |
| Burlesca | burlesca |
| Echo | echo |
| Quodlibet | quodlibet |
| Scherzo | scherzo |

The families are operational scoring groups. Their scope varies because the
catalogue includes functions, contrapuntal techniques, dances and named piece
types at different levels. Prelude, chorale, refrain form, and the less clearly
related character-piece labels stand separately. A free sectional family gives
credit for the overlap already seen between fantasia and toccata without also
crediting a prelude guess.
