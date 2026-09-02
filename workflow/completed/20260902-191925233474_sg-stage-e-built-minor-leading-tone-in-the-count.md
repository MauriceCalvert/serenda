## 2026-09-02 (19:19) — SG Stage E built: minor leading tone in the counterpoint solver

Stage E of sg_implementation_instructions.md, BUILT on branch s/sg-leading-tone (off master).
EAR-GATED: not committed/integrated; awaiting the operator's ear verdict.

WHAT: the minor leading tone is now decided by MELODIC direction, not the harmonic slot warrant.
- theory/leading_tone.py (new, pure): leading_tone_alterations(degrees, pitch_levels, key) -- the
  rule. A minor degree 7 is the raised leading tone UNLESS left by a descending step; a degree 6
  stepping up into a raised 7 is raised too (melodic minor). Major = no alteration. This is the
  compose-side spell_line convention, slot-independent, so the same gesture is spelled the same
  wherever it falls (the report's mixed bar-1-natural / bar-2-raised prizes gone by construction).
- counterpoint/counterpoint_spelling.py: the minor cell table now offers BOTH spellings of degree
  6 and 7 for every slot; majors + minor degrees 1-5 keep the single warranted spelling
  (byte-identical). New helpers degree_positions / raised_rows for the law.
- counterpoint/law_leading_tone.py + law_leading_tone_reify.py (new): the rule as CP-SAT hard
  constraints on gm.pos deltas -- clause A (leading tone), clause B (melodic minor 6), clause C
  (no cross-voice degree-7 false relation within a cell). Applied to the freely-solved voices;
  frozen library voices keep their certified spelling (clause C spans only pairs with a solved
  voice). Added in build_legal_model (minor, all voices) and solve_layered (minor, CS2).
- Demo threading (the Stage C deferred item, now due): degrees_to_midi_or_none /
  degrees_to_midi_with_octave gain an optional alterations arg; subject_demo_timeline spells every
  line via the rule; subject_demo's upright/exchange realise_statement_voices carry alterations.
  So a minor demo now SOUNDS the leading tone (before: fully natural). Majors byte-identical (3/3
  prize demos verified).

GATE (non-ear, passed):
- Conformance: illegality (natural-7-ascending refused; raised-7-descending refused; natural-6
  into raised-7 refused; an ISOLATED cross-relation refused -- check_piece reports nothing, only
  the law), completeness (raised-7 ascent + melodic-minor ascent admitted), soundness (Am case +
  leading-tone reachable), set-equality (MAJOR window byte-identical + a new MINOR degree-7 window
  where feasible == check_piece-clean SPELLED BY THE RULE, the raised leading tone exercised).
- tests/leading_tone_test.py: the rule by hand + it matches the solver's EMITTED spelling on a
  minor sample (rule == stored, so the demo sounds what was certified).
- lawcheck exit 0; validate.py OK; M008 measured (new modules <=61 stmts, fns <=18).
- The law is cheap: 1-bar minor enumerate 4.3 ms/pair vs major 2.9 (~1.5x), not pathological.
  The DCP sweep is slow per unit (certify+render pipeline, not the law) -- a small render-skipped
  10-unit minor 1-bar sweep is running for the prize-rate confirmation.

EAR RENDER: six 2-bar minor prizes to D:\Downloads\serenda\stageE_minor as <stem>_new.mid (the new
spelling) + <stem>_old.mid (the committed natural render) for A/B. The new render sounds the raised
leading tone (e.g. prize_Am_347_125: 29 G# + 8 melodic-minor F#, the old had zero), natural/raised
mixed BY DIRECTION. 67 of the frame's minor prizes carry a leading tone (matches the report's 67).

WHAT TO JUDGE BY EAR: do the leading tones sound right -- raised into the tonic, natural falling
away, no augmented seconds, no false relations? Merge only if yes.
