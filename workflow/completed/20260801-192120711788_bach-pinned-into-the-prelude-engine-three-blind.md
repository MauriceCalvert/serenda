## 2026-08-01 (19:21) — Bach pinned into the prelude engine -- three blind ears say it is not Bach, and why

Built the divergence study's PRELUDE rung and ran it. The operator's design: pin Bach's own
material, let the engine continue, compare its decisions. Delivered end to end, and the first
run returned a result.

SPECIMEN. BWV 847's prelude, from movement 1564 (`bwv0847_01.mid`) -- NOT from vMovement,
which serves a reading whose right hand sits a whole octave too high (#0243, found because
the operator heard that the piece opens C3+C5 and the corpus said C3+C6). Inventions were
scoped first and dropped: measured across all 15, only BWV 781 answers at the FIFTH (8/9
interval match, 1-bar gap); every other invention imitates at the octave, so the
subject+answer+CS the study wanted exists in exactly one of them -- and it is in 9/8, for
which the cadence engine has no template. Preludes gave 8 usable two-actuator specimens
instead of 1.

THE PIN IS TWO THINGS AND NOTHING ELSE: the opening figure as the piece's invariant cell
(diatonic `(-5,-1,1,-2,2,-1,1)`, eight semiquavers) injected through the existing
`GestureVocab` port, and Bach's literal first two bars spliced over the engine's opening.
Everything from bar 3 is the engine's decision. The join is a SEAM, not a voice-leading, and
is documented as an artefact to read past -- a continuation mode exists nowhere in driver,
planner or any model.

THE FIRST RUN WAS INERT AND THAT WAS THE FINDING. Pinned output came back byte-identical to
an unpinned control: 265 notes, all 265 positionally identical. Cause was not the pin.
`formal_planner.plan` did its OWN `get_model(brief.composition_model)` and called
`build_spans` on it, so the driver's instance generated the pair and rendered the body while
a REGISTRY instance planned the spans in between -- and the spans are where the cell is
attached. Invisible for as long as every model was a stateless singleton, because two lookups
of a stateless object are interchangeable; it stops being invisible the moment a model carries
an injected dependency. Threaded the one instance through, with an assert that an override
cannot reinterpret the brief. Pin then bit: 265 -> 515 notes, density 8 -> 18 per bar.

WHAT THE OPERATOR HEARD: "the lead is different but well-parroted, the follow failed
miserably". Measured: the engine never moves both voices at once. Lead 16 / follow 2 for bars
3-14, then the carrier swap inverts it for 15-25. `prelude_arch` hardcodes
`figure_family="spun_gesture"`, whose second voice is one held chord tone per strong beat.
Three siblings are already wired and selectable -- `spun_dialogue` (moving peer),
`spun_parallel`, `spun_suspension` -- sharing the whole span geometry and differing ONLY in
the second voice. So the texture is representable-but-not-chosen, not not-representable. Made
the family injectable (default unchanged); `spun_dialogue` took the follower from a flat 2 to
4-8 varying, with quavers and crotchets displacing the held minims.

The framing that matters: `prelude_arch` models the BWV 846 prelude -- broken chords over a
held bass -- and BWV 847 is a different animal, both hands running the same figure. The engine
did not fail at Bach; it rendered the prelude type it models using a figure from one it does
not.

THREE BLIND EARS, LABELS SWAPPED. Real Bach and the engine render, both through
`tools/corpus/midi_to_note.py`, handed to three isolated evaluators with the A/B mapping
alternated and the encoding tells (track numbering, leading empty bar, total length) ruled out
in the prompt. 3/3 identified the real Bach, all high confidence. Convergent verdicts, each
found independently: all three named the malformed cell at bar 3, the absence of any
long-range line, and an ending that stops rather than closes; two of three named the
out-of-compass bass, the bars 15-25 loop, and the two-octave lurch at the carrier swap. The
splice HELPED rather than contaminated -- one evaluator used the shared opening as a control,
"same material, two continuations".

FOUR FINDINGS FILED, each verified against the file before filing rather than relayed:
#0244 the spun bass emits MIDI 32-34 as running semiquavers, below any baroque keyboard, and
the born-in-compass guard did not fire (L003 is a HARD bound); #0245 exactly one cell in 208
does not return to its axis, in the first generated bar, making a cross-relation; #0246 the
pedal phases drop the running surface, repeat themselves transposed, and close on a bare
octave; #0247 `check_figure_has_no_gross_register_leap` is red on master itself -- verified
on a clean main checkout, 1 seed of 3 by 3 semitones, and the finding refuses the obvious
"raise the bound" because 1007/C is a piece the operator already approved by ear.

Earlier in the session, two more: #0242 (541 metred movements carry a MIDI count-in bar
`origin_tick` does not skip, and certify's rule is satisfiable by the defect) and #0243 (10
works where the preferred reading is a whole-octave transposition of a rejected sibling).
Both renumbered from 0241/0242 on integration after master took 0241.

A METHOD NOTE WORTH KEEPING. The first octave-displacement sweep returned 0 and was wrong: it
required both readings to hold the same note count, which excluded BWV 847 (1090 vs 1094) --
the one case already proven by hand. Caught by running the known positive through the detector
before believing the null. A sweep that has never returned its own positive control proves
nothing.

Tests: 302 passed, 1 failed -- the failure pre-existing on master and filed as #0247, verified
by running it on a clean main checkout. lawcheck clean; validate.py 239 findings.
