# Completed

## 2026-06-29 (22:10) — Melody core: head now generates the whole line (composer axis made audible)

Operator heard the audition set (bach+13/handel+42/telemann+3331, melody core ON)
as "identical to the pre-gesture versions." Diagnosed and fixed.

DIAGNOSIS (seed-13 soprano, 61 notes, byte-diff of engraved .note across
OFF/bach/handel/telemann): the head seeded only bar 0; every other bar was the old
gait chord-tone walk (head-independent), aimed at seed/harmony-driven goals. So
the composer/gesture choice changed only 3-4 weak passing notes of 61, and the ON
first half was byte-identical to the OFF gait. The operator's verdict was correct.

FIX (figuration/melody_core/melody_fill.py, fill_line): every bar but the last now
RESTATES the head's interval shape from that bar's arch anchor -- the head is
sequenced up and down the arch and GENERATES the line. The final bar keeps the
settling gait walk (cadential landing preserved). New _into_compass octave-fold
keeps each head note on the instrument (preserves scale degree + chord-tone
membership), closing the range hard-faults the upward sequence opened in the
transposed development half. Strong-beat chord tones (bass consonance) unchanged.

TOOLING (common/constants.py): SERENDA_MELODY_HEAD_COMPOSERS env override (mirrors
SERENDA_PERIODIC_MELODY_CORE) selects the head-vocab composer pool per audition;
default ("bach","shared") and OFF path byte-identical.

VERIFY: OFF path byte-identical (golden 28ff..., unchanged); all 3 auditions
fault-clean (0 errors); composer axis now changes 24-28 of 61 soprano notes (was
3-4); max soprano pitch 89 = ceiling (fold holds); lawcheck clean; M008 holds
(module 53 SLOC, fill_line 15). New falsifiable test check_head_pervades_inner_bars
rejects the bar-0-only regression. TESTS NEED RUNNING (runtests.cmd).

EAR-GATED: re-rendered to D:/Downloads/serenda_audition for the operator's
audition; master NOT advanced.

## 2026-06-29 (21:34) — Mined per-composer head vocabulary + wired into the melody core

Replaced the hand-authored head-gesture vocabulary with a MINED per-composer
vocabulary and wired it into the melody core (operator-approved).

VOCABULARY (gestures/vocab/):
- Mined bach/handel/telemann opening heads (4-6 notes, 1/32 grid) from the corpus
  (bach.db; handel/telemann lifted from all.db via tools/build_baroque.py).
- Per piece DEDUP (key + first-8 opening pitches + note-count within +-4, to
  collapse the same work under two filenames): bach 1883->1542, handel 508->478,
  telemann 102->75.
- Dropped no-variety gestures (pure even-monotone runs); kept variety in shape or
  rhythm. Best 50 by recurrence; full provenance (count, mode/key habitat,
  occurrences); 'bars' dropped.
- Contours shared by 2+ composers partitioned into shared_gestures.yaml.
- Result: bach 50, handel 50, telemann 5 (data-starved), shared 50.
- Scarlatti tried + REJECTED as a rhythm source: performance MIDI, ~1% clean grid
  vs Bach 26%; shapes-only.
- Retired the hand-authored head_gestures.yaml (gestures/vocab), and deleted the
  dormant kadenz_formulas.yaml + tail_cells.yaml (gestures/vocab + data/). The
  data/subject_gestures/head_gestures.yaml stays (the old subject_generator reads it).

WIRING:
- MELODY_HEAD_COMPOSERS=("bach","shared") + MELODY_HEAD_VOCAB_DIR in constants.
- melody_head.choose_head now loads gestures/vocab/<composer>_gestures.yaml,
  reduces to diatonic degrees, SKIPS chromatic heads (the core walks diatonic
  positions), and prefers heads whose mined mode-habitat matches the piece mode.
  Pool = 68 diatonic heads; empty-pool throws (L021).
- OFF byte-identical (all 4 goldens); ON fault-clean across a 7-seed x 3-key sweep;
  10/10 melody_core tests green; lawcheck clean. Auditions in
  D:/Downloads/serenda_mined_heads.

DEFERRED: chromatic-head support (unlocks the chromatic vocab); cadence/tail
mining (needs phrase-end extraction); mode/composer pool tuning by ear.

## 2026-06-29 (19:58) — Melody core stage 2 (inc 1): binary halves differentiated, ear-approved

Stage 2 increment 1 of the melody core (PERIODIC_USE_MELODY_CORE): the binary's
second half is now a DEVELOPMENT -- its whole arch is transposed up to the
dominant (a fifth), so the subject is restated transposed rather than repeated
verbatim. Closes the operator's "same tune repeated without key transposition".

- Planner-set FigurationSpec.melody_develops (gated -> byte-identical OFF);
  goal_skeleton shifts the develop span's arch by _DEV_TRANSPOSE.
- First cut opened only bar 0 on the dominant -> seed 42 reconverged on the
  first half ("doesn't transpose"); fixed to transpose the WHOLE arch (seed 42
  now 1/30 notes coincide).
- Operator ear: seeds 13/3331 nice, then seed 42 fixed -> "good, approved".
- tests/melody_core_test.py adds check_development_half_differs_from_opening
  (falsifiable: fails if the verbatim repeat returns). 10/10 green; byte-identity
  OFF intact (all 4 goldens); lawcheck cheap tier clean.

Remaining: stage 2 per-phrase cadential direction (the reserved grid hook); stage
3 bass-below-tessitura clamp (floor at planning_low, not sounding_low).

## 2026-06-29 (18:14) — Melody core stages 0+1 built (head-seeded periodic melody, OFF by default)

Built stages 0 (scaffolding) and 1 (the 8-bar head-seeded core) of
docs/Tier3_Design/melody_implementation_plan.md. All behind the new compile
constant PERIODIC_USE_MELODY_CORE (env-overridable SERENDA_PERIODIC_MELODY_CORE,
default False), so the corpus is byte-identical OFF.

WHAT LANDED
- New package src/figuration/melody_core/ (6 modules, all under M008): melody_core
  (orchestrator), melody_head (choose_head), melody_skeleton (build_frame +
  MelodyFrame, goal_skeleton + GoalNote, arch_peak_bar), melody_rhythm
  (rhythm_plane), melody_fill (fill_line + RawNote + asymmetry check), melody_bass
  (derive_bass, inherited gait bass + seam veto).
- Wiring: GaitVariant carries the chosen head as primitive fields; periodic
  build_sections draws the head in the PLANNER (gated by the constant, after all
  legacy draws -> byte-identical OFF); render_body lazy-branches to the core.
- tests/melody_core_test.py: the E004 matrix (pos/neg x technical/musical) +
  stage-0 byte-identity-OFF + constant-flips-path + seed-variety. Negatives reject.

ALGORITHM (stage-1 first cut, ear-tunable inside the frozen interfaces): the
opening bar STATES the head gesture's interval shape (passing-tone rule keeps it
bass-safe); inner bars walk the seed-drawn arch to a cadential chord tone; the
inherited consonant bass follows. choose_head picks a gesture uniformly then an
instantiation, so the opening varies across the curated 3/4 vocabulary.

E002 INTERFACE REFINEMENTS (recorded in melody_design.md 3.1): head drawn in the
planner (A005: executor stays RNG-free), carried on GaitVariant as primitives
(avoids a domain<-gestures import cycle); goal_skeleton/fill_line take a
MelodyFrame; empty __init__ + sixth module melody_bass.py (L018).

VERIFICATION
- Byte-identity OFF: all four guard goldens (minuet/invention/chaconne/prelude)
  re-render byte-for-byte. minuet_C_42 confirmed twice.
- ON fault sweep (7 seeds x 5 keys x 3 lengths = 105): 104 clean; the 1 residue
  (chromatic head, degenerate 2-bar span at total_bars=8) is gap G2 (stage-3 bass
  tuning). At the 8-bar-half audition scale (total_bars=20) everything is clean.
- M008 holds (largest module ~45 logical stmts, fn ~24); cheap-tier lawcheck clean.
- Adversarial review (25-agent workflow): A005/determinism CLEAN, byte-identity
  OFF CLEAN, design-fidelity CLEAN. Actionable findings (L020 keyword-only; arch
  test tightened to pin the peak bar; added a seed-sensitivity check) all fixed.

BOB (perceptual, from the note data; operator ear is the gate): the line now
opens with a STATED idea that varies piece-to-piece (triadic leap-fill, chromatic
sigh, minuet step), where the old gait opened generic. It arches to an interior
peak and lands on a cadence tone. Honest weakness: the mid-phrase goals re-anchor
to each bar's harmony, so the arch wobbles with the chords -- directed but not yet
unambiguously "singing". The operator's audition decides.
CHAZ (architectural): clean seam -- pure executor mirroring render_gait, the one
stochastic choice drawn in the planner, byte-identical OFF, reuse honest, 6 small
modules. Two named debts: the inherited bass coupling (gap G2 -> stage 3) and the
per-bar arch skeleton (the weakest link; the documented stage-1 ear-lever is
sparser, longer-range goals + head-idiom pervasion).

AUDITIONS rendered to D:/Downloads/serenda_melody_core (minuet C, seeds
1/2/5/13/42/3331, total_bars=20 -> 8-bar halves; all four head types).

NOT COMMITTED / NOT MERGED. Per decision E1 (this session is one uncommitted body
on maurice) and E2 (ear-gated, not merged until the operator auditions). Pending:
operator audition + runtests.cmd (I do not run the suite) + the M008/A009 lawcheck
tiers (designed, not yet built).

