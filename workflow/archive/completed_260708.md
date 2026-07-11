# Completed

## 2026-07-08 (21:39) — Vordersatz: restore solo subject opening (operator ear-note)

Refinement of the prior Vordersatz entry after the operator auditioned
vordersatz_NEW_seed43: it "opens with both voices, soprano should state the
subject solo". The first cut forced solo_chords=0 (bass on the downbeat) -- an
over-correction of the professor's critique. Restored the invention/prelude
opening: the SOPRANO states the subject ALONE for _VORDERSATZ_SOLO_CHORDS (=1)
chords, THEN the bass ENTERS on the tonic and the I-IV-V-I foundation unfolds
root-in-the-bass. compile_vordersatz gained a `solo` param (prepends `solo`
soprano-alone tonic statements, asserts the engine opens on degree 1); the
journey still opens accompanied (its solo lives in the fore-statement now).

Verified (C, seed 43): chord 1 (I) is soprano-solo (C5-G4-E5...); the bass ENTERS
at beat 2.5 on C3 (tonic root) and walks C-F-G-C (I-IV-V-I) -- both the operator's
solo subject AND the professor's root foundation. 27 bars. 130 prelude/fortspinnung
tests green (selfsize 26->27; vordersatz guard rewritten: soprano opens alone,
bass enters on the tonic root -- falsifiable both ways). Errors unchanged body
baseline (bars 17/27); the fore-statement is parallel-clean.

Re-rendered D:/Downloads/vordersatz_NEW_seed43.{flac,mid} (plain harpsichord;
.wav retired per operator). Awaiting audition + commit approval. Branch
s/vordersatz, unmerged.

## 2026-07-08 (18:50) — Finding 0143: LilyPond shared-staff voice collision fixed; annotation marks left-aligned

Finding 0143 (medium, A002/A007) implemented on s/ly-crossstaff-voicexx.

WHAT: When a voice cross-migrates onto the other hand's staff (staff_excursion
commits, staff_assign moves the run), the two voices SHARE that staff. MusicXML
realised the shared-staff voice_number as <voice>; the LilyPond backend never
did -- it emitted \change Staff + explicit stems but no \voiceOne/\voiceTwo, so
LilyPond warned "needs a \voiceXx or \shiftXx setting" and the noteheads/stems
collided exactly where the hands share a staff. The two sinks disagreed from the
one (NotatedNote, LayoutTag) stream.

FIX: ly_staves.shared_voice_slots(notes, tags) projects the SAME voice_number
datum into per-note LilyPond slots (a (staff,bar) cell with >=2 voices is
shared; rank by voice_number -> \voiceOne/\voiceTwo). ly_voice threads the slot
and emits \voiceOne/\voiceTwo/\oneVoice inline after any \change Staff, resetting
the stem state so A2's explicit \stemUp/\stemDown re-asserts (backend still never
re-decides a stem). The old staff_block "two native voices" \voiceOne injection
was removed -- it never fired for a migrated visitor and duplicated the new path
(A007). lilypond_writer computes the slots once (grand staff only).

ALSO (operator 2026-07-08): annotation rehearsal marks are now LEFT-aligned --
layout_block(mark_left=True) emits \override RehearsalMark.self-alignment-X=#LEFT
only when an annotation is engraved; the clean urtext omits it. LAYOUT_BLOCK
became the function ly_score_frame.layout_block(*, mark_left=False).

BOB (perceptual): The shared-staff bars now read as two clean independent lines
-- the migrated left hand sits in the treble as a proper second voice with its
columns offset, and the vacated bass staff shows its rests, instead of the
former smear of overlapping noteheads. The rehearsal marks (IAC, Mod Am, Mod G)
now start at the barline and read rightward, so each label clearly belongs to the
bar it opens rather than floating centred over the line. Nothing about the sound
changed -- the .note/.mid are byte-identical; this is purely how the page reads.

CHAZ (architectural): One numbering, two sinks -- the A002/A007 defect is closed
by making both backends consume staff_assign.voice_number, not by teaching the
LilyPond backend a private rule. shared_voice_slots is a pure projection of the
tag stream (like vacant_bars), so it stays deterministic (A005/A008) and unit-
testable without LilyPond. Collapsing the native-cohabitation and cross-migration
cases onto the single per-note mechanism removes the forked staff_block branch
(A007). The stem-state reset is the one subtlety: a \voiceXx re-defaults the stem,
so the explicit-stem state machine must re-assert -- handled in _prelude_tokens,
covered by the existing stem fixtures staying green.

VERIFICATION: invention C seed 13 (the repro) -> 6 \voiceOne/\voiceTwo (was 0),
LilyPond 2.24.4 compiles clean AND annotated .ly with ZERO voiceXx/shiftXx
warnings; PNG audition confirms no notehead collision and left-aligned marks.
New falsifiable tests: notation_layout_test.CheckSharedVoiceSlots,
notation_ly_beams_test.CheckSharedStaffVoices +
CheckCompile.check_shared_staff_compiles_without_voicexx_warning,
annotation_engrave_test.check_marks_are_left_aligned. 261 notation/annotation/
output tests pass; lawcheck clean on all touched src; validate.py OK (136).
Docs: notation_output.md S6.3, annotation.md S7.

STATUS: awaiting operator approval to commit (ruling 2026-07-03). Not merged.
## 2026-07-08 (17:58) — Vordersatz fore-statement + Kopfmotiv-length knob (fortspinnung bass fix)

Music-professor critique of publish/001_Fortspinnung: the bass was wrong -- the
opening never STATED the tonic (bar 1 had one bass note, on the last 16th; the
descending-fifths wheel churned from note 1, wandering to F# by bar 2). Diagnosis:
the fortspinnung tower is all Fortspinnung, no Vordersatz -- compile_prelude opens
already-spinning, and the bass renderer faithfully arpeggiates that wandering
skeleton. The bass isn't independently wrong; the skeleton it serves has no
fore-statement.

Fix (two form-data knobs, A003):
- vordersatz engine (engines.yaml): cadential (spinning:false) I-IV-V-I, every
  step root-pinned -- the textbook Vordersatz frame. compile_vordersatz (plan.py)
  emits it as PlanSteps in the home key, STATIC, bass PRESENT from the downbeat
  (solo forced to 0 -- the fore-statement replaces the bassless flourish), the
  Kopfmotiv riding it; full_prelude PREPENDS it ahead of the spun journey so the
  arch/climax/lock indices span the whole piece. Bass intensity "broken" -- the
  root is arpeggiated, not held, so the operator's bass-arpeggio/lead identity
  survives. concert/concert_step turn it on.
- kopfmotiv_notes (PreludeForm field, default 5 = shipped forms byte-untouched):
  concert/concert_step -> 6 (a squarer, more legible fore-statement head; also the
  base harmonic rhythm, since each chord spans one figure).

Verified from the .note (C, seeds 42 concert / 43 concert_step): bar 1 beat 1 now
sounds C3 (the tonic ROOT) in the bass, arpeggiating I(C)-IV(F)-V(G)-I(C) with the
root on each strong beat, then the wheel spins out of it at ~bar 2.5. 26/27 bars
(self-sizing absorbed the +1.5-bar statement and the longer head).

Tests: 130 prelude/fortspinnung tests green. New falsifiable guards --
fortspinnung_vordersatz_test (tonic root planted on the downbeat; a no-vordersatz
form opens bassless), forms_test (kopfmotiv_notes/vordersatz parse + reject a
sub-2 head, a non-int head, an undefined engine, a SPINNING vordersatz engine);
selfsize_test length 21->26 updated. Vordersatz opening is parallel-clean; the
1-2 parallel_perfect errors are all in the body (bars 17/22/26), the pre-existing
baseline. Spacing warnings up (low arpeggiated bass under high treble > 30-st
ceiling) -- D012-tier, ear-judged.

EAR-GATE (operator judges): plain-harpsichord A/B rendered to D:/Downloads --
vordersatz_OLD_published.wav (the critiqued version) vs vordersatz_NEW_seed43.wav
(fixed). NOT the full Werckmeister/415 condition (FluidSynth retired today; the
REAPER/ensemble render path is not wired here). Awaiting audition + commit approval.
Branch s/vordersatz, not merged.