---
id: 516
slug: an-entry-line-sounds-above-the-frames-own-apex-ceiling
severity: low
disposition: open
scope: planner.register_frame_draw (the drawn apex vs the hand's planning band), planner.register_script_costs (the entry span's candidates), subject_source_register_admits
rules: [L003]
blocked_by: []
---

# Six of twelve inventions plan an entry whose line sounds above the apex the frame drew for that hand

## Problem

With the entry span's window stated as its line's real extent (#0514),
`plan_invariants_register._apex` -- apex supremacy: a corridor-shaped voice sounds below
`frame.apex.midi_by_voice` everywhere -- stops proving clean. It was never proving anything before:
the old window was `seat +/- 3` semitones and no line occupied it.

## Measured

Twelve pieces, `invention` x C, G, Am, Dm x seeds 1000-1002: **6 apex_supremacy rows across 4
pieces**, every one of them the upper voice, every breach 1 semitone.

| piece | row |
|---|---|
| C/1000 | `v0 bar 16: seat 79 sounds [78,86], hi > apex 85` |
| C/1002 | `v0 bars 3, 9, 34: seat 72 sounds [79,86], hi > apex 85` |
| G/1002 | `v0 bar 27: seat 72 sounds [79,86], hi > apex 85` |
| Dm/1000 | `v0 bar 7: seat 74 sounds [81,86], hi > apex 85` |

The DP already prices the breach (#0514: the semitones a window sounds above the ceiling, co-equal
per D016) and that removes the breaches it can -- `Dm/1001` went from 2 to 0. What remains is where
the only cheaper seat is a whole octave down, which costs ten semitones of home distance to save one
of ceiling.

## The suspect, unconfirmed

The harpsichord's right hand has `range: [53, 89]` and `tessitura_high: 84` -- the planning ceiling,
the #0018/OD-4 ruling that "lines VISIT the keys above c''', they do not live there". The frame's
drawn apex for that hand is **85**, one semitone ABOVE its own planning ceiling, and
`register_frame_draw._feasibility_violations` checks the drawn HOME against the planning band but
never the drawn APEX. So the frame may be drawing an apex the hand's own tessitura rule already puts
out of bounds -- and the subject draw may be admitting subjects against a different apex again:
`arc_planner.voice_register_apex`, which `subject_source_register_admits` shares, computes
`53 + 0.8 * (84 - 53) = 78`, seven semitones below the frame's.

**Three apexes for one hand (78, 84, 85) is the thing to settle first**; whether any entry line is
genuinely too high is downstream of that. Do not chase the six rows before the arithmetic agrees.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1002 --out output\f0514 --no-pdf --mechanical
```

`R4 Ladder entry:` in the `.trace` names each row; `R1 Register frame` gives the drawn apex.

## Severity

Low while the imitative regime is dark and report-only (#0517): nothing refuses and no note moves.
It becomes gating at S7, and it must be settled before **S4** seats entries from this plan -- an
entry seated at a ceiling-breaching target would put the breach in the notes.
