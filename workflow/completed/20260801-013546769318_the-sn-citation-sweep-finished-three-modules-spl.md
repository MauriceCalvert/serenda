## 2026-08-01 (01:35) — The Sn citation sweep finished: three modules split on real seams

#0208 closed. Across src/corpus/tools/canonical/ and tests/corpus/ the only Sn citations left
are six pointing at OTHER documents (vocabulary S6 x4, axes.md S3a x2). Those stay: only SPEC
and POP retired the form, and it is still live for every other document -- the form appears
across ~200 files in src/, so rewriting six of them would create inconsistency, not clarity.

The three files deferred last pass were SPLIT rather than left. Each carried a pre-existing
M008, so their comment fixes obliged it -- and the seams were real:
  certify_decoration 111 -> 63 + certify_withholding (does the layer decline CLEANLY?)
                                + certify_decoration_report (counts a human reads, not verdicts)
  certify_interpret   98 -> 70 + certify_harmony (is this possible music?, against the
                                  structural questions about the layer left behind)
  source_names        81 -> 59 + source_rules_load (A008: the one function that reads a file)
certify_decoration_test split with its module, along the same seam.

Three shared names fell out, and each went to the module that already owned the CONCEPT
rather than whichever half asked first -- both halves needed them, so either importing from
the other would have been a cycle. scalar and the two INVARIANT numbers to certify_types,
which defines Violation (the thing that takes an invariant number); deco_stamps to
decorate_schema, which defines the roster it queries.

The retired-invariant trap bit again, in the tests. Three citations named section-10
invariants the entity-model rewrite renumbered away, whose numbers live unrelated invariants
now hold: S10.4 (identity-not-sequence; invariant 4 is now no-unit-metre), S10.9
(junk-vs-doubt; now 2) and S10.5 (the operator pin; now one-preferred-reading-per-set).
Repointing by number would have produced comments that read correctly and say something
false -- worse than a visibly stale one. Each now names the RULE and says the number retired.

440 corpus checks green. The four new modules were verified under a FORCED post-cutoff gate,
not left to pass by being invisible to M008 until committed.
