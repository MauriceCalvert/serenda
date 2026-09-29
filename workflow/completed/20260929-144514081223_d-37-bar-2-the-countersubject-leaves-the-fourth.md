## 2026-09-29 (14:45) — D/37 bar 2: the countersubject leaves the fourth where the answer does

Duetto D/37 bar 2 (Bob's named fault: the countersubject carried onto the tonal answer mechanically, F#5-C5 tritone onto a C natural that rises to C#).

Root: counterpoint.answer.transport_line gave each countersubject note the answer's step at its ONSET. D/37's G is attacked on the half-beat under the answer's mutated A (answered at the fourth) but held through beat 2 against the unmutated F#3; the exact fourth made it C natural.

Fix (new counterpoint/answer_countersubject.py): a note takes the fourth only when attacked under a fourth run AND stressed there (its metrically strongest sounding point, onset on a tie); every other note takes the fifth. Bar 2 is now F#5 D5 C#5 A4 C#5 F#5. A first build that also pulled fifth-attacked notes into the fourth gave invention A/1013 an unwarranted_chromatic (the planner keys harmony at the onset) and was withdrawn; a block rule and a tiered rule were simulated and dropped (fallbacks).

Bach (two corpus reads over the 24 tonal answers): BWV 847's one-eighth mid-subject run keeps the countersubject at the fifth; the one regular note held across a run's edge (BWV 863) takes the prevailing step; 0/68 notes under fourth runs outside both keys; 0/35 chromatic semitones or tritones across step changes.

Screen (duetti + inventions 1000-1019 + D/37, same checkout): D/37 and duetto D/1016 move one note each (C natural -> D), duetto D/1012 redraws (prize_C_40_166 now refused), 0 errors everywhere. Library: duetto frame 93/366 tonal rows move, 7 refused; line frame 5/322, 0 refused. Residue left for a ruling: the exact fourth's lowered 7th in 13 duetto rows (24 before). Still open in D/37: the bar 24-25 seam (episode without free tail ends on F#5). Operator approved the piece by ear.
