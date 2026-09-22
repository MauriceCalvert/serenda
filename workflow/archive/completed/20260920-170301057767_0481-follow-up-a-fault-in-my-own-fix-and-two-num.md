## 2026-09-20 (17:03) — 0481 follow-up: a fault in my own fix, and two numbers corrected

Findings drain, unattended. Correcting #0481's landing (`082c2f60`) the same day.

THE FOLLOW-ON FAULT. My fix computed the SHARED seat clamp for every draw, including the N-voice
path that never reads it. An N-voice gesture seats each voice independently, so the draw only
requires that no single line is stuck; it never requires one shift legal for all lines at once. On
the sinfonia's own consort 18 (key, final) pairs have no such shared shift, and `sinfonia C` seeds
1003 and 1008 aborted on my clamp's own refusal -- a final the draw had already approved. Fixed by
passing `compasses` to `_octave_shift` only for the two-voice frame; both seeds now compose clean
(25 bars/475 notes and 32 bars/554 notes, 0 errors). `_seat_to_compass`'s `if seat else shift` --
a silent fallback I had introduced -- is now an assert, and `seat` is required so no caller can omit
it.

WHY MY TESTS MISSED IT, WHICH IS THE LESSON. They built their scoring with `keyboard_scoring`, whose
two hands union into ONE body compass (29-89) -- so wide that a shared seat almost always exists. On
it, ZERO three-voice finals lack one. The sinfonia composes on `sinfonia_trio`, seated (60,91) /
(53,76) / (34,69), where EIGHTEEN do. A test written on the keyboard default cannot see a narrow
instrument's problem at all. The end-to-end checks now resolve the ROSTER's own scorings through
`driver_pipeline._resolve_scoring`, one per distinct compass shape, and walk every distinct start of
the seeded pool. I re-introduced the bug and confirmed they now FAIL on sinfonia, rather than
assuming it.

TWO NUMBERS I REPORTED WRONG.
  claimed "144 of 160 fully error-clean" -> actually 128 of the 144 PRODUCED pieces are error-clean
  claimed (silently) 160 pieces swept   -> 144 produced, 16 refused
The first sweep was tallied over `.trace` files, and a REFUSED seed still writes one (#0377 writes
the brief and trace at the subject draw), so 18 refusals counted as clean pieces. The commit message
on 082c2f60 carries the wrong figures and is on master, so the finding's own CORRECTION section
supersedes it.

THE CORRECTED SWEEP (fixed build, same 160-cell set):
  genre       produced  refused  range errors  error-clean
  invention      40        0          1             28
  duetto         24       16          0             20
  sinfonia       40        0          0             40
  canon          40        0          0             40
The headline is unchanged: 122 range errors in 16 of 200 pieces -> 1 in 1 of 144 produced, and the
sinfonia's 14 bass range errors are still 0.

NONE OF THE 16 DUETTO REFUSALS IS MINE -- checked, not assumed. For every one of the 18 refusing
seeds the seat filter is a NO-OP: the same BWV and the same bar count is drawn with and without it.
They are three pre-existing classes, now measured and filed as #0505 (16 of 40 duetto seeds refuse):
the far-point pile against its block (10), #0499's episode underfill (4), and a message-less
`assert start < end` in `render_seams._span_is_dominant_prep` (2) that gives the operator only
"FAILED: AssertionError".

Gates: full lawcheck clean (not just --new-only), validate 470, 202 cadence tests + 15 seat tests
green, both touched modules under the M008 cap (measured directly).
