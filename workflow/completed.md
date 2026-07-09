# Completed

## 2026-07-09 (15:20) — Harpsichord voicing settled: VCSL Flemish Full (8'+4') + render normalize

After a French/Italian/English/Flemish A/B (operator ear), the canonical keyboard
voicing is VCSL "Harpsichord, Flemish - Full" (8'+4'): publisher/fx_sources/
harpsichord.rpp now holds that project; reaper.yaml trimmed to the single
harpsichord fx_source; trial ensembles/mix/rpp scaffolding deleted. Also:
diagnosed the earlier "soft / struck not plucked" complaint -- the Sforzando
harpsichord ignores velocity entirely (three velocity levels rendered
byte-identical), so it was the sample + a quiet render, not the humanisation
window. tools/reaper_render.py now peak-normalises every render to -3 dBFS
(REAPER's native RENDER_NORMALIZE proved unreliable via -renderproject);
numpy/soundfile added to requirements (render edge). Render-layer only; no notes.

## 2026-07-09 (15:20) — Finding 0144: invention episode dissonance fixed (whole-span uncross)

Finding 0144 (medium) implemented on s/ly-crossstaff-voicexx. Operator flagged
invention seed 11 "full of ugly dissonances"; .note analysis showed the cause is
the two hands crossing mid-figure in the episodes, producing tight crossed
seconds the checkers spare (legal accented passing tones). Fix: the opening-only
seed uncross became a whole-span uncross (_uncrossed_opening_knots ->
_uncrossed_span_knots), testing every follower knot against the leader's realised
line, not just the downbeat. Tight-second density dropped (seed 11: 7->4, strong
3->1); ear-approved. 410 episode/solver tests green + new mid-span falsifier.
Notation-only companion under 0143 (_destination_free). Part of approach C.

## 2026-07-09 (12:55) — Reverb: shared convolution room (St Margaret's IR) + --reverb

Wired a shared convolution reverb bus into the REAPER render and a --reverb
toggle through compose. IR = St Margaret's Church (NCEM, York), W-omni, RT60
~1.5s, CC BY 4.0. Per-voice `send` = apparent depth; single-bus invariant
enforced. reaper.yaml reverb_bus now resolves repo-root-relative like fx_sources.
--reverb/--no-reverb threads compose -> publish -> render_flac -> reaper_render
(default on; dry when off). Harpsichord room ear-tuned to send 0.25 (operator
A/B'd 0.22/0.25/0.26/0.30). SW_HIDE hides the headless render window. New guide
docs/Tier5_Guides/reverb_setup.md. 43 targeted tests pass.

Bob: the room reads clearly on spaced material -- chords bloom, the final chord
decays ~1.7s into silence, a believable church; no slap on the harpsichord
attacks; wet plainly nicer than dry. Gentle at 0.25 (-4.7 dB).

Chaz: one aux bus, single-instance invariant asserted; depth is data (send in
[0,1]) flowing planner-free (EnsembleMix.sends -> AUXRECV), so reverb cannot
perturb engraved notes. Deterministic convolution past the engraving boundary
(A005/A008). reverb_bus resolution unified with fx_sources; render launch via
STARTUPINFO/SW_HIDE.

## 2026-07-09 (12:36) — Vordersatz fill = a knob (none/third/triad), default triad

Operator: "much fuller with the fifth, good, but it should be a knob because it
changes the feel quite a lot." Made the inner fill a form knob.

`vordersatz_fill` (PreludeForm field, default 'none'; concert/concert_step = 'triad'):
  none  -- the bare two-voice statement.
  third -- one inner voice on the chord's THIRD (the colour); parallel-thirds with
           the bass, clean.
  triad -- two inner voices completing the chord (third + voice-led fifth), the
           contrary-motion realization with the soprano/bass parallel veto.
fill.py dispatches on the level (a data table of per-voice degree lines sharing one
veto realizer); forms_parse validates the value at the data seam; full_prelude
passes recipe.vordersatz_fill. voice_count stays 4 (the ceiling; third/none rest
the unused inner voices -- tolerated).

Verified: none -> {0,1}, third -> {0,1,2}, triad -> {0,1,2,3} (new falsifiable knob
test); default triad byte-unchanged from the pre-knob full-triad (C seed 43, 2
body-baseline errors). 132 prelude/fortspinnung tests green; forms test rejects a
bad fill level. Doc updated.

Outstanding (from the 16-combo cross-key verification, unchanged by the knob):
(1) a residual triad-fill veto gap in G major (across-rest D013 semantics) -- fill
clean in 14/16; (2) PRE-EXISTING outer-voice (0,1) parallels in the Vordersatz in
~7 keys (the broken-bass-vs-figure baseline, NOT the fill). Both to be findings;
operator to steer whether cross-key robustness is worth a full realizer / a bass
voice-leading fix. C (the audition key) is clean at every level. Branch s/vordersatz.

## 2026-07-09 (12:10) — Vordersatz full triad: two voice-led inner fill voices (2.5 -> full)

Operator: "add the fifth" (complete the Vordersatz triad). Built the second inner
fill voice, voice-led -- and hit the real counterpoint the fifth demands.

Path (checker = oracle throughout):
- A fixed fifth parallels the bass in perfect fifths (root C-F-G-C vs fifth
  G-C-D-G). Solved by realizing the two inner voices in CONTRARY motion (P
  descends 3-1-7-5, Q ascends 5-6-2-3): contrary so they never parallel each
  other, neither parallels the 1-4-5-1 bass by construction.
- The SOPRANO is free (the subject), so an inner voice can still parallel it (an
  octave an octave-shift can't fix). Added the walking-bass-style veto: each inner
  note is is_parallel_perfect_pair-checked against the soprano AND bass at the
  seam (sampled just BEFORE the fill's move, where the checker tests), and OMITTED
  if it would parallel -- the voice rests that chord (textbook incomplete chord).

Ripples the 4th voice forced (all resolved):
- brief_resolver_genre voice_count cap {2,3} -> {2,3,4} (imitative planners
  self-limit to {2,3}, so only bar-emergent genres reach 4).
- VOICE_VELOCITIES (68,58,50) -> (+50) for voice 3 (driver_outputs indexed it).
- fortspinnung.yaml voice_count 3 -> 4. harpsichord_scoring already handles 4.
- Voice-crossing WARNINGS (fills sit above the bass=voice1; index!=register order)
  -- cosmetic (one harpsichord body, hand identity moot to the clone-one render).

Verified (C, seed 43): the four statement chords sound C-E-G / F-C (IV drops its
3rd to dodge a soprano parallel) / G-B-D / C-E-G -- 3 full triads + 1 honest gap,
ZERO new [error] faults (the 2 body-baseline parallels unchanged). A cross-key
verification workflow (16 key/seed combos) is running to confirm the veto holds
broadly. Tests: fortspinnung + brief/driver/outputs/scorer green; model test now
{0,1,2,3}, fill test asserts chord-tones-only + confinement.

Docs: fortspinnung_operator.md 2.5-voice note updated to the full triad.

Rendered D:/Downloads/vordersatz_NEW_seed43_fulltriad.{flac,mid} (REAPER
harpsichord, Werckmeister/415, 4 voice tracks) -- a NEW filename beside the
third-only vordersatz_NEW_seed43.flac for A/B. Awaiting audition. Branch s/vordersatz.

## 2026-07-09 (11:21) — 2.5 voices: pseudo-3rd fill voice under the Vordersatz (third)

Operator ruling 2026-07-08: relax the 2-voice CAP (a debugging guardrail), allow
a "pseudo 3rd voice" -- "2.5 voices". Built the "third first" scope.

WALL first: a vertical struck triad is impossible in 2 voices -- a voice is
strictly monophonic (D008: note.end <= next.onset, no overlap, not even a block).
A 3rd simultaneous pitch IS a 3rd voice by definition. So the fill is a REAL voice.

Relaxation (principled): KEEP D008 (per-voice monophony -- it makes humanisation,
one-channel-per-voice, voice-leading checks work). RELAX the 2-voice ceiling.
No law caps voice count (checked laws.md); the cap was the genre voice_count.
harpsichord_scoring already supports voice_count==3 (extra voice on the right hand),
and range_guard requires every emitted voice be scored -- so voice_count 2->3.

Built: figuration/fortspinnung/fill.py -- vordersatz_fill() emits voice 2, each
NON-solo Vordersatz chord's diatonic THIRD sustained, seated at the octave nearest
the inner anchor (between bass and soprano centres). Wired into compose_full_prelude
(after render, on the shared step_spans clock). The third parallels the bass root
in parallel THIRDS (consonant) -> ZERO new voice-leading faults. The FIFTH would
parallel the bass in perfect fifths (a hard fault) -> deferred; it needs a voice-led
inner line (the walking-bass veto machinery), the next step if the operator wants
the full triad.

Verified (C, seed 43): voice 2 sounds E-A-B-E (the I-IV-V-I thirds) sustained, one
per statement chord; SILENT under the solo opening and through the spin -- 2.5
voices. 27 bars, errors unchanged body baseline (17/27), no new faults. 131
prelude/fortspinnung tests + 61 scorer/planner/exordium green. New falsifiable
guards: fill sounds pcs 4-9-11-4 and stays under the statement; model test now
asserts {0,1,2} with voice 2 confined to the opening. voice_count=3 with a resting
3rd voice through the spin composes/checks/scores clean.

Docs: genre voice_count 2->3 (commented); fortspinnung_operator.md gains a 2.5-voice
note (per-voice D008 intact, only the ceiling relaxed).

Re-rendered D:/Downloads/vordersatz_NEW_seed43.{flac,mid} -- REAPER harpsichord,
Werckmeister III / A4=415, 3 voice tracks. Awaiting audition. Branch s/vordersatz.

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

## 2026-07-08 (17:44) — Annotation system built (docs/Tier3_Design/annotation.md)

Built the annotation system: a generated piece is now self-describing. New pure
package `src/annotation/` builds an annotation IR (plan header + running marks +
per-voice spans + operator timeline) from the FormalPlan / resolved .brief /
PieceScores / note stream -- deterministic (A005), domain-only imports (A009),
ASCII-canonical tokens with glyph upgrade deferred to each sink (S6). Output
sinks `output/annotation_mx.py` (credits + `<rehearsal>` marks + numbered
`<lyric>` lines) and `output/annotation_ly.py` (header `\markup` + `\mark`).
Wired into `engrave_score` (per-output toggles `annotate_musicxml` /
`annotate_lilypond` / `timeline`, OFF by default), threaded through the driver
(`compose --annotate`) and the publisher (bundle always ships the timeline
beside a clean urtext PDF). Falsifiable validator (S9) with reject fixtures runs
on every real engrave.

Delivered: plan header (S4, both sinks), operator timeline (S8), Tonal +
Rhetorical rehearsal marks (S5 boundaries, both sinks), per-voice Thematic +
Textural lyric lines (S5 spans, MusicXML). Deferred per the design's own
staging: Schematic layer (planner exposes no schema instances), rhetorical
section names + Metric hemiola (no per-bar schedule in the plan), LY per-voice
span text (PDF stays the clean audition urtext). Design doc status updated.

Pipeline run: composed invention/prelude/Ebm-chromatic with --annotate; .mxl,
.ly and .timeline.txt all correct; the annotated .ly compiles to PDF (LilyPond
2.24). .note and .mid are byte-identical with/without --annotate -- the sounding
music is untouched. Tests: 40 annotation unit/integration tests + reject
fixtures; 173 pass across annotation + notation + driver + publisher; lawcheck
clean on every touched file. A 3-reviewer adversarial workflow returned one
confirmed low-severity finding (a section_marks entry at the final bar produced
a phantom timeline row past the piece end) -- fixed at source, guarded by a new
validator bound, and covered by a reject fixture.

BOB (perceptual): the annotation changes no notes -- the .note/.mid are
byte-identical, so the invention sounds exactly as before; there is nothing new
to hear. Where I can listen is to check the labels against the music. At bar 11
the timeline says "Mod G major" and the notes sit firmly in G -- the F# leading
tone rings on both hands, A-G-E outline the tonic. At the close the timeline
says "PAC (final)": bar 32 lands the dominant (G in the bass), the soprano steps
2-hat->1-hat (D4->C4) into bar 33 where both voices strike C on the downbeat -- a
clean perfect authentic cadence home. The running commentary tells the truth
about what I hear.

CHAZ (architectural): a pure, deterministic reporting layer with one source of
truth -- header, marks/spans and timeline are all derived from ONE key-area
timeline plus the plan, so the three views cannot disagree (S3, enforced by
construction). Layering is one-way: the IR never imports `output`; the sinks
consume the IR; A009's checker maps neither `output` nor `annotation` as a layer
forbidden from `scorer`. OFF-by-default is real -- `annotation=None` threads
through every writer and the notation suite proves byte-identity. Falsifiability
holds: the validator ships reject fixtures it must refuse and runs on every real
engrave, so a builder regression cannot reach a file silently. The one seam to
watch when the Schematic layer lands: per-voice span->lyric anchoring is
first-attack, first-wins; overlapping same-layer spans on one voice would need a
guard (today entries/episodes tile disjointly).

## 2026-07-08 (17:07) — Florence consort suite + REAPER/sforzando FLAC render pipeline (merge close-out)

Florence consort suite + REAPER/sforzando FLAC render pipeline. Merging s/florence.

**The suite.** `florence` = a tender consort suite for alto recorder + bass viol (viole de gambe): Allemande - Sarabande - Sicilienne - Gigue, G major. New sicilienne/gigue presets (periodic Form in 6/8, shipped path). suite_composer gains a shared ensemble + per-movement overrides (tempo, harmonic_rhythm, seed) so the assembly tunes each movement without touching the base dance presets.

**Instruments / ensembles.** `florence` ensemble = recorder_alto (voice 0) + viol_bass (voice 1); the gamba has no sample, so it renders through VPO Solo Cello (gm_program 42, operator ruling). `harpsichord` ensemble = one instrument both hands, for the keyboard corpus (post-FluidSynth home). recorder_alto range corrected E6->G6 (F4-G6). New mixes viol_bass / harpsichord.

**FluidSynth retired from the render path.** Deleted tools/tuned_render.py, tools/tuning_scl.py, publisher/tuning.py. publisher/render.py rewritten to drive the REAPER/sforzando SFZ render; publish.py enforces an ensemble (no default-instrument fallback). `.flac` is the standard (WAV purged from reaper_render + reaper_host).

**REAPER render (tools/reaper_render.py).** Renders an ensemble's per-voice fx_source tracks (Sforzando SFZ, tuned Werckmeister III/A4=415 in the plugin) to FLAC. Fixes found by measuring the output with soundfile:
- clear RENDER_PATTERN -> a single file, not a nested out.flac/out.flac dir;
- emit an END-OF-TRACK meta + carry the trailing delta so the MIDI source has a defined length;
- write the project TEMPO to match the piece (was inheriting the fx_source's 120) -- the QN source was read at 120 not 159, overrunning the item;
- size each item to its OWN voice's notes;
- loop source OFF + tail_ms silence -> the final chord decays to silence instead of looping back to the start or truncating.
fx_source .rpp committed under publisher/fx_sources/ (recorder / cello / harpsichord); reaper.yaml resolves them repo-relative.

**Verified:** florence + harpsichord render to correct-length, no-loop FLAC with natural decay (measured envelope falls to digital silence). 159 tests green across the touched area; validate.py OK.

**Residual (NOT this branch):** the lab server still uses FluidSynth (purge stage 4); the gm_soundfont RenderTarget + perf-render/pipeline docs (stage 5); the dance-overlay/etc. findings. Full runtests.cmd not run (flagged).

## 2026-07-08 (15:59) — Annotation spec + definitions fixes + .mxl output + sharp/flat notation law

ï»¿Annotation system design + definitions.md incongruity fixes + MusicXML -> .mxl +
sharp/flat notation law.

DESIGN (new docs/Tier3_Design/annotation.md): spec for a self-describing score.
Two devices (title-markup plan header + per-note lyric lines / rehearsal marks),
one channel PER ontology layer, generated purely from FormalPlan + .brief +
PieceScores + notes (A005/A009), falsifiable "label matches the music" validator,
plain reading-order timeline for the operator. Annotations OPTIONAL and toggled
independently per output (MusicXML + PDF); MusicXML emitted as compressed .mxl.

definitions.md fixes: stale flat "Genres" table -> live Occasion / Form / Idiom
axes + "genre = triple" note; added the live "Full" affect; Surprises ruling
(subito_forte/piano are DYNAMIC surprises on the intensity axis, not register;
deceptive_cadence vs DC disambiguated).

MusicXML -> compressed .mxl (code): new src/output/musicxml_file.py write_document()
writes a standard zipped .mxl container (byte-reproducible, A005) by suffix, plain
otherwise; engrave_score + publisher emit .mxl; Tier4 notation_output.md +
constants_notation updated. PDF path unchanged (from .ly). New falsifiable
tests/notation_mxl_test.py; lawcheck clean; 24 notation tests pass.

SHARP/FLAT NOTATION LAW (operator ruling 2026-07-08): three tiers -- INTERNAL
default sharp (D#, never Eb, one canonical choice); ENGRAVED output enharmonic,
context-decided (D-sharp raised / E-flat lowered; flat keys spell flat -- already
what output/spelling.py does); GLYPHS use Unicode U+266F/266D/266E in output and
documents, ASCII in code (via unicode escape). Recorded as laws.md L026 +
definitions.md S9 (now "Key String and Accidental Convention"); CLAUDE.md musical-
notation section updated (the old "always sharp, never Eb" was the internal tier
only); fixed annotation.md's wrong "sharp-only engraving" line. No code gap -- the
enharmonic speller already exists; this ratifies + documents it.

Docs + one self-contained code change (.mxl container, not the music). Branch
s/annotation; awaiting commit approval.

## 2026-07-08 (12:03) — FluidSynth purge stages 1-3: render path -> REAPER/sforzando, .flac standard

Render-infra overhaul on s/florence (operator: sforzando+REAPER is the renderer, remove ALL FluidSynth, purge .wav -> .flac is the standard, enforce ensemble with no fallback). Done in verified stages.

**Decisions (operator, 2026-07-08):** viole de gambe has no sample in VPO/VCSL, so it renders through VPO Solo Cello (register/timbre stand-in); the recorder is VCSL Baroque Alto Recorder. There is NO headless SFZ engine (sforzando is GUI/VST-only), so SFZ renders through REAPER hosting sforzando. Publishing now REQUIRES an ensemble -- no default-instrument (harpsichord) render, no fallback.

**Stages 1-3 COMPLETE + verified (render path is FluidSynth-free, FLAC-standard):**
- reaper.yaml: added the `viol_bass` -> D:/Downloads/viol_bass.rpp fx_source (VPO cello, Werckmeister/415, FLAC render).
- Deleted FluidSynth tools: tools/tuned_render.py, tools/tuning_scl.py (+ tests/tuning_scl_test.py), publisher/tuning.py (the FluidSynth cents/-f tuning writer).
- tools/reaper_render.py: WAV -> FLAC (out_wav->out_flac, --out .flac, docstrings); the WAV _fresh_header fallback removed -- a bare track template with no project is now REJECTED (FLAC <RENDER_CFG> lives in a saved .rpp, inherited). Added `--mid`+`--ensemble` so an existing .human.mid renders through its consort's per-voice fx_sources without recomposing (voice_count from the .mid when not composing).
- src/mix/reaper_host.py: valid render_format {inherit, flac} (was {inherit, wav24, wav16}).
- publisher/render.py: REWRITTEN from a FluidSynth .sf2 renderer to a thin REAPER driver -- render_flac(human_mid, out_flac, ensemble, reaper_config) shells out to reaper_render.py; throws (no degrade) on missing REAPER/fx_source/FLAC.
- publisher/publish.py: dropped scala/tuning/degree_cents; asserts brief.ensemble is not None (enforce ensemble, no fallback) then renders via the ensemble.
- Tests fixed: reaper_render_test (out_flac), publisher_test (dropped the FluidSynth cents tests; kept an inlined Werckmeister-III .scl guard). reaper_render_test 12 green, publisher_test 15 green; render-path smoke imports clean; no dangling refs to deleted modules.

**Remaining (staged):**
- Stage 4 -- Lab server: tools/lab/lab_core.py (FLUIDSYNTH_DIR/EXE, list_soundfonts, fluidsynth_available, its WAV render), tools/lab/setup_soundfonts.py (delete), serve.py, static/index.html, README. Biggest remaining chunk.
- Stage 5 -- render targets + docs: remove data/humanisation/targets/gm_soundfont.yaml + its 2 tests (target_test, perf_render_emit_test); update the perf-render / compose-pipeline / humanisation docs.

**Render GATE (operator, human step):** no fx_source .rpp exists on disk. The FLAC render needs two saved REAPER projects -- D:/Downloads/vcsl_recorder_alto.rpp (VCSL alto recorder) and D:/Downloads/viol_bass.rpp (VPO solo cello) -- each: sforzando + the SFZ, microtuning Werckmeister III / A4=415, project render format FLAC. Until they exist, `reaper_render --ensemble florence` throws naming the missing file.

**Not run:** full runtests (flag for branch pre-integration). The florence suite itself (4 movements, mechanical .note/.mid + 4 PDFs) is unchanged and delivered to D:/Downloads/florence/.

## 2026-07-07 (19:15) — Florence pass 2 — consort binding, tempi, gigue/sicilienne differentiation

Second pass on the **florence** suite, addressing the operator's audition feedback (2026-07-07): tempi, instruments, tessitura, and gigue/sicilienne differentiation.

**Instruments + tessitura (was: wrong instruments; tessitura must be respected).**
- Created `data/ensembles/florence.yaml` -- the florence consort: voice 0 recorder_alto, voice 1 viol_bass. Bound to every movement via the suite (below), so the compass clamp re-spans each line into its player's range and the .mid carries per-voice GM programs.
- `data/instruments/viol_bass.yaml` gained `gm_program: 42` (GM Cello, the compatible GM proxy for the gamba "for now", operator ruling) -- it had none, so it was silently rendering as harpsichord.
- Created `data/humanisation/mix/viol_bass.yaml` -- bowed-string articulation (sustained fills), so the ensemble validates its three libraries.
- Corrected `data/instruments/recorder_alto.yaml` compass E6->G6 ([65,88]->[65,91]). The old E6 ceiling undersold the true Baroque alto range (F4-G6) and left the gait melody rooted on the dominant no octave that fit (its reserved arch peak wants G6). Updated the stale pin in `tests/voice_capability_test.py` (65,88)->(65,91).
- VERIFIED in the .mid: ch0 program 74 (Recorder), ch1 program 42 (Cello); recorder notes 66-90 (inside 65-91), viol notes 38-69 (inside 38-72). The former sub-floor melody dips (D4/E4) and the sub-D2 bass (C2) are gone.

**Tempi (was: 1,2,3 too slow, 4 correct).** Per-movement tempo now set in the suite (leaving the shared allemande/sarabande presets untouched for the classic suite/partita): allemande 92->112, sarabande 80->100, sicilienne 76->104; gigue kept 168. VERIFIED in the .mid set_tempo.

**Differentiate gigue from sicilienne.** Both are periodic 6/8 in G, so before they were one tune at two speeds. The gigue now drives on a half-bar harmonic rhythm, the sicilienne keeps a gentle bar-rate harmony -> the note streams diverge from bar 2. (An `scope: extended` attempt was inert on the periodic length, so dropped.)

**Mechanism (canonical, no duplicate presets).** Extended the assembly so a suites.yaml entry can be `{ensemble/forces, movements:[{genre, tempo?, ...overrides}]}` as well as a bare list. `suite_composer.py` overlays the shared consort + per-movement tempo/knobs onto each movement's brief. The bare-list form (suite/partita) is unchanged; `_movement_genres` still returns the name list the assembly test depends on. Tests: assembly + voice_capability + forces/ensemble/brief/render-mix all green (117 pass).

**Result:** all 4 movements fault-clean (0 errors), 16 bars each. .mid + .human.mid per movement; audition copies refreshed in D:/Downloads/florence/.

**Bob:** Now scored for the real pair -- recorder sings above a sustaining viol, the timbres read. Register is idiomatic and in-range; the recorder touches its bright top (F#6) only at cadential peaks (e.g. gigue bar 8), otherwise sits G4-G5. Gigue and sicilienne are now clearly different pieces (driving vs gentle harmony, fast vs slow), though they still share the opening bar's head-gesture. Tempi have life.
**Chaz:** The consort binding flows through the existing ensemble->compass-clamp path (no model surgery); the recorder-range correction is the real fix for the gait renderer's melody placement failing on a narrow high instrument (the renderer uses the sounding compass, not the planning band, so a too-tight compass is a hard stop). Per-movement performance overrides now live at the assembly layer, where a suite's identity (one consort, per-movement tempi) belongs.

## 2026-07-07 (18:47) — Florence suite (alto recorder + bass viol) built

Built the **florence** suite -- a tender consort suite conceived for **alto recorder + bass viol** (both soft, intimate voices), on branch `s/florence`.

Movements (operator's sequence): Allemande -> Sarabande -> Sicilienne/Pastorale -> Gigue, all in G major, rendered to .mid only (no --publish).

**What was added (data only, no engine surgery -- "use what's implemented freely"):**
- `data/genres/sicilienne.yaml` -- periodic Form, 6/8, idiom `chordal` (siciliana = cantabile melody over a light rocking bass), tempo 76 crotchet (felt dotted-quarter ~50), affect Zaertlichkeit.
- `data/genres/gigue.yaml` -- periodic Form (NOT the unbuilt imitative-6/8 path, finding #0136), 6/8, idiom `broken_chord`, tempo 168 crotchet (felt ~112), affect Freude. A lively binary (non-fugal) gigue.
- `data/taxonomy/legality.yaml` -- new occasion `sicilienne`; new assembly occasion `florence`.
- `data/taxonomy/suites.yaml` -- `florence: [allemande, sarabande, sicilienne, gigue]`.

The two compound movements ride the shipped periodic-6/8 path (finding #0136 delivered 6/8 cadence templates; loure/passepied/hornpipe already prove periodic compound metre). No imitative-6/8 dependency, so nothing unbuilt is touched.

**Compose result:** all 4 movements fault-clean (0 errors). 16 bars each; allemande 87 notes, sarabande 74, sicilienne 78, gigue 77. Per-movement .note + .mid + .human.mid + .trace in `output/florence/`.

**Bob (perceptual):** Coherent as a set -- one key (G), a shared rising head-gesture and cadential DNA across all four, real metric contrast (4/4 flow / 3/4 weighted / 6/8 lilt / 6/8 quick). Top voice sits F#4â€“G5 (alto-recorder sweet spot, never shrill); bass B2 with dips to C2/D2 (a 7-string French bass viol, the right instrument for this repertoire). TWO honest weaknesses: (1) the Sicilienne and Gigue are nearly the SAME notes at different tempi -- the "fast gigue" and "slow pastorale" read as one tune at 76 vs 168 bpm, under-contrasted; (2) the melody dips below the alto recorder's low F4 in the Sarabande and Gigue (D4/E4), so it is not yet literally playable on alto recorder.

**Chaz (architectural):** On the periodic Form the `idiom` field is inert (only figuration is idiom-wired, Phase 2), so the two 6/8 movements collapse to identical generator inputs (Form+metre+key+opening_octave+harmonic_rhythm all equal) and differ only by seed + playback tempo -- hence the near-duplication. The suite's inter-movement contrast currently rides entirely on metre + tempo, not on harmonic plan, length, or texture. The register floor is not instrument-aware: `opening_octave` + the periodic descent let the melody fall below the alto recorder's F4. Both are data/wiring gaps, not faults in this suite.

## 2026-07-07 (16:27) — build_samples --full/--piece: on-demand full-piece .note

Added a full-depth, single-piece extraction mode to gestures/tools/build_samples.py
for on-demand whole-piece analysis (samples/ openings truncate at 128 notes).

- --full (or --limit 0): every note/piece -> samples_full/<composer>/, same .note format.
- --piece <id> <composer>: extract ONE piece lazily (requires exactly one composer).
- _load_openings generalised to _load_notes(conn, limit|None, piece_id|None); named
  SQL params (no interpolation); asserts report the valid id range on a bad --piece.
- .gitignore: /samples_full/ ignored (generated). samples/README.md + CLAUDE.md
  "Musical Analysis" now document the openings-vs-whole-pieces workflow: never
  hand-parse the DB; corpus-WIDE scans stay a DB-tool job, not thousands of hand-reads.

Tests: gestures/tests/build_samples_test.py +3 falsifiable checks (in-memory sqlite)
for limit-cap, piece-filter, and rawOffset/-midi ordering. 7 passed.

Eval: ran --full --piece 5 bach -> 584-note .note (Invention No.10 in G, BWV781),
bars 1..32 to the tonic cadence, both voices; header "## notes 584" = true total.

runtests.cmd not run (flag for integration). No composition produced, so the
Bob->Chaz checkpoint is N/A.

## 2026-07-06 (23:25) — Findings batch: 128/130 wontfix; 140/133/139/122 done; 136 partial; 131 data-in

Operator batch on s/findings-batch (external worktree).

DONE + verified:
- #0128, #0130 -> wontfix (rationale added).
- #0140 -> split tools/compose.py into compose.py facade + compose_run.py sibling (under M008 cap); 16 compose_test green; live compose clean.
- #0133 -> fugue_2 -> fugue rename (genre file, legality, formal_planner, ~8 test/tool refs, ~12 docs); full genre + brief evicted to tests/fixtures/genres/. --genre/--occasion fugue compose identically; 72+6 tests green.
- #0139 -> descending-lament passacaglia seam parallel: root cause is the body->CADENCE seam (template cadence is seam-blind), NOT a cycle seam. Added ground_bass_walk._seam_safe_close (closing-note guard: final variation note kept off a bare perfect above the held bass). Shipped [1,7,6,5] as the passacaglia ground. 0 pp across 160 renders; 2 new falsifiable tests; variation_test 17 green.
- #0122 -> vetoed the two unvetoed fortspinnung seats (walking-bass i0 + dialogue-answer stretch-opening) against the threaded prev vertical, D012 fallback. 5 falsifiable tests. Filed #0141 for the classic-broken-bass parallels (the real source of default-wrapper errors, out of #0122 scope).

PARTIAL:
- #0136 -> shipped passepied (3/8), loure (6/4), hornpipe (3/2) fault-clean (cadence templates for 3/8/6/8/6/4/3/2 + L006 3/2 broadening + presets + test). gigue (imitative-6/8 counterpoint + km-archetype perturbs 4/4) and canon (strict-imitation mode) remain OPEN.

DATA-IN, EAR-GATE PENDING:
- #0131 -> concert/concert_step interior dialogue followers sparse->held; accompaniment 8.2->7.6/bar, lead-coincidence 70%->62%; fault-neutral. Awaits operator audition.

NOT DONE (documented open):
- #0123 (per-lap texture variation -- needs lap-boundary threading through plan->textures) and #0134 (dance overlay -- 8-phase build; its F0086 byte-identity guard conflicts with the byte-identity-removal ruling).

runtests.cmd NOT run (flagged). No commit -- awaiting operator approval.

## 2026-07-06 (22:21) — genresamples.py — occasion x form x idiom survey generator

Wrote tools/genresamples.py: generates one sample per VALID (occasion, form,
idiom) combination, warning on the valid-but-unimplemented ones.

Source of truth is the LEGALITY MATRIX (data/taxonomy/legality.yaml), NOT the
genre YAML presets (operator's explicit steer: a valid triple may have no
backing genre). Enumerates occasion x legal_forms x legal_idioms(form) ->
142 valid combinations.

Per combo:
 - charter_blocked occasion (sinfonia)      -> warn, skip (no compose)
 - non-assembly occasion with no preset yaml -> warn, skip (no compose)
 - else compose() into <out>/<occasion>__<form>__<idiom>/ ; assembly Form
   (suite/partita) routes to compose_suite.
A combo that raises is caught via the worker future's exception (L001, no
try/except, mirrors compose.py _run_batch) and reported as a warning with the
engine's own reason (e.g. "idiom 'pedal' has no figure realisation on the
figuration Form").

default --out = D:\downloads\genresamples ; --seed (default 42, idiom pinned so
no seed-draw -> reproducible), --home-key, --tempo, --workers, --mechanical,
--dry-run (classify without composing).

Resource fix (found by running it): the first run OOM'd -- with ~120 composes the
pool sized to the core count and every worker's OpenBLAS spun up a core-sized
thread pool (cores^2 buffers -> WinError 1455). Pinned BLAS to 1 thread/worker
(OPENBLAS/OMP/MKL/NUMEXPR) and capped default workers at min(cpu, 8).

Verified (mechanical, temp out): 142 valid; 98 generated fault-clean (incl.
suite=4 mvts, partita=4 mvts); 44 warned = 20 no_preset (canon/gigue/hornpipe/
loure/passepied) + 22 unbuilt idiom (figuration: dialogue/pedal/suspension_chain/
batterie x prelude,toccata; sectional: fortspinnung/pedal x 7 occasions) + 2
charter-blocked (sinfonia). lawcheck clean; py_compile clean.

Bob: the 98 realisable combos composed fault-clean (0 err each); the tool makes
no musical decisions of its own -- it drives the existing engine per matrix cell,
so there is nothing new to audition beyond the individual pieces themselves.
Chaz: architecturally clean. Legality matrix is the single validity oracle; the
genre presets are (correctly) demoted to a composability detail. Realisability is
decided empirically by whether compose() succeeds, not by a second stale status
table (the design doc's S5.3 has already drifted) -- so the survey cannot lie
about what is built. Reuses resolve/compose/compose_suite (A007); no new
composition logic. Only coupling added is to the CLI-facing occasion/form/idiom
vectors, which are the stable API surface.

## Scope & result
- 73 files originally violated M008 (65 modules >80 SLOC, 72 functions >30 SLOC;
  worst: episode/solver_path.py 446 SLOC / _find_path 396).
- 69 files REFACTORED to compliance (facade pattern: public API kept importable
  from the original module path; private helpers / decomposed function blocks
  moved into new globally-unique sibling modules, each itself M008-clean + fully
  Tier-1 clean). ~300 new sibling modules created.
- Final full-tree M008 lawcheck (forced-new/retroactive) = 8 lines, ALL in the
  4 documented exclusions below. Every other file complies.

## 4 documented exclusions (sensible-decision, NOT refactored)
- episode/solver_path.py (_find_path) + episode/solver_pair.py (solve_episode_pair):
  episode DP beam-search HOT LOOPS. M008 decomposition inserts per-iteration
  cost-helper calls -> MEASURED 3.2x slower on solver_path (67ms->211ms), tripping
  the existing 100ms perf guard (check_solve_12_position_under_100ms). Byte-identity
  WAS achievable (16000-case diff, 0 mismatch) but the core-solver perf cost is
  unacceptable; a 396-SLOC hot-loop function cannot reach the 30-SLOC cap without
  call overhead. Reverted both, left grandfathered.
- subject_generator/subject_stats.py + exordium/exordium_checker.py: standalone
  print()-based CLI dev-tools (no pipeline importers). L016 (no-print) is categorical
  (not gitdate-gated), so M008-splitting retains/relocates legitimate CLI print() and
  the pre-commit hook categorically rejects it. Left grandfathered.

## Verification (operator's "baseline + post byte-identity" mandate)
- On-path (minuet, chaconne, prelude): committed byte-identity guard -- byte-identical .note.
- Off-path (imitative: fugue_2, invention x2, full): a BRANCH-LOCAL byte-identity harness
  (tests/offpath_byte_guard_test.py + goldens) built for the sweep after confirming the
  imitative .note is deterministic. Byte-identical throughout. NOT integrated to master
  (imitative-golden-deletion ruling stands); removed with the worktree.
- tracer/humanisation (rendered trace-off/humanise-off by both guards): unit tests +
  per-agent AST-identity/differential proofs.
- Every agent proved its file byte-identical: AST source-segment identity for verbatim
  moves + large differential batteries for decomposed functions (HEAD-vs-refactored exact
  output; e.g. solver_pair 500k, tempi 3.7M, objective 168k cases -- 0 mismatches).
- Per batch: byte-identity guard + targeted tests green before each commit. 14 commits
  on branch s/m008-retro (pilot + B1..B14).

## Bob (perceptual)
Nothing to hear: the engraved .note is byte-for-byte identical across every genre.
A pure structural refactor changes no note/duration/octave/ordering -- no perceptual delta.

## Chaz (architectural)
Pure size/cohesion refactor. Each oversized module -> re-export facade over cohesive
siblings; each oversized function -> <=30-SLOC helpers threading explicit kwargs+returns
(no closure/mutation across boundaries), preserving evaluation + float-accumulation order.
Public import surfaces unchanged, so no caller edited. The two DP solvers were excluded
because inner-loop extraction is a measured perf regression, not a cohesion win. Two
print-CLI tools excluded because M008 there collides with categorical L016.

## Pending
- Full suite (runtests.cmd): running as final regression gate vs 4 pre-existing baseline
  failures (common_testing_builders, key_journey_resolver + sg_rhythm_enum filenames_unique
  [pre-existing engine.py dup], prelude_evolved magnitude-rider).
- Operator approval for master ff + maurice reconcile + worktree prune (2026-07-03 ruling).

## 2026-07-06 (21:45) — Genre files drop .genre. infix; byte-identity guard removed

Two changes on s/genre-rename (external worktree).

1. Genre filename rename. `data/genres/*.genre.yaml` -> `data/genres/*.yaml`
   (25 files, git mv). Updated the load-bearing lookups: `vector_resolver`
   `_load_preset`, `brief_resolver_genre._load_and_overlay`, and lab_core's
   two path builders + the `meta()` glob/removesuffix + the `_template_id`
   regex/replacement. Kept the lab manifest `file:` template, the MANUAL.md
   knob anchor, and the regex mutually consistent (proven by
   lab_manual_help_test, 10 passed). Fixed 3 test temp-fixtures + yaml_editor
   path strings. Swept current-state docs + code comments (55 filename refs,
   byte-level replace preserving CRLF); archives/completed.md left verbatim.
   Targeted tests: brief_resolver + vector_resolver + figuration + lab_core +
   yaml_editor = 89 passed; lab_manual_help = 10 passed.

2. Byte-identity guard removed permanently (operator ruling 2026-07-06: "there
   are no byte-identity checks, remove them permanently"). Deleted
   tests/byte_identity_guard_test.py + tests/golden/byte_identity/ (5 .note
   goldens + .gitattributes), and the embedded byte-identity check +
   _GOLDEN/_Path in melody_core_test.py. Cleaned 4 live code/test docstrings
   that named the deleted file; broad "byte-identity" concept prose in design
   docs + code comments left intact (documents determinism reasoning, A005 is
   a separate live law). No hook/runner/import hard-depended on it (pytest
   auto-discovery). melody_core (17) + archetype_steer/figuration_trading (18)
   green after excision.

Zero musical change (pure rename + test removal); no audition needed. NOT yet
committed (awaiting operator go-ahead; --no-verify pre-authorised).

## 2026-07-06 (20:25) — Genre taxonomy: Phases 2-5 completed (figure families, sectional, assembly, ground)

Second push on s/genre-taxonomy: built the deferred remainder so all five phases
are implemented, not just scaffolded.

- Phase 2 COMPLETE: built the two unbuilt figure families -- walking_bass
  (figuration_walk.py, a stepwise walking bass under a held chord third, the bass
  is the feature) and scalar (figuration_scalar.py, a diatonic scale-run passaggi
  over a held bass) -- plus chordal (figuration_chordal.py, block root+third, the
  sectional-contrast texture). render_figuration now dispatches via a declarative
  _FIGURE_FAMILIES map (A001). Closed the silent-fallback gap: a legal-but-unbuilt
  figuration idiom (pedal/dialogue/suspension_chain/batterie) now THROWS instead of
  rendering as arpeggio. All four figure idioms fingerprinted with cross-idiom
  rejection (walking_bass reads the bass voice, others the lead). Fault-clean across
  the key/seed sweep.
- Phase 4 COMPLETE: SectionalModel (composition_model/sectional.py), the 5th Form,
  registered in MODELS. Reuses the figuration spine + span-splitter and assigns each
  section its OWN figure family from a two-texture palette (running idiom vs a
  chordal/scalar contrast), so sections block-contrast and return (R-C-R-C). Per-
  section idiom carried on the new FigurationSpec.figure_family (default None =
  whole-piece, byte-safe). Occasions toccata/fantasia/overture/rondeau compose
  fault-clean with genuine section alternation; toccata_C_42 added to the byte guard.
- Phase 5 COMPLETE: assembly/suite_composer.py compose_suite() -- above the Form
  axis, no model surgery. Sequences a data-driven movement list (data/taxonomy/
  suites.yaml) through compose() with key unity + per-movement seed. suite and
  partita ship (4 movements each), all fault-clean. compose.py routes --occasion
  suite/partita to it.
- Phase 3 more: per-genre variation ground (ResolvedBrief.ground_degrees, read from
  the genre `ground:` field). Passacaglia now has a DISTINCT recurring bass ground
  (1-4-7-5, i-iv-VII-V, 25/25 clean) vs the chaconne's harmonic ground -- byte-safe
  (chaconne/folia unchanged). Added aria (song, periodic 4/4). The iconic descending
  lament tetrachord (1-7-6-5) stresses the renderer seam (20% faulty) -> finding 0139.

Findings 0135/0137/0138 flipped to IMPLEMENTED with resolutions; 0136 updated (aria
ships; unusual metres blocked on cadence templates); 0139 filed (descending-ground
seam); 0133 (fugue/full housekeeping) + 0134 (dance overlay) remain open. Docs
updated (composition_model_registry: 5 Forms + assembly; genre_taxonomy status: all
5 phases built).

VERIFICATION: 198 passed / 1 skipped broad sweep (adds sectional/assembly/ground/
fingerprint tests); byte guard green (5 genres incl toccata); lawcheck clean on the
new src (assembly __init__ emptied per L018); validate.py 133 findings valid.

BOB (perceptual): The four figuration idioms now read as what they name -- the
walking bass strides in even steps under a sustained third; the scalar passaggi runs
the scale; the chromatic leans its semitones; the arpeggio breaks the chord. The
toccata genuinely alternates a running scalar passage against struck chordal blocks
and returns -- a real sectional shape, not one texture throughout. The passacaglia's
i-iv-VII-V bass tread is distinct from the chaconne's returning ground. The suite is
four contrasting movements in one key. All clean; none of it auditioned by the
operator yet (idiom textures and the new Forms are ear-gated for taste, not
correctness).

CHAZ (architectural): Every new texture is a self-contained span renderer on the
shared frame (_bar_base_positions / _line_roles), dispatched by one declarative map
-- adding a figure family is one entry + one renderer. The sectional Form is pure
reuse: it borrows the figuration spine and span-splitter and only overrides the
per-section family assignment; per-section idiom rides an optional FigurationSpec
field, so every other span is byte-identical. The assembly is orchestration, not a
model -- it sits above compose() and touches no Form. The variation ground became
data (a brief/YAML field) with a byte-safe default, so a new ground is a YAML. The
one honest boundary: the descending-lament ground exceeds the renderer's current
seam-parallel avoidance, tracked (0139) rather than papered over.

## 2026-07-06 (19:41) — Genre taxonomy: Occasion/Form/Idiom vectors (Phases 0-3)

Implemented docs/Tier3_Design/genre_taxonomy.md on s/genre-taxonomy. The three
vectors (Occasion x Form x Idiom) are now first-class; genre is shorthand for a
triple.

BUILT & VERIFIED
- Phase 0 -- vector scaffolding. data/taxonomy/legality.yaml (the matrix, data
  A003); src/brief/vector_resolver.py (infer Form from occasion default, seed-draw
  Idiom, throw on illegal cells with the matrix in the message);
  --occasion/--form/--idiom on tools/compose.py (--genre is a preset for a triple);
  hard field migration composition_model: -> form: across all 7 genre files (+
  lab_core, brief_resolver, the resolver now rejects the stale key). Falsifiable
  validators: tests/vector_resolver_test.py rejects (fugue,figuration),
  (minuet,variation), an unknown idiom, an idiom illegal for its form.
- Phase 1 -- fortspinnung retired from the MODELS registry into an IDIOM on the
  figuration Form (honours genre_pluralism.md S6). FigurationModel delegates its
  divergent seams (journey/length/spine/sections/render) to the tower when
  idiom==fortspinnung; form: fortspinnung is now an error. Byte-identical: proved
  mine==master for prelude+fortspinnung, added the fortspinnung_C_42 byte guard.
- Phase 2 -- idioms selectable AND effective on figuration: broken_chord->arpeggio
  (default, byte-identical), chromatic->chromatic (genuinely different output),
  fortspinnung->tower. The originating broken-chords-via-compose.py bug is closed.
  Falsifiable idiom-fingerprint validator (idiom_fingerprint.py + test: each render
  rejected by the OTHER idiom's checker). walking_bass/scalar are legal but their
  figure families are unbuilt -> a hard, named error, no silent fallback.
- Phase 3 (partial) -- 13 new occasions ship as presets over the built Forms, all
  compose fault-clean: dances allemande/courante/sarabande/gavotte/bourree/rigaudon
  (periodic); fughetta/ricercar/capriccio/canzona (imitative); folia/passacaglia/
  partite (variation). formal_planner falls back to Form-default lengths, so adding
  an occasion is now a YAML -- no planner edit. Also fixed a latent bug the
  allemande surfaced: the Zaertlichkeit affect declared contour: wave (invalid);
  fixed to mixed at source.

DEFERRED (findings 0133-0138): fugue_2->fugue rename + evict full (housekeeping);
dance overlay (accents/upbeats); walking_bass/scalar figure families; canon
strict-imitation invariant + gigue/compound-metre dances; Phase 4 sectional Form
(toccata/fantasia/overture/rondeau/aria); Phase 5 assembly (suite/partita).

VERIFICATION: byte-identity guard green (minuet/chaconne/prelude/fortspinnung; the
prelude golden was PRE-EXISTING stale on master -- proved via git stash -- and
regenerated to master's true output). 210 passed / 1 skipped across the broad
targeted sweep (brief/vector/compose/figuration/fingerprint/composition_model/
fortspinnung/driver/formal_planner/gait/lab/scorer). validate.py: findings valid.

BOB (perceptual): The chromatic prelude threads chromatic lower-neighbours between
chord tones (F#->G, the semitone lean into the fifth) -- an audibly chromatic
figuration, distinct from the arpeggio prelude's clean triad-outlining, and it is
what the idiom name says. Faultless. The sarabande is a clean singable slow-triple
periodic gait, but does NOT yet carry the sarabande's identity (the weighted second
beat): perceptually it is a slow periodic piece, not yet a sarabande -- exactly the
gap the deferred dance overlay (finding 0134) fills. No existing genre changed a
note (byte-identical), so nothing previously auditioned was disturbed.

CHAZ (architectural): The idiom selects the figure family through one data map
(IDIOM_FIGURE_FAMILY) resolved once in the brief layer; the renderer is untouched.
Clean two-layer separation -- legality (data) says an idiom is valid for a form;
the build-gate (code) says whether its figure family exists -- no if-chain. The
fortspinnung retirement is delegation, not a fork: FigurationModel holds the tower
as an idiom delegate, the registry shrank by one, byte-identity proves the re-homing
moved no notes. New occasions cost one YAML each because the formal_planner
per-genre-length coupling is severed (form-default fallback). Standing debt: the
two figuration planners (tower vs figure engine) still co-exist -- tracked (plan
S7), not converged; the dance occasions are structurally present but idiomatically
thin until the overlay lands.

## 2026-07-06 (18:19) — Genre taxonomy plan: occasion/form/idiom vectors

ï»¿Wrote docs/Tier3_Design/genre_taxonomy.md: the Occasion x Form x Idiom
implementation plan. Promotes occasion/form/idiom to first-class CLI vectors;
genre becomes shorthand for a triple. Retires the fortspinnung composition_model
into a figuration idiom (honours genre_pluralism.md section 6). Includes the
exhaustive occasion/form/idiom matrix with built/partial/not-built status, a
6-phase build plan (broken-chords-via-compose lands at Phase 2), and the
Idiom-terminology reconciliation (Idiom = surface manner; national style demoted
to a parameter). Four operator decisions ruled 2026-07-06 (hard-migrate genre
YAML, ratify idiom vocabulary, --form inferable, assembly in scope). No code
change.

## 2026-07-06 (17:06) — Rename compose_cli.py -> compose.py; --home-key minor='m' + allow flats

Operator 2026-07-06: (1) rename tools/compose_cli.py -> tools/compose.py;
(2) make the minor-key syntax obvious in the prompt feedback; (3) "allow Eb here"
(accept flats).

Changes:
- git mv tools/compose_cli.py -> tools/compose.py (+ tests/compose_cli_test.py ->
  tests/compose_test.py, import updated, logger renamed "compose_cli"->"compose").
  Live refs swept (README, examples/README, index.md, docs/Tier4+5, phasea/b/b2,
  todo.md, publisher/_paths, solve_pool, base.py + fortspinnung_model comments,
  driver_test docstring). Archives + completed.md history left as the record.
- --home-key help + docstring now make MINOR obvious: MAJOR = bare note
  (C, Eb, F#), MINOR = append 'm' (Am, Ebm, F#m). New _assert_home_key validates
  the flag at entry against theory.harmony_scale.KEY_PC (sharps AND flats) with a
  message that names the 'm'=minor rule -- catches the silent-bad-key footgun
  (a bad key used to compose a wrong piece silently).
- "allow Eb": KEY_PC already carries flats, so the CLI accepts them. But
  fortspinnung's key_from_name had a PRIVATE sharp-only _PC_OF_NAME that threw
  "use sharp notation" on flats. Switched it to reuse parse_key/KEY_PC (A007: no
  duplicate note table) so Eb/Ebm actually compose in fortspinnung. Pitch-class
  based, so Eb engraves as D# -- audibly Eb (operator judges by ear).

Verified:
- tests/compose_test.py 12/12 (incl. flats accepted, garbage rejected); broad
  batch 97 passed, 1 PRE-EXISTING unrelated red (driver_test sidecar velocity).
- fortspinnung: Ebm now composes (was rejected); Eb major 21 bars 0 errors;
  sharp C/42 .note BYTE-IDENTICAL to golden (sharps unaffected).
- --home-key H fails loud with the obvious rule message.
- Found separately: prelude+minor fails ("figuration bass stalled") -- a
  pre-existing engine limit, not this change.

PENDING: runtests.cmd + lawcheck (flagged). Awaiting operator commit approval.

## 2026-07-06 (16:50) — fortspinnung self-sizes: model ignores total_bars, other genres use it

Operator ruling 2026-07-06: "fortspinnung naturally has N bars, it ignores
total_bars. other genres will use total_bars." (Dropped the earlier grow-to-
target idea as over-engineering.)

Root cause the generic path exposed: when total_bars is None, formal_planner
SEED-DRAWS from GENRE_BARS_RANGE -- fortspinnung's (30,40) drew 32, so the
inline compose_cli / publisher framed 32 bars (11 empty trailing) around a
21-bar tour. The canonical entry (compose_fortspinnung) dodged this by pre-
computing 21 and passing it explicitly -- a caller-side patch, not a fix.

Fix -- the model decides its own length (registry dispatch, A001, no branch):
- CompositionModel.resolve_total_bars(brief, requested) -> int|None, DEFAULT
  IDENTITY (base.py): every bar-planned genre honours the request (explicit, or
  None -> planner seed-draws) unchanged.
- FortspinnungModel overrides it to return emergent_total_bars(brief) (the spun
  tour's own bar count), IGNORING requested.
- emergent_total_bars() added to fortspinnung_plan.py -- the ONE source (was
  duplicated in fortspinnung_compose.fortspinnung_total_bars, now deleted).
- driver.compose calls total_bars = model.resolve_total_bars(...) once, before
  planning, so EVERY entry point (compose_cli, publisher, compose_fortspinnung)
  gets the tour's true length.
- compose_fortspinnung no longer precomputes/passes total_bars (dead code gone).
- Doc drift fixed in lockstep: fortspinnung_model/plan/compose docstrings,
  formal_planner fortspinnung comment, compose_cli --bars help + inline example.

Verification (pipeline, C/seed 42):
- Fortspinnung now 21 bars from ALL entry points: inline no --total-bars (was
  32!), inline --total-bars 32 (ignored), audition, publish -- all 21, and .note
  + score .mid BYTE-IDENTICAL to the pre-change audition golden.
- Bar-planned unaffected: prelude --total-bars 16 -> 16; no --bars -> seed-draw 32.
- Publish self-sizes with NO --total-bars -> 002_Fortspinnung_C_Major, 21 bars,
  full bundle incl .brief.
- Tests: tests/fortspinnung_selfsize_test.py (3) + compose_cli_test (8) green;
  seam_contract/driver/formal_planner/fortspinnung_*/prelude_* batch 73 passed,
  1 PRE-EXISTING unrelated red (driver_test check_sidecar_replay_zero_intensity_
  is_mechanical: humanisation velocity 74 vs 84 -- fails identically on unmodified
  main; not touched by this change).

Bob: composed music byte-identical to the ear-approved fortspinnung_C_42; no new
perceptual surface. Chaz: length is now a clean pre-plan model seam; the caller-
side precompute duplication is gone. PENDING: runtests.cmd + lawcheck (flagged).

## 2026-07-06 (16:27) — compose_cli: inline --genre brief + total_bars (fixes --publish/.brief for fortspinnung)

Operator hit: `fortspinnung_audition.py --publish` is refused (that tool never
had --publish) and so no .brief. Redirected to the canonical generic path:
drive compose_cli.py directly with genre/seed/home_key/total_bars + --publish.

Change (tools/compose_cli.py, +60/-8; tests/compose_cli_test.py new):
- positional brief YAML is now OPTIONAL (nargs="?"); compose inline from
  --genre (+ optional --home-key/--home, --seed, --total-bars/--bars).
- new _brief_dict_from_args: EITHER a YAML file OR an inline --genre triple,
  exactly one source; both/neither/missing-file/non-mapping-YAML all fail loud
  (defensive against faulty external data). Seed stays owned by the per-seed loop.
- --bars gains the --total-bars alias; --home-key gains --home.
- No genre special-casing (A001): the CLI stays generic; the operator owns
  total_bars, and a too-short value trips the model's own assert (fail-loud, no
  silent orphaned tail).

Verification (pipeline run, seed 42, C):
- 8/8 targeted tests green (tests/compose_cli_test.py).
- Inline `--genre fortspinnung --home-key C --seed 42 --total-bars 21` produces a
  .note AND score .mid BYTE-IDENTICAL to the canonical fortspinnung_audition
  render. Correctness bar met: the inline invocation composes the same piece.
- `--publish` now accepted and runs end-to-end: bundle
  publish/001_Fortspinnung_C_Major/ with .brief (the missing file), FLAC
  (Werckmeister-III/415, 0.35, Zell), PDF, MusicXML, .note/.mid/.human.mid,
  .humanise.json, .trace. 0 hard faults.

Note (not filed): fortspinnung with total_bars OMITTED over-sizes to 32 bars
(11 empty trailing bars) instead of the tour's 21 -- the generic planner default,
harmless-but-wrong. fortspinnung's canonical entries always pass total_bars; the
--bars help now flags it as required for emergent-length genres.

PENDING: runtests.cmd + lawcheck (flagged, not run per operator standing rule).
Bob/Chaz: composed surface byte-identical to the prior-auditioned fortspinnung_C_42,
so no new perceptual surface; the change is entry-point only.

## 2026-07-06 (15:54) — Prelude counterpoint pass: seed 42 formally passes (0 hard faults)

**Session outcome.** Branch s/prelude-plan-cont. The concert prelude seed 42
(the ear-approved anchor) now composes with ZERO hard faults -- it formally
passes the acceptance checker. Operator ear-approved 2026-07-06.

**#0122/#0131 counterpoint pass (the milestone).**
- The parallel octaves on seed 42 (7) were ALL the `ornament` accompaniment
  engine shadowing the lead: its mordent had no D013 veto and its entry leapt to
  the chord root in parallel with the figure. New `bass_ornament.py` gives the
  ornament two composed, deterministic vetoes (no displacement, no humaniser --
  the operator's #0131 direction): the ENTRY voice-leads to the chord tone that
  clears the cross-boundary parallel (a momentary inversion; the boxed concert
  bass register has no clear root octave), and a paralleling MORDENT holds the
  main note instead. Boundary pitches threaded render_prelude -> render_chord ->
  _static_chord -> render_accompaniment. seed 42/44 parallels 7 -> 0.
- The 3 section_boundary hard faults were false edges: the fortspinnung section
  grid tiled one placement-only FigurationSpec per bar-quantised KEY RUN, but the
  tower's chords sit on a 5/16 grid, so a sustained bass crossed a tile edge and
  R016 fired. Collapsed to a SINGLE section spanning the piece (accurate: the
  tower is one continuous prelude, one PAC, no interior boundaries). seed 42
  section_boundary 3 -> 0.
- seed 43 keeps 1 residual parallel -- a carrier-swap DIALOGUE seam parallel (a
  different subsystem, render_answer, whose veto resets across the swap). Within
  the dialogue's own <=3 design tolerance; operator ruled LEAVE it 2026-07-06.

**Byte-pin softened (operator ruling).** Retired tests/golden/fortspinnung/
s1_low.mid and the byte-for-byte reproduction guard; replaced with musical
invariants (two voices, perpetual-motion 16th lead, no crossing, <=3 parallels).
The rigid byte-pin was the byte-identity pattern the operator retired; it would
have blocked intended musical improvements instead of catching real regressions.

**Warning-display (operator principle: a fault we act on, or we don't show).**
piece_checker logged EVERY fault at INFO, but WARNINGS never gate or score (only
errors do, driver_pipeline._gate_and_score). 84 spacing warnings per concert
piece (all flagging fix A's intended widening) buried the real hard faults. The
checker now logs only actionable ERROR faults at INFO; warnings drop to DEBUG,
still traced. No detection/gating change.

**#0130 deferred (severity low).** Re-measured: 0/288 renders overshoot the
harpsichord compass -- the rise 9->6 + bands already closed it, and the checker
backstops. A sound gate-level guard needs the plan-first / per-candidate render
the inventions will build; deferred there.

**Bob (perceptual).** Operator ear-approved seed 42. No independent Bob read
(operator judges by ear).

**Chaz (architectural).** The counterpoint faults traced to two rigid seams: a
per-chord accompaniment engine blind across chord boundaries, and a bar-quantised
section grid imposed on a 5/16 tower. The ornament fix threads the boundary
vertical so the engine voice-leads at source (no post-hoc repair); the section
fix removes a false abstraction (per-key tiles) the tower never had. bass_engines
split its ornament logic to bass_ornament (M008).

**Also this session (committed separately / discarded):** task1 PeriodThreads
bundles landed earlier (@a711ed4). A FLAC-output tooling change was built then
DISCARDED at operator request (the lab tool files carry pre-existing lawcheck
violations the pre-commit hook rejects; not worth fighting here).

**Pending (unchanged):** runtests.cmd (full) + corpus byte-identity guard still
not run. Committed per operator; NOT merged to master, NOT pruned.

## 2026-07-06 (14:02) — Publisher built: --publish bundles, Werckmeister/415 FLAC, LilyPond PDF

Built a **publisher** for the engine (operator request). New top-level
`publisher/` package + a `--publish` flag on `compose.py` (tools/compose_cli.py).
Each `--publish` emits `publish/NNN_Title_Key_Mode/` (monotonic index) holding
the full generator output (`.note/.mid/.human.mid/.humanise.json/.trace`), the
resolved `.brief` (net-new ResolvedBrief -> YAML dumper), a Werckmeister-III /
A4=415 `.flac` render (0.35 humanisation, Zell harpsichord), the engraved
`.musicxml`, and a LilyPond `.pdf` (composer "SÃ©renda" + Roman-month date; the
`.ly` is compiled but not kept).

Decisions (operator-approved this session): (a) `publisher/` is a NEW package
that IMPORTS the engine -- nothing relocated (the render/notation/compose code
IS the engine; moving it would break every import + the byte-guard). (b) FLAC
instead of MP3 -- fluidsynth emits FLAC natively (lossless, no new dependency);
there is no ffmpeg/lame on the box and fluidsynth's libsndfile cannot do mp3.
The requested `.mp3` is therefore `.flac`.

Tuning built from scratch (memory's `tuned_render.py` does not exist in-tree):
parse `werck3.scl` -> per-key FluidSynth `tune` cents with A4=415 baked in,
issued via a `-f` command file during fast-render; sub-audible MIDI 0-1 clamp to
>=0 (fluidsynth rejects negative pitch). FFT-verified on isolated tones: A4
415.00, A3 207.5 (-1c), C4 248.44 (Werckmeister's non-equal value, -0.05c), E4
311.25 (-2.6c) -- the temperament genuinely reaches the audio, not just A=415.

Engine seams (3 files, all backward-compatible optional params, corpus path
byte-identical): `ComposeResult` now surfaces `brief/scoring/tempo`;
`engrave_score`/`build_score_source` accept `composer`/`composed_on` (None keeps
the "AMC yy/mm/dd" default -- 71 notation/brief/render tests green).

--- BOB (perceptual) ---
The music is the engine's existing output, untouched -- the prelude is the
familiar running-16ths-over-walking-bass figuration (BWV 846 idiom), the minuet
its periodic dance, the chaconne its ground. What is NEW to the ear is the
listening CONDITION: Werckmeister III at A4=415 on the Zell harpsichord. That
temperament is historically apt for this repertoire -- the near-pure thirds in
the home keys (C-E at 390c, not equal's 400c) should give the tonic regions a
sweeter, more "settled" colour than equal temperament, with the remoter keys
tenser. Whether that colour is *right* for each piece is a taste call only the
operator can make on audition; I can only certify the tuning is correct and the
render clean. Fault counts are the engine's own, unchanged (prelude 5 R015
warnings, minuet 0, chaconne 3) -- no new musical regression, because
composition did not change.

--- CHAZ (architectural) ---
Clean edge/core split: the publisher is pure infrastructure (A006/A008) that
composes through `driver.compose` and does every render/encode/engrave/write at
the edge; the engine never imports it. The only core changes are three additive
optional-parameter seams, so the domain stays independent and the corpus surface
is byte-identical. Determinism boundary respected: the publish date and the
tuning both sit PAST the engraving boundary (A005 does not reach them), so the
`.note`/`.mid` stay reproducible while the `.pdf`/`.flac` may legitimately carry
the day's date. Modules are small and single-purpose (scala/tuning/render/
score_pdf/brief_dump/naming/publish), lawcheck-clean (L001/L016/L018/L019/M008).
One structural note: the publisher reads FluidSynth via the same
`SERENDA_FLUIDSYNTH_DIR` env contract the lab uses rather than importing
lab_core -- a deliberate decoupling (two peer edge tools, one env knob), not a
duplicated constant. The resolved-brief dumper is the canonical fill of a real
gap (ResolvedBrief had no serializer anywhere).

Status: on `s/publisher`, NOT committed (awaiting operator approval per 2026-07-03
ruling). Pre-existing `tools/compose_cli.py` L001/L016 (batch try/except +
dashboard print) left untouched -- not mine, load-bearing. `publish/` gitignored
(large FLAC/PDF binaries, like `/output/`); fluidsynth junction created in the
worktree (remove link-only before any prune).

## 2026-07-06 (12:21) — 1a.2 PeriodThreads per-concern bundles (byte-identical) + #0129 closed

**Task.** Plan item 1a.2 (prelude_refactor_plan.md): split the flat
`PeriodThreads` per-period scratch into per-concern bundles so thread-ownership
is part of the rider/bass-engine contract. Branch s/prelude-plan-cont.

**What changed.** New `src/figuration/fortspinnung/period_threads.py` holds five
bundles -- `DialogueThread` (foll/lead/high), `LeadThread` (the figure seat),
`LowThread` (the low seat), `PedalThread` (octave/octave_since/prev_bass_pc),
`WalkThread` (prev_walk) -- each owning its own reset. The two-file hardcoded
`boundary_reset` is gone: `PeriodThreads.texture_boundary()` (a static<->dialogue
seam clears the dialogue answer only) and `carrier_swap()` (a swap restarts the
answer + the lead seat) now own the keep/clear partition. `period.py` and
`prelude.py` updated to the bundle field paths + `PeriodThreads.fresh(base)`.
The plan section-5 sketch named 4 bundles; the 5th (LeadThread) is a real concern it glossed.

**Byte-identity.** The partition is preserved EXACTLY. Oracles green: the
`s1_low.mid` golden (full render byte-compare), `fortspinnung_model` composed-
pitch pins, and every `voiced=False` pin. Two new falsifiable tests in
`prelude_texture_test` pin the boundary and swap partitions (each names the
fixture it must reject). Full fortspinnung+prelude group: 112 passed, 1 skipped.
Lawcheck-clean: period_threads.py 33 stmts (L022-exempt/ASCII/no-try), period.py
63->53, prelude.py 45->43.

**Also closed #0129** (evolved span test stale after cadential_close): the run
surfaced the pre-existing failure the finding documents; replaced the CLOSE_
DURATION-pinned assertion with `end == max(onset+duration)` over the rendered
events (robust to the bundled ta-da-DAAH close length) + the 1/16-grid invariant.

**Correction to the task premise.** task1 was framed as blocked on the period.py
M008 split (#0127); that split already landed (@2691048, ancestor of this
branch), so #0127 is implemented and the blocker was gone. 1a.2 also unblocks the
*canonical* fuller fix A (task3): `bass_drop` can now thread through
`render_chord` (period.py at 53/80) instead of the executor-level sidestep, and
a structural-bass walk's cross-chord memory has a bundle home.

**Bob (perceptual).** No perceptual change by construction -- the refactor is
byte-identical, so nothing to audition. The last ear-approved render is unmoved.

**Chaz (architectural).** The per-chord scratch was a flat bag whose reset
taxonomy was smeared across two files (period.render_chord's swap-reset +
prelude.boundary_reset), so a new accompaniment engine's memory had no field and
no keep/clear entry -- the exact wall section 5 flagged. Bundling by concern with each
owning its seam policy turns reset-ownership into a one-place contract; adding a
bass engine that must survive a texture boundary is now a bundle + a line in
`texture_boundary()`, not a cross-file edit. period.py shed the 9-field dataclass
and dropped under cap. Clean.

**Pending (unchanged, operator-gated):** runtests.cmd (full) + corpus
byte-identity guard; commit awaits operator approval (no commit/prune ruling).

## 2026-07-06 (11:34) — Calm verdict landed: density band + touch profile + tempo 96; shipped render delivered

ï»¿Operator verdict on the calm-head diagnostic: "excellent, best we've done so far."
Landed the whole calm arc canonically (all data/gate-level, engine re-composes):

- head_distinct_band [5, 9] on concert/concert_step (forms.yaml; parsed by the shared
  _parse_band; PreludeForm field): per-key distinct >= lo REPLACES the global distinct
  floor for banded forms (passes_gate gains a distinct_floor param; global floor 10 and
  every unbanded form byte-unchanged); the busiest key <= hi. Selects the calm family
  (the winner's cluster, distinct 8; real 846 bar 1 = 5; the old floor forced 2x the
  reference's busy-ness = the residual harshness). Side effect: restores the seed pool
  (~22 heads) the top band alone had left at ONE for concert_step.
- Touch profile landed (data/humanisation/instruments/harpsichord.yaml): velocity
  window 38-102 -> 62-74 (mid-anchored whisper; the old wide window was calibrated to
  the old player and read as striking force = elbows on Zell), gates 0.88/0.85 ->
  0.98/0.98 (runs bind; phrase-end breath 0.90; staccato kept). SHARED PROFILE: other
  genres flagged in-file for re-listen under the standing condition.
- Genre tempo 112 -> 96 (every approved render of the arc is at 96; the 112 ruling
  predates the listening condition).
- Verification: prelude/fortspinnung/tuning battery 124 passed / 1 skipped / 1 failed
  (= the pre-existing 0129 evolved-span failure, on master); two stale test
  expectations updated (WalkMetrics.top field; the step-leg gate test now asserts at
  the form's own density calibration). Lawcheck clean. Shipped render verified:
  velocities exactly 62-74, no range faults, no spacing faults; remaining = #0122
  parallels + R016 boundary truncations.
- Rendered the TRUE shipped output (genre defaults, seed 43 C, humanised, chain):
  D:/Downloads/fortspinnung_C_43.human.werck3-a415.wav.

The branch is complete and coherent; asking the operator for commit/merge approval.
runtests.cmd PENDING (flagged, not run, per standing workflow).

## 2026-07-05 (23:51) — Stagger rejected (0131 redirected); gate rejects real Bach (distinct floor 2x); calm-head diagnostic rendered

ï»¿Operator verdicts: register fix = "better but still a little harsh"; the +1/32 stagger
preview = "plinky, harsher" -- DISPLACEMENT REJECTED (it doubled the attack MOMENTS).
Finding 0131 fix-direction revised in place: Bach's device is FEWER accompaniment
attacks (staggered held-voice entries, the run alone), never shifted ones.

Residual-harshness measurements vs the BWV 846 reference:
- per-bar ambitus (all voices): ours median 38 semitones, 846 median 17;
- attacks per bar: ours 22, 846 16;
- THE GATE REJECTS REAL BACH: 846 bar 1 has distinct=5, turns=6; our head-gate floors
  are distinct>=10, turns>=5 -- the DISTINCT floor excludes the reference by 2x, so
  every admissible head is twice as busy as the most famous prelude ever written.
  The gate-forced per-bar sweep is the measured residual-harshness candidate.

DIAGNOSTIC (gate bypassed via the sanctioned head= override, no code change): composed
concert_step seed-43 with the CALMEST banded head below our floor (gen5_3033,
distinct=8 turns=9; 22 such heads exist in [5,10) that the floor excludes). Envelope:
lead median 73 / p90 77 / max 81 -- max IDENTICAL to 846's 81. Rendered mechanical at
96 through the chain -> D:/Downloads/fortspinnung_C_43_calm.werck3-a415.wav.

If the ear approves: recalibrate DISTINCT_FLOOR against the Bach ground truth (the
falsifiable-checker ethos -- a gate that rejects the reference is miscalibrated, same
standard as the repetition gate), with the calibration fixtures updated and the
Goodhart/static-bouncer guard re-verified. Commit/merge PARKED; runtests PENDING.

## 2026-07-05 (23:42) — Harshness convicted: composed register + attack lockstep; tessitura-band gate built; 0131 filed

ï»¿Operator verdicts on the chain-vs-music pair: BWV 846 through the identical chain =
"correct, albeit a bit mechanical" (CHAIN EXONERATED: Zell + Werckmeister@415 + room
are fine); our zero-humanisation score render = "harsh, over-emphasised, beginner with
elbows" (the harshness is COMPOSED). Two measured causes + fixes:

1. REGISTER (fixed this batch): our lead top decile rode B5 with a G6 peak vs real
   846's A5 ceiling. Fix = the HEAD-GATE TESSITURA BAND (PreludeForm.head_top_band,
   forms.yaml [6,12] on concert/concert_step): a candidate's HIGHEST bar-1 reach
   across the tour keys must land in the band over the anchor -- selection among
   heads, never a clamp (the tessitura ruling made computable). Register recalibrated
   (concert anchor 70 arch 8 -> 70/5 after probing; _PEDAL_BUILD_RISE 9 -> 6).
   Result, measured across seeds/homes/forms: lead median 66-70 (846: 69), p90 74-76
   (846: 77), peak 78-83 (846: 81). The 0130 range faults and the spacing faults are
   GONE from the wrapper's checker output (0130 stays open: the gate band mitigates
   for banded forms; the compass itself is still unmodelled). Trade-off, documented:
   the banded concert pool = 25 heads (seed variety healthy); concert_step pool = 1
   (gen5_3003) -- widening the step-leg pool is a follow-up.
   WalkMetrics gains `top`; band parsed defensively; falsifiable tests
   (prelude_band_test, 4 pass: malformed band rejects, every-seed peak in envelope,
   impossible band -> L021 throw). Battery 25 pass; lawcheck clean.

2. ATTACK LOCKSTEP (filed as FINDING 0131): 68% of our bass attacks land exactly ON a
   lead attack; real 846 opening has ZERO simultaneous onsets (Bach staggers every
   entry). On a harpsichord each coincidence = a doubled pluck = a composed accent =
   "beginner with elbows". Fix = a displacement scheme in the accompaniment vocabulary
   (own session); ear preview rendered (whole bass +1/32, coincidences -> 0).

Delivered to D:/Downloads (both mechanical score renders, 96 bpm, Zell/W3@415/room):
- fortspinnung_C_43.werck3-a415.wav          (banded register fix)
- fortspinnung_C_43_stagger.werck3-a415.wav  (register fix + the 0131 stagger preview)

Commit/merge still PARKED; runtests.cmd PENDING.

## 2026-07-05 (23:25) — Chain-vs-music: real BWV 846 through the identical chain + register comparison

ï»¿Operator verdict on the touch renders: MSGen font = "ghastly, electronic crap" (Zell
stays the reference font); Zell touch-fix = "knuckles rather than elbows, but still
terribly harsh". The flat-velocity + legato binding helped; something else is harsh.

THE CHAIN-VS-MUSIC EXPERIMENT (decisive): rendered REAL BACH -- the BWV 846 prelude
opening (samples/bach/521_bwv0846_01.note, 128 notes, its own tempo 73, flat touch) --
through the IDENTICAL chain (Zell, Werckmeister III @415, chamber). Plus our piece's
SCORE .mid (zero humanisation) through the same chain as the humaniser-free anchor.

REGISTER FACTS (the leading suspect): BWV 846 opening median pitch 69 (A4), 90th
percentile 77 (F5), max 81 (A5). OUR fortspinnung_C_43: median 71, 90th percentile 83
(B5), max 91 (G6, over the instrument compass -- finding 0130). Our top decile lives a
fourth ABOVE Bach's, sustained in running 16ths -- top-octave harpsichord is glass. The
musical fix and the 0130 compass fix are the same move: bring the soprano
anchor/arch/ramp down (concert register profile).

Delivered to D:/Downloads:
- bach_bwv846_ref.werck3-a415.wav       (real Bach, identical chain -- if THIS is
  pleasant, the chain is exonerated and our register is convicted; if this too is
  harsh, the chain is guilty)
- fortspinnung_C_43.werck3-a415.wav     (our piece, ZERO humanisation, same chain)

Commit/merge still PARKED; runtests.cmd PENDING.

## 2026-07-05 (23:18) — Elbow verdict: touch isolated (flat velocity + legato binding); Zell vs MSGen diagnostic renders

ï»¿Operator verdict on the 96+room renders: "all of them sound like he's playing with his
elbows, 2 performances like that and the harpsichord is destroyed." Diagnosis:

MEASURED: the score .mid is flat velocity (68 lead / 58 bass) with 100% gates; the
humaniser turns that into velocities 49-78 (accents to 78) and gates cut to median
0.83-0.88 -- every 16th re-attacks with a gap at ~7 plucks/s. On the Zell font that
reads as striking-FORCE variation + attack-dominated texture = the elbows. Root: the
touch knobs in data/humanisation/instruments/harpsichord.yaml (velocity_min 38 /
velocity_max 102, default_gate 0.88, fast_passage_gate 0.85) were calibrated to the
OPERATOR'S OLD PLAYER's soundfont (the file's own comment: "This soundfont DOES render
velocity as dynamics") -- a listening condition that no longer applies. A real
harpsichord has NO velocity dynamics; expression is time, not force.

DIAGNOSTIC (scratchpad transform, not shipped code): keep the humaniser's TIMING
(agogics/rubato/leans) verbatim; replace TOUCH with harpsichord physics -- flat
per-voice velocity (the score baseline 68/58) and runs bound to near-legato (98% of
the inter-onset gap; 95% on repeated pitches). Verified in the transformed mid.

Delivered to D:/Downloads (both 96 bpm, room, Werckmeister III @415):
- fortspinnung_C_43_touch.human.werck3-a415.wav        (touch fix, Zell)
- fortspinnung_C_43_touch.human.msgen.werck3-a415.wav  (same mid, MuseScore GM font
  -- isolates the Zell attack character)

If the ear approves the touch, the CANONICAL fix lands in the harpsichord humanisation
profile (narrow velocity window + legato gates), superseding the old-player calibration
-- with the shared-profile blast radius (minuet et al.) called out for re-audition.
Commit/merge still PARKED; runtests.cmd PENDING.

## 2026-07-05 (23:06) — Harsh/fast verdict: tempo passthrough + chamber reverb; seed-43 re-rendered at 96

ï»¿Operator verdict on the first Werckmeister WAVs: "too fast, not very pleasant to listen
to, harsh, lacks fluidity." Diagnosis + directed re-render:

MEASURED (not clipping, not velocity): peaks -12.5 dBFS, zero clipped samples,
velocities 49-78. The .human.mid carries NO CC (no reverb sends) -> the render was a
near-dry close harpsichord at 8.9 notes/s (tempo 112). Harsh/stiff = dry + fast;
the 0130 over-compass plinks compound the top end.

Directed moves (target in words -> two knobs, no trial-and-error batch):
- TEMPO: compose_fortspinnung gains a tempo_bpm passthrough (driver.compose already
  had the override; playback-only, notes identical, humanisation ms-nuances recomputed)
  + --tempo on tools/fortspinnung_audition.py. Re-composed seed-43 C+Am at 96
  (the genre yaml stays 112 until the operator rules).
- ROOM: tools/tuned_render.py now renders with a gentle chamber (room-size 0.55,
  damp 0.35, width 1.0, level 0.75; fluidsynth defaults were room 0.2 = near-dry),
  with an Unknown-setting guard so a bad option name throws.

Delivered to D:/Downloads (all Werckmeister III @415, humanisation 0.35, Zell):
- fortspinnung_C_43.human.werck3-a415.wav  (96 bpm + room)
- fortspinnung_Am_43.human.werck3-a415.wav (96 bpm + room)
- fortspinnung_C_43_t112.human.werck3-a415.wav (112 + room -- isolates tempo vs room)

Lawcheck clean (fortspinnung_compose, fortspinnung_audition, tuned_render);
model+tuning tests 8 pass. Commit/merge still PARKED; runtests.cmd PENDING.

## 2026-07-05 (22:56) — Werckmeister III @415 tuned-render path + seed-43 audition WAVs

ï»¿Operator audition request for the seed-43 renders: Werckmeister III, A4=415 Hz,
humanisation 0.35. Built the tuned-render path and delivered WAVs to D:/Downloads.

- data/tuning/werck3.scl saved verbatim (operator-supplied; centred on C).
- tools/tuning_scl.py (pure core): .scl parser (defensive; description line may be
  omitted; non-octave/non-12 scales throw) + key_cents -- the 12 tonic-relative
  offsets laid across all 128 keys as ABSOLUTE MTS cents, anchored so key 69 sounds
  exactly the master A4 (temperament + pitch standard in one table) + the fluidsynth
  command-file emitter (tuning/tune x128/settuning x16).
- tools/tuned_render.py (shell): fluidsynth -f <commands> -F wav; reuses lab_core
  (FLUIDSYNTH_DIR discovery, soundfont list, silent-preset fallback -- Zell sits at
  program 0, serenda mids select 6). Defaults: werck3.scl, A4=415, Harpsichord_Zell.
- tests/tuning_scl_test.py: canonical Werckmeister offsets, A4-anchoring exact,
  octave-invariance, ET-at-440 == MTS default, + 6 rejecting fixtures. 5 pass;
  lawcheck clean.
- VERIFIED IN THE AUDIO (Goertzel probe on a rendered A4+C4 mid): A4 = 415.25 Hz,
  C4 = 248.50 Hz (Werckmeister C at 415; ET-415 would be 246.8, ET-440 261.6) --
  the -f tuning applies before playback and survives the program remap.
- Humanisation 0.35 = the genre yaml value (fortspinnung.genre.yaml
  humanisation_intensity: 0.35), so the existing .human.mid ARE the requested
  intensity; no re-humanisation needed.

Delivered: D:/Downloads/fortspinnung_{C,Am}_43.human.werck3-a415.wav (47-51 s,
non-silent, 44.1 kHz). Awaiting the operator's ear.

Branch state unchanged otherwise: commit/merge still parked (operator "not yet");
runtests.cmd PENDING.

## 2026-07-05 (22:43) — Seed picks the form (tie disposition) + repetition-gated wrapper; finding 0130 compass overshoot

ï»¿Operator ear verdict on the per-leg engine A/B: "all 3 are nice, i can't say X is better
than Y" -- a TIE. Disposition (operator ruling, same conversation): concert_step is kept
ALONGSIDE concert as an ear-approved equal, and the GENRE'S SEED NOW PICKS THE FORM as
well as the head (fortspinnung_plan.PRELUDE_FORMS, seed % 2: even = concert -- so the
approved seed-42 renders are unchanged -- odd = concert_step). Seed variety now reaches
the harmonic gait, completing the "surface variety is not real variety" arc for this knob.

Also wired the pre-audition repetition gate into tools/fortspinnung_audition.py (every
render to Downloads is gated -- the wrapper path was missing it).

Wiring test added (prelude_leg_engine_test.check_the_genre_seed_picks_the_form): the
odd-seed tower run equals the explicit concert_step compose, same-run equality (a
plumbing invariant, not a byte-pin). 17 tests pass; lawcheck clean.

Rendered the odd-seed shipped experience to D:/Downloads: fortspinnung_{C,Am}_43
(.mid/.human.mid/.note), repetition gate clean.

FILED FINDING 0130 (medium, PRE-EXISTING ON MASTER, confirmed @9c0e106): the concert
register + pedal ramp + wide gate-favoured heads exceed the harpsichord compass --
pitches 91-93 above the checker ceiling 89 in ~half the seeds (concert s47/48/50 top 91;
step s42/44 reach 93), all in the dominant-pedal build. The seed-43 Downloads renders
CONTAIN these (audible as very high climax notes). Root: the tower has no physical-
compass concept; candidate fix = a gate-level headroom criterion (selection, no
clamping). NOT fixed in this branch -- a design decision for its own session.

Commit/merge still PARKED (operator: "not yet"). runtests.cmd PENDING.

## 2026-07-05 (22:22) — Root (i) per-leg engine wired + 9.1 legality validator; concert_step A/B rendered

ï»¿Wired the half-plumbed per-leg engine knob (forms.yaml leg engine: -> PreludeForm.leg_engines
was parsed but never consumed): compile_prelude(leg_engines=...) now gives each journey leg its
own harmonic motor, and gated_head judges each key UNDER THE ENGINE ITS LEG RIDES (score =
render, the #0125 principle; uniform forms reduce to the old key-only gate -- proven inert:
the wrapped concert genre .note is byte-identical to master @9c0e106).

Section 9.1 legality ships as data + validator, falsifiable (prelude_leg_engine_test, 6 pass):
- engines.yaml gains a REQUIRED spinning: bool per engine; a cadential oscillator
  (pedal_point, imitation_restate) is legal only as the OPENING leg (the BWV 775
  establishment device) -- asserted at parse (forms_legality.py, called from parse_form)
  AND at compile (compile_prelude).
- per-hop bend-root existence at the parse seam (exact per-repeats alignment stays plan._leg);
  final-leg circle must close on degree 1.
- Deviation from the 9.1 letter, documented in the plan doc: the specced "no interior V->I
  step in the leg's own key" checker would reject the shipped fifths wheel itself (mid-spin
  5->1 at every elided seam); the delivered invariant is positional.

A/B candidate for the ear: forms.yaml concert_step = concert with the supertonic-minor leg
(Dm in C and in Am) riding descending_step -- the BWV 779 rosalia under the leg's sparse
carrier-swap dialogue: chord roots step down 4-3-2-1, the bass walks the root line, the
follow steps transpose the running cell one degree per chord. concert stays the genre's
shipped recipe; UNMERGED until the ear rules.

Renders to D:/Downloads/legengine_audition (repetition gate clean on all 6):
- PURE A/B, same head gen5_3110: concert_C.mid vs step_C_samehead.mid (and _Am pair).
- As the genre would ship (per-leg gate re-picks the seed head): step_C.mid, step_Am.mid.

Also: filed finding 0129 -- tests/prelude_evolved_test.py fails ON MASTER (pre-existing):
the evolved span assertion still expects the old close_pac 1/2 but the fix D session gave
evolved pedal:8 which bundles the cadential_close. Exactly what the pending runtests.cmd
runs would have caught.

Verification: prelude/fortspinnung battery 112 passed / 1 skipped / 1 failed (= the
pre-existing 0129); lawcheck clean on all touched files; wrapped-pipeline .note byte-equal
to master; workflow validate.py OK. NOT committed (awaiting approval). runtests.cmd PENDING.

## 2026-07-05 (18:44) — fix C + interior variety + operator's target-register/seed workflow (all ear-approved)

Audition-shaped iteration on the FortspinnungModel prelude (all operator-approved by ear).

fix C (applied dominants, S13): each interior ii->V is chromaticised to V7/V via a
length-preserving _BEND re-key in compile_prelude (plan._weave_applied) -- locally
diatonic, warranted, no period.py/scale.py touch.

WORKFLOW RULING (operator, emphatic): NO byte-identical tests; register/tessitura are
adjustable SOFT TARGETS that guide the engine (it re-gates the head and re-composes),
never clamps or byte-shifted copies; he judges each audition subjectively. Removed the
byte-identity test; saved the ruling to memory (tessitura-targets-not-byte-identity).

Register: new `concert` register profile (engines.yaml) -- soprano ~ C4-C6 (arch=9 so the
climax reaches C6), bass ~ E2-B3 -- reached via a `register`/`form` engine rewrite, not a
shifted copy. Tempo set to 112 (the genre defaulted to a slower 96).

Seed variety: gated_head now picks among ALL gate-passing heads (52 sing across the C tour)
by the seed -- a different seed is a genuinely different (still gate-clean) prelude, and it
breaks the best-margin Goodhart family (#0125). A005-clean (seeded, deterministic per seed).

Carrier-swap: accelerating + jittered (textures._swap_leads) -- long lead stretches at the
opening shrinking toward the climax, seeded jitter, so the trade quickens into the arrival
instead of "every N chords". Operator: "gives the impression the piece speeds up, neat."

Climax approach: the dominant leg turned from a static verbatim walking spin into a
TIGHTENING carrier-swap (sparse dialogue) + shortened (final_repeats=1) -- fixes the
bars-16-19 repetition (finding 0123). The wrapper now has its OWN `concert` form.

Verification: functional tests pass (byte-identity dropped per ruling); lawcheck clean;
existing forms/goldens untouched (all new work is gated default-off / new profiles). NOT a
byte guard run -- runtests.cmd + the byte-identity corpus guard PENDING (flagged, not run).
Ready to integrate (operator approved merge/prune/ff).

## 2026-07-05 (16:15) — fix A v1 — the widening-climax bass descent (ear-approved)

Built + operator-approved the interior widening-climax bass (prelude_refactor_plan.md
fix A, S12). Grounded in BWV 939 (the real structural bass descends in register and
parks on the dominant pedal while the upper voice climbs = the widening climax).

Implementation (executor-level, byte-breaking, gated): across the climax build the
interior bass transfers DOWN an octave (arch.bass_widen_drop -> prelude._widen_bass),
widening the span toward the dominant -- the soprano climbs (fix B), the bass sinks
to meet the doorstep pedal. Range-CLAMPED to the register bass floor: the boxed 'low'
profile (figure floor 52, bass already at 31) has no room for a full drop, so only the
higher climax-region bass sinks (mean 42.7 -> 38.9, no subcontra). bass_climax default
False = byte-identical (tower goldens 24 passed/1 skipped); the fortspinnung genre
wrapper enables it.

Chose the executor level (prelude.py) over threading through render_chord, which
SIDESTEPS the period.py M008 debt #0127 AND the pedal-octave-rock coupling entirely.

Operator ear-verdict: "subtle, but yes, the bass widens, approved." The subtlety is
the register constraint; a bolder widening (wider register profile / soprano arch
amplitude) + multi-bar interior pedals + the fuller per-step trajectory are deferred.

Rendered A/B to D:/Downloads (fixA_audition/{base,fixA}_{C,Am}.mid) + the full
humanised pipeline (fortspinnung_{C,Am}_42.human.mid). Repetition gate clean.
Lawcheck clean on all touched files. NOT merged to master. runtests.cmd PENDING.

## 2026-07-05 (15:18) — 1a.1 FortspinnungModel registry wrapper (2-voice, byte-identical)

Built the FortspinnungModel behind a new `fortspinnung` genre, wrapping the
self-contained fortspinnung tower through compose() (prelude_refactor_plan.md
item 1a.1, finding 0124). The prelude now gains dynamics, `.note` engraving and
`.human.mid` humanisation for the first time.

Tower edited ZERO. Glue: composition_model/fortspinnung_{plan,sections,grid,
render,model}.py + data/genres/fortspinnung.genre.yaml + registry/formal_planner
entries + src/fortspinnung_compose.py + tools/fortspinnung_audition.py.

- render_body emits the tower's exact events as Notes -> byte-identical composed
  pitches (fortspinnung_model_test pins them vs compose_full_prelude).
- Modulating HarmonicGrid: one slot per PlanStep (chord pcs from step_chord so the
  chromatic warrant matches the sounded harmony) + a padded close slot; per-event
  degree derived from the slot local key.
- plan_spine returns ZERO shared cadences (the tour's own close is the single PAC)
  via a fortspinnung coverage invariant (falsifiable: a gap raises).
- Emergent tour length reconciled by pre-computing total_bars.

Scope: wraps voiced=False (strict 2-voice). voiced=True packs a sustained dyad
into the bass -> a latent 3rd voice the shared monophonic-voice checker (D008)
rejects -> filed finding 0128 (operator ear-call: 2-voice-clean vs 3-voice).

Verification: 4 new tests pass; tower goldens 41 passed/1 skipped (untouched);
lawcheck clean on all new/edited files. Rendered fortspinnung_{C,Am}_42.human.mid
to D:/Downloads. NOT committed (awaiting operator approval). runtests.cmd PENDING.

Bob (perceptual): unheard by me this pass -- rendered to Downloads for the
operator's ear; 1a.1 changes no pitch, only adds the performance layer.
Chaz (architectural): the tower stays a pure self-contained core; the wrapper is
a thin adapter in the model layer speaking common.domain currency, so the genre
seam and the shared pipeline arrive without perturbing the tower or the corpus.

## 2026-07-05 (14:23) — Fix batch: forms-delete + #117/#126/#127-gitdate; #122/#123 left open

Batch of items in worktree s/fixbatch-jul05, off master @c3b0ac8.

DONE (byte-safe, merged to master):
- forms.py facade DELETED (operator request "refactor the forms.py mess and
  delete it"): the M008-sweep 30-line re-export shim is gone; its 5 importers
  now import directly from forms_recipe (PreludeForm/Station), forms_parse
  (parsers), forms_load (load_form/form_names). Two doc-drift mentions fixed.
- #0117 IMPLEMENTED: the dead PAIR_SPIKE_SINK tractability instrumentation
  removed from solver_pair.solve_episode_pair and the episode_solver forwarding
  facade (PEP-562 __getattr__, _FacadeModule, now-unused imports). Byte-identical:
  corpus byte-identity guard 4/4, 62 episode-solver tests green.
- #0126 IMPLEMENTED: the walking bass no longer asserts when an engine chord
  root leaves the harmonic-minor ladder (natural-minor bVII, G in Am). The ladder
  admits the chord tones it must seat; the seat sounds the REAL root, not a
  substituted scale tone. Byte-identical for the diatonic default forms (any input
  that would change the ladder is exactly one the old code asserted on). Falsifiable
  fixtures added (bVII walk renders + seat sounds pc 7; _seat rejects an off-ladder pc).
- #0127 secondary sub-item IMPLEMENTED: gitdate.add_date passes the file's ABSOLUTE
  path as the pathspec (git anchored in the file's own dir), so a repo-root-relative
  path resolves regardless of cwd -- no more silent fail-open grandfathering a manual
  lawcheck_run.py pre-check. Two falsifiable fixtures exercise the real git query.
- episode_solver.py em-dashes -> ASCII (L019 touched-file compliance).

LEFT OPEN (operator ruling this session): #0122 (seam parallel veto) and #0123
(verbatim interior laps) -- both low-severity, output-changing, ear-gated design
forks (#0122 carries a documented hazard: dodging a seam parallel can force a
worse octave leap). Best decided at the console with the ear.

Bob (perceptual): nothing to audition -- every merged change is byte-identical for
the default/corpus output or lives outside the render path (dead code, a facade
delete, a lint-tool fix). No musical delta.

Chaz (architectural): net -152 LOC. Removes a dead instrumentation path woven
through the 2-voice hot loop, an M008 re-export facade, and a lawcheck fail-open
that masked manual size pre-checks. The #0126 ladder gains a principled seam
(extra_pcs) preserving R015 and the byte-identity of diatonic forms. An adversarial
3-dimension review returned zero confirmed findings.

runtests.cmd PENDING (full suite not run this session).

## 2026-07-05 (03:51) — M008 retroactive sweep across src (69 files, byte-identical)

Applied law M008 (module <=80 SLOC, function <=30 SLOC) RETROACTIVELY across the
whole source tree, per operator directive. Done with ~60 subagents in batched
waves to preserve orchestrator context; every change byte-identity verified.
