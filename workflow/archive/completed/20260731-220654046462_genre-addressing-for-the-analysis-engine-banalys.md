## 2026-07-31 (22:06) — Genre addressing for the analysis engine; banalyser off the deleted work-set API

The analysis engine ran over the corpus but could not name a FAMILY of it: selection
filtered on catalogue, number and ordinal only, so "analyse Bach's allemandes" meant
hand-listing numbers AND ordinals -- the pin-the-ids failure mode the work-sets died of.

**Genre addressing.** `analysis.io.selection` gains two filters, ANDed with the rest:
`--genre` (vMovement.genre, the MOVEMENT's own -- allemande, gigue, chorale) and
`--work-genre` (vMovement.work_genre, the WORK's -- prelude-and-fugue, suite, concerto).
Two rather than one because they answer different questions and have very different
coverage (189 vs 1,166 of 1,322 movements); a work genre returns every movement of those
works INCLUDING the ones carrying no movement genre, which one conflated filter would
silently drop. `tools\analyse.cmd --list-genres` prints both vocabularies with counts.

**Nothing infers genre from a title, by decision.** `title_authority` is `filename` or
`track_name` for 886 of 1,322 movements -- the title is whatever the source file was
called (one is an email address, another carries C.P.E. Bach's Wq numbering). A
title->genre map over that invents a genre the catalogue never asserted: the S0 fallback
sin in a new place. The missing genres are a CATALOGUE gap (it enumerates movements for
356 of its 1,497 works) and get fixed at source.

So a genre slice is a LOWER BOUND, and it says so rather than leaving it to be noticed:
`select_movements` logs it as a warning (visible with no logging config at all) and
phase 2 carries it into the run record as `genre_bound`. An unknown genre throws naming
the vocabulary, which is READ from the corpus rather than hardcoded -- a genre list in
the module would go stale the first time the catalogue gained a dance.

**banalyser** is rewritten off the deleted work-set API (it still told its reader to
author `worksets/*.yaml` for a deleted loader and pass a `--workset` flag that exists on
no CLI, and still said Bach banalysis was frozen until canonical.db landed). It now
drives `tools\analyse.cmd` with slice flags, states the lower bound as a reporting
obligation, and names the two blockers below. `run.py`'s header likewise documented
`--workset` and a PYTHONPATH that pytest.ini has explicitly retired.

**Two findings filed, both hit while proving the work.** #0227 (high): 116 movements are
deliberately unbarred -- quantise_rebar writes bar/beat NULL for a whole movement rather
than defaulting to 4/4 -- and `canonical_reader` coerces `int(bar)` unconditionally, so a
genre slice containing one dies with a bare TypeError naming neither movement nor cause.
4 of the 21 allemandes are such; `--genre allemande` cannot complete. #0228 (high): phase
7 ignores the slice entirely and mines the WHOLE corpus (247 pieces for a 4-movement
slice), writing it into the slice's own run dir as `gesture_grammar.yaml` -- the
vocabulary tier of a genre analysis currently answers a different question under the
slice's name.

Verified: `--genre sarabande` green through all 8 phases over 24 movements with the bound
in the phase-2 record; `--list-genres` against the live corpus; tests/analysis 115 passed,
26 skipped (11 new selection checks, 6 of them reject fixtures); validate.py 221 findings
valid. Known wart: the bound warns twice, because phase 2 and phase 8's `prepare` each
select -- left alone rather than given caching machinery.
