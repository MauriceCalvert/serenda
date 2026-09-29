## 2026-09-29 (14:05) — N-voice parts core K9d: part_fusion and part_collision, calibrated on Bach

Stage K9d of the parts-based N-voice core (docs/Tier3_Design/nvoice_parts.md S5.3-S5.4, S8.2; S10.6 items 107-116; nvoice_parts_build.md K9), built under the operator's /goal delegation of 2026-09-28. Two new checker WARNINGS between parts on different bodies, calibrated on Bach first. Declared moves: warnings only.

Method:
- The spec was reviewed adversarially BEFORE building. Four lenses read it; each material finding was put to a refuter. 25 findings stood, 2 were refuted, and 12 were minor.
- The review found three blockers:
  - the time base was undefined, and read literally the BWV 1039/2 cadence exemption fails;
  - the veto bounds were given a second home when every formation already carries them;
  - "the lowest pitch before" was undefined.
- Every finding was folded into the spec (v2) before any code; items 107-114 record the choices.

Built (by an agent to spec v2, reviewed by me):
- `part_fusion`:
  - it is the census's fusion rule, reproduced exactly: first-match pairing, many-to-one, union = |A| + |B| - common, semblant motion from each part's own previous attack, and the doubled-bar exemption;
  - a run of fused bars longer than the formation's `fusion_max_bars` is one fault.
- `part_collision`:
  - joint attacks are paired one-to-one;
  - a run of at least 2 consecutive unison joint attacks is a collision, and so is a unison held longer than the formation's `collision_max_beats`, counted on its non-exempt time and beats from `theory.metre.beat_length`;
  - an attack is exempt inside a cadence span, or by the key-free rule 2 (a bar line where the lowest voice rises a fourth, or falls a fifth, from its own previous attack).
- Both kinds:
  - they visit only DISTINCT-body pairs (`PairScope.distinct_pairs`; empty for `PAIR_DEFAULT`, so no scoring-free caller's verdict can change);
  - they read each part by its TOP on the census's slice clock, from the raw notes;
  - they are WARNINGS in D012.
- The src modules: `checker/part_slices.py`, `part_fusion_ruler.py`, `part_collision_attacks.py`, `part_collision_ruler.py` and `piece_checker_parts.py`. The wrapper is folded into one `check_piece` statement (27 of 30).
- The definition thresholds moved from the census block to `data/formations/_pair_relations.yaml` (new, with a grammar production; `common/pair_relations_load.py`):
  - the census reads them through the src loader;
  - its echo is byte-equal and its full report byte-equal;
  - `fusion_stats` over all 2,691 part-map pairs is byte-equal;
  - `census.yaml` was not re-run.
- `fusion_max_bars == sustained_fusion_bars - 1` is asserted where the scope is built.
- The calibration tool `tools/nvoice_part_kinds_calibration.py --corpus <corpus> --bounds-from trio_3 --listed trio_sonata,obbligato` writes `data/mined/nvoice/part_kinds_calibration/calibration.yaml` (121 KB).
  - The agent's version listed every hit of every class (1.9 MB). I made the listing opt-in per class (`--listed`, the classes that calibrate a shipped formation); the other classes give counts, which a re-run reproduces.
- The census tool's per-movement gate was lifted into public `drifted` / `movement_refusal`. `fusion_rows` was pulled out of `fusion_stats`, a pure refactor. `bar_clock` and `PartsPiece.bar_metres` were added.
- Docs:
  - design S5.4's built note and items 107-116;
  - laws.md D012 (the tier, why, and E007's half); grammar.md;
  - `piece_checker.md` (23 kinds); `nvoice_parts_census.md`;
  - `checker_bach_calibration.md` (a dated K9d head note: the counts and the deviation, the ruler core on the census clock);
  - `planner_authority_specs.md` S16.2 (the two bounds join D018's audit list);
  - the formations, checker and mined readmes; runbook S6a3;
  - the `pseudo_third.py` and `voice_line.py` docstrings.
- Tests:
  - `tests/piece_checker_parts_test.py` (20: every must-reject, each exemption with a firing twin);
  - `tests/pair_relations_load_test.py` (12 must-rejects and loads);
  - `tools/nvoice_part_kinds_calibration_test.py` (8);
  - the census test fixture rewritten, plus one mutation.

Calibration (Bach rows; per 100 bars):
- trio sonatas: fusion 1.01, collision 1.14 (8 movements, 793 bars);
- obbligato sonatas: 0.93 and 1.31 (49 movements, 4738 bars);
- ensemble classes far higher (orchestral-suite collisions 71.2, mostly colla-parte doubling).
- The BWV 1039/2 hard check (census bars 6-15) passes: the 10.4375-10.5 unison run is broken at the V-I bar line by rule 2 (the bass's own A2 at 10.375 to D3 at 10.5).
- Same language: every legacy pair agrees; Bach 1312 of 1351 pairs agree, and the 107 disagreeing bars are all float input slack on triplet grids (item 116), none in a trio or obbligato sonata.
  - So the census was NOT rewired: it keeps its float ruler.
- 6/4: `beat_length` against the census's `beat_of` differs on BWV 1014.1 (4 collisions against 1) and 1030.2 (7 against 2) (item 114).

Gate: The agent ran 1075 tests: every importer of the checker, pair scope, tiers, voice_line and pseudo_third, plus the census, calibration and five periodic machinery tests. All passed, with 16 corpus-bound skips that pass with SERENDA_CORPUS set. At commit I re-ran: the new kinds and loader, 32 passed; the calibration, census and checker-calibration tools, 120 passed; the piece checker, pair scope and the five machinery tests, 142 passed. lawcheck is clean. M008 is within the caps: the five new modules at 23-77 statements, and check_piece at 27 of 30. validate is OK. Q1 composed every set plus SD, performed pass, against q1/k9d_before, composed on master dd22cac32 (equal to K9c's own after-compose, so the leaping-bass checker fix d9a2077e7 moved nothing). 1610 files are identical, and exit codes and file counts are identical. Exactly the predicted three pieces moved, and only in their `.trace`, `_compose_` logs and batch-summary warning count; no `.note`, `.mid`, `.human.mid`, `.formation`, `.ly` or `.mxl` moved. The three firings: CS duetto flute_cello bar 4, and CS duetto violin_solo bar 4, each a run of 3 unison attacks on G4/A4; CS sinfonia flute_harpsichord bar 23, a G4 unison held 1.5 beats. Item 92's probe had also named flute_harpsichord bar 28, before any exemption existed. It now passes by the silent-slice rule (item 112): the flute rests between its two unison attacks (G5 at 27, D5 at 27.5), and neither unison is held past one beat. No keyboard, one-player or solo piece moved. The prediction held.
