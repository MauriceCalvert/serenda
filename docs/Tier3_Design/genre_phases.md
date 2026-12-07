# Sérenda - Genre progression

The order in which Sérenda should take on new genres. One principle governs it:
each phase changes essentially one thing. We never add a voice, a new form and a
new idiom in the same step, because a failure with three possible causes cannot
be diagnosed.

Three things are being climbed, in this priority:

- Texture - how many voices, and how strictly contrapuntal: two voices, then
  three voices, then free / mixed textures.
- Form - how the piece is organised in time: one continuous movement, then
  sectional (binary) form, then multi-movement assembly.
- Idiom - whose style it sounds like. Deliberately last. It only makes sense once
  character, harmony, form and texture all work, and it is where the national-style
  framework (French agrements, Italian diminution, German synthesis) belongs.

Within every phase the established sub-order still holds: identity first, then life
(suspensions), then harmony.

## The phases

> **Status (2026-12-07):** phases 1, 2, 4 and 6 compose: `invention`, `sinfonia`
> (three voices), `fugue` (four voices) and `partite` (the `cantus_variation` Form),
> each a preset in `data/genres/`. The phase-3 dances `minuet`, `bourree` and
> `hornpipe` and the phase-5 `sarabande` are presets on the `periodic` Form, held
> out of the Composer's list (`disabled: True`). Phase 7's assembly lives in
> `src/assembly/` (`suite_plan.py`, `suite_composer.py`), driven by
> `data/taxonomy/suites.yaml`; its dance suites are parked until their movements
> are rebuilt on live presets, and its multi-movement works (`sonata_da_chiesa`,
> the capriccio works) compose.

1. **Two-part invention.**
   The laboratory. Two voices, one continuous movement, neutral idiom. This is
   where character (subject identity), life (suspensions) and implied harmony are
   solved in the simplest possible setting. Everything later builds on what is
   proven here.

2. **Three-part sinfonia.**
   Changes one thing: voice count, two to three. What it brings is harmony made
   literal. In two voices harmony is only implied; the third voice lets a full
   chord actually sound, so the harmony sub-axis stops being a metaphor. It also
   introduces the inner-voice problem (the middle line is the hardest to write
   well) and three-way coordination. This phase completes the character axis.

3. **Binary dance movement (minuet, gigue, bourree).**
   The gentlest introduction of form. A dance is two repeated halves: the first
   moves the key from home to the dominant, the second brings it back. What it
   brings is sectional form (repeats and a simple key journey) plus a strong
   rhythmic identity - each dance has its own gait, which is character expressed
   through rhythm rather than melody. Best done first in the texture already
   trusted.

4. **Fugue.**
   The counterpoint capstone. Builds directly on the invention and sinfonia
   machinery but adds large-scale architecture: a formal opening where the subject
   is answered by a second voice, a recurring companion line (countersubject) that
   must work both above and below, linking passages (episodes), and re-entries of
   the subject in related keys to a deliberate key plan. What it brings is
   long-range tonal structure and sustained motivic development - form living
   inside strict counterpoint.

5. **Free-texture dance movements (allemande, sarabande, courante).**
   The first departure from strict counterpoint. These dances mix textures:
   running figuration, passages of plain chords, voice counts that drift between
   two, three and four. What it brings is the ability to write outside strict
   imitation - figuration and chordal / homophonic writing - which the suite will
   require and which the engine has never had to produce.

6. **Variation partita (partite diverse).**
   The gentle assembly step. A single theme in a single key, restated as a sequence
   of varied sections. What it brings is two things at once: thematic transformation
   (taking one idea and re-dressing it) and multi-section assembly with unified
   material - the easy version of "many movements", because the material stays
   constant while only the treatment changes.

7. **Dance suite / partita.**
   The capstone. A prelude followed by a sequence of contrasting dances in one key.
   What it brings is everything converging: multi-movement architecture, key unity
   across movements, deliberate contrast between them, and - because the dance suite
   is essentially a catalogue of national styles - the full engagement of the idiom
   axis. This is the genre you assemble once every earlier capability works, not a
   rung toward them.

## Note on "partita"

The word is ambiguous. Phase 7 assumes the common meaning, a dance suite. If you
mean a variation partita instead, that is phase 6 and a far more tractable target:
one theme varied is a much smaller problem than many contrasting characters held
in a single frame.
