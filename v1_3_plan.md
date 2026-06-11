# v1.3 plan — form variety + spelling coordination (DRAFT)

Status: DRAFT 2026-06-11 — NOT ratified, NOT executed. Drafted from
the third-listening notes (workflow/bob_chaz_v1_batch.md): odd
dissonances at C_13 bars 17-18 (#0014), cadence congestion, and
five pieces sharing one identical form. Awaiting operator
ratification in chat; the open questions at the bottom need explicit
rulings.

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

- **OD-1: variety scope — OPEN.** Operator: unsure; too many knobs
  are difficult to control, too few narrow the field. Standing
  recommendation to resolve the tension: a TIERED set. Tier 1
  (v1.3, the photocopy-breakers, 3 knobs only): total_bars from the
  genre range, development-journey selection from the genre pool,
  arrival-bar jitter (+/- 2). Tier 2 (wired but frozen at defaults,
  one switch each, audition later in the lab): entry voice order,
  exordium recipe variant. Three live knobs are controllable —
  each visible in the trace header — and already make the five
  plans differ in length, route and cadence positions; cadence
  VOICING variety falls out of them for free.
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

## Carried over

- Pedal-fourth (cadential 6-4) R015 flags: D012 scoping decision,
  belongs with the criterion-2/#0008 gate discussion.
- DC unreachable in minor journeys (minor arrivals map to HC);
  cadence variety lever once the cadence budget (item 2) lands.
- D013 pair gate location (workflow/todo.md), unchanged.

## Acceptance

Regenerated 5-seed batch (same seeds, output/v1_3) where the five
plans DIFFER (bar counts, cadence bars, journey shapes), interior
cadences number 2-3, C_13's bars 17-18 class is absent batch-wide
(cross_relation count zero), and voice 1's notes above middle C
drop from ~40% (Am_2026) to incidental (no section with both voices
interlocked in one octave band), plus suite green, validate.py
clean, Bob->Chaz checkpoint, fourth listening as the gate.
