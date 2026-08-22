## 2026-08-15 (18:08) — Harpsichord duck fill 1.02 -> 1.0; canon_G_101 published as 015

## Operator ruling (2026-08-15, after the A/B audition)

"publish canon_G_101. set default fill to avoid blurring."

Supersedes the "deliberately NOT changed here" note at the end of the previous entry
(log 20260815-151338712340): the operator heard the A/B and ruled on the fill.

## Change

`data/consorts/harpsichord.yaml`, `harpsichord3.yaml`, `harpsichord4.yaml`:
`balance.duck.default_fill` 1.02 -> **1.0**.

A fill above 1 overlaps the next onset ON PURPOSE -- it is how a SUSTAINED library is
told to glide from one note into the next instead of re-attacking. A harpsichord is
plucked: there is no glide to trigger, so the 2% overlap bought nothing and blurred every
note-join. At 1.0 the ducked note releases exactly as the next plucks -- maximum
connection, no overlap -- which is also what the instrument mix's own `legato: {fill: 1.0}`
already does for the LEAD voice, so the two roles now agree.

Scope is the three harpsichord consorts, the ones the audition covered. The SUSTAINED
consorts keep 1.02 (florence 1.15), where the overlap is the whole point.
`piano` / `clavichord` / `organ` still carry 1.02 and have NOT been re-auditioned -- the
same physics argument applies to piano and clavichord, but that is an ear call, not mine.

## Measurement

canon G seed 101, same seed as the audition:

- same-voice overlaps in the `.human.mid`: **74 -> 0** (and stolen notes stay at 0).
- `.note` and score `.mid` byte-identical throughout: composition untouched.

## Publish

`tools/compose.py --genre canon --home-key G --seed 101 --publish`
-> `publish/015_Canon_G_Major_Harpsichord` (24 bars, 220 notes, 10 errors, 0 warnings;
the errors are the known `chord_not_stated` instrument, not a regression).

## Issue found and filed

The published bundle ships the generated REAPER `.rpp` -- a build intermediate carrying
absolute machine paths. Finding **#0303** (filed as #0301, renumbered at integration --
master had already taken 0301 and 0302); out of scope here, and it needs a decision on
what the bundle IS (the runbook and the publisher also disagree about `.human.mid` /
`.mxl`) rather than a patch.

## Gates

103 targeted tests green; lawcheck --new-only clean; validate.py OK (294 findings).
