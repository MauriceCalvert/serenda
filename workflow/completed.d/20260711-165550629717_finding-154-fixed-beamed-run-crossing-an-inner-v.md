## 2026-07-11 (16:55) — Finding 154 fixed: beamed run crossing an inner voice engraves

Closed finding #0154 (harpsichord4 keyboard publish blocked by a shared-staff stem
collision). The filed diagnosis was WRONG: it read the collision as vordersatz_fill
doubling the melody at the unison. Dumping the real stream (rameau_moto/Am/42, bar 1)
showed soprano A4=69 vs fill A3=57 -- an octave apart, the fill already correctly below
the lead. The true cause: a running BEAMED soprano crosses a sustained inner fill within
ONE beam group (starts below it at C4 vs E4 at onset 1/2, rises above it at onset 3/4).
A beam is one stem direction, so per-onset "higher stems up" (S3.4) cannot hold at both
ends -> the group locks stem-down at 1/2 and the check rejects "both stem down" at 3/4.

FIX (engraving only, audio byte-untouched -- the preferred voicing fix would have moved
ear-approved pitches): when a beamed run shares a staff with another voice, oppose by
engraving VOICE NUMBER, not per-onset position -- the same identity fallback the exact
unison already uses (S3.4) and the case the shared-staff numbering (S3.3) exists for.
Because the numbering is register-derived, this equals the old physical-position result
wherever the voices do NOT cross, so every passing piece engraves byte-identically; only
the previously-rejected crossing now resolves. check_layout keeps opposition mandatory
(both-same still rejected, beam or not) and drops the higher-stems-up refinement once a
beam is present. Touched stem_assign.py (_by_number), layout_check_rules.py, notation
spec S3.4; two falsifiable fixtures.

VERIFY: both finding repros engrave; 57 notation tests pass; the positive fixture FAILS
on pre-fix code with the exact "both stem down at onset 1/4" reject; minuet/invention/
prelude .ly byte-identical between pre- and post-fix; rameau_moto .note/.mid byte-identical.

BOB (perceptual): nothing new to hear -- the composition is byte-identical, so the piece
sounds exactly as ear-approved on seeds 13/42/3331 (harpsichord4, Werckmeister/415). The
change is entirely in the engraved score, which does not touch the render.
CHAZ (architectural): a strict, register-derived extension of the existing unison identity
fallback, not a new rule; byte-identical for every non-crossing piece; the validator stays
falsifiable (opposition still enforced with a beam; a reject fixture proves it). Keyboard
harpsichord4 genres now publish the full urtext .mxl + PDF bundle, not audio only.
