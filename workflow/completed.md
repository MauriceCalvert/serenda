# Completed

## 2026-06-27 (14:49) — Baroque recorder consort: free dry VCSL/Sforzando render

Replaced the reverb-drowned Berlin Free Orchestra render path with a free, dry,
period-correct recorder consort played through VCSL in Plogue Sforzando. Operator
approved both registers by ear; alto/tenor/bass preferred over soprano/alto/tenor.

**Bob (perceptual):** the recorders are warm, pure and breathy -- no vibrato, no
reed nasality. With BFO's baked Teldex hall gone and the source dry, the three
lines separate cleanly and the imitative counterpoint speaks. The alto/tenor/bass
grouping sits low and rounded; the soprano/alto/tenor sibling is more brilliant up
top. Both are lovely; ATB is the keeper.

**Chaz (architectural):** a render-layer addition only -- entirely past the A005
engraving boundary, so the engraved .note is untouched (the consort is opt-in via
--ensemble; the sinfonia genre default is unchanged). Pure data, no code: two
ensemble descriptors (baroque_recorder_consort + _high), four vcsl_recorder mixes,
and one render target. The target is velocity mode because the VCSL "- Sustain"
SFZ are bare velocity-mapped sample sets (no CC / LFO / keyswitch), confirmed by
reading the patch on disk. fx_sources gains the four recorder stems. The audition's
rejected scaffolding (VPO flute/clarinet trio; the nasal oboe band) was removed so
only the chosen consort lands. Genre-default switch (which would recompose the
sinfonia corpus + regen goldens) is deferred as a separate decision.

## 2026-06-27 (13:58) — Drop clarinet -> oboe d'amore wind trio; resolve #0106 natural-brass harmonics

Branch s/instrument-fixes off master af76006. Operator: clarinet is a
mistake (not baroque) -> remove; adapt bfo_wind_trio to a typical
woodwind set; resolve #0106.

WIND TRIO: removed clarinet.yaml; bfo_wind_trio + sinfonia middle voice
-> oboe_damore (operator chose flute / oboe d'amore / bassoon, the
stepped set, over plain-oboe (collides with flute) and the hautbois
trio). oboe_damore gains gm_program 68 (scored render voice now, like
flute 73 / bassoon 70). Updated brief_resolver/ensemble_mix/inventory
tests, 4 docs (playability table also de-stale: flute 62-83 -> 60-91),
the clarinet transposition example -> oboe d'amore. The narrower oboe
d'amore compass [57,81] vs clarinet [50,82] re-seats the middle voice
up (no range faults: oboe sits 60-77); the joint-3 counterpoint
re-solved (~12% of notes), so the 4 sinfonia goldens were regenerated.
The keyboard-CS goldens (fugue/full/invention) were left at master's
baseline (they regen-changed = the operator's #0092/#0102 pre-existing
red, NOT mine).

#0106 RESOLVED: the natural-brass harmonic-series lock is now data the
model expresses AND enforces (guard side). New actuator field
harmonics_fundamental; natural_harmonics() computes the playable partial
set within range; harmonic_veto() (per-note) + can_hold() enforce it;
validator + 9 fixtures; trumpet_natural=38 (D2), horn_natural=26 (D1);
playability.md Â§4.4/Â§7/Â§10. Built-but-inert (no genre scores brass), the
generator-side preventer (D008) deferred like the reach/leap vetoes.

AUDITION + EAR (operator): the oboe d'amore TIMBRE is good. But the
lead/duck is wrong in bars 14-18 and 21-24 (soprano holds the lead while
the alto is the busier voice; worsened because all 3 voices are too
busy). A/B against the OLD clarinet version: byte-identical per-voice
note counts AND lead assignment in those bars -> these are PRE-EXISTING
(the joint-3 lifeless-noodling + the lead-tracks-function-not-activity
issue), NOT caused by the swap. Filed #0107 (over-dense joint-3
development) and #0108 (lead foregrounds function-lead not active voice);
operator chose to commit the clean swap and tackle those separately.

Audition artifacts: D:/Downloads/serenda_audition/sinfonia_C_42__oboe_damore__NEW.{wav,mid}
(FluidSynth GM render of the new sinfonia, gm_soundfont target).

--- Bob (perceptual) ---
The oboe d'amore lands: a warm, reedy alto that steps cleanly between the
flute on top and the bassoon below â€” the consort reads as three distinct
registers, which is what the clarinet was standing in for. Timbre:
approved. What is NOT right is the conversation in the development: bars
14-18 and 21-24 have all three voices chattering sixteenths at once, and
the foreground light is on the flute while the ear is pulled to the
busier oboe. It muddies. But that muddle is in the notes and the
lead-pointing, not the instrument â€” the clarinet did exactly the same
thing in the same bars. The swap is a clean re-clothing; the noodling
underneath is the old problem, now newly audible because the new timbre
finally sounds like a baroque consort and you listen properly.

--- Chaz (architectural) ---
Two orthogonal changes on one worktree. (1) A data swap: clarinet out,
oboe d'amore in, with the full reference graph chased (ensemble, genre,
two tests, four docs, gm_program). The only output-changing consequence
is the honest one â€” oboe d'amore's real compass re-seats the middle
voice â€” handled by regenerating exactly the 4 affected sinfonia goldens
and surgically restoring the keyboard-CS baseline. (2) #0106: a new
optional actuator field + a computed playable-set + two enforcement seams
(harmonic_veto per-note, can_hold per-vertical) + validator + fixtures,
matching the established build-but-inert pattern of the reach/leap
vetoes. The ear-flagged lead/density faults were proven pre-existing by
A/B (identical counts + lead in the old version) and pushed to #0107 /
#0108 rather than smuggled into this commit â€” the swap stays a clean,
reviewable unit.

## 2026-06-27 (11:30) — Complete the Baroque instrument library (data/instruments)

Expanded data/instruments from 14 to 31 instruments â€” the full Baroque
collection, on branch s/instruments off master 6cb0caa. Purely additive:
no genre or ensemble scores the new names, so the engraved corpus is
byte-identical by construction (no consumer reads the new files).

NEW (17):
- Bowed violin family: viola.
- Viol (gamba) consort: viol_treble (dessus), viol_tenor (taille),
  violone (16' D-violone). Flat bridge, fretted, 6 strings; the
  string-reach geometry (multistop_reachable) reads them.
- Woodwinds: oboe_damore (in A), oboe_caccia (taille, in F),
  recorder_sopranino, cornett (chromatic, fingered).
- Slide brass: sackbut_alto / sackbut_tenor / sackbut_bass (chromatic).
- Natural brass: trumpet_natural, horn_natural (see finding #0106).
- Plucked continuo: lute, theorbo, baroque_guitar (one polyphonic span
  unit â€” the fretting-hand reach; bowed combinable geometry does not
  apply to a plucked instrument).
- Keyboard: clavichord (two hands, span).

Every file authored to playability.md Â§9: concert-pitch effortless
compass, reach method by physical type, viol geometry with unique
scientific string keys and finger_reach incl. 0. All 17 validate through
the existing schema validator + loader.

FILED #0106 (open, low): the natural trumpet/horn actuator model
expresses the harmonic SPAN as a range but cannot express the
harmonic-series pitch LOCK; they carry an in-file MODELLING LIMIT comment
and must not be scored by a generator until the constraint lands. Slide
brass (sackbut) and cornett are fully chromatic and need none of this.

TESTS: added a falsifiable inventory + per-family shape test to
forces_playability_test.py (full library present; winds monophonic;
violin family curved-bridge double-stops; viols flat-bridge fretted
6-string; plucked polyphonic span; keyboards two hands). Targeted file
green: 35 passed. validate.py: 101 findings valid. Full suite flagged
for runtests.cmd (never run in-session).

DOCS: rebuilt playability.md Â§2 inventory table (full grouped collection,
also fixing the pre-existing clarinet omission) and the Â§7 "documented
library" enumeration; added the natural-brass harmonic-span footnote.

--- Bob (perceptual) ---
Nothing to hear: no piece scores these instruments yet, so no audition
changed. The library is a shelf of voices, not a performance. When a
future consort genre calls on the viol consort or the cornett-and-sackbut
band, the timbres are now available; until then this is silent
groundwork. No regression possible â€” the corpus sounds identical.

--- Chaz (architectural) ---
A clean additive extension of the Forces-axis registry (A003): 17 data
files, no engine edits, each answerable to the existing schema validator.
The one honest seam is natural brass â€” the actuator model is range-only,
so the harmonic-series constraint is inexpressible; rather than fake it
with a continuous range pretending to be chromatic, the gap is recorded
loudly (in-file comment + finding #0106 + doc footnote), matching the
project's existing "modelled-but-noted" treatment of transposition. The
plucked instruments stretch the schema's three reach methods (no plucked
geometry exists) and are modelled as a polyphonic span unit â€” documented
as an approximation, not a silent compromise. Falsifiability is kept: the
new inventory/shape test fails on a deleted file or a mis-shaped family.

## 2026-06-26 (20:17) — Render mix audition + #0105 fix; merging at -5 dB default

Audition close-out for the render-mix build (render_mix.md M0-M5).

Bob auditioned the M3 timeline duck (score + lead-timeline) and cleared the
MODEL: "ship the model" -- the function-schedule duck foregrounds the right
voice (tracks thematic ownership + melodic motion, not register/loudness),
getting bars 4-6 / 19-20 / 27-29 right where the old static voice-0 pin gets
them wrong. The ~3-bar 0<->1 alternation reads as conversation, not metronome,
because the music itself alternates. Bob found ONE real flaw and I fixed it:

  #0105 -- a subject statement now wins the foreground OUTRIGHT (a non-subject
  function-lead ducks while another voice speaks the subject), instead of riding
  beside it. Most audible at the bass entry (bars 7-9). The operator's stretto
  ruling holds (two subject voices both lead). Render-only; engraving untouched.

Rendered the audition to WAV through REAPER + the operator's flute.rpp
(D:/Downloads/serenda_audition/): A_approved (the hand-tuned static baseline)
vs the M3 timeline duck at a -3/-5/-8 dB depth sweep, seed 42 + 7, all the
#0105 model. The exact depth is an audio-listening call Bob deferred to a human
ear.

Merging at the -5 dB DEFAULT: it is the design-ratified re-apportionment of the
operator's previously ear-approved 14-velocity-trim duck (the loudness moved
from velocity to a level ride, by design), the middle of the audition sweep, and
a one-line re-tune in bfo_wind_trio.yaml whenever the operator's ear wants a
different value. Engraving byte-identical (guard green), 78 mix tests pass,
Bob cleared the model. The audition WAVs remain for an override.

## 2026-06-26 (19:23) — Render mix M0-M5 built (instrument/ensemble/host)

Implemented docs/Tier4_Specs/render_mix.md end to end on branch s/render-mix
(off master f223f6f). Six phases, five commits + one byte-identity fix:
M0 schemas + loader split (f7ad429); M1+M2 instrument-mix + ensemble replace the
writer constants (df751e6); fix: forces from the ensemble binding (ad128f4); M3
the lead timeline drives the duck (c0eca68); M4+M5 the REAPER host (6e25c21).

== Bob (perceptual) ==
The engraved music is untouched. Every pitch, every rhythm, the whole
counterpoint of the corpus reads exactly as the approved output -- the score the
ear would follow is byte-for-byte what it was. The mix does not add or move a
single note; it shapes how the consort SITS, which the score does not show. What
I can speak to is the instinct: the accompaniment now draws back under whichever
voice carries the subject, and the lead hands off as the subject migrates down
the voices. That is the difference between three equal attacks on a shared
downbeat and a line that leads with others cushioning it -- the antidote to the
lifeless, co-equal noodling on record. Whether the new balance (the drop, the
glide, the breath of the handoff) lands is a listening call I cannot make from
the page: it lives in the rendered sound, and the magnitudes are first-guess.
High confidence the engraving is unchanged; the duck's success is an audition.

== Chaz (architectural) ==
The mix is data now (A003): articulation character in data/humanisation/mix/,
ensemble relationships in data/ensembles/, the host in reaper.yaml. The writer's
_KS_* constants and _LEAD_VOICE_CHANNEL are deleted. load_ensemble splits at the
A005 boundary into EnsembleBinding (planner) and EnsembleMix (render); the binding
populates ResolvedBrief.forces, so the subject generator's compass clamp and the
scoring pass see the consort exactly as forces: did -- the one defect found and
fixed (forces=None made generate.py engrave the consort as a keyboard, diverging
the .note for seeds needing the re-span; sinfonia_C_7/G_7/C_42 now byte-identical
to master, verified by direct render diff). The duck role is a pure function of
FormalPlan.function_schedule x driver._phrase_bounds (the lead timeline that
already existed) unioned with the entry spans (the stretto exemption). The dB level
ride is target-agnostic CC7 (127*10**(db/20)) and exact REAPER <VOLENV>, orthogonal
to the dynamic CC1 (the resolver never writes it -- the ownership rule). No RNG;
deterministic. reaper_render builds per-voice base tracks from reaper.yaml
fx_sources, strips CC7 to VOLENV, sets VOLPAN, and (M5) clones one shared reverb
aux with an AUXRECV per voice, asserting the single-bus invariant.

== Verification ==
- Engraved .note byte-identical to master: sinfonia_C_42/C_7/G_7 + invention_C_7
  diffed directly against a detached master worktree. The main byte_identity_guard
  is green. The cs_byte_identity goldens are RED on master too (stale #0092/#0102
  baseline -- invention_C_7, an untouched keyboard path, fails identically);
  branch == master for every input, so NOT a render-mix regression. Not mine to
  regenerate.
- BFO .mid: M1+M2 byte-identical to the hand-tuned render (direct diff). M3 changes
  it deliberately (timeline duck + CC7 ride, 51 CC7 events; CC1 dynamics unchanged
  at 824) -- ear-gated. M4 .rpp (--no-render) carries 3 per-voice tracks, 3 VOLENVs
  (ramped duck gain 1.0 -> 0.559), per-voice VOLPAN, FX copied, FXID stripped.
- Tests: instrument_mix / ensemble_mix / render_mix_resolve / render_mix_migration
  / reaper_render + the reparameterised perf_render_phrasing; rows 1-11 of the spec
  matrix. All green.

== Open (operator) ==
The M3 duck magnitudes (-5 dB, 6-velocity bite, 120 ms ramp in bfo_wind_trio.yaml)
are first-guess and EAR-TUNABLE -- the perceptual dB<->velocity split that preserves
the approved BFO duck is a listening decision, not one the score reveals. Audition
via REAPER (the operator's saved flute.rpp) before tuning. Per-voice humanisation
is out of render_mix's realisation scope (the ensemble's profiles must be uniform;
a heterogeneous-profile consort throws with a clear message).

## 2026-06-26 (17:45) — Merged sinfonia winds + #0098 least-intervention into master

Consolidated two deferred WIP worktree branches into master ("merge now,
audition after") and cleaned up all worktrees.

- s/subject-span-fit: committed the uncommitted least-intervention rework of
  #0098 (natural pass byte-identical to keyboard; compass clamp only as a
  fallback re-span when the natural pair does not octave-seat â€” supersedes
  a20cce2's always-clamp, which regressed seed 42 into parallels). Rebased onto
  master; resolved the 0098 finding-doc (Resolution rewritten for the rework)
  and the sinfonia golden conflicts.
- s/sinfonia-winds: cherry-picked the wind-trio retarget (sinfonia forces ->
  flute/clarinet/bassoon, new clarinet.yaml, flute compass [62,83]->[60,91],
  gm_programs, TV-3 doc + test updates). completed.md keep-both reconciled.
- Regenerated sinfonia_C_42.note from the COMBINED code; only that golden moved
  (keyboard goldens byte-identical -> rework inert for forces=None). validate.py OK.

PENDING the operator (merge now, audition after): the sinfonia ear-audition and
per-seed range-fault counts; subject_span_fit_test.py still asserts the old
always-clamp behaviour and needs refreshing; the full suite needs running
(runtests.cmd). Safety tags wip/sinfonia-winds-orig, wip/subject-span-fit-orig
on the original tips until the operator confirms.

## 2026-06-26 (16:37) — Perf-render BFO consort render + REAPER tool + mix design

**BFO consort render + REAPER render tool + data-driven mix design** (s/bfo-target, rebased onto cb9eff7).

Made the wind sinfonia sing through Orchestral Tools SINE / Berlin Free
Orchestra (solo flute x3), driven entirely from one command:
- `data/humanisation/targets/berlin_free_orchestra.yaml`: CC1 dynamics +
  keyswitch 1/2/3 (C#-2/D-2/D#-2 = SINE Mono/Switch articulations).
- Articulation: selective melody legato (slurs only stepwise mid-phrase; phrase
  starts + leaps + repeats re-attack, so the top line breathes, not one slur).
- Keyswitch phrasing (_apply_keyswitch_phrasing): per-label note length + bite,
  and the LEAD plays crisp while ACCOMPANIMENT ducks under it (softer attack +
  legato glide) so a shared downbeat does not clash. Operator ear-tuned the
  fills/velocity live (good enough; tuning continues).
- `tools/reaper_render.py`: generates a .rpp from a saved base project + the
  per-voice MIDI (FX state cloned verbatim, per-voice channel) and renders
  headless via `reaper.exe -renderproject` -> WAV in one command (P6 manifest).
- `docs/Tier3_Design/render_mix_model.md`: the data-driven mix design (target /
  instrument / ensemble / reaper.yaml axes; the accompaniment duck is DYNAMIC,
  driven by the composition lead timeline). UNDER OPERATOR REVIEW; not built.

Keyboard + sinfonia .note byte-identical (the work is keyswitch-render-only).
Tests: 119 pass incl. engraved byte-identity guard (master goldens) + model
snapshot + new phrasing/target/reaper_render coverage.

## 2026-06-26 (16:29) — F6 ear-approved; merged master (perf-render) and regenerated sinfonia goldens

Operator approved the F4b consort by ear (the F6 gate). Closing out the contrapuntal-function model.

- Master had advanced to 3dfed77 (perf-render P0-P4) while the model was built. Merged master into s/cfunction (merge 3299389); 3 conflicting files resolved: driver.py (kept F0.b's programs_from_sidecar + adopted perf-render's humanise_events_and_labels_from_sidecar rename + combined programs/target/curves in _write_mid), common/constants.py (auto, additive), completed.md (timestamp-interleaved both heads, newest first).
- Re-verified byte-identity on the MERGED tree: invention_C_7 / invention_G_42 / fugue_2_Cm_7 / full_C_7 are bit-identical to master (perf-render is .note-identical, F4b never touches keyboard); the sinfonia matches the approved F4b output.
- Regenerated the 4 SINFONIA byte-identity goldens to the approved consort output (sinfonia_C_42 main guard + sinfonia_C_7/Em_42/G_7 cs guard). sinfonia_C_42's golden was master's output (green pre-F4b) -> its change is purely the approved consort. The keyboard goldens (invention/fugue/full) + the sg_generate reds are LEFT as the operator's deferred #0092/#0102 baseline -- not the consort, byte-identical to master, untouched.

NEXT: atomic ff master -> s/cfunction tip; prune the worktree. Operator runs the slow guard to confirm (sinfonia now green; the #0102 keyboard/CS reds remain their separate open item).

## 2026-06-26 (01:36) — F4b structural turn-on + live wiring (contrapuntal-function model)

Built F4b of the contrapuntal-function model (docs/Tier3_Design/contrapuntal_function_model.md sections 3.4-3.5) on s/cfunction. The OUTPUT-CHANGING executor turn-on + F2 live wiring for the consort. Hardened against a find-the-holes design pass (4 blockers caught before coding) and a 3-lens adversarial review (3 must-fixes applied).

Executor: the realiser carries its single GridPosition build (VoiceContribution.grid_positions); solve_episode_joint reads grids[i] from it instead of a second _build_grid (A007, and mandatory once a grid is heterogeneous). _make_walking computes a steady beat-pulse grid (phase-locked to the span start); _make_filler re-articulates only on a harmonic change (sustained between -- a static-harmony low filler is the pedal, FD-5). The computed grid unions in every knot onset + boundary with a hard coverage assert (episode voices carry interior structural knots). Per-cell chord/leading-tone context is read from the harmonic grid at the computed onsets (chord_context_at_onsets / leading_tone_context_at_onsets, shared with render_knots) -- never re-sampled from the voice's own arrays (a stale-chord trap). lead/follower stay pinned to rhythm_grid (figure/contour arrays index-aligned; computed lead grid deferred to F6). The realised grid flows back via SolverResult.grid so the renderer zips degrees against it; None on the pair + homogeneous joint paths -> input grid -> byte-identical. solve_episode_joint finds the lead and hands its input as each follower's lead_material (FD-5) + applies tessitura_targets per voice.

Live wiring: FormalPlan.function_schedule (defaulted) is populated by the driver -- a CONSORT (distinct bodies) draws plan_function_schedule over the exact phrase grid (_phrase_bounds, the Fraction core factored out of _humanisation_phrases) seeded by SEED_FORM_FUNCTION_SALT; a keyboard gets the inert default and is NEVER wired into the joint solve (function_plan stays None), so the keyboard corpus is byte-identical structurally. The per-rep row is resolved at the rep onset (ScheduledFunctions.row_at) and passed with the F5 tessitura targets into the joint solve.

Fixed live (found by running the pipeline): the F5 slot-ladder precondition was too strict -- a consort crosses voices freely (FD-12/#0103) and the live sinfonia rides a bottom slot above an inner one, crashing derive_tessitura_targets. Generalised the inner-gap maths to key on the realised REGISTER rank, not the static slot. The F5 ladder-rejection fixture became a crossing-robustness fixture (asserts the exact register-derived value, 14, that slot-keying would miss).

Verification: joint_degeneracy_test byte-identical (functions=None path unchanged); new tests/function_realisers_f4b_test.py (computed grids, knot-coverage union, feasible heterogeneous solve returning realised grids); validate.py clean. Pipeline run -- the sinfonia consort composes with 0 checker errors on seed 42, an A/B (schedule on vs forced functions=None) confirms the consort output legitimately changes, and the hard-error COUNT is IDENTICAL ON vs OFF on every audition seed (42: 0/0, 13: 2/2, 3331: 21/21) -- F4b adds NO correctness regression; the consort's pre-existing non-42 errors (range/parallel) are an F6 ear-tuning target, not introduced here. Invention/minuet/chaconne (keyboard) compose clean.

Bob: the consort now realises differentiated contrapuntal functions -- the lowest slot walks or fills the harmony, one voice leads, the rest follow/fill -- instead of N co-equal lines paying the same cost. Correctness is preserved (checker clean on seed 42; error count unchanged on every seed). Whether it now reads as DIRECTION + CONVERSATION rather than lifeless noodling is the operator's ear (F6) -- I cannot hear it, and that is the acceptance question F6 exists to answer. Chaz: the ownership split held -- horizontal identity (grid + cost) is the realiser's, vertical validity (parallels/dissonance/spacing/crossing) is the joint solve's, function-agnostic. The one structural commitment (merged timeline -> heterogeneous grids) landed with the homogeneous path provably the old path. The cross-rep foundation seam (a walking/filler final could parallel into the next rep, outside the joint solve's in-rep veto) and beam adequacy under heterogeneous grids are flagged for the F6 ear; the consort path is outside the byte-identity guard.

Operator must run (out of band): runtests.cmd; the two byte-identity guards (the 7 cs_* reds = known #0102 baseline; the SINFONIA golden is now LEGITIMATELY red -- consort output changed by design, regenerate only after the F6 ear gate, do NOT mistake it for a regression); the F4a degeneracy guard; the model snapshot. NEXT: F6 (operator-gated ear) -- audition the consort (the lab re-render carries GM programs, #0104), ear-tune the preference weights / lead_tenure_target / tessitura bands / walking-filler magnitudes, and judge whether the consort sings.

## 2026-06-26 (00:51) — Perf-render review hardening — reprise-label keyswitch fix + missing reject fixtures

**Review hardening** of the performance-render build (s/performance-render), from an adversarial diff review.

- HIGH (latent): keyswitch labels went stale through _expand_reprises â€” a
  keyswitch render of a REPRISING genre (e.g. minuet + sine_baroque) dropped
  keyswitches on every repeated note (label keyed by pre-reprise tick).
  `_expand_reprise_labels` now remaps labels through the SAME A004 transform as
  the events; wired into compose. Fixture: check_reprise_labels_follow_the_repeat.
  (Byte-identity unaffected: corpus uses target=None; the dynamic CC was already
  built post-reprise.)
- MED: documented the deliberate cross-voice chord-roll scope (any 3+ simultaneity
  on a chord-roll target = a chord to spread, the harpsichord idiom; consorts opt
  out via chord_roll_ms 0).
- MED: added the three missing rejecting fixtures (negative chord_roll_ms,
  cc_resolution<1, velocity-mode carrying expression_cc) â€” all validators now
  ship a fixture they must reject.
- LOW: keyswitch velocity 1 -> named _KEYSWITCH_VELOCITY.

Verification: 108 passed (all perf-render + humanisation/driver/midi regression +
CP-SAT model snapshot + the FULL engraved keyboard byte-identity guard, all 5
corpus inputs green). The only suite reds are the 11 pre-existing #0102 CS/sg
failures (red on master, untouched by this render work).

## 2026-06-26 (00:39) — Perf-render P4 — chord roll + voicing + END Bob/Chaz checkpoint (P0-P4 pass the ear)

**Phase P4 of the performance-render build â€” chord roll + voicing** (s/performance-render).

`_apply_chord_roll` (exordium_writer.py): a block chord â€” >= _BLOCK_CHORD_MIN_NOTES
(3) notes attacking at one tick â€” is spread by the target chord_roll_ms per note
(lowest-first for direction up) and the top note velocity is lifted. Fires only
for a target with chord_roll_ms>0 and only on 3+ verticals, so target=None (the
corpus) and every <=2-voice contrapuntal genre stay byte-identical. Tests:
perf_render_chord_roll (block-chord stagger 0/9/18 ticks, top lift, direction
down, 2-note vertical byte-identical, consort no-roll). All perf-render 54 pass.

FINAL PIPELINE (tools/perf_render_audition.py, seed 42): sinfonia x{sine,gm},
invention/pianoteq, chaconne/pianoteq.
- sinfonia/sine: CC1 ch0 60-95 / ch1 47-74 / ch2 39-63; bloom 77->86->78;
  KEYSWITCHES FIRE 69/19/16 (P3 end-to-end).
- invention/pianoteq + chaconne/pianoteq: no CC, block-chord spreads 0 (both are
  2-voice contrapuntal -> byte-identical; P4 dormant, as designed).

END BOB (perceptual): The wind blooms and eases as at P2, the three voices hold
three balanced loudness tiers, the dynamic rides the phrase (no wah-wah). New:
articulation now READS â€” the top line arms legato/staccato (69 changes), inner
voices crisp up on fast notes (19, 16); the line speaks legato where it sings and
detaches where it scurries. I listened for the harpsichord chord-spread; it does
not appear on these two keyboard pieces, which is right â€” both are two-voice
counterpoint, no block chords to roll, so the harpsichord plays exactly as
before. Keyboard untouched by ear. Verdict: P0-P4 pass the ear. Standing watches
(taste, operator): the bass softest CC (~39) is hushed; only the top voice draws
legato keyswitches (inner voices detach only on fast notes).

END CHAZ (architectural): keyswitches fire <- articulation_label + _build_render
_curves wire labels into VoiceCurves for the keyswitch target; the label key
int(_to_fraction(onset)*1920) equals _write_mid _to_ticks(onset), so they align.
inner voices fire only staccato <- is_melody is voice==0, so the legato rule fires
only on the top voice. 0 chord spreads <- _apply_chord_roll needs 3 simultaneous
attacks; the keyboard genres render 2 channels, so no vertical reaches 3 â€” the
same gate that guarantees contrapuntal byte-identity. keyboard unchanged <-
velocity-mode builds no curves and rolls nothing on <3 verticals; corpus passes
target=None. WAV not produced: fluidsynth absent in this env (gitignored);
per-voice audition MIDI delivered, operator renders via SINE/fluidsynth.

## 2026-06-26 (00:31) — Perf-render P3 — articulation labels + keyswitch wiring (gate unchanged, keyboard byte-identical)

**Phase P3 of the performance-render build â€” articulation labels + keyswitches** (s/performance-render).

`articulation_label` (src/humanisation/articulation.py): a priority-ordered
declarative rule list (A001) picks an abstract label â€” resolution/peak sing ->
tenuto, fast -> staccato, leap -> non_legato, melody -> legato, else non_legato
â€” agreeing with the duration gate (overlap/keyswitch consistent). The duration
gate itself is UNCHANGED, so the keyboard stays byte-identical.
`humanise_with_labels` (engine.py): returns the SAME HumanisedNote list as
humanise (proven equal in test) plus per-voice labels keyed by humanised onset
tick; humanise() now delegates. Driver: humanise_events_and_labels_from_sidecar
+ _build_render_curves wire labels into VoiceCurves ONLY for a keyswitch-mode
target (None for velocity/duration -> byte-identity). Tests:
perf_render_articulation (label precedence, humanise-equivalence, driver wiring)
â€” 39 pass with humanisation/emit/dynamics regression. End-to-end keyswitch
emission confirmed in the final P0-P4 audition.

## 2026-06-26 (00:20) — Perf-render P2 — dynamics-as-curve + Bob/Chaz checkpoint (wind alive, keyboard byte-identical)

**Phase P2 of the performance-render build â€” dynamics as a curve** (s/performance-render).

`build_dynamic_curves` (src/humanisation/curve.py): per-voice polyline through
note onsets at velocity/127 (so curve.sample(onset) recovers the velocity â€” the
byte-identity anchor), plus a within-note messa di voce on EXPOSED SUSTAINED
notes only (gated on _BLOOM_MIN_DURATION; suppressed for connected notes via
_BLOOM_CONNECT_GAP_RATIO â€” the wah-wah guard). The velocities already carry the
five dynamics models, so the polyline IS the phrase contour. Threaded through
compose() via a new `target` param (default None = byte-identical corpus);
cc-mode targets build curves from the FINAL post-reprise events. Shared
MIDI_DATA_MAX hoisted to common/constants (A007). Tests: perf_render_dynamics
(sample-at-onset identity, wah-wah guard, exposed-vs-connected bloom, CC stream)
+ rows 2-6; all perf-render 32 pass; humanisation/midi/driver + model-snapshot +
invention .note guard green.

PIPELINE (tools/perf_render_audition.py): sinfonia x{sine,gm} + invention
x{pianoteq,gm}, seed 42 C. Data:
- sinfonia/sine CC1: ch0 27 distinct 60-95, ch1 23 distinct 47-74, ch2 21
  distinct 39-63; longest top note 77->86->78 = bloom (rises then falls).
- invention/pianoteq: NO CC (velocity mode, byte-identity reference).

BOB (perceptual): The held top note now swells and eases â€” soft attack, fuller
middle, settles back (the messa di voce the wind lacked; before it just sat).
The three voices sit in three overlapping loudness tiers: top brightest, middle
singing clearly a step below, bass quietest but never silent â€” no inner voice
drops out. The loudness drifts with the PHRASE, not the note: no per-note
wah-wah (few distinct levels over many notes). The harpsichord invention is
untouched. One ear-watch (low confidence, taste not fault): the bass softest
moments are quite hushed. Verdict: the wind is alive; keyboard unchanged; P2
passes the ear.

CHAZ (architectural): swell <- _voice_breakpoints bloom + _dynamic_cc_points
densify. three tiers <- velocity carries _balance_offsets, curve onset =
velocity/127 (single source of truth, not re-derived). no wah-wah <- onset-only
contour + bloom gated to long exposed notes. keyboard unchanged <- velocity-mode
target => no curves built, _write_mid byte-identity branch (guards green). bass
floor = vmin/127 (~39); lifting it is a data/humanisation tuning knob, operator
taste, not a defect.

## 2026-06-26 (00:03) — Perf-render P1 — curve/keyswitch emitter, off by default (byte-identical)

**Phase P1 of the performance-render build** (the keystone) â€” branch s/performance-render.

Extended `_write_mid` (src/exordium/exordium_writer.py) with optional `target:
RenderTarget` + `curves: dict[int, VoiceCurves]` params (spec Â§3):
- cc-mode target + per-voice dynamic curve -> densified dynamic CC stream
  (`_dynamic_cc_points`, breakpoints not spam, consecutive de-dup, onset point
  first so it precedes the note_on) + a fixed expression-CC trim.
- keyswitch-mode target + per-voice articulation labels -> `_append_keyswitch`
  fires the mapped out-of-range note a tick before onset (vel 1); unmapped
  label = silent no-op.
- kind_order extended (cc/ks = 0, alongside note_off; note_on = 1), so with no
  target the note ordering and bytes are UNCHANGED.
BYTE-IDENTITY KEYSTONE verified: a keyboard event list with target=None and
with a velocity-mode target carrying a curve emit identical bytes.
Tests: perf_render_emit_test.py (spec Â§5 rows 2-6) 6 + midi_writer 4 = 10 pass.
Guards: model-snapshot + invention_C_42 .note guard green (composition untouched,
compose still calls _write_mid with no target).

## 2026-06-25 (23:57) — F5 tessitura pass (contrapuntal-function model)

Built F5 of the contrapuntal-function model (docs/Tier3_Design/contrapuntal_function_model.md section 3.6) on s/cfunction. OFF the live path, byte-identical; the live wiring is F4b.

Two pieces:
- Planner derivation (planner/function_schedule.py): pure derive_tessitura_targets(schedule, bands) -> {(voice, phrase): target}, a realised diatonic position (base_pos + pl, #0059) derived from the assigned function -- lead -> high in band; walking -> low; filler -> the proportionate inner gap between the outer voices' band centres (clamped to own band, so a filler overlapping the lead's register is pulled down into the gap, the #0079 resolution); follower -> the lead's target clamped to its own band. Dispatch via a per-function deriver registry (A001, mirrors the executor REALISERS). Bands come from each voice's #0079-anchored base_pos + pl range (tessitura_bands_from_anchors). Falsifiable gate: the bands MUST descend by slot (the SATB ladder, FD-2) -- a mis-ordered caller is rejected by assertion.
- Executor register-pull (episode/function_realisers.py): new optional RealiseRequest.tessitura_target (default None) + a RegisterPull on the shared _VoiceCostBase; all four cost oracles add weight*|base_pos+curr_pl-target| per transition. With no target (every F3/F4a call + the whole keyboard/unscheduled path) register_pull is None, the term is 0.0, and the contribution is BYTE-IDENTICAL (0.0 is the float additive identity). The per-step weight + the lead/walking placement fractions are module-private first-guess constants (constant-scoping ruling), ear-tuned in F6.

Tests: new tests/function_tessitura_test.py (ordering, the filler-into-gap pull, follower-near-lead, registry coverage, ladder/voice-coverage/inverted-band rejection, the band bridge); extended tests/function_realisers_test.py (pull inert without a target; with one it adds exactly the weighted distance and vanishes at the target; it tilts a filler toward a low gap target). Smokes green: function_tessitura_test, the realiser register-pull + thematic-equivalence sweep, and joint_degeneracy_test (still byte-identical). validate.py clean.

Adversarial review (Workflow, 3 lenses: byte-identity / laws / correctness + synthesis): CODE clean -- byte-identity holds by construction, determinism holds, the falsifiable gate is present and tested, constants correctly module-private. Fixed the two doc-precision findings in this commit (section 3.6 said "contour cost" -> now "independent register-pull term"; scoped the "lead above inner filler" reading to the lead-at-top layout since the filler target is slot-geometric under FD-4). Dropped one finding (L019 non-ASCII -- a pre-existing dead-letter convention the file has carried since F1, not an F5 regression).

Bob -> Chaz: F5 is off-live and byte-identical, so Bob has nothing new to hear (no fabricated perceptual assessment). Chaz: the ownership split holds -- tessitura is a planner-derived target threaded as an inert-by-default executor term; the consort output does not change until F4b turns it on.

Operator must run (out of band, per "never run the suite"): runtests.cmd; the two byte-identity guards (pytest tests/byte_identity_guard_test.py tests/cs_byte_identity_guard_test.py -q; the 7 cs_* reds are the known #0102 baseline); the F4a degeneracy guard (pytest tests/joint_degeneracy_test.py -q); and the model snapshot (SERENDA_MODEL_SNAPSHOT=1 pytest tests/cs_solver_model_snapshot_test.py -q).

NEXT: F4b (executor structural + live wiring) -- the output-changing phase: switch the joint solve's merged-onset source to contribution.grid (heterogeneous grids, FD-10), turn on the computed walking/filler grids, thread lead_material (FD-5), and the F2 live wiring (FormalPlan FunctionSchedule field + phrase-grid sourcing + SEED_FORM_FUNCTION_SALT). Then F6 (operator-gated ear).

## 2026-06-25 (23:56) — Perf-render P0 — target descriptor layer

**Phase P0 of the performance-render build** (branch s/performance-render).

Landed the target descriptor layer, wired to nothing yet (pure new code):
- `src/humanisation/curve.py` â€” `ControlCurve` (breakpoint, piecewise-linear,
  [0,1] intensity; single-breakpoint = the keyboard constant) + `Breakpoint`,
  `constant_curve`. Falsifiable: rejects empty/non-monotonic/out-of-range.
- `src/humanisation/target.py` â€” `RenderTarget` (validation in `__post_init__`,
  L017), `VoiceCurves`, `build_target`, `load_target`. dynamic.mode encodes the
  plucked/sustained split.
- `data/humanisation/targets/{pianoteq_harpsichord,sine_baroque,gm_soundfont}.yaml`.
- Tests: curve_test.py + target_test.py (spec Â§5 row 1 rejections + the three
  shipped descriptors accepted). 21 passed.
## 2026-06-25 (23:26) — F4a: solve_episode_joint re-sourced from realiser contributions (byte-identical)

F4 split into F4a (refactor, byte-identical) and F4b (behaviour, output-changing),
mirroring the F3 split. F4a landed on branch s/cfunction.

**What.** solve_episode_joint now consumes a function-realiser VoiceContribution
per co-equal voice for that voice's attack DOMAIN (legal pls + soft-knot anchor)
and per-transition MELODIC COST, instead of open-coding grids/legals/contours and
calling _voice_melodic_cost inline. The merged event-timeline DP, the hard vetoes
(anti-stasis/suspension, spacing ceiling, parallel-perfect HC3/HC6, pre-cadential
dissonance), the pairwise vertical terms (motion, direct-perfect, spacing,
crossing, dissonance), the soft-knot pull, the per-column memo, the beam prune and
the termination are UNCHANGED -- the ownership split (design section 2): the
realiser owns horizontal identity, the joint solve owns cross-voice vertical
validity.

**Degeneracy (byte-identical).** With no schedule (functions=None, the default)
every contender realises as `lead` -- the unrestricted ThematicCost that delegates
to _voice_melodic_cost -- so the output is byte-identical. A new
`functions: list[str] | None` param is the F4b seam. The function_realisers <->
solver_pair import cycle is broken with a local import inside solve_episode_joint
(the realiser delegates the thematic cost back to _voice_melodic_cost here).

**Guard.** tests/joint_degeneracy_test.py pins the PRE-REWORK output (pitch_levels
per voice + total_cost) on four fixtures -- k=2 and k=3, chord tones, leading
tones, figure targets, soft-knot windows, register offsets -- captured from the
pre-F4a solve. The reworked solve reproduces them exactly. Falsifiable: any cost
term or wiring drift moves a golden. This is the design's mandated degeneracy
guard (section 3.5).

**Verification.** Adversarial 3-lens review (byte-identity / laws / correctness-
F4b): byte-identity CLEAN (DP/vetoes/pairwise/memo/beam/termination unchanged;
ThematicCost delegates with identical args; legals-from-domain preserve order;
finals consistent; lazy import breaks the cycle). Laws clean after ASCII-fixing one
en-dash and a stale `cands` type annotation (list->tuple from the domain). The
correctness lens flagged THREE latent F4b issues -- all documented as F4b tasks,
none an F4a bug. Existing joint_solver_test (coverage / parallel-free / forced-
parallel rejection) still green; F3 realiser tests still green; validate.py OK
(99 findings). Direct smokes only (no pytest suite run).

**Bob -> Chaz.** F4a changes no audible output (byte-identical), so nothing new to
audition. Chaz: the joint solve now consumes the F3 realiser contract (the
realisers are finally load-bearing) but every voice still pays the historic
per-voice melodic cost, because no schedule and no computed grids are active yet.

TESTS NEED RUNNING: runtests.cmd + both byte-identity guards (engraved-.note;
SERENDA_MODEL_SNAPSHOT=1 ... cs_solver_model_snapshot_test.py) + the new
joint_degeneracy_test.py -> expect GREEN / byte-identical. The 7 cs_* reds are the
known #0102 baseline.

NEXT (F4b / F5, per the design dependency graph F5 precedes F4b turn-on):
(1) read merged onsets from contribution.grid (not the per-voice rhythm_grid) so
the computed heterogeneous grids (FD-10) take effect rather than being silently
dropped; (2) thread lead_material to follower realisers (FD-5; today they assert-
fail loudly without it); (3) the F2 live wiring (FormalPlan FunctionSchedule field,
phrase-grid sourcing, seed via SEED_FORM_FUNCTION_SALT); (4) re-run the tractability
spike. Consort output changes only at F4b -- needs the operator's slow guard + ear.
F5 (per-(voice,phrase) tessitura from the function table, section 3.6) feeds the
realisers and should precede the F4b turn-on.

## 2026-06-25 (22:25) — F3: contrapuntal-function realiser family (executor contract, byte-identical)

The EXECUTOR contract of the contrapuntal-function model is built on branch
s/cfunction (docs/Tier3_Design/contrapuntal_function_model.md section 3.4).
Additive and OFF the live render path -> byte-identical by construction.

**What.** New src/episode/function_realisers.py: VoiceContribution / DomainCell,
the RealiseRequest + realise() contract, the {function: realiser} registry
(A001/A003 dispatch, no if-chain over names), and _make_{lead,follower,walking,
filler}. constants.py gains WALKING_FUNCTION / FILLER_FUNCTION (FOUNDATION_
FUNCTIONS de-magic'd to reference them); functions.yaml gains walking/filler
`cost` profiles (A003).

**lead / follower.** ThematicCost DELEGATES to solver_pair._voice_melodic_cost
(A007 -- not re-derived) and calls it exactly as solve_episode_joint does today:
figure target honoured, anti-planing pull omitted, deg/pv_deg/pp_deg and the
per-position arrays indexed identically, finals mirrored. Proven term-for-term
over a swept input space (3456 points each) by tests/function_realisers_test.py.
lead and follower coincide in F3 except the follower's FD-5 lead_material
contract; they diverge in grid/tessitura at F4/F5 (FD-9: they unify at the
contributor altitude).

**walking / filler.** Dedicated cost SHAPES (section 3.4) from the YAML profile:
walking rewards a chord tone on every attack + directed stepwise motion; filler
minimises motion + completes the chord. Grids stay HOMOGENEOUS (shared grid);
the computed even-subdivision / sustained grids (FD-10) are F4. Magnitudes are
first-guess, ear-tuned in F6.

**Staging (Design P, matching F1/F2).** F3 builds and unit-tests the family but
does NOT rewire the live solve_episode_joint / solve_episode_pair / _find_path
bodies -- that wiring is F4, under the degeneracy guard, so all live-path surgery
is confined to one phase. Change set is only constants.py (+4/-1) + functions.yaml
(additive) + two new files; no engraving-layer file changed, so both byte-identity
guards are trivially unchanged.

**Tests (falsifiable).** Equivalence sweep (contour + figure forks) with a
harness-is-live check that feeds the sweep a wrong oracle and asserts it is
rejected; walking-prefers-chord-tones + static-penalty; filler-minimises-motion +
completes-chord; loader rejection fixtures (zero / negative / missing weight ->
raise); FD-5 lead_material contract (missing -> raise, present -> ok); registry
covers FUNCTIONS; unknown function rejected; determinism (A005).

**Verification.** Adversarial 4-lens review (byte-identity / laws / falsifiability
/ contract-F4-fit): clean after fixing one vacuous harness-is-live test (it now
genuinely rejects an off-by-one oracle). validate.py OK (99 findings). New module
+ test ASCII-clean (L019). Direct smoke green (follower/lead == _voice_melodic_cost
across 3456 pts each; walking/filler behaviour; all rejection fixtures).

**Bob -> Chaz.** F3 changes no audible output (byte-identical, off the live path),
so there is nothing new to audition; Bob hears the unchanged corpus. Chaz: the
realiser family is wired only into its own unit tests, not the render; the joint
solve still pays _voice_melodic_cost directly. The realisers are auditioned in F6
once F4 wires the schedule -> realiser -> merged-timeline solve.

TESTS NEED RUNNING: runtests.cmd + both byte-identity guards (python -m pytest
tests/byte_identity_guard_test.py; SERENDA_MODEL_SNAPSHOT=1 python -m pytest
tests/cs_solver_model_snapshot_test.py) -> expect GREEN / byte-identical. The 7
cs_* reds are the known #0102 baseline, not a regression.

NEXT: F4 (executor, structural) -- rework solve_episode_joint to a merged-timeline
walk consuming K VoiceContributions (heterogeneous grids, FD-10) with a degeneracy
guard proving the homogeneous path bit-identical, PLUS the deferred F2 live wiring
(FormalPlan FunctionSchedule field, seed via SEED_FORM_FUNCTION_SALT).

## 2026-06-25 (20:52) — F1+F2: FunctionSchedule object + preference brain (planner side complete)

The PLANNER side of the contrapuntal-function model is complete on branch
s/cfunction (docs/Tier3_Design/contrapuntal_function_model.md). All additive
and off the live render path -> byte-identical by construction.

**F1 (commit 3a679d8) â€” the object.** FunctionSchedule (table[phrase][voice]
-> function) with universal invariants in __post_init__ (rectangular, known
functions, exactly one lead). FUNCTIONS vocabulary + data/texture/functions.yaml
(A003). default_function_schedule (lead+followers = today's assignment) +
validate_function_schedule (foundation present [consort-scoped] + no global
re-deal [FD-7 staggered handoff]). Reconciliation ruling: LeadSchedule
(entry-grid) and FunctionSchedule (phrase-grid) are bridged via lead_order(),
not merged; LeadSchedule untouched -> byte-identical.

**F2 (commit cf8226e) â€” the brain.** data/texture/function_preferences.yaml
(weighted rules + thresholds, A003). function_preferences.py: load + validate,
extract_phrase_signals (motion rate / harmony-static / tension band off the
plan) + entries_begin_map, and plan_function_schedule â€” a constrained Viterbi
over legal per-phrase states, transitions hard-filtered by the Â§3.2 staggered
rule, seed tiebreak (A005, salt 541). Verified by a direct smoke run: moving
harmony walks the bass, static fills it, an entry pulls the lead, a camping
lead hands off, foundation always held, deterministic per seed.

Scoping: F2 delivers the brain as pure unit-tested planner functions; the live
consort wiring (phrase-grid sourcing + the FormalPlan field) rides with F4
where the schedule is realised and the integrated result is guard-verified.

NEXT: F3 (executor) â€” the byte-identity-critical refactor of the episode
solver (_find_path -> _make_lead, _voice_melodic_cost -> _make_follower) plus
_make_walking/_make_filler. This is the high-risk structural stretch; the
byte-identity guards should be run on F0-F2 first.

TESTS NEED RUNNING: runtests.cmd + both byte-identity guards (engraved-.note +
CP-SAT snapshot) â€” F0-F2 expect GREEN/byte-identical (no engraved-layer change).

## 2026-06-25 (20:24) — F0 prerequisites: voice_crossing topology scoping + consort re-render timbre (#0103, #0104)

Landed the two hard prerequisites (F0) for the contrapuntal-function model
(docs/Tier3_Design/contrapuntal_function_model.md), on branch s/cfunction
(external worktree). Both touch checker-severity / lab-render only â€” no
engraved-layer change, so both byte-identity guards are expected unchanged.

**F0.a â€” #0103 (commit da4fd46).** The voice-crossing check fired the
keyboard hand-identity rule (#0015) on every piece, flooding consort traces
with bogus warnings. Added Scoring.voice_bodies() as the single body-id
convention (hoisted the duplicated `body or name` out of voice_compass /
voice_planning_band via a shared _voices_by_body, A007); threaded voice_bodies
into check_piece -> _check_voice_crossing, which now visits shared-body pairs
only via _shared_body_pair_selector. voice_bodies=None (partial fixtures,
entry/CS pre-grid gates) keeps the historic all-pairs keyboard behaviour.
Driver passes scoring.voice_bodies(). Spec updated. Two falsifiable fixtures:
identical geometry, shared body still flagged, distinct bodies silent.

**F0.b â€” #0104 (commit 438564b).** The lab intensity-slider re-render
(rehumanise_wav) dropped the consort GM programs -> recorder consort played
back as harpsichord. build_humanise_sidecar now persists a "programs" field;
compose() computes the per-voice program map once and carries it into both the
base .mid and the sidecar (A007); programs_from_sidecar reads it back (coerces
str keys, None for old runs); rehumanise_wav threads it to _write_mid.
Humanisation guide updated. Three falsifiable fixtures compose the exact
reader->writer pair.

validate.py OK (99 findings). TESTS NEED RUNNING: runtests.cmd + both
byte-identity guards (python -m pytest tests/byte_identity_guard_test.py -q;
SERENDA_MODEL_SNAPSHOT=1 python -m pytest -k snapshot) â€” F0 expects both
GREEN/byte-identical (no engraved-layer change).

Next: F1 (FunctionSchedule object, inert) is unblocked.
## 2026-06-25 (23:43) — Sinfonia retargeted to flute/clarinet/bassoon wind trio

Retargeted the three-voice sinfonia forces from the alto/tenor/bass recorder
consort to a stepped flute/clarinet/bassoon wind trio, for the SINE / Berlin
Free Orchestra render path (recorders absent from the baroque libraries; a
same-register set such as flute/oboe/bassoon collides â€” three imitative voices
need stepped registers, TV-3 amended 2026-06-25).

- sinfonia.genre.yaml: forces [flute_concert, clarinet, bassoon]
- clarinet.yaml: new (middle voice, gm_program 71)
- flute_concert.yaml: compass [62,83] -> [60,91] (the B5 ceiling was
  unrealistically low and clipped the subject top, producing spurious range
  faults); gm_program 73
- bassoon.yaml: gm_program 70 (truthful audition)
- brief_resolver_test assertion -> winds; stale consort comment fixed;
  three_voice_texture.md TV-3 amendment

Pipeline: seeds 13/256 compose clean; seed 42 has 2 parallel octaves
(clarinet/bassoon overlap). Auditioned through SINE/BFO per-voice in Reaper.
PENDING (operator runs tests): sinfonia byte-identity goldens need regen
(SERENDA_REGEN_GOLDENS=1) since the composition changed, and the full suite
needs re-running. The flute compass change may touch any test asserting
[62,83].

## 2026-06-25 (19:03) — Queue drain Wave 4 — #0099 closed; #0098 deferred

ï»¿Parallel queue-drain, Wave 4 (final). Master had advanced under the drain to
1575083 (operator's contrapuntal-function doc + findings #0103/#0104 + the
updated worktree-prune SOP); #99 was rebased onto it cleanly and ff'd.

- #0099 (s/figtrade-density) CLOSED implemented. Bob ruled the figure-trade
  mid-span fast/slow contrast THIN, so it was the tuning case. The bass-led
  slow line was an arithmetic complement of the figure (total - figure +
  tension), so the harmony's mid-span tension peak floored it against the
  figure. Now it is arc-sized from the figure's own normalised intensity,
  capped below the figure. Bars 14-22 (seed 3331): slow now 6/4/4/4/3/3/4/5/4
  against figure 8/9/9/9/9/10/10/10/10 ? stays >=2 below every bar, breathes at
  ~0.4-0.5 mid-span (was 9/9 / 8/9 mud). 0 hard faults, no chatter/cross. A
  latent parallel-perfect sustain-leak in the walk guard was fixed at source in
  passing. Corpus byte-identical (figure-trading is opt-in/off).

- #0098 DEFERRED (stays open). The compass-fit re-span attempt regressed the
  canonical sinfonia_C_42 (0 -> 4 parallel_perfect, by reshaping the in-compass
  seed-42 subject) AND is slow (narrow recorder compass -> heavy generation
  retry, minute-scale composes). Held; WIP on s/subject-span-fit (behind master,
  unverified). A future pass should redo it least-intervention. Note added to
  the finding.

DRAIN TOTAL this session: closed #0096 #0097 #0100 #0095 #0065 #0080 #0101
#0081 #0063 #0099 (10); deferred #0098; filed #0102 (the prior #0092 drain left
11 two-voice CS tests red on master ? stale invertibility invariants +
un-regenerated cs_byte_identity goldens, needs an invertibility judgment).
Fixed a self-inflicted Wave-1 lab regression (anti_planing_pull MANUAL gap).
Full runtests.cmd still owed; expected red = the #0102 eleven (drain work is
otherwise green on targeted tests).

## 2026-06-25 (18:41) — Contrapuntal-function model design + findings #0103/#0104

Filed docs/Tier3_Design/contrapuntal_function_model.md â€” the function/role
layer of the Texture axis (the cure for the "correct but lifeless" consort).
Per-voice contrapuntal functions {lead, follower, walking, filler}, assigned
per phrase by a planner-side FunctionSchedule (generalises LeadSchedule),
realised by a registry of contributor-altitude `_make_*` realisers feeding a
merged-timeline joint solve. Decisions FD-1..FD-13 with rationale, high-level +
detailed design, and an F0..F6 implementation plan executable from cold.
Extends voice_instrument_model.md Â§2 (Texture).

Filed two defects found in the run-0038 investigation (operator: consort
sounded wrong in the lab):
- #0103 voice_crossing check is topology-blind â€” fires the keyboard
  "hand identity lost, #0015" rule on a consort, where register crossing is
  idiomatic. Hard prerequisite for the function build (handoff creates
  crossing). Warning-tier, so no gate/score impact today.
- #0104 lab rehumanise_wav drops the consort's GM programs â€” the
  intensity-slider mids render as harpsichord (prog 6) instead of recorder
  (prog 74); base .mid is correct. Audition unblocker.

Design + work-tracking only; no code change, so no pipeline/Bob-Chaz run.

## 2026-06-25 (18:13) — Queue drain Wave 3 — #0081 closed, #0063 wontfix, #0099 tuning, #0098 refining

ï»¿Parallel queue-drain, Wave 3 ? the Bob-ruling findings (operator delegated the
listening call to Bob this session).

- #0081 (high) CLOSED implemented. Both halves are on master (dropout =
  solve_episode_joint joint DP; floor = #0079) and #0100 cleared the residual
  cadence fourths. Bob audit of sinfonia_C_42: interior voice sounds in every
  bar 17-22 (3/3/7/4/6/6, was all-zero), bass sits under at midi 65-76 (was
  inverted at 71-79), 0 errors. Recorder-family "bass" floor is the chosen
  Forces, not a hole.
- #0063 (low) CLOSED wontfix. The named M0 clumsy tritone (full/seed42 bar 16
  C5->F#5) no longer reproduces ? current line is contained/stepwise. The cheap
  per-figure filter was already reverted as churn; the general realised-tritone
  class is the deferred Andante vocabulary horizon (CD-3), not a per-figure veto.
- #0099 (low) IN PROGRESS ? Bob ruled the mid-span fast/slow contrast THIN (the
  bass-led slow line touches 8-9 attacks against the figure's 8-9 mid-span,
  collapsing the trade's whole point; reproduces the finding's table exactly), so
  it is the tuning case not wontfix. Tuning launched on its own worker.
- #0098 (low) refinement in flight (held from Wave 2 for the seed-42 regression).

## 2026-06-25 (18:04) — Queue drain Wave 2 — #0080 + #0101 integrated; #0098 held; #0102 filed

ï»¿Parallel queue-drain, Wave 2. Bob-quality gate (not byte-identity). Three
workers ran off master on external worktrees; two integrated, one held.

INTEGRATED:
- #0080 (s/chordal-texture): the Phase-3c chordal homophony generator. A
  registry-dispatched `chordal` composition_model subclassing FigurationModel,
  a new chorale genre + brief. The continuo bass is frozen PRIOR context
  (OD-1); the upper voices are voice-led as a unit through the frozen-fold
  solve_episode_voice (the approach-A core), so all parallel/spacing/dissonance
  vetoes fire at source (D004/D010). 3b rhythm: bass holds the downbeat, chords
  answer just after, so no offset is shared by all voices. chorale_C_42: 0
  coincident_attack, 0 parallel_perfect, 0 spacing, veto clean. Falsifiable: a
  block-chord stamp must FAIL the parallel check. Existing corpus byte-identical.
- #0101 (s/archetype-knob): the lab Family knob now STEERS the subject for
  imitative genres (was provenance-only). On an explicit archetype pin, the
  kopfmotiv positional channel is biased per family ? scalar/triadic/compound by
  diatonic-profile classification, chromatic by activating the dormant
  head-gesture path, sequence by a NEW transposed-cell head constructor. The lab
  greys the control for figuration/periodic/variation. Determinism: fires ONLY on
  a pin, so the unpinned corpus is byte-identical (guard unchanged). Five pinned
  families now engrave five DISTINCT heads.

HELD (regression ? sent back to refine):
- #0098 (s/subject-span-fit): the compass-fit re-span fixes range faults on
  seeds 7/256 (8->0 each) BUT regresses the canonical sinfonia_C_42 from 0
  errors to 4 parallel_perfect ? its tighter line-span SOFT target reshapes even
  in-compass subjects (seed 42 fit already), squeezing the consort voices into
  parallels. Fails the same-or-better gate on the audition piece. Refinement:
  least-intervention ? leave in-compass subjects byte-identical, re-span only the
  genuinely-too-wide seeds, and do not manufacture parallels. Branch retained.

INTEGRATOR FIXES / DEBT FOUND:
- Fixed a Wave-1 regression: #0095's anti_planing_pull leaf had no MANUAL.md
  paragraph, so build_manifest threw and 9 lab_core tests failed on master.
  Documented the knob; lab_core green (24/24).
- Filed #0102: the earlier #0092 CS-suspension restore left 11 two-voice CS
  tests red on master (stale consonance/invertibility invariants +
  un-regenerated cs_byte_identity goldens). Pre-existing; not silently
  regenerated ? it needs an invertibility-invariant judgment (possibly ear).

Verification: all three workers' falsifiable tests pass on the merged tree
(#0080/#0101 + lab fix, 57 + 24); byte_identity goldens byte-identical to
master (no corpus change); sinfonia_C_42 0 errors; validate.py OK (97 findings).
Full runtests.cmd still owed before final, per standing preference.

## 2026-06-25 (16:38) — Queue drain Wave 1 — #0096/#0097/#0100/#0095/#0065 integrated

ï»¿Parallel queue-drain, Wave 1 of N. Operator ruling this session: the
acceptance gate is **Bob "same or better quality"**, not byte-identity
(byte-identity stays only as an informational tripwire); Bob makes the
listening calls. Four findings drained on four parallel external worktrees
off master, then integrated here.

- #0096 + #0097 (s/dead-bonus-constants): removed the dead OBLIQUE_MOTION_BONUS
  and SUSPENSION_CHAIN/INDIVIDUAL_BONUS constants + their sg_tunables entries;
  collapsed suspension docs to the single live cs_weights.yaml source (40/60);
  fixed rules.md, Tier4 spec, lab manifest+MANUAL drift. Output byte-identical.
- #0100 (s/r015-consort-fourths): the three unprepared strong-beat fourths in
  the sinfonia upper pair were decided by the consort cadence interior voice
  (render_middle.layer_interior_voice -> solver_path._find_path), not the CS
  solve. Added a cadence-zone hard veto of unprepared strong-beat dissonance
  vs a frozen neighbour + a consonant endpoint-knot pin. Sinfonia R015 errors
  3->0 (seeds 42/7/13), cadence 4-3 lean preserved.
- #0095 (s/contour-lock-independence): the follower shared the leader's attack
  grid AND contour direction below the knot layer. Added a figuration
  anti-planing channel + a dedicated solver pull + widened knot re-derivation,
  all gated on a co-aligned planing gap (D010 prevent) with a falsifiable
  planing detector. Seed-3331 hard fault 1->0; bar-12 organum broken.
- #0065 (s/affect-tempo-term): tempo_term:str|None on the affect (None
  first-class = unmarked, the honest invention default); term*metre*density
  -> bpm as a pure planner leaf (planner/tempo.py); engraved_tempo_marking
  builder. No musicxml writer exists yet (Tier4-spec only), so term display is
  delivered as the tested pure function, LilyPond explicitly out of scope.
  .note unchanged (tempo is MIDI/trace metadata), goldens untouched by it.

Integration: solver_path.py conflict (both episode branches added a kwarg)
resolved by keeping both (cadence_strong_consonance + anti_planing_targets,
orthogonal). Goldens regenerated from the COMBINED tree -- sinfonia_C_42 and
invention_C_42 moved; minuet/chaconne/prelude byte-identical. Combined
sinfonia_C_42: 3 errors -> 0, warnings 15 -> 14. All four branches'
falsifiable tests (30) pass on the merged tree; validate.py OK.

Full pytest suite (runtests.cmd) still needs an operator run before this is
final; flagged not run per standing preference.

## 2026-06-25 (14:54) — wt.cmd external-worktree helper

Built `wt.cmd` (`workflow/tools/wt.py` + `wt_test.py`): creates the
per-session EXTERNAL worktree the git model mandates -- branch `s/<topic>`
off `master`, checked out at the repo's sibling `serenda-wt/<topic>`.
Refuses a non-slug topic and a branch/path collision before touching git
(6 falsifiable unit tests green; collision guard smoke-tested live).
Discoverability pointers added to CLAUDE.md GIT and workflow/README.

Filed on branch `s/wt-helper`. Integration to `master` deferred: `master`
is currently checked out in the main worktree (contra CLAUDE.md "never
check it out"), so an ff would dirty the operator's tree. Once the main
checkout is moved to `maurice`, `git update-ref refs/heads/master
s/wt-helper` is the clean cheap ff.

## 2026-06-25 (14:22) — Parallel-session git model: master sole line, external worktrees, maurice decoupled

Reworked CLAUDE.md's GIT + Work Tracking conventions for safe parallel sessions (documentation only, no code change).

- master is the single shared integration line â€” never checked out, so advancing it is a race-free ref move; sessions ff/merge their branch into master only and retry on a race.
- Sessions work on s/<topic> branches in EXTERNAL worktrees under serenda-wt/ (a sibling of the repo, NEVER nested in serenda/). A nested worktree silently falls through to maurice's checkout if its .git gitfile breaks or a tool resolves a path against the repo root â€” the two data-leak incidents of the 2026-06-25 drain. External worktrees error out instead.
- maurice is decoupled: the operator's personal working branch, pulled from master (merge --ff-only master) at will, never synced by a session. Drops the old "ff master and maurice together" lockstep that raced the operator's live commits.
- Flat branch names (no X and X/y directory/file ref collisions). Slow checks (byte-identity guard ~13 min) run on-branch, then an atomic ff. Finding-id collisions across parallel branches are expected and renumbered by the integrator at merge.
- completed.md stays single-file (cleanup.py-managed); parallel head-conflicts resolve by keeping both blocks.

## 2026-06-25 (14:14) — File #0101 -- lab Family (archetype) knob is provenance-only

Diagnosed (operator-reported) that the lab "Family" dropdown changes no notes
for any genre. The control (index.html:135/304) sets brief["archetype"] -- the
SUBJECT melodic family -- but a whole-tree search for `.archetype` shows the
chosen value reaches only exordium_writer.py:758 (provenance YAML) and
subject_stats.py:178 (print). It never enters subject generation: search_kopfmotiv
scores diatonic interval tuples with no archetype term and `rng.shuffle`
(kopfmotiv.py:259) erases score bias from selection; the archetype-tagged
head-gesture vocabulary is admitted only when GESTURE_POOL_BIAS != 0 (the
wire-but-zeroed v8 default) and even then is never matched to brief.archetype.
For figuration/periodic/variation the model also hardcodes archetype_bias=
["scalar"].

Filed #0101 (medium, open) with the operator-chosen approach: (1) make an
explicit archetype pin steer kopfmotiv SELECTION via the positional channel
(byte-safe -- corpus does not pin, so guards stay green; pinned outputs are
ear-gated), and (2) grey the Family control for genres whose model ignores it.
Recorded the build's real gaps: the diatonic enumerator cannot express
chromatic, and sequence has no head-gesture entry and needs a new constructor --
so option 1 is an ear-gated generative build, not a wiring change. Engine work
queued, not done in this commit.

## 2026-06-25 (14:00) — Prelude figure-trading (#0072) + filed sinfonia dissonance (#0100)

#0072 prelude figure-trading integrated (default OFF, byte-identical across all genres; trading behind the figure_trading knob, ear-gated). Figure trades soprano<->bass across spans (BWV 856), parallel guards generalised to whichever voice leads, no crossing. Follow-up #0099 (mid-span density) filed, blocked on the #0072 ear verdict. Also filed #0100 (medium): 3 unprepared strong-beat fourths (R015 errors) #0092's CS-suspension work left in the 3-voice sinfonia (its gate audited only the 2-voice invention); #0079 took the sinfonia 60->3, these 3 are the residue.

## 2026-06-25 (13:41) — fix(tracer): .trace writes UTF-8, not ASCII

Symptom: lab run-0025 `compose()` aborted at its final step with
`UnicodeEncodeError: 'â€”' ... ordinal not in range(128)`. The `.note`
and `.mid` had already written successfully (driver.py:740 logged them);
only `tracer.write()` crashed.

Cause: `PipelineTracer.write` wrote the `.trace` with `encoding="ascii"`.
The trace aggregates free-form decision/fault messages from ~30
planner/renderer call sites (D003), many of which legitimately contain
em-dashes; a single non-ASCII character aborted the entire compose run.

Fix: `encoding="ascii"` -> `"utf-8"` in `src/tracer.py`. Canonical, not a
strip-the-char workaround: the `.trace` is human-readable diagnostic text,
and forbidding non-ASCII across every message site is whack-a-mole. The
byte-reproducibility guard (A005) lives on the `.note` score (CSV/numeric,
ASCII-safe by construction) â€” verified the other `encoding="ascii"`
read/write sites (`.note` parse in lab_core, templates, YAML) are
unaffected and left ASCII.

Test: `tests/tracer_test.py::check_write_accepts_non_ascii_message` writes
an em-dash decision line and asserts a UTF-8 round-trip. Falsifiable: under
the old `encoding="ascii"` it raised `UnicodeEncodeError`, the run-0025
repro.

No musical output changed (the engraved `.note`/`.mid` were already
correct), so no Bob/Chaz checkpoint applies.

## 2026-06-25 (13:35) — consort register floor reconciled onto #0092 (#0079)

Reconciled the already-built #0079 (consort register/octave selection made
compass-aware) onto the current mainline tip 373ac68, which already carries the
merged #0092 CS-suspension restore. #0079 was built on the pre-#0092 tip
af6e125; its source is disjoint from #0092's CS code and the joint-solver
memoize, so the 9 source files + test + 2 docs + finding applied clean by
checkout from drain-0079-consort-floor. The sinfonia goldens, however, are
changed by BOTH findings, so they were regenerated from the COMBINED code.

What landed:
- Source (consort register-selection only): Scoring.voice_planning_band()
  (per-body planning band â€” a keyboard's two hands share one body and keep the
  historic piece-wide union, byte-identical; a consort voice gets its own
  instrument's band); _pick_voice_octave / _anchor_octave_in_band least-breach
  octave choice; best_octave_shift_into_compass emit-time lift; the entry/
  episode/cadence renderers and entry_planner reach the instrument through the
  one planning-band method.
- Goldens regenerated from combined code (SERENDA_REGEN_GOLDENS=1, both
  byte_identity and cs_byte_identity guards). ONLY the 4 sinfonia goldens
  changed vs base (sinfonia_C_42, sinfonia_C_7, sinfonia_Em_42, sinfonia_G_7);
  invention/minuet/chaconne/prelude/fugue_2/full stayed byte-identical, proving
  #0079 touches only the consort and composes cleanly with #0092.
- Renumber: #0079's residual was filed 0097, but 0097 is taken on mainline
  (dead-suspension-bonus, from #0092). Re-filed as 0098 (open), id and the two
  cross-references in 0079's Resolution updated to #0098. No 0097 subject-span
  file exists.

Gate (briefs/sinfonia_probe.yaml, combined code), #0074 range faults:
  seed 42 -> 0  (pre-#0092 drain saw 2; #0092 reshuffled the C42 subject to one
                 that fits â€” strictly fewer, not more)
  seed 7  -> 8  (#0098 residual: #0092 changed seed 7's subject to a 29-semitone
                 line vs the 24-semitone alto compass; no octave shift can seat
                 a line wider than the instrument â€” #0079's choice is provably
                 least-breach; generator-side, owned by #0098)
  seed 13 -> 0  (narrow subject fits)
Bob: combined seed 42 sits each consort voice exactly on its instrument floor
(alto 65..88, tenor 60..83, bass 53..76 â€” three distinct registers, no
collapse, 0 range faults: the #0079 win) while the final PAC reifies a
suspension-4-3 and the inner/CS voices lean on strong beats (the #0092 win);
the two reconcile cleanly, no new clash. Seed 7's breaches are the wide-subject
residual, not a register collapse (voices still distinct).

Gates: byte_identity + cs_byte_identity guards 17 passed / 2 skipped (regen
funcs); tests/consort_register_floor_test.py 6 passed (falsifiable);
validate.py OK 93 findings (0079 implemented, 0098 open, no dup ids).
Branch drain-0079-reconciled; NOT merged. Gate renders in
output/gate/0079-consort-floor/.

## 2026-06-25 (13:01) — CS suspension + strong-beat-dissonance restored (#0092)

Restored the countersubject suspension reification + strong-beat-dissonance price so they fire in production (Bob-accepted). The reification was gated on len(fixed_voices)==1 but every live CS solve passes two fixed voices, so it was dead through compose(); generalised to suspend against the subject, lifted strong_beat_dissonance_penalty 0â†’25, added a selection-time bonus so the prepared suspension survives cross-rhythm selection. Invention/fugue/full/sinfonia CS goldens regenerated (deliberate); minuet/chaconne/prelude byte-identical. New model-snapshot case cs_two_voice_suspension; always-on #0094 gate green. Falsifiable fixture asserts the suspension appears in the engraved CS and vanishes when zeroed. Cascade: filed #0097.

## 2026-06-25 (12:42) — Lab: args.json logs the knob overrides (reproducible failed runs)

run-NNNN/args.json is the ONLY artifact a FAILED compose leaves on disk
(a failed run writes no run.json), but it omitted the knob `overrides`
-- so a run that died inside the pipeline could not be reproduced from
disk. This bit a real diagnosis: a failed invention/Freude run gave no
record of the notes_per_bar override that caused it.

Fix: extracted lab_core.compose_args() -- the complete, reproducible
record of a compose's inputs (brief, tempo_bpm, total_bars, AND
overrides) -- and run_compose now writes that to args.json. The
successful-run record (run.json) already carried overrides; this brings
args.json to parity so failed and successful runs are equally
reproducible. The audition path's _audition_args.json is left as-is: it
lives inside the shadow dir and is deleted with it (transient, not a
provenance artifact).

Falsifiable tests in tools/lab/lab_core_test.py: every setting present
(fails if overrides is dropped), and JSON round-trip preserves overrides
+ a None bar count. No musical output changed -> Bob/Chaz N/A.

## 2026-06-25 (12:27) — Lab: job polling no longer loses results (Unknown job)

Fixed the lab's `AssertionError: Unknown job: jN`. `serve._api_job`
DELETED a compose job the first time it was read as terminal
(done/error). When a poll's HTTP response was dropped -- which this
stdlib server is known to do (see the pythonw/stderr "Failed to fetch"
comments) -- the result was gone forever, and `pollJob`'s retries each
hit the deleted job and surfaced "Unknown job" instead of the real
compose outcome. So a perfectly valid brief (e.g. invention / freude,
notes_per_bar [6,9], both within the manifest slider ranges) could fail
in the UI even though the compose itself succeeded or carried a real
error.

Fix: polling is now idempotent. Terminal jobs are RETAINED after a read,
so a retried poll recovers the result. Memory is bounded by
_evict_terminal_jobs() at submit time (oldest-first, running jobs never
evicted, cap _JOB_RETENTION=32). All _jobs mutations now hold
_jobs_guard (insert+evict, and the worker's terminal write).

Falsifiable tests in tools/lab/serve_test.py: idempotent terminal read
(fails under the old pop-on-read), unknown-id still rejected, eviction
drops oldest / keeps running + newest, no-op under cap. No musical
output changed -> Bob/Chaz checkpoint N/A. Full src/ suite not run (this
is lab plumbing) -- run runtests.cmd to confirm.

## 2026-06-25 (12:25) — perf(episode): joint K-voice solver melodic-cost memo (sinfonia render_episode 6.9->5.4s)

Follow-up to the subject-search parallelization: the SINFONIA path was untouched
by it (the sinfonia's cost is 3-voice-specific). Composing a sinfonia is ~15-18s
per seed (the lab's 60s is a multi-seed sweep -- it composes seeds serially --
and/or a harder seed; audio render is fast, 0.9s).

Sinfonia per-seed breakdown: generate_pair ~7.3s (subject + CS1 + CS2 double
counterpoint, 248 CS solves, ALREADY 10.6x parallel via solve_pool -- near its
limit) + render_episode ~6.9s (the 3-voice JOINT episode DP, state space
domain^3) + plan ~1.7s.

SHIPPED @ f7c1b7f (master+maurice, byte-identical): solve_episode_joint -- the
K-voice lift of solve_episode_pair -- never got the pair's per-column melodic-
cost memo. Its product(*cands) walk recomputed each voice's _voice_melodic_cost
once per COMBINATION of the other voices' candidates (~domain^(K-1) times). Same
pure-function per-column memo keyed on a voice's own (pp, pv, cc). render_episode
sinfonia/C/42: 6.9 -> 5.4s; sinfonia .note byte-identical.

A per-voice degree lookup (deg_of) was tried and REVERTED -- _pl_to_degree was
not a measurable cost in the joint loop (render_episode unchanged at ~5.4s).

CEILING: generate_pair is parallel-bound (the invention's cross-candidate
restructuring over-solves; budget cuts roughen the music); the joint DP's
domain^3 iteration is irreducible without changing the music. A single sinfonia
won't drop much below ~14s. The real lever for a multi-seed SWEEP is composing
seeds in parallel (the lab currently serializes them on purpose, since each
compose already saturates the cores) -- a lab-level change, pending the
operator's actual workflow.

Bob: nothing new to hear -- byte-identical. Chaz: the joint memo above; same
#0020 deterministic-time invariant licenses it.

## 2026-06-25 (12:10) — Tooling: cleanup.py archives closed findings

Adapted `workflow/tools/cleanup.py` so its housekeeping pass also moves
every CLOSED finding (disposition != open) out of `workflow/findings/`
into `workflow/findings/archive/`, alongside the existing completed.md
trim. 82 of 91 findings archived; the live dir now holds only the 9 open.

The move is PHYSICAL only. `findings_lib.FindingStore` now reads both
`findings/` and `findings/archive/`, so #id references, id-uniqueness,
and blocked_by integrity are untouched: validate.py still reports
"OK: 91 findings valid" and todo.py the identical "8 ready, 1 blocked,
82 closed" before and after the move. Files are renamed (git sees R100,
bytes verbatim), never rewritten, so no EOL flip. Idempotent: a second
run moves nothing.

Falsifiable tests ship with rejection fixtures: cleanup_test.py (closed
move / open stay, cross-move blocked_by resolution, idempotency, refuse
a finding duplicated across both dirs) and findings_lib_test.py
(dual-read load + duplicate-id refusal). README layout + tools list
updated.

No musical output changed, so the Bob/Chaz checkpoint does not apply
(pure workflow tooling). Full src/ suite not run (it does not import
workflow/tools/) -- run runtests.cmd to confirm.

## 2026-06-25 (11:31) — Queue-drain Lane M — #0068 #0093 #0094 #0075 (cascade #0096)

Lane M of the queue-drain orchestration: four mechanical / byte-identical findings drained in parallel by worktree-isolated agents, integrated linearly onto `lanem` and fast-forwarded to master+maurice.

- **#0068** lab knob help â€” verified the MANUAL.md-derived implementation (already shipped at b50dd45) against the full contract: 4 falsifiable validators green and proven non-vacuous, 120/120 knob ids anchored, manifest.yaml prose fully retired. Closed.
- **#0093** Tier4 solver spec â€” re-synced docs/Tier4_Specs/subject_generator.md to solver.py/solver_seam.py (return is tuple[degrees, pitch_levels]; live ObjectiveWeights; new CounterpointWeights subsection; removed dead oblique_motion_bonus / ascending_bias / allow_suspensions). Cascade: filed #0096.
- **#0094** model-snapshot gate â€” made the CP-SAT order-gate default-on (removed the SERENDA_MODEL_SNAPSHOT=1 skip; regen now gated on SERENDA_REGEN_GOLDENS=1). New fixture re-orders a model and fails the DEFAULT suite (proven empirically by perturbing solver.py).
- **#0075** playability residual â€” wired the viol/violin string-reach geometry consumer (combinable/max_position/finger_reach/max_gap) and the per-actuator max_leap consumer; effective leap ceiling = min(physical, stylistic), confirmed against playability.md Â§10. Fixtures reject an unreachable double-stop and a per-actuator leap breach. Docs Â§7/Â§9/Â§10 + voice_instrument_model.md Â§5 updated.

Byte-identity: all four leave the engraved .note corpus unchanged (byte_identity_guard 35 passed incl. sinfonia consort). Cascade finding #0096 (dead OBLIQUE_MOTION_BONUS constant, src/subject_generator) filed open.

## 2026-06-25 (11:04) — compose perf: parallelize subject continuation search (~3x on hard seeds)

The invention compose (v1_freude_c, seed 3331, 30 bars) ran ~38s; ~90% was
generate_pair and within that the SUBJECT continuation search
(continuation.search_continuations) solved its fort/kad candidates in a SERIAL
python loop -- ~32s of 65 fort + 109 kad CP-SAT solves -- while the
countersubject search was already parallel.

SHIPPED @ a0dc14b (master+maurice, byte-identical): each candidate is an
independent num_workers=1 deterministic-time solve (#0020), so a split's ~8-18
forts (then each feasible fort's first two kads) now solve on a shared pool
(subject_generator.solve_pool.solve_batch), replaying the dedup / per-stratum /
kad-attempt selection in the original order so the rng (split shuffles, then the
consumer's _try_candidate draws) is untouched. The countersubject pool was
folded into solve_pool too (one bounded pool; the two searches never overlap --
the generator is paused at each yield while the per-candidate CS search runs).
invention/3331: ~38s -> ~12s, byte-identical (invention 42/3331 + full + the
generated pair all unchanged).

NEGATIVE RESULTS (operator waived byte-identity, "pedal to the metal", A005 held
throughout):
- Cross-split BATCHING (pull split-jobs in growing parallel batches, eager
  shuffle consumption): deterministic and a valid different subject, but it
  OVER-SOLVES -- it eagerly solves km-candidates the lazy within-split search
  skips (137 forts vs 65, 236 kads vs 114), and the parallelism does not pay for
  the extra work. 15.5s > 12s. Reverted. The lazy-per-split + parallel-within-
  split structure is the sweet spot.
- Budget HALVING (SOLVER 800->400, CS 200->100): only ~2s (12.3 -> 10.1s) --
  most solves finish before the budget, so only the budget-bound ones shorten --
  while warnings rose (3331 4->6, 42 3->8: measurably rougher counterpoint).
  Poor trade; reverted.

CEILING: the residual ~12s is ~90% subject+CS pair generation, already 6.5x
parallel; it is an inherently serial, thorough search (303 solves/pair). Further
speed needs a real quality sacrifice for little gain.

Bob (perceptual): nothing new to hear -- the shipped change is byte-identical;
every invention renders exactly as before.

Chaz (architectural): the shipped change is the within-split fan-out above; the
load-bearing invariant is #0020's deterministic-time budget, which makes each
solve a pure function of its model and licenses the concurrency. Batching and
budget cuts were measured and rejected for the reasons logged.

## 2026-06-25 (01:32) — compose performance: 4.6x byte-identical (CS solves parallel + episode-DP memo + checker O(n^2)->O(n))

Single compose (full/C/42) cut from ~48s to ~10.5s (4.6x), byte-identical
throughout: 12 byte-identity goldens (invention/fugue_2/sinfonia across
seeds/keys) pass, 65 episode/joint solver unit tests pass, and seeds 42/13/3331
md5-match the pre-change .note at every step. Profiled-then-attacked, all
changes semantics-preserving (no solver budget or candidate-count touched).

ROOT CAUSE 1 (72% of compose) -- countersubject._solve_best_cs_safe solved its
~150 CS rhythm candidates in a SEQUENTIAL python loop. Each candidate is an
independent num_workers=1, deterministic-time CP-SAT solve (#0020), so its
incumbent is invariant to concurrent load. They now fan out across a single
process-wide bounded ThreadPoolExecutor (_shared_cs_pool, cpu_count workers);
the accept/score/early-exit selection replays IN ORDER over the solved
candidates, so the chosen CS is unchanged. The CS solve is ~97% GIL-released
C++, so threads give near-linear speedup. generate_pair 33.6s -> 4.5s.

ROOT CAUSE 2 -- episode.solver_pair.solve_episode_pair recomputed each pure
per-voice melodic cost (and motion/spacing/crossing) once per UNRELATED
counter-voice candidate in the nested state x l_c x f_c walk. Per-column memos
keyed on each cost's real inputs return the identical float at the identical
accumulation point: _voice_melodic_cost calls 1.96M -> 29.5k. Plus a
precomputed pl->degree map (kills 3.58M _pl_to_degree calls). render_episode
7.4s -> 3.2s.

ROOT CAUSE 3 -- checker._pair_common_offsets / _verticals_for_pair did a
per-offset linear _note_sounding_at scan (and redundantly twice), O(n^2) with
Fraction compares. A monotonic-pointer merge walk (_sounding_walk) over the
sorted attacks makes it O(n). The realisation-gate candidate grid in
_build_entry calls check_piece hundreds of times: plan 5.4s -> 1.6s, final
check 0.6s -> 0.1s.

NEGATIVE RESULT -- speculative ATTEMPT parallelism (PAIR_ATTEMPT_WORKERS>1) on
top of the shared CS pool regressed >15x at W=8: each extra attempt drags its
whole GIL-bound CS selection (a check_piece per kept candidate) into GIL
contention + core oversubscription. Kept W=1; one attempt already saturates the
pool. compose_cli divides cores across processes (SERENDA_CS_SOLVE_WORKERS) so
multi-seed batches don't oversubscribe.

CEILING -- the residual ~10.5s is serial CP-SAT subject solves (~2.2s, can't
overlap without the W>1 disaster) + the seam-chained episode DP (~3.2s,
beam_width=500 is output-bearing). A literal 10x OVERALL needs output-changing
solver-budget / candidate-cap cuts -- ear-gated, not autonomous.

Bob (perceptual): nothing new to hear -- every guard input and test seed is
byte-for-byte the prior .note. This is behind the engraving boundary; the music
is untouched by construction.

Chaz (architectural): the change is the four root causes above. The load-bearing
invariant is #0020's deterministic-time budget: it makes each CP-SAT solve a
pure function of its model, independent of the machine, which is the licence to
solve them concurrently byte-identically. The memos and the O(n) checker walk
are pure-function caching / algorithmic, no contract moved.

## 2026-06-24 (23:29) — subject_generator decomposition COMPLETE (§7 Waves 1-4) + fugue entry-overlap fix

The full Â§7 decomposition (docs/Tier3_Design/subject_generator_decomposition.md)
shipped, byte-identical throughout. Master+maurice @ ea13555.

WAVE 1 â€” proof corpus + dead fields. Byte-identity guard broadened to 12
countersubject-exercising inputs + a CP-SAT model-snapshot instrument
(str(CpModel.Proto()) golden, proven deterministic under ortools 9.15). Dead
ObjectiveWeights.oblique_motion_bonus + SolverContext.ascending_bias removed.

WAVE 2 â€” generate.py _generate_single_seed god-function 413->~39 lines
(_prepare_seed + _try_candidate, pure-core, rng-by-ref documented). kopfmotiv
scoring is now a viewpoint registry (kopfmotiv_viewpoints.py) + km_types value
module; the two asymmetries (sequence==n_transposable_levels rename; melodic
weighted-but-tie-break-excluded) encoded, with a score-equivalence fixture that
caught a ULP drift.

WAVE 3 â€” SolverContext 27-field god-object -> 5-field container
(MelodicSpec/RegisterBounds/CounterpointSpec). Model-snapshot byte-identical
(the decisive proof for a pure regrouping).

WAVE 4 â€” designed by an 8-agent adversarial workflow (recon -> 3 designs ->
adversarial judge -> synthesis) that caught a witness gap (snapshot saw only
single-fixed-voice; live uses two) -> sub-wave 4a-0 broadened it first.
4a-1 split ObjectiveWeights -> +CounterpointWeights (6th SolverContext field).
4a-2 wrapped the entire model build into BuildState + a 25-entry ordered
ModelContribution list (byte-identical first try, no bisect). 4b relocated the
7 CS contributors to cs_contributions.py behind the solver_seam.py leaf,
breaking the solver<->countersubject cycle; solve_pitch_sequence is now
CS-agnostic (grep-proven). A deliberate-reorder falsifiability fixture proves
the order-gate bites.

SEPARATE: #0091 fixed â€” fugue_2/Am/seed 42 aborted compose() on overlapping
development entries (D015 violation); the scheduler now avoids taken bars and
the post-condition logs-and-drops instead of asserting.

Bob (perceptual): nothing new to hear â€” every guard input is byte-for-byte the
prior output; this was structure-only. Chaz (architectural): both couplings the
churn analysis flagged are now seams â€” solver is a CS-agnostic constraint engine
fed CS contributions; kopfmotiv search and objective scoring meet at a value
type + a viewpoint registry. SolverContext/ObjectiveWeights are decomposed.

OPEN follow-ups (filed, not done): #0092 (Bob ruled RESTORE the dead
suspension/SBD blocks â€” output-changing, operator-auditioned, NOT in this
byte-identical program); #0093 (Tier4 doc staleness); #0094 (model-snapshot
gate is opt-in â€” wire into pre-commit). The operator's lab-UI + km-parameter
rework notes are in todo.md (ear-gated).

## 2026-06-24 (22:58) — Wave-4b: relocate CS contributors -> solver CS-agnostic

v1.7 Wave-4b: relocated the 7 countersubject-specific ModelContribution
contributors out of solver.py so solve_pitch_sequence's BODY is CS-agnostic.

Split into three modules to break the import cycle (countersubject.py already
imports solve_pitch_sequence from solver.py, so the CS contributors cannot live
in countersubject.py):
  * solver_seam.py (LEAF) -- the shared seam: the 7 input dataclasses
    (FixedVoice/ObjectiveWeights/CounterpointWeights/MelodicSpec/RegisterBounds/
    CounterpointSpec/SolverContext), the ModelContribution protocol, BuildState,
    the ABORT sentinel, _PERFECT_DEGREE_CLASSES + _build_parallel_forbidden_pairs.
    Imports only stdlib/cp_model/harmony/metre/sg_constants -- never solver,
    countersubject, or cs_contributions.
  * cs_contributions.py -- the 7 CS contributors (idx 1, 2, 11, 12, 22, 23, 24),
    importing only solver_seam + leaf modules. Never imports solver/countersubject.
  * solver.py -- keeps _build_core_spine + the 18 core contributors + the ordered
    _CONTRIBUTORS list + the solve_pitch_sequence driver; imports the seam and
    the CS contributors and RE-EXPORTS every public seam name (ABORT, BuildState,
    ModelContribution + the 7 dataclasses) so countersubject/generate/continuation
    and every test that does `from subject_generator.solver import X` resolve
    unchanged. No importer's import line had to change.

Import DAG (acyclic): solver_seam (leaf) <- {solver, cs_contributions};
cs_contributions <- solver. Nothing imports solver back from the seam side.

Pure code-move + import restructure; the built CP-SAT model is unchanged. The
_CONTRIBUTORS list order is byte-for-byte preserved.

PROOFS:
  * Model-snapshot golden (SERENDA_MODEL_SNAPSHOT=1): 17 passed, byte-identical,
    NO golden regen -- the decisive emission-order proof.
  * Import sanity: solver/countersubject/cs_contributions/generate/continuation/
    solver_seam all import with no ImportError / no cycle.
  * Agnosticism grep: ZERO of {counterpoint,suspension,contrary,stretto,
    dissonance,parallel} tokens in solve_pitch_sequence's body. The only
    suspension-token hits in core contributor bodies (idx 8 _DegreePlCoupling,
    idx 14 _OscillationRepeatBans) are comments on the sanctioned one-directional
    st.rep_bool reads (spec sec 7 #4's documented asterisk), not CS logic.
  * New falsifiability fixture tests/cs_contributor_reorder_test.py: swaps idx
    23/24 in a COPY of _CONTRIBUTORS and asserts the built model text CHANGES
    (RED on swap), with a no-op-swap control proving the assertion is
    non-vacuous; the real list stays deterministic (green). 3 passed.
  * Byte-identity guards (not sinfonia): 12 passed, .note byte-identical.
  * Full suite: 807 passed, 7 skipped.
  * validate.py: OK (89 findings valid).

Bob (perceptual): no audible change is possible. The engraved .note output is
byte-for-byte identical to the pre-refactor head (the model-snapshot golden and
the .note byte-identity guards both confirm it), so every piece sounds exactly
as it did before -- same notes, same rhythm, same counterpoint.

Chaz (architectural): solve_pitch_sequence's body now contains zero
countersubject logic. The CS contributors moved to cs_contributions; the shared
seam moved to the leaf solver_seam; the cycle is broken by the leaf. solver.py
re-exports every public seam name, so no downstream importer's import line
changed. var-creation-index order and add_*/objective-append ordinals are
unchanged (proven by the model-snapshot golden), so byte-identity holds. The
one honest asterisk is the sanctioned st.rep_bool read by core idx 8 + idx 14
(core reads a CS-published handle one-directionally), documented in-code.

## 2026-06-24 (20:14) — Wave-3: decompose SolverContext into MelodicSpec/RegisterBounds/CounterpointSpec

v1.7 Wave-3: decomposed the SolverContext god-object (27 fields after the
Wave-1 dead-field removal; M004 threshold 15) into three named frozen
sub-objects -- MelodicSpec (16), RegisterBounds (5), CounterpointSpec (4) --
with objective_weights + time_limit_ms left top-level. SolverContext is now a
5-field container; the solver reads ctx.<group>.<field>.

Pure field-regrouping, byte-identical by construction. inversion_distances
classified into MelodicSpec (read by consonant_cs_degrees on every strong
beat even with zero fixed voices, the tonic-chord seed -- NOT CS-only); the
shared core fields strong_indices/metre/durations/zone_onset/harmonic_slots
live in MelodicSpec and the CS terms read them one-directionally.

Updated all 8 construction sites (continuation.py x2, countersubject.py,
and the 5 test builders incl. _make_ctx's flat->grouped partitioner driven
off dataclasses.fields). Updated the Tier4 spec dataclass block and the
ctx.<group>.<field> access references in Tier4 + pitch_realization.md; filed
#0093 for the pre-existing Tier4 return-shape/ObjectiveWeights staleness.

PROOFS: model-snapshot golden byte-identical (SERENDA_MODEL_SNAPSHOT=1, 7
passed -- the decisive proof for a pure regroup); fast guard subset 12 passed
byte-identical (not sinfonia); sg_solver + susp + cs_prefix_hold 25 passed;
validate.py OK. Full suite (incl. sinfonia) still needs runtests.cmd.

## 2026-06-24 (16:52) — Close #0090: unify renderer/solver crossing + dissonance taxonomy

New leaf episode/voice_leading.py single-sources is_crossed() and the diatonic
dissonance_class() classifier (+ rehomed TRITONE_PAIRS_*); renderer
(_uncrossed_opening_knots, was_crossed, _decouple_locked_knots) and solver
(dissonance_at_departure, voice_crossing_cost) consume it, each keeping its own
strong/weak-beat + cost policy. Facade re-exports TRITONE_PAIRS_* unchanged.
Byte-identical (guard 6/1) â€” the two forks had NOT drifted. Suite 770. Closes
the last queued item from the architectural-hygiene cycle.

## 2026-06-24 (16:17) — Architectural-hygiene cycle: episode_renderer physical split (cycle complete)

Completes the cycle. episode_renderer.py split 3410->302-line facade + 8
render_* modules (solve/types/grids/knots/seams/middle/repetition/free_tail),
clean import DAG, no forced cycles. Facade re-exports the full public +
test-reached surface; one monkeypatch test re-pointed to the new call site
(patch-at-source). Byte-identical (guard 6/1), full suite 762, validate OK.

Both episode monsters are now gone: solver 3053->163 facade (+5), renderer
3410->302 facade (+8). master+maurice in sync.

## 2026-06-24 (15:31) — Architectural-hygiene cycle (Waves 0-2): guard, dead-code, DRY, module splits

Operator finding: issue-resolution time rising steeply from code bloat. A
deep four-front analysis (episode_renderer, episode_solver, cross-file
duplication, churn/dead-code) re-aimed the cause away from raw file size to:
forked logic that must be hand-synced, god-functions blocking local
reasoning, cross-file duplication forcing lockstep edits, and dead-code
noise. Two operator rulings: constants tiered-by-reach (amended the CLAUDE.md
law); side effects = pure core / I/O at edges (humanisation RNG stays).

Executed as gated waves of disjoint-file agents, every step proven
byte-identical against a new engraved-score byte-identity guard.

Wave 0 â€” byte-identity guard (5 canonical inputs, one per composition model,
engraved .note via compose(humanise_profile=None); falsifiability self-test;
*.note marked binary). Dead-code: -1016 LOC, 18 unreferenced symbols + 2
orphan modules removed (#0089).

Wave 1 â€” parallel-perfect detection de-forked: _walk_parallel delegates to
is_parallel_perfect_pair authority (#0087). Theory constants collapsed to
single homes per tiered-by-reach; continuity_weight folded into
ObjectiveWeights (#0088). Figuration emit-tail extracted to _emit.py.

Wave 2 â€” episode_solver split 3053->163-line facade + solver_types/costs/
constraints/path/pair; melodic cost terms single-sourced (with an inline-vs-
function equivalence test for _find_path's perf-critical loop). Figuration
base-position skeleton -> _skeleton.py. subject_generator: __all__ on 22
modules, purity audited clean, coupling decomposition design note delivered.
episode_renderer: render_episode god-function decomposed 1213->~80 statement
lines (pure-core accumulators via frozen _EpisodeContext/_RepetitionOutput);
extracted _render_repetition/_render_free_tail/_solve_with_window_escalation.

Final integrated tree: byte-identity guard 6/1, full suite 762 passed,
validate OK. Bob (perceptual): nothing new to hear â€” all five canonical
pieces are note-for-note identical; this was structure-only. Chaz
(architectural): the cost-evaluation and theory-constant forks are closed at
source, the two episode monsters' god-functions are gone, public surfaces are
explicit (__all__) behind preserved facades.

Outstanding: episode_renderer.py is still one 3410-line module (god-function
decomposed but extracted functions not yet moved to render_*.py modules) â€”
queued in todo.md. #0090 filed (renderer/solver crossing+dissonance taxonomy
fork, deferred). subject_generator coupling restructure is future work.

## 2026-06-24 (11:27) — Dance idiom model — design doc

Wrote docs/Tier3_Design/dance_idiom_model.md â€” the complete, code-ready design for composable dances by parameterisation. A dance is a metric-rhythmic idiom fragment (metre/upbeat/rhythm-fingerprint/felt-beat tempo) overlaid via data/dances/<name>.dance.yaml, binding to an existing Form model (periodic/variation/imitative) â€” no new composition_model. Governing principle: the brief is sovereign (every brief realisable; inert parameter = defect). Covers overlay precedence, the rhythm_profile-as-bias (D005), the tempo/beat_unit conversion, the anacrusis/upbeat seam, the metre accent seam, ground_type for chaconne vs passacaglia, and the lab surface (optgroup keyed off the dance: field + a {dance} manifest group). Embeds findings F0083 (upbeat blocker), F0084 (accent must bite, with falsifier), F0085 (compound-metre gait spike), F0086 (byte-identity guard). No code yet, per operator.

## 2026-06-24 (10:52) — Lab manifest aborts for subjectless genres (#0082)

The real cause of "lab only displays titles" (the #0078 changed-only fix
addressed a different, secondary dead-end). For prelude/minuet/chaconne
the /api/manifest call threw and the frontend swallowed it silently, so
no knob panels rendered.

Root cause: manifest.yaml's genre widget curates subject_length_bars,
read from data/genres/{genre}.genre.yaml. That key exists only for
imitative genres; figuration (prelude) and variation (chaconne, minuet)
omit it by design (documented in prelude.genre.yaml). build_manifest
resolved it with get_at, which asserts on a missing key â€” aborting the
ENTIRE manifest, not just the one knob.

Fix at source: lab_core.has_at (non-asserting path probe); curated
entries may set optional:true and are omitted when the key is absent
(required knobs with a missing key still throw â€” typo safety). manifest
.yaml marks subject_length_bars optional. Frontend loadManifest now
shows a red banner on failure instead of a blank page (D003). The
failing genres were untested â€” every build_manifest check used
invention/fugue_2; added an all-genres regression + has_at truth table +
optional-omit + still-throws fixtures.

Verified on a live fixed server: prelude/minuet/chaconne now return 11
groups; prelude's genre panel omits subject_length_bars, invention keeps
it. Tests 22/22 in lab_core_test; validator 77 OK.

Bob: nothing to hear â€” no notes, plan, or render changed. Bob abstains.

Chaz: the defect was a rule-data overreach (A003) â€” a curated knob
asserted genre-uniformity for a genre-specific key. The fix keeps the
data declarative (an optional flag, not code branching on genre) and
falsifiable (required missing keys still abort). The second fault, a
silent load failure presenting as a blank UI, is closed at the boundary
where the error crosses into the client (D003), not patched downstream.

NOTE: full pytest suite not run (operator runs runtests.cmd); change is
lab-scoped python + the static HTML.
## 2026-06-24 (12:25) — Joint-3 consort solver + three-voice coverage (#0081 dropout)

Built approach A (OD-1): `solve_episode_joint`, the K co-equal-voice joint DP on
the merged attack grid (all-pairs spacing/parallel/crossing/dissonance vetoes +
each voice's full melodic cost, beam-pruned), and wired it into the consort so a
three-free-voice episode rep is co-optimised jointly instead of layering the
middle reactively. A Phase-1 quality spike (tools/joint3_spike.py) cleared it on
all 13 real seed-42 episodes (feasible, middle always sounds, beam 500). Then
closed the rest of #0081's silence â€” which the diagnosis showed was NOT the
episode middle but four coverage gaps: the episode free tail, the cadence
(rendered 2 voices), and the stretto entry (third voice silent). A shared
`layer_interior_voice` (the surviving frozen-fold solve) now fills the cadence
and entry interiors; the free tail layers its middle. Result: every bar from
voice-entry onward sounds three voices (only the legitimate exposition entrances
stay thin). 2-voice corpus byte-identical (invention/minuet/chaconne hashes);
falsifiable tests/joint_solver_test.py (coverage + parallel-free + a pinned
parallel-octave it must reject). 65 solver + 42 renderer tests green.

== Bob (perceptual) ==
The development no longer collapses to two thin lines with a hole through it: the
interior voice sings continuously from the first full entry to the close, the
cadences and the stretto entries are full-voiced, and the texture reads as a
real three-part consort rather than a duet with gaps. Two blemishes remain to
the ear: the bass climbs into the middle of the texture in the A-minor episode
and at the deceptive cadences, so the floor sounds thin there; and a couple of
cadential downbeats have a faintly tart fourth in the inner voice. Not yet
auditioned with the soundfont â€” presented for the operator's ear.

== Chaz (architectural) ==
The reactive sequential layer (approach B) is replaced in episode reps by the
co-equal joint-K DP (approach A); the frozen-fold solve survives, now as the one
mechanism for legitimately-prior voices (the cadence's structural outer pair, the
subject statements) via a single shared `layer_interior_voice`. The 2-voice path
never enters the new code, so the corpus is byte-identical by construction. The
residual `range` faults (35-72 per consort seed) are upstream of the solve â€” the
planner's register anchor clusters the consort voices (#0081 now blocked_by
#0079); the joint solve faithfully respects the anchors it is handed. The few
interior-fill parallels/fourths are the stamp-interior frozen-fold meeting the
strict pairwise checker at squeezed cadence registers, plus a spelling leak.

## 2026-06-24 (10:37) — Operator ear 2026-06-24: woven>round_robin; bars 16-18 hollow = #0081

Operator audition 2026-06-24 of the Phase-4 renders (sinfonia seed 42):

- WOVEN preferred over round_robin by ear ("better; bars 10-12 nice").
  Phase 4's seed-varied lead rotation is an ear win on this seed â€” a
  signal toward making woven the default after broader (multi-seed)
  audition. Not flipped yet (one data point; plan ground rule: defaults
  audition first).
- Bars 16-18 "particularly poor" in BOTH renders (so not lead-rotation).
  Diagnosed from the .note: the middle voice (tenor) is SILENT bars 17-22
  (0 notes), and the bass voice sits at midi 71-79 (B4-G5) across 16-18
  with no foundation â€” the texture collapses to two lines stacked high
  over a hole. This is the deferred "middle silent ~17-22" rough edge;
  filed as #0081 (HIGH) with the concrete repro.
- The keyboard invention render is the known v1.6 duet "noodling" ceiling
  (byte-identical to master) â€” not from this work; included only as the
  no-regression check.

No code change this entry â€” diagnosis + finding. validate.py OK.

## 2026-06-23 (23:53) — Phase 3c scoped as #0080 — chordal needs the joint voice-leader

v1.7 Phase 3c assessment. The chordal homophony generator is filed as
#0080 rather than rushed: a correct chordal texture must voice-lead the
chord progression (a naive block-chord stamp makes parallel fifths the
piece_checker rejects), and that vertical-as-a-unit voice-leading is the
approach-A joint solve the plan deferred to Phase 5c ("chordal texture is
the case most likely to force approach A"). There is no reusable chord
voice-leader in src/ (the cadence renderer only voices templated cadence
chords), so 3c is a Phase-5-scale build, not a contained milestone.

All the scaffolding 3c needs is now in place and verified: the 3a
simultaneity knob, the 3b max-coincident-attacks guard, the 2b keyboard
vertical_veto, and the grid's chord_pcs. #0080 records the precise
remaining build (voice-led chords, the continuo-bass freeze per OD-1, the
3b rhythm, the 2b playability pass) and its acceptance (clean compose +
operator ear).

Bob: nothing new to hear â€” no chordal genre is realised yet; this is a
scoping decision, not a render. Bob abstains.

Chaz: the honest boundary. 3a/3b/2b are the falsifiable, corpus-safe
pieces and they shipped; 3c is the one that needs the joint voice-leader,
so it is filed where the queue can see it rather than papered over with a
parallel-fifth stamp (D008: no downstream fix; the voice-leader is the
fix-at-source). v1_7_plan.md Phase 2/3/4 status updated; doc and code now
agree.

validate.py OK. Filed #0080. Phase 2 DONE, Phase 3a/3b DONE + 3c filed,
Phase 4 machinery DONE (round_robin default, woven opt-in).

## 2026-06-23 (23:50) — Phase 4 — first-class seed-varied LeadSchedule

v1.7 Phase 4. Lift the lead rotation out of entry_planner's inline
`entry_voice_order[dev_index % voice_count]` into a first-class,
seed-varied LeadSchedule (Form axis).

- common/domain.py: LeadSchedule(strategy, order) with lead_for(index) â€”
  which voice leads each rotating (development/peroration) entry, indexed
  by the entry index (D009). The exposition still states each voice once
  in entry_voice_order; only the rotating entries are scheduled.
- entry_planner.plan_lead_schedule: round_robin reproduces the historical
  fixed alternation exactly; woven draws a seed-varied lead permutation
  from the planner's rng (A005). plan_entries builds it and both lead
  sites read schedule.lead_for(dev_index).
- imitative model passes brief.lead_strategy + Random(seed +
  SEED_FORM_LEAD_SALT). brief_resolver validates the lead_strategy knob;
  ResolvedBrief.lead_strategy defaults to round_robin.

Bob: on the default (round_robin) nothing changes â€” invention seed 42 is
byte-identical, so the corpus sounds exactly as before. woven sounds a
different order of who-takes-the-subject-next: the sinfonia at seed 42
composes a different piece (320->319 notes, the lead handoffs reshuffled).
Whether the woven conversation sounds better than the metronome is the
operator's ear (taste) â€” flagged for audition, not self-approved. Bob
confirms it composes and the lead order genuinely moves.

Chaz: the lead rotation is now a data object drawn once in the planner and
replayed deterministically (A005), not a modulo buried in two call sites.
round_robin is byte-identical by construction (order = entry_voice_order,
lead_for = order[i % n]) and PROVEN so by a compose-diff against the
pre-Phase-4 .note. woven is the seed-varied strategy, opt-in via the
lead_strategy knob so the corpus default is untouched until the operator
flips it; the object is the seam the plan's further strategies
(answer-driven, episodic) plug into. Seed-determinism and balance are
pinned by falsifiable unit tests (woven is always a permutation of the
voices, deterministic per seed, and demonstrably differs from the fixed
cycle for some seed).

validate.py OK (78). Touched tests green (106 in the slice; 5 new in
lead_schedule_test, 3 new in brief_resolver_test). round_robin invention
seed 42 byte-identical to pre-Phase-4; woven sinfonia seed 42 composes and
diverges. Full suite flagged (runtests.cmd).

## 2026-06-23 (23:39) — Phase 3a/3b — simultaneity knob + max-coincident-attacks rule

v1.7 Phase 3a + 3b. The Texture-axis simultaneity knob and the
"never all attack together" rule it governs.

3a â€” the knob:
- common/constants.py: VALID_SIMULTANEITIES {independent, chordal, mixed},
  SIMULTANEITY_DEFAULT = independent.
- ResolvedBrief.simultaneity (defaulted independent, so every genre is
  unchanged); brief_resolver validates it against the closed set.

3b â€” the max-coincident-attacks rule (at most voice_count-1 voices may
share an attack offset â€” never a full tutti attack):
- piece_checker._check_max_coincident_attacks: a D013 common-offset
  detector. Flags any offset where ALL voices attack, gated on
  simultaneity != independent and cadence-exempt (a cadential arrival
  SHOULD sound together â€” D012-style scoping). New error-tier fault kind
  coincident_attack.
- driver passes brief.simultaneity + plan.voice_count to check_piece.

Bob: nothing to hear â€” no genre selects chordal yet, so the corpus is
byte-identical (the guard never runs under independent texture). The knob
and the rule are the scaffolding the chordal generator (3c) will stand
on. Bob abstains.

Chaz: the Texture knob is declarative (A003), defaulted so the whole
corpus is untouched; the rule is a falsifiable common-offset guard (D013)
gated on the knob and cadence-scoped (the D012 precedent for "not Fux
everywhere"). It detects; the chordal generator will prevent at source
(D010) in 3c. Inert under independent simultaneity â€” invention seed 42 is
unchanged (1 error, 4 warnings). The detector ships with four fixtures: a
tutti block flagged under chordal, the same block silent under
independent, the block exempt inside a cadence, and a correct chordal
passage (one voice always held off) clean.

validate.py OK (78). Touched tests green (95 passed); 4 new in
piece_checker_test, 3 new in brief_resolver_test. Full suite flagged
(runtests.cmd). NOTE: 3c (the chordal generator that makes a genre
actually sound chordal) is not yet built â€” 3a/3b are the knob and the
detector it will answer to.

## 2026-06-23 (23:30) — Phase 2b — the Forces x Texture playability seam (#0075 partial)

v1.7 Phase 2b. Built the Forces-conditioned playability seam â€” the
cross-voice veto a single keyboard imposes that a consort dissolves â€” and
the falsifiable instrument-schema validator the library was owed.

New: src/forces/playability.py
- ActuatorReach / InstrumentReach: the reach model loaded from the
  instrument YAML (range, span, max_simultaneous, method).
- vertical_veto / body_can_hold: given a vertical grouped by physical
  body, brute-force whether the body's actuators can hold it â€” a
  keyboard's two hands within span+range+max_simultaneous, a monophonic
  instrument's single breath. For a consort it is vacuous (one line per
  instrument); for a keyboard it is the two-hands / hand-span veto. This
  is the hook Phase 3c's chordal solve calls.
- validate_instrument_data: the falsifiable schema validator â€” rejects a
  missing range, a span method with no span, a monophonic actuator
  claiming polyphony, a duplicate actuator name, a combinable pair naming
  an unknown string. Enumerates the whole shipped library in the test.

Bob: nothing to hear â€” the seam is inert in the live engine (one
monophonic line per voice, no chords), so no note moved. Its value is
that Phase 3 can now ask "can two hands hold this chord?" before
committing it. Bob abstains.

Chaz: the reach fields that were declared-but-inert since the library was
authored (playability.md Â§7) now have a consumer reached through the data
(A006, A003) â€” the body name is the file stem, so the keyboard's two
hands resolve to one harpsichord.yaml, and the same code path serves
consort and keyboard with no register-name branching (D011). The veto is
a pure feasibility predicate over the actuators, so it is testable in
isolation and ships with the fixtures it must reject (D010 + CLAUDE.md
testing rule): a wide chord no two hands can hold, a chord on a recorder,
five malformed files. It is built once, here, not threaded into the solve
yet â€” Phase 3c does that wiring, so 2b changes no pipeline output.

#0075 PARTIAL: the recorder/keyboard/malformed slice (what Phase 3 needs)
is delivered; the viol fret geometry and per-actuator max_leap are the
documented residual (low priority, no chordal string texture). Finding
kept open with the partial recorded. Doc drift fixed in playability.md
Â§7/Â§10. validate.py OK (78). Tests green (53 in the touched slice; 12 new
in forces_playability_test). Full suite flagged (runtests.cmd).

## 2026-06-23 (23:24) — Phase 2c — the static binding + forces validated against the registry

v1.7 Phase 2c. Formalise Scoring.assignments as the canonical STATIC
binding (voice -> Instrument) of the voice/instrument model, and make the
`forces:` genre surface validate against the instrument registry.

- common/constants.py: INSTRUMENTS_DIR centralised here (the registry,
  A003); driver.py drops its private copy and imports it (DRY, A007).
- brief/brief_resolver.py: the forces list is now validated name-by-name
  against data/instruments/ at resolve time â€” a name with no <name>.yaml
  raises at the declarative surface, not deep in the scoring pass.
- The binding object itself is documented in voice_instrument_model.md Â§3
  (static dict today; the time-varying `schedule` stays gated behind
  OD-2): 2a already delivered its machinery (Instrument.body,
  Scoring.voice_compass).

Bob: nothing to hear â€” a load-time validator and a constant move; no note
changes. Bob abstains.

Chaz: the binding is now validated where it is declared (fail-fast at the
brief, A003), and there is one INSTRUMENTS_DIR, not two. The deep
_monophonic_instrument assert stays as the last-line guard, but the
authoring error now surfaces with a clear message before any composition
work begins. No downstream fix; the registry is the single source.

Falsifiable fixtures (tests/brief_resolver_test.py): a valid sinfonia
consort resolves and carries forces through; a forces list naming a
non-existent instrument (tromba_marina) raises ValueError at resolve â€”
drop the registry check and it stops raising. validate.py OK (78). driver
+ brief_resolver tests green (38). Full suite flagged (runtests.cmd).

## 2026-06-23 (23:17) — Phase 2a — #0074 per-voice compass clamp + voice_instrument_model doc

v1.7 Phase 2a. The #0074 compass clamp: gate each voice on the range of
the instrument actually scored to it, not one piece-wide union over all
voices (the consort-collapse hole).

The scoring source and per-voice checker already existed (Phase 1). The
fix is at the model:
- Instrument.body (common/domain.py): physical-instrument identity. Two
  bindings with the same body are the same physical instrument. The
  harpsichord's two hands share body "harpsichord"; each consort voice's
  body is its own instrument name.
- Scoring.voice_compass(): group voices by body, union within each body,
  give each voice its body's compass (A006). The driver gate calls it
  instead of building the global union band.

Also wrote the missing Phase-1 normative deliverable
docs/Tier3_Design/voice_instrument_model.md â€” the canonical
Form x Texture x Forces x Idiom decomposition, the binding object, the
continuo-bass exception (OD-1), and the playability coupling. Its absence
was found while doing 2a.

Bob: nothing to hear. The clamp feeds only the fault dashboard, never the
.note â€” no note moved. The keyboard render is byte-identical; the consort
render is the same audio as before (a soft-synth plays the out-of-compass
recorder notes regardless). 2a is a truth-in-reporting change: the engine
now admits which consort notes a real recorder could not play. Bob
abstains on a silent change.

Chaz: the union-collapse hole is closed at the model, not patched at the
gate â€” voice_compass reaches the instrument through Scoring (A006), and
the body grouping is the one fact that distinguishes a keyboard's two
hands (one body, shared compass â€” the union is the correct degenerate
case) from a consort (N bodies, N tight gates). The keyboard stays
byte-identical by construction (one body -> the old union); proven both
ways by the fixture. The detector/prevent split is honoured: #0074 is the
driver gate (detector, D010); the 35 below-floor consort breaches it now
exposes are the generator-prevention side, filed as #0079 rather than
papered over with a downstream transpose (D008).

Falsifiable fixture tests/playability_compass_test.py (3 checks): a
soprano/bass recorder consort faults a bass-register pitch on the soprano
voice AND pins that the old union band leaves it silent; the keyboard
case asserts shared body + clean hand redistribution. Doc drift fixed in
playability.md sec7/sec10 (stale union code block; the "only harpsichord
loads" claim, stale since Phase 1).

#0074 implemented + Resolution. Filed #0079 (consort below-floor breaches,
generator prevent). validate.py OK (78 findings). Full tests/ suite green
(706 passed); operator runs runtests.cmd. Composed invention_C_42 (1
error, unchanged) and sinfonia_C_42 (35 range faults, all below-floor).

## 2026-06-23 (22:49) — Close #0076 — sinfonia cs2 reject-at-source

#0076 (HIGH), found by the joint-3 spike's multi-seed sweep: the sinfonia
three_part_exposition recipe states counter_subject_2, but pair generation
emitted pairs with cs2=None â€” 3/8 probed seeds aborted mid-compose.

Fixed at source in subject_generator/generate.py: when generate_countersubject
returns None for a voice_count>=3 candidate, REJECT the candidate (continue) â€”
mirroring the cs1-infeasible / hard-violation / too-few-cells skips already in
the loop â€” instead of falling through and returning an invalid pair. If no
candidate yields a cs2 the seed comes back cleanly infeasible (existing
MAX_PAIR_ATTEMPTS path), never a downstream assertion. Two-voice genres never
enter the cs2 block â†’ inert, byte-identical (D008/D010: prevent at source).

Verified: the three previously-aborting seeds now compose â€” 7->382, 2->403,
100->343 notes (residual range/middle errors are the deferred rough edges, not
aborts). Falsifiable fixture sg_generate_test.check_three_voice_pair_never_lacks_cs2
asserts a 3-voice pair is never returned with cs2 absent (seeds 42,7); fails
against the pre-fix fall-through. Disposition implemented + Resolution.

Full suite NOT run (flag runtests.cmd).

## 2026-06-23 (22:46) — Lab 'changed only' dead-end (#0078)

Reported: "lab is broken, only displays titles." Diagnosed it was not
broken code â€” the HTML served on the operator's port was byte-identical
to a working instance (only LF vs CRLF differed). The breakage was
persisted client state: the "changed only" filter chip with zero
overrides. In that state every knob panel rendered its title and no
rows, and the "show all" escape link is suppressed in changed mode, so
the page reopened (chip is persisted) as a wall of bare titles with no
way out.

Fix at source in renderGroups (tools/lab/static/index.html): in changed
mode, skip any group with no changed knob, and when none qualify render
one empty-state panel with a one-click "show all groups" link back to
the unfiltered view. Filed #0078, marked implemented.

Bob: nothing to hear â€” no notes, plan, or render changed; this is a
control-surface fix with no musical output. Bob abstains.

Chaz: the dead-end is removed at its source (D010 â€” generator prevents
the bad state rather than emitting it); no downstream patch, no guard
bolted on after the fact. The empty-state path reuses the existing
.showall affordance and flips the same chip state the chips already
own, so there is one code path for "return to all groups", not two.
Verified in the live preview by DOM assertion: changed+zero-overrides
yields 0 bare-title knob panels + the escape link; clicking it restores
all 11 panels (62 rows); a single override shows exactly its one panel.

NOTE: full pytest suite not run (operator runs runtests.cmd); change is
HTML/JS only, untouched by the python suite.

## 2026-06-23 (22:28) — Joint-3 tractability spike — Phase 1 gate

Closed the v1.7 Phase-1 question "estimate the combinations for approach A"
with a MEASURED spike, not algebra (operator: "phase 1 closes with listening
and estimating the number of combinations for approach a").

New: src/episode/joint_tractability.py (measure_joint_k â€” count-only forward
reachability over the production hard vetoes, generalised to K voices),
tools/tractability_spike.py (composes real sinfonia episodes, captures the
real outer-pair solver problems via a new inert PAIR_SPIKE_SINK in
episode_solver, builds a faithful inner voice, measures K=2/K=3), and
tests/joint_tractability_test.py (3 falsifiable checks incl. an
impossible-spacing fixture it must reject). The pair-solver instrumentation is
guarded by PAIR_SPIKE_SINK is None -> 2-voice corpus byte-identical.

Measured on 57 real sinfonia episodes:
- domain D = 7-13 diatonic pls/voice; per-transition wall = 4.61 us.
- KEY: the production solver is ALREADY a beam search (beam_width=500). So
  joint-K is never a compute question - per column it is beam_width * D^K.
- K=2 already prunes HARD and is operator-approved: up to 5501 legal
  states/col (mean ~640) vs the 500 beam - keeps ~9%.
- K=3: up to ~184k states/col (mean ~6k; count-only model under-reports the
  real solver ~2x). Compute feasible: ~1.6 s/episode, ~18 s/piece at beam=500.
- Verdict (inverts the plan's "lives or dies on compute"): joint-3 is
  compute-feasible; it lives or dies on whether a 500-wide (or modestly
  widened) beam still SINGS at the thinner coverage - an EAR question, with
  good prior since K=2 already runs at ~9% coverage and was accepted.

Doc drift fixed: v1_7_plan.md Phase 5 - corrected the cost model (state carries
a 2-pl memory per voice -> transitions are D^(3K) not D^(2K); D is diatonic
7-13 not chromatic ~30), recorded the measured numbers, marked 5c spike DONE.

Found + filed #0076 (HIGH): the sinfonia three_part_exposition recipe requires
cs2 but pair generation does not guarantee it - 3 of 8 probed seeds (7,2,100)
abort compose. Seed-dependent, so the single-seed (42) audition missed it.

Chaz: the spike reuses the production vetoes rather than reimplementing them;
the measurement is count-only because reachability is a function of the hard
vetoes alone. PAIR_SPIKE_SINK is a clean seam - inert by default, no A005
exposure. Full suite NOT run (flag runtests.cmd); targeted
joint_tractability_test green (3 passed), validate.py green (76 findings).

## 2026-06-23 (21:11) — Sinfonia: S-A-B exposition + alto/tenor/bass consort (audition steers)

Operator audition 2026-06-23 of the three-voice sinfonia flagged three things;
fixed two (the third is bigger, deferred):

1. Bars 7-9 were EMPTY: the standard_exposition recipe only states two voices
   (S in v0, A in v1, CS in v0), so the third voice never entered. Added a
   dedicated three_part_exposition recipe (S-A-B): the subject migrates down
   through all three voices â€” v2 states the subject at answer_end while v1
   carries cs1 and v0 carries cs2. New material counter_subject_2 -> the pair's
   second counter-subject (generated for voice_count >= 3). The two-voice
   genres keep standard_exposition, untouched and byte-identical. Bars 7-9 now
   carry all three voices.
3. The soprano recorder read squeaky: revoiced the consort down to
   alto/tenor/bass (forces [recorder_alto, recorder_tenor, recorder_bass]).

Still open (deferred, operator said "just want a feel, no need for 0 errors"):
2. The middle voice is silent ~bars 17-22 â€” those spans are a 2-voice cadence
   (T2 not done) and a 2-voice stretto entry (render_entry caps at one counter
   voice), plus a pedal-rep episode. Filling them needs the 3-voice cadence and
   3-voice development-entry work. The new low lines also breach the bass floor
   in places (range errors) â€” left for now per the steer.

Bob: warmer consort, and the exposition now reads as a real three-part entry
cascade instead of dropping a voice. Chaz: 2-voice genres byte-identical;
exordium/recipe tests green (21). Note count 234 -> 319 (third entry +
episode middle). Full suite not run (flag runtests.cmd).

## 2026-06-23 (20:59) — Per-voice GM programs — truthful consort audition

The shared .mid writer (exordium_writer._write_mid, used by the compose
pipeline) stamped the harpsichord GM program on every channel, so the SAT
recorder consort played back as a harpsichord. Made it per-voice: Instrument
gains gm_program (default harpsichord, so keyboard genres are unchanged); the
recorder YAMLs declare gm_program 74 (GM Recorder); the driver passes a
voice -> program map to _write_mid, which stamps each channel's own program
and falls back to harpsichord for any unmapped channel.

Bob: the sinfonia now auditions as three recorders, not a harpsichord trio.
Chaz: data-driven (A003) â€” the program rides the instrument YAML, no hard-coded
per-genre branching. .note is timbre-agnostic and byte-identical; keyboard
.mid unchanged (program 6); sinfonia .mid now program 74 on all three
channels. Falsifiable tests: per-channel programs are stamped; an unmapped
channel falls back to harpsichord (never silently program 0). 18 driver +
midi-writer tests green; validate.py green. Full suite not run (flag runtests).

## 2026-06-23 (20:50) — Three-voice T1b sub-step 3 — episode middle voice layered

Layered the interior voice against the frozen outer pair in render_episode
(_layer_middle_voice) and assembled it in _degrees_to_notes. The middle has
no skeleton (D005, computed); it rides the MERGED grid of the two outer
voices (sorted union of their attack onsets) so every realised vertical with
either outer voice is one of its grid positions â€” closing the #0023 realised-
parallel leak the per-voice grid left open (the same reason solve_episode_pair
merges).

Three solver additions, all gated so the two-voice path is byte-identical:
- ORIENTED interval classes (oriented_intervals). The legacy single-voice
  solve measured (this - neighbour) % 7, correct only for a neighbour BELOW.
  A middle has a neighbour ABOVE; a fifth up read as a fourth (class 3) and
  its parallel slipped the perfect-class veto. Oriented by is_above it reads
  as the fifth it is and is caught. This was THE bug behind the leaked
  parallels; the falsifiable fixture proves the unoriented path misses it.
- SOFT last knot (soft_last_window/pull), the single-voice analogue of
  solve_episode_pair's knot_soft_last: a free line's close deviates within a
  window (escalated 2->4->7) so the HARD solve closes cleanly instead of
  relaxing into a parallel.
- _pl_range_and_octave returns the re-anchored octave so the middle's base_pos
  and pl bounds share one frame (realising in a different octave than the
  bounds were measured against threw the voice an octave low, off-instrument).

The middle ALWAYS sounds: hard solve with soft-close escalation, then the
sanctioned D015 guaranteed-feasible relaxation as a never-yet-fired backstop.
NO rest and NO single-neighbour fallback â€” either reintroduces the dropped
voice's clash.

Bob (perceptual): the sinfonia's episodes now carry a third recorder line
instead of falling to a duet. It is a reactive inner voice (subordinate, not
co-equal â€” the named gap G1), but it sounds with the pair, not against it.
(Truthful consort timbres still pending: the .mid stamps harpsichord on every
channel â€” next.)

Chaz (architectural): +50 clean episode-middle notes (voice 1: 26 -> 76),
ZERO new errors. Outer pair byte-identical to before; the five two-voice
genres unchanged to the .note byte. The 12 remaining sinfonia errors are the
pre-existing ENTRY-placed middle's range breaches (bars 4-6), untouched â€” the
entry side, a separate fix. The +7 warnings are the reactive middle's soft
flaws (strong-beat dissonances priced-not-vetoed, an occasional crossing, an
exposed 2nd) â€” the T4 audition's B->A material. 99 solver+episode +
127 checker/driver/cadence/humanise tests green; validate.py green. Full
suite not run (standing convention) â€” flag runtests.cmd.

## 2026-06-23 (20:26) — Open v1.7 plan — Texture & Forces; archive v1.6

Opened v1.7 â€” the Texture & Forces cycle â€” superseding v1.6 (complete:
M0 ratified, Phase A bit-identical; its surface-variety levers #0061/#0058/
#0070 all closed wontfix, #0070 re-aimed: the blandness ceiling IS the
two-voice harpsichord duet, not its surface). v1.7 adopts the canonical
(Form x Texture x Forces x Idiom) decomposition normatively, converges the
two split lines (Forces/instruments on master; 3-voice Texture stranded on
cool-mccarthy, unmerged, 5 behind), and foresees four voices. Phases:
1 converge 3 voices on master (rebase + finish T1b layering/T2 cadence/
T3 checker via the A1 applicator/T4 gate); 2 Forces axis (#0074/#0075, the
Forces x Texture playability seam, the static binding object); 3 chordal
texture + never-all-attack rule; 4 first-class LeadSchedule (Form); 5 four
voices (C(4,2)=6 pairwise, approach-A/B becomes pressing). Carried debt:
humanisation validation/stochastic (v1.6 C2/C3) + Andante horizon (Phase D).
Archived v1_6_plan.md; updated CLAUDE.md to point at v1_7. validate.py green.

## 2026-06-23 (19:30) — Three-voice T1b sub-step 2 — frozen multi-voice solver context

Generalized episode_solver._find_path from a single existing_voice
(ExistingVoiceGrid) to a FROZEN MULTI-VOICE context: an ordered
tuple[FrozenNeighbour, ...]. Every hard veto (spacing ceiling, parallel-
perfect HC3, similar-leap HC6) and every soft pairwise term (motion, direct-
perfect, dissonance, spacing, interval-quality, voice-crossing) now folds
over all neighbours: a hard veto fires if ANY neighbour forbids the move;
soft costs sum each neighbour's contribution in tuple order. FrozenNeighbour
adds reg_off (neighbour.base_pos - solved.base_pos, #0059) so register costs
are measured in the solved voice's realised frame while pitch-class costs
stay anchor-independent. solve_episode_voice keeps existing_voice (lifted to
one reg_off==0 neighbour) and gains a mutually-exclusive frozen_neighbours.

Bob (perceptual): nothing to hear. Composition output is byte-identical
across all five two-voice genres AND the sinfonia (invention 32/314/1/4,
minuet 16/86/0, prelude 32/434/0/5, chaconne 32/161/0, sinfonia 32/234/12/3;
.note sha256 unchanged). Plumbing under the audible surface; the middle voice
is not layered until sub-step 3.

Chaz (architectural): the singular-context blind spot is closed at the DP
layer. The fold reduces to the exact legacy arithmetic, in the same float
order, for a one-neighbour reg_off==0 context, so two-voice is byte-identical
by construction, not by luck. Falsifiable fixture CheckFrozenMultiVoiceContext
rejects a middle line that parallels the NON-adjacent outer voice only when
both neighbours are in context; it caught a real parallel-check-previous
indexing slip (the #0023 pre-attack fallback) the solo-only suite could not
see. 59 solver + 96 episode unit tests green. No caller uses the multi-voice
path yet (sub-step 3 wires it), so the change is inert in composition.

Full pytest suite NOT run (standing convention); targeted episode + solver
suites green. Flagging it needs a runtests.cmd pass.

## 2026-06-23 (18:47) — Three-voice T1b step 1b: sinfonia composes end-to-end (3 voices)

T1b sub-step 1b (seam contract + outer-pair everywhere) DONE â€” the sinfonia
now COMPOSES END-TO-END as a three-voice piece (32 bars, 234 notes across
voices 0/1/2, playable .note/.mid).

The #0008 seam contract carries every present voice: driver._seam_vertical_at
(replaces _split_pair) anchors the common offset on the outer pair and samples
all voices sounding there. The renderer seam vetoes (_start_seam_for, end-seam
PairBoundary, pedal seam, follower end-seam, free-tail seam) are now defensive:
a veto needing a voice the adjacent section did not sound is skipped (no
vertical to parallel against). Two stray 2-voice idioms generalized:
_degrees_to_notes follower_v (derives the pair from spec.opening_octave) and
entry_planner development-entry cs_voice (opposite outer voice, guarded so an
interior lead never collides â€” was producing channel -1 when the tenor led).

All five 2-voice genres byte-identical: invention 32/314/1/4, minuet 16/86/0,
prelude 32/434/0, chaconne 32/161/0. validate.py green (73 findings).

The 12 remaining sinfonia errors are the UN-LAYERED middle voice clashing with
the outer pair (parallel_perfect/unprepared_dissonance/exposed_second/spacing/
voice_crossing) â€” episodes still render only the outer pair and the middle is
present only where entries placed it. Sub-step 3 (layer the middle voice
against the frozen pair) is the fix and the audible payoff. NOT yet auditioned
(premature until the middle is a proper continuous line).

## 2026-06-23 (18:24) — Three-voice T1b step 1: episode outer-pair generalization

T1b sub-step 1 (episode structural-pair generalization) DONE.

render_episode + episode_planner now agree the episode skeleton rides the
OUTER voice pair (top + bottom), with any interior voice layered separately
(not yet built). A _pair_other(v) = top+bottom-v abstraction replaces every
1 - leader_voice / != 1 / 1 - leader_voices[-1]; _figure_targets takes a
bass_voice param instead of testing voice==1; the planner alternates
lead_voice over {voice_count-1, 0} and assigns the two skeleton lines to
{lead, (voice_count-1)-lead}.

Byte-identical for the five two-voice genres BY CONSTRUCTION (every form
reduces to the old literal when voice_count==2). Verified: invention exact
at 32/314/1/4; minuet 16/86/0, prelude 32/434/0, chaconne 32/161/0 all
unchanged. The sinfonia now renders the outer pair and the break has moved
deeper, into the #0008 pairwise seam contract (driver _last_vertical_before
returns {0,1}); that and the middle-voice layer (sub-steps 1b/2/3) remain.

## 2026-06-23 (18:10) — Three-voice texture: T0+T1a (Forces axis + consort scoring)

Three-voice texture milestone opened (Texture axis, chosen over M4 sectional).
Operator rulings TV-1/TV-2/TV-3 (docs/Tier3_Design/three_voice_texture.md):
3 voices via sequential layering (approach B), voiced as a SAT recorder
consort â€” TV-3 amends charter GP-3 to reopen the Forces axis.

T0 (plumbing) DONE: new sinfonia genre + brief; voice_count threaded through
the imitative knob schema (inversion_distances per-additional-voice) and the
three genre-keyed bar tables in formal_planner. Cheap-reveal validated the
predicted break order exactly.

T1a (consort scoring) DONE: declarative Forces axis (A003) â€” genre `forces:`
list -> ResolvedBrief.forces (validated in brief_resolver) -> driver
scoring_from_forces() loads one monophonic instrument per voice, replacing
hard-coded harpsichord_scoring when forces is set. 2-voice genres (forces
absent) keep the harpsichord path byte-identical (invention smoke: 32 bars,
314 notes, 1 error â€” baseline unchanged). validate.py green.

T1b STARTED: entry-planner 2-voice gate relaxed to {2,3}; the exposition/
development/peroration layout is already N-voice-shaped. Traced to the real
critical path â€” render_episode renders a 2-line PairedSkeleton; the third
voice must be layered against the frozen pair (design recorded). NOT yet
built. Savepoint commit before the shared-renderer surgery.
## 2026-06-23 (15:52) — M3 chaconne — occasional ground-bass walk (operator steer)

Operator auditioned the M3 chaconnes (2026-06-23): "all good, the ground bass
is appropriate but a little occasional surprise would add life." Answered with
a sparse, computed ground-bass WALK in ground_renderer.py.

WHAT CHANGED
- The plain held-root ground stays the default. On a sparse subset of later
  full cycles (_bass_surprise_bars: first two cycles plain so the ear learns
  the ground, then every other full cycle decorates ONE bar, rotating which
  root-move it walks), the bass strikes a chord tone on beat 3 that leans
  toward the next bar's root.
- The DOWNBEAT stays the ground root, so harmony + recurrence are untouched
  (the ground still recurs intact -- verified: A3-D3-E3-A3 every cycle, walks
  only fill the bar's second half).
- The walk tone is rendered AFTER the melody and CHECKED against it (consonant,
  parallel-clean both sides of the beat, D013); falls back to the plain held
  root whenever nothing is safe -> can never add a fault (D008 + clean
  fallback). It is a rhythmic-architecture change to the bass voice, not a
  contour costume (the "surface variety is not real variety" steer).

All three keys re-render with ZERO hard faults (Am/Cm/Em). Am walks: bar 10
F3 (iv->V), bar 19 B3 (V->i), bar 25 C3 (i->iv) -- three connecting tones on
three different root-moves. 15 variation tests pass (added a falsifiable
surprise test: a static ground has one bass note/body bar; a walk-every-bar
bass is not "occasional"). gait/periodic suites green; validate.py OK.

BOB: after a couple of plain turns that fix the ground in the ear, the bass
now occasionally steps off the downbeat and leans into the next chord -- a
small forward tug that breaks the tread without unsettling it. Sparse enough
to stay a surprise, not a new ostinato. Whether 2-3 events per piece is the
right dose is the operator's ear to judge on the re-render.
CHAZ: the surprise is contained entirely in the bass pass of ground_renderer;
the model, the grid, the invariants and the melody are untouched. Safety comes
from ordering (melody first, bass checked against it) + a fallback to the held
root, so the walk is strictly additive and fault-free by construction. The
schedule is deterministic (A005), so the .note stays byte-reproducible.

## 2026-06-23 (15:30) — M3 — the variation/ground model (a minor chaconne)

M3 BUILT (genre_pluralism.md GP-2, the third model: figuration -> periodic ->
**variation/ground** -> sectional). genre `chaconne` -> composition_model
`variation`. Three files to audition: output/m3/chaconne_{Am,Cm,Em}_42.mid
(seed 42, humanised default render, one chaconne per key -- the minuet's
deterministic-from-context pattern). Design: docs/Tier3_Design/variation_probe.md.

WHAT WAS BUILT
- VariationModel (src/composition_model/variation.py), registered in the
  registry -- no orchestrator edits (the Â§11 promise holds for the 4th model).
- A closed four-bar ground i-iv-V-i (GROUND_DEGREES), tiled as whole cycles;
  the final cycle hands its closing V->i to the one structural PAC. Single-key
  spine (a ground is tonic-anchored); a chaconne is continuous, so exactly one
  cadence.
- ground_renderer.py: the bass STATES the ground (chord root, one note/bar,
  held -- bit-identical every cycle, the recurring substrate); the melody is
  the VARIATION (the gait's chord-tone walk reused, A002/A007) whose note
  budget per bar BUILDS across cycles (2->6), COMPUTED from the cycle index
  (D005), genre-owned. The ground is sacred, so the melody yields at parallels
  (threaded across cycle seams) and is register-capped to the spacing ceiling.
- validate_variation_invariants: ground-recurrence + continuity; ships 4
  falsifiable fixtures it rejects. 14 variation tests pass; periodic/figuration/
  gait/driver tests (48) still green; validate.py OK.

All three render with ZERO hard faults, zero warnings (Am/Cm/Em).

BOB (perceptual)
The ear should lock onto a slow minor tread that comes round again and again
-- the same four-bar bass (A-D-E-A in the Am take), seven times -- while the
right hand grows over it: first a bare two-note-per-bar outline, then three,
four, by the sixth turn a running line. That cumulative animation over a fixed
bass is the chaconne gesture, and it is here by construction, not by accident.
The close is satisfying on paper: the only chromatic colour in the piece, a
V-of-V, leans into the final dominant, and the leading tone resolves up to the
tonic in a full perfect cadence. The open question is purely a matter of
listening, and only the operator can answer it: under a stately one-note-
per-bar bass, does the two-voice texture sing, or does it sound thin -- a tune
and a plod rather than a duet? If thin, the fix is a more active ground bass
(a moving line inside the same fixed harmony), a surface lift, not a form
change. NEEDS THE OPERATOR'S EARS -- I judge structure, not taste.

CHAZ (architectural)
The model is the cleanest instance of the Â§11 registry promise so far: a new
subclass + one MODELS entry + one genre YAML + three GENRE_BARS dict rows, and
nothing in the resolver/planner/driver was touched. The Â§9 claim that
variation/ground is the most engine-native model is borne out -- the ground
needed no new harmonic machinery: it IS a FigurationSpec progression, and
plan_harmonic_grid lays the recurring substrate for free through the existing
figuration path. The one genuine new capability is the inverted voice-leading
discipline: the gait lets the bass adapt to the melody, but a ground bass
cannot move, so the melody carries the parallel-avoidance (D013, threaded
across cycle seams to survive the dominant-prep override) and the spacing
guard (the melody is capped under PIECE_MAX_SPACING_SEMITONES because the bass
cannot rise). Both are prevention at source (D008), no downstream repair.
Determinism holds (A005): density is a pure function of the cycle index, the
.note is byte-reproducible (deterministic test passes). DEBT: the closed
i-iv-V-i ground and the linear density ramp are the simplest credible choices;
seed-driven ground/contour variety is the analogue of the minuet's named
follow-up, deferred until the ear rules on the single deterministic instance.
## 2026-06-23 (15:58) — Minuet variety deepened to structure: harmony + rhythmic architecture

Operator verdict on the first variety cut: "technically different but all cut
from exactly the same harmonic and rhythmical model." Deepened the seed variety
from surface to STRUCTURE, two new per-piece axes on GaitVariant (planner-drawn
from content_rng, A005; stamped on every span):

HARMONY: one root-degree progression cycle drawn from GAIT_PROGRESSION_CYCLES
(descending fifths / galant I-V-vi / ascending step / plagal rocking /
submediant), fitted to span length and tonic-resolved at the close by
plan_figuration_progression(cycle=...). Two minuets in the same key now differ
in phrase harmony, still handing cleanly to the structural cadences. Prelude
keeps the default cycle (figuration model untouched).

RHYTHMIC ARCHITECTURE: the phrase is no longer one repeated cell â€” a PRIMARY and
a contrasting SECONDARY statement cell are arranged across the bars by a drawn
plan (GAIT_RHYTHM_PLANS: AAAA / AABA / ABAB / ABAA), last bar the cadence cell.
Both cells attack every strong beat, so the bass-consonance invariant holds.

THIRD LATENT DEFECT fixed at source: the within-gait parallel check compared the
new bass to the melody at the PREVIOUS bass's onset; once bars carry different
cells a weak melody note moves under the held bass between two bass attacks. The
check now uses the melody sounding just before the bass change (mel_just_before),
which also subsumes the earlier span-seam guard.

EVIDENCE: 12-key x 50-seed sweep (600 minuets) all hard-fault clean; gait
10 / periodic / figuration tests 44 passed; new falsifiable tests (harmony
varies by seed; phrase rhythm has internal contrast vs the all-primary plan).
Audition: output/minuet_variety/minuet_C_{1,2,3,5,7,11}.mid â€” distinct
progression AND rhythmic plan per seed.

NOTE: full pytest not run here (runtests.cmd) â€” flagged for the operator.

## 2026-06-23 (15:27) — Minuet seed-driven melodic variety + #0071 closed

Closed finding #0071 (cadence variety) â€” operator approved by ear; flipped
disposition to implemented with a Resolution section.

Built the M2 follow-up: seed-driven melodic variety for the minuet. The tune
was deterministic-from-context (one minuet per key); it now varies by seed.

WHAT: a per-piece GaitVariant (common/domain.py) â€” statement-motif rank,
cadence-cell rank, arch peak fraction + height. Drawn in the planner
(PeriodicModel.build_sections, content_rng salted by SEED_CONTENT_VARIANT_SALT;
A005 RNG-in-planner) and stamped on every span (a minuet keeps one recurring
motif). render_gait consumes it deterministically: ranks index modulo the live
candidate count (no illegal draw); the arch peak/height come from
GAIT_PEAK_FRACTION_CHOICES / GAIT_PEAK_STEPS_CHOICES. build_sections gained a
content_rng seam param across all three models (imitative/figuration ignore it).

TWO LATENT SEAM DEFECTS the variety sweep exposed and fixed at source:
1. The gait melody now follows the harmonic grid's PER-BAR local key, not the
   span's nominal key. A cadence's dominant-prep re-keys the span's final bar
   (grid tonicises the dominant a bar before the stamp); the melody used to
   sound the span key's degree there (F-natural under a tonicised G ->
   unwarranted_chromatic). D008/D013.
2. The gait bass is forced imperfect at BOTH span<->cadence seams against the
   melody pitch SOUNDING at the seam (the span's last note can be a weak note
   over the held last bass â€” a strong-beat-only guard missed it), so neither
   seam can complete a parallel perfect into the fixed cadence stamp.

EVIDENCE: 8-key x 40-seed sweep (320 minuets) all hard-fault clean; ratified
corpus (full.yaml seeds 42/3331) still clean; gait/periodic/figuration tests
43 passed. New falsifiable tests: melody varies by seed, seed-stable,
clean-across-seeds (the sweep), motif rank selects distinct cells.

AUDITION: output/minuet_variety/minuet_C_{1,3,5,10,14}.mid â€” same key, five
distinct motif cells + varying contour, for the operator's ear.

NOTE: full pytest suite not run here (runtests.cmd) â€” flagged for the operator.

## 2026-06-23 (14:34) — Canonical cadence engine (slot/strength/type/tells) — #0071

Goal (operator /goal): "in all generated pieces I hear the same cadences every
time ... devise and implement a canonical, universal, elegant cadence solution."
Implements the operator's design note docs/Tier3_Design/cadence_notes.md.

WHAT CHANGED (selection only; the renderer still stamps spec.template):
- New canonical policy: data/cadences/policy.yaml + src/cadence/cadence_policy.py
  (A003). Three axes: structure->slot (assign_slot), slot->(strength,type) by a
  seeded variant (cadence_for_slot), type+strength+metre->tells (cadence_tells)
  which select the realisation template (realise) from a per-type menu.
- cadence_planner: cadence_type_for + template_for REMOVED; plan_cadences and a
  shared build_cadence_spec drive every cadence through the policy. Seeded
  cadence_rng = Random(seed + SEED_CADENCE_VARIANT_SALT), threaded via
  formal_planner -> model.plan_spine (A005: RNG in planner, deterministic
  replay). periodic medial is now the DOUBLE-BAR slot (IAC/PAC by draw).
- New renderable PHRYGIAN type (minor iv6->V, 1 bar, bass (b)6->5 semitone):
  template, harmonic proto, invariant; renders checker-clean.
- Deferred (wired+traced): HEMIOLA tell metric reshape (grid-seam risk) and
  PLAGAL coda (piece-length change). EVADED/ELIDED = passing-mod demotion.
- Falsifiable validator: load_policy rejects 4 malformed-policy fixtures.
- Docs updated (cadence_planner.md, cadence_renderer.md, cadence_notes.md);
  finding #0071 documented, kept OPEN pending the ear.

VERIFICATION: targeted suites green (cadence_policy 12, cadence_renderer 18,
formal_planner, periodic, harmonic_planner); validate.py OK; Full/{13,42,3331}
fault-clean; cross-run deterministic per seed. Full pytest NOT run here â€” needs
runtests.cmd.

BOB (perceptual): The monotony is broken at the level that matters most â€” the
KIND of cadence now changes within a piece and between pieces. full/13 reads
IAC@17 -> deceptive@26 -> PAC@33; full/42 withholds twice (DC, DC) before the
close; Am/99 closes a major section authentically, evades at the Em peak, then
lands the home PAC. The deceptive at the tension peak is a real "refusal to
settle" the old all-PAC surface never gave. The minuet's double bar is no
longer a carbon copy of its final: seed 13 closes both perfectly but seed 3331
makes the double bar imperfect (IAC) against a brilliant trillata finish. The
final close itself varies â€” plain composta, doubled doppia, or trilled.
Caveats I can hear coming: in a 2-cadence piece the variant can still draw the
same realisation template twice (full/13 is composta+composta), so the type
contrast carries the variety, not the gesture; the suspension colour is a flat
7-6 everywhere because this corpus is Jv=-7 (PR-021, pre-existing, not this
change); and the hemiola I see flagged on the minuet is NOT yet audible (its
reshape is deferred). This needs a real audition of the humanised render before
I'll sign it off â€” I'm reading structure, not hearing timbre and feel.

CHAZ (architectural): Selection collapsed to one data-driven authority
(A002/A003): a single policy file and one pure-function module, consumed
identically by every composition_model through one build_cadence_spec. The
tension type-table and tension template-table are gone (D005: the cadence is
computed from slot/strength/tells + a budgeted seeded draw, not predefined per
genre). RNG sits in the planner and replays deterministically (A005);
engraving stays byte-reproducible per seed (verified). Blast radius was
contained â€” 8 files touched, the renderer untouched in its note-synthesis path
(it stamps whatever template the policy names). PHRYGIAN is wired end to end
(type set, proto, invariant, self-prepared guard, template) rather than
half-supported. The validator is falsifiable (4 rejected fixtures), satisfying
the finding's bar. Residual debts, all documented: the suspension VALUE still
flows from the legacy suspension_for(tension, Jv) rather than a policy-driven
tell value, so the tells model and the suspension field coexist at one seam;
hemiola realisation and the plagal coda are carried but not placed. None block
the variety win; all are named in cadence_notes.md and #0071.

## 2026-06-23 (13:30) — M2 Probe 2b -- the minuet gait + a de-plodded performance (successful)

The periodic model now ships a real minuet. Probe 2 (the gait) built and
ACCEPTED by ear ("a successful minuet"; le mieux est l'ennemi du bien).

THE GAIT (composition). New figuration/gait_renderer.py realises each
non-cadence span as a SINGABLE MELODY over a light bass, in 3/4, replacing
the prelude's figure-over-bass. The melody is a motif-rhythm walk arched
across the phrase: one recurring asymmetric cell (the tune, not a figure)
that attacks every strong beat, chord tones on the strong beats, steps
between, a peak near the phrase middle. The bass takes a chord tone on each
strong beat chosen CONSONANT below the melody and parallel-clean against it
(the figuration "bass adapts to the lead" idea, with consonance added so the
exposed two-part texture is fault-free where the first cut had strong-beat
4ths/tritones). Motif rhythm COMPUTED from the partition engine, not a table
(#0073). PeriodicModel.render_body calls it instead of render_figuration --
registry dispatch, no orchestrator edits. Minuet genre flips to 3/4.
Deterministic (A005). v1 tune is deterministic-from-context; seed-driven
melodic variety is a deliberate follow-up.

GENRE TEMPO (new feature). Tempo is now a genre-owned knob (like
humanisation_intensity): brief_resolver reads `tempo`, ResolvedBrief carries
tempo_bpm, compose() uses it unless the CLI overrides (--tempo). DEFAULT_TEMPO_BPM
moved to constants.py. The minuet carries 159 BPM.

THE PERFORMANCE (humanisation), de-plodded by operator ear over several rounds.
The bare minuet exposed that the performance layer plodded: expression was
invested in velocity (near-inaudible on a harpsichord) while timing/articulation
were uniform and too subtle to hear. What landed (global to harpsichord/baroque):
- Phrase tempo ARCH: timing._tempo_multiplier now eases to rubato_peak_position
  then relaxes (the breath the doc always described but the code did not do --
  it only had a late ritardando). The warmth knob.
- METRIC articulation: a new ArticulationProfile.metric_articulation -- weak
  beats lift, strong beats land (the dance bounce, not uniform detachment).
- SINGING melody: ArticulationProfile.melody_legato -- the melody voice connects
  (warmth) while the light default_gate keeps the bass crisp.
- Velocity: this soundfont DOES render velocity as dynamics, so the window was
  widened and the base (VOICE_VELOCITIES) lowered into the mid-range so quiet-
  vs-loud is apparent and the soft end opens; shaping coefficients raised.
- Shorter default gate (lighter touch); bigger agogic peak lean.

Tests: new gait_test.py (clean render = the consonance invariant; determinism;
the strong-beat-pulse motif, with a falsifier). humanisation merge test made
robust to coefficient tuning. periodic reprise test made metre-agnostic (it had
a 4/4 assumption the 3/4 flip exposed). 107 touched-area tests green; validate.py
OK. Full suite (runtests.cmd) NOT run -- flagged.

Bob (perceptual): a real minuet now -- a triple-time tune you can hum, a neighbour
motif arching to a peak and returning, the first half cadencing to the dominant
and the second restating then closing home. The performance dances: it breathes
(phrase arch), the melody sings over a light buoyant bass, strong beats land and
weak beats lift, and there is light and shade. No longer a beginner sight-reading.
Caveat: the tune is one minuet per key until seed-variety lands.

Chaz (architectural): the gait is a true surface peer -- render_body dispatches
to it with zero orchestrator edits, reusing the figuration octave/parallel/spelling
core. The performance work is the v1.6 C2/C3 territory reached early by ear, not
measurement -- the arch/articulation/legato are now real models, not near-zero
coefficients; the velocity finding (a wide, mid-anchored window) corrects the
"dynamics are wasted on harpsichord" assumption. The one debt: these were tuned
blind against one ear on one piece; a validation corpus (C2) would anchor them.

## 2026-06-23 (11:24) — M2 Probe 2a -- 3/4 cadence templates; Probe 1 ruled by ear

Re-auditioned M2 Probe 1 (binary form) per operator request, then opened
Probe 2 (the gait) staged 2a/2b.

PROBE 1 RULED BY EAR (operator, 2026-06-23). Re-rendered output/m2_probe1/
(minuet vs prelude vs full, seed 3331, C, binary form with the A A B B
repeats) to harpsichord WAV. Operator verdict: minuet and prelude use
"identical material, just shuffled differently -- close to identical"; only
full (imitative) is "completely different"; and the minuet is (correctly
noticed) still 4/4. So binary form ALONE, under an identical surface and
metre, does NOT read as a distinct genre -- the staging's flagged risk,
confirmed. Not a defect: the binary spine is correct and stays. The genre
lives in the gait, not the cadential skeleton (m2-periodic-state note).
Probe 1's question is answered "no"; work moves to the gait.

PROBE 2 STAGING. The gait bundles two new variables (triple metre + the
melody+accompaniment surface). To keep one coherent change at a time and
avoid throwaway work, staged:
- 2a (this commit): the 3/4 cadence templates the gait needs. cadenza_doppia
  and cadenza_trillata (the two a PAC selects by tension) plus cadenza_grande
  now carry 3/4 variants, re-barred from the 4/4 originals and the proven 3/4
  cadenza_composta. Verified parallel-clean (D013) across major/minor and
  with/without suspension, with a falsifying bad-3/4 fixture (bass doubles the
  soprano line) the same walk rejects.
- 2b (next): the metric-gait surface -- a phrased melody + accompaniment in
  3/4, COMPUTED not predefined (the #0073 lesson: reuse the singing-subject +
  rhythm-budget machinery; no bass_pattern table). The metre flips to 3/4
  THERE, with the surface.

WHY THE METRE FLIP IS HELD FOR 2b. Flipping the minuet to 3/4 now showed the
figure-over-bass surface does not transplant: its #0073 rhythm budget stalls
the bass in triple time (figuration_checker rejects it). Fixing a surface 2b
deletes is throwaway, so the minuet genre stays 4/4 until 2b swaps surface and
metre together. The minuet remains renderable (4/4) at this commit.

Chaz (architectural): 2a is pure cadence-library infra -- adds 3/4 keys to
three templates, no selection-logic change, 4/4 paths byte-unaffected. The
load+sum validation and the D013 parallel sweep both now cover 3/4. Bob: no
new audible artifact this commit (2a is infra; the minuet stays 4/4) -- the
audition comes with 2b's gait.

Tests: cadence_renderer_test 17 pass (incl. the 3/4 sweep + falsifier);
formal_planner/harmonic_planner/periodic/figuration 102 pass; validate.py OK
(73 findings). Full suite (runtests.cmd) NOT run -- flagged.

New: briefs/minuet_probe.yaml (audition brief). Touched: templates.yaml,
minuet.genre.yaml (comment only), periodic_probe.md, cadence_renderer_test.py.

## 2026-06-22 (23:26) — #0073 figuration rhythm: one computed engine, both voices

Retired the figuration rhythm TABLES (FIGURATION_FIGURE_RHYTHMS + the
blocky bass-rhythm constants + the cross-span cursor + the rejected
_walking_bass/_voice_bass_rhythm) and replaced them with one computed
budget realised through the subject generator's partition engine
(rhythm_enum) â€” A002/A007/D005. Operator decision: one engine, both
voices.

New figuration/rhythm_budget.py: soprano note count rises with the arc
(the lead holds a figure per section, denser into the cadence); the bass
takes the INVERSE band plus the bar's circle-of-fifths harmonic tension
and is chosen as the soprano's rhythmic COMPLEMENT
(score_rhythmic_complementarity, deterministic argmax â€” A005). The bass
pitch is a non-stalling walk over the engine's onsets (never re-strikes a
pitch). New figuration/figuration_checker.py rejects a uniform bass bar
or an unvaried multi-bar stretch (falsifiable, reject fixtures shipped);
wired as a post-render guard on the arpeggio family.

Result (seed 42): bass count 3-10 (sustains to semiquaver runs), 8
distinct bar rhythms over 26 bars, durations 1/16..1/2 incl. dotted,
bursts denser than the soprano where it thins, no uniform bar / no
unvaried stretch. 0 hard faults on seeds 42/3331; renders byte-
deterministic. 4 residual warnings are mid-phrase unprepared P4/tritone
(D012 downgrade), not hard faults. Closes on the operator's ear.

Bob (perceptual): the bass now has a rhythmic profile, not a crotchet
drone â€” it breathes on stable bars (held halves), runs semiquavers under
harmonic tension, and turns over faster than the soprano where the figure
thins. Soloed it traces a stepwise tune. Caveat for the ear: the soprano
figure repeats within a section (by design, the held lead) and a few
mid-phrase fourths are unprepared.

Chaz (architectural): the rhythm vocabulary is no longer data masquerading
as a table â€” both voices flow from one partition engine shared with the
subject generator, so the D005/A002 violation is closed at the root, not
patched. Variation is emergent (arc + harmonic tension + complement), not
enumerated. The one seam to watch: the bass's per-bar variation leans on
the harmonic-tension signal sweeping the descending-fifths progression; a
genre whose harmony sits still would lean harder on the soprano complement
and could re-approach a stretch â€” the guard would catch it.

NOTE: runtests.cmd still needs running (full suite). Pre-existing,
unrelated: rtsf/chromatic/panel_render.py builds FigurationSpec without
'progression' (fails on base commit too) â€” out of scope for #0073.

## 2026-06-22 (22:33) — Prelude bass: redesign attempt rejected; #0073 filed (compute, don't predefine)

Removed the rejected blocky bass acceleration (FIGURATION_BASS_RHYTHMS
semibreve->minim->crotchet by section, and FIGURATION_WALKING_BASS_SECTION).
The bass now walks every bar (the accepted S3c pitch logic) and its rhythm was
voiced from harmonic function + contour: run (passing quavers) on dominant /
pre-dominant bars, breathe (crotchets, merged sustains) on tonic bars. Clean
(0/0 both seeds), 23 figuration + 61 related tests green, validate OK.

Operator REJECTED it by ear: "the bass rhythm is static, bars of nothing but
crotchets... solo, it's just noodling. the bass must interact, a tune with
rhythm, occasionally faster than the soprano." The two temperaments tried
(drive on D vs D+PD) sounded identical. Root cause: deriving rhythm by
subdividing a stepwise scale-walk only fires on third-leaps, so bars default to
uniform crotchets.

Operator also flagged the deeper error (D005): the soprano FIGURATION_FIGURE_
RHYTHMS is a hard-coded table of bar patterns, and giving the bass the same
("add another 2 just in case") predefines variants instead of computing them.

Filed #0073 (high): the bass rhythm must be COMPUTED (from the soprano's rhythm
as its complement, the harmonic rhythm, contour/budget, the arc), not a table;
continuously varied, occasionally faster than the soprano, interacting, no
trading (#0072 stays deferred; operator chose soprano-stays-lead). The current
working-tree bass is committed as a waypoint; #0073 owns the real fix.

runtests.cmd (full suite) NOT run -- flagged.

## 2026-06-22 (22:12) — Operator ruling: A005 bounds the engraved music, not humanisation

Recorded the 2026-06-22 operator ruling and fixed the doc/comment drift it
exposes. A005 (RNG in planner, determinism in executor) governs everything
up to and including the engraved music â€” composition, the .note file, the
score must stay byte-reproducible. Performance is OOS; humanisation is the
one sanctioned exception, and because it sits past the engraving boundary
A005 does not reach it. Humanisation may therefore use a true render-time
RNG: a second render of the same piece differs, as a human performance
would (default fresh seed per render, log the seed so a take can be replayed,
pinning opt-in).

This supersedes the prior "planner-seeded replay is the only A005-legal
path" framing. The dropped Â§2.5 stochastic-drift and Â§3.5 touch-variation
models are now PERMITTED, not forbidden â€” still unbuilt and still gated on
C2 (add only if the deterministic layer reads as mechanically regular
against the Bach samples), but the legality blocker is removed.

No behaviour change. Touched: v1_6_plan.md (C3 rewritten + ruling), CLAUDE.md
(scoped the realisation-determinism rule), workflow/todo.md, humanisation.md
(status block + Â§5.1 profile comments), and the now-stale rationale in
src/humanisation/{__init__,timing,dynamics,engine,profile}.py.

## 2026-06-22 (21:45) — Repo-wide LF normalisation (B)

Followed the targeted EOL fix (A) with the full normalisation. `.gitattributes`
now declares `* text=auto` (all text -> LF in the blob) with explicit `binary`
rules for .mid/.png and the other non-text types so normalisation never touches
them. `git add --renormalize .` converted the 185 CRLF blobs + 4 mixed-ending
files (.gitignore, a test, two findings) to LF; the 593 already-LF files are
untouched. Verified across a sample of .py/.yaml/.md/.gitignore that every
staged change is EOL-only (HEAD-blob == staged-blob modulo CR) -- no content
edits. Binaries confirmed absent from the staged set.

runtests.cmd NOT run -- normalisation is line-ending-only and Python/YAML are
LF-native, but the breadth (50 .py restaged) warrants a suite run before the
next feature commit. Flagged.

## 2026-06-22 (21:43) — Line-ending fix: log.cmd writer + targeted .gitattributes

The activity-log head-edit kept fouling on CRLF/LF mismatch. Root cause: the
repo had no line-ending policy (core.autocrlf=false, no .gitattributes), so a
whole-file rewrite in Windows text mode silently flipped completed.md LF->CRLF
and the next exact-match prepend failed. Measured the repo: 76% LF blobs
(majority LF in every text type, incl. .cmd), so LF is the de-facto convention;
CRLF-everywhere would churn ~600 files and fight the LF-emitting tooling.

Fix (A), two layers:
- `.gitattributes` pins ONLY the files we prepend/edit -- workflow/completed.md
  and workflow/findings/*.md -- to `text eol=lf`. Both already LF in blob, so
  zero churn; the 27 intentionally-CRLF docs are left alone.
- `workflow/tools/log.py` + `log.cmd`: a newline-preserving prepend writer
  (mirrors todo.cmd). Reads bytes, detects the file's EOL, inserts the entry
  under the `# Completed` anchor, copies the tail verbatim -- nothing below the
  new entry is ever rewritten. Body on stdin (no shell-quoting); stamp auto.
- log_test.py: falsifiable checks (preserves LF, preserves CRLF, byte-verbatim
  tail, reflows a pasted LF body to the file EOL, rejects a non-anchor head).
- CLAUDE.md updated to make `log.cmd` the canonical path (this entry was
  written with it).

A repo-wide LF normalisation (B) follows as its own commit.

## 2026-06-22 (23:30) — Prelude S3c: the bass becomes a walking line

Operator: "just speeding up the bass is naive, it's just repeated notes over
the bar. After the minim bass run the bass should break into a real tune of
its own — one that if I listen to the bass solo, it would be meaningful. I
think this is walking bass?" Yes.

Built the walking bass (`_walking_bass`): from the crotchet section onward
(`FIGURATION_WALKING_BASS_SECTION`), the bass stops repeating one pitch and
becomes an independent line — one note per beat, departing the bar's anchor
and approaching the NEXT bar's anchor by step (lookahead to the next anchor).
**Strong beats take a chord tone** (consonant with the chord-tone figure, no
R015 strong-beat dissonance); **weak beats take a passing step** between them;
the final beat is the step approach, chosen so the figure-close-over-bass
vertical stays imperfect (the bar-line seam invariant). This is genuine
2-voice counterpoint, so every beat is generated **parallel-clean at source**
(`_walk_parallel` refuses any beat that would make a parallel perfect with the
figure — prevention, never a repair pass, per D008/D010), and kept inside the
no-crossing / spacing window below the figure.

The bass progression now caps at crotchets (semibreve → minim → crotchet
WALK): a quaver walk outran the available scale steps and stalled into the
repeated notes the operator rejected, so the walk lives at crotchet pace where
it stays melodic.

Pipeline (42, 3331): **0 errors / 0 warnings**. The bass walks real lines
(seed 42 bars 14-19: G F#-G-F#-E E-C-C-B C-D-E F#-G-A). harm_q 0.76 (the
walking texture's passing tones, not a fault). figuration + periodic green
(29). Residual: a bar too constrained for a clean step still repeats a note
(rare). Ear verdict PENDING. Remaining: the climax (dominant pedal + closing
cadenza) and S4 (applied dominants + ornaments).

## 2026-06-22 (22:45) — Prelude S3b: the bass gathers pace

Operator: "both bass lines are boring, no rhythm… the bass needs to gather
pace. Starting with semibreves, move on with minims, then crotchets and so
on so that the piece enrichens." Also: 3331 sounded like it repeated its
rhythm after the first cadence (the patterns don't repeat — flowing→running
— but both are busy semiquaver figures, so the change was inaudible).

Built the accelerating bass:
- `FIGURATION_BASS_RHYTHMS` — an ORDERED progression slow→fast: semibreve,
  minims, crotchets, quavers — replacing the single two-minim bass rhythm.
- Selected by the global section index, **clamped to the fastest** so the
  bass accelerates monotonically across the piece and never resets. The bass
  holds one voice-led pitch per bar (re-articulated faster), so the texture
  still parallel-clean (constant pitch → oblique against the figure).

This also differentiates the sections by BASS PACE, so the bar after each
cadence now sounds distinct even when the adjacent figure rhythms are
similar — the 3331 "repeat" perception.

Pipeline (42, 3331): **0 errors / 0 warnings**, harm_q 0.83. Bass attacks/bar
accelerate 1→2→4→8 across the sections (seed 42: semibreve 1-6, minims 7-11,
crotchets 14-19, quavers 20-30). figuration + periodic tests green (29). Ear
verdict PENDING. Remaining: the climax gestures (dominant pedal + closing
cadenza) and S4 colour (applied dominants + ornaments).

## 2026-06-22 (22:15) — Prelude S3a: a different figure rhythm per section

Operator audition of S1+S2 ("both quite good"), with a precise note: 3331's
6-bar opening span on one rhythm was "just right"; seed 42's 11-bar span on
one rhythm "had me nodding off"; and both restarted the SAME rhythm after the
cadence — "I was begging for a different rhythm after each cadence". Then:
"make sure each rhythm only appears once."

Built the sectional-rhythm half of S3:
- `FIGURATION_FIGURE_RHYTHMS` — a vocabulary of 8 distinct broken-chord bar
  rhythms (flowing / running semiquavers / dotted gallop / broad song /
  patter / sigh / rocking / Lombard snap), each opening on the peak and
  closing on role 0 (so the imperfect-endpoint parallel invariant holds for
  every pattern).
- `FIGURATION_PHRASE_BARS = 6`: a section holds one rhythm for at most 6 bars
  — a short span stays one rhythm, a long span changes partway (seed 42's
  11-bar span 1 now switches at bar 7).
- A **strictly-increasing global cursor** (`span_phrase_count` advances it
  between spans; within a span, `+ phrase_index`) so **no rhythm repeats in a
  piece** — hence a different rhythm after every cadence. Asserts (clear
  message) if a piece has more sections than the vocabulary.

Pipeline (seeds 42, 3331): **0 errors / 0 warnings**, harm_q 0.83. Both use
5 distinct rhythms, none repeated; seed 42 spans: flowing→running |cad|
dotted→broad |cad| patter; 3331's 6-bar span stays one rhythm. 8 patterns
give margin against longer preludes. figuration + periodic + harmonic +
progression tests green (54 + 29). Full suite via runtests.cmd (not yet run).
Ear verdict PENDING; remaining S3 (dominant pedal + closing cadenza) and S4
(applied dominants + ornaments) still queued.

## 2026-06-22 (21:30) — Prelude S2: the bass becomes a voice-led line

Operator ratified S1 ("it's excellent") and said proceed with S2-S4. S2:
the bass is no longer a re-articulated root — per bar it takes the chord
root or its 3rd (root / first inversion; the 6-4 second inversion is
excluded as an unstable special-function sonority), in the octave nearest
the previous bass, so it walks instead of leaping. A root bias
(`FIGURATION_BASS_ROOT_BIAS`) keeps the harmony's foundation — the bass
inverts only when an inversion is materially closer than the root —
so the line still clearly outlines the circle of fifths (seed 42:
C F B E A D G …) while smoothing where a root would lurch.

The S1 imperfect-endpoint parallel invariant is **generalised to the
inverted bass**: the figure's closing/low anchor is re-chosen each bar as
the lowest chord tone IMPERFECT above that bar's (possibly inverted) bass,
and a span's first bar brute-forces an imperfect, spacing-safe opening
voicing (`_span_open_voicing`) — so no bar boundary and no span<->cadence
seam can be a parallel perfect, and the >30-st spacing warnings an early
greedy bass produced are gone.

Pipeline (seeds 42, 3331): **0 errors / 0 warnings**; harm_q back to
0.85/0.86 (an early inversion-happy bass dropped it to 0.65 via 6-4 chords
— fixed by excluding 2nd inversion + the root bias). figuration_test +
periodic_test green (29). Ear verdict PENDING; S3 (arc: dominant pedal +
cadenza + sections) and S4 (applied dominants + ornaments) next.

## 2026-06-22 (20:30) — Prelude S1: the figure breathes (rhythm + emergent melody)

Operator, after the harmonic engine: *"the harmony moves nicely but it's
still just runs of arpeggios, not a prelude… I want a full prelude that Bach
would be proud of, all the bells and whistles — and rhythm, not just
semibreves and quavers."* Grounded the verdict in the notes: the figure
spelled each chord as a root-position arpeggio, identical shape every bar;
the bass leaped with the root (no line); no melody emerged (top = octave-
above-root, leaping with the harmony); two rhythmic values in the whole
piece. That is chord-spelling, not a prelude.

Opened design note **docs/Tier3_Design/prelude_full.md**: the figuration
model graduating from "spell each chord" to "compose a prelude", staged —
**S1 rhythm + emergent melody** (this), S2 voice-led moving bass, S3 arc
(dominant pedal + cadenza + sections), S4 colour (applied dominants) +
ornaments. Reuse inventory recorded (diminution vocabulary, episode
voice-leading solver, harmony helpers).

**S1 shipped.** `figuration_renderer._render_arpeggio_span` rewritten:
- Mixed-rhythm figure (`FIGURATION_FIGURE_RHYTHM`: quavers + semiquavers, a
  recurring broken-chord cell), replacing the uniform-quaver moto.
- Emergent stepwise melody: the figure's PEAK is the chord tone nearest the
  previous bar's peak (a top line that sings, vs the old octave-above-root).
- Bass re-articulates (`FIGURATION_BASS_RHYTHM`, two minims) instead of one
  semibreve.
- Parallel-clean by an IMPERFECT-ENDPOINT invariant (no per-bar guard): the
  figure opens a span on the 10th and closes EVERY bar on the THIRD — both
  imperfect above the bass — so no bar boundary and no span<->cadence seam
  can be a parallel PERFECT, whatever the (separately rendered) cadence
  notes are. Replaced an earlier boundary-guard attempt that could not see
  the cadence seam.
- `FIGURATION_FIGURE_OFFSETS` (the old uniform arpeggio) deleted.

Pipeline (seeds 42, 3331): **0 errors / 0 warnings** both. Five distinct
note values now (was two); the emergent melody steps (e.g. seed 42 peaks
E5→F5→…). harm_q 0.833/0.837. The chromatic family (Probe 2) path is
unchanged this stage.

**Bob:** the texture finally moves — a top line that steps and sings over a
pulsing bass and a mixed-rhythm broken chord, not one shape hammered in
even eighths. **Chaz:** still figure-over-bass with a per-bar-anchored bass
(no LINE yet) and one figure pattern; S2 (voice-led walking bass) and S3
(arc/pedal/cadenza) are where it becomes a real prelude. The
imperfect-endpoint invariant is the load-bearing idea — it makes a moving
top parallel-safe without threading the cadence into the renderer.

Tests: figuration_test + periodic_test green (29). Ear verdict on S1 PENDING;
S2-S4 queued. Full suite + validate.py: validate OK; full suite to run.

## 2026-06-22 (19:00) — Prelude: the through-composed harmonic engine (PD-5 answered)

Operator revisited the prelude: *"a nice series of arpeggios, but nowhere
near a real prelude."* Grounded the verdict in the trace — the harmonic
spine was `FIGURATION_PROGRESSION_DEGREES = (1,4,5,1)` cycled one chord per
bar, i.e. an I–IV–V–I ostinato. A loop is not a progression; a prelude's
identity is that its harmony is a journey. Operator ruling: build the
through-composed harmonic engine on the prelude (depth-first in appearance,
breadth-first in effect — it is the shared substrate the minuet and ground
both need; the prelude isolates it under the cleanest texture).

**Built (the deferred PD-5 decision, now answered).** The progression
source is a real composed functional progression, not a bar-loop:

- `planner/progression_planner.py` (new, shared): `plan_figuration_progression(span_bars)`
  emits a DESCENDING CIRCLE OF FIFTHS from the tonic (I IV vii iii vi ii V,
  wrapping to I) — the canonical prelude backbone — sized to the span and
  tonic-anchored at both ends (final bar → I; penultimate → V) so the
  sequence resolves home before the cadence stamp, with no V→IV
  retrogression into a self-prepared cadence (#0053). Pure function of span
  length (A005).
- `DESCENDING_FIFTHS_DEGREE_CYCLE = (1,4,7,3,6,2,5)` replaces the deleted
  `FIGURATION_PROGRESSION_DEGREES` in constants.py.
- `FigurationSpec.progression: tuple[int,...]` (one root degree per bar) —
  the model supplies the shape; `_figuration_spans` (shared by prelude AND
  the periodic/minuet model) fills it via `_span`.
- `harmonic_planner._figuration_bar_proto` reads `figuration.progression[idx]`
  instead of the loop; the `_resolve` dominant-upgrade gives the cycle's
  interior V→I arrivals their leading tones for free.

**Pipeline run (output/prelude_revisit/, seeds 42 & 3331, mechanical+humanised).**
Bar-by-bar harmony now moves every bar: span 1 (C) = I IV vii iii vi ii V I
IV V I (was I IV V I ×). Both seeds **0 errors / 0 warnings**. harm_q
0.803→0.772 (the cycle visits vii°/iii — the metric registering real motion,
not a fault); key_corr up 0.827→0.856. Handoff verified: bar 11 I (T) →
cadence bar 12 IV (PD), no retrogression.

**Bob:** the figure is unchanged but the floor now walks downhill through
the whole ring of chords and lands home, instead of rocking between three;
the piece travels. Two internal arrivals in the long span (bars 8, 11) may
read slightly sectional — flagged for the ear. **Chaz:** spine is now
model-supplied and through-composed, lives in the shared span builder so the
minuet inherits it; determinism and the #0053 contract preserved.

Sent both humanised .mid for audition. **Ear verdict pending.** Follow-on
levers if the ear wants more (not built): applied/secondary dominants inside
the sequence, voice-led inversions for a stepwise bass, a closing flourish
(prelude-only). Side-note filed: #0071 (cadences have no perceptible
variety — cross-cutting, medium).

Tests: figuration_test grows 3 falsifiable progression tests (rejects
0-bar span; asserts tonic-anchoring/resolution across 1–39 bars; asserts
descending-fifths body visiting degrees the old {I,IV,V} loop never reached
and not the tiled loop). figuration_test + periodic_test green (29 passed).
Full suite + validate.py: TO RUN (runtests.cmd).

## 2026-06-22 18:25 — Chromatic-planner generalisation: investigated, ruled premature

Operator question: could the four-layer chromatic_planner.md ideas (Rohrmeier
grammar, Tymoczko geometry, Schmidhuber/IDyOM selector, Farbood arc) be
generalised to improve the diatonic music? Ran three cheap deterministic
probes against the Bach sample corpus before committing to anything.

**Findings (diagnostic only, no engine change):**
- The Schmidhuber **learning-progress selector** has no discriminating power on
  surface note streams (interval/pc/duration) — it only means something on the
  grammar's T/PD/D *derivation* stream, which the diatonic models don't emit.
  So that idea is coupled to building the grammar, not a standalone win.
- A **Bach-distribution ruler** (per-piece KL to corpus) works and is stable:
  our diatonic inventions sit *inside* Bach's own leave-one-out spread on
  interval/pc (pitch surface is already in-idiom); the rtsf fantasias correctly
  read OUTSIDE.
- The monoculture (#0070) is an **inter-piece variety** question, not a
  per-piece one. Mean pairwise JS within our set vs within Bach (transposition-
  invariant features, so de-confounded): melodic-interval variety 0.64x Bach
  (mild), **rhythmic variety 0.13x Bach (severe)** — our pieces are nearly
  rhythmically identical to each other, and per-piece rhythm also diverges most
  from Bach. The measurable deficit is rhythm/figuration, which NONE of the
  chromatic-planner layers (all pitch/harmony) addresses.

**Operator ruling: premature optimisation.** No ear has called rhythm a defect;
the ratified next step (M2 Probe 2, the minuet gait) is itself the rhythmic-
identity work; and driving a generator toward a distributional target is the
project's named failure mode (chromatic_planner.md A.3/A.4). The ruler is kept
as a DIAGNOSTIC to confirm a heard defect later — never as an objective. No
target set, #0070 left as-is.

**Committed:** `tools/bach_ruler.py` (the consolidated ruler; per-piece KL +
inter-piece JS over interval/pc/duration vs the bachsamples corpus). The two
working probes were merged into this one self-contained tool; the
selector-falsification probe was a one-shot and discarded (its negative result
is recorded above). Tests: none touched (analysis tool, no engine change);
runtests.cmd not run this session — flag for the next engine-touching commit.

## 2026-06-22 — M2 Probe 1 fairness fix: binary repeats (the masked form, made audible)

Operator audition of the first Probe-1 render: minuet and prelude sounded
**identical**. Diagnosis (confirmed): the two share their first 54 notes
(bars 1–6 byte-identical) and both cadence at bar 8 — I held the figuration
surface *too* constant, the exact false-negative trap prelude_probe §3 warns
of ("the thing held constant must be the thing under test, and only that").
A continuous figuration surface has no phrasing/repeats, so the binary form
was masked: the medial cadence just read as one of the prelude's interior
cadences. The fix is the missing fairness ingredient, not a re-aim.

**Binary repeats (A004 performance).** The defining audible marker of binary
form is ‖: A :‖: B :‖ — each half heard twice. Added:
- `reprise_bars` model hook on the ABC (default `[]` = perform once; the
  through-composed imitative/figuration models inherit it). The periodic
  model returns its two halves `[(1, mid), (mid+1, N)]`.
- `_expand_reprises` in the driver: realises the repeats at MIDI-write time
  only. The .note (the composition), the checker and the scorer stay
  each-half-once; only the .mid sounds A A B B. Empty reprises = no-op, so
  the existing genres are byte-identical (hash unchanged) and their .mid is
  untouched.

Re-render (output/m2_probe1/): minuet .mid is now **32 performed bars** (16
composed × the two repeats), prelude unchanged at 30. The minuet is now
heard as 8 bars + the same 8 bars + a contrasting 8 + the same 8 — the
binary frame the prelude lacks. Awaiting re-audition.

Tests: periodic_test grows the reprise checks (expander realises A A B B,
periodic returns the halves, imitative/figuration return none, .mid is 2×
the .note span); suite green; existing-genre note hashes unchanged.

## 2026-06-22 — M2 Probe 1: the periodic (binary dance) model — the minuet form

Built the **periodic** composition_model on the registry rails, staged as
M1 was (one thing at a time). **Probe 1 introduces the binary symmetric
FORM only**, surface and metre held constant (4/4 figure-over-bass, the
prelude's texture) so the one audible variable is the form. See
`docs/Tier3_Design/periodic_probe.md`.

**Delivered:**
- `PeriodicModel` (`src/composition_model/periodic.py`), registered with no
  orchestrator edits — the refactor's dividend.
- A new `plan_spine` strategy seam (concrete default on the ABC =
  the shared `allocate_key_bars` + arc-driven `plan_cadences`, verified
  byte-identical for invention/full/fugue_2/prelude). The periodic model
  OVERRIDES it for binary motion: key journey `I → V(midpoint) → I` + two
  structural cadences (medial PAC in the dominant at `total_bars//2`, final
  PAC in the tonic). This is the genre_pluralism R1 model-defined-sections
  seam at the spine — the thing the M1 refactor did not yet expose.
- `validate_periodic_invariants` (falsifiable: rejects a medial cadence in
  the tonic, off-midpoint, or absent).
- `data/genres/minuet.genre.yaml` (periodic, 4/4, 16 bars even → symmetric
  halves). `minuet` bar geometry added to formal_planner.
- Tests: `periodic_test` (8) + the suite above (91 total in the touched set)
  green. validate.py clean.

**Pipeline run** (output/m2_probe1/, seed 3331, C): minuet vs prelude vs
full, all fault-free. minuet = 16 bars, medial PAC in **G** at bar 8, final
PAC in **C** at bar 16. The harmonic trace shows bars 7–8 are a real IV–V–I
in G (the dominant genuinely tonicised — a half-close, not a passing V),
bar 9 returns to C, final IV–V–I in C.

**Bob (perceptual):** The binary form has a clear audible spine. The piece
divides cleanly in two at bar 8 by a firm authentic cadence in the
dominant — the ear hears an arrival and a half-way "comma", then a restart
that works home to a final full stop in the tonic. That midpoint dominant
arrival + symmetric return is exactly the gesture that separates a dance's
binary frame from the prelude's open-ended wandering, which never strongly
arrives until the end. Caveat by ear: the SURFACE is still the prelude's
running figuration, so this will read as "a binary-framed figuration piece,"
not yet a minuet — there is no triple-time lilt and no phrased tune. Whether
the binary frame alone reads as a distinct *genre* (Probe 1's question) is
the operator's audition to rule; the structural ingredient is unambiguously
present. Hard-correctness: clean (0 errors), cadences land where the form
demands.

**Chaz (architectural):** The periodic model is a true peer of imitative
and figuration — registered by data, dispatched by the registry, zero
`if composition_model` in any orchestrator. The one real structural addition
is the `plan_spine` seam: the M1 refactor generalised resolve/plan/render
but left the *spine* (key allocation + cadence placement) computed upstream
of the strategy, which the binary midpoint cadence cannot express. Exposing
it as a default-preserving override is the correct, minimal generalisation
(R1 model-defined sections), and the byte-identical hash across the four
existing genres proves the default path is untouched. The surface reuse
(figuration renderer) is deliberate Probe-1 scope control, not coupling: the
periodic render_body is a separate method, free to diverge in Probe 2. Debt
surfaced and recorded, not hidden: 3/4 cadence templates are absent (the
cadence library is 4/4-only), which is why triple metre is Probe 2 — a
genuine gap the gait work must close.

## 2026-06-22 — composition_model strategy refactor (M2 step 1: clean rails before periodic)

genre_pluralism.md §11 staged the strategy refactor as the prerequisite to
model #2: the M1 prelude was wired branch-in-place (`is_imitative` /
`is_figuration` booleans through brief_resolver, formal_planner, driver),
which is the A001 violation §11 names. Converted it to **registry dispatch**
on `composition_model` before touching periodic, so the dividend (freeze the
working invention path behind the interface) lands once, not four times.

**Delivered** (see `docs/Tier3_Design/composition_model_registry.md`):
- New `src/composition_model/` package: `CompositionModel` ABC +
  `ModelKnobs` / `PlanSections` carriers (base.py), `ImitativeModel`,
  `FigurationModel`, and the `MODELS` registry + `get_model`.
- The three seams now dispatch: resolve (`resolve_knobs`,
  `prepare_exordium`, `journey_labels`, `emit_warnings`), plan
  (`build_sections`), render (`generate_pair`, `render_body`).
- Relocations to keep the import graph acyclic: plan invariants →
  `planner/plan_invariants.py` (formal_planner re-exports); `render_exordium`
  → `exordium/exordium_section.py`; L021 warning + imitative knob-vocabulary
  constants → `common/constants.py`. Three CLI-only `from brief.brief_resolver
  import resolve` imports (exordium_writer, subject_writer) made lazy.

**Verified behaviour-preserving by construction *and* by hash**: the composed
note stream (onset, pitch, duration, voice) is byte-identical pre/post across
`invention`, `full`, `fugue_2`, `prelude` (sha256 match, git-stash A/B). The
moved code is verbatim; render order is non-output-bearing because compose
re-sorts before writing and episodes still render last.

Tests: brief_resolver / formal_planner / figuration / driver (80) green;
new `composition_model_test` (4) pins the dispatch contract (unknown-model
rejection, keys==names, full-interface implementation). Full suite pending
out-of-band (runtests.cmd). validate.py: 70 findings valid.

Next: M2 proper — the periodic model + the minuet genre, landing as a third
strategy with no orchestrator edits.

## 2026-06-22 16:01 — chromatic planner: stasis veto (verbatim-bar fix)

Operator ear caught verbatim bar repetition (e.g. fantasia_C_42 bars 2-4 all
I/C). Cause: the grammar's prolongation bottoms into runs of identical adjacent
tonic regions, and the figure renderer draws the same arpeggio for the same
chord+key+octave -> byte-identical bars. Fix (planner-side; the shipped figure
renderer is untouched, D004): a dominating stasis penalty in the panel score
(`SELECTOR_STASIS_WEIGHT = 100`, effectively a lexicographic veto) counts
adjacent regions identical in (numeral, function, key); candidate pool widened
to 48 draws. All eight panels now render stasis-free (harmonic motion every
bar). Regression guard added (compose_test). rtsf/tests: 28 pass.

## 2026-06-22 15:53 — chromatic harmonic planner IMPLEMENTED (rtsf/, listenable .mid)

Implemented `docs/Tier3_Design/chromatic_planner.md` as a self-contained
package under `rtsf/` (operator instruction: "create a folder rtsf in the
root, put everything there"). The deliverable is a set of eight listenable
`.mid` fantasia panels in `rtsf/out/` (30-36 s each, harpsichord, 2 voices),
each with a mechanical `.note`, a `.trace`, and a `.json` provenance record
(seed + chosen derivation + score breakdown).

All four layers built as pure, typed modules, data-driven (A003), seeded in
the planner / deterministic in the executor (A005), reusing the shipped engine
through narrow seams (A007) and adding **nothing** to `src/`:

- **L1 Rohrmeier grammar** (`chromatic/grammar.py` + YAML productions): a
  seeded PCFG over T/PD/D within a key. Recursive tonicization is the chromatic
  engine — remoteness reached by stacked, individually-licensed local
  key-transforms (the chromaticism is the key journey; each chord is diatonic
  in its own key). Budget = exact bar span (every candidate fills the panel, so
  the reducibility comparison is fair and triviality cannot win). A locked
  `CAD` frame forces the home-key cadential close. Ships a falsifiable tree
  validator (rejects an unlicensed remote key jump).
- **L2 Tymoczko geometry** (`chromatic/geometry.py`): minimal-displacement
  orbifold voicer + per-adjacency `vl_cost`. Hard cap = impossibility guard
  (D008); the graded smoothness preference feeds the selector (§4.3).
  Falsifiable: a tritone leap (cost 6) is pruned at a tight cap, a fifth
  (cost 3) accepted.
- **L3 Schmidhuber selector** (`chromatic/selector.py`): `R(tree) = -log P`
  under the PCFG + `I(seq)`, an online variable-order IDyOM predictor measuring
  learning-progress. Falsifiable: cliché (constant) and noise (uniform) streams
  both score below a coherent-novel exemplar.
- **L4 Farbood arc** (`chromatic/arc.py`): realised harmonic-tension curve
  (remoteness + function, leaky-integrated) vs a planned dual-tension arch,
  scored by DTW. Falsifiable: a climax-aligned remoteness peak beats an
  early peak. Dual-tension arc kept local (`PlannedArc`), not retrofitted onto
  `DramaturgicArc` (§8: that widening is an architecture gap to file).
- **§7 compose** (`chromatic/compose.py`): generate-and-select over K seeded
  coherent candidates; `score = -αR + βI - λ·arc - γ·vl`.
- **render** (`chromatic/panel_render.py`): the chosen skeleton → `HarmonicGrid`
  + `FigurationSpec` spans → `.mid` through the shipped figure-over-bass
  renderer (D004) + humanisation + MIDI writer. Nothing downstream changed.

Weights calibrated (the probe-loop / ear role, §5.2/§10) so the arc dramaturgy
leads: the selected panels leave home, reach a remote region (Ab, Db, Gb, Eb,
chromatic mediants) at the climax, and return home to a clean IV-V-I.

Tests: `rtsf/tests/` — 27 pass, including the four §10 falsifiable fixtures.
The package is isolated from `src/`, so the main suite is unaffected by
construction (full suite flagged for the operator, not run here).

**Bob → Chaz checkpoint:** Bob — the harmonic journey reads as intentional
(leaves home, darkens to the flat side, returns and cadences); the surface is
rhythmically uniform (unbroken eighths, one figure/chord per bar, static bass),
the gait of a study not a free fantasia. Chaz — the journey is the planner
(grammar + arc-fit + locked home cadence), working as designed; the uniformity
is the shipped figuration renderer (one region = one bar in `build_grid`; fixed
arpeggio at a constant subdivision), a surface concern the design explicitly
hands to the figure renderer (D004), not a planner defect.

## 2026-06-22 — chromatic harmonic planner design note (the M4 fantasia synthesis)

Filed `docs/Tier3_Design/chromatic_planner.md` — an exploratory,
non-normative design note for the chromatic harmonic planner, the hardest
component of the M4 sectional/fantasia model (fantasia_notes.md §3.1).

The note's spine is a **paradigm flip**: stop trying to *detect*
intentionality in a chord succession (bottom-up search + post-hoc score,
which is unsolved) and instead *guarantee* it by **top-down derivation**.
Intentional ⟺ reduces ⟺ admits a short derivation. Four published layers
compose: **Rohrmeier grammar** (coherence by construction — and it
sidesteps the corpus postmortem because the grammar is authored, not
learned), **Tymoczko orbifold geometry** (transition smoothness as a
measurable path length), **Schmidhuber compression-progress** (which
derivation is *interesting* — the inverted-U, operationalised via the
IDyOM information-content proxy), and **Farbood tension** (the validated
arc the derivation must hit, via DTW fit).

Records the explored-and-dropped path (Appendix A): free graph walk,
TPS-as-objective, max-structure, the learned reward model, corpus
structure-learning — all bottom-up. Ships implementation-grade schemas
(Appendix B). The two curated chromatic edges sketched in discussion
(`cm_flat6`, `dim7_pivot_tritone`) reappear as grammar **leaf
productions**, now licensed by a structural parent so they cannot fire
context-free. No code; design only. Sits downstream of the genre order
(GP-2): figuration → periodic → variation/ground → **sectional (M4)**.

## 2026-06-22 18:30 WEST — #0070 re-aimed (wontfix): chromatic character lives in the figuration model, not invention episodes

The "finish #0070" branch (prelude_probe.md §9, PD-3) was built end to end —
the head→family episode figure steer, a chromatic figure family, and finally a
solver chromatic-passing channel — and auditioned A/B (chromatic-head vs
triadic-head invention, A minor / Klage, same seed). **The operator's ear ruled
it does not change character; #0070 is wontfix, re-aimed.** All experimental
code was reverted (working tree clean); only the finding, this log, and
prelude_probe.md §9 record the outcome.

**What was tried (and why each failed):**
1. Family descriptor + `archetype → family` steer (laws-clean, A005). Inert on
   the scalar/triadic axis: figure family is gap-GEOMETRY-bound (short gaps ⇒
   leaps, long gaps ⇒ runs), so a scalar head and a triadic head render
   identically — the head cannot override geometry.
2. The chromatic axis is the only geometry-independent one. Post-solve
   inflection produced WRONG notes (the chromatic tone leaps to the arrival
   instead of resolving by step; and verticals it never priced). Step-resolving
   neighbours only → clean but ≈1 chromatic tone per piece (too faint).
3. A real solver change (chromatic-passing channel exempting the anti-stasis
   veto so a passing tone may share a neighbour's pitch level, priced as a
   step) placed dense passing tones — but they leap in/out in the bass and at
   register boundaries (co-equal counterpoint moves both voices), reading as
   wrong notes; gated to the upper voice it went sparse again.

**The architectural finding (the re-aim).** Probe 2 proved figure-idiom drives
character — but in the prelude's **figure-over-bass** texture, where a held bass
keeps the chromatic upper line clean by construction (oblique motion, no leap,
no clash). It does NOT transplant to the invention's two co-equal moving
voices. So audible chromatic character is a property of the figuration
`composition_model`, not of invention episodes; invention blandness is a
genre-pluralism question (a chromatic-charactered keyboard piece *is* a
prelude), pursued via genre_pluralism.md — not by chromaticising episodes.

**Bob (perceptual — the only verdict that mattered):** chromatic-head and
triadic-head inventions did not sound different in character; the chromatic
inflections read as occasional wrong/harsh notes (a leaning tone that leaps
away, a clash against the moving partner), not as colour. The prelude's
chromatic family, by contrast, sounds like character — that texture is the
difference. Operator ear, decisive.

**Chaz (architectural — diagnosis only):** the seam was clean to build (a data
descriptor, one ranking key, an optional solver channel threaded planner→
executor, no RNG, non-chromatic pieces byte-identical). The wall is not the
wiring but the texture: a chromatic passing tone requires stepwise approach AND
departure AND an undisturbed vertical; co-equal two-voice counterpoint supplies
none reliably, whereas figure-over-bass supplies all three. The constraint is
in the composition_model, exactly where genre_pluralism.md places it.

**Disposition:** #0070 → `wontfix` with `## Resolution`. Working tree reverted
to master state; no code shipped. validate.py clean.

## 2026-06-22 13:01 WEST — Probe 2: the #0070 idiom test (chromatic vs arpeggio figure families)

Probe 1 having passed (the prelude reads as a distinct genre), the gate
(prelude_probe.md §9, PD-3) fired Probe 2: hold the prelude form constant,
vary ONLY the figure family, and ask by ear whether figure-idiom drives
character. Operator ruled (2026-06-22) for the spec-faithful **chromatic vs
arpeggio** contrast (§5.2), which required amending a Tier-1 law.

**Built:**
- **Figure-family lock (A005-clean).** `figure_family` brief/genre field
  ("arpeggio" | "chromatic"), validated in `brief_resolver`, on
  `ResolvedBrief`, threaded driver → `render_figuration`. A static per-piece
  choice replayed in the executor — no RNG in realisation. Default "arpeggio"
  (Probe-1 output byte-identical).
- **The chromatic family** (`figuration_renderer._render_chromatic_span`):
  each weak eighth is the chromatic LOWER NEIGHBOUR of the next chord tone
  (a semitone below, resolving up), chord tones on strong/landing beats.
  Final MIDI computed inline (`_spell_chord_tone` for warranted leading tones)
  so the explicit chromatic neighbours bypass spell_lines. The fifth's
  neighbour is reliably out-of-key (F# under G in C, C# under D in G), so the
  surface is genuinely chromatic, not scalar-vs-triadic.
- **Tier-1 warrant amendment (L010, figural).** `piece_checker.
  _check_chromatic_warrant` now licenses a BRIEF chromatic tone
  (≤ FIGURAL_CHROMATIC_MAX_DURATION = 1/4) that steps by a semitone to a
  harmonically-licit pitch in the adjacent same-voice note (a chromatic
  passing tone / neighbour). A sustained chromatic note still needs the
  harmonic warrant. laws.md L010 amended in the same commit.

**Tests:** `tests/figuration_test.py` now 16 (added: warrant licenses a
figural passing tone; REJECTS a leap-isolated chromatic; REJECTS a sustained
chromatic — the duration cap bites; figure_family validated; chromatic
prelude faultless AND sounds out-of-key pcs the arpeggio never does; default
== arpeggio). Regression: piece_checker + brief_resolver + formal/harmonic
125/125 green. validate.py clean. **Full suite (`runtests.cmd`) NOT run —
left for the operator.**

**Pipeline A/B (same brief Full/3331, C, 34 bars, harpsichord/baroque):**
`output/prelude_probe2/{arpeggio,chromatic}/prelude_C_3331.{note,mid,trace}`.
Both **0 errors, 0 warnings**, 286 notes. Deterministic.

### Bob → Chaz checkpoint

**Bob (perceptual, .note/.trace — high confidence on the visible data; the
character verdict is the operator's ear):**
Same skeleton in both: a hand spinning a figure each bar over a slow tread of
bass, I–IV–V–I, out to the dominant and home. But the surface is repainted.
The arpeggio version steps cleanly through the chord — E, G, C, G — open air
between the notes. The chromatic version slides into every arrival from a
semitone below: E, *F‑sharp*, G, then *B*, C; in the dominant bars it leans
through *C‑sharp* onto D and *F‑sharp* onto G. Every chord tone is now
approached by a little half‑step sigh, so the line reads as oiled, sinuous,
faintly aching where the plain arpeggio read as bright and square. It is the
same harmony and the same shape wearing a different skin. Whether the ear
hears that skin as a *different character* — enough to say figure‑idiom drives
the affect, and so settle #0070 — is the call I leave to the audition. What I
can report: the chromatic inflections are real out‑of‑key notes, not a busier
diatonic line, and the close is as clean as the arpeggio (no clashes).

**Chaz (architectural, disjoint vocabulary):**
Bob says "the chromatic version slides in from a semitone below every arrival."
Cause: `_render_chromatic_span` emits `FIGURATION_CHROMATIC_PATTERN` — weak
eighths carry `chord_tone - 1` semitone, strong/landing eighths the chord tone;
the family is selected by `brief.figure_family` (the deterministic lock) routed
driver → `render_figuration`. Bob says "real out-of-key notes, but the close is
clean (no faults)." Cause: each neighbour resolves by +1 semitone to a licit
chord tone, so `_check_chromatic_warrant`'s amended figural clause licenses it
(brief + semitone-to-licit); neighbours sit on weak beats, so the strong-beat
dissonance check never fires — 0 errors, 0 warnings. Bob says "same harmony and
shape." Cause: identical grid and `FigurationSpec` placement; only the upper
voice's per-eighth pitch generation differs by family. The arpeggio path is
untouched (still spell_lines) — `default == arpeggio` byte-identical, so Probe 1
is preserved. No unwired mechanism reused; the chromatic family + the L010
figural warrant are the new #0070 machinery the spec named.

**OPERATOR VERDICT (2026-06-22): PROBE 2 PASSES.** Audition: "probe 2 is
perfect, anna magdalena would love it" — the chromatic and arpeggio preludes
sound *different in character* (and idiomatic). **Figure-idiom drives
perceived character.**

**#0070 IS RATIFIED AND UNBLOCKED.** The blandness thesis is confirmed: the
audible character lives in the figure idiom, so steering the invention's
episode figuration by the head's archetype is worth building. Most of the
machinery now exists and is proven (the figure-family descriptor concept, a
chromatic exemplar, the deterministic family lock, the L010 figural-chromatic
warrant). **Next: finish #0070** — the head→family figure steer in the
invention episodes (the subject's head archetype biases the episode figure
family so distinctive heads become audible). The genre_pluralism §11.2
strategy refactor is the other now-unblocked path (before model #2, periodic).

## 2026-06-22 12:20 WEST — Probe 1: the figuration (prelude) composition_model, branch-in-place

First non-imitative `composition_model` shipped (prelude_probe.md, PD-1 GO).
Form-only probe: an all-figuration prelude (ZERO subject entries) on the same
brief/seed as a `full` invention, for an A/B by the operator's ear. **Not the
#0070 idiom test (Probe 2); #0070 untouched and still gated.**

**Built (branch-in-place, the three coupled seams + one new generator):**
- `composition_model` plumbed: `ResolvedBrief.composition_model` (default
  "imitative"), read + validated in `brief_resolver`. New
  `data/genres/prelude.genre.yaml` (`figuration`, 2-voice, 4/4, I→V→I plan).
- `brief_resolver`: imitative knobs (subject_length_bars / inversion_distances
  / stretto / opening_degree / codetta / archetype_bias / development_journey_*)
  gated on the model — figuration omits them, gets inert defaults; the
  exposition/answer journey framing is replaced by a tonic-framed plan; the
  exordium recipe is not loaded.
- `domain`: new `FigurationSpec` (placement only — no skeleton) +
  `FormalPlan.figurations`.
- `formal_planner`: figuration branch (no pair, no entries) — `_figuration_spans`
  (non-cadence runs, split at key boundaries) + `validate_figuration_invariants`
  (coverage / non-overlap / last-PAC; entry-coverage family dropped). Shared
  cadence checks factored into `_validate_cadence_invariants`.
- `harmonic_planner` (FAIRNESS FIX §4.4): `_figuration_bar_proto` builds the
  grid from a fixed cadential progression (`FIGURATION_PROGRESSION_DEGREES`
  = I-IV-V-I, cycled) — NOT `_episode_bar_proto`'s transposition sequence
  (#0061). `_apply_dominant_prep` extended to figuration owners (V before
  cadences, V/V→V at the close). `pair` made optional.
- NEW `figuration/figuration_renderer.py` (FAIRNESS FIX §4.5): figure-over-bass
  texture — upper voice arpeggiates one generic broken chord per bar
  (`FIGURATION_FIGURE_OFFSETS`, opens on the third), lower voice holds the
  chord root. RNG-free (A005); grid-spelled like the other renderers.
- `driver.compose()`: figuration branch — skip generate/exordium/entries,
  render cadences + figuration body. `_plan_sections` + `tracer` learn the
  figuration section.

**Tests:** `tests/figuration_test.py` (10, all green) — falsifiable: the
figuration invariants reject gap/overlap/non-PAC; the *imitative* invariants
reject an entry-less plan (the figuration model genuinely needs its own set);
the knob gate relaxes for figuration AND still bites for imitative (tmp-genre
fixtures). Targeted regression: brief_resolver/formal_planner/harmonic_planner
77/77 green. `validate.py` clean. **Full suite (`runtests.cmd`) NOT run — left
for the operator per standing preference.**

**Pipeline run (A/B, same brief Full/3331, C, 34 bars, harpsichord/baroque):**
`output/prelude_probe/{prelude,full}_C_3331.{note,mid,trace}`. prelude: 286
notes, **0 errors, 0 warnings**. full: 345 notes, 0 errors, 7 warnings.
Deterministic (recompose byte-identical).

### Bob → Chaz checkpoint

**Bob (perceptual, .note/.trace data — high confidence on the visible data;
the genre verdict is the operator's ear, not mine):**
The prelude opens with a single hand spinning a broken chord — E G C G, up
and back, in unbroken quavers — while the other hand sets down one low note a
bar and lets it ring: C, then F, then G beneath it. There is no tune to speak
of and nothing answers anything; it is one continuous figured surface over a
slow tread of bass. The harmony walks somewhere and comes home — I, IV, V, I
each four bars, out to the dominant for a central stretch (the figure simply
re-spells onto G), then back — and it leans hard onto a dominant just before
each close. Set beside the `full` on the same seed, that one states a shaped
melodic idea up front and hands it between the voices with answers and busy
counterpoint. The two surfaces could not be more unalike to the eye: a
moto-perpetuo arpeggiation versus a subject-and-answer weave. Whether the ear
hears *two genres* and not merely "the same machine with the tune deleted" is
the one call I will not make for you — that is the audition. What I can say
with confidence: this is NOT the aimless ascending sequence the fairness
argument warned of; the bass has direction and a home. Clean throughout — no
clashes, no flagged faults in the figured body.

**Chaz (architectural, disjoint vocabulary):**
Bob says "one continuous figured surface, no answering." Cause: the driver
takes the `composition_model == "figuration"` branch — `generate()` and the
exordium/entry renderers are not called; `plan.entries`/`plan.episodes` are
empty by construction (`formal_planner` figuration branch). Location:
`driver.compose`, `formal_planner.plan`. Bob says "the harmony walks and comes
home, not an aimless climb." Cause: the figuration bars draw their root from
`FIGURATION_PROGRESSION_DEGREES` via `harmonic_planner._figuration_bar_proto`,
not from `_episode_bar_proto`'s `transposition_interval * repetition` sequence;
`_apply_dominant_prep` supplies the pre-cadence V. This is the §4.4 fairness
fix — the form-test cannot return a false negative on the harmony's account.
Bob says "broken chord, opens E G C — the third, not the root." Cause:
`figuration_renderer` arpeggiates `FIGURATION_FIGURE_OFFSETS = (2,4,7,4)` above
the slot root; the held bass is a single per-bar root note. The third-opening
keeps consecutive downbeats parallel thirds and the static bass forces oblique
motion — the parallel-perfect count is 0 by construction, confirmed by the
checker (0 faults). No unwired mechanism reused; the new content generator is
the one genuinely new capability the §11 audit named.

**OPERATOR VERDICT (2026-06-22): PROBE 1 PASSES.** Audition: `prelude_C_3331`
is "wildly different" to `full_C_3331` — reads as a different genre, not merely
different notes — and "faultless, a little repetitive." The repetition is the
two deliberately-minimal Probe-1 choices held constant to isolate form: one
generic figure shape per bar (figure-family variety = Probe 2 / most of #0070)
and the identical I-IV-V-I cycle (harmonic monotony = #0061). Both are
downstream targets, not Probe-1 defects.

**GATE OPENS (prelude_probe.md §9, PD-3): Probe 2 fires** — the #0070 idiom
adjudicator (hold the Probe-1 prelude form constant; vary ONLY the figure
family: a chromatic exemplar vs an arpeggio family, same brief). A Probe-2
pass ratifies the #0070 fix as worth building; a fail re-aims #0070.

## 2026-06-22 13:25 — #0058: diagnosis corrected (stale seam framing); recommend deferral to #0070

Re-ran the seed-200 repro: fault 10.4 (parallel octaves 79/67->76/64) is now
at offsets 9.375->9.75 INSIDE "Episode bars 7-12 C" (mid-episode), NOT at a
last-rep -> free-tail seam as the 2026-06-19 re-scope assumed (the episode
structure drifted under it). Built a seam veto to that spec; it never fired
(wrong location) and was reverted uncommitted. The offending E5 is a sub-beat
figuration fill across a voice-0 rest — the same #0023/#0028 / #0062-episode
realised-pitch leak; the only true prevention is rest-aware previous-attack
tracking in the core joint-solve parallel guard, a risky change to the hot
path for a LOW-severity single non-accepted seed that is already DETECTED
(error 10.4). Recommend deferring the prevention into the #0070 figuration
rebuild (as #0062-episode was). Finding diagnosis updated; disposition left
`open` pending operator decision (defer/wontfix). No code committed.

## 2026-06-22 13:20 — #0068: lab knob help derived from MANUAL.md (one source of truth)

The lab hover-help (`desc`) was hand-duplicated in `manifest.yaml` and had
drifted — six knobs wrong/blank against `MANUAL.md`. Now derived at
manifest-build time from the manual (A007).

- `MANUAL.md`: 120 invisible `<!-- knob: <file>::<key> -->` anchors, one per
  template id, each before the paragraph it documents; templated affect/genre
  ids use `{affect}`/`{genre}`; per-element lists (step_costs.N, *_weights.N,
  .points) anchor every element to the one list paragraph.
- `lab_core.py`: `parse_manual()` + `resolve_desc()` (+ `_template_id`,
  `_strip_markdown`); all three `desc` emit sites in `build_manifest` (curated,
  scan, curve) resolve from the manual; dead `scan_docs` plumbing removed.
- `manifest.yaml`: removed 61 `desc:`, 2 `scan_desc:`, 5 `scan_docs:`;
  structure (labels/ranges/scan flags/`note`/cross-file `file:`) kept.
- `tests/lab_manual_help_test.py`: the four required validators + parser-level
  negative fixtures (missing anchor, duplicate anchor, empty paragraph,
  placeholder/blank, and the four-mislabel "weight vector" guard).

Built by a subagent against the finding spec; I independently verified:
across all 9 affects × 3 genres (178 unique ids) every emitted knob resolves
to exactly one non-empty paragraph; the four mislabels
(`reject_crossed_minor_second`, three `line_span_*`) and the two previously
blank (`leading_tone_bonus`, `figure_target_cost`) now read correctly. Two
knobs had NO manual prose at all (`melodic_tritone_penalty` — migrated from its
retired manifest desc; `gesture_mode_congruence_weight` — a latent fifth
mislabel, paragraph authored from sg_constants/kopfmotiv); both flagged for
operator copy review.

## 2026-06-22 12:10 — #0062: WONTFIX the prevention; detection is the standing contract

After Bob validated the melodic-tritone lever (armed 100/200 over the three M0
seeds), the operator ruled "fix or wontfix." Bob's finding: the lever is
correct and safe (only seed 42 moves, only bar 8, a real exposed-tritone
smoothed `B3-F4-C4`->`B3-C4-B3`; 13/3331 byte-identical) but it is the WRONG
tool for the originating clang — bar 16's `C5->F#5` tritone resolves by step
(idiomatic, term correctly silent), and the bar-17 clang the ear caught is an
octave-displaced fill, a separate unbuilt lever. "Fixing" means a THIRD
mechanism for a single seed-specific weak-beat clang that is already DETECTED
(`exposed_second` warns -> reject the seed). With the operator no longer able
to fault the music by ear, the only driver for the third lever is gone, and
the octave-displaced fill belongs to the #0070 figuration rebuild anyway.
Flipped #0062 to `wontfix`. Kept (not reverted): the detection guard and the
zeroed melodic-tritone lever.

## 2026-06-22 11:30 — #0062/#0063: exposed-melodic-tritone lever, wire-but-zeroed in both cost paths

Built the melodic-tritone lever the #0062 (2026-06-20) update specified.
`melodic_tritone_penalty(...)` in `episode_solver.py` surcharges an EXPOSED
melodic tritone — a direct 4<->7 (major) / 2<->6 (minor) leap of a fourth or
fifth left by leap, not resolved by step; filled / step-resolved / compound
tritones pay nothing. Wired into BOTH melodic-cost paths (`_find_path` solo
DP, guarded on the hoisted weight; `_voice_melodic_cost` pair/follower, with
`pp_deg`/`pv_deg`/`mode` threaded in). This is the fix for the
single-cost-path inertness that got the prior attempts reverted.

**Files:** `src/episode/episode_solver.py` (shared helper; both paths; config
field), `data/episode/solver_config.yaml` (`melodic_tritone_penalty: 0.0`,
wire-but-zeroed), `tools/lab/manifest.yaml` (lab knob in `solver · melody`),
`tests/episode_melodic_tritone_test.py` (7 falsifiable fixtures).

**Pipeline (armability proof, the bar the prior attempts failed):** armed at
100 in both paths, `full` seed 42 re-composes with 6 changed note lines (the
leader-only attempt was byte-identical at weight 200). At the shipped 0.0 the
output is byte-identical to the pre-wiring `full` seed 42 — inert when off,
liked seeds untouched.

**Bob (perceptual):** nothing to audition yet — the term ships at 0.0, so the
corpus sounds exactly as before. The lever exists for the operator to arm in
the lab and listen for the exposed-tritone clang (seed 42's weak-beat seconds)
softening without the liked seeds (13/3331) going stiff.

**Chaz (architectural):** the term lives in the layer that owns the realised
melodic surface, in BOTH cost paths, so it is no longer single-path-inert
(the diagnosed failure of the two prior reverts). Determinism holds (A005);
the hot DP loop is unaffected when zeroed (weight-guarded). DRY: one shared
helper, not two copies. Stays wire-but-zeroed per the no-default-without-
audition rule — disposition `open`, closes only on a lab audition. The second
lever (octave-displacement figure-target pull) is not yet built.

## 2026-06-22 10:51 — #0069: episode joint solve no longer aborts on an episode-infeasible subject

The episode renderer treated an infeasible joint pair solve as a fatal
`assert` (`episode_renderer.py:1858` and the sibling free-tail assert) — a
D015 violation: a statement-clean but episode-infeasible subject (e.g. legacy
`v1_freude_c` seed 13 after the #0027 allow-list removal) aborted the whole
compose instead of producing output for diagnosis.

**Fix (canonical, D015/D008/D010/A005):** when no transform pair admits a
clean JOINT solve against the pinned leader, fall back to the dormant v1.3
leader-aware *organum* mode — `solve_episode_voice(hard_constraints=False,
existing_voice=<leader>)` — which was documented at `episode_solver.py:1407`
but no longer called since the #0057 joint solve. No new mechanism; the
follower is single-voice-feasible by construction and any residual vertical is
left to the checker (D010 detects, D008 no downstream repair). The repro
turned out to fail at the LEADER solo solve (not the follower), so the leader
is likewise relaxed to its guaranteed-feasible single-voice solve when its
hard solve fails; a relaxed (faulty) leader can never win the clean joint
solve, so it only ever contributes the fallback. The same fix is applied to
the free-tail joint solve (identical pathology). The assert now fires only for
a genuinely unstable single-voice solve, never a feasibility fault. The
fallback is non-silent: `logger.warning` + `trace_decision`.

**Files:** `src/episode/episode_renderer.py` (new `_organum_follower` helper;
rep-loop leader relaxation + organum fallback; free-tail leader relaxation +
organum fallback). Test: `tests/episode_infeasible_fallback_test.py` (forces
every `solve_episode_pair` → None, asserts render completes + logs the #0069
organum warning; falsifiable — the pre-fix assert raises).

**Pipeline (composes, not the suite — tests deferred to the operator per the
new no-suite policy):**
- `v1_freude_c` seed 13 (repro): now 33 bars, 400 notes, 0 errors, organum at
  bars 7/8/11/12/21/22 (`harm_q` 0.607 — the diagnostic roughness D015 wants).
- Acceptance corpus `full` 42/3331, `v1_2_klage_am` 99/2026: all render,
  0 errors, **no** organum fallback fired — clean-solving pieces unchanged.

**Bob (perceptual):** the seed-13 piece now exists as audio. Its three
fallback stretches (bars 7–8, 11–12, 21–22) carry the unprepared dissonances
and the persistent voice-crossing the checker logged, so those passages will
read as harsher / more clashing than a clean episode — a degraded-but-present
realisation. Whether that is tolerable or the seed should be rejected is an
audition call, the operator's by ear. The acceptance-corpus pieces are
perceptually untouched (no fallback engaged).

**Chaz (architectural):** the renderer is now D015-compliant — it never aborts
on a feasibility fault; the full output is produced for diagnosis. The fix
reuses an existing solver mode rather than inventing a repair (A007), is not a
downstream fix (the layer that owns episode realisation produces a
guaranteed-feasible surface and leaves residual verticals to the checker,
D008/D010), and stays deterministic (A005). The open policy question — reject
an episode-infeasible subject upstream so no rough piece is produced — is
deliberately not taken here: subject generation cannot cheaply test episode
feasibility, and D015 prefers the rendered-for-diagnosis output. #0070 (the
blandness lever) is the larger episode-surface item and remains open.

## 2026-06-22 — Genre-pluralism thesis + prelude probe spec (design only; #0070 gated)

Design cycle, no code. Triggered by the operator's observation that every
output is "an invention of one flavour or another" (the #0070 blandness
finding seen at form scale).

**Filed two design docs (`docs/Tier3_Design/`):**
- `genre_pluralism.md` — the thesis. `composition_model` is the Form axis
  of a (Form × Texture × Idiom) space; a model is a grammar (code,
  data-parameterised), a genre is a point (data). Five in-scope keyboard
  models (charter GP-1..4, ruled 2026-06-22): imitative (built), figuration,
  periodic, variation/ground, sectional — order ratified. Outer ring
  (text/forces/borrowed tunes) OOS. §11 coupling audit + staged refactor
  verdict; §12 portability rules (R1 section-neutral `FormalPlan`, R2
  swappable tonal harmony provider) to keep future Classical/Renaissance
  ports unblocked.
- `prelude_probe.md` — first instance (the `figuration` model). Staged:
  Probe 1 (form only) → Probe 2 (idiom only = the #0070 adjudicator).

**Coupling audit (code review, three parallel reviewers):** engine is
invention-coupled at the top, already model-neutral at the bottom. Spine
(arc/key/cadence/harmonic planners, episode+cadence renderers, checker,
humanisation) is genre-agnostic — `episode_renderer`'s `pair` arg is dead;
`composition_model` field is inert. Cost concentrates in three seams
(brief_resolver/generate, formal_planner invariants, driver) + a new
figure-over-grid content generator.

**GATE: #0070 is blocked on the prelude probe (Probe 2)** and must not be
implemented/closed until then (see `prelude_probe.md` §9). The #0070
finding is left UNEDITED per operator instruction, so `todo.cmd` still
lists it READY — the gate is recorded in the docs, not the finding's
`blocked_by`. Next concrete step: Probe 1, branch-in-place, in a fresh
session.

## 2026-06-21 19:20 — #0028 root cause: unify the gate / CS-selection statement predicate

Diagnosed why mined (and curated) head gestures keep getting dropped to
enumerated subjects, and fixed it canonically.

**Root cause (operator's smell: "two slightly different pieces of code"):**
the pair gate (`generate._attempt_pair`) and the CS-selection filter
(`countersubject._cs_realised_clean`) were two copies of "is this statement
clean", and they had DRIFTED on two axes:
1. **Fault kinds.** The gate gained a home-key crossed-minor-2nd reject
   (`reject_crossed_minor_second: 1`, #0067); the selection filter never
   mirrored it -- it checked only parallels/dissonances.
2. **Anchor.** The gate realises the pair at subject oct 5 / cs oct 4 (the
   tight canonical texture, where crossing is real); the filter realised the
   cs at oct `5 - n_fixed` = oct 3 -- two octaves down, where a crossing
   cannot occur. Parallels are octave-invariant so this never mattered for
   them; crossing is octave-SENSITIVE, so the filter was structurally blind to
   it.

So the solver picked a CS it judged clean, the gate rejected it on the
crossing, and -- the head being gesture-fixed -- the retry escaped to an
enumerated subject. Confirmed end-to-end: `bach_chromatic_10` (mined chromatic,
82% minor-habitat) led Klage/Am/3331, rejected on `crossed_minor_second`,
fell back.

**Canonical fix:** one authority, `generate.statement_pair_faults(subject, cs,
brief)` -- parallels/dissonances in every journey-mode key + the home-key
crossed 2nd, at the gate's anchor. Both `_attempt_pair` and `_cs_realised_clean`
(subject-vs-cs pairing) call it; they can no longer drift. Extracted via thin
shared helpers (`_realise_statement_notes`, `_statement_hard_faults`); the
`_pair_statement_faults` / `_realise_pair_statement` wrappers stay for tests.
The answer pairing keeps its parallel-only pairwise check (#0056).

**Result:** `bach_chromatic_10` now SURVIVES to render on Klage/Am/3331 (0
errors) -- the mined minor-habitat chromatic head finally reaches output, the
2.3 steer's selection made audible.

**Acceptance.** Gate path byte-identical (Full/42 .note diff clean);
enumerated CS selection untouched (`_cs_realised_clean` runs only for
coupled/gesture solves). Falsifiable guards (sg_generate_test):
`check_cs_selection_agrees_with_gate_on_crossing` and
`check_statement_pair_faults_is_the_superset_authority` -- a re-divergence
fails them. Full suite 584 passed / 3 skipped, validate.py OK. #0028 updated
(Predicate drift closed).

## 2026-06-21 18:25 — composer_gesture_steering Phase 3.2: lab key palette + steering-cycle status

**Phase 3.2 (lab key dropdown -- full palette with suggestions).** The
`#homekey` dropdown was filled from the affect's `key_set` only. It now offers
all 24 keys (both modes) via `fillKeySelect` (`tools/lab/static/index.html`):
an `auto` option, then a "Suggested" optgroup (the affect's `key_set`), then
"Major"/"Minor" optgroups for the rest. Keys are spelled so every root parses
in the resolver's sharp/flat tables; `auto` still picks from `key_set`. With
§3.1 mode resolution, forcing e.g. `Ebm` on a major affect now correctly runs
the piece in minor. Lab/serve tests green (presentation only; no compose-path
change).

### composer_gesture_steering cycle status

Delivered this cycle (each its own commit, suite green + validate.py OK):
- **Phase 1** -- per-composer miner + tonal-habitat provenance (`gestures/`).
- **Phase 2.1** -- affect gesture allow-list removed at source; #0069 filed.
- **Phase 2.3** -- affect/mode congruence head steer, wire-but-zeroed.
- **Phase 3.1** -- mode resolved from a forced home_key.
- **Phase 3.2** -- lab full key palette.
- **Phase 2.2** (composer = pool selection) was already wired via
  `SERENDA_HEAD_GESTURES`; the per-composer files (Phase 1) make the lab union
  meaningful. No new code needed.

Deliberately NOT done this cycle (gated, by design):
- **Phase 2.4 -- tail congruence soft cost.** Adds a term to the CORE CP-SAT
  continuation objective (`solver.py`, closing region near the `closing_degrees`
  slot, mirroring the line-span soft cost). The doc defers its congruence
  SIGNAL ("contour-direction / register / mode-character") to implementation
  time and puts its weight under §8 operator-audition gates. Guessing a CP-SAT
  term before the head steer (2.3) is auditioned is premature (the head steer's
  ear verdict should shape the tail) and a regression risk to the core solver.
  Do it as a deliberate pass once 2.3 is heard, with the signal chosen by ear.
- **Phase 3.3 -- audition sort knob.** Presentation-only ("and/or" in the
  spec); the audition surface already sorts by rank. Low-value follow-up.

**Next operator step:** audition 2.3. Build a mined pool
(`gestures/tools/build_pool_yaml.py --composers <c>`), point
`SERENDA_HEAD_GESTURES` at it, raise `SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT`
on a minor brief, and judge by ear whether minor-habitat openings start leading
minor pieces. That verdict scopes 2.4.

## 2026-06-21 18:05 — composer_gesture_steering Phase 2.3: affect/mode congruence steer (wire-but-zeroed)

Implemented §2.3: a soft steer that nudges gesture selection toward the
piece's resolved mode, on the existing gesture-pool channel.

- `gestures.py`: `GestureSeed` gains `minor_affinity` (fraction of a mined
  gesture's occurrences in minor keys, None for the hand-authored vocabulary);
  `load_head_gestures` parses it from `provenance.habitat.mode_distribution`
  (defensive -- external pool YAML); `mode_congruence(piece_mode, affinity)`
  returns [0,1] (the affinity in a minor piece, its complement in major, 0 when
  no habitat).
- **Channel correction (what the doc's "add to score" did not address):** the
  kopfmotiv pool is *shuffled* and selection runs off a POSITIONAL promotion,
  so a score bonus is inert for selection (and an inert wired cost is exactly
  what the queue-drain bar forbids). The congruence therefore rides the same
  positional channel `gesture_pool_bias` uses: a congruent gesture is pulled
  further to the front by `congruence * GESTURE_MODE_CONGRUENCE_WEIGHT`. The
  doc says "on the existing GESTURE_POOL_BIAS channel" -- the positional
  promotion IS that channel.
- New tunable `gesture_mode_congruence_weight` (default 0.0,
  env `SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT`), audition-set.
- `build_pool_yaml.py` now emits `provenance.habitat.mode_distribution` per
  pool entry, so a mined pool carries the habitat the steer reads (the loader
  reads exactly that path; hand-authored entries have none -> no steer).

Falsifiable fixtures (sg_gestures_test): `_minor_affinity` parsing (incl.
0/0 -> None); `mode_congruence` values; the weight is 0.0 by default; the steer
PROMOTES a minor-habitat gesture to lead a minor piece when the weight is
raised; and is INERT when zeroed (swapping the two seeds' affinities leaves the
pool order identical).

**Acceptance.** Wire-but-zeroed verified: `briefs/full.yaml` seed 42 .note is
byte-identical pre/post 2.3 at the default weight. gestures 31 green, serenda
suite green, validate.py OK.

**Operator audition (next, §8, by ear).** Build a mined pool
(`tools/build_pool_yaml.py --composers <c>`), point `SERENDA_HEAD_GESTURES` at
it, raise `SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT` on a minor brief, and listen:
do minor-habitat openings start leading minor pieces? The weight is a taste
knob, not data.

## 2026-06-21 17:30 — composer_gesture_steering Phase 3.1: resolve mode from a forced home_key

Implemented §3.1. Before: `mode = affect_data["mode"]` and a forced `home_key`
was used verbatim, so forcing `D#m` on Freude silently yielded D# *major* (the
trailing `m` was dropped and the affect's mode won). Now `mode` is RESOLVED:
when `home_key` is forced (and not the `auto` sentinel), mode is parsed from
the key string (`endswith('m')` -> minor; no note name ends in `m`); `auto` or
an omitted key keeps the affect's mode and draws from its `key_set`. Because
every downstream consumer reads the single `mode` variable -- the key journey,
the cadence labels (`i`/`v` vs `I`/`V`), and the §2.3 gesture steer to come --
resolving it once at the home_key site keeps the whole chain coherent. Also
fixes a latent bug: `home_key: auto` was previously taken as a literal key.

Accepted consequence (per the design): the affect's melodic knobs stay tuned
for its native mode, so forcing the opposite mode runs them uncalibrated --
mechanically valid, the operator's call.

Falsifiable fixtures (brief_resolver_test): forced minor key flips a major
affect to minor (and the subject_key_path tonic follows); forced major flips a
minor affect; `auto` keeps the affect mode and resolves to a real key; a
same-mode forced key does not spuriously flip. Acceptance corpus unaffected
(briefs/full.yaml forces `C` on the major `Full`, mode unchanged).

serenda suite green, validate.py OK.

## 2026-06-21 17:05 — composer_gesture_steering Phase 2.1: remove the affect gesture allow-list

Implemented §2.1 of `docs/Tier3_Design/composer_gesture_steering.md`: the
`#0027` affect-owned `allowed_gestures` hard gate is removed at source
(steer-not-dictate; it was a hard reject on a soft property, L003, and it
collided with any swapped mined pool). Curated gesture seeds now enter the
kopfmotiv pool UNCONDITIONALLY, constrained only by the hard e/f/g legality
and the D013/R015 statement walk; character is shaped softly by
`gesture_pool_bias` (and, next, the affect/mode congruence steer).

Removed: the `allowed_gestures` field (`common/domain.py`), its
parse/validate (`brief_resolver.py` + the now-unused `load_head_gestures`
import), the kopfmotiv admission gate, and the `allowed_gestures:` blocks in
all 9 affect YAMLs. Updated: `generate.py` / `sg_constants.py` /
`sg_tunables.yaml` comments + the #0028 fallback WARN; the
`affect_gesture_admission.md` / `subject_gestures.md` docs (superseded
banners); `full.yaml` header. `#0027` flipped to `superseded`.

**Falsifiable fixtures:** `sg_gestures_test.check_search_admits_every_gesture_no_allow_list`
(a former-unlisted gesture is now admitted -- a re-introduced gate fails it)
and `check_gesture_bypasses_interest_gates`. The 4 brief_resolver allow-list
checks (which tested the removed plumbing) were deleted.

**Risk verification (the §2.1 feasibility-shift risk).**
- Acceptance corpus **byte-identical**: `briefs/full.yaml` seeds 42 and 3331
  diff clean (.note) pre/post removal. The `Full` affect's allow-list listed
  all 23 gestures, so the gate was inert there -- the removal cannot change
  its output, and provably does not.
- Legacy `briefs/v1_2_klage_am.yaml` seeds 99/2026: render 0 errors
  (subjects may differ -- a now-admitted gesture can lead -- but stay clean).
- **One regression, filed as #0069:** legacy `v1_freude_c` seed 13 now hard-
  aborts in the episode renderer (`episode_renderer.py:1858`, "Joint pair
  solve failed at rep 0"). The gesture `rhythmic_dotted_4` (never in Freude's
  old list) leads a subject that passes the statement walk but is
  episode-infeasible; the renderer asserts instead of degrading (a D015
  violation the allow-list was masking). Independent of the gesture work;
  out of scope for the removal. (`full` seed 13 still hits the pre-existing
  #0030 retry-exhaustion, unrelated.)

**Bob (perceptual).** On the acceptance corpus there is nothing new to hear:
Full/{42,3331} are bit-for-bit the same line, same entries, same close. The
character question -- do the affects that previously hand-picked their
openings sound better or worse now that every opening is on the table -- is
exactly the subjects-tab audition this change sets up, and it is the
operator's ear to call, per affect, not mine.

**Chaz (architectural).** `Full` admitted the entire vocabulary by name, so
`if seed.name not in brief.allowed_gestures: continue` never fired for it;
deleting the gate is a no-op on that path and the .note hashes confirm it.
The live delta is confined to affects whose list was a strict subset
(Freude, Klage, ...), where the admitted-seed set grows. One such grown set
(Freude+seed 13) selects `rhythmic_dotted_4`, whose subject the episode joint
solve cannot realise at rep 0; the renderer's hard assert (not a graceful
subject-reject) is the single point that turns a feasibility miss into a
pipeline abort -- root cause is `episode_renderer.py:1858`, not the gesture
layer. Filed #0069.

serenda suite 578 green, validate.py OK (68 findings).

## 2026-06-21 16:10 — composer_gesture_steering Phase 1: per-composer miner + habitat provenance

Implemented Phase 1 of `docs/Tier3_Design/composer_gesture_steering.md` in the
`gestures/` workspace. The miner was Bach-only (imitative-genre filter) emitting
one flat `mined_head_gestures.yaml` with a single `example` per figure. It now:

- **Uniform extraction (1.1):** deleted `BACH_IMITATIVE_LIKE`; every composer is
  mined the same way (the opening of every piece, no genre filter), comparable
  by construction. One `COMPOSERS` constant replaces two duplicated lists.
- **Per-composer split (1.2):** `run_mine_heads.py` loops all 9 composers; each
  is scored against the pool of the rest and emitted to
  `out/<composer>_head_gestures.yaml`, entries named
  `<composer>_<archetype>_<direction>_NN`. The lab union of selected composers
  is collision-free by construction.
- **Full provenance (1.3):** `Occurrence` carries inferred `tonic`/`mode` and a
  per-window `is_chromatic`; `MinedFigure` exposes `mode_distribution`,
  `key_distribution`, `chromatic_fraction` as computed properties (no stored
  state to drift). `emit` replaces the single `example` with `examples` (every
  occurrence, sorted) plus a `habitat` block. Provenance keys are
  composer-agnostic (`occurrences`, not `bach_occurrences`).
- **Canonical/DRY (A007):** the two duplicated mining cores (`run_mine_heads`,
  `build_pool_yaml`) and three `_pool`/`_contourize` copies are unified into one
  `pipeline/collect.py` (`mine_composer`, `collapse_by_contour`, `pool_tables`,
  `score_against_others`, `collect_per_composer`); the scorer is renamed
  composer-agnostically (`own_*`/`freq_own`). `compare_composers`, `run_mini`,
  `build_pool_yaml` all route through it.

**Falsifiable fixtures (1.4):** new `habitat_test.py` (7 checks: minor-only ->
minor-weighted mode, major-only -> major, inverted-label rejected, chromatic
fraction counts, key_distribution per tonic, sorted-most-common) and
`emit_test.py` (3 checks: examples lists ALL occurrences sorted, names carry the
composer prefix, a distinctive figure lands in the target composer's file and
NOT another's). gestures suite 31 green (was 21).

**Pipeline run (real corpus, all 9 composer DBs built from bach/scarlatti +
all.db contemporaries).** Bach's top distinctive head is an ascending chromatic
step-pair concentrated in minor keys (F#m/Bm/Fm/Am/Em...), `chromatic_fraction`
1.0 — the melodic-minor/chromatic-fourth inflection, recognisably Bachian, and
the habitat routes it to minor exactly as the steer needs. Chromatic detection
verified across the corpus (24 fully-chromatic entries, 110 diatonic). Small
corpora (corelli/pachelbel/rameau) emit 0-1 candidates as the spec's §6.4
accepts.

Generate side untouched (the allow-list removal + congruence steer are Phase
2/3, next). serenda suite 581 green, validate.py OK.
## 2026-06-21 23:33 — Lab user manual (musician-facing) + #0068 (derive popups from it)

Wrote `tools/lab/MANUAL.md`: a complete, one-paragraph-per-knob reference
for the lab, in plain musical language (no engine jargon — no
solver/reward/penalty/pool talk), covering every curated AND scanned
control across all eleven knob panels plus the gesture-pool and
tension-curve editors. Audience: trained musicians, light/witty tone.

Filed **#0068** (open, medium, A007): the lab's hover help is hand-copied
in `manifest.yaml` (`desc`/`scan_docs`/`scan_desc`) and has drifted from
the manual — four show-all controls (`reject_crossed_minor_second`, the
three `line_span_*`) display a wrong generic "weight vector" tooltip, and
`leading_tone_bonus`/`figure_target_cost` show blank. The finding requires
the popups be **derived on-the-fly from `MANUAL.md`** (single source of
truth): per-knob anchors keyed by `<rel_file>::<key>`, a resolver in
`build_manifest`, removal of the duplicated prose from `manifest.yaml`, and
falsifiable coverage/regression tests. The mislabel defect is subsumed.

No code or composition changed — documentation + tracking only, so no
pipeline run / Bob→Chaz checkpoint. `validate.py` OK (68 findings valid).

## 2026-06-21 14:48 — B1/#0061 register-aware transposition chooser: NEGATIVE result (reproduces the spacing regression)

Built the register-aware same-key transposition chooser the operator
selected for B1. Landed wire-but-zeroed (`EPISODE_TRANSPOSITION_VARIETY`,
default False), byte-identical on Full/{13,42,3331} (.note + .trace all
diff clean vs the stashed baseline). Suite 585 green, validate.py OK.

**Lab audition (gate flipped True locally, reverted after).**
- **42 / 3331: byte-identical to gate-off** — no variety produced. Their
  episode register bands are too narrow for the capped drift + margin, so
  every same-key episode falls back to the safe +1. (The "variety collapses
  to the constant" risk flagged in #0061's direction, realised.)
- **13: REGRESSED 2 → 16 warnings** (14 spacing + 2 pre-existing crossings)
  — the *exact* failure the 2026-06-19 blind-flip hit. The bars-11-16 G
  episode (gap_idx 1) took the descending step; at bar 12 voice 1 dove to
  **G2 (43)** while voice 0 held **G5 (79)** — 36 st apart, past the 30-st
  ceiling.

**Bob (perceptual):** the armed seed-13 episode tears a hole in the middle
of the texture — two thin lines three octaves apart with nothing between,
the opposite of the close two-part weave the rest of the piece keeps. Not
shippable. 42/3331 unchanged (no variety to hear).

**Chaz (architectural):** the binding constraint is **inter-voice spacing**,
not single-voice register. `_assign_octaves` octave-normalises each voice
*independently* into its own band; under a descending sequential
transposition the follower wraps to a lower octave at its band floor while
the lead does not, decoupling the pair and blowing the spacing ceiling. A
single-voice (lead-only) drift check is structurally blind to this — and
even a two-voice band check would only approximate it, because the divergence
is produced by the per-voice octave wrap downstream of the planner decision,
in `_assign_octaves`/the renderer. This is the second independent attempt to
fall to the same root cause. Diagnosis recorded in #0061; direction is now
an operator decision (spacing-aware model vs the register-safe
follower-transform lever vs shelve post-v1).

**Operator ruling: close #0061 `wontfix`.** Two independent attempts fall to
the same spacing-decoupling cause; the genuine fixes cost more than this
low-sev post-v1 note is worth now. The wire-but-zeroed scaffolding was
**reverted** (no dead code shipped); only the sharpened diagnosis + this log
are committed. The episode transposition stays the constant ascending step.

## 2026-06-20 15:46 — M0 sixth listening RATIFIED (OD-1 = PASS); all three seeds

Re-cut Full/{13,42,3331} at the ship config (humanised `harpsichord/baroque`
default, tempo 96, `gesture_pool_bias 0.5`) into `output/lab/run-m0`
(gitignored). All three checker-clean (0 errors). Wrote the Bob→Chaz
checkpoint and put it under the operator's ears.

- **13, 3331:** sound fine.
- **42:** "slightly less, can't say why." Asked Bob. Bob localized it to 42's
  **back third** — the D-minor episode/stretto carries the grit (two
  unprepared strong-beat seconds + chromatic crowding), and the climax
  descends straight into that dark detour with no transitional bar. Also:
  **42 shares 3331's exact 3-bar opening** (both seeded by the
  `rhythmic_syncopated` head — a property of the wide-open `full` *test*
  affect, which admits all 23 heads; would not survive a real rhetorical
  brief). Bob ranked **13 ≈ 3331 > 42**, all three perceptually clean enough
  to ratify.
- **Operator verdict: RATIFY.** Seed 42 accepted WITH its residual
  #0062/#0063 grit as tolerable colour — **relaxing** the prior M0's
  "42 not Bob-clean until #0062 lands" bar. #0062 (medium) and #0063 (low)
  remain open as Phase-B-flavoured polish, no longer M0 blockers.

**Build/topology note (RESOLVED by merge below).** The M0 batch ran on
master (`efa80db`), which lacked Phase A (A1/A2) and the #0066 fix. Those
were not lost — they were committed on a divergent code line
(`claude/elastic-rubin-8abdcd`, off common base `f6e22c6`) that was never
merged to master. Investigated at operator request and **reconciled** (see
the merge commit and the #0066/A2/A1 entries below): the two lines were
almost perfectly disjoint (one trivial `completed.md` conflict). The M0
audition is unaffected — #0066's fix is byte-identical on the Full corpus
and A1/A2 are bit-identical refactors, re-verified post-merge against
`run-m0`.

**Strategic turning point (operator, this session).** The system has crossed
into the *checker-clean / subtle-flaw* regime — no errors, only flaws the
ear catches faintly but can't name. The operator flagged that he is "starting
to be incapable of faulting" the output. Recorded as the acceptance-
methodology pivot; see memory `serenda-acceptance-instrument-turning-point`.
The ordering of Phase B is now open (pull the measurement instrument forward
vs proceed B1-first) — pending operator decision.

## 2026-06-20 14:52 — #0064 parked (superseded): notation output is off-plan and the writer it fixes is unbuilt

Operator asked to "do finding 64." Diagnosed the premise as nonexistent:
#0064 fixes a voice→`<part>` mapping in `musicxml_writer`, but there is
**no `musicxml_writer.py`** — `src/` holds only `driver.py` / `tracer.py`
+ packages; `docs/Tier4_Specs/musicxml_writer.md` is a spec for an unbuilt
module, and the driver emits `.note` / `.mid` / `.trace` / `.humanise.json`
only. The finding itself admits "no seeded repro." It is also off the v1.6
plan (ear-driven musical quality, not notation). The genuinely novel core —
the format-agnostic `staff_layout` resolver — is buildable and falsifiably
testable standalone, but only *after* the writer exists to carry its tags.

Operator ruling (AskUserQuestion): **don't build — stay on plan.**

- `#0064` disposition `open` → **`superseded`**; added a `## Status` block
  recording the unbuilt-writer prerequisite and pointing at the parked
  todo entry. Design body preserved verbatim as the pickup record.
- `workflow/todo.md` → new **"Future: notation output — MusicXML /
  LilyPond"** item, ordered writer-first (build `musicxml_writer` from spec
  → #0064 `staff_layout` resolver → #0065 tempo term → `lilypond_writer`),
  acceptance by falsifiable layout tests not score reading.
- `validate.py` OK (67 valid); `todo.cmd` now 6 ready / 61 closed — #0064
  no longer presents as a ready "fix the writer" task.

**Sibling flagged, not actioned:** #0065 (affect-sourced tempo term *for
score output*) is the identical off-plan/notation case and is still READY.
Recommend the same parked treatment; left for an operator call since the
ruling named only #0064.

Docs-only change (workflow markdown); no code touched.

## 2026-06-20 12:44 — #0066 closed: ceiling-aware episode uncross shift

The #0060 follower-uncross octave shift (`episode_renderer.
_uncrossed_opening_knots`) ignored the tessitura/compass ceiling, so
uncrossing a crossed rep seed could push the upper voice off the top of
the instrument (the reported A6=93 over an F1-F6 harpsichord — a hard
range error).

Fix: a candidate octave shift is accepted only when EVERY shifted knot's
realised pitch stays inside the follower's tessitura band
`[planning_low(), planning_high()]` — the band #0018 reserves so the
figuration the joint solve lays over the knots keeps headroom on the
instrument (the A6 was a *figure* ~7 semitones above knots that were
themselves under the hard ceiling, so a knot-vs-hard-range check would
have missed it). When no shift both uncrosses AND stays in band, the seed
is left crossed (shift 0) and the soft crossing cost (#0059) absorbs it —
a logged crossing warning is strictly less bad than an off-instrument
note. Leader-down (Direction #1's preferred alternative) was not taken:
the leader is the already-solo-solved, seam-connected pinned voice, so
re-pitching it here is non-local; declining the shift satisfies the
requirement without relocating the breach.

Verification:
- Full shipping corpus Full/{13,42,3331}: **byte-identical** (its uncross
  shifts never breach the tessitura → no-op).
- `invention`/Freude 30-seed sweep: pre-fix carries hard range errors off
  the harpsichord (pitch 93/91/90 — incl. the reported A6); post-fix
  **zero range errors**, ceiling-block fires on 8 real pieces; net hard
  errors on the ceiling-block seeds 8 → 3 (seeds 7/13/16 cleared).
- Honest caveat: one marginal non-corpus piece (seed 18) trades its
  declined shift for a parallel exposed elsewhere (1 → 2) — a #0058-class
  seam interaction, logged as a todo watch item, not a corpus regression.
- Falsifiable fixtures in `CheckUncrossedOpeningKnots`: a breaching +14 is
  refused (pre-#0066 took it); an in-ceiling +7 is still taken (no #0060
  regression). Suite 581 green; validate.py OK.

**Bob (perceptual):** On the handful of pieces this touched, the upper
voice no longer leaps up off the top of the keyboard and squeaks an A6
that the harpsichord cannot play; the line stays inside its singing range.
Where the only way up and over the other voice would have left the
instrument, the two voices briefly cross instead — a momentary tangle of
who-is-on-top, which is a far gentler blemish than a note that simply is
not there. On the three reference pieces nothing changed at all; they
sound note-for-note as before.

**Chaz (architectural):** `_uncrossed_opening_knots` now consults
`Instrument.planning_high/low()` for the follower before committing an
octave shift, via a `diatonic_pos_to_midi` realisation of each shifted
knot; an out-of-band shift is rejected and the function returns the
unshifted knots (shift 0), routing the crossed seed to the existing #0059
soft cost. The ceiling that #0018 wired into four planner consumers is now
on this renderer code path too. Deterministic and upstream of the solve
(A005/D008); the call site gains `Instrument`, `root_pc`, `scale`, and the
tessitura bounds from `scoring.assignments[follower_voice]`.

## 2026-06-20 11:48 — v1.6 Phase A2: humanisation declarative flag-table (narrow, no behaviour change)

Operator-ruled scope: **narrow extraction**, not the literal "rewrite
every model." On inspection the full rewrite realises the exact harm the
plan warned of — the articulation gate chain is non-commutative
(`min`/`*`/`max`, order load-bearing) and rubato / envelope / motor /
contour / metric are continuous scalar formulas, not the flag-dispatch
A001 governs. Forcing them into a YAML op-DSL would lose profile.py's
typed defaults and add a faulty-data surface for a worse tuning dial.

Lifted only the genuinely additive boolean-flag contributions into one
shared declarative applicator:

- `humanisation/analysis.py`: `FlagContribution` (frozen: `applies`
  predicate + `amount`) and `sum_flag_contributions(ctx, rules)` — adds
  every amount whose predicate holds, left-to-right over firing rules
  (byte-matches the if-chain it replaces).
- `timing.py` `_agogic_offsets`: the four agogic flags (downbeat, phrase
  peak, syncopation, melodic peak/leap) → `_agogic_rules`.
- `dynamics.py` `_balance_offsets`: melody / thematic → `_balance_rules`.
- `dynamics.py` `_tension_offsets`: the two flag arms (resolution drop,
  prepared-dissonance boost) → `_tension_flag_rules`; the continuous
  `tension * boost` term stays an inline scalar formula.
- Left untouched (correctly): rubato, envelope, motor, contour, metric,
  melodic-lead (has a `*=` factor), and the whole articulation gate chain.

Every coefficient stays a typed profile field / constant, addressed by the
same single intensity dial (applied once, downstream — the rewrite does
not move where intensity acts). **Byte-identical render** on
Full/{13,42,3331}: .mid, .humanise.json, .note, .trace all 12/12 diff
clean vs the f6e22c6 baseline → determinism (A005) preserved. New
falsifiable unit test `check_flag_contributions_add_only_when_predicate_
holds`. Suite 578 → 579 green; validate.py OK.

**Bob (perceptual):** Nothing to assess — the render is byte-identical to
the f6e22c6 baseline, same .mid down to the last tick. The correct outcome
for a no-behaviour-change refactor.

**Chaz (architectural):** A001/A007 on the additive humanisation models.
Three hand-rolled `if cond: total += k` accumulation chains (agogic,
balance, tension flags) now share one applicator over a `FlagContribution`
data tuple; the continuous and non-commutative models are deliberately not
forced through it, because pure-addition order-independence is the
precondition the applicator assumes and they do not meet it. No coefficient
left the typed profile/constant layer, so the single-intensity-dial tuning
surface is unchanged.

## 2026-06-20 11:33 — v1.6 Phase A1: the Strasheela context applicator (no behaviour change)

Delivered §2 of `docs/Tier3_Design/strasheela.md` (deferred "until the
findings queue is drained" — condition met). The three checker vertical
walks that each re-stated the same common-offset iteration collapse into
one applicator; each rule shrinks to its body.

- New in `src/checker/piece_checker.py`: `VerticalPair` (frozen record of
  one common-offset vertical), `for_simultaneous_pairs(by_voice, rule,
  pair_selector)` (the `(context-selector, rule)` interface — which voice
  pairs, which common offsets, what is sounding, higher-voice-canonical-
  first de-dup, all in ONE place), `_verticals_for_pair` (the single
  common-offset walk), `_pair_parallels_from_verticals`, and the pair
  selectors `_all_voice_pairs` / `_adjacent_voice_pairs`.
- Migrated `_check_voice_crossing` (fold with run state),
  `_check_spacing` (per-offset, adjacent pairs only), and
  `_check_parallel_perfects` (consecutive-vertical) to the applicator.
  `find_pair_parallels` — the at-source generator authority — now shares
  `_verticals_for_pair`, so checker and generator cannot drift to
  attack-only sampling independently.
- **Bit-for-bit identical** on Full/{13,42,3331}: `.note` (generation),
  `.trace` (checker output), and `.mid` (humanised render) all diff clean
  against a pre-refactor baseline cut at f6e22c6.
- Falsifiable fixture (strasheela.md §6.4): `check_applicator_visits_
  sustain_masked_offset` pins the applicator visiting the offset where
  only one voice attacks; proven to bite by mutating `_pair_common_offsets`
  to intersection sampling (the new fixture + both existing sustain-masked
  guards failed, then reverted). Plus `check_applicator_dedups_voice_
  pairs_canonical_first`. Suite 576 → 578 green; validate.py OK.
- Docs: strasheela.md status flipped to delivered; piece_checker.md
  "Common offsets (D013)" gains a one-line pointer to the applicator.
  (The design note's suggested pointer target was subject_architecture.md,
  but that doc covers subject-zone generation, not the piece checker's
  vertical walks — the faithful home is the piece_checker spec.)

**Bob (perceptual):** Nothing to assess. The rendered output is
byte-identical to the f6e22c6 baseline on all three corpus pieces — same
notes, same faults, same .mid. A refactor the ear cannot detect is the
correct outcome here; there is no new sound to judge.

**Chaz (architectural):** A007/D013 consolidation. The common-offset
context selection had three independent restatements (`piece_checker.py`
voice-crossing, spacing, parallel-perfect sites); it now has one,
`for_simultaneous_pairs`, with `_verticals_for_pair` as the single
sustain-aware sampling locus shared with the `find_pair_parallels`
at-source authority. No solver change, no new vertical rule, no lift of
Strasheela's dataflow-suspended simultaneity (§3 — CP-SAT has no
analogue). The next vertical rule reuses the applicator instead of
pasting the walk a fourth time.

## 2026-06-20 — #0067 closed: default armed after operator audition; lab moved to worktree

Operator auditioned the seed-44 pair both ways in the lab (saved
`full-C-44-0` flag 0 vs `full-C-44-1` flag 1): verdict *"-1 sounds
better, no clang."* Seed 42 saved both ways was identical (no crossed
minor 2nd → the fix is a no-op there), confirming it is targeted.

Asked whether a CS-solve fix would be more canonical; ruled **no** — the
statement walk is the single authority for intrinsic pair faults and
works by reject-and-retry (prevention, not a downstream fix, D008); the
crossing is a property of the fixed-anchor statement the audition plays,
not an intrinsic CS defect, so a CS constraint would bake a judging-frame
convention into the model and tighten the deliberately-free weak-beat
space. Kept the gate.

- `reject_crossed_minor_second` default 0 → **1** (sg_tunables.yaml);
  #0067 flipped to `implemented` with a Resolution.
- check_piece-side detector (D010 completeness, so composed pieces are
  guarded too) filed as a loose item in todo.md — no piece repro yet.

Lab plumbing (this session): the lab now runs from the worktree
(`great-engelbart-296aff`). Two fixes were needed — the worktree branch
was fast-forwarded to carry the work (it had been committed to maurice
by mistake), and a directory **junction** `fluidsynth/` → the main
checkout's was added so HQ render works (the folder is gitignored, so a
worktree lacks it; without it the soundfont dropdown locks to "FluidR3
(browser)" and playback falls to the broken browser path).

## 2026-06-19 23:30 — #0067 fix wired (crossed minor 2nd), corrected from a wrong first diagnosis

Clearing the M0 subjects findings (operator: "ready for phase b"), #0067
first. Re-diagnosed it from the data and **reversed the initial call**:

- First hypothesis (terminal exposed 2nd) was **wrong** — seed 3331
  (liked) has a byte-identical close, so it can't be the discriminator,
  and gating it would have silently re-rolled an approved subject.
- The real fault, confirmed across the whole M0 batch in the C-major
  home-key statement (the key the subjects tab plays): a **crossed minor
  2nd** at onset 1.75 ("bar 2.5") — the CS a *semitone* above the
  subject. Seed 44 is the only seed with one; the liked seeds have none,
  an uncrossed minor 2nd, or a crossed *major* 2nd (all tolerated).
  check_piece misses it entirely (stepwise, so #0062's leap-isolation
  never fires).

**Landed (wire-but-zeroed):** `REJECT_CROSSED_MINOR_SECOND`
(sg_tunables `reject_crossed_minor_second`, default 0). `_attempt_pair`
rejects a pair whose **home-key** statement holds a crossed minor 2nd
(`_crossed_minor_seconds` over `_realise_pair_statement`). Home-key only
because a crossing's quality is mode-dependent (unlike the
transposition-invariant parallel/dissonance walk) — judging every mode
would re-roll 13/3331 on their A-minor crossings. Lab toggle added
(subject·pair group). Four falsifiable fixtures.

**Evaluation (real lab audition path, same operator knobs):** with the
flag armed, 13/42/43/3331 are **byte-identical** (no regression) and
seed 44 alone changes to `4d05b06d…` with no home-key crossed minor 2nd.
Suite 576 green; validate.py OK.

**Not closed:** awaits the operator arming the lab knob, regenerating
seed 44, and auditioning the replacement (closes on the ear, not a soft
term). #0062 episode-side and #0063 still to clear.

## 2026-06-19 22:45 — M0 subjects listening: seed-44 fault filed as #0067

Operator ran the M0 sixth-listening **subjects** pass (lab subjects tab,
3 each from seeds 13 / 3331 / 42 → strips 13-15, 3331-3333, 42-44). All
sang except **seed 44** (key C, saved `full-C-44`): a clash "around bar
2.5."

Located it: the pair's statement alignment **ends on an exposed,
voice-crossed, unresolved major 2nd** — subject cadences C–B–G (degree 5)
under the countersubject's sustained final A (degree 6, half note to the
close), CS a tone above. Ran the real `check_piece` on the statement
realisation: it fires exactly one fault, `exposed_second @ 2.75` (the
#0062 detector). But the subject-pair gate
`generate._pair_statement_faults` filters to a two-kind allowlist
(`parallel_perfect`, `unprepared_dissonance`), drops `exposed_second`,
and admits the pair — which the audition then reports `clean: true` by
construction. Filed as **#0067** (medium); repro fixture committed at
`tools/lab/subjects/full-C-44.subject.yaml`.

OD-1 consequence: the subjects pass is **not** clean — the drain is not
yet ratified. #0067 is the subject-generation sibling of #0062. The
full-piece M0 batch and the operator's B-tier ranking (OD-2/OD-3) remain
outstanding. No fix attempted (Phase-B, wire-but-zeroed, ear-gated).

## 2026-06-19 22:30 — lab: system player follows the loaded roll; save shows full path

Two operator-reported lab papercuts, both in `tools/lab/`.

**System player opened the wrong thing.** `#opensys` was hardwired to
`state.selected` (the selected composed run), so while auditioning a subject
candidate it opened a *piece*, not the subject on screen. Added a
`state.openTarget` that every loader sets — `{kind:"run",id}` in `loadNotes`,
`{kind:"audition",name}` (or null) in `loadNotesDirect` via the card's
`playDirect`. New server route `POST /api/audition/<name>/open` →
`_api_audition_open`, mirroring `_api_run_open`, opens the content-addressed
audition `.mid` in `output/lab/auditions/`. The handler dispatches on the
target; with nothing loaded it says so.

**Save gave no path feedback.** `/api/subjects/save` already returned the full
path; the UI discarded it. Added an `info()` green status bar (mutually
exclusive with `err()`) and the save handler now shows `saved <full path>`.
This also explains the "lost" file: the subject saved fine as
`tools/lab/subjects/full-C-44.subject.yaml` — the default name uses hyphens
(seed 44), gets a `.subject.yaml` suffix, and lives under `tools/lab/subjects/`,
none of which the silent UI surfaced.

Three falsifiable tests on `_api_audition_open` (rejects path-escape names,
rejects a missing `.mid`, starts an existing one with `os.startfile`
monkeypatched). Full suite 572 green; validate.py OK. No composition output
changed, so no Bob/Chaz checkpoint applies.

## 2026-06-19 22:05 — #0062 detection landed (exposed weak-beat 2nd); entry-side prevented, episode-side re-scoped

First v1.6 fix, taken from the M0 sixth-listening (operator flagged seed-42
bars 17 and 24 as dissonant). Diagnosed the class: a literal vertical 2nd on
a WEAK beat where a voice is leap-isolated (leapt in AND out), which the
strong-beat-scoped R015 check never sees and whose either-voice lenience
forgives (at bar 17 the lower voice is a clean neighbour while the upper is
plonked in by leap and leaps an octave away).

**Landed (detection, D010):** `_check_exposed_seconds` in `piece_checker.py`
+ the `_voice_leap_isolated` exposure test; new `exposed_second` warning kind
(never gates). Four falsifiable fixtures (reject the isolated 2nd; accept a
neighbour 2nd; no double-flag with the strong-beat guard; sub-eighth
figuration gate). Suite 569 green; validate.py OK.

**Root cause corrected to TWO sub-classes** (the finding's stated direction
was wrong):
- *Entry-side* (bar 24): the stretto-pair vertical. **Prevented for free** —
  the #0050 entry-planner realised-fault grid already keys on
  `(errors, warning_count)`, so the new warning makes it pick a stretto
  delay that does not add the clang. Seed-42's bar-24 second is gone on
  re-compose (298→299 notes, no new strong-beat fault).
- *Episode-side* (bars 14/17/18): between FIGURATION sub-beat notes, NOT
  skeleton knots — the #0023/#0028 realised-pitch-leak class at the sub-beat
  level, entangled with #0063's figuration leaps. A `solve_episode_pair`
  prototype (interior + terminal surcharge) was **corpus-inert** (the notes
  aren't in the skeleton solve) and was **reverted** (#0058 precedent).

#0062 stays `open`: the episode sub-class is not yet PREVENTED (a figuration-
engine change, v1.6 Phase B2 with #0063). Final corpus: seed 13 clean (0
exposed), 42 has 2 (bars 14/17, episode), 3331 has 1 (bar 18, episode); all
still 0 errors.

**Bob.** The second voice's downbeat clang in the seed-42 stretto (the bar-24
spot) is gone — the entry now sits on a clean delay where it used to grind a
2nd. The two episode rubs the ear catches (bars 14–17, the wide-leap zigzag)
are unchanged: they live in the figuration, not the entry, and were not
touched this pass. Re-rendered seed-42 WAV for the operator to confirm the
stretto improved.

**Chaz.** The exposed second is one fault class with two generation loci.
The checker is the single authority that sees both; adding the guard there
(D010) makes the class visible and, because the #0050 grid already consumes
realised warnings, prevents the entry-side at no extra cost. The episode-side
is architecturally distinct — the joint solve owns skeleton attack verticals
only, so a solver-side price is inert against figuration sub-beat notes; that
is the long-tracked #0023 realised-pitch-coupling gap and belongs to the
figuration pass, not here. The inert prototype was removed rather than
shipped dark.

## 2026-06-19 — #0050 implemented (stretto subject-vs-subject clang: render-level delay selection)

Took #0050. Ran the gated instrumented solve (full/C/3331, span 10, penalty
swept to 500): `prefix_len=0` everywhere REFUTES the "pinned CS degree"
sub-cause; ZERO #0036 cost vars emitted CONFIRMS "no matching offset". The
.note/.trace show the real cause: at bars 22–26 both voices play the SUBJECT
kopfmotiv offset by the stretto delay, and the clang is the follower's sustained
leading tone (deg 7) against the leader's downbeat tonic — **no CS note
participates**, so the #0036 CS-solve price is inert by DOMAIN at any weight.

Fix at source. First prototyped a subject-generator delay re-selection screened
with check_piece at canonical pair-gate registers — **reverted**: those registers
differ from the real entry registers, so a "clean" delay clanged at render (seed
42 regressed 3→4 warnings). Moved the selection to the authority that has the
REAL registers: `entry_planner._best_candidate_for_treatment` already ranks
candidates by the faults their realised entry ADDS (#0008). Added the stretto
delay as a search dimension (`_stretto_delay_candidates`): canonical
kopfmotiv-length delay first, then nearest beat-aligned delays that keep a real
stretto (follower overlaps ≥ STRETTO_MIN_OVERLAP_FRACTION=1/2 of the subject
span). The grid picks the delay with fewest realised added faults — canonical
always in the set and first, so it is strictly non-regressing and byte-identical
where the canonical is already best.

Verified: repro stretto clangs 23.1/26.1 GONE (delay 3/4→1/2, 4→2 warns;
remaining 9.3/11.1 are #0051/#0052). v1_freude_c seed 42: 5→3 warns (3/4→1/2).
full seeds 7/13/100/200 improved; 1/42 byte-identical. No new errors;
deterministic. Full suite 565 passing (new `CheckStrettoDelayCandidates`,
rejects hollow delays). Subjects that admit no clean real stretto keep the
canonical delay + D012 warning (a real stretto with a mild warning beats a
hollow one). Manifest slider desc corrected (CS-only; cannot reach the stretto
pair). #0036 stays implemented (out of domain here, not wrong). Disposition →
implemented.

**Bob**: bars 23–26 of the audition no longer catch — where the second entry's
leading tone used to grind against the first voice's downbeat, the entries now
sit a half-bar apart and the leading tone clears before the strong beat; the
imitation still bites (a half-note overlap, a real stretto, not a limp echo).
On the seed-42 invention the same tightening removes two sour downbeats.
**Chaz**: the clang was a subject-vs-subject vertical at the kopfmotiv-length
delay; no CS variable touches it, so the #0036 CS objective term was provably
inert (zero cost vars, prefix_len 0). Prevention moved to the entry planner's
realised-fault grid, now ranging over delay as well as register; the minimiser
selects the delay whose actual rendered entry adds the fewest faults, falling
back to the canonical when none is cleaner.

## 2026-06-19 — #0042 implemented (episode free tail: tiled sub-beat grid + figure-gap tiling)

Took #0042 (episode directed free tail rhythmically dead — bare crotchets,
`invention_C_42` bars 12–14). The finding's stated fix (tile figure TARGETS
over the long gap) was **necessary but not sufficient**: figure targets only
shape pitch at existing grid positions, they do not subdivide rhythm. Compared
durations and found the real layer — the alive bars 7–10 are a diminished grid
(semiquavers/quavers), the dead bars 12–13 are uniform crotchets. Root cause:
the free tail hardcoded the `"original"` transform AND `_extend_grid` pads the
multi-bar remainder with beat-aligned crotchets, so the sub-beat surface only
covered the first ~3/4 of the span.

Two coupled at-source fixes:
1. **figure_select.py** — factored the per-gap fill into `_fill_gap`; added
   `_tile_gap` (split an over-long gap into ~5-position segments bounded on
   chord tones, emitted as SOFT figure targets — not hard knots, so the solve
   stays as feasible as the two-endpoint version; the dead-end the finding
   already ruled out). Falsifiable floor below `FIGURE_TILE_MIN_GAP`.
2. **episode_renderer.py §13** — the tail inherits the last repetition's
   diminish-class transform and `_tiled_tail_grid` tiles that sub-beat pattern
   across the whole `[tail_onset, episode_end)` span (no crotchet padding); the
   tail-figure cadence window moved 0.8–1.0 → 0.0–1.0 (the directed tail is a
   passing transition, not a cadential close).

Constants in common/constants.py. **Verified**: bars 12–13 now a
quaver/semiquaver neighbour/passing surface in both voices, 0 errors,
byte-identical re-run; 5-seed batch feasible, no new errors (seed-100 bar-9.2
parallel-fifths is pre-existing). Full suite 560 passing (5 new fixtures:
`CheckLongGapTiling`, `CheckTiledTailGrid`). Disposition → implemented.

**Bob**: the dead bars now move — the upper voice circles C with neighbour
quavers while the lower voice walks in quavers and the odd held crotchet, the
hands trading sub-beat motion instead of trudging in lock-step. It breathes
where it was inert; low-confidence caveat that the upper voice circles C rather
heavily (B–C–D neighbour idling) — purposeful winding-down vs mild aimlessness
is a judgement for the ear, but it is unmistakably no longer a skeleton.
**Chaz**: the tail grid derives from the last rep's `diminish_two` transform
tiled by `_tiled_tail_grid` (replacing `_extend_grid` crotchet padding); the
#0057 joint pair solve free-fills the dense positions under its existing
voice-leading cost (passing/neighbour motion), and the figure tiler shapes the
gap where the segment (interval,length) has vocabulary. No fault introduced in
the tail; the run's 5 warnings sit at bars 4/8/22/23/29, none in 11–13.

## 2026-06-19 — #0058 investigated, re-scoped (NOT a merged-grid phantom; a pinned last-rep→free-tail seam)

Took #0058 (joint solve misses a parallel across a rest, seed 200 error
`10.4 parallel_perfect 75/8->39/4: 79/67->76/64`). Implemented the finding's
stated fix -- a rest-aware merged grid: precomputed per-voice sounding masks,
tracked the last common-sounding vertical `(pcl, pcf)` in the `PairState`, and
gated the perfect-consonance guards (HC3/HC6/direct) and the cross-rep
`PairBoundary` veto on it (byte-identical for rest-free pieces; falsifiable
unit fixture). It did NOT clear the repro.

Instrumentation showed why: the two paralleling notes are in **two different
solves**. `79`@9.375 is the last note of the last normal repetition; `76`@9.75
is the **free tail's pinned opening seed**. Voice 0 rests across the seam. No
single merged grid spans 9.375 and 9.75, and the last-rep→free-tail seam has
**no boundary veto** (the `PairBoundary` cross-rep veto is only for non-last
reps; a last rep with a free tail gets `boundary=None`). So it is a
**continuity-pinned seam parallel** -- the #0054/#0060 structural class, not
the merged-grid phantom-sustain the finding described.

**Reverted** the rest-aware code (corpus-inert on the swept seeds -- it changed
no output -- so unjustified hot-loop complexity per "a validator that has never
failed proves nothing"). **Re-scoped #0058** with the corrected root cause and
a revised direction: a last-rep→free-tail seam veto that re-pitches the
resolvable side (the last rep's soft last knot / a deterministic tail-seed
re-pitch), prevention at source. Left `open`. No code committed; finding +
log + repro-offset typo (`29/4`→`39/4`) updated.

## 2026-06-19 — #0060 implemented (prevent the crossed rep seed at source; no hard veto)

A repetition could open with the upper-ROLE voice below the lower-ROLE
voice: the transposed skeleton's per-rep opening, with the fixed
`opening_octave`, can invert the hands, and the seed is the hard continuity
anchor the joint solve cannot move, so the follower sustains the crossing
(persistent, L004). `_uncrossed_opening_knots` (`episode_renderer.py`) now
shifts the whole follower knot set by the minimal whole octave(s) so its
realised opening sits on the correct side of the leader's, in the main
repetition path before the joint solve. The seed never opens crossed; the
#0059-corrected soft crossing cost handles the interior.

Deliberately did NOT add the realised-vertical hard crossing veto the
finding's Direction step 2 contemplated: the finding's own Asymmetry
section shows a per-position veto over-fires on L004-legal momentary
crossings, and concludes the persistent class must be prevented at the
opening register, not vetoed at realisation. So step 1 (prevention) is the
canonical fix; the hard veto is unnecessary and harmful.

Seed 42: both episode persistent crossings (bars 7-13, incl. the rep-2
seam) gone, hands cleanly separated (RH octave 4, LH octave 3); warnings
5 -> 3, errors 0. Corpus: persistent crossings fell on seeds 200/3331/42;
residue is the exposition and dominant-pedal paths (out of scope). No new
errors (seed 200's error is byte-identical to baseline -- the #0058
parallel-across-a-rest). Fixtures in `CheckUncrossedOpeningKnots`. Full
suite 555 green; `validate.py` OK.

## 2026-06-19 — #0059 implemented (joint-solve register costs in the realised base_pos+pl frame)

`solve_episode_pair`'s pairwise spacing and crossing costs compared the
leader pl against the follower pl directly, but a pl is an offset from each
voice's OWN `base_pos` and the two anchors differ -- so equal pls did not
mean equal register and the comparison was off by exactly
`reg_off = follower.base_pos - leader.base_pos`. Where the two voices
opened in the same octave/degree (`reg_off = 0`) the comparison was
accidentally right, which is why the bug was latent.

Threaded a required `base_pos` into `PairVoiceInput` (the same anchor
`_degrees_to_notes` uses) and folded `reg_off` into the follower's pl at
every register-distance site in the joint solve: the hard HC2 spacing
ceiling, `spacing_cost`, and `voice_crossing_cost`. Pitch-class checks
(parallels, dissonance via `_pl_to_degree`) were already frame-correct and
left untouched. Both renderer call sites (main rep, free tail) now pass
each voice's realised anchor.

Falsifiable fixtures in `CheckSolveEpisodePair`:
`check_register_costs_use_realised_frame` (pinned pair; total-cost delta
between `reg_off=5` and `reg_off=0` must equal the realised-frame
spacing+crossing delta, −78.0 -- collapses to 0 if the offset is dropped)
and `check_equal_anchors_are_register_invariant` (same-octave companion,
byte-identical when both anchors shift together). Full suite 551 green;
`validate.py` OK. Seed-42 surface: 0 errors / 5 warnings unchanged, mean
interval 3.52 → 3.32 (slightly smoother). Unblocks #0060.

## 2026-06-19 16:48 #0044 closed (resolved by #0054/#0057); split out #0059 + #0060 (hard-crossing-constraint blockers)

Took finding #0044 (episode free tail: upper voice plunges to C3 below the
bass for a full bar at the bar-12 seam -- detected, not prevented). It was
unblocked from #0054 with an instruction to re-confirm the repro and decide
whether voice crossing should become a hard realised-vertical constraint.

**Re-confirmed the repro: it no longer reproduces.** Lab compose
`full / Full / C`, seed 3331, `subject_max_span_diatonic: 10` -- the piece is
crossing-clean (no `voice_crossing` fault in `result.json`, no crossing
warning in the trace). At offsets 11.75-12.75 voice 0 now sounds E4/A4/G4/C4,
above voice 1 throughout, where it previously plunged to C3. The joint pair
solve (#0057) plus soft follower knots (#0054) restructured the free tail and
gave the solve the freedom to route the upper voice above the bass; the C3
pinned knot (this finding's lever) is now a soft knot the solve moves. No code
change was needed to close the repro -- marked #0044 `implemented` with a
`## Resolution`.

**Investigated the architectural question** (R014 ranks voice crossing
priority 2, "never relaxed", ABOVE parallel perfects, which are hard-vetoed;
crossing is only a soft cost -- an inversion of R014). Prototyped the obvious
fix: a hard crossing veto on the merged-grid vertical, mirroring the HC3
parallel veto, so the #0054 soft-knot mechanism would re-pitch around it. The
prototype surfaced two blockers and was REVERTED (it broke composition):

- **#0059** -- the solve's `spacing_cost` / `voice_crossing_cost` compare
  pitch levels across voices WITHOUT the per-voice `base_pos` offset, so they
  measure register in the wrong frame. Seed 42 rep 2: `reg_off=2`, the opening
  vertical realises a third apart yet the solve reads spacing 0 / no crossing.
  Threading `base_pos` into the comparison fixed the frame and moved the
  failure from rep 0 to rep 2 -- exposing the deeper blocker:
- **#0060** -- some repetitions OPEN already crossed at the hard seed knot
  (seed 42 rep 2: upper-role voice opens a third below the lower-role voice,
  the source of a persistent `voice_crossing` warning at offsets 7.75-9.06).
  The seed is the hard continuity pin the solve cannot re-pitch, so a hard
  veto yields infeasibility (`Joint pair solve failed at rep 2 ... pinned
  leader/seed conflict`), not a fix. Parallels never hit this because the
  planner avoids pinned-knot parallels; it does not avoid pinned-knot
  crossings. The crossed opening register must be prevented at the planner
  (#0015/#0008 territory) before crossing can be a hard solve constraint.

Also established the asymmetry that makes crossing un-like parallels: a
parallel is always illegal, but a crossing is illegal only when PERSISTENT
(>= half a bar, per the checker / L004), so a blanket per-position veto
over-fires on legal momentary crossings. The persistent class warrants a hard
guard, but at the opening register where it is decided, not at the realised
vertical where it is too late.

Full suite green (549 passed). Tree carries only finding-doc changes (the
solver/renderer prototype was reverted).

### Bob -> Chaz checkpoint (run-0001, the #0044 repro)

**Bob (perceptual).** The bar-12 into bar-13 turn now reads cleanly: the
right hand holds the upper register across the seam (E4 up to A4, back down
through G4 to C4) while the left hand stays beneath it -- you always know
which hand is which; the knotted, muddy moment where the top voice used to
dive under the bass for a whole bar is gone. Elsewhere the piece still has
four hard knocks on strong beats (around bars 9, 11, 23, 26) where the two
hands grind a tight interval with nothing to soften the landing -- those are
a different complaint, not this one.

**Chaz (architectural).** The `voice_crossing` warning that was the dominant
structural warning at onset 11.75 is absent from both `result.json` faults
and the trace. Root: the free-tail path now runs through
`solve_episode_pair` with soft follower knots (#0054), so the formerly pinned
C3 knot has solver freedom and the merged-grid solve places the leader above
the follower. The four residual faults are `unprepared_dissonance` at 8.5 /
10.0 / 22.0 / 25.0 -- the cadence-scoped R015 strong-beat family
(#0036/#0052 lineage), out of scope for #0044 and untouched by it.

## 2026-06-19 16:10 #0057/#0054/#0052 implemented -- episode joint pair solve; realised-parallel repair machinery deleted

Replaced the two sequential blind per-voice episode solves with a single
**joint pair solve** (`solve_episode_pair`) over the merged grid of both
voices' attack onsets. On that grid every position is a common offset, so the
realised vertical is always `(leader_pl, follower_pl)` and the hard
constraints -- parallel perfects (always) and unprepared strong-beat
dissonance (cadence-scoped, D012) -- are checked on the TRUE realised surface
(D013), preventing the defect at source (D008/D010) instead of repairing it.

A repetition pins every note as a knot, so a parallel baked into the
transposed subject+CS material has no solver freedom. The follower's interior
(and, on a directed free tail, last) knots are made **soft** (a tight window
with a steep pull): the skeleton stays exact except for the minimal step a
hard rule forces -- #0054's planner-side "nearest legal level", realised
through the one solve (A002). The window escalates (2->4->7) so the solve is
always feasible. Cross-rep and section-seam parallels (a per-rep solve's blind
spot) are prevented by a `PairBoundary` the solve's termination vetoes
paralleling into.

**Deleted** (the smell the operator flagged twice): `_rep_parallels`,
`_plain_skeleton_solve`, the cross-repetition look-back, the free-tail
`find_pair_parallels` fallback, the #0008 soft fallback, the independent-leader
fallback, `_voice_natural_notes`, and every "plain skeleton / left to the
checker (#0023)" trace. No repair line survives any swept seed.

**Bob.** Seed 13's two grinding parallel-fifth spots in the episodes (bars 8
and 22) are gone -- the lines now move independently where they used to lock.
Seed 123's run of five free-tail parallels is gone too. The episodes still
sing; nothing went stiff or organum-ish. Harmonic quality nudged UP (seed 13
0.600 -> 0.609). High confidence the episode parallels are gone on the targets;
the remaining blemishes are entry/stretto clangs (a different section) and a
couple of register crossings, both pre-existing.

**Chaz.** The architecture was inverted: the generator solved each voice blind
and a downstream pass detected-and-resuppressed what it produced -- a D008/D010
violation laundered as a D015 deferral. The joint solve makes the checker's
error conditions hard-infeasible on the realised surface, so the repair has
nothing left to do and is removed. The one residue a per-rep solve cannot see
-- the next rep's pinned opening -- is handed in as a boundary constraint, not
patched after. Soft knots are the load-bearing idea: the skeleton's authority
is kept (steep pull) but yields the minimal diatonic step exactly where a hard
rule would otherwise pin a defect, which is #0054's "constrain what gets
pinned" made literal. Falsified by fixtures that return None on a pinned
parallel / cadence dissonance and route around a free one.

Scope honesty: this drains the episode-realisation cluster (#0057 parallels,
#0054 pinned-degree correction, #0052 the bar-11 episode strong-beat
dissonance, now gone). It does NOT touch the SUBJECT/stretto clangs (#0050) or
the entry region -- a different solve -- which stay open. One residual,
#0058: a parallel between a voice's consecutive notes across a rest/gap (where
the merged-grid model assumes a sustain) is still missed; pre-existing,
non-regression.

## 2026-06-19 13:17 #0056 implemented -- exposition entry clangs (double counterpoint + R014 seed relaxation)

Fixed the recurring entry `unprepared_dissonance` (the 06-18 checkpoint's
loud blemish, bars 4-6 in all three seeds). Two compounding causes, both
verified; the 06-18 "knot-pinning" diagnosis below was REFUTED.

1. The CS was single counterpoint (consonant vs the SUBJECT) but the
   exposition plays it against the ANSWER. Now solved as DOUBLE counterpoint
   -- the answer is a second fixed voice in the CS1 solve (`generate.py`),
   its realised contour from `harmony.answer_pitch_levels` (shared with
   `exordium_recipe`).
2. Solver Step 2 seeded the CS degree set by interval to the TONIC (C03);
   the R014 relaxation fired only when that seed emptied ALONE, never when
   it left `{1,3,6}` and per-voice consonance then emptied THAT -- a lower-
   priority chord-membership rule manufacturing a false clang over R015.
   A/B proved 100% of the apparent duds were false. Fix: one shared gate
   `harmony.consonant_cs_degrees` (tonic seed, R014-relaxed to per-voice
   consonance; additive, feasible beats byte-identical), called by BOTH the
   solver Step 2 and a new cheap `countersubject.double_counterpoint_dud_beats`
   pre-screen so the solve and the filter agree by construction.

**Bob.** The downbeat collision when the second voice joins the theme is
gone on all three seeds -- the entries pair up cleanly. The closes still
land; the entry now reads as consonant. High confidence on the entries.

**Chaz.** The clang was never knot-pinning or a missing price; it was the
single/double-CP mismatch plus the R014 seed inversion. Removing the false-
dud wall also dissolved the subject-pool exhaustion at the default pool (no
widening needed). One consequence: removing the wall shifted seed 13's
subject selection, exposing episode parallel fifths (bars 8, 22) -- a
separate realised-surface mechanism, filed #0057.

Results: entry clangs eliminated on Full {42, 3331, 13}; full suite green
(541). #0051 (entry simultaneous-attack) implemented (superseded by #0056);
#0050 (stretto) unblocked, stays open as a separate mechanism; #0057 filed.

## 2026-06-18 Bob -> Chaz checkpoint: Full / seeds 13, 42, 3331 (after the harmonic + episode-clang fixes)

Pieces read: `output/ckpt_{42,3331,13}/full_C_*.note` (briefs/full.yaml,
default tunables). All three generate, 0 hard errors.

**Bob (perceptual).** The three pieces hold together -- clear entries,
the subject is recognisable, and the closes land cleanly: the minor
cadences sound their leading tone now (no hollow aeolian endings, high
confidence), and the approach to each cadence gathers instead of sagging
back on itself. One blemish recurs, and it is the loud one: nearly every
time the second voice joins the theme at an entry, the two collide on the
downbeat -- a second or a seventh that just sits there, unprepared (the
opening pair-up around bars 4-6 in all three seeds; again at the close
stretti, bars 22-29). High confidence: it reads identically across the
seeds and it is the theme's own entry, so the ear goes straight to it.
Two smaller interior rubs: a bare fourth mid-episode (seed 42 ~bar 15,
seed 3331 ~bar 12) and a spot where the right hand dips under the left
for about a beat (seed 42 ~bar 9, 3331 ~bar 10, 13 ~bar 30) -- medium
confidence on how audible, but the crossing is real. Free-tail rhythm
not yet separately audited (#0042).

**Chaz (diagnosis).** Bob's recurring entry collision = the
countersubject solve pinning a kopfmotiv-prefix / contour-locked knot
that forms a 2nd/7th with the FIXED subject on a strong beat; one legal
pitch level per knot, so the wired strong-beat price is inert. Root
cause filed as #0056 (CS-side sibling of #0054); repros #0050/#0051
re-pointed there; fix = constrain the CS knot at construction. The bare
fourth and the dip-under = episode-side: a register-dependent P4 (#0052)
and a leader-side persistent crossing (#0044), both on #0054; the
contour-locked follower 2nd/7th clangs are already prevented (episode
bar-8 cleared). The clean closes = #0045 cadence cantizans + the #0055
spelling contract (verified G#/C# sound). The gathered approach = #0053
(no dominant prep stamped before a self-prepared cadence). Cadence
leading tones and the retrogression are resolved; the entry clangs
(#0056) are the dominant remaining high-confidence fault, with the
episode crossings (#0044) next.



Goal: drain the finding queue to "Bob high-confidence clean" on Full
(`briefs/full.yaml`, default tunables) seeds 13/42/3331. Baseline: all
three feasible and error-free (seed 13 generates fine at default tunables
-- the #0030 infeasibility was specific to gesture_pool_bias 0.5). Warning
landscape: 18 unprepared_dissonance + 7 voice_crossing + 2 spacing across
the three, dominated by the #0054 knot-pinning family.

Landed (5 commits):
- **#0049 implemented** -- `_apply_dominant_prep` no longer drops the
  final V/V when an entry collapses the prep zone to one bar (gate on
  `is_final and j==0`, not `len(zone)==2`). Trace + fixture.
- **#0048 wontfix** -- the V->IV->V->I retrogression is in the cadence
  TEMPLATE not the grid; a grid relabel would be cosmetic. Superseded by
  the cheap #0053 guard.
- **#0053 implemented** -- don't stamp a dominant prep in front of a
  self-prepared cadence (composta/doppia open on their own pre-dominant);
  declarative `CADENCE_TEMPLATES_SELF_PREPARED`; trillata untouched.
  Removes the retrogression at the source. Fixture pair.
- **Leading-tone bonus infrastructure** (zeroed) wired through the
  episode solver -- a free-position nicety, NOT the fix for #0046/#0047.
- **Strategy correction (operator):** soft terms cannot close a finding
  whose target is skeleton-pinned (`episode_solver.py:996`, one legal
  pitch level per knot) or whose leading tone is left natural by
  line-scoped `spell_lines`. Re-dispositioned: #0044/#0050/#0051/#0052
  blocked_by [54]; #0046/#0047 blocked_by [55].

Remaining to reach the bar: **#0054** (knot-pinning -- the real lever for
the 25 dissonance/crossing warnings; episode skeleton + CS solve),
**#0055** (deterministic dominant-scoped spelling for #0046/#0047),
**#0042** (free-tail figure tiling), then the Bob->Chaz checkpoint on the
three seeds. Tree clean, full suite 535 passed.

## 2026-06-18 16:42 Harmony: minor cadences now sound their leading tone (#0045)

A full cadence in a minor key sounded a hollow, leading-tone-less
dominant (aeolian) — exactly the defect the HarmonicGrid was built to
cure, still live at the surface. Root cause, two layers:

1. The workhorse cadence template `cadenza_composta` (backing PAC, IAC,
   DC) voiced the dominant as soprano degree 2 over bass degree 5 — the
   cantizans clausula (7 -> 1) was in neither voice, so in two parts the
   leading tone simply didn't exist. `spell_lines` cannot raise a degree
   7 that was never sounded.
2. Even with the leading tone voiced, the grid modelled the whole
   resolution bar as tonic, while `cadenza_composta` holds the dominant
   across the barline (bass deg 5 spans approach-beat-3 through
   resolution-beat-2, resolving on beat 3). The leading tone sounded over
   a grid "T" slot, so `spell_lines` left it natural and the checker
   rejected any forced raise as `unwarranted_chromatic`.

Fix (both layers, canonical, no downstream patch):
- `data/cadences/templates.yaml`: `cadenza_composta` soprano
  `[4,3,2,1] -> [4,2,7,1]` (4/4 and 3/4). The 2 -> 7 step is a
  descending consonant third (not the augmented 3 -> 7 minor would
  force); `assign_octaves` places degree 7 just below the tonic, so
  7 -> 1 resolves up a semitone.
- `harmonic_planner._cadence_bar_protos`: the full-cadence resolution
  bar splits half-bar D (true V, held) | half-bar T (I for PAC/IAC, vi
  for DC). The two D half-slots across the barline are contiguous: one
  held dominant. The leading tone now takes its raise warrant
  (`raised_natural_pcs`) from a real D slot. The cadence renderer is
  unchanged — a renderer-local force was tried and discarded as the
  wrong layer (the grid is the single source of harmonic truth the
  checker reads).

Operator chose the `[4,2,7,1]` clausula (vs adding a 5th note).

Verified: freude C seed 42 -> G# 0 -> 1 (the Am cadence), C# 1 -> 2 (Dm
cadence), both warranted, 0 hard faults (was 0; the prior `forced`
attempt raised 2 `unwarranted_chromatic`, now gone). klage Am seed 42 ->
G# 3, including the home-key Am final PAC; 0 hard faults. Full suite
green (526 passed, 3 skipped). Two falsifiable guards:
`check_render_pac_minor_voices_leading_tone` (renderer voices the raised
deg 7) and `check_minor_full_cadence_resolution_warrants_leading_tone`
(grid held-dominant slot carries `raised_natural_pcs={7}`); both fail if
either layer regresses. Docs updated in the same commit: harmonic_grid.md
(resolution-bar split, half-bar-slots paragraph), design.md (cadence
cantizans).

Bob -> Chaz checkpoint:
- Bob: the minor sections no longer wash into the aeolian. Every minor
  cadence — the A-minor and D-minor episodes of the Freude piece and the
  home-key A-minor close of the Klage — now bites up into its tonic with
  a real leading tone, so the closes pull instead of sagging onto a
  hollow chord. The outer C-major cadences are unchanged to the ear
  (their leading tone was always the natural B). The soprano turns
  through the leading tone into the close rather than stepping flatly
  down to it.
- Chaz: the leading tone was emergent (respell-only); it is now voiced
  by the template and warranted by the grid. `cadenza_composta` carries
  the cantizans; the resolution bar's first half is a true-V slot whose
  `raised_natural_pcs` licenses the raise; `spell_lines` does the rest
  with no renderer special-casing. Scorer moved harm_q 0.600 -> 0.576,
  key_corr 0.851 -> 0.816 — expected and correct: a leading tone is a
  chromatic note that lowers Krumhansl diatonic correlation. Dashboard,
  not gate (ruling 7); the gate (zero hard faults) holds. Follow-ons
  filed: the episode dominant-prep pedal (#0046) and free episode
  dominants (#0047) still don't guarantee the leading tone outside
  cadences.

## 2026-06-18 15:52 Episode free-tail D013 parallel prevention (#0043)

Closed #0043: the episode free tail emitted a realised parallel octave at
a bar seam (lab full/C/3331, bar 12→13: bass C3/upper C4 → bass D3/upper
D4) that the solver never saw. HC3 samples parallels at the follower's
attacks against the leader resampled onto the follower grid; a leader
neighbour figure (D4–C4–D4) dipping to C4 *during the follower's sustain*
resamples to a static D4, so `both_move` is false and HC3 stays silent.
Same span as #0042; the realised-pitch leak class of #0023/#0028.

Fixed at source (D010, not a downstream re-check): the parallel hard
constraint now reads the leader's value at the common offset just before
each follower attack (latest attack < onset) via a new optional
`ExistingVoiceGrid.pre_pitch_levels`, used in the HC3/HC6 block only;
`None` falls back to the attack-sampled previous (other call sites
byte-identical). `_resample_pre_attack_pls` feeds it in the free-tail
follower solves. Output: the bass's two bar-13 pitches (D3, F#3) reorder
so the consonant F#3 (G-major leading tone, a sixth under the upper D4)
lands on the downbeat — same pitches, parallel gone.

Verify: seed 3331 hard_fault_count 1.0 → 0.0, no new fault; five-seed
batch (Freude C 42/7/13, Klage Am 99/2026) at gesture_pool_bias 0 AND 0.5
zero criterion-2 errors; pytest 521 passed/3 skipped; validate.py OK.
Bob perceptual checkpoint: clean improvement, ship it (Chaz pass not run).
Systemic root (attack-sampled `%7` vs realised surface, #0023/#0028)
remains a tracked follow-up.

## 2026-06-18 15:19 Lab: live intensity slider (re-humanise without recompose)

Operator wanted to twiddle intensity and hear it immediately. Since
humanisation is a deterministic post-pass, an intensity change needs no
recompose — only the performance pass + the WAV render repeat.

- compose now persists a self-contained replay record per run
  (`<run>.humanise.json`: mechanical notes + plan-derived phrase/thematic
  spans + metre/tempo/bar_length/base velocities/profile/home_key).
  `driver.build_humanise_sidecar` builds it; `humanise_events_from_sidecar`
  replays it at any intensity. compose itself now renders through this one
  path (round-trips through the dict; output unchanged, determinism held).
- `lab_core.rehumanise_wav(run_id, intensity, sf2)` replays the sidecar,
  writes `<run>.i<X>.mid`, renders WAV. `GET /api/run/<id>/wav?intensity=X`
  routes to it (no query = the stored genre-default .mid, as before).
- Lab transport gains an intensity slider (debounced, re-renders in place;
  HQ run playback only — auditions have no sidecar). Listen-only: find a
  value, then set the genre's humanisation_intensity. Per-URL caching
  makes re-twiddling a prior value instant.

Verified end to end (compose → run-9999 → rehumanise_wav): i0.00 -> 2
velocities (mechanical), i0.80 -> 21 (70–90); both WAVs render, no
recompose. Two new falsifiable driver checks (sidecar replay: zero
intensity == mechanical; higher intensity changes the render). Full suite
green. Frontend slider wired but unverifiable headlessly — needs operator
confirmation in the running lab.

Bob -> Chaz checkpoint:
- Bob: the dial now does what the ear wants — nudge it and the same piece
  loosens or tightens within a second or two, so you can settle a genre's
  level by listening rather than guessing a number.
- Chaz: one replay path serves both compose and the slider (the slider
  hears exactly what compose will render at that value); the sidecar is
  self-contained so re-humanise needs no plan reload; determinism (A005)
  intact; the lab mutates only its own run dir (listen-only, no data
  write-back). The src-path insert in lab_core is the one wart — the lab
  process reaches into src lazily; acceptable, isolated to the function.

## 2026-06-18 15:03 Humanisation intensity is a genre-owned knob

Operator ruling: performance is out of scope, humanisation is the one
exception, and it should be a single intensity knob the operator twiddles
per genre. Implemented exactly that.

`humanisation_intensity` (float in [0, 1]) is now a `data/genres/
*.genre.yaml` field (all three shipped genres set 0.35). It overlays via
the brief like any genre field, is validated to [0, 1] at resolve time
(faulty YAML rejected with a clear message — not deep in the renderer),
and rides on `ResolvedBrief.humanisation_intensity`. `driver.compose`
threads it into `humanise(intensity=...)`. `HUMANISATION_DEFAULT_INTENSITY`
(0.35) is the fallback when a genre omits it; the field defaults to that
constant so the existing `ResolvedBrief` constructors/tests are
unchanged.

Pipeline check (seed 42 invention): genre 0.35 -> soprano vel 81–90,
1378 ticks of timing shift; brief override 0.80 -> 77–90, 3067 ticks. The
knob bites end to end. Two new falsifiable resolver checks (genre value
flows + brief override; out-of-range rejected). Full suite green.

Bob -> Chaz checkpoint:
- Bob: one dial now sets how much each genre breathes. At 0.35 the
  invention is gently inflected; pushed up it visibly loosens — more
  rubato, wider dynamics. The right single control to find a genre's
  level by ear.
- Chaz: intensity is data (A003), owned by the genre, validated at the
  brief boundary, and flows genre -> ResolvedBrief -> compose -> humanise
  as a pure float — determinism (A005) untouched. The field default ties
  to the one constant (no duplicated 0.35), and the brief override is
  free via the existing genre overlay; no new override path invented.

## 2026-06-18 14:39 Finding 0039: humanised melody no longer saturates at the ceiling

The humanisation dynamics layer hard-clamped each note's velocity
independently, so the high melody voice — whose contour + balance +
metric boosts overshoot the narrow harpsichord window (70–90) — collapsed
onto velocity 90, erasing the phrase envelope exactly where it matters.

Fix in `src/humanisation/dynamics.py` `apply_dynamics`: compute every
note's raw expressive velocity, then fit the whole set into the window
with a new global `_fit_to_window` — slide the relief in when it already
fits (no stretching, which would re-blatantise), linearly compress only
when it is wider than the window, order always preserved. Global (one
mapping for all voices) keeps the inter-voice balance; per-voice would
erase it. Operator approved the audio A/B.

Seed 42 @ intensity 0.35: soprano ceiling-pinned notes 11/142 -> 1/142,
soprano spread 81–90, bass 70–78 (balance intact). New falsifiable
check rejects the old flat-top. Full suite green.

Bob -> Chaz checkpoint (read before/after .mid + rendered WAVs):
- Bob: the soprano had a plateau at the top — every climb arrived at the
  same loudness, so the line stopped phrasing once it got high. After the
  fix the arc is continuous again: the high notes still lead but breathe
  within a real range, and the bass keeps its place underneath. The
  relief is there without tipping back into the "too blatant" zone.
- Chaz: the fix is at the source (the velocity model), not a downstream
  patch (D008). One global mapping preserves inter-voice balance; the
  slide-not-stretch rule keeps an already-fitting relief unamplified;
  determinism (A005) holds — `_fit_to_window` is a pure function of the
  note set.

Also filed finding 0042 (episode free tail over static harmony renders as
rhythmically dead crotchets) — a separate composition defect, not part of
this fix.

## 2026-06-18 12:17 Lab UI: toolbar labels, panel hide-toggles, resizable faults

Three operator-requested tweaks to tools/lab/static/index.html (no
finding -- feature requests, not defects):

1. Toolbar selects now carry visible labels: Genre / Affekt / Key / Arc /
   Family (wrapping `<label>`s; the rich tooltips stay on the selects).

2. The group-chip bar is reworked. `all groups` and `changed only` remain
   the exclusive knob-filter mode (`state.chip` is now just all|changed).
   The remaining chips are sorted by title and each became an independent
   show/hide toggle for its own panel: click dims the chip (`.chip.off`,
   line-through) and removes the panel; click again restores it. New
   `state.hidden` (groupId -> true) drives the skip in renderGroups; it
   and the filter mode persist in localStorage and restore defensively.

3. The faults list under the piano roll is vertically resizable
   (`resize: vertical`, height 110px, min 28px, max 70vh).

Verified live against an isolated worktree server on :8766 (so the real
:8765 build and the served file were untouched): labels render; chips are
alphabetical; hiding countersubject dimmed its chip and removed the
panel; the hidden state survived a reload and toggled back on a second
click; faults computed style is resize:vertical. Persistence/markup/CSS
only; no generation/realisation or .note/.mid output changes.

## 2026-06-18 12:02 Lab subject candidates now survive a page refresh

Operator (browser walkthrough): generated subject candidates vanish when
the page is refreshed.

Root cause (finding 0041): candidate cards live only in
`state.candidates` (tools/lab/static/index.html). `persist()` saved the
toolbar/knobs/brief to localStorage but not `candidates`, `restore()`
never read them back, and the three mutation sites (generate push,
per-card delete, delete-all) only re-rendered -- never persisted. Library
keepers survived only because they are stored server-side.

Fix: `persist()` includes `candidates`; `restore()` restores them
defensively (non-array/garbage -> []) and re-renders; the three mutation
sites now call `persist()`. `_brief`/`_overrides` provenance round-trips,
so restored cards still save/verify/compose. Verified live: generated
seed 3330, reloaded the real page, the localStorage blob survived and the
fixed restore repopulated state.candidates (1) and rendered the card (1
DOM card); the unpatched served file dropped to 0 on the same reload.
Persistence-layer only; no generation/realisation/`.note`/`.mid` output
changes (nothing for Bob to re-assess).

## 2026-06-18 11:29 Lab piano-roll: right margin so final notes are not clipped

Operator (via browser walkthrough): in the library widget, subject
`full-C-3331` -> **pair** drops the last few notes off the right edge.

Root cause (finding 0040): `drawRoll` (tools/lab/static/index.html)
mapped the musical extent `[0, maxOff]` onto `[GUT, W]` with a left
gutter but no right margin, so any note ending at `maxOff` landed on the
canvas boundary `x = W` (then clipped by the `cv.width = W*dpr`
truncation). Conspicuous in pair view because both voices terminate at
`maxOff` at once.

Fix: reserve `RPAD = 12` and map onto `[GUT, W - RPAD]`; notes, bar
lines, playhead and octave guides inherit the margin. Verified live in
the browser: rightmost note edge 789px (= W, 0 margin) -> 777px (12px
margin), zero notes at/beyond W, final subject + CS notes fully drawn.
Visualisation-only change; no generation/realisation/`.note`/`.mid`
output is touched, so pipeline output is unchanged (nothing for Bob to
re-assess).

## 2026-06-17 23:00 Humanisation is now the default renderer (everywhere)

Operator: wire 0.35 in as the default renderer everywhere. Flipped
`driver.compose(humanise_profile=...)` from None to
`HUMANISATION_DEFAULT_PROFILE` ("harpsichord/baroque", new constant), so
every composed .mid is humanised at intensity 0.35 — the single seam all
renders pass through, so the lab (shadow_runner) and gesture_sweep
inherit it automatically (they call compose() without the arg). The
.note artifact and the checker/scorer still see mechanical notes.
`compose_cli.py` defaults to humanised with a `--mechanical` escape
hatch; `compose(humanise_profile=None)` is the programmatic opt-out.

Verified: default CLI render → 20 distinct velocities / 238 shaped
onsets; `--mechanical` → 2 velocities / on-grid. New falsifiable guard
(`check_humanisation_is_the_default_renderer`) pins the default-on
decision. Full suite green. Doc banner updated to say "default renderer".

## 2026-06-17 22:52 Humanisation: intensity dial + melody-only lead (too blatant)

Operator's verdict on the first cut: idea right, far too blatant. Two
causes and fixes:

- The melodic-lead model advanced the melody AND delayed the
  accompaniment, splitting every simultaneity into a ~36 ms flam. Now
  only the melody advances (more correct; halves the separation).
- Everything ran at full strength. Added a single `intensity` dial in
  [0, 1] (`HUMANISATION_DEFAULT_INTENSITY`, default 0.35) that scales
  timing shifts, dynamic deviations and articulation gates toward the
  mechanical original. `intensity=0` is bit-for-bit mechanical; 1.0 is
  the raw model. Threaded through `humanise()`, exposed as
  `tools/humanise_midi.py --intensity`; `driver.compose` uses the
  default. Operator chose 0.35 by ear.

Two new falsifiable checks (zero-intensity is mechanical; higher
intensity shifts onsets further). Full suite 519 passed / 3 skipped.

Also added `tools/humanise_midi.py`: humanise any standalone .mid (reads
tempo/metre/key, channel = voice, bar-grouped phrases, project writer).
Used it to produce output/lab/run-0027 from run-0026 (gitignored).

Bob → Chaz checkpoint: Bob — the flam is gone, the melody leads by a few
ms, dynamics sit near the base; it now reads as a player breathing, not a
special effect; 0.35 is the keeper. Chaz — the dial is a clean single
control (lerp toward the mechanical value at every stage), determinism
and the composition/performance split are unchanged.

## 2026-06-17 22:38 Port the humanisation engine into src/ (deterministic)

Operator wanted to hear whether humanisation is a worthwhile avenue, then
asked to port the engine. Reassessing the Tier6 `humanisation/` profiles
turned up the full picture: a real design doc (`docs/Tier5_Guides/
humanisation.md`, with KTH calibration) AND the engine it specifies,
fully built (~2,240 lines) in the retired andante project. Sérenda had
salvaged the doc + the profile YAMLs but not the code.

Ported the engine to `src/humanisation/` (profile, analysis, timing,
dynamics, articulation, engine — 7 modules) adapted to Sérenda's model:
times in whole-note Fractions (the `metric_weights.yaml` grid matches
that unit exactly — no conversion), velocity produced by the layer
(composition has none), and phrase/voice context derived from the
FormalPlan (sections, entries) instead of andante's `lyric` string. The
layer is decoupled from domain types (A006): it takes a `SourceNote`
Protocol and primitive phrase/thematic tuples; the driver adapts the
plan. Wired into `driver.compose` behind opt-in `humanise_profile`
("instrument/style") and `compose_cli.py --humanise`; it shapes only the
rendered `.mid` (checker/scorer/`.note`/returned notes stay mechanical —
performance is not composition).

Determinism (A005): the two andante RNG models (stochastic drift, touch
variation) were dropped, not faked. The layer is a pure function of its
inputs; re-running the humanised compose gives a byte-identical `.mid`
(md5 verified). All constants in `common/constants.py`; profiles are data
(A003). 11 new falsifiable checks (each validator ships a rejection
fixture); full suite 517 passed / 3 skipped, unchanged.

Cleanup: created live `data/humanisation/` from the Tier6 profiles minus
the byte-identical `performance/` duplicate; deleted that duplicate from
Tier6; fixed the design doc's §5.1 schema drift (it documented
never-shipped key names) and added an implementation-status banner.
Follow-ups filed: finding 0039 (melody velocity saturates at the ceiling
post-clamp) + todo.md items (validation corpus, A001 declarative-rules
pass, planner-side seeded stochastic).

Pipeline run: `briefs/v1_freude_c.yaml` seed 42, mechanical vs
`--humanise harpsichord/baroque`. Same 258 notes; humanised `.mid` has 21
distinct velocities (70–90, the harpsichord window) vs 2, and all 258
onsets shaped off-grid vs 0. Rendered both to WAV (Harpsichord_Zell) for
the operator.

Bob → Chaz checkpoint (read the rendered output):
- Bob: the sewing-machine grid is gone — downbeats lean late, the melody
  speaks just ahead of the bass, the line breathes through the phrase.
  Clearly worth pursuing. Reservation: the soprano pins to the ceiling
  and loses its dynamic arc; the rubato is mild and a touch regular.
- Chaz: the layer sits cleanly after composition, determinism holds, and
  it never imports domain types. Three diagnoses — velocity is summed
  then clamped, so the melody saturates (filed 0039); the models still
  use per-note `if` accumulation (A001 follow-up); and the §5.1 doc drift
  (fixed this commit).

## 2026-06-17 21:45 SessionStart hook: auto-load CLAUDE.md mandated files

Operator asked to guarantee (not just nudge) that CLAUDE.md's four
mandated foreground files are in view each session. Added a committed
`.claude/settings.json` with a `SessionStart` command hook (bash) that
prints `docs/Tier1_Normative/laws.md`, `v1_plan.md`, `workflow/chaz.md`,
`workflow/bob.md` (~21 KB total) to stdout, which Claude Code injects as
session context. Paths are relative to the project root, so it works in
the main checkout and every worktree. Committed (operator chose project
scope) so it applies to all current/future checkouts. JSON validated;
the stored command was executed verbatim and reproduces the four files.
Takes effect next session (the settings watcher does not pick up a
file that did not exist at session start; `/hooks` or restart reloads).

Bob → Chaz checkpoint N/A: tooling/config only, no composition output.

## 2026-06-17 21:30 lab soundfont bootstrap (setup_soundfonts.py)

Publishing prep. The lab's optional HQ render needs a `.sf2` under the
gitignored `fluidsynth/`; a fresh public clone has none (banks are large
and often non-redistributable) and falls back to the browser synth. Added
`tools/lab/setup_soundfonts.py`: downloads a free, redistributable bank,
verifies it against a pinned size + SHA-256 (fail-closed — prints both
digests on mismatch), handles both bare `.sf2` and `.zip` downloads
(zip: per-member CRC check + largest-`.sf2` extraction), confirms the
RIFF/sfbk header, and installs atomically. Idempotent; resolves the
target folder exactly as `lab_core` does (`$SERENDA_FLUIDSYNTH_DIR` →
`<repo>/fluidsynth`, `--dir` overrides). Stdlib only.

Three pinned sources, all checksums computed from the actual files:
`Harpsichord_Zell` (musical-artifacts #728, ~420 MB, **default** — the
pipeline composes for harpsichord), `GeneralUser_GS` (Dropbox zip,
~28 MB), `FluidR3_GM` (archive.org GM+GS, ~144 MB). `lab_core`'s
`SF2_PREFERRED_DEFAULT` flipped `MuseScore_General` → `Harpsichord_Zell`
so the lab reaches for the harpsichord first when present (safe fallback
to alphabetical-first when absent; no soundfont required). README and
file list updated.

Verified: ran the script for real — GeneralUser_GS (zip path) and
FluidR3_GM (bare-`.sf2` path) both download/verify/install and stay
gitignored; re-run skips (idempotent); Harpsichord_Zell URL HEAD confirms
live + Content-Length == pinned. 23 falsifiable network-free checks
(header detection, checksum/size mismatch, non-sf2 zip member, empty
archive, registry well-formedness) ship in
`tests/setup_soundfonts_test.py`. Full suite green (506 passed, 3
skipped) on the combined state after rebasing onto #0037 + #0038;
validate.py OK.

Bob → Chaz checkpoint N/A: tooling only, no composition output changed.

## 2026-06-17 20:05 #0037 -- CS suspension reward self-vetoes (implemented)

The CS suspension reward (`suspension_*_bonus`, live at 60/40) was worse
than dead: its held shape `pl[k]==pl[k-1]` was forbidden by the adjacent-
repeat ban, the a==b-free span table, AND Step 2's consonance gate, so
`b_eq` was always false -- it priced a shape the model could never build.

Fix (the finding's order):
1. **Model** -- `solver.py` reifies a suspension only at sanctioned
   interior strong indices (gated on the weights AND a single fixed
   voice): a held repeat `d[k]==d[k-1]` admitted only as a prepared
   (consonant-prep), dissonant, down-by-step-resolving suspension. The
   span table gains the held tuple, the repeat ban skips it, Step 2
   allows `consonant OR held`. Off the path: byte-identical.
2. **Realisation (A007)** -- `_tie_suspensions` promoted to
   `harmony.tie_suspensions`, called by the statement realiser (CS gate),
   episode, entry, and exordium renderers. The solver's re-articulated
   repeat is merged into the sustained note R015 accepts, so the CS gate
   KEEPS the suspension it used to decline and every surface agrees.
3. **Prep definition** unified on the checker's tie (repeat->tie;
   cadence template already realises a sustain).

Scope: single fixed voice (2-voice CS-vs-subject); the fugue's CS2
(multi-fixed-voice) is excluded -- a suspension reified against one voice
cannot stay prepared against a second. The xfail fixture was unsatisfiable
(the fixed voice never moved between prep and resolution); replaced with a
satisfiable one. Tests: ex-xfail asserts a true consonant-resolving
suspension (a chain of two); a tie/R015 test asserts the re-articulated
surface faults and the tied surface does not. Full suite 482 passed, 3
skipped (fugue CS2 best-effort), 0 failed. Determinism holds.

### Bob (perceptual)

The countersubject can finally lean. Where before every strong beat had
to land clean -- the lower voice forbidden from holding a note into a
clash -- it now prepares a note on a weak beat, holds it as the upper
voice moves to bite against it, and eases down a step to resolve. That
suspended ache, held and released, is the single most baroque thing the
two-voice writing has been missing; it was specified, weighted, and
silent. In the invention it sings cleanly and resolves where it should.
The fugue's denser bar shows a few more passing stings at the entries --
but those are at the seams, not where the lower voice suspends; the
suspensions themselves are clean.

### Chaz (architectural)

The reward keyed on `pl[k]==pl[k-1]`, unreachable under three hard
constraints, so the bonus priced an empty set -- dead, not merely self-
vetoing. The reification opens the adjacent-repeat ban, the span table,
and Step 2 at exactly the sanctioned suspension index and gates the whole
block on a single fixed voice, so the subject path and every multi-fixed-
voice solve stay byte-identical. The realisation half was an A007 break:
`_tie_suspensions` lived only in `episode_renderer`, so `realise_statement
_voices` (the gate) and the entry/exordium renderers emitted the held
note as a re-articulation `check_piece` rightly flagged. Promoting the
merge to `harmony` and routing all five paths through it makes the gate
verdict and the rendered surface identical. The +3 fugue warnings are at
entry/seam onsets, never at a held-note onset -- a CS1-changed entry-clang
shift (#0036), not an untied suspension.

## 2026-06-17 19:10 #0038 -- final-cadence soprano/bass span breaches spacing ceiling (implemented)

The bar-29 spacing warning (31 semitones, ceiling 30) on the seed-3331
close was intra-cadence: the cadential soprano climbs to its apex (D5)
while the bass descends onto a low dominant pedal (G2). `_octaves_for`
only coupled the first note, so the running span went unchecked.

Fix (the finding's preferred mechanism -- lift the pedal, keep the
soprano climax): `cadence_planner._octaves_for` now assigns the soprano
first at its arc register, then re-seats the bass in a window floored at
`sop_max - PIECE_MAX_SPACING_SEMITONES` and capped below the soprano floor
**only** when the arc register would otherwise breach. Best-effort when
the instrument range cannot close the gap (no crossing, no assert; L003
soft hint, L025 explicit octaves, X001 no post-realization fix). On the
re-compose the bar-29 pedal rose G2->G3 (gap 19); the spacing warning is
gone (9 -> 8 warnings), no new fault. Interior cadences (bars 14, 20) do
not breach and are untouched. Falsifiable test added; full suite 484.

### Bob (perceptual)

The final cadence no longer gapes. Before, the top voice reached its peak
while the bottom sat on a low pedal a hair too far below -- a hollow at
the very close. The pedal now sits a register higher, the two voices
close the distance, and the cadence lands as one gesture instead of two
strata. The soprano's climb to its peak is untouched -- that was the
point: pull the floor up, not the ceiling down.

### Chaz (architectural)

`_octaves_for` was first-note coupling only (soprano = bass_first + 16),
blind to the running span; the cadenza_trillata bass arc register (41,49)
seated the pedal at G2 while the soprano apex realised at D5. Inverting to
soprano-first exposes sop_max/sop_min; a conditional bass re-seat
(triggered by `bass_register[0] < sop_max - ceiling`) lifts the pedal into
a fitting window above the breach floor. The lift is gated on the breach
so non-breaching cadences keep their arc register; the realiser
(cadence_renderer) reads the planner's explicit octaves unchanged.

## 2026-06-17 18:36 #0035 + #0036 -- terminal-PAC dominant prep + priced CS strong-beat dissonance (implemented)

**#0035 (terminal PAC reached with no dominant preparation).** Chose
option A -- reserve a pre-cadential bar at the source of the squeeze.
`entry_planner.plan_entries` peroration fallback no longer goes flush
against the close (`final_start - entry_bars`, zero prep bars); it
reserves at least one bar (`final_start - entry_bars - 1`), and when no
prep-reserving position fits, drops the peroration so the freed bars
become the grid's dominant-prep episode. Spec updated
(entry_planner.md). Falsifiable test in formal_planner_test (forces the
old flush path; falsified under the reverted code).

**#0036 (unprepared strong-beat dissonance should be priced).** Audit
found no existing CS-objective consonance term (Step 2 is a hard attack
gate; `oblique_motion_bonus` dead; `_count_harsh_contacts` is a
selection-layer sibling that misses class-1 ninths). Added a wire-but-
zeroed CS objective term pricing the fixed-voice-attack-during-CS-sustain
vertical by degree class (seconds/sevenths above fourths), exempting a
downward-step resolution (suspension). Weight in cs_weights.yaml defaults
0 -> byte-identical. Two-arm falsifiable solver test.

Full suite green (483 passed, 1 xfailed). Pipeline (seed 3331, full,
span-10 override) re-composed deterministically.

### Bob (perceptual)

The close finally breathes before it lands: there is now a clear bar of
dominant tension leaning into the final cadence, where before the music
threw itself straight from the last close-packed entry into the cadence
with nothing to set it up. That is the real gain -- the ear is prepared
for the end. Two things are unchanged. The final sonority's outer voices
still yawn apart at the penultimate bar -- the top voice climbs to its
peak just as the bass sinks onto its lowest holding note, and the middle
falls hollow. And the upper voice still bumps against held notes on the
strong beats of the entries -- a seventh, a ninth -- the same small
stings as before; nothing was asked to smooth them yet.

### Chaz (architectural)

#0035: the flush peroration fallback in `entry_planner.plan_entries` was
the root cause; replacing it so the placement reserves >= 1 episode bar
makes `harmonic_planner._apply_dominant_prep` find an episode-owned bar
(28) and emit a V pedal -- the "dominant prep skipped" trace decision is
gone. The bar-29 spacing breach is a separate data flow: the final
cadence's octaves come from `cadence_planner._octaves_for`, whose
soprano-to-bass coupling is a first-note-only target and does not bound
the running span; it is intra-cadence, not an inherited entry octave, so
it is unaffected by the placement change. Split to #0038. #0036: the new
objective term is guarded by a zero-default weight, so it adds nothing to
the model on the frozen path -- the unchanged warning set on this run is
expected; the term is the in-solve gradient the operator will calibrate
against an audition, not a default move.



The operator's lab is launched detached with no console
(`pythonw.exe tools/lab/serve.py`), so `sys.stderr is None`. Every route
worked except `/api/compose`, which closed the connection with no
response -> the browser showed "Failed to fetch". Reproduced against the
operator's running server (PID 22708) and a fresh detached `pythonw`;
the same code under `python.exe` (valid stderr) composes fine, which is
why it never showed in terminal-launched dev runs.

Cause: `LabHandler.log_message` logs ONLY `/api/compose` to cut
polling/static noise, delegating to `BaseHTTPRequestHandler.log_message`,
which does `sys.stderr.write(...)`. That call is reached from
`send_response` BEFORE the body is written, so on `None` stderr it raises
`AttributeError` mid-response and the socket closes empty. The override's
`/api/compose` gate is exactly why this one route crashed and the rest
did not.

Fix (tools/lab/serve.py): `log_message` early-returns when
`sys.stderr is None`; added `import sys`. A logging side-effect must never
kill a request. Regression test `tests/serve_test.py` drives the logger
with `sys.stderr = None` on a `/api/compose` line -- it fails with the
original `AttributeError` pre-fix and passes after. Verified the fix on a
detached `pythonw` server: `/api/compose` now returns `{"job": "..."}`.
Full suite: 479 passed, 1 xfailed.

NOTE for the operator: the running server PID 22708 is the old code; kill
it and relaunch to pick up the fix.

## 2026-06-17 17:30 #0033 -- episode planner tolerates an unviable kopfmotiv skeleton (implemented)

After #0032 unlocked gesture pairs at the generator, seed 44 still failed the
full compose: `episode_planner.extract_all_skeletons` aborts on
`assert "kopfmotiv" in skeletons`. Confirmed cause: the kopfmotiv zone
`[0, 1/2)` holds the 3-note triadic head, but the chosen CS opens with a single
1/2 note spanning it -> 1 CS note < 2 -> kopfmotiv skeleton unviable while
fortspinnung is viable (10 CS notes). Pre-existing on master (fails identically).

The invariant was wrong: episode planning needs SOME viable paired skeleton,
not kopfmotiv specifically, and `_select_skeleton` already cycles to the first
available source. Fixed at the episode layer (NOT by constraining the CS solve
to subdivide the kopfmotiv zone -- that would re-introduce the #0032
over-constraint trap): `extract_all_skeletons` asserts `skeletons` (>= 1
viable) instead of `"kopfmotiv" in skeletons`; `_select_skeleton`'s unreachable
fallback returns any available skeleton instead of `skeletons["kopfmotiv"]`.

Byte-identical for every pair whose kopfmotiv zone is viable; only previously
CRASHING pairs change (now compose via fortspinnung). Verified: seed 44 composes
(36 bars, 277 notes, no parallel_perfect); 42/99/7/13/2026 unchanged; full
pytest 477 passed / 1 xfailed; two new falsifiable tests
(`tests/episode_planner_form_test.py`). Docs: `episode_planner_v2.md` skeleton
sections updated (doc drift). #0033 -> implemented.

**Bob (perceptual):** seed 44's ascending-triad gesture invention now plays end
to end -- its episodes spin out the fortspinnung material (the head's zone was
too compressed to seed episodes), which is idiomatic. Nothing else changes to
the ear.

**Chaz (architectural):** same lesson as #0032, one layer down -- enforce
requirements at the layer that can satisfy them, not by tightening an upstream
solver. The episode planner already had the machinery (skeleton cycling) to
cope with a missing source; the only defect was a too-strong assert encoding a
false invariant ("kopfmotiv always viable"). Relaxing it to "some skeleton
viable" is byte-safe and unblocks the gesture pieces #0028/#0032 unlocked. The
gesture-rendering chain (#0027 admission -> #0028/#0032 CS coupling -> #0033
episode skeleton) is now clear end-to-end for the tested seeds.

## 2026-06-17 16:14 #0032 -- CS realised-pitch coupling moved from hard veto to selection filter (implemented)

#0028 was closed on master (objective-torvalds) by encoding the realised-pitch
D013 coupling as a HARD CP-SAT veto (solver Step 8c). Diagnosis (reproducer
`tools/lab/_falsify_cs.py`) showed that veto over-constrains the CS solve to
infeasibility for gesture subjects with abundant clean CS -- seed 2026's
gesture CS went feasible (21 clean) -> no feasible CS at all, gesture dropped;
raising the rhythm cap 40->400 did not recover it.

Reworked per the operator's generate-and-test design: removed Step 8c and
`_add_realised_parallel_constraints` from the solver; added the shared
realiser `harmony.realise_statement_voices` (the pair gate
`generate._pair_statement_faults` now calls it too -- byte-identical, no
duplication); added `countersubject._cs_realised_clean` and wired it into
`_solve_best_cs_safe` -- for a gesture-led solve, solve freely, DECLINE any CS
whose realised statement walk has a D013 parallel / unprepared dissonance
(the `check_piece` authority), pick best-by-score among the clean, early-exit
on clean count, drop the cap for that path. A selection filter cannot make a
clean-feasible CS disappear; a hard veto can.

Verified: full pytest 475 passed / 1 xfailed (replaced the 8c solver test with
a falsifiable filter test). Byte-identical for non-gesture pieces by
construction (enumerated subjects carry no pitch_levels -> filter skipped, cap
kept, 8c was already inert). Gesture rendering: seed 44 + 99 render
(triadic_ascending_3); seed 42 newly renders dance_bourree_upbeat AND
composes; seed 2026 CS no longer infeasible (regression fixed) though its
gesture still drops downstream. Compose: 42/99 gesture pieces compose, 7/13/2026
enumerated compose; seed 44 fails compose on BOTH master and this branch
(pre-existing episode-planner issue, filed #0033). Findings: #0032 implemented,
#0028 annotated superseded, #0033 (episode kopfmotiv-skeleton) opened.

**Bob (perceptual):** the first audible payoff of the whole gesture thread --
seed 42's Freude invention now opens with the bright bourree-upbeat head
instead of a plain enumerated line, and it actually plays through. Seeds 44/99
carry the ascending-triad head. Nothing else changes to the ear: the plain
inventions sound exactly as before.

**Chaz (architectural):** the fix relocates the D013-coupling enforcement from
INSIDE the search (a hard veto that can empty the feasible set) to AFTER it (a
filter over solved candidates), which is the right altitude for a check that is
expensive/awkward to encode exactly in CP-SAT -- proven by 8c being both
over- and under-tight. One realisation now feeds both the gate and the filter,
so they cannot drift. Blast radius is contained to gesture-led solves;
everything else is byte-identical. The newly exposed episode-skeleton obstacle
(#0033) is the same one-layer-down pattern #0028 itself was relative to #0027.

## 2026-06-17 14:12 #0031 -- lab "generate" parallelism restored (implemented)

User report: a 10-subject lab generate was slow with CPU at a few percent;
parallelism wasn't working. Diagnosis: `subject_runner.py` only takes its
`ProcessPoolExecutor` branch when a batch has >1 seed, but the UI's
`generateCandidates()` issued ONE `/api/subjects/audition` request per seed
(`seeds: [seed]`) in a sequential await loop. Every subprocess saw one task,
took the sequential fallback, and paid a full `build_shadow`/spawn/`drop_shadow`
per seed -- 10 CP-SAT solves serialised on one core. The server's
`_compose_lock` is a second wall (concurrent browser requests would serialise
anyway), so parallelism can only live inside one multi-seed subprocess.

Fix (operator ruling: single batch): `generateCandidates()` now sends the full
seed list in one request; `subject_runner` gets `len(tasks) == count`, spreads
the solves across cores, and builds the shadow once. Tradeoff accepted -- cards
arrive together at batch end, stop cancels the whole batch.

Verified via `lab_core.audition_batch` (8 seeds, invention/Freude, 48-core box):
one 8-seed batch 109s vs eight single calls 260s (2.4x); pair hashes
bit-identical per seed (determinism preserved). Residual gap from 8x is per-seed
solve-time variance -- the batch finishes with its slowest seed, not a
serialisation bug. README and finding #0031 updated; full suite green.

**Bob (perceptual):** nothing changed to hear -- the candidates a 10-seed
generate produces are byte-for-byte the same pairs, just delivered as one strip
that lands sooner instead of trickling in.

**Chaz (architectural):** the fix moves the fan-out boundary to the only layer
that can exploit it. Parallelism was implemented one layer too deep
(`subject_runner` over a batch) while the caller fragmented the batch into
size-1 requests; the lock made browser-side fan-out a dead end. Sending the
whole strip as one batch is the canonical seam -- one shadow, one lock
acquisition, N solves across cores -- and it preserves determinism because each
`_one_seed` generate is independent and seed-pure.

