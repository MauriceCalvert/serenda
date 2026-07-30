## 2026-07-30 (15:43) — Fix digests.json + fragments, rebuild the composer's guide (#0213)

Resolved #0213: the composer's guide and its generator source had drifted in OPPOSITE
directions, so running build.py REGRESSED the guide by 104 lines. digests.json and
frag/*.html are now current, the guide is regenerated from them, and a falsifiable
guard stops it recurring.

METHOD -- convergent, not eyeballed
Used the committed HTML as an objective stop condition: fix source, rebuild, diff,
adjudicate every remaining line against the CODE, repeat. Went 104 -> 82 -> 78 -> 76
-> 74 -> 22 differing lines, and the final 22 are all the rebuild being MORE correct.
Every rename resolved against the tree or git history, never guessed --
section_builder.py turned out to be DELETED (cdb574e dead-code sweep), not renamed,
which a pattern-match would have got wrong.

WHAT WAS STALE
- digests.json: 31 declared source_files pointed at non-existent files. Families:
  verb->figure (dominant), 74c4d55's section->span, and analysis/ -> src/analysis/.
  The gestures/ -> src/corpus/ moves were ALREADY right here -- only the HTML lacked
  them. That asymmetry is exactly the two-way drift the finding described.
- frag/*.html: same staleness in 9 fragments, including the @@TABLE grammar-verbs@@
  directive that keys into the JSON.

GUARDED SUBSTITUTIONS
verb->figure via (?<!re)(?<![A-Za-z])verb(?!atim) so `reverb` and `verbatim` survive.
V.x -> F.x for the nine mined primitives ONLY -- a bare `V.` is the harmonic dominant
("ends open on V.") and stays. section->span identifier-scoped only: `sectional` /
SectionalModel (the Sectional FORM), digests.json's own section_id key, and `enforces`
are untouched.

MY OWN OVER-BROAD RULE, CAUGHT AND REVERTED
Blanket ambitus->compass is WRONG -- vocabulary.md S6 keeps compass / ambitus /
tessitura / register as four DISTINCT terms and ambitus.html still exists; 74c4d55
renamed identifiers, not the vocabulary. Reverted and judged the three occurrences
individually: a glosslink whose visible text said "compass" while its href pointed at
ambitus.html (mismatched -- href fixed); the glossary strip, which legitimately lists
both (compass added beside ambitus, matching what the HTML already rendered); and the
voice-overlap assertion, which vocabulary.md:94 explicitly calls a compass overlap
"(not ambitus)" -- changed.

GUARD SHIPPED -- tests/composition_guide_paths_test.py
Asserts every path in source_files and in table entry names exists on disk. Falsifiable
two ways: it FAILS against the pre-fix digests.json (verified by stashing it back), and
it carries reject fixtures for its own extractor. One of those fixtures caught a REAL
flaw mid-development -- `arioso.yaml/continuo.yaml` (prose) was being looked up as a
path. Discriminator is now "a real path's first segment carries no file extension";
deliberately NOT a whitelist of current top-level dirs, since flagging a path under a
directory that no longer exists is the whole point.
KNOWN LIMIT, stated in the test docstring: a stale IDENTIFIER (build_spans,
F.arpeggio) is not mechanically detectable and still depends on review. Only paths are
guarded.

VERIFIED
Guide rebuilds clean: 22 fragments, 207 glossary slugs, 0 missing, 0 unresolved @@
directives, 791 table rows, grammar section intact at 130 rows (both its key and its
directive were renamed, so that was the breakage risk). lawcheck clean; validate.py OK
(206 findings). No src/ change, so no engine-suite exposure.
