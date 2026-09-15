---
id: 398
slug: gait-seam-rules-stricter-than-bach
severity: low
disposition: open
scope: gait.gait_bass, gait.gait_span
rules: [D012, D013]
blocked_by: []
---

## Problem

At a gait span's seams, the dances' bass must sit a third or sixth under the melody. That is
stricter than Bach.

- **The rule.** `gait_bass._gait_bass_candidates` (the `seam_mel_midi` branch) refuses a seam bass
  whose interval under the seam melody pitch is a unison, octave or fifth
  (`PIECE_PERFECT_SEMITONE_CLASSES`). It also refuses a fourth, which is not in
  `_CONSONANT_ABOVE_BASS`.
- **Where it applies.** `gait_span._bass_beats` sets the seam pitch in two places:
  - the span's first strong beat (the cadence-to-span seam, except at the piece's opening);
  - the span's last strong beat, against the span's LAST melody note (the span-to-cadence seam).
    That note may be a weak attack sounding over the held bass.
- **Bach.** In the 14 two-voice Bach bourrées (`canonical.db`), at a bar's last weak attack over a
  held bass, the interval is a perfect one 38.8% of the time and a fourth 10.2%. Measured in the
  #0362 session (activity log 2026-09-15 21:45).
- **Why the rule exists.** It is a proxy. It stands in for a parallel-perfect check against the
  cadence stamp that follows, which the span renderer cannot see. D012 forbids applying a Fux-strict
  rule uniformly. The proxy also shrinks the legal set: the #0362 aborts ran out of basses partly
  because C was perfect and G a fourth under the seam.

## Repro

Read on the tree 2026-09-15 (`33f7155e`):

- `src/gait/gait_bass.py`, `_gait_bass_candidates`, the `if beat.seam_mel_midi is not None:` block;
- `src/gait/gait_span.py`, `_bass_beats`, the two `seam_mel = ...` assignments.

The Bach figure was measured over every bar's last weak attack, not only at span seams.
Re-measuring at the exact position (the last weak attack before a cadence) is part of the work.

## Fix sketch

1. **Measure first.** Get Bach's interval distribution at the span-to-cadence and cadence-to-span
   positions specifically (read `data/mined` first, then `canonical.db`).
2. **Replace the proxy with the real check.** The span renderer sees the abutting cadence stamp's
   first vertical (a render-order or plumbing change) and refuses only an actual parallel perfect
   across the seam (D013, at common offsets).
3. **Keep a preference only if measured.** If Bach prefers imperfect intervals there, keep that as a
   ranking preference, never as legality.
4. **Verify by corpus measurement.** Compare the realised seam intervals over a seed sweep with
   Bach's. Do not use a blind A/B: the operator finds dances too simple to judge that way (#0389).

## Why its own session

It changes the bass of every periodic dance at its span seams. It needs a corpus measurement at a
position nobody has measured yet, and a change to what the span renderer can see of the next
cadence. Related: #0389, which cites this rule and works in the same module; its root is the line's
shape, not the seam legality.
