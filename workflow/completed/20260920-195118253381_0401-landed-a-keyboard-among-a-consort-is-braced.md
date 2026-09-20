## 2026-09-20 (19:51) — 0401 landed -- a keyboard among a consort is braced as one instrument

The fix sketch asked for a per-body POLICY, "each body with two or more voices gets its own grand
staff". Measuring the case showed no new layout policy is needed at all. `flute_harpsichord` is
three voices on three staves and that is CORRECT -- each hand is its own voice, so nothing migrates
between them, which is the only thing a grand staff would add. What was missing was the score
TOPOLOGY: the two hands were not braced and the right hand's staff was not grouped with the left's.

`staff_layout.body_runs(scoring, voices)` is now the one definition both writers read (A007): the
voices split into consecutive runs sharing one `voice_bodies()` id, each tagged with that body or
None when it is a single voice. A body whose voices are NOT adjacent is refused -- a brace spans a
contiguous run of staves, and regrouping the score into an order it does not have would be a fix
that fixes things.

LilyPond wraps a run of two or more in `\new PianoStaff` inside the existing StaffGroup, so the
repro now engraves `\new Staff = "p0"` then a PianoStaff holding p1 and p2. MusicXML's part_list
takes a RUN rather than a per-part `braced` flag and wraps it in one braced `<part-group>`, with a
`<group-name>` when the run spans more than one part so the instrument is named once and the
individual hands print nothing. That function moved to `output/musicxml_parts.py`: musicxml_writer
was at its M008 cap and my change put it 12 over.

Verified against a master worktree: the keyboard grand staff (invention + harpsichord), the pure
consort (sinfonia + sinfonia_trio) and the solo line (cello_prelude + cello_solo) are byte-identical
in .note, .ly AND the inner .musicxml. Only the mixed consort changes, and no .note anywhere does --
engraving only, as the finding says.

TWO THINGS WORTH CARRYING FORWARD. First, its repro had expired as well: the command pins
`--subject prize_C_1010_13`, which is no longer in the committed library, so it refuses before
engraving. That is the FOURTH expired repro this drain has met (#0472, #0413, #0426's worked case,
and now this), and the first whose expiry is a library change rather than a geometry one.

Second, a lesson from my own tooling: my first edit to the LilyPond writer used `str.replace` with
no assertion, it matched nothing because of backslash escaping, and the compose came back unbraced
with everything "passing". That is exactly the "input that looks accepted and does nothing" failure
class #0478 fixed this morning, committed by my own edit script. I spliced by line number instead,
which cannot miss silently. Every edit script gets an assert.
