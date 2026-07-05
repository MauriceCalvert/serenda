# Completed

## 2026-06-27 (23:51) — Phase alpha: capability-first episode register authority (#0111/#0110)

Part A of road3 (instrument-capability-first), Stage 2-3 on the EPISODE path,
on the cherry-picked Stage 0 (VoiceCapability port) + Stage 1 (CS compass rebind).
Closes #0111 (ranges) and #0110 (its symptom).

WHAT LANDED (src/episode/):
- Stage 2.1 (D010 PREVENT): a per-pl capability membership filter
  (solver_types.cap_filter_pls) fed by the compass in the solver's base_pos
  pl-frame (render_grids.capability_pl_bounds) bounds every free-note + soft-knot
  enumeration at ALL THREE sites and BOTH cost paths (solver_pair._voice_legal,
  solver_path._find_path, solver_pair._joint_legal_anchor via function_realisers).
  playable_pitches carried (None now) so brass is a set-constructor drop-in.
- Stage 2.3 (ONE register authority): render_grids.seat_voice seats each rep's
  knots into compass ONCE pre-solve (the relocated best_octave_shift_into_compass),
  read by the solver bound AND the stored opening octave; threaded through
  render_repetition + render_free_tail. The emit-time _anchor_pos_in_compass
  block-seat is DELETED -- realisation reads the seated anchor. Frame-correct by
  construction (shares base_pos), closing the #0110 multi-frame defect.
- Stage 3: kept the keyboard-era per-seed correctors (_octave_shift_if_needed,
  _uncrossed_opening_knots + #0066 surrender) GATED to the keyboard (single body;
  byte-identity-load-bearing, the wide compass absorbs them) and SKIPPED for a
  consort (the seat owns register). NOT deleted (ratified by adversarial review):
  _decouple_locked_knots (#0017 = D004 planing, re-opens #0095 if removed) and the
  reg_off realised-frame comparison (#0059 co-equal spacing frame, not the dead
  octave threading). entry_planner realisation-gate voice_ranges tightened to
  per-voice voice_compass() (faithful backstop; keyboard no-op).

ACCEPTANCE (verified via checker-DISABLED .note analysis = the generator guarantee):
- Recorder duo (invention) seeds 42/13/7/3331: ZERO out-of-compass (was 4 @42).
- Recorder consort (sinfonia) seeds 42/13/7/3331: ZERO; @42 byte-identical to
  master (already in-compass -> bound/seat are no-ops).
- Keyboard byte-identical across invention/sinfonia/full/minuet/prelude/chaconne
  (identity when forces is None: wide body-union -> seat 0, bound inert).
- The prior knot-clamp consort seed-7 hang does NOT recur (no hard clamp).
- Falsifiable: tests/episode_capability_bound_test.py (unbounded solve breaches;
  bounded solve emits zero out-of-compass pls). 165+ targeted tests green;
  validate.py OK (108 findings). runtests.cmd FLAGGED (full suite not run here).

BOB (perceptual, the duo is the only changed piece): the duo bass no longer dives
off the instrument at bars 10-11 -- the 60->50 plunge below the F3 floor is now an
in-range figure (60->62 then settling 53-57), so the line stays inside the
recorder bass throughout; the contour reads as a contained turn rather than a
plunge. The consort sinfonia is unchanged (it never breached at this seed). High
confidence (file data), no sounded-tension claim.

CHAZ (architectural): Bob's plunge = solver free-fill enumerated over the
knot-widened band realised at an emit-reseated octave the solver never saw; the
fix moves the whole-octave seat upstream (seat_voice) so the solver enumerates
within the seated compass and emit only reads it -- the multi-frame tangle (#0110)
is gone. The contour change on the duo is the figuration now drawn from the
in-compass candidate set; correctness-level, taste is the operator's.

PROCESS: front-loaded a 7-reader code map + 5-lens adversarial design review on the
Stage-2 contract (caught the BLOCKER that "trust the re-anchored octave" breaks
keyboard byte-identity -> seat via best_octave_shift on the knots instead, 0 for
the keyboard). #0110 + #0111 -> implemented + Resolution; voice_instrument_model.md
updated (D014). EAR-GATE: .mid before/after for duo + consort in
D:/Downloads/serenda_phasea/; NOT merged, goldens NOT regenerated -- awaiting the
operator audition before the atomic ff to master + maurice + worktree prune.

## 2026-06-27 (19:05) — Road3 Part A capability port plus CS rebind

Part A of road 3 (instrument-capability-first, #0111).

STAGE 0 (capability PORT) -- DONE, byte-identical incl. consort:
- domain.Instrument carries harmonics_fundamental / physical_max_leap /
  max_simultaneous (from the YAML actuator via driver._capability_fields);
  Instrument.playable_pitches() returns the natural-harmonic SET for a brass,
  None for every chromatic body.
- VoiceCapability + Scoring.voice_capabilities()/voice_capability(v), built once
  at scoring time (A007: compass/band reuse the body-grouped methods). No
  generator consumes it yet -> keyboard + wind-trio sinfonia .note byte-identical.
- tests/voice_capability_test.py: a natural trumpet rejects an in-compass
  off-series pitch through the port (the Phase-2 seam is real, not a stub).

STAGE 1 (CS keyboard hardcode) -- DONE:
- countersubject._cs_tessitura_compass binds the CS tessitura to the tightest
  scored voice's compass for a consort (#0098 lifted to the CS, A006); keyboard =
  HARPSICHORD_RH no-op. Keyboard + wind-trio byte-identical.

STAGE 2 -- NOT landed; documented in #0111 as a STAGED REFACTOR. Two localized
levers (knot clamp; free-note bound) built and reverted: the emit-time
_anchor_pos_in_compass RE-FRAMES the solver pl space after the solve, so a
compass bound in the solver frame does not survive to the realised frame
(consort hang via escalation; duo unfixed). The fix is #0110's
one-register-authority collapse first. Episode files byte-identical to master.

ROAD 2 finding #0113 filed. Targeted tests green; validate.py OK; full
runtests.cmd flagged (not run). Ear-gate: sinfonia render pending.

## 2026-06-27 (17:23) — Lab YAML editor tab (structure-inferred, shadow + comment-preserving commit)

New `yaml` tab in tools/lab edits ANY config *.yaml. Widgets inferred from
each file's structure (number/bool/text, add/remove/reorder lists, nested
collapsible maps) â€” no per-file manifest. Two fates per edit: SHADOW (apply
to a throwaway shadow copy + compose a preview via compose_batch's new
optional file_patch; source untouched) and COMMIT (write the real file). A
value commit is patched surgically into the original bytes via ruamel
line/col (comments, column alignment, flow spacing, explicit null all
byte-preserved); a structural commit reconciles through a ruamel round-trip
tree (comments on surviving nodes preserved; list-element comments move with
their element via oid re-seat). Both paths are proof-gated (re-parse ==
edited model, else abort) with an atomic, sha-guarded write.

Pipeline/byte-identity: UNAFFECTED â€” engraving/realisation untouched;
compose_batch's file_patch defaults None so every existing caller is
byte-identical. No Bob/Chaz musical assessment applies (tooling, not
composition). 15 falsifiable tests + 2 lab_core tests pass; verified
byte-clean no-op round-trip across all 233 editable files; live-browser
end-to-end (tree, form, edit, diff, mode toggle) confirmed. Decision this
cycle: ruamel.yaml added (recorded in new requirements.txt) for the
comment-preserving commit path. runtests.cmd (full suite) NOT run â€” flagged
for operator.

## 2026-06-27 (16:35) — #0107 closed wontfix (ear-rejected); #0107/#0108 code junked

#0107 (joint-3 development over-dense) CLOSED wontfix. The operator's chosen
approach -- gate figuration by function -- was built + ear-auditioned on branch
s/develop-texture and REJECTED: "after is almost worse, still far too dense,
mushy, noodling". Thinning the FOUNDATION bass does not cure the mush (the mush
is the two THEMATIC voices noodling at once), and noodling is a DIRECTION
problem, not a note-count one. Re-aimed to a road-2 finding (direction +
conversation: phrase goals, motivic shape, leading gesture handed between
voices). Diagnosis recorded in the #0107 Resolution.

JUNKED (not merged): the #0107 code (function_realisers._foundation_grid drops
interior figured knots for foundation voices) and the #0108 code (resolve.py
foreground-the-busiest-voice + tests) -- both lived on s/develop-texture, now
discarded. #0108 stays OPEN (render-only, moot until the texture works; revive
in road 2). Only this finding-closure lands on master.

The session also closed #0102 (cs-suspension guards) earlier @538eab6.

## 2026-06-27 (15:37) — #0102: CS suspension invariants reconciled + 4 stale goldens regenerated

#0102 closed (implemented) on branch s/cs-suspension-invariants. The #0092
CS-suspension restore left its strong-beat invariants and byte-identity goldens
stale. This is a TEST + GOLDEN-SYNC change only -- the engraved composition
output is unchanged, so no Bob/Chaz checkpoint applies (the regenerated goldens
record the already-approved post-#0095 output).

THE QUALITY JUDGMENT (the finding's ask). The CS strong-beat gate
(cs_contributions._StrongBeatConsonanceGate, idx 2) is a HARD constraint: a
strong-beat CS ATTACK is consonant OR rep_bool fires, and rep_bool firing IS the
suspension reification (idx 1) enforcing -- by hard constraints -- a prep
consonant against the subject, a dissonance at the beat, and a step-down
resolution onto a consonance against every voice. So a dissonant strong-beat
attack is NECESSARILY a correctly-prepared-and-resolved suspension, never an
unprepared clash. The four failures were interval class 1 (a 2nd) and class 6
(a 7th) -- textbook suspension classes. Relaxing the invariant to "consonant OR
prepared-resolved suspension" is the correct reconciliation, not a blind relax.

WHAT CHANGED.
1. tests/sg_generate_test.py: the 4 strong-beat invariants (cs1_consonant,
   pair_invertible, fugue_cs2_consonant, fugue_cs1_vs_cs2_consonant) now call a
   shared predicate (_strong_beat_vertical_faults + _is_prepared_resolved_
   suspension) that reconstructs the reification's guarantees from the realised
   pre-tie degrees/pitch-levels. New falsifiable guard
   check_strong_beat_suspension_predicate_is_falsifiable rejects (a) unprepared
   (not-held), (b) held-but-unresolved, (c) clash-prepared dissonances; a
   textbook 4-3 suspension passes.
2. Goldens: 4 stale, not 7. #0092 (d6ed50f) regenerated all CS goldens in its
   own commit, so the 3 sinfonia CS goldens are current (db84d00 re-wrote them
   for the wind trio). Only the 4 TWO-VOICE goldens (invention_C_7,
   invention_G_42, fugue_2_Cm_7, full_C_7) were stale -- re-staled by a later
   CS-affecting change (#0095 regenerated the general guard's invention_C_42 at
   5b58014 but not this guard's four). Regenerated those 4; the 3 sinfonias
   re-render byte-identical.
3. Doc drift: the cs_byte_identity_guard docstring claimed the suspension
   reification + SBD price are unreachable through compose() and "SBD weight
   ships at 0" -- both falsified by #0092 (weights 40/60/25). Corrected.

TESTS. The 4 invariants + the falsifiability guard pass (pytest -k
"consonant or invertible or suspension_predicate" -> 5 passed). The 4
regenerated goldens pass byte-identity by construction (A005 determinism). Full
runtests.cmd flagged for the operator (standing preference: operator runs the
suite out of band).

## 2026-06-27 (15:01) — Docs: baroque instrument tessiture chart + workflow cleanup

Added a reference chart of the Baroque instrument tessiture to the docs:
`docs/Tier6_Reference/baroque_tessiture.svg` (self-contained -- concrete
colours and a white background, since the host theme's CSS variables do not
resolve when the file is opened directly or embedded in markdown) plus a
companion `baroque_tessiture.md` with the same data as a text table, the data
provenance, and the "organ is not the lowest" caveat. Ranges are a snapshot of
`data/instruments/*.yaml` (keyboards = union of both hands), cross-referenced
from `Tier2_Architecture/playability.md` Â§2.

Also ran the workflow housekeeping (`cleanup.py`): trimmed `completed.md` to
the two most recent dates -- older dated blocks archived under
`workflow/archive/` -- and moved closed findings into
`workflow/findings/archive/`.

Docs and tooling only: no code or composition change, so the realisation
pipeline and the Bob -> Chaz checkpoint do not apply (the engraved `.note` is
untouched). runtests.cmd not run.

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

