## 2026-09-16 (20:39) — Subject library cleanup: only the promoted frames remain; sinfonia frame re-layered

Operator: "remove everything that wasn't just promoted" (option 2: keep cs2_reference and the readme, re-layer the
sinfonia). Removed 4-4_2bar_bar_2v (289 MB), 4-4_2bar_bar_3v, 3-4_1bar_bar_2v and the old 4-4_1bar_bar_3v (all
joint-built; git history keeps them). Re-layered 4-4_1bar_bar_3v onto the re-swept 4-4_1bar_bar_2v (--voices 3,
32 workers, 1.9 min): 497 subjects layered, 3,895 candidate triples, 305 admitted (was 183), 27 prizes, promoted at
5b6abde4. Confirming sinfonias seed 1000: C 0 errors 1 warning, Am 0 errors 0 warnings (weave substitutes 3 / 4, #0376).
Consequences recorded: the legacy canon genre has no frame (#0363), the three weaver anchors are retired as a
regression (weaver_algorithm.md), #0376's pool size noted. duetto_devices_test repointed to the duetto's own frame.
88 library-reading tests green. Not committed.
