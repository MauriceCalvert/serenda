---
id: 482
slug: a-retrieved-close-too-wide-for-the-compass-is-drawn-anyway-and-loses-the-seed
severity: medium
disposition: open
scope: cadence.cadence_retrieval, cadence.final_coverage, cadence.cadence_gesture_render
rules: [E010, L030]
blocked_by: []
---

# A retrieved close too wide for the compass is drawn anyway, and loses the seed

## Problem

`cadence_gesture_render._octave_shift` seats a retrieved Bach final by one whole-gesture shift, then
applies three safeties: raise off the bass floor, raise off the top floor (#0316), and lower under the
top ceiling. The ceiling safety only lowers `while lo_low + shift - 12 >= bass_floor`
(cadence_gesture_render.py:76-80), so a gesture WIDER than the compass can hold is left where it is,
"for the checker to report (D015)" (:64-66).

The checker reports it as `range`, which is an ERROR. Under E010 the piece is then not fit for
audition, so the seed is lost. Nothing upstream refused it: the final was drawn, and the compose
reports success.

The draw already filters a final on mode, metre, surface currency and voice count
(`final_coverage.final_drawable`, `cadence_retrieval`), and `brief_resolver_metre` refuses at resolve a
metre whose final cannot be drawn. Compass fit is the one seating property it does not ask about, even
though the seating rule is a pure function of the drawn gesture, the key and the two voices' bands.

## Repro

Master `7f1345eb`, worktree `s/prelude-voices` (only uncommitted change in the import closure is the
#0480 spelling fix, which moves no pitch):

```
compose.py --genre toccata_prelude --seed 1 --out <dir>
```

G major, 29 bars, **12 errors**, all `range` in the close: bars 28-29, soprano G6 and F#6 against the
soprano band's F6 ceiling (`toccata_prelude_G_1.trace` FAULTS block). Seeds 2, 3, 4 and 5 of the same
genre are error-clean, so this is one seed's drawn final, not the genre.

## Coverage

Measured in the N-voice prelude S0 finals census (`data/mined/nvoice/finals_census/`, uncommitted):
- the top rank escapes its range under `keyboard_scoring` in **.243** of 4-voice seatings;
- at 3 voices, .289 of major and .444 of minor 4/4 draws cannot be held by two hands at a 12-semitone
  span (the operator's 2026-09-17 ruling filters those at the draw for keyboard 3- and 4-voice presets).

This finding is the 2-voice sibling of that ruling: at 2 voices nothing filters, and the seed is lost
instead.

## Impact

- A lost seed on a genre the operator auditions by seed set (prelude, toccata_prelude, invention).
- It cannot be told from a generation fault by the dashboard: the error kind is `range`, the same kind a
  runaway figure would raise.
- The N-voice work needs this decided for its own baseline hearings and for every S1 gate, where a seed
  refusing or erroring inside a stage's prediction is a hard stop.

## Fix sketch

Ask compass fit at the DRAW, where mode, metre, surface and voice count are already asked: a final
qualifies for a (key, scoring) only if its seating rule places every line inside its voice's band. That is
the same computation `_octave_shift` performs, so it belongs in one shared function both call (L017),
not a second reading. Then a piece either draws a seatable close or refuses at resolve with the gap
named (L030), never composes a piece the checker must reject. Decide with the operator whether the
2-voice presets filter on compass fit alone or, like the keyboard N-voice presets, on hand span too.
