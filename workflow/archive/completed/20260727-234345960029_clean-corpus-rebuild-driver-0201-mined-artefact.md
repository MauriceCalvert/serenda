## 2026-07-27 (23:43) — Clean-corpus rebuild driver + #0201 mined-artefact gap

Operator asked for a script to rebuild everything from bach_clean.db. Built, with a
preflight gate, because the straightforward version would have been silently wrong. Not
committed.

## The concern, stated before building

`bach_clean.db` is NOT a repaired copy of `bach.db`. It is a DIFFERENT corpus -- 882 pieces
against 1883, filtered to JSB-only, in-period, 2-4 voice, one movement per row, with
p3_segment adding 5 and p5_dedup deleting 64. So "point the tools at the clean DB" silently
shrinks every analysis set. Measured:

| workset | route | own db | clean |
|---|---|---|---|
| bach_concerto | explicit ids | 7 | **0** |
| bach_prelude | explicit ids | 54 | 47 |
| bach_invention | regex | 14 | 8 |
| wtc_prelude | regex | 48 | 41 |

bach_concerto would have analysed an EMPTY set -- concerti are exactly what the 2-4-voice
filter removes. So the preflight IS the deliverable; the running is the easy part.

## What was built

`analysis/rebuild_from_clean.py` (+ `.cmd` wrapper). Preflights every workset, prints the
per-workset delta and a verdict, emits `clean_<name>.yaml` for the sets it can honestly
move, refuses the rest BY NAME. Three modes: preflight (default, writes nothing), --emit,
--emit --run.

Verified end-to-end: emits clean_bach_invention (8 pieces) and clean_wtc_prelude (41), runs
analysis.run on both against bach_clean.db, and the args.json piece counts match the
preflight exactly.

## The script caught a flaw in itself

First run offered to repoint **telemann_fantaisie** at bach_clean.db -- "LOSING 10", which
reads like a healthy repoint. It is not: the TWV regex matches 24 BACH files by accident.
Repointing a non-Bach workset at a Bach corpus would not fail loudly, it would quietly
analyse the wrong composer. That is precisely the failure mode the preflight exists to
prevent, and my first cut walked into it. Fixed with a source-db gate; the counter-example
is now a test.

So `.repointable` has three independent gates, each with a real corpus counter-example:
other-composer (telemann, 24 false matches), explicit-id (bach_prelude 47/54, bach_concerto
0/7), and empty-result.

## Law fixes during review

lawcheck caught two REAL violations in my first draft, both fixed rather than suppressed:
L016 (print in library code -- now `file=sys.stdout`, the checker's documented exemption for
deliberate CLI stream output) and **A001** (the verdict logic was an if/elif chain). The
verdict is now a declarative rule table with a total catch-all, and totality is ASSERTED
rather than assumed -- reordering or dropping the catch-all fails loudly with the offending
delta named.

## Tests

`analysis/tests/rebuild_from_clean_test.py`, 9 checks, each a real corpus counter-example a
naive "any workset can be repointed" implementation fails: the telemann trap, the two
explicit-id refusals, the empty-regex refusal (the empty gate must not depend on the ids
route), verdict-table totality across every db/route/count combination, and an unknown-route
typo that must not read as "not regex, therefore ids-like".

## Filed #0201 -- the part a script cannot fix

The real finding underneath the request: EVERY mined artefact is derived from bach.db, whose
timing this project did NOT repair (spec 5.5 forbids it -- requantising bach.db would
invalidate every analysis/runs output, all four dossier sets and every samples/*.note at
once). So the grammar, gesture vocabulary, head gestures and mined subjects that drive
composition are all learned from the 217,713 displaced onsets of spec 2.2, and re-running
their producers today reproduces the same wrongness.

Three things remain, and none is scriptable: re-curating the explicit-id worksets (a musical
call -- bach_concerto needs a new set outright); giving device_probe.py,
extract_type_grammars.py and analyse.py a --db, since they hardcode the FILENAME bach.db
against a configurable corpus dir; and the same for build_samples.py. Note the only way to
point them at the clean corpus today is to disguise it as bach.db -- exactly the
identity-shim that caused #0200. Recorded so nobody reaches for it.

## Checks

analysis 127 passed / 17 skipped; lawcheck clean; validate 194 valid. Corpus untouched
(read-only throughout).
