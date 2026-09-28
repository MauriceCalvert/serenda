## 2026-09-29 (00:05) — N-voice parts core K0: formation data, dark (note-identical)

Stage K0 of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S10.2; nvoice_parts_build.md), built under the operator's /goal delegation of 2026-09-28. Formation data, dark: nothing in the engine reads it yet.

Built:
- data/formations/: keyboard_2, keyboard_3_rh, keyboard_4_rh, one_player_2, obbligato_1, duo_2, trio_3, solo_1 (each RESTATES today's scoring: no home group, centre or artefact-row homes, labels = today's voice names), _defaults.yaml (the default binding of the four consort-less genres), _readme.md.
- src/common/: constants_formation.py, domain_formation.py (frozen types + the pair/order/foundation queries), formation_rules.py (every S2.2 refusal), formation_load.py (exact keys at every level), formation_binding.py (consort -> formation, row i = part i; the default binding).
- Every data/consorts/*.yaml names its formation and each row its part (keys the live parser ignores; no actuator: yet -- that lands at K1 with scoring_from_formation, S2.3).
- The M011 lint: workflow/tools/lawcheck/check_m011.py (scope src/: a literal equal to an instrument stem or a keyboard actuator name), its known-sites list data/lawcheck/m011_known_sites.yaml (6 modules; only shrinks; empty at K12), three lawcheck tests.
- Docs: grammar.md (the formation and consort-binding productions), laws.md M011 (the lint landed; the swap test still owed), data/lawcheck/_readme.md (was stale: now lists the M009 allowlist and M011's sites), data/consorts/_readme.md, src/common/_readme.md, A29 (the ConsortVoice index docstring), design + build plan.
- Decision: the instrument `label:` key moved from K0 to K1. The instrument schema refuses a key nothing reads (#0380), and its one reader is K1's formation-line tool.
- q1 diff now masks the engraving's compose date (a before and an after composed on different days differed in 158 .ly/.mxl files and nowhere else); two tests.

Gate: lawcheck clean (src + every touched file); M008 measured directly (largest new module 50 statements, worst function 12); tests: formation_load + formation_consorts + lawcheck 215 passed, the eight consort tests 136 passed, q1 25 passed; validate OK. Q1: every set composed PERFORMED in the K0 tree against the P1 baseline (same master 5fc310e9f): 1443 files identical, refusals identical. Prediction (identical) held.
