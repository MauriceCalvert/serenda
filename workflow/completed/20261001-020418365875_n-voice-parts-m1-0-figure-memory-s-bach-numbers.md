## 2026-10-01 (02:04) — N-voice parts M1.0: figure memory's Bach numbers measured and committed

M1.0 (figure memory's Bach measurement) committed in two commits on s/nvoice-parts: M1.0a the miner (tools/
mine_figure_memory.py + eight item modules, the shared canonical.db reader, the pre-registration, populations
m1_pilot/m1_carry through a new `actuators` selection family; the population schema takes a list of actuator
counts) and M1.0b its artefacts in data/mined/nvoice/figure_memory/, staged from the committed tree.

Reproductions (stops), all exact: F1 the pilot's 11 movements (corpus_carry_probe.out); F4 the beat-parallels
archive's weak attacks (2599 attacks, .246 dissonant, .161 perfect, 384 held, 130 held-unresolved = 18.15 per 100
bars); F3/F7 texture_2v's 129 owner changes.

Readings: F3's decision rule holds -- a hand's carry from its own last running note has median 5 st against 17 from
the outgoing hand (121 changes; own below outgoing in 111) -- so M1's carry across gaps stands. F1 pilot: pattern
846/847/999 (shape 74/114), running 8 (shape 2/193, barline <=2 98/193). F7 echo at N=2 owner changes .271 (35/129;
the N=3/4 prior .139). F8: Bach essentially never rubs a semitone against the sounding root (beat grid 0.056 per 100
notes). F2 pilot openings third/sixth/fifth-or-octave .29/.18/.24; perfect-then-perfect across the barline in
similar motion .046-.095 of perfect openings. F5 <=1-beat family 44.7 arrivals per 100 bars, (1,2] beats 65.8.

Decided at M1.0 (coordinator, under the delegation): CARRY keeps double stops as the pilot reads them -- the spec's
whole-movement refusal dropped 26 of 41 (847 among them); FM S2.1 amended. F2's runner reads F1's (one home).
Restaging the populations also brought the staged populations file up to the 2026-09-29 corpus build (no member of an
existing population moved). M1.0's 55-compose runtime baseline (A.0 R23) is recorded under
output/nvoice_parts/m1/runtime/before (mean 6.3 s, max 7.8 s at 8 concurrent; 2 SD refusals as on k12c).
Next: M1.1.
