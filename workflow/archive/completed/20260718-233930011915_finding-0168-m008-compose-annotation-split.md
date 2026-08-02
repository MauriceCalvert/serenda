## 2026-07-18 (23:39) — Finding 0168: M008 compose/annotation split

Reduced the two post-2026-06-29 M008 over-cap modules (both 83>80) by extracting cohesive, control-flow-free groups.

compose.py 83->76: the 8 render/publish/notation flags (--humanise/--mechanical/--target/--publish/--index/--reverb/--pdf/--annotate) move verbatim into new sibling tools/compose_render_args.py (9 SLOC); add_render_publish_args(parser) called last in _build_parser so --help order is byte-identical. HUMANISATION_DEFAULT_PROFILE import moved with it.

annotation_build_test.py 83->70: shared fixture (_f,_plan,_brief,_scores,_annotation) lifted into new tests/annotation_fixtures.py (13 SLOC, not a _test.py so uncollected); imported back under original names so Check* method bodies are unchanged.

Verify: lawcheck on all four touched files exit 0, zero [M008]; pytest tests/annotation_build_test.py = 15 passed; compose.py --help exits 0 listing every moved flag. Finding 0168 -> implemented.
