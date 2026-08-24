## 2026-08-24 (18:57) — prelude/F/42: 8 errors -> 0, auditionable; duration gate + retrieved final + peer 7th bias

Branch s/prelude-audition-fixes off master (46b6cc75). prelude/F/42 driven 8 errors -> 0
(4 masked_resolution warnings remain, non-gating). NOT committed -- awaiting operator approval.

Operator ran `compose --genre prelude` and reported: 8 errors, ugly parallel motion at bars
45-47, and an mxl "Element staff is not defined in this scope" error. Root-caused all four
families and fixed each at source.

1. MXL staff-scope (output layer). `output/mx_measure.tempo_direction` emitted <sound> before
   <staff>; the MusicXML <direction> content model is (direction-type+, ..., staff?, sound?), so
   a validator read the trailing staff as out of scope. Swapped to staff-before-sound. Verified.

2. Parallel-6th lockstep at 45-47 (spun_parallel). The shadow struck an ABSOLUTE 8th grid --
   half a 16th figure's density, per the operator's 2026-07-19 ear ruling -- but when the figure
   is already 8th-notes (a D.sequence rosalia) that doubled EVERY note into a homorhythmic wall.
   Made the strike period the figure's OWN grain doubled (`_shadow_period`): 16th figures are
   byte-identical, coarser figures thin to half. Ear-gated; operator to confirm.

3. chord_not_stated on interior 7ths/dim-5ths (bars 2,8,11,26,29) -- the residual after efd610f8.
   OPERATOR RULING 2026-08-24: the demand should vary with CHORD LENGTH, not bar length -- "a
   series of notes legal in 6/8 is also legal in 2/4", so room is a note-stream property, never a
   metre one. Built the NOTE-STREAM DURATION GATE: `quality_draw.draw_quality` takes the chord's
   span and vetoes every seventh-bearing quality when span <= MIN_SEVENTH_SPAN (1/2 whole,
   common.constants_harmonic_grammar), so a chord too brief to sound a fourth distinct tone draws
   a plain triad. Metre-free by construction. SEVENTH_QUALITIES derived in chord_spelling. Q3
   (quality_invariants._drawable_palette) made length-aware so a length-forced triad repeat is
   exempt exactly as an LC-forced one (it collided otherwise: forcing triads created runs). New
   falsifiable test: a brief chord must never draw a seventh. Also killed the final-tonic-maj7
   plan bug (a final I drew major7 -> the E) for free.

   Plus the PEER "voice the sevenths" bias (operator chose it over "imply"): spun_vertical
   .quality_tone_pcs + a `want` rank term threaded spun_gesture -> spun_request(quality_pcs) ->
   spun_dialogue -> spun_peer, so the moving counter-line states an unstated mandatory quality
   tone the figure skipped WHEN it has a free onset. Triads/off-elaborate are byte-identical.
   Cleared bar 11 (dim-5th). The 2/4-sparse bars (single-note peer) can't be voiced in-bar --
   which is exactly why the gate, not more voicing, is the fix there.

4. Final cadence (bars 49, 2 errors). A continuous-flow device-schedule prelude was silently
   stamping a TEMPLATE final (bare F octave, inverted) instead of a retrieved Bach cadence,
   because plan_cadences was called with running_subdivision=None. OPERATOR: retrieved final,
   fallback illegal. Fixed: device_schedule_model passes running_subdivision=1/base_subdivision
   (and base.py broadened to continuous_flow) so the final draws a real Bach final (BWV 1087 for
   this F-major 2/4). Retrieval already throws on no-fit (L030). The retrieved span is scoped out
   of chord_not_stated -- Bach's cadence is authoritative -- so both bar-49 errors vanish.

Result 8 -> 0: interior 7ths gated to triads (source fix, no impossible demand), dim-5th voiced,
maj7 killed, final is real Bach. Body is now TRIADIC by design -- 7ths return only where a chord
DWELLS. Filed finding 0328 (chain-of-sevenths dwelling sequences; renumbered from 0327 at
integration -- 0327 collided with a concurrently-landed finding on master) for the color: operator chose
"grow the sequences so the fifths chain dwells 2 bars/step" but it CASCADES through the upfront
length planning, so it is flagged TRICKY / needs-design-first and left to its own session.

Tool: tools/finals_sampler.py renders the 115 quality major Bach finals transposed to F as a
harpsichord sampler (d:\downloads\serenda\bach_finals_sampler) for the operator to curate.

Tests at the gate: 127 pass across chord_quality, spun contract/peer/rotation/support, cadence
retrieval/renderer, notation mx, parallel delegation. ONE pre-existing failure
(cadence_renderer_test::check_render_suspension_is_checker_clean, voice_unison #0325 in the
suspension-TEMPLATE render path) fails IDENTICALLY on the clean base -- not from this work, and
this prelude uses a RETRIEVED final so it is not in the piece. Left for its own session.
