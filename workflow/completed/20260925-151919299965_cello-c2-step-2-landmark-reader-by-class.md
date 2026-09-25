## 2026-09-25 (15:19) — cello C2 step 2: landmark reader by class

Commit d0ca2f87e on s/cello-c2 (SYNTHESIS.md S12 step 2, analysis only). The anti-copy landmark reader maps M3 and
M4 to the departure class and chooses a passage's landmark bars by class (D3's form); it refuses a departure over a
pinned bass and any other class over a free bass. Two constructed C2-shape cases (F minor M3 -> 1010/1 13; F-sharp
minor M4 -> 1007/1 6, with M1 and M2's 1012/1 rows), a class-refusal test, the match text updated. Screens: violin
24/24 0 bytes; targeted tests all green (anti-copy 34 on canonical.db); M008 anticopy_landmarks 72.
