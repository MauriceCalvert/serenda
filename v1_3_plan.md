# v1.3 plan — form variety + spelling coordination

Status: RATIFIED and EXECUTED 2026-06-11 (milestones N1-N7, see
workflow/completed.md; all eleven items plus the D012 gate package).
Batch in output/v1_3 awaiting the fourth listening; every acceptance
criterion below verified in the close-out
(workflow/bob_chaz_v1_batch.md v1.3 addendum). Rulings: OD-1 tier 1,
OD-2 max(1, bars//10), OD-3 suppress, OD-4 planner+checker, D012
package agreed, D013 gate option B, #0016 must fix, minor DC
resolve.
Drafted from the third-listening notes
(workflow/bob_chaz_v1_batch.md): odd dissonances at C_13 bars 17-18
(#0014), cadence congestion, five pieces sharing one identical
form, and the treble-wandering left hand (#0015).

## Phase F — seed-aware form (the sameness and the congestion)

1. **Seed-derived structural variation.** A deterministic per-piece
   generator seeded from brief.seed drives plan-level choices (A005:
   RNG belongs in the planner; same seed -> same piece, criterion 1
   intact):
   - total_bars drawn from the genre range (invention ~30-40)
     instead of the constant 34;
   - development journey SELECTED from the genre pool (e.g. 2-3 of
     [V, vi, ii] / [III, v, iv], order varied within functional
     sense) instead of always all three;
   - key-arrival bars jittered around the current proportions
     (+/- 2 bars);
   - entry voice order and stretto/inversion appetite varied;
   - exordium recipe variant chosen per seed where the data offers
     alternatives (standard/stretto/inverted_answer expositions
     exist in data/exordia/).

2. **Cadence thinning.** Not every key arrival earns a stamp: an
   arrival whose tension sits below a threshold becomes a PASSING
   modulation — the key changes inside the episode, no cadence, no
   entry. Target 2-3 interior cadences per piece (Bach's inventions
   modulate more than they close). The tension-driven type/template
   tables stay for the cadences that survive. Bob's batch read adds
   the sharper symptom: the stamps are NOTE-FOR-NOTE identical
   across pieces (bars 33-34 in all five; 11-12/21/24/25-26 across
   the C pieces) because identical registers drive identical octave
   coupling — the surviving cadences must also vary their VOICING
   per seed (octave/approach variation falls out of item 1's
   register jitter; verify in acceptance).

3. **Entries decoupled from cadences.** Drop the
   entry-after-every-cadence rule: development entries only where
   the form wants a statement (e.g. alternate arrivals, or the
   climax region); elsewhere the episode runs through the joint.
   Episodes regain 4-6 bar spans mid-piece — the invention's
   actual fabric.

## Phase X — the bars-17/18 dissonance class (#0014)

4. **Cross-voice spelling coordination.** Spell a section's voices
   TOGETHER: a raise is suppressed when the other voice sounds the
   natural pc within the same slot window (and conversely, a line
   already committed to the raised form forbids the simultaneous
   natural). One mode per slot, both voices agree. Applies to EVERY
   spelling path — entries, episodes, cadences AND the exordium:
   Bob's batch read found the worst instance at bar 4 of both Am
   pieces (subject F# held against counter-line F natural, the
   exposition's handshake; #0014 updated).

5. **Entry slots from the sounding line.** Derive entry-bar harmony
   from the treatment-transformed lead line's strong-beat degrees
   (best-fit chord per bar, functions.yaml unchanged) instead of
   the tonic-half/dominant-half guess — inversions stop being
   declared dominant where they outline nothing of the kind.

6. **cross_relation fault class.** Piece checker detects a raised pc
   against its natural within one slot window at common offsets
   (R014 class 4, currently unguarded); ships with mutation
   fixtures; the entry gate then rejects what bars 17-18 sound like.

7. **Voice register identity (#0015 — the treble left hand).**
   Bounded coupling in `pl_anchored_octaves`: the CS anchor target
   is clamped into a window derived from the voice's OWN actuator
   range, so the vertical relationship holds within the voice's
   territory instead of overriding it; `CS_ANCHOR_CANDIDATES`
   scales with the lead's height (a lead near the apex takes a
   12th-15th below, not a 9th); and the checker gains persistent
   voice-crossing detection (L004; invertible-counterpoint entries
   with the lead in voice 1 exempted), with mutation fixtures, so
   the gate sees the loss of hand identity that Am_2026 bars 22-23
   and 29-30 exhibit (both voices interlocked at the top of the
   keyboard).

## Operator decisions (rulings 2026-06-11)

- **OD-1: variety scope — RULED: tier 1.** Live seed-driven knobs
  in v1.3 are exactly three (the photocopy-breakers): total_bars
  from the genre range, development-journey selection from the
  genre pool, arrival-bar jitter (+/- 2). Tier 2 (entry voice
  order, exordium recipe variant) is wired but frozen at defaults
  for later audition in the lab. Each live knob's drawn value is
  printed in the trace header.
- **OD-2: cadence budget — RULED.** Interior cadence budget =
  max(1, total_bars // 10), i.e. 3 for today's 34 bars, 3-4 across
  the seed-varied 30-40 range. Lowest-tension arrivals demoted
  first to passing modulations until the budget holds.
- **OD-3: #0014 direction — RULED: suppress the raise.** When the
  voices conflict inside a D slot, the raised form yields; the
  natural line stands. (One mode per slot, conflict resolved toward
  natural.)
- **OD-4: #0015 register policy — RULED: planner+checker route.**
  S001's full-span hard range stands; hand identity is enforced by
  anchor windows at planning time and a crossing fault class at
  checking time.

## Phase G — scope additions (ruled 2026-06-11)

8. **#0016: fugue_2 must plan (operator: "must be fixed").** The
   fugue_2 genre asserts in formal planning for every brief/seed
   (both failure modes tabled in the finding). Repair the planner
   path until a fugue_2 brief produces a validated FormalPlan and a
   rendered piece; fugue-specific quality calibration remains
   post-v1.3, but the genre must stop being unplannable. (Ruling 2
   names fugue a 2 as the v1.1-scope genre; the only new machinery
   it may exercise is the answer generator and stretto.)

9. **Minor-mode deceptive cadence (operator: "resolve").**
   cadence_type_for's DC row fires only for major-key arrivals;
   minor arrivals always map to HC, so no minor piece can swerve.
   Add the minor row: a minor-key arrival at tension >= 0.75
   (non-final) resolves deceptively — bass 5 -> 6 lands on the
   submediant (natural VI in minor, the classic deception); the
   renderer's existing DC substitution already supports it.

10. **D012 implemented: fault severity tiers + pedal exemption
    (RULED 2026-06-11: "agree").** PieceFault gains a severity
    ("error" | "warning") assigned per D012's scoping:
    - errors (the criterion-2 gate counts ONLY these):
      parallel_perfect (D013), range, section_boundary (R016),
      unwarranted_chromatic (amended L010), and
      dissonance-preparation violations INSIDE cadence
      approach/resolution bars;
    - warnings (dashboard/trace only): unprepared_dissonance
      outside cadence bars, spacing, and the new cross_relation /
      crossing faults outside intentional contexts.
    R015 is amended in laws.md in the same commit: over a sounding
    pedal point (held/re-struck bass >= one bar in a dominant
    prolongation), dissonance is assessed among the voices ABOVE
    the pedal; the pedal does not count (the upper voice still
    answers for its own melodic conduct). Acceptance criterion 2
    becomes: zero ERRORS per piece. Mutation fixtures for the tier
    assignment and the pedal exemption ship with the change.

11. **D013 pair gate relocation (RULED 2026-06-11: option B).**
    The driver's common-offset D013/R015 pair walk moves VERBATIM
    into the generator's pair gate — same derived-seed stride
    (prime 100003), same per-mode statement walk, same 13-step
    line-span cap — so the pipeline's output stays byte-identical
    for every seed, including the burned-seed sequence. The
    driver's selection loop is deleted; the generator becomes the
    single source of truth (L017, D010: generators prevent). This
    ruling is the ruling-3 freeze amendment for exactly this
    change; direct generator callers now see gated pairs (the
    point). PR-011/012's attack-only sampling stays as a cheap
    early filter; the walk is the authority.

## Session constraint

`tools/lab/` (and `tests/lab_core_test.py`) belong to a different
session and MUST NOT be modified by v1.3 work. New YAML knobs are
free to appear (the lab auto-scans); no lab file is touched.

## Carried over

- (resolved into item 10) Pedal-fourth R015 flags / D012 scoping /
  criterion-2 gate definition.
- (resolved into item 9) DC unreachable in minor journeys.
- (resolved into item 11) D013 pair gate location.

## Acceptance

Regenerated 5-seed batch (same seeds, output/v1_3) where the five
plans DIFFER (bar counts, cadence bars, journey shapes), interior
cadences number 2-3, C_13's bars 17-18 class is absent batch-wide
(cross_relation count zero), and voice 1's notes above middle C
drop from ~40% (Am_2026) to incidental (no section with both voices
interlocked in one octave band), plus suite green, validate.py
clean, Bob->Chaz checkpoint, fourth listening as the gate.
