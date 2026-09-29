## 2026-09-29 (22:23) — Retrieved Bach close: its chromatic tones held to its own key contract (unwarranted_chromatic 56 -> 0, no note moved)

Lane dminor-close (cleanup run, operator present, commit delegated). Checker-only; no note moved.

**Defect.** On master `1f2bd51e9`, 14 of the composed duetti and inventions of EVERY minor key screened (Dm 14/35,
Am 14/35, Em 14/34, Gm 14/35; seeds 1005-1008, 1011, 1013, 1019) carried an `unwarranted_chromatic` ERROR at beat
2.75 of the bar before the final, 56 in all; C major 0 of 38.

**Root cause.** Every one is BWV 945's (E minor) retrieved landing frame: its bass leading tone at beat 2.75 is the V6
Bach sounds on beat 2, correctly transposed. The grid over a retrieved final is a fixed half-bar annotation
(`harmonic_planner_cadence._RETRIEVED_HALVES`: iv | V, V | i) that files it under iv. #0406 named this root and
closed with no live seat; today's authentic-frame walk sent these seeds to BWV 945 and re-found it. The draw already
certifies a two-voice final by a key contract in its own key (`_no_unwarranted_chromatic`), which admits the tone:
two authorities on the same notes, disagreeing (L017). Not a generator fault (transposition and mode are right), not
a spelling fault.

**Bach measurement** (`tools/probe_retrieved_chromatic.py`, the checked-in vocabulary): against the annotation the
checker refused 4 of the 178 drawable two-voice finals (BWV 945, 995, 877 an early dominant's leading tone; 918 a
melodic 6th; 877 a leading tone rising to the final tonic), every refused tone Bach's own; 0 under the fix. The
same finals stamped in the wrong mode are still refused in 104 of 178.

**Fix.** `theory.grid_harmony_warrant.key_contract_licit` states the contract once; the draw reads it
(byte-identical); the checker ALSO admits a tone keeping it inside a retrieved span (L010's retrieved-gesture
clause, laws.md). Additive and falsifiable (must-accept + two must-reject fixtures; the accept fixture fails on the
baseline).

**Screen** (duetto + invention x Dm Am Em Gm C x seeds 1000-1019, `git archive` baseline in the same checkout):
177 pieces, every `.note` and `.mid` byte-identical, `unwarranted_chromatic` 56 -> 0, error-clean 116 -> 170.

**Left, recorded in cadence_redesign.md sec 11:** the annotation still does not state the gesture's harmony
(numerals over the close; a true per-beat reading is an ear-gated design); the N-voice Picardy residue (11 of 87
three-voice and 8 of 39 four-voice finals still refused, 16 of those tones a Picardy third the retrieved resolution
slot never declares) belongs to the N-voice lane. Seven unrelated pre-existing errors in the screen (span_boundary
x2, literal_repeat x2, range x3) are identical before and after.
