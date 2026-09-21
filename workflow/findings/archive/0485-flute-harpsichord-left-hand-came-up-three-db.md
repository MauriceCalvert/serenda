---
id: 485
slug: flute-harpsichord-left-hand-came-up-three-db
severity: low
disposition: implemented
scope: data/consorts/flute_harpsichord.yaml, mix.consort_keyboard_seat (the seat the accompaniment rule stacks on)
rules: []
blocked_by: []
---

# flute_harpsichord's left hand came up 3 dB when the global keyboard seat went to unity

## Problem

The global left-hand seat (`keyboard_bass_seat_db`) went from `-3.0` to `0.0` on 2026-09-18, by
the operator's ear, once the duck began following the carrier (#0483) and the seat was found to be
double-counting the duck depth. The accompaniment rule (render_mix.md section 5.3, rule B2) stacks
its `accompanying_keyboard_db` ON TOP of that seat, so `flute_harpsichord`'s two hands derive

- **before**: right hand `-6.0`, left hand `-9.0`
- **after**:  right hand `-6.0`, left hand `-6.0`

The left hand is 3 dB louder against the flute than it was. That `-6 / -9` pair was approved by
the operator's ear as a whole on 2026-09-16, in a four-round A/B
(`d:\downloads\serenda\sinfonia_flute_harpsichord_balance`, `listening_notes.txt`), so this is an
ear-approved mix changed by a ruling made on a different consort.

It is not obviously wrong — the same ruling's reasoning applies, and the hands' `-6` seat is
already twice the house duck depth behind the flute, so section 4.3's `min` leaves their ride flat
either way. But it was not re-auditioned, and it is not the operator's decision until he hears it.

## Repro

```
python -c "from mix.consort_loader import load_consort; print(load_consort('flute_harpsichord', voice_count=3)[1].levels)"
# (0.0, -6.0, -6.0)   -- was (0.0, -6.0, -9.0) before 2026-09-18
```

A render for the ear: `compose.py --genre sinfonia --consort flute_harpsichord --seed 1000 --render`.

## Suspected root

Nothing is broken; two global rules compose, and one of them moved. The question is only whether
the composed result still sounds like the balance he chose.

## What it touches

`flute_harpsichord` alone — it is the only consort where a keyboard accompanies solo instruments.

If the answer is that the left hand must go back down, the lever is a **per-voice
`duck_depth_db`** on that hand (or an authored seat, were the left-hand rule to release its
claim), NOT the global `keyboard_bass_seat_db`: that key is now carrying the operator's
2026-09-18 harpsichord ruling and must not be moved to fix a different consort.

## Operator ruling 2026-09-21

**RENDER ONE AND DELIVER IT FOR HIS EAR.** Change nothing else.

The code session's whole job here is to produce ONE `flute_harpsichord` sinfonia render (flac +
mid, Werckmeister III, A4 = 415) into `d:\downloads\serenda\f0485_flute_balance\` and STOP. Do not
adjust the balance first -- he is judging what the engine currently produces, and he judges B
alone, never an A/B.

Why a listen rather than a blind restore: he approved the flute+harpsichord hands as a PAIR on
2026-09-16, and a later harpsichord ruling made on a DIFFERENT consort raised the left hand 3 dB.
Restoring blind would overrule one of his own rulings with the other, unheard.

After he hears it: if the left hand is too loud, the lever is a per-voice `duck_depth_db` on that
one hand -- NEVER `keyboard_bass_seat_db`, which now carries his 2026-09-18 harpsichord ruling and
must not be moved to fix a different consort. This is the only consort where a keyboard accompanies
solo instruments, so nothing else moves either way.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.


## Bob delegation, 2026-09-21 -- and why this one still reaches the operator

Operator ruling: *"for everything that needs my ear, i delegate to bob"*. Bob is now the gate; a
clean Bob read releases a change and nothing waits on the operator.

**This finding is one of the four exceptions, and the reason is capability, not authority.** Bob
reads the `.note` -- the NOTES. He is blind to mix balance -- 3 dB on one hand behind a flute, which is where this finding's question lives, so
delegating it to him would not be a shorter route to an answer, it would be no answer at all.

So it proceeds WITHOUT blocking: build to the measurement, render, and DELIVER to
`d:\downloads\serenda\` with a one-line note of what changed and what to listen for. Do not wait
for a verdict and do not park the finding on him. He vetoes asynchronously if he disagrees, and the
finding closes on delivery.

## Resolution -- heard, and ACCEPTED as it stands. No code (2026-09-21)

**EAR-APPROVED.** Operator on `sinfonia_A_1000` through `flute_harpsichord`, rendered at the
CURRENT balance with nothing adjusted first: **"lovely"**. Delivered at
`d:\downloads\serenda\f0485_flute_balance\`.

So the 3 dB is accepted and the left hand stays at -6.0. The 2026-09-18 harpsichord ruling
SUPERSEDES the 2026-09-16 pair approval for this consort, now by ear rather than by inference --
which is what this finding asked for, since the newer ruling had never been heard on the consort
it silently moved.

Nothing is changed. Recording the two things that would otherwise be re-litigated:

- The per-voice `duck_depth_db` lever named below was NOT needed and is not built. If this ever
  comes back, that is still the lever -- NEVER `keyboard_bass_seat_db`, which carries his
  2026-09-18 harpsichord ruling and must not be moved to fix a different consort.
- The render was deliberately made with NO prior adjustment, so he judged B alone (his standing
  rule) rather than an A/B against a balance he approved five days earlier.
