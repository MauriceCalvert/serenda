# v1.5 plan — subjects that sing (DRAFT skeleton)

Status: FULLY RATIFIED 2026-06-12 (after the fifth listening: v1_4
preferred on all five seeds). Rulings: OD-A = route (c) staged
(S1 head gestures -> S2 tail cells -> S3 kadenz formulas, each
wire-but-zeroed and audition-gated; #0021 is a prerequisite; design
in docs/Tier3_Design/subject_gestures.md); OD-B = lower the cadence
budget; OD-C = tessitura_low 41 (F2); OD-D = deterministic CP-SAT
budget (#0020); OD-E = seam contract at ALL seams.

Milestones (one commit each):
- N1 — #0020: max_deterministic_time replaces the wall-clock limit
  (first, so every later verification is machine-state-stable;
  borderline seeds flip once).
- N2 — #0021: diagnose + fix the exordium degree/pl mismatch
  (Phase S prerequisite).
- N3 — tessitura_low 41 (OD-C), the M3 mirror, with fixtures.
- N4 — cadence budget max(1, bars//14) (OD-B).
- N5 — #0017 follow-up: tritone-class knot exclusion.
- N6 — seam contract, all seams (OD-E): renderers receive the
  previous section's closing sonority; zero errors the target.
  EXECUTED 2026-06-12 (with #0022): zero errors on all five seeds
  (output/n6_check). NOTE: the design-note error map below was
  partly wrong — see the correction in item 5.
- N7 — Phase S S1: head gestures into the kopfmotiv search,
  wire-but-zeroed; sweep + subjects-tab audition; STOPS for the
  operator's gesture-bias verdict (the OD-2 protocol).
  IMPLEMENTED 2026-06-12: byte-identity at bias 0 hash-verified;
  sweep dashboard in workflow/gesture_sweep.md; knob curated in the
  lab; AWAITING THE AUDITION VERDICT.
- N8 — land the S1 verdict, batch output/v1_5, Bob->Chaz, sixth
  listening. S2/S3 follow only if S1 survives the ear.
  EXECUTED 2026-06-12: S1 verdict RULED gesture_pool_bias = 0.5
  (0.25-0.75 "nice" plateau; 1.0 original but tessitura-wide; 0
  pitch-circling); batch cut, checkpoint appended. The zero-error
  acceptance is NOT met by a NEW class — 6 episode-interior
  parallels (finding #0023, the fix milestone before close); the
  seam-contract classes stayed at zero. AWAITING SIXTH LISTENING.

Trigger: the OD-2 audition verdict (2026-06-12). Four candidate
weight vectors produced subjects the operator judged "all equally
bland (and quite poor)" — the leap diet moved the census, not the
quality. Blandness is not a weights problem: the v8 generator builds
degree sequences satisfying constraints, and nothing in it knows a
GESTURE. The Andante figuration lesson (docs read 2026-06-12)
applies to subjects with full force: "figure-driven, not
rule-driven. Rules filter; figures generate. Style is the
distribution of figures, not their legality." v1.4 applied that to
episodes; the subjects never got it.

## Phase S — the headline: a gesture vocabulary for the subject

1. **Design first (no code until ruled).** A short design doc
   comparing routes for gesture-driven kopfmotiv/continuation:
   (a) wire `data/subject_gestures/` (head_gestures,
   kadenz_formulas, tail_cells — data-complete, LEGACY since the v8
   search superseded the old assembler) into the kopfmotiv SEARCH
   as candidate seeds/templates, v8-style gates intact;
   (b) extend the diminution-table format to a subject-gesture
   table (curated openings: hammer arpeggios, mordent turns, sigh
   appoggiature, question-answer shapes) consumed the same way;
   (c) both — gestures seed the kopfmotiv, the continuation draws
   figures like the episodes now do.
   Every route is a ruling-3 freeze amendment and lands
   wire-but-zeroed, auditioned in the lab's subjects tab before any
   default moves. Decision OD-A (scope + route) after the design
   doc.

## Phase L — the fifth-listening fixes (operator notes 2026-06-12)

2. **Cadence airtime.** The complaint is the punctuation-to-fabric
   ratio, not the count: each close spends 3-4 bars (prep pedal +
   2-bar stamp + entry). Options: lower the interior budget
   (bars//14), shorten/skip the prep on non-final cadences, or
   demote one more arrival to a passing modulation. Decision OD-B.

3. **tessitura_low — the symmetric planning floor.** v1.4's ceiling
   makes wide lines overflow DOWNWARD; voice 1 now camps at MIDI
   30-40 (operator: "bass too low", confirmed batch-wide). Add
   `tessitura_low` to harpsichord.yaml's left hand consumed by the
   same four planners; hard range untouched. Proposed value:
   36 (C2). Decision OD-C.

4. **#0017 follow-up: tritone-class knots.** The re-derived
   follower knots exclude octave classes but admit the tritone
   vertical (C_7 bars 15-16, B5 over F4 — warranted by the chord,
   audibly exposed). Treat interval class with the leader like
   class 0 when it forms the mode's tritone pair. Small; with
   fixtures.

5. **#0008 class 5 — the seam contract.** Every remaining
   criterion-2 error in output/v1_4 is one class: parallels across
   cadence/section seams (8 batch-wide). The resolution path was
   written in the finding (each renderer receives the previous
   section's closing sonority and avoids similar-motion perfects at
   its first common offset). Implementing it puts zero errors per
   piece in reach for the first time. Decision OD-E (scope: all
   seams or cadence seams only).

   N6 DESIGN NOTES (post-N5 error map, 2026-06-12; 7 errors):
   - CORRECTION (N6 execution, 2026-06-12): the claim below did not
     survive verification against the artifacts. The five recurring
     "X->cadence" errors (72/41 -> 74/43, 57/38 -> 59/40) lie INSIDE
     the cadenza_trillata stamp — template sixteenths 4-5 put soprano
     degree 1 over bass 4 then 2 over 5, parallel fifths by
     construction, octave-invariant. Fixed at source as finding
     #0022 (the bass now holds the dominant). The two REAL seam
     errors were Am_2026 8.1 (episode->cadence, the original class
     4) and C_13 18.4 (cadence->entry — the #0009 gate checked
     candidates in isolation, so "entry starts are covered" below
     was also wrong). The seam contract as implemented covers both
     sides; see finding #0008's Resolution.
   - (superseded) 5 of 7 are X->CADENCE seams with ONE recurring
     shape: the pre-final section ends on a
     compound-fifth-class vertical
     (e.g. 72/41) and the deterministic cadence stamp opens a step
     higher on the same class (74/43) — both voices +2, parallel
     fifths. Seed 13 adds two section-seam parallels (one with
     crossed voices), seed 2026 one octave-class at a cadence
     approach.
   - Rhythmic staggering CANNOT fix this: the D013 walk compares
     consecutive COMMON OFFSETS, and a rest between them does not
     break the pair. Octave shifts cannot either: parallels are
     interval-CLASS faults and octave moves preserve class.
   - The workable contract: (a) driver renders sections in TIME
     order, threading each voice's last sounding pitch (the seam);
     (b) cadence stamps are deterministic, so the PRECEDING
     section's renderer can receive the next stamp's opening
     vertical (render-ahead) and its solver/tail-target machinery
     VETOES final-vertical pl choices that would form the
     same-direction perfect pair (the end-knot snapping helpers
     _snap_pl_to_degree/_nearest_pl_for_degrees and the last rep's
     tail_deg/tail_pl are the choice points); (c) episode STARTS
     get the seam passed into _prepare_follower so the first
     re-derived knot excludes the parallel-forming class (the
     #0017 machinery already owns that choice).
   - Entry STARTS need no contract: the realisation-aware entry
     gate (#0009) already rejects candidates against the piece
     checker, which is why no entry-start seam error exists.

## Phase D — determinism and debt

6. **#0020: deterministic CP-SAT budget.** Replace the wall-clock
   subject-solver limit with `max_deterministic_time`. Flips
   borderline seeds once (seed 13 demonstrably); needs the
   operator's explicit ruling like a weight move. Decision OD-D.

7. **#0021 diagnosis.** The exordium degree/pl mismatch crash on
   steppy minor subjects (S=60 + Klage seed 2026 repro) — diagnose
   and fix before any calibration beyond the audited vectors.

8. **Figuration attribute consumption (calibration tier).** The
   loaded-but-unused treatise attributes, in value order:
   harmonic_tension (figure matched to slot tension),
   requires_compensation/compensation_direction (a leapy figure
   obliges the next gap to recover by step — R014 tier 8 at figure
   level), and Andante's "controlled misbehaviour" (seeded,
   low-probability filter relaxation so surfaces don't go
   textbook). (#0004/#0005 — the dead sg knobs harmonic_direction_bonus
   and oscillation_penalty — were resolved by DELETION, not folded in:
   harmonic_direction was never wired; oscillation is a hard ban, D010.)

## Operator decisions

- **OD-A — gesture scope/route. PARTIAL: design doc ruled and
  delivered** (docs/Tier3_Design/subject_gestures.md; recommends
  route c staged S1->S2->S3 with #0021 as prerequisite). Route and
  scope ruling pending.
- **OD-B — cadence airtime. RULED: lower the budget.**
  Implementation: interior budget max(1, total_bars // 14) — 2 for
  the current 30-33 bar range — with the lowest-tension arrivals
  demoted first (the existing v1.3 demotion machinery).
- **OD-C — tessitura_low. RULED: 41 (F2).** Operator-proposed,
  endorsed: the v1_4 batch's voice-1 minima are 30/35/36/38/40 —
  every note the operator dislikes sits at or below F2 — and the
  41..65 planning band still gives the left hand two octaves. Soft
  planning floor only; the hard range is untouched, and paths that
  do not consult tessitura (cadence stamps, pedals) keep their
  current registers. One YAML number, lab-tunable if closes lose
  gravitas.
- **OD-D — #0020. RULED: deterministic budget** (CP-SAT
  max_deterministic_time replaces max_time_in_seconds; borderline
  seeds flip once, calibrated so current outputs survive where
  possible; the v1.5 batch is the vehicle).
- **OD-E — seam-contract scope. PENDING** (explanation delivered in
  chat; awaiting all-seams vs cadence-seams-only).

## Acceptance (sketch)

Subjects the operator does not call bland (criterion 5 on the
subjects tab, before pipeline work proceeds); cadence airtime
audibly reduced; no voice-1 camping below tessitura_low; zero
criterion-2 errors batch-wide (seam contract); deterministic
cross-run hashes (#0020 closed); suite green; Bob->Chaz; sixth
listening as the gate.

## Ground rules (unchanged)

One commit per milestone; validate.py + full pytest before every
commit; doc drift in-commit; subject generator changes only under
the wire-but-zeroed protocol with lab audition; findings for
concrete repros (next free id #0022).
