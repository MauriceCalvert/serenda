---
id: 349
slug: canon-subject-lacks-gesture
severity: medium
disposition: open
scope: canon.canon_engine
rules: [D020]
blocked_by: []
---

## Problem

The canon engine's surface **is** its subject, and the drawn subjects have no *gesture* — they are
legal 16th-note runs that satisfy the invertibility checker but carry none of the shape a real canon
subject has. Every complaint the operator's ear raised on the engine's canons traces to this one
place:

- **Too dissonant.** Measured on `canon_third`/`canon_contrary` C/1000 (16-bar body): **38–45 % of
  vertical dyads are dissonant**, with 25–27 harsh (semitone/tritone) per piece and runs of up to 5
  consecutive dissonances. Bach's own 2-voice canons are **12–27 %** (AoF: octave 20, third 27,
  fifth 12, contrary 19). Roughly double the rate.
- **Never breathes.** The two voices attack apart only **50–53 %** of the time versus Bach's
  **75–79 %** — the engine is near-lockstep, so every dissonance is an exposed fresh dyad instead of
  a passing tone against a held note. Bob (isolated) independently: *"the motion never breathes —
  wall to wall, motoric."*
- **Noodles.** Bob on the same file: *"the opening subject genuinely wriggles — an aimless,
  unmemorable subject."*

Because the cell solver's continuation is nothing but re-tiled contiguous slices of the drawn
subject (`canon_vocab.cell_vocabulary` → `canon_generator.append_cell`), the surface's rhythm and
contour ARE the subject's. A surface-side lever cannot fix it:

- A **run-cap** (break every fast run > 4 with a longer note — built, `SolverWeights.max_fast_run`)
  trims the worst runs but leaves the base a 16th: dissonance moved 45 %→41 %, staggering 53 %→53 %,
  16th-fraction 51 %→51 %. Measured, not guessed.
- **Augmentation** (mint the base at 2× so 16ths become 8ths) would slow the noodling without making
  it music — papering over the higher-level problem (operator, 2026-09-03).

D020 is satisfied (the canon does draw from the subject generator) — this is not a provenance
breach; it is that the generator's output for a canon has the *counterpoint* of a subject and none
of the *gesture*.

## What a real canon subject IS (corpus)

Mined slice `data/mined/canon2v/` — 11 two-voice canons (AoF alla Ottava/Decima/Duodecima/
Augmentation mvts 176–179, BWV 1075/1086 mvts 202/206, the BWV 1087 ground-canons 529–532, BWV 988
mvt 600). Genre-bound (a lower bound). The engine failed at phase-10 grammar mining *correctly*: a
canon is not a ground-plus-episodes texture — its pervasive devices are **modulate + trade**, not a
single ground. Faithfulness was checked (the notes were read right); musical value is the operator's
ear.

**Vocabulary — the atomic figures** (from the six substantial openings, leader before the follower
enters):

- **A head LEAP** that sets the tonal + register frame: down a 5th (176 octave, 177 third), up a 6th
  (179 contrary), up a 4th then an 8ve (202), or a filled 5th (206). This is the mined `leap` marginal
  (300, dominant) — a frame-setting attack, not noodling.
- **Stepwise spin (Fortspinnung)** immediately after, usually filling or continuing the leap
  (`A→D`, then `D-C#-D-E-D-E-F-G`, 176).
- **Neighbour turn** — a 3–4 note oscillation round a scale tone (`D-C#-D-E-D`).
- **Arpeggio** outlining the harmony (`D-F-A`, 177).
- **Arch** — descent-then-ascent (206) or ascent-then-descent (202).

**Grammar — how they combine:**

- **HEAD → SPIN → cadence.** A *weighted* head (the leap on a longer note: dotted-8th to dotted-half),
  then stepwise spinning-out decorated with neighbour turns and arpeggios, arching to a landmark
  (177's climax is bar 18, then a long descent to the nadir at the final bar).
- **8th-based, and it breathes.** Bach's non-octave canon subjects are 8th/quarter music with longer
  notes interspersed — 177 opens on dotted-*halves*, 179 threads *halves* between its 8ths/16ths, 202
  is steady quarters, 206 dotted-half + quarters. Only the octave canon (176) is 16th-dense — and
  that is the one texture the engine imitates for *all* of them. Mined currency, 177: **684 eighths to
  453 sixteenths**.
- **Dovetail.** Imitation degree 0.64; the conversation table shows one voice running while the other
  holds ("other"). The staggering is *built into the subject's rhythm* so the offset copy interlocks
  (177 dovetails 1752 times).

Caveat (dial, not law): the AoF canons are deliberately disjunct contrapuntal studies (leap-heavy
aggregate), while BWV 1086 is purely scalar — how singable vs how disjunct is set by ear.

## The fix (own session)

Compose the canon's subject **gesture-first**, then check it for canon-legality — the reverse of the
current enumerate-then-rank. In order: **a frame-setting head leap → a stepwise spin that fills it →
neighbour/arpeggio decoration → over an 8th base with longer notes breathing at the gesture seams.**
This connects to the operator's gesture-first subject-generator rethink (MEMORY `LIVE DIRECTION`,
"RETHINK SUBJECTS GESTURE-FIRST") and to the harmonic-journey spine already built for the canon
(`canon_schedule`, parked). It is a subject-generation problem, not a canon-surface one, so it earns
its own session.

## Evidence / repro

- Mined analysis: `data/mined/canon2v/` (`gesture_grammar.yaml`, `piece/*.txt`, `provenance.json` —
  stamp it against the corpus in front of you; ids do not survive a rebuild).
- Surface measurement: `compose --genre canon_third --home-key C --seed 1000`, then measure vertical
  dyads and staggered onsets on the `.note` (script in the 2026-09-03 session) — 45 % dissonant / 53 %
  staggered, versus Bach's 27 % / 79 %.

## Related

- The run-cap (`SolverWeights.max_fast_run`, breathing presets — LIVE) and the harmonic journey
  (`canon_schedule` / `canon_image._region_tables` / `key_plan: journey` — built, PARKED off, seam-killed)
  are LANDED on master as parked infrastructure (canon_engine.md §11.3, §11.5); both ride ON a good
  subject and are re-auditioned once this subject work lands.

## Update 2026-09-03 — the good subject now exists; a static-canon `literal_repeat` surfaced

SG Session 2 Phase 1 landed the on-demand gesture-first product-A subject the canon draws
(`--intricacy solo` → `DcpSubjectSource.generate_subject`, worktree `s/sg-complex`). The gesture
subject IS the shape this finding asked for (a crotchet head + arpeggio/leap → tonic close, not a
16th run). Auditioning them (`compose --genre canon_contrary/canon_third --home-key C --intricacy
solo`, seeds 1000/42/7) surfaced a SECOND, related defect: **the static single-key canon collapses
into a `literal_repeat` loop on self-similar subjects** — 3/6 solo pieces (contrary 42/7, third 7:
a 2-event cell walked ×38), and **the library baseline hits it too (`third_42`)**, so it is a
PRE-EXISTING canon-engine defect the static canon has always carried, merely triggered more often
by the (correctly) more cell-self-similar gesture subjects. This is the same root this finding
names — the static canon has no variety mechanism — and its fix is the parked harmonic journey
(each repetition in a new key is not a literal repeat). Operator ruling 2026-09-03: **leave the
`literal_repeat` to the journey re-audition** (this finding's own next step), and proceed with the
Session-2 complex (product B) first. So the journey re-audition now has both its blockers resolved
in principle: a gesture subject exists, and the `literal_repeat` it exposes is exactly what the
journey breaks.

## Update 2026-09-04 — shape landed; the journey ruled out for a strict pair; accompany it instead

Session `s/subject-shape`, all operator-approved by ear:

1. **Shape (the subject's gesture) — LANDED.** The composer's spin was a fixed `sequence + neighbour`
   chain that flattened every head into a tonic wiggle (design §4.2 step 2 was only half-built). Added
   the two SHAPE verbs the design names — `gesture_shape.leap_fill` (a leap answered by a run, an arch)
   and `gesture_shape.arpeggio` (a broken tonic triad) — keyed to the head's gesture (scale/hammer →
   leap-fill, leap/triadic → arpeggio, neighbour stays a gentle turn), register-aware so they stay in
   compass whatever the head's register. Bare subjects now go somewhere (ambitus ~a 7th, cell restated,
   arrive on the tonic); operator: "shape is right".
2. **The journey does NOT rescue the strict canon (re-auditioned, RULED OUT).** A shaped clean-cell
   subject makes the static canon's repetition an exact `literal_repeat` error — the checker now agrees
   with the ear. Re-enabling `key_plan: journey` on the shaped subjects split into two failure modes,
   neither clean: an F-using subject modulates but the lagging follower clashes (`unwarranted_chromatic`);
   a chord-tone subject that dodges the clash also dodges the modulation (C and G identical) and still
   `literal_repeat`s. A strict pair is either static or clashing — structural (canon_engine.md §11.3).
3. **The fix: accompany the strict pair with a free bass (R-5) — LANDED (operator's call).** New
   `contrary_accompanied` preset / `canon_contrary_accompanied` genre = the `contrary` pair + a
   `kind: free` walking bass (the `octave_accompanied` model over the contrary pair), on the distinct-body
   `sinfonia_trio`. Error-clean, no `literal_repeat`; the free bass carries the variety the strict pair
   cannot. Operator-approved by ear 2026-09-04.

RESIDUAL (finding kept OPEN): `canon_third` / `canon_fifth` are still bare strict pairs — a shaped solo
subject there will `literal_repeat` too; they want the same accompaniment (`third_accompanied` /
`fifth_accompanied` presets, the same one-line free-bass voice). The finding's "8th base with holds"
sub-goal was tried as a per-genre currency slice and REVERTED (it regressed dissonance without the holds
and did not move the ear); the shape verbs supersede it as the subject-quality fix.
