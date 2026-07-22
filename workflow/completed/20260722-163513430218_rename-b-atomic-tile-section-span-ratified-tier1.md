## 2026-07-22 (16:35) — Rename B: atomic tile section→span (ratified) + Tier1 docs

Operator ratified 'span' for the code's atomic time-tile (rename.md §B) and chose full scope incl. the annotation layer. Renamed section→span across code, the cadence data key, and docs; verified byte-identical on mechanical outputs.

Scope kept OUT (correctly): Form sectional/SectionalModel, stats-report emitters _emit_*_section, yaml_section, intersection, and numbered spec doc-references ("spec section 5.2") via a section-<digit> guard.

Changed: PieceSection→PieceSpan, PlanSections→PlanSpans, build_sections→build_spans, section_boundary(R016)→span_boundary, section_type/keys/notes/marks→span_*, trace_render_section→trace_render_span, per-model helpers; cadence slot CADENCE_SLOT_SECTION_END + "section-end" + data/cadences/policy.yaml section-end→span-end; 8 module files git mv'd (piece_checker_sections, fortspinnung_sections, driver_sections, section_builder, entry_planner_sections, exordium_section*). Tier1: definitions.md §17 rewritten (span is the ratified tile name), laws.md R016, vocabulary.md §8; atomic-tile identifiers aligned across 20 Tier2-5 docs. Finding 0184 filed; 0180 resolution updated.

Verify: compileall clean; checker 86 + cadence 42 pass; gavotte + invention (multi-tile/A-B) compose BYTE-IDENTICAL on .note/.mid/.trace/.ly vs a46ab30 (only timestamped .pdf and sanctioned .human.mid differ). validate.py: 177 findings valid. Broad model/planner/annotation/exordium/episode regression running. NOT committed (awaiting approval). verb/treatment→transform still deferred.
