## 2026-11-29 (10:04) — Duetto modern sound: carrier rhythm cell, thirds on the beat, compound carrier cap

The duetto sounded modern (operator 2026-11-29 on duetto_020, Em seed 4513). Measured against Bach's 15 two-voice inventions (canonical.db):
- Beat verticals: thirds and sixths 40% against Bach's 63%; octaves/unisons/fifths/fourths 45% against 25%. Cause: the carrier opened every slot on its root over the other voice's root, and its root-fifth compound swing sat on the beat.
- Rhythm: the carrier drew each duration independently from the note-value mix (memoryless), so no two beats shared a cell; Bach holds ONE cell across a span (commonest bar rhythm = 29% of bars).

Fixes:
1. counterpoint.carrier_rhythm + data/counterpoint/carrier_rhythm.yaml: the carrier tiles one authored beat-long cell per variant (sixteenth beat leads, as in the corpus); the support keeps the mix.
2. COMPOUND_LINK_MIN_BARS 3 -> 5: the root-fifth compound carrier hosts only the longest link; shorter links take the compact third-bearing arpeggio.
3. arpeggio_anchor.third_first: a slot nothing pins and no joint anchors opens on its third; arpeggiate offers a third-open twin of every carrier, so the seat objective (imperfect consonance, strong beats doubled) can choose it where continuity alone would open on the root.

Measured, Em seed 4513 pinned A96033A6EUWDL, before -> after: sixteenths 42% -> 57% of notes (Bach 73%); thirds+sixths 40% -> 52%; octaves+unisons 18% -> 12%; fifths 17% -> 14%; warnings 18 -> 7; errors 0. Gm seed 4513 pinned A84063O7L4GQU: thirds+sixths 55%, 0 errors, 14 warnings.
Tried and reverted (under 2%): no re-strike at a slot start; no re-strike across a slot boundary (repeated notes stay 5-6% against Bach's 1%, cause not found).
Open: leaps of a fifth or more 26% (Bach 18%), triad outlines 34% (16%), stepwise 41% (62%) -- inherent to the arpeggio carrier; the interior cadence bars still have no leading tone (authored comma_corrente 3/4 template).
