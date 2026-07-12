## 2026-07-12 (06:50) — Imitative entry-seam physical-leap ceiling clamp (#0150)

Fixed finding #0150: short imitative genres overshot the harpsichord's physical
leap ceiling (VoiceCapability.max_leap = 24) at a section seam. The two repros
break at DIFFERENT seams in DIFFERENT renderers, so one principle is applied at
both true sources (the finding's "one entry-planner fix" premise was a
misdiagnosis).

fantaisie_canon (Dm/42) -- EXPOSITION seam (bar 3.1). The exordium's
collision-dodge octave picker placed voice 0's counter-subject high (F5=77) over
the answer while its subject had descended to E3=52: a 25-st jump. Fix:
exordium_safe_octave._find_safe_octave now excludes candidate octaves whose first
note leaves the actuator max_leap of the voice's preceding sounded note (mirrors
the R014 in-band hard filter); the preceding pitch + ceiling thread from
render_exordium through dodge_octave. Ceiling read from
scoring.voice_capability(v).max_leap -- the SAME source the checker uses (L017,
no literal 24).

fughetta (Dm/42) -- FINAL-CADENCE seam (bar 31). A voice that led the last
episode's UPPER line (voice exchange, A#4=70) then grounds as the cadence bass
(G2=43): 27 st. Cadence stamps render before the adaptive episodes (#0008), so
the cadence octave is fixed before its predecessor exists. Fix (D002): new
driver_cadence_reseat.reseat_cadence_seams runs after episodes and finalises the
final cadence's whole-octave placement from its realised predecessor, re-rendering
from the corrected spec (never patching a pitch, D008). Fires only on a breach ->
reachable cadences byte-identical; final cadence is last, so no new trailing seam.

Verify: fughetta 0 err (was 1), fantaisie_canon 0 err (was 1); fugue/invention
byte-identical; ricercar improved 2->1 (residual = a distinct pre-existing
episode-internal exchange leap, out of scope). Seed sweep 7/1000/1001 clean of
physical_leap. New falsifiable test tests/imitative_seam_leap_test.py (fails
pre-fix). lawcheck clean on all touched files; exordium/seam/cadence/entry/driver
targeted suites green. fantaisie_canon publish caveat LIFTED. Finding flipped to
implemented with Resolution.
