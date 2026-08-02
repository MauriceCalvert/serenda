## 2026-07-23 (11:33) — Tier-2 T4: cadences + phrase/section/form over bach_clean

Built Tier-2 layer 4 (spec bach_clean_decoration_interpretive.md T4): cadence list +
coarse rhetorical phase map, as dated-snapshot parallel tables `tCadence` + `tSection`
keyed to `tPiece.ID` (never mutates tNote; method/confidence/run_date).

DESIGN (analysis-first): tHarmony flickers ~5-15 micro-chords/bar over 2-voice slices,
so adjacent-span cadence logic is meaningless. The flicker-immune signal is BASS +
SOPRANO scale-degree at metric arrivals (real notes). Degrees are read from existing
tables (A007): tNoteDeco.degree (HOME key) for the final cadence, tNoteRole.local_degree
(LOCAL key) for interior cadences.

Modules (analysis/interpret/, pure core / imperative shell, M008-clean):
- cadence.py       classify(approach_deg, arrival_deg, soprano_deg, mode) -> PAC/IAC/
                   plagal/HC/Phrygian/deceptive/unknown; strength 1-5 (PAC=5 mirrors the
                   D017 final-cadence weight); unknown marks a non-cadential arrival.
- cadence_scan.py  final_arrival (last tonic in the closing bass region, OFFSET-anchored
                   -- NOT tNote.bar, which is unreliable for multi-movement containers,
                   #0155) + interior_arrivals (strong-beat bass at a >=5x-median agogic
                   ARREST) + bass_voice/median.
- section.py       coarse exordium/body/conclusion from key areas (consecutive same-key
                   areas coalesced first, so a granular detector doesn't yield 1-bar
                   slivers); subjective, low confidence (verify tail).
- cadence_schema.py / cadence_build.py  schemas + driver (--db --run-date).

Falsifiable validators (E007), 11 tests each with a reject fixture:
- cadence_test.py   PAC needs V->I + soprano 1 (reject: soprano 3 -> IAC; bass 7 -> IAC);
                    IV->I plagal; ends-on-V HC (reject: minor b6->5 -> Phrygian); V->vi
                    deceptive; deg3 arrival -> unknown.
- cadence_scan_test.py  bass=lowest; closing-tonic anchor; interior needs strong beat +
                    5x arrest (reject: short off-beat -> none); same-key runs coalesce.
- cadence_build_test.py  end-to-end: a V->I C-major close yields one is_final PAC at the
                    last bar and the D017 gate does not flag it.

CALIBRATION (predict-before-run, stopped on surprise): interior arrest first flooded ~24
cadences/piece; corpus sweep showed 1.5x->14, 3x->5.3, 5x->1.1, 8x->1.1 per piece, so
5x-median is the repose threshold (D017 "interior cadences are rare"). Final anchor first
used tNote.bar and mis-picked on big containers (maxbar 2230!); switched to offset-order
(last tonic in the last 8 bass notes) -> final_unknown 86->39.

Full-corpus run (scratch, decorate->build->harmony_build->nct_build->cadence_build):
882 pieces, 2,554 cadences, 2,639 sections. FINAL cadence: PAC 55.9% + IAC 34.8% +
plagal 2.6% = 93.3% authentic; HC 1.4%, Phrygian 0.5%, deceptive 0.5%; unknown 4.4% (39,
all named -> the verify tail). Final onset median = 1.000 of piece length (at the true
end). INTERIOR cadences 1.9/piece, skewing to the weaker IAC/HC (as expected).
D017 GATE: 882/882 pieces get an is_final row; 39 flagged type=unknown (falsifiable).

KNOWN LIMITATIONS (D014 escalation refs): (1) tCadence.bar inherits tNote.bar, unreliable
for ~27 whole-movement containers (#0155, upstream; consistent with T1-T3 which also use
tNote.bar). (2) tSection is coarse/subjective (confidence 0.2-0.4, the spec's verify
tail). (3) interior-cadence recall is conservative (5x arrest under-detects rather than
floods; some real modulation cadences missed -- acceptable per D017).
