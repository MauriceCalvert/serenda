## 2026-09-15 (22:08) — #374 Composer's Guide re-harvested against the live tree

Re-harvested all 16 digest sections of tools/composition_guide/digests.json and 18 of 22 frag/*.html by reading the code; rebuilt docs/Tier5_Guides/composition_guide.html (22 fragments, 0 missing glossary slugs).

Canon Forms and presets documented factually in the existing tables (forms, genres, frags 03/05/06). Added clavichord/sinfonia_trio/violin_duo, motion_preludes, spun_parallel/spun_suspension, three_part_exposition and counter_subject_with_answer, and the missing CLI flags. Removed the retired figure_trading/harmonic_shape/da_capo knobs and the gone identifiers (resolve_total_bars, reseat_cadence_seams, driver_sections, forces.breath, the fifths cursor, the develop-run cap, the intro bar, composition_model:, piece 1746, the L030-deleted episode fallbacks). Corrected facts: exit status, three CONTINUOUS_FLOW_IDIOMS, fourteen fault kinds and the 2026-08-28 tiers, invention 1 bar with no anacrusis, DCP-library subjects, the mined journey, continuo unreachable (#0372), bass_idiom inert and assemblies parked (#0375), roman numerals permitted, retrieved finals and the appended close. Stripped the harvest debris.

Tests: composition_guide_paths_test.py 6 passed; lawcheck build.py passed. No notes change (documentation only). Finding #0374 set implemented; commit pending operator approval.
