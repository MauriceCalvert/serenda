## 2026-09-02 (13:11) — Canon engine Stages 0-1 landed

The general canon engine (docs/Tier3_Design/canon_engine.md) begun, staged per section 11,
additive and byte-unchanged against the shipped canon. Landed to master=maurice @574f1a07.

Stage 0 (@4d04fc18): the v2 spec loader. common/domain_canon.py gains the general domain
types (TransportMap, GeneratorSpec, VoiceSpec, TimeStructure, SolverWeights, CanonSpec)
beside the retained CanonLock; canon/canon_spec.py + splits canon_spec_{v1,parse,time,
refuse} load a v1 block (translated, not refused), a v2 block, or a named preset, filling
defaults and refusing every section-10.1 clause at load (L021); canon/canon_map.py ships
the crossing-class predicate; common/constants_canon.py CANON_SOLVER_DEFAULTS; the
octave_below preset (resolves to the same CanonSpec the v1 block translates to);
brief_resolver._resolve_canon_spec puts CanonSpec on the brief beside CanonLock; grammar.md
gains the canon: block grammar. Gate: canon C seed 1000 byte-identical (.mid/.note/.ly/.mxl)
vs master; 30 reject/accept fixtures.

Stage 1 (@574f1a07): the map algebra (canon_map.image_time/image_position/compose),
image minting (canon_image via the shared L025 diatonic_pos_to_midi primitive),
CanonSolution (canon_solution), and the general derivation invariant
(canon_invariant.derivation_breaches) beside the retained shipped canon_breaches. Gate:
the octave canon passes the general invariant as its special case; reject fixture per map
term + a free-voice negative control.

Deferred to their using-stages (principled, noted in the spec status): canon_map.twisted to
Stage 6 (spiral needs a real semitone shift TransportMap does not yet carry); the enigma
solver canon_enigma to Stage 7 (its acceptance fixture needs the Stage 2 solver).

STOP POINT: Stage 2 is the first EAR gate (A/B ranking vs the shipped canon is the
operator's instrument; the RED test check_composed_canon_is_strict_and_clean goes green by
design there). Stages 0-1 were mechanical/testable and done unattended; Stage 2 needs the
operator's ear.
