# v1.4 plan — the line pass (figuration + leap diet)

Status: FULLY RATIFIED in chat 2026-06-11 (OD-1/3/5/6/7 as
recommended; OD-4 ruled C6 = 84, amending the drafted D6; OD-2
ruled option (a) — sweep + shortlist audition with the >=50%/>=55%
dashboard targets — after explanation). M1-M7 EXECUTED 2026-06-12
(commits in workflow/completed.md): #0017/#0018/#0019/#0001
implemented, figuration + treatments wired, sweep shortlist
published in workflow/leap_diet_sweep.md. M8 (weight landing +
output/v1_4 batch + Bob->Chaz) AWAITS the operator's OD-2 lab
audition verdict in chat. New finding from the work: #0020 (CP-SAT
wall-clock nondeterminism, high, open — needs its own ruling).
Findings referenced: #0017, #0018, #0019 (fourth listening), #0001
(old-open), plus the index.md headline gaps.

Trigger: fourth listening on output/v1_3 (partial; recorded with
Bob's full read and Chaz's diagnosis in
workflow/bob_chaz_v1_batch.md). The v1.3 form work held: five
distinct pieces, prepared closes, honest minor mode, 8 errors total.
What stands between the batch and music the operator would keep is
LINE: stepwise motion is 31-46% of melodic moves per voice against
Bach's ~60-75% (subjects worst at 22-45%); C_7 bars 14-16 plane in
parallel tenths (#0017); climaxes camp on the instrument's top keys
(#0018, incl. one literal range error); a dotted figure degenerates
to a tresillo (#0019).

Bob's fix order, by ear: (1) the planing, (2) the leap diet —
subjects first, episodes second, (3) the tessitura ceiling, (4) the
dotted snap. The headline structural fact (index.md): the ENTIRE
data/figuration directory — the Quantz/CPE Bach diminution
vocabulary, 68 melodic figures per-interval plus bass_diminutions —
has zero consumers. It is the fill-leaps-with-steps machinery the
todo list has promised the episode solver since June 10th, and the
most direct lever on "does not sound baroque".

## Phase P — fourth-listening defects (Bob's order)

1. **#0017 — break the contour lock (the planing).** The N4
   unison-knot frame shift cured octave doubling but preserved the
   lock: a densely-knotted follower remains a strict transposition
   of the leader (faux-bourdon, non-chord tones included). Fix at
   the skeleton (D004, D010): when the extracted lower line's knots
   match the upper's within a constant offset for more than half the
   knotted positions, the follower's knots are re-derived from the
   grid slot's chord tones (root/third below the leader per slot)
   instead of shifting the copied contour; if the lock persists,
   thin the follower's knot mask to strong beats so the solver has
   freedom to move contrarily between them. Trace each intervention
   (D003). Decision OD-3.

2. **Leap diet, lever 1: subjects that sing.** Per ruling 3's
   wire-but-zeroed protocol: implement a stepwise/step-bias
   objective term in the subject continuation objective (wired to
   the affect's step_bias, which Klage promises at 0.60 and the
   subject delivers at 0.22), weight loaded from
   data/rules/sg_tunables.yaml, default 0 — byte-identical v8
   output until a weight moves. The calibration step then moves
   weights (step term up; leap_bonus 20 / span_bonus 30 down) after
   lab audition. Procedure and census target are decision OD-2.
   The #0001 relaxation-order assertion (OD-7) lands in the same
   milestone as a guard on exactly these weight moves.

3. **#0018 — tessitura ceiling.** harpsichord.yaml gains
   `tessitura_high` (RULED: 84 = C6, the era's c'''): the planning
   ceiling, while
   the sounding range stays the hard limit (L003: soft hint, hard
   range untouched; 91 stays an error). Consumers: arc_planner
   apexes computed against tessitura instead of the full rh
   compass; exordium_writer._find_safe_octave's ceiling-excess cost
   measured from tessitura with a weight that can win against
   collision avoidance (this is #0008 class 1's root cause — the
   fix should retire the seed-13/42 exordium range squeaks);
   entry_planner anchor windows clamp to it. Checker unchanged.
   Decision OD-4.

4. **#0019 — restore the dotted snap.** The dotted diminution
   transform marks its short positions; episode_renderer's
   _extend_grid refuses to stretch a marked short and instead
   appends a beat-filling position (or extends the preceding long).
   Mutation fixture: a repetition ending on a marked short must not
   emit 3/16+3/16. Decision OD-5.

## Phase F — figuration wiring (the headline)

5. **Melodic figure selection between episode knots.** A
   figure-selection stage for the episode solver consuming
   data/figuration/diminutions/*.yaml (the per-interval split): the
   interval between consecutive knots indexes the figure pool;
   figures are filtered by their attributes against the v1.2
   machinery that already exists — minor_safe/requires_leading_tone
   against the HarmonicGrid slot, cadential_safe against the
   cadence zone, density against the tension curve — then selection
   is deterministic per planner-derived seed (A005). Integration
   route is decision OD-1; either route keeps the piece checker and
   pair gate authoritative, and every selected figure's id appears
   in the trace (D003). docs/Tier4_Specs/episode_solver.md is
   amended in the same commit (doc drift).

6. **Bass diminutions (scope decision).** bass_diminutions.yaml is
   the lower voice's share of the same treatises (walking/cadential
   bass fills). Whether it ships in v1.4 or follows in v1.5 is part
   of OD-1.

## Phase D — data debt (small, riding along)

7. **treatments.yaml — wire or archive.** Its semantics live twice
   (file + inline renderer constants: fragment head 4, follower
   delay 1/8, pedal_dominant re-implemented inline in v1.2);
   one of them will drift (L017). Decision OD-6.

8. **#0001 — wire relaxation_order.yaml.** The file already
   expresses the R014 hierarchy as data; nothing reads it. The
   subject generator loads it and asserts at load time that its
   objective/penalty weight magnitudes respect the mandated
   ordering — which directly guards the OD-2 weight moves.
   Decision OD-7.

## Operator decisions — rulings 2026-06-11 (OD-2 pending)

- **OD-1 — figuration scope and integration route. RULED: (b)+(A).**
  Both voices now (melodic table + bass_diminutions),
  solver-integrated: figures become reward-shaped path templates
  inside the episode solver's beam search, so counterpoint costs
  (dissonance treatment, R014/R015 classes) still price every note.
  The rejected stamp-and-gate route would have re-litigated
  counterpoint after the fact (X001-adjacent); route A prevents
  (D010). The census problem is measured in BOTH hands
  (accompanying lines 31-44% stepwise), hence both voices.

- **OD-2 — leap-diet procedure and target. RULED: (a).** The new
  step term and any weight move change subject output for every
  seed (ruling 3 freeze amendment, same shape as the v1.2
  cs_weights move). The session sweeps candidate weight vectors
  over the five seeds, publishes census + scorer dashboards, and
  the operator auditions a 2-3 vector shortlist in the lab; the
  chosen values then land in sg_tunables.yaml. Census target is a
  DASHBOARD metric, not a gate (criterion 5 stays the gate):
  subjects >= 50% stepwise, batch-wide >= 55% per voice. M2's
  wire-but-zeroed machinery and the #0001 guard build now; no
  weight moves until the audition verdict arrives in chat.

- **OD-3 — #0017 fix route. RULED: (a).** Chord-tone re-derivation
  of locked follower knots, knot-mask thinning as the persistence
  fallback (as drafted in item 1).

- **OD-4 — tessitura value. RULED: 84 (C6).** The operator sets the
  planning ceiling at c''' — the era's keyboard top — below the
  drafted D6. Sounding range stays the hard limit; 91 stays an
  error.

- **OD-5 — #0019 mechanism. RULED: (a).** Marked shorts + extender
  refusal with appended filler (as drafted in item 4).

- **OD-6 — treatments.yaml. RULED: (a) WIRE.** A loader feeds the
  renderer constants from the file; duplicated literals deleted
  (A003, L017).

- **OD-7 — #0001 in scope. RULED: (a).** Folded into the M2
  leap-diet milestone as the weight-ordering guard.

## Order of work (one commit per milestone)

1. M1 — #0017 skeleton knot independence (+ fixtures, trace lines).
2. M2 — leap diet: step term wire-but-zeroed, relaxation_order
   loader + assertion (#0001), census added to the dashboard, sweep
   + lab shortlist; weights land only after the operator's audition
   verdict in chat.
3. M3 — #0018 tessitura_high and its three consumers (+ fixtures;
   expect #0008 class 1 retired).
4. M4 — #0019 marked shorts (+ mutation fixture).
5. M5 — figuration: melodic figure selection per OD-1 (+ spec
   amendment, trace, fixtures).
6. M6 — bass diminutions, if OD-1 includes them.
7. M7 — treatments.yaml per OD-6.
8. M8 — regenerated 5-seed batch output/v1_4; Bob -> Chaz
   checkpoint; fifth listening.

## Acceptance

1. Deterministic: same brief + seed -> byte-identical .note/.mid
   within the version.
2. Regenerated 5-seed batch in output/v1_4 (v1_2/v1_3 kept for A/B).
3. Census on the dashboard: stepwise share per voice; movement
   toward the OD-2 targets visible batch-wide.
4. The C_7 14-16 planing class absent (no rendered episode with a
   constant-offset knot lock above the threshold; trace shows the
   re-derivations).
5. No planned pitch above tessitura_high; the C_13 G6 range error
   gone; batch errors <= 8 and #0008 class 1 absent.
6. No stretched dotted shorts batch-wide (C_13 bar 8 class absent).
7. Traces show figuration selections occurring with figure ids
   (D003); episode lines visibly fill leaps with passing motion.
8. validate.py clean, full pytest green, Bob -> Chaz checkpoint
   appended, fifth listening as the gate (criterion 5).

## Ground rules (unchanged)

- Subject generator frozen at v8 except the machinery this plan
  explicitly adds under ruling 3's wire-but-zeroed protocol; weight
  values move only on the operator's OD-2 audition verdict.
- tools/lab/ and tests/lab_core_test.py belong to the concurrent
  lab session — never modified here; new YAML knobs are free to
  appear (the lab auto-scans).
- One commit per milestone; validate.py + full pytest before every
  commit; doc drift (index.md statuses, episode_solver spec, laws
  if any text is touched) fixed in-commit.
- Findings: #0017/#0018/#0019/#0001 flip to implemented with
  Resolution sections in the closing commits; next free id is #0020
  for anything new the work uncovers.
