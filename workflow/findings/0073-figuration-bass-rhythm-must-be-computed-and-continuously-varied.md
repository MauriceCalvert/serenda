---
id: 73
slug: figuration-bass-rhythm-must-be-computed-and-continuously-varied
severity: high
scope: figuration/figuration_renderer
rules: [D005, A003, A001, A005]
blocked_by: []
disposition: open
---

# The figuration bass needs a COMPUTED, continuously-varying walking rhythm

## Origin (operator audition, 2026-06-22/23)

Auditioning the prelude bass across four sessions of attempts:

> "the bass rhythm is static, bars of nothing but crotchets. if i play the
> bass solo, it's just noodling. the bass must interact, it must have a tune
> with rhythm, occasionally faster than the soprano."

And the architectural flag that reframes the whole problem:

> the soprano rhythm vocabulary was hard-coded ("let me add another 2 just in
> case"); predefining a table of bar patterns is the wrong approach.

## Repro

Any current prelude render (`briefs/prelude_probe.yaml`, seeds 42 / 3331).
Solo the bass (track 1): it is a stepwise scale-walk in near-uniform
crotchets — a meandering line with no rhythmic identity. The harmony moves,
the soprano sings (operator-accepted, "S1 excellent"), but the bass does not
carry its own tune-with-rhythm.

## The requirement (operator, precise)

1. **The bass WALKS** — an independent, mostly-stepwise melodic line that is
   meaningful *soloed*: a tune, not a scale-noodle.
2. **Its RHYTHM varies almost CONTINUOUSLY** — no uniform stretches, never
   "bars of nothing but crotchets". Mixed note values turning over *faster*
   than the soprano (whose one figure holds for a whole section).
3. **OCCASIONALLY FASTER than the soprano** — bursts at, or briefly above, the
   soprano's fastest value, where the soprano thins.
4. **It INTERACTS with the soprano** — complementary activity: the bass moves
   where the soprano rests, rests where the soprano runs.
5. **NOT figure-trading (#0072)** — the soprano stays the lead figure
   throughout (operator chose "bass motif, soprano stays lead", 2026-06-23).
   The bass never takes over the figure; it is the livelier *accompanying*
   voice, not a co-lead.

## The architectural constraint (D005 / A001 / A003) — the crux

The bass rhythm must be **COMPUTED** from the musical context, deterministically
(A005) — **not selected from a predefined table of bar patterns.** A hard-coded
`FIGURATION_BASS_FIGURE_RHYTHMS` vocabulary would repeat the D005 violation the
operator flagged in the soprano's `FIGURATION_FIGURE_RHYTHMS` (a hand-authored
list of 8 broken-chord bar rhythms — "compute patterns from budget, don't
predefine variants"). Hand-adding patterns "just in case" is the anti-pattern.

Compute the rhythm from data the renderer already holds:

- **The soprano's rhythm** (`bar_fig`): the bass as its rhythmic COMPLEMENT —
  subdivide (run) where the soprano sustains a long note; lengthen / sustain
  where the soprano runs semiquavers. Variety then emerges from the
  *relationship* (interaction, req. 3+4), not a table, and it varies as the
  soprano's figure varies.
- **The harmonic rhythm and the bar's contour / budget** (D005): how much
  melodic ground the line must cover to the next anchor sizes the run; a held
  harmony invites a sustained bass note.
- **The arc**: density rises into cadences.

The pitch line keeps the accepted S3c walking logic (chord tones on structural
beats, stepwise between, parallel-clean at source, seam note imperfect) but
must be made **non-stalling**: never re-strike a pitch to fill time (that is
the rejected "repeated notes"); always move by step/neighbour, ranging the
register as needed so a fast passage has somewhere to go.

## Rejected approaches (do NOT re-attempt)

- **Blocky per-section acceleration** (semibreve -> minim -> crotchet by
  section index, `FIGURATION_BASS_RHYTHMS`): "totally wrong, 6 semibreves, a
  dozen minims, a raft of crotchets."
- **Density-cell planner** (rhythm cells chosen to hit a density target):
  "totally wrong / useless."
- **Contour subdivide-on-thirds + drive-on-function** (this session, in the
  working tree at the time of filing): rhythm derived by subdividing only the
  third-leaps of a scale-walk and only on dominant/pre-dominant bars. Too
  sparse — the walk steps most of the time, so bars default to uniform
  crotchets; "static, noodling". The two temperaments tried (drive on D vs
  D+PD) sounded identical (they differ by ~2 quavers over 32 bars).

## Related debt

- The soprano `FIGURATION_FIGURE_RHYTHMS` is itself a predefined-variant table
  (the same D005 smell). It was operator-accepted ("S1 excellent"), so it is
  lower priority than the bass — but the same computed treatment should reach
  it eventually. Flag, do not enshrine by copying the pattern to the bass.

## Acceptance

Operator ear: the bass, soloed, is a tune whose rhythm varies almost
continuously, occasionally outruns the soprano, and interacts with it. Closes
on an operator audition verdict, not a green checker. The validator ships a
fixture it must reject — e.g. a figuration bass containing a bar of uniform
crotchets, or any unvaried multi-bar stretch.

Related: docs/Tier3_Design/prelude_full.md (S3), #0072 (figure-trading,
deferred), #0071 (cadence variety).
