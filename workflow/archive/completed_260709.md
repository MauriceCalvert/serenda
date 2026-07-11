# Completed

## 2026-07-09 (23:55) — Per-instrument articulation ungated for Sforzando renders + florence recorder/viol tuning

Branch s/publish-outputs. Operator ear-feedback on the florence minuet: "the
recorder needs more tongue attack. the viola needs to be more legato."

DIAGNOSIS (proven). The per-instrument articulation levers -- the mix `fill`
(separation <-> legato overlap) and `velocity_boost` (onset bite) -- were applied
ONLY for a keyswitch-mode target (exordium_perf._apply_keyswitch_phrasing gated on
target.artic_mode == "keyswitch"). Florence auditions target-less, and every
Sforzando patch is velocity/duration mode (no keyswitches), so the ENTIRE
data/humanisation/mix/*.yaml articulation system was inert for these renders. First
proof: editing the recorder/viol fills produced a byte-identical .human.mid. The
vcsl_recorder target file even documented the intent ("legato vs detached comes
from note length + the mix fill") that the code never honoured -- a real gap.

FIX (operator chose "fix the render pipeline"). Played length is a note-LENGTH /
velocity change, not a keyswitch, so it must apply to any ensemble render.
- `_apply_keyswitch_phrasing` -> renamed `_apply_played_length`; dropped its
  `target` param; gate is now `curves is None or mix is None` (applies whenever an
  ensemble mix + articulation labels are present, any target incl. None).
- `_build_render_curves` now carries the articulation LABELS on every path (they
  drive played-length); the dynamic CC stays cc-only and the keyswitch ARMING
  stays gated on the keyswitch target in _build_channel_track (verified
  independently gated), so populating labels never wrongly arms.
- Recorder tongue: data/humanisation/mix/vcsl_recorder_alto.yaml -- shorter fills
  + per-label velocity_boost (legato 0.52/+8, non_legato 0.35/+8, tenuto 0.72/+6,
  default 0.35). Viol legato: data/ensembles/florence.yaml duck default_fill
  1.02 -> 1.15 (overlap -> mono legato glide), staccato 0.55 -> 0.62.

BLAST RADIUS (bounded, verified). Only renders composed WITH an explicit
`ensemble:` binding are affected. The approved harpsichord audition (`--genre
minuet` -> no compose-time ensemble mix) is BYTE-IDENTICAL pre/post-fix (proven) --
no re-listen needed. The recorder mix is shared by every alto-recorder ensemble
(no per-ensemble LEAD override exists), so baroque_recorder_duo gets the tongue
tuning too (operator accepted the global recorder change).

BOB (perceptual, pending operator audition). Florence now differentiates the two
voices' articulation for the first time: the alto recorder speaks with clear
separation and a firmer onset (fill applied at ~0.52 vs its former full length),
the bass viol overlaps its notes into a legato glide (0 -> 11 overlaps). The
harpsichord is untouched.

CHAZ (architectural). The mix articulation was wrongly coupled to the keyswitch
target; the fix decouples played-length (its true nature is target-independent).
Keyswitch arming + dynamic CC remain target-gated; the bare keyboard corpus path
(no ensemble mix) stays byte-identical (guarded by check_no_mix_leaves_lengths_
untouched + check_no_curves_leaves_lengths_untouched). A005/A008 intact (render
edge, past the engraving boundary).

VERIFICATION. Recompose florence -> recorder dur 0.73 -> 0.46 beats, vel up, viol
overlaps 0 -> 11; note-on counts identical (composition unchanged). Harpsichord
.human.mid byte-identical pre/post-fix. 357 targeted tests green (perf_render, mix,
writer, exordium, driver, humanise, notation, annotation, compose_output);
lawcheck clean. Docs updated (render_mix spec + model, compose_pipeline .md/.html,
perf_render docstrings). Rendered to D:/Downloads/minuet_circle_of_fifths_C_seed42_
florence.flac -- AWAITING OPERATOR AUDITION (ear-gated; the fill/boost numbers are
a first pass, dial-able).

## 2026-07-09 (22:58) — Output policy: annotations to .ly only, PDF by default, no .humanise.json

Branch s/publish-outputs. Reshaped the output-artifact set for BOTH the compose
CLI path and the publish path (operator 2026-07-09).

WHAT CHANGED
- Annotations engrave to the LilyPond .ly ONLY. The MusicXML annotation sink
  was removed at source (MuseScore choked on the in-score rehearsal marks /
  analysis lyrics): dropped `annotate_musicxml` from `engrave_score`, deleted
  `src/output/annotation_mx.py`, and unthreaded its lyric/mark plumbing from
  `musicxml_writer` / `mx_measure` / `mx_note`. The .mxl is now unconditionally
  clean urtext; the .ly keeps its plan header + boundary marks.
- PDF is a default output, overridable with --no-pdf. New shared edge helper
  `src/output/pdf_compile.py` (find_lilypond + compile_pdf, compiles through a
  '#'-free temp stem so a sharp home key never reaches LilyPond). `compose`
  gained a `pdf` flag; `driver_outputs` compiles the engraved .ly -> <stem>.pdf.
  CLI `--pdf/--no-pdf` (default True); `compose_run` threads it to batch AND
  publish. The publisher's `score_pdf` now reuses `compile_pdf` (A007 DRY).
- The replay .humanise.json is no longer in the default output. Gated behind a
  `write_sidecar` flag (default off) through compose -> _write_outputs ->
  _write_performance_render; the sidecar is still built in memory to drive the
  performance render, so .human.mid is unchanged. The lab (its only consumer,
  shadow_runner) opts in with write_sidecar=True, so the intensity slider still
  works.
- MusicXML ships ONLY as compressed .mxl (already true; verified no plain
  .musicxml is ever written). .trace unchanged.

BOB (perceptual). The music is untouched -- same notes, same .mid / .human.mid
render -- so the piece sounds exactly as before; nothing to re-audition. The
gain is legibility: the .mxl opens cleanly in MuseScore now, and a printable
PDF drops out of every engraved run.

CHAZ (architectural). The annotation-into-MusicXML path is removed, not gated
behind a fallback, so the .mxl cannot regress to an unimportable state. PDF
compilation lives in one shared edge helper consumed by both paths (A007);
layering holds (driver_outputs / publisher -> output.pdf_compile, never
upward). The sidecar suppression is a real opt-in, not a deletion -- the lab
keeps its capability. A005/A008 intact: PDF and sidecar are edge IO past the
engraving boundary; the .note is byte-untouched.

VERIFICATION. `compose --genre minuet --annotate` emits .note/.mid/.human.mid/
.mxl(clean)/.ly(annotated)/.pdf/.timeline.txt/.trace and NO .humanise.json / NO
.musicxml; `--no-pdf` drops only the .pdf. 141 targeted tests green
(annotation, notation, mx, driver, compose, publisher, lab, new
compose_output_flags). lawcheck clean on every touched file. Docs updated
(annotation.md, publisher docstrings, engrave/driver docstrings).

OPEN. PDF-by-default is a no-op when notation is NOT engraved (a bare `compose
--genre X` with no --annotate / SERENDA_NOTATION writes no .ly, hence no PDF).
Flipping notation itself to default-on is a separate, larger change and was not
in scope. Awaiting operator commit approval.

## 2026-07-09 (22:16) — Circle-of-fifths modulating minuet (EAR-APPROVED) + gentler harpsichord left hand

Two ear-approved pieces of work on s/minuet-modulating, both auditioned on the
current house harpsichord (VCSL Flemish Full, Werckmeister III / A4=415,
reverb-on, -3 dBFS) and APPROVED by the operator 2026-07-09.

1) CIRCLE-OF-FIFTHS MINUET (env-gated SERENDA_PERIODIC_CIRCLE_OF_FIFTHS=1). The
periodic model swaps its binary I->V || V->I spine for a CONTINUOUS modulating
one: the gait tune spins DOWN the circle of fifths (subdominant chain) out N
areas (SERENDA_PERIODIC_CIRCLE_STEPS, default 3) then home, ONE final PAC, NO
interior cadences (2026-07-06 flow on the dance). Each key SEAM gets a subtle
V->I arrival: harmonic_planner_dominant._apply_seam_tonicisation re-keys the last
bar of each outgoing area to the incoming key's dominant (tonicise_key_seams,
opt-in, every other genre byte-untouched). D/seed3331/24bars -> D->G->C->F->D,
seams at bars 5/10/15/20, key_corr 0.841, 0 err/0 warn. New continuous invariant
validator (plan_invariants.validate_periodic_continuous_invariants) + 16-test
suite.

2) GENTLER HARPSICHORD LEFT HAND (operator: "left hand a bit overpowering, a tad
gentler"). Root cause: the keyboard audition path (reaper_render --ensemble
harpsichord, target-less) emits NO lead/duck level ride, and the Sforzando
harpsichord ignores velocity -- so both hands rendered at unity VOLPAN, zero
per-voice differentiation. Fix: a NEW static per-voice `level_db` seat on the
ensemble (sibling of pan/send), applied at the render edge as the VOLPAN volume
(10**(db/20)). A005-safe (render-only, on EnsembleMix not EnsembleBinding).
harpsichord.yaml voice 1 (bass) = -2.5 dB -> VOLPAN 0.7499. Threaded
EnsembleVoice->EnsembleMix.levels->VoiceTrackSpec->_set_volpan; dB bound reuses
the mix envelope [DUCK_DB_MIN, LEAD_DB_MAX]. Falsifiable tests: attenuation test
(fails against the old hardcoded unity), out-of-range + bool rejection, a
harpsichord-seat assertion. render_mix.md S5.3 updated. Blast radius: all
keyboard genres through the harpsichord ensemble (generally-good default).

Branch ff'd onto master (picked up the ritornello key_stations M006 fix + the
Flemish-Full/reverb render pipeline). 70 targeted tests pass.

## 2026-07-09 (22:14) — ritornello: keys.py -> key_stations.py (M006 filename-uniqueness fix)

Master (via the bwv1054/ritornello merge, 46c827d) shipped a SECOND `keys.py`
under src/ (`src/ritornello/keys.py` alongside the pre-existing
`src/figuration/fortspinnung/keys.py`), violating M006 (filename uniqueness) and
FAILING `tests/key_journey_resolver_test.py::check_filenames_unique` on a clean
master checkout.

Fix: `git mv src/ritornello/keys.py src/ritornello/key_stations.py` (a tracked
rename, 0 content change -- the module derives the concerto tour's key STATIONS
and resolves program-table key symbols). Updated the 3 importers
(composition_model/ritornello.py, ritornello/program_loader.py,
ritornello/program_segments.py) and 2 stale doc references (a module docstring +
docs/Tier3_Design/bwv1054_genre.md). The older fortspinnung/keys.py is left as-is.

Tests: check_filenames_unique + ritornello_test + ritornello_tables_test = 36
pass; bwv1054 composes end-to-end (144 bars, 0 errors). Spawned from a task chip
during the minuet-modulating session.

## 2026-07-09 (16:17) — Ritornello dialect extracted to data/ritornello/ (byte-identical)

Refactored the ritornello Form package so the BWV-1054 dialect lives in data/ritornello/ and src/ritornello/ is a reusable concerto-allegro machine. cells.yaml (verb vocabulary, arity-validated), skeletons.yaml (chord-row fragments + per-kind recipes; dumb part language: names/params/repeats), program.yaml (ranges table = draw+walk order, odd-delta set, rung ladders, ordered A/B entries; bar counts derive from composed skeleton span sums), bar_programs.yaml (per-recipe verb scripts run by a generic bar-cursor interpreter over a dict verb registry, A001). harmony_a/harmony_b deleted; program/program_segments/render_dispatch rewritten as thin consumers; SEGMENT_KINDS closed set replaced by load-time kind-has-recipe+bar-program closure (program_validate). Loaders are defensive and falsifiable (13 new E007 checks in tests/ritornello_tables_test.py). BYTE-IDENTICAL gate passed: G/42, D/13, D/3331 .note files diff empty vs pre-refactor references. 51 tests green; lawcheck exit 0 on all touched files; all new modules <= 76 SLOC; YAML <= 216 lines. Docs updated in the same change (bwv1054_genre.md S3+S6, composition_model_registry.md). Staged on s/bwv1054, awaiting operator approval to commit.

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

## 2026-07-09 (12:17) — Genre bwv1054: ritornello Form (6th model) built from verified BWV 1054/i grammar

Full-cycle build on s/bwv1054. ANALYSIS: extracted 8 full-depth .note witnesses
from bach.db (BWV 1054/i target + 1042/i original + 1052/1053/1055/1056/1058
first movements + Italian Concerto); 19-agent verified analysis (5 lenses on the
target, each adversarially spot-checked against the raw rows; 7 sibling
profiles; synthesis dossier; completeness critique with 15 gaps, all ruled).
Distilled to docs/Tier3_Design/bwv1054_grammar.md (da-capo A B A-prime frame,
five-limbed ritornello H T | F1 | M*3 | C | Y P P K Z, beat-3 landings with
universal elision, falling-third motor entry, mediant-minor far point +
third-relation splice, texture-state machine mined from Bach's own harpsichord
part: LH 100% monophonic, RH 95%). Raw reports archived in
docs/Tier3_Design/bwv1054_analysis/. DESIGN: bwv1054_genre.md -- genre =
(occasion concerto, form ritornello, idiom seed-drawn broken_chord/scalar);
new 6th Form model (sectional has no material recall; cadence budgeter demotes
the frame's pillars); directly-built sub-bar HarmonicGrid (half-bar applied-
dominant chains, dim7 plateaus, all sharp-side warrants); ONE engine cadence
(final PAC), interior landings renderer-owned + elided (house flow rule).
BUILD: src/ritornello/ (19 M008-modules) + RitornelloModel + legality.yaml
concerto occasion + data/genres/bwv1054.yaml; plagiarism gate
(tools/plagiarism_scan.py, interval n-gram scan vs the witness corpus,
unique-source criterion, falsifiable fixtures). VERIFIED: seeds 42/G, 13/D,
3331/D + total-bars=150 all compose 0 errors; byte-identical determinism;
repetition gate clear; lawcheck clean; 9 new + 51 existing targeted tests
green. BOB->CHAZ: Bob's five ranked problems -> fixed in-session: degree-6
close-anchor bug (every Z landed on a sixth), R5 note-identical internal
replay (now re-elaborated: inverted drum, permuted bass answer, shifted
cells), echo twin-bars, crest/LH unison collision, cross-beat dotted sighs in
Y; filed 0148 (ending seam cliff + thin engine close; renumbered from 0144 on integration -- collided with the invention-episode 0144), 0145 (no tied
suspensions), 0146 (B7 paragraph rhetoric, audition-gated), 0147 (writer
%.4f duration precision). Renders: D:/Downloads/bwv1054_{G_42,D_13,D_3331}
.flac (REAPER harpsichord chain). Awaiting operator audition + commit
approval.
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

