## 2026-08-24 (15:13) — Audible modulation: interior-cadence confirmation, mine, notation labels

Made the invention/duetto's key-area arrivals AUDIBLE, and labelled the interior cadences.

DIAGNOSIS (baseline, invention C/1000): the key journey's pitch content was present (F# in G,
Bb/C# in Dm) but only ONE cadence in 35 bars -- arrivals were bare key-switches, so the ear read
tonicisation en passant, not modulation. The render map showed plan_cadences is the WRONG lever
(its interior stamp ruptures the running 16ths); the right lever is the elided seam pivot
(_apply_seam_applied_dominant), which was ON for the prelude but OFF (and device-schedule-shaped)
for the imitative model.

FIX: a scoped `confirm_key_seams` brief flag (default off -> byte-identical) enables a new
`_apply_seam_applied_dominant_imitative` pass (episode owners, half-bar protos); Step 2 extended
it to non-fifth-up seams with the correct V/x numeral. invention/duetto opt in. Measured on
invention C/1000: C->G (V/V, F#), G->Dm (V/v, C#), Dm->C (V of home, B-natural) all announced,
0 errors, no cross-relations, 638->641 notes, rhythm unchanged. Prelude + every other genre
byte-identical (verified: imitative pass no-ops on figuration owners).

MINE: tools/mine_prelude_cadence.py -> data/mined/preludes/prelude_interior_cadence.yaml
(96 preludes, 338 interior cadences). Vocabulary: IAC 50% + HC 28%, PAC only 7.4%, median 1/piece.
Grades: dominant takes the occasional PAC, vi/ii/III take IAC, minor tonic Phrygian. Invention
uses this as its proxy (operator ruling) because the corpus can't state the invention's own
elided cadences -- finding 0326 (degree-arrival detector under-fires on elided cadences, ~0 on the
two-part inventions despite BWV 772's known midpoint cadence; parallels #0231).

NOTATION: restored the .mxl annotation overlay as <direction> marks (annotation_mx.py; the old
<lyric> sink that broke MuseScore import stays retired) so an audition mxl shows the analysis;
SOP updated (runbook S2/S5, annotation.md). Added interior-cadence LABELS: tonal.seam_pivots reads
the grid, the Mod mark reads "Mod G (V/V)" etc., the validator checks it (reject fixture added).

AUDITION: delivered d:/downloads/serenda/invention_C_1000 (flac + annotated mxl/pdf). Ear-approved
by the operator. Verified: targeted tests green, M008 clean on every new/edited module.
