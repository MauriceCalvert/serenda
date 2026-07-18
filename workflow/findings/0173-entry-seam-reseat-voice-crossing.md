---
id: 0173
slug: entry-seam-reseat-voice-crossing
severity: low
disposition: open
scope: composition_model ; planner
rules: [L004, D012]
blocked_by: []
---

# The interior-entry seam reseat can cross the voices (soprano below bass) on a high subject

`_reseat_entry_to_predecessor` (imitative `render_body`) whole-octave-shifts a development
entry toward its realised predecessor when the seam would exceed the actuator's physical
leap ceiling (the #0150 cadence reseat, extended to interior entries, via the shared
`seam_octave_shift`). `seam_octave_shift` guards the voice's COMPASS and preserves every
vertical interval CLASS (whole-octave), but it does NOT guard voice ORDERING: when the
predecessor sits far below a high subject entry, the minimal shift that reaches it can drop
the upper voice below the lower one, a persistent crossing (L004; hand identity lost, #0015).

This is a warning, not an error -- it trades an unplayable `physical_leap` ERROR for an
ear-judged crossing WARNING, a net improvement -- but the crossing is a real texture change
the operator's ear should rule on, so it is filed rather than left silent (D014).

## Repro

`python tools/compose.py --genre fughetta --home-key C --seed 42`

The bar-5 soprano (voice 0) statement entry wants octave 6 (C6) but its counter-subject tail
descends to A3 (57) -- a 27-semitone seam. The reseat shifts voice 0 down one octave to C5 to
reach A3; C5 now sounds BELOW the bass counter-subject for ~half a bar:

`voice_crossing @ 35/8 voices=(0, 1): voice 0 sounds below voice 1 from 35/8 to 6 (persistent
crossing, L004; hand identity lost, #0015)`.

No single-octave placement is both reachable-from-A3 and above the bass, because the subject's
own soprano line dives low (the CS tail) then wants to re-enter high -- so the tension is
inherent to this subject, not to the reseat mechanism alone.

## Fix direction (not built)

Make `seam_octave_shift` (or a per-voice bound passed to it) crossing-aware: cap the shift so
the reseated voice stays on its register side of the neighbouring voice's realised pitches over
the entry window, choosing the least-leap placement that neither breaches compass nor crosses.
When no placement satisfies both (a genuinely boxed subject), prefer the ear-judged crossing to
the unplayable leap (the current behaviour) and keep the warning. The deeper alternative is to
prevent the CS tail from diving so low in the first place (the predecessor, not the entry), which
is free-material register work, larger and separate.

## Skipped 2026-07-19 (overnight run) -- unconfirmable on the only repro (genuinely boxed in) + taste gate

Skipped: I cannot CONFIRM the proposed fix does anything, because the only known repro is genuinely
boxed in, and confirming a crossing-aware shift needs a case where a non-crossing placement exists and
the current code picks a crossing one -- which this finding does not provide and I could not
manufacture within the run without a search loop.

The finding's own repro (`fughetta C/42`, bar-5 soprano entry) states outright: "No single-octave
placement is both reachable-from-A3 and above the bass" -- so the subject is boxed in and the fix, by
its own design, KEEPS the crossing warning here (it only prefers a non-crossing placement where one
exists). So implementing the crossing-aware cap and recomposing this repro would show NO change (the
warning stays), proving nothing (E007: a fix that never fires on any available case is unverifiable).
This is also warning-level, not an error, and already a NET IMPROVEMENT over the pre-#0150 unplayable
`physical_leap` -- so there is no fault to clear, only a texture-quality preference (crossing vs leap)
that is the operator's ear to rule (L004 permits intentional crossing; whether THIS crossing is worse
than the alternative is taste). Bounded and real, but unconfirmable + taste-gated overnight. Left open;
a confirming attempt needs a seed where the reseat currently crosses AND a non-crossing octave is
reachable, or the deeper predecessor-register fix (keep the CS tail from diving so low), which is
larger free-material work.
