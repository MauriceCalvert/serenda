---
id: 401
slug: mixed-consort-engraves-the-hands-on-unbraced-staves
severity: low
disposition: implemented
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


## Resolution (2026-09-20)

**The grouping is per BODY and the staff assignment is untouched.** The fix sketch called for a
per-body policy with "its own grand staff"; measuring the case showed no new layout policy is
needed at all. `flute_harpsichord` is three voices on three staves and that is CORRECT -- each hand
is its own voice, so nothing migrates between them. What was missing was only the score TOPOLOGY:
the two hands were not braced, and the right hand's staff was not grouped with the left's.

`staff_layout.body_runs(scoring, voices)` is the one definition both writers read (A007): the voices
split into consecutive runs sharing one `voice_bodies()` id, each run tagged with that body or None
when it is a single voice. A body whose voices are NOT adjacent is refused -- a brace spans a
contiguous run of staves, and regrouping the score into an order it does not have would be a fix
that fixes things.

* **LilyPond**: a run of two or more is wrapped in `
ew PianoStaff << ... >>` inside the existing
  `StaffGroup`. The repro now engraves `
ew Staff = "p0"` then `
ew PianoStaff` holding `"p1"`
  and `"p2"` -- a flute staff over a braced harpsichord pair.
* **MusicXML**: `part_list` takes a run rather than a per-part `braced` flag and wraps the run in one
  braced `<part-group>`, with a `<group-name>` when it spans more than one part (each hand then
  prints no part name, so the instrument is named once). It moved to `output/musicxml_parts.py`;
  `musicxml_writer` was at its M008 cap.

### Verified, and what does NOT change

| piece | result |
|---|---|
| sinfonia + `flute_harpsichord` | flute staff over a braced `PianoStaff`; `<part-group>` spans P2-P3 |
| invention + `harpsichord` (grand_staff) | `.note`, `.ly` and `.musicxml` byte-identical |
| sinfonia + `sinfonia_trio` (distinct bodies) | `.note`, `.ly` and `.musicxml` byte-identical |
| cello_prelude + `cello_solo` (single_staff) | `.note` and `.ly` byte-identical |

Engraving only, as the finding says: no `.note` anywhere changes. `tests/staff_body_group_test.py`
covers the four shapes plus the reject fixture (a body whose voices are interleaved).
`docs/Tier4_Specs/notation_output.md` is updated in all three places that stated "one staff per
voice, no brace".

### Its repro had expired too

The command in this finding pins `--subject prize_C_1010_13`, which is no longer in the committed
library ("pinned subject_stem 'prize_C_1010_13' is not in committed frame"), so the repro refuses
before it engraves anything. The same compose without the pin reproduces it exactly. That is the
fourth expired repro this drain met -- see `workflow/todo.md`.
