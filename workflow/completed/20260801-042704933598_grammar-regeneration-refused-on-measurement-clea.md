## 2026-08-01 (04:27) — Grammar regeneration refused on measurement: cleaner faults, no modulation

Attempted #0204's regeneration end-to-end against canonical.db, measured it, and REFUSED it.
data/grammars/device_schedule/ was never written -- byte-identical to HEAD, md5 verified.

THE MEASUREMENT CAUGHT A TRAP. Every fault count IMPROVED: parallel_perfect 4 -> 2,
physical_leap 13 -> 10, errors 17 -> 12, cross_relation 11 -> 1. And 54 of 60 pieces LOST
their key journey -- every prelude now stays in its home key start to finish, 0 of 60
byte-identical. The lower cross_relation is the FINGERPRINT of the loss, not evidence of
better music: a piece that never modulates cannot produce a cross-relation. Reading fault
counts as quality would have shipped a capability regression that every automated signal
endorsed.

Root cause filed as #0231 (HIGH): detect_devices.py emits seven device names and D.modulate is
not among them -- its own docstring calls it a follow-on that was never built, detect_pass.md
S3 designs it, and base_recipes.yaml makes it the ONLY device carrying harmony op modulate. The
committed grammars came from the MODEL discovery (eight devices); phase 6 is DETECT (seven).
They are not interchangeable in vocabulary and nothing in the tree said so.

Two corrections to #0204 itself. Member.bars is INERT -- grammar_load validates it and no
runtime path reads it; walk.py's _degenerate uses only member.path and prelude_fortspinnung
sets schedule_lambda 1.0, at which members[] is not consulted. So the stale values cost ZERO
notes and the 'mispriced lambda dial' Impact claim is wrong; the defect is data honesty and the
misjoin hazard. And the bars delta cannot be reproduced as filed (0 ids in common after the
re-key) -- but the finding's own correction is confirmed exactly: MAX(tNote.bar) vs the naive
formula disagrees on precisely the 8 movements carrying tMovementMetre change rows, zero false
disagreements.

LANDED the safety half, which changes no note: extract_type_grammars now reads through
read_discovery and passes the stamp to assert_pieces_present, so the producer can no longer
join a stale discovery to canonical and write a wrong grammar OVER the committed files; and
device_bars.total_bars dispatches on schema (it was still reading vPiece, which canonical does
not expose). 9 new checks, each proven red against the un-fixed code.

Also found, worth its own finding: 12 of 77 ordinal-1 prelude movements are FUSED prelude+fugue
encodings that canonical_select PREFERRED over prelude-only ones (BWV 856 has three competing
encodings and the S6 vector picked the fused one). It corrupts any prelude slice.
