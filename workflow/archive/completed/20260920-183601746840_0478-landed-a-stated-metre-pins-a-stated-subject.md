## 2026-09-20 (18:36) — 0478 landed -- a stated metre pins, a stated subject length refuses, and the .brief cannot be loaded at all

The ruling this finding asked for, taken and implemented: a brief-stated value is PINNED
where the Form reads it and REFUSED where nothing does. Never silently ignored, which is
the one thing both readings of the question agreed on.

METRE PINS. `resolve_metre` now takes the raw brief beside `merged` and returns the stated
metre, held to `metre_palette` -- the figure pool, intersected with the peer-rhythm profile,
less `metre_exclude`, then narrowed to the metres whose Bach final can be drawn for this
mode, running value and voice count. So the pin is not "force a time signature": it is asking
the genre for a piece it can actually CLOSE, and a metre outside that set refuses naming the
palette rather than falling back to the draw.

Confirmed on the prelude at seed 34: no metre key draws 9/8 (23 bars, 536 notes) and is
byte-identical to the inline compose; `metre: [3, 4]` composes in 3/4 (23 bars, 392 notes,
0 errors). The CLI sets no metre, so no inline compose moves.

`publish_folder._PASSED_KEYS` gains `metre`. No flag sets it, so a published piece was
re-composed on a re-DRAWN metre and reproduced only while the palette was unchanged -- and it
changed on 2026-09-17, when the prelude's close filter unlocked 2/2 and 9/8. Now it is pinned.

SUBJECT LENGTH REFUSES where the Form has no subject. Two of the five Forms read the brief
through `merged` (imitative, periodic) so stating it already pinned it; device_schedule,
prelude_arch and solo_line return an INERT 1 without reading the brief. The guard sits in
`resolve_subject_length` -- the seam that knows both what the brief asked and what the Form
answered -- rather than in three models. Restating the inert value still round-trips.

THE FINDING'S OWN PREMISE WAS WRONG, and that is the bigger news. It argued from "a re-compose
from a .brief reads them too". A written .brief cannot be re-composed AT ALL: it is refused on
nineteen keys -- `composition_model` (renamed to `form:` in a hard migration) plus eighteen the
input allowlist does not admit, because `brief_dump` serialises the RESOLVED brief field for
field into a file that is read as INPUT. Every .brief this system writes is unloadable, and the
module docstring calls it "a faithful, reproducible snapshot". Filed as #0506 with the fork it
needs a session for. `publish.cmd` is unaffected -- `publish_folder` extracts nine allowlisted
keys rather than feeding the file back -- which is why nobody had noticed.

The fix stands on other evidence: `metre` and `subject_length_bars` are both LEGAL brief keys,
so a hand-written brief (the documented positional argument) set them and was dropped.

BOB, BLIND, ON THE 3/4 PIN -- and this is the one that needed care. He refused it and answered
the metre question directly: the twelve-semiquaver cell groups 6+6, so the ear hears compound
duple while the barline insists on three, and beat 2 is unarticulated in fourteen of twenty-three
bars. The obvious reading is that my pin forced a figure drawn for another metre into 3/4. IT DID
NOT: seed 33 DRAWS 3/4 with no pin and its bar 1 carries the same axis cell (D5 C5 D5 F5 A5 F5 D5
A5 F5 D5 A4 A#4). Same shape, drawn rather than pinned, 0 errors and 0 warnings. So the fault is
the genre's own 3/4 and not the feature -- filed as #0507 with both pieces as evidence, and with
Bob's own control in it (bars 19-21, in quavers, DO group in three, which is what makes the case).

One edge closed on the way: a Form that follows a model piece (`pinned_metre`, the solo line)
never reaches `resolve_metre`, so a brief contradicting it was dropped silently; it now refuses at
the call site. cello_prelude seed 1000 still composes unchanged.
