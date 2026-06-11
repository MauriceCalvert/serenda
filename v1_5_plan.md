# v1.5 plan — subjects that sing (DRAFT skeleton)

Status: DRAFT 2026-06-12 — awaiting operator ratification in chat.
Drafted at the v1.4 close per the operator's instruction; the fifth
listening (output/v1_4) may reorder or amend before ratification.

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
   textbook). Plus #0004/#0005 (the remaining dead sg knobs:
   harmonic_direction_bonus, oscillation_penalty field) folded into
   whatever Phase S does to the generator.

## Operator decisions — PENDING

- **OD-A — gesture scope/route** (after the Phase S design doc).
- **OD-B — cadence airtime mechanism** (budget vs prep length vs
  demotion; may wait for the fifth listening).
- **OD-C — tessitura_low value** (proposed 36 = C2).
- **OD-D — #0020 deterministic budget** (flips borderline seeds
  once; the v1.5 batch is the natural vehicle).
- **OD-E — seam-contract scope** (all seams vs cadence seams).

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
