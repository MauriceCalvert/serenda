## 2026-09-14 (22:01) — Subject-demo score: spell the minor raise, bar it in the subject's own metre

The DCP sweep died in its output stage -- `AssertionError: non-white-note pc 6 (midi 66)`
in `output/subject_demo_spell.split_note` -- after the search pool for frame 1 had already
finished, so the frame's whole search was thrown away and the remaining three frames never
ran. Two defects in the demo's SCORE path, one root each; both surfaced by the same run.

**1. The speller still knew only white notes.** Stage E (`d173ab03`, 2026-09-02) made the
demonstration SOUND the minor melodic raise -- `theory.leading_tone` raises degree 7 unless
it is left by a descending step, and the degree 6 stepping up into it -- threading
alterations through `subject_demo_timeline`'s solo / pair_lines / realised sections. The
MIDI path was threaded; the score path was not. `subject_demo_spell` kept the pre-stage-E
invariant "every note in the canonical key is a white note" and asserted out on the first
F# it met. The speller now spells the two raisable degrees (F# / G# in the canonical A
minor, both sharp per definitions.md sec 9) and rejects every other accidental with a
message naming the rule -- one `spell()` returning (letter, alter, degree), shared by
`ly_pitch` and `split_note`, reading its letters off `output.pitch_letters` rather than
restating them. A major line carries no alteration at all, so C major stays all-white.

**2. `_ENGRAVE_METRE` was hardwired to 4/4** ("subjects are 4/4 (bar-rate)") -- false since
the 3/4 frame landed 2026-08-30, and silently destructive, not merely cosmetic. The
timeline advances by a GAP of its OWN bar length, so engraving a 3/4 demo against a 4/4 gap
put each section's `content_end` a quarter-note early and DROPPED every onset after it. The
committed `3-4_1bar_bar_2v` library shows it: `prize_Am_2_01`'s subject is nine notes
(degrees 1 5 2 3 5 4 5 6 7, a full 3/4 bar) and its committed `.ly` engraves six and a
half-rest -- three notes gone from every section of every 3/4 score. The engraver now takes
the metre from `DemoTimeline.metre` (the pair's own) for the bar length, the BarGeometry and
the `\time` token.

**Two stale tests drained**, both red on master before this change, neither caused by it:
`subject_demo_test.check_demo_pitches_are_white_notes_in_the_canonical_key` has been failing
since stage E -- its fixture DOES reach the raisable degrees, through the 10th/12th exchange
where the CS is shifted -- and it is re-aimed to the current contract (naturals plus exactly
{F#, G#} in minor, nothing in major), with a second fixture that reaches degree 7 from below
on the subject line itself. `notation_spelling_test.check_descending_melodic_minor_stays_natural`
asserted the rule #0360 part 3 overturned today: the stepwise-descent exception now yields to
the harmony. Over the fixture's V (E/G#/B) the descent splits -- G raised because G# is a
chord tone, F natural because F# is not -- which is exactly what the test now pins, in both
branches.

New: `tests/subject_demo_engrave_test.py` -- the 3/4 bar carries all its notes and no rest
fill, the 4/4 frame still bars in 4/4, a minor demo spells `fis`/`gis`, a major demo spells
no accidental, and the speller rejects C#/D#/A# in minor and any accidental in major.

Verified. Re-rendering three committed 3/4 minor prizes from their own manifest
(`dcp_render_entry`, no re-solve): `\time 3/4` on both staves, section 1 now
`a'8 e''16 b'16 c''16 e'16 d'8 e'8 fis'16 gis'16` -- the three truncated notes back, the bar
exactly full, the melodic-minor ascent spelled; the 12th exchange shows `gis'` rising and a
natural `g'` falling in one line, the rule visible. A minimal end-to-end sweep (3/4, 1 bar,
minor, 2 seeds, 4 units) completed clean: 796 pairs, 9 grail prizes, every demo family
written, PDFs compiled, exit 0. Related tests 75 pass; lawcheck 0; validate OK; both edited
modules measured well inside M008.

Outstanding, for the operator: the campaign path ignores `--seeds`. `run_campaign` calls
`run_search` with `seeds=0, seed_base=0, skeletons=True` hardwired, so
`--configs ... --seeds 500` ran a 4-unit skeleton sweep -- the very thing the tool's own
`--skeletons` help and the frames file's new comment ("Seed-sweep it this time") warn
against for a 1-bar bar-rate frame. Not fixed here: forwarding the flags changes what every
`--configs` run means, and the committed libraries were skeleton-swept.
