---
id: 401
slug: mixed-consort-engraves-the-hands-on-unbraced-staves
severity: low
disposition: open
scope: output
rules: []
blocked_by: []
---

## Problem

A consort that mixes a keyboard with a single-line instrument (`flute_harpsichord`: flute + harpsichord
right hand + left hand, docs/Tier3_Design/consort_hand_binding.md) engraves every voice on its own unbraced
staff. `output.staff_layout.config_for` decides the policy by the body SET: one body is a grand staff,
anything else is `one_per_voice`. Two bodies (flute, harpsichord) therefore give three separate staves in
one `StaffGroup`, where the obbligato score is a flute staff over a braced harpsichord grand staff.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --consort flute_harpsichord --no-pdf --out output\sinfonia_flute_harpsichord
```

`output\sinfonia_flute_harpsichord\sinfonia_C_1000.ly`: `\new StaffGroup` holding `\new Staff = "p0"`,
`"p1"`, `"p2"` -- no `PianoStaff`/`GrandStaff` for the two harpsichord voices.

## Coverage

Engraving only (`.mxl`, `.ly`, `.pdf`); the `.note`, `.mid` and `.human.mid` are unaffected.

## Impact

The published score of a flute + obbligato harpsichord piece does not read as one: the harpsichord's hands
are not braced as one instrument and the right hand's staff is not grouped with the left hand's.

## Fix sketch

A per-body policy (notation_output.md S3.2): each body with two or more voices gets its own grand staff,
each single-voice body its own staff, grouped top to bottom in voice order. The staff-assign fold then runs
per body. Its own session: the engraving layer was outside the consort ruling.
