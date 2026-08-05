## 2026-08-05 (11:52) — Diminution wave wired at the tonal far point -- and measured INERT where the harmony never departs

Wired cell_transforms into the device-schedule route, scoped by what the corpus actually
states rather than by the transform library's contents.

THE CORPUS REFUSED MOST OF THE MENU. The instruction was to wire cell_transforms. Reading
the inventions form_dossier first: melodic INVERSION appears nowhere in the slice's
vocabulary, and neither does retrograde. Every occurrence of "inversion" in that dossier is
hand-role inversion (which hand carries the load) or invertible counterpoint (voice
exchange) -- both of which the engine already states as D.trade. What the dossier does name,
with grounding, is "a diminution wave (currency halves)", one of three interchangeable
devices it places at the textural climax, plus transposed and voice-exchanged restatement.
So of the seven transforms exactly one is grounded here: diminish_cell. Binding invert or
retrograde as develop modes would have authored a recipe the slice does not carry, which is
the same error class as the two de-correlators already refuted this week. Operator chose
"diminution wave only".

THE PLACEMENT IS THE LAW, NOT THE DEVICE. The dossier is explicit: "the devices themselves
are generic; the placement contract is the reusable law" -- the peak sits at or just after
the TONAL FAR POINT (grounded in 9 b25-32, 18 b13-16, 13 b29-32, 1357 b21-24, 1358 b9-11,
1362 b13-16, 16 b13-16, 1353 b29-32; 4 bars is the clear mode). New pure module
planner/climax_placement.py answers only WHERE: the walked block sounding the furthest key
on the circle of fifths, ties to the LATER block (the law is "at or just AFTER"), blocks
longer than 6 bars declined rather than trimmed -- trimming would split a walked device span
and the device chain must stay recoverable from the notes.

IT WENT IN THE PLANNER, NOT THE RENDERER, and the layering forced that: nothing under
src/figuration imports planner, so applying a transform in figuration_spun_bar would have
inverted the dependency. Doing it in build_spans means no new FigurationSpec field, no
renderer change at all, and the climax block simply receives a diminished cell.
can_diminish is the vocabulary guard; refusing leaves the piece at one uniform currency,
which is what most of the fifteen do.

MEASURED, AND THIS IS THE RESULT WORTH KEEPING. The same genre, one seed apart:
  C/1000  the wave lands on the D.modulate block at b25-26 -- the one place the key departs
          (C->G) -- and those two bars go 14 -> 19 notes. 28 bars, 0 errors.
  G/1002  byte-identical to its pre-change render: 778 notes, every score unchanged. Its key
          journey never leaves G, so there is no far point to place anything at.
That is the diatonic-only root alphabet (campaign 1.1/4) charged directly to a development
device. The placement law is correct and grounded; the engine cannot supply its input. Any
further form-level device keyed on tonal distance will be inert for the same reason until
that gate opens -- a reason to open it before building more of them. Recorded in campaign 8.

NO FOLLOW-ON FAULT, checked this time against the neighbours that share the code path: 66
passed, 1 failed, and the one failure is the deliberately red
check_prelude_arch_spin_does_not_repeat_bars_verbatim, which is red at HEAD too (baseline
established by restoring the sources and re-running). check_prelude_arch_composes_fault_clean
passes, which is what the previous attempt broke.

NOT RE-AUDITIONED. Bob rejected all three pieces earlier today on chromaticism, verbatim
duplicate bars, the two-pitch countersubject and the leading-tone-free close. This change
addresses none of those and the pieces remain unfit; a fresh blind pass would return the same
verdict. Said plainly rather than claiming a gate that was not run.
