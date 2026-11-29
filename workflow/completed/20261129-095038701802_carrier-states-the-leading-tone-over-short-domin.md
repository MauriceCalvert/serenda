## 2026-11-29 (09:50) — Carrier states the leading tone over short dominant slots

The carrier's short dominant slots now state the leading tone (operator 2026-11-28: a minor piece must sound plaintive).

Cause: a carrier figure (arpeggio / compound pattern) over a 3/8 dominant slot sounds only a prefix of its figure, often root and fifth, so the slot's raised third never sounded; the seat ranked the pairs by objective and had no term for it.
Fix: render_certified_arpeggio seats, within each tier, the pairs whose either line carries a raised natural (counterpoint.arpeggio_alteration.raise_stating_first) before the rest. An order, never a veto: a rep with no such pair, or none that seats clean, falls to the rest exactly as before.
Measured on Gm duetto seed 4513 pinned to a new-library subject: V bars carrying the leading tone 14 -> 16 of 22; warnings 19 -> 16; 0 errors.
Not fixed: the three interior cadence bars (the authored comma_corrente 3/4 template is soprano 3-2-1 over bass 5-1, two voices, no room for the third: his call), the free-tail walks after bars 34 and 43 (leading_tone_bonus -60 did nothing there, reverted), bar 17.
