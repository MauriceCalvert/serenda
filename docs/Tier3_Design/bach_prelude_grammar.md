# Bach's prelude language — a grammar (not a vocabulary)

> **Note (2026-08-14, VM migration / #0280):** the corpus analysis below stands, but the generator it
> was written to redesign — the Fortspinnung generator (`src/figuration/fortspinnung/`) and the
> `figuration.fortspinnung` genre — was deleted in the VM migration (commit 2bf281de). The prelude now
> composes on `device_schedule` + the VM; read the `src/figuration/fortspinnung/` and
> `figuration.fortspinnung` references below as the (now-deleted) engine this grammar targeted.

Status: analysis complete 2026-07-02. Grounded in nine real pieces dissected from
`bach.db` (per the operator ruling: the only way to design composition logic is to
analyse real Bach). This is the *grammar* — the generative rules and the axes they
vary on — behind the figuration preludes and two-part inventions, written to
redesign the Fortspinnung generator (`src/figuration/fortspinnung/`). It supersedes
the vocabulary-only S1/S2 recipe (mine a head, replay it in the soprano).

## Method

Nine pieces, chosen to span the space, reduced to grammar (harmonic skeleton,
figuration rule, voice relationship, subject, generative principle) and
**cross-checked against the note data**, not the prose:

| BWV | key | bach.db id | grammatical corner |
|---|---|---|---|
| 846 | C maj | 1744 | harmonic arpeggiation, pedal-anchored |
| 847 | C min | 1777 | moto-perpetuo, lockstep both hands |
| 999 | C min | 1495 | style brisé, implied 3-voice from one line |
| 926 | D min | 1497 | figure over active bass, dual-mode |
| 942 | A maj | 45 | two equal voices, migrating motto |
| 784 | A min | 8 | invertible dialogue, half-bar role-swap |
| 785 | B♭ maj | 9 | invertible counterpoint, traded subject |
| 775 | D min | 13 | canon (octave answer), stepwise engine |
| 779 | F maj | 17 | imitation, descending-step rosalia |

Verified facts (examples): 846 has an 8-bar dominant pedal (low G, bars 24–31) and
a 3-bar tonic pedal (bars 32–34); 779's spin is a genuine descending diatonic-scale
bass (G-F-E-D-C-B, bars 17–22), **not** fifths; 775's head is answered at the octave
one bar later; the four dialogue pieces (784/785/775/779) have both voices
near-equally active in 16ths (e.g. 785 ≈ 14.8 vs 14.8 notes/bar).

## The headline finding (the crux)

**The running 16th line is a ROLE that migrates between two independently
voice-led lines — not a soprano figure with a promoted bass.** Eight of the nine
pieces are *not* "figure over held bass." At any instant exactly one voice carries
the running figuration and the other carries complementary slower material, and
**that assignment flips on a schedule** (half-bar in 784, ~1–2 bars in 775/779/785,
~5–6 bars in 926), with both lines valid in either role (invertible counterpoint).
Only 846 is homophonic — and even its "bass" is a sustained chordal *dyad* whose
upper note traces a structural line and whose lower note pins a pedal, never a bare
root.

Our generator sits at the **one** texture Bach uses least — a degenerate homophony:
a mined soprano cell over a bare held root. The gap is not more shapes; it is the
*rule* that distributes one figuration stream across two invertible voices.

## The six grammar axes

Bach's prelude language varies on six orthogonal axes. Our generator pins every one
at a corner.

1. **Harmonic engine** (the local root law of the spinning-out middle), five kinds:
   - **A. Pedal-anchored tonal sentence** — pin a bass note for a run of bars while
     the upper harmony changes over it; a slow stepwise structural bass; 1–2 long
     pedals (846, 847, 999, 926).
   - **B. Real descending-fifths chain** — IC-5 at every step, *tonicising a
     secondary key* at the midpoint (784). Our engine is a degenerate B: a
     mechanical, non-modulating diatonic wheel over static roots.
   - **C. Stepwise / rosalia** — transpose the whole harmonic unit down one diatonic
     step per repetition (779, 775).
   - **D. Modulating arch** — chain short desc-5th / fall-3rd cells with *secondary
     dominants* (borrow ♭7 to tonicise IV, raise the LT to tonicise V/vi) (785, 942).
   - All share a deep 3-part shape: **tonic zone → spinning/modulating middle →
     dominant-lock cadence**. The engine is the *local* law inside that arch.
2. **Harmonic rhythm** (decoupled from engine): 1 chord/bar (pedal engines: 846,
   847, 999, 926), 2 chords/bar (sequence/modulating: 785, 775, 942), or fast /
   *accelerating* as a drive device (784 accelerates 1→2 per bar; 779 ~1 per 3/8).
   Our "one chord per figure-repetition" is neither bar- nor beat-locked — a
   category error.
3. **Figuration fixity**: FIXED cell transposed by harmony (846/847/999/785/779) ·
   FREE re-arpeggiation per chord for voice-leading (784/775/942) · DUAL — fixed
   under static harmony, free-scalar under moving harmony (926).
4. **Texture rung** (the biggest gap) — a ladder of voice-independence:
   - **Rung 0** homophonic, figure over held/pedal support, 16ths never migrate (846).
   - **Rung 1** implied polyphony from one line — style brisé, bass woven in as a
     third strand (999).
   - **Rung 2** complementary-identical lockstep — both hands run the *same* cell
     simultaneously, chord split by register (847).
   - **Rung 3** role-trading — exactly one voice runs the 16ths, the role *swaps* on
     a schedule, idle voice plays slower complementary material, bass arpeggiated not
     held (784/775/779/942, and 926 as scripted exchange).
   - **Rung 4** imitation / invertible counterpoint — a subject stated then *answered*
     (octave, time-lagged) and traded (775/784/779/785). Rungs 3 and 4 compose.
5. **Subject presence**: none — the material is a rhythmic template, not a theme
   (846/847/999) · a figuration head-cell that is spun but not imitated
   (784/785/926/942) · a real imitated subject stated and answered (775/779). The
   subject may live in the **bass** (926) or **migrate** between hands (942). A fugue
   subject is a truncated prefix of a figuration head that happens to get imitated.
6. **Register / density**: flat 16ths (846/847/999) · variable — 8th default
   thickening to 16th runs where harmony is static (942/926) · stepped, with a
   written cadenza break (847/926) · with an optional global registral **arch**
   (999 peaks C5 at the temporal midpoint).

## The generative rule cascade

Given a point `P = (engine, harmonic_rhythm, fixity, contour_family, nct_policy,
texture_rung, subject_mode, density)` a valid Bach-like prelude is produced by:

- **R1 Harmonic plan.** Emit the 3-part arch; instantiate the middle by the engine's
  local root law. Emit chords as **voiced 5-pitch spreads** `p0<p1<p2<p3<p4` over ~2
  octaves — *not bare roots* — so a structural bass line (p1 walks by step, p0 pins
  pedals) and cross-bar suspensions can form.
- **R2 Figuration** (see below).
- **R3 Second voice + texture** by rung: 0 held support · 1 fold bass into one stream
  · 2 same cell both hands · 3 a **carrier-swap scheduler** assigns the running role
  per unit and flips · 4 additionally the idle voice **imitates** the carrier's cell.
- **R4 Subject**: none · spin a head-cell · state-and-answer a subject at the octave a
  fixed lag later (may live in the bass or migrate).
- **R5 Cadence** (replaces the held-tonic stop): lock the dominant, then a texture
  break — (a) dissolve the cell into a free arch run over a tonic pedal through a
  6/4→5/3 + 7–6 suspension chain (846); (b) drop a voice for a solo cadenza then a
  flourish with Picardy third (847/926); (c) converge both voices inward onto V7 → a
  bare octave/unison tonic (784/785/775/779); (d) refuse the tonic and stamp an open
  V (999). **Never a single tacked-on held tonic.**
- **R6 Density / arch** by profile.

**Validity constraints.** Role-trading (rung 3–4) requires an arpeggiated (never
held) second voice, so it forbids rung-0 support. A fixed wide-leap cell (779) pairs
with a stepwise engine (transpose-down-a-step is the spin). FREE re-arpeggiation is
what lets a voice imitate and voice-lead, so rung 4 prefers FREE cells. **Invalid
point: rung-4 imitation over a held-root bass — there is nothing to imitate into.**

## The figuration grammar

**The deep rule (universal across all nine):** a bar of figuration is a
**metric-slot schedule** over the chord's voiced pitches — STRONG slots (on-beat,
every other 16th) take **chord tones** walked in the contour family's order; WEAK
slots take one of {a diatonic passing tone, an upper/lower neighbour, a reiterated
axis/pedal tone, nothing}. Contour, fixity and span are *parameters*, not new rules.

Five **contour families**: straight-up arpeggio (846) · zigzag-around-a-pivot with a
lower neighbour (847) · style-brisé weave folding three strands onto one line (999) ·
turn+arpeggio compound spanning a tenth (785) · wide leap/reach-over zigzag
(784/779/775). Four **NCT policies**: none (dissonance only across bar lines via held
bass) · one baked-in lower-neighbour shimmer (847) · free passing/neighbour + 7–6 at
dominant turns (775/784/942/926) · turn-internal (785).

**The complementary second-voice rule** (the arpeggiated-bass answer — our biggest
gap). Given the leader's `figure(chord, reg_hi)`, the second voice at `reg_lo` is one
of four complements, chosen by rung:
- **Lockstep** (rung 2): the same cell, same onsets, lower register slice of the
  chord (847).
- **Arpeggiated-8th complement** (rung 3 idle voice): a slower broken-chord line on
  the same chord while the partner runs 16ths — arpeggiated, never held (784/785).
- **Octave-imitation answer** (rung 4): restate the leader's cell **voice-led** toward
  the answer interval at the swap lag (see the non-negotiable below).
- **Ornamented-pedal exchange** (rung 3 seam): the resting voice holds an ornamented
  sustained note (mordent) while the other runs, reversing at scripted seams (926).

A **carrier-swap scheduler** picks which voice leads per unit and flips; at climaxes
both may run (interlocking, or parallel 10ths).

## Two non-negotiables the redesign must not get wrong

1. **The running line is a migrating role, not a promoted bass.** The failure mode
   our generator is architecturally primed to commit: keep a fixed
   soprano-runs / bass-accompanies split and merely *fill the bass with notes*. That
   is arpeggiated accompaniment, not dialogue. Build around the carrier-swap
   scheduler + a figuration grammar that re-arpeggiates the current chord for
   voice-leading into the next landing note, so the *same* line reads as leader in one
   unit and complement in the next.
2. **Imitation is not literal transposition.** Verified: BWV784's "octave answer" is
   exact only for the *head* — of 215 aligned notes only 46 are −12; the rest is free
   voice-led counterpoint. Copy-transposing the cell yields mechanical parallel
   octaves and dead counterpoint. The follower must be a **voice-led line seeded by
   the leader's contour and function**, then allowed to diverge. This is exactly what
   the soft-cost two-voice `CounterpointSolver` (the I1 harness:
   reg_off / oriented_intervals / imperfect-seam) is for — solve the answer, don't
   copy it.

## Where our generator sits, and the moves

Our generator pins every axis at a corner: engine = degenerate-B wheel, rhythm =
per-figure, figuration = fixed-one-family-no-NCT soprano cell, texture = degenerate
rung-0 over a bare held root, subject = head-cell soprano-only never imitated,
cadence = single held tonic, density = flat.

- **Move 1 — arpeggiated bass** (the 784/785 ask): rung 0 → {2,3,4} via the
  complementary second-voice rule + the carrier-swap scheduler.
- **Move 2 — real engine variety** (the 775/779 ask): add stepwise/rosalia,
  modulating-arch, pedal-anchored; make descending-fifths *real* (modulate). Voice
  chords as 5-pitch spreads.
- **Move 3 — figuration grammar not vocabulary**: metric-slot schedule + five contour
  families + four NCT policies + fixity switch.
- **Move 4 — subject & imitation**: promote the head-cell to a stateable/answerable
  subject (voice-led answer, per non-negotiable 2).
- **Move 5 — cadence & density**: the R5 cadence library + a density knob + optional
  arch.

Reaching 784/785 = Moves 1+3+5; reaching 775/779 = Moves 1+2+3+4+5.

## Build sequence (each independently auditionable; byte-identity guarded early)

- **Step 0 — chord-voicing spine.** Replace bare-root emission with 5-pitch voiced
  spreads carrying a structural bass. Invisible alone; verify the soprano is
  byte-identical. Unblocks Moves 1/2/5. **BUILT 2026-07-03**
  (`figuration/fortspinnung/voicing.py`, on the planner path): p0 = the
  pinned/root bass (byte-compatible with the held floor), p1 = the walking
  structural tone capped under the figure's register, p2..p4 = the compact
  upper stack reserved as Step-1's tone supply. First consumer: the held
  floor as the 846 sustained dyad (`render_bass(spread=...)`); the soprano
  and all default paths byte-identical (voiced=False / render_period).
- **Step 1 — figuration grammar** (Move 3). Refactor the single mined contour into
  the metric-slot schedule + params; ship reproducing the current soprano
  byte-identically as the default, then expose the knobs. Deliver FREE and wide-leap
  families early. Audition: the "pure Bach" 5-note surface still lands; a wide-leap
  (779) and turn+arpeggio (785) family also read as Bach. **FIRST SLICE BUILT
  2026-07-03** (`figuration/fortspinnung/slot_figure.py`, planner path): the
  metric-slot schedule (strong = chord tones, weak = isolated stepwise
  passing/neighbour), interval magnitude respected (the ±2-rung collapse
  undone), augmentation/diminution via per-step grain/note-count with the
  harmonic rhythm following (axis 2), FREE fixity, and the FIRST contour
  family — the 846 straight-up arpeggio as a `StepFigure.moves` pattern
  (cells must follow the harmony: the head's own arc re-seated identically
  read as a stuck turn, operator "nonsense" verdict); CLASSIC (the shipped
  16th walk) stays the byte-identical default. **Operator ruling
  2026-07-03: augmented 8th figures are "not bach, not baroque" — the
  prelude's line stays on the 1/16 grid (as the fantasia ruling); the slot
  machinery is UNWIRED in production and its future is 16th-grid contour
  variety, not note-value change.** Remaining: the other four contour
  families, the four NCT policies, DUAL fixity, chained scale runs.
- **Step 2 — arpeggiated bass, lockstep + 8th-complement** (Move 1a–c, easiest rungs).
  A second `figure()` call at `reg_lo`; the two simplest complements; no scheduler
  yet. **This delivers the operator's "arpeggiate the bass" ask (784/785) at minimal
  risk.** Audition against 784/785.
- **Step 3 — carrier-swap scheduler + voice-led imitation** (Rung 3/4). The
  boolean-per-unit swap schedule + a **solved** (not copied) answer voice via the
  soft-cost solver. The invertible dialogue of 784/785 and the core of 775/779.
- **Step 4 — engine library** (Move 2). Stepwise/rosalia (the genuine 775/779
  variety), pedal-anchored, modulating-arch; make descending-fifths real. Audition
  each engine against its exemplar.
- **Step 5 — cadence library + density/arch** (Move 5). The four R5 cadences chosen
  by piece-type; the density knob; the optional arch; dual-mode figuration (926);
  subject-in-bass / migrating-motto.

Guard byte-identity at Steps 0–1 (default params reproduce the current output);
every step ships with its exemplar-piece audition as the falsifiable gate.

## Operator rulings on the intensity toolbox (2026-07-02)

The bass density was made a first-class **intensity knob** — an ordered scale of
notes-per-chord: `held (1) < sparse (2) < broken (3) < running (16ths)`. All
three lighter rungs auditioned "great". This is the primitive the carrier-swap
(Step 3) rides, and the operator ruled how it governs readability:

- **Lead↔follower CONTRAST is the readability mechanism.** In the dialogue the
  follower must sit far enough below the lead that the ear tracks who leads.
- **Follower intensity ∈ {held, sparse}, NEVER broken.** `held` is the clearest
  follower (drops out to a sustained note); `sparse` "could work for high
  intensity"; `broken` as a follower "loses readability" (both voices busy) — so
  `broken`/`running` are LEAD-only weights. Step 3's swap schedule must enforce
  this: assign the running lead a high weight and force the follower to
  held/sparse, never broken.
- **Intensity as a structural arc (future).** A piece may traverse
  `held → sparse → broken` as a density crescendo toward a climax (the axis-6
  density profile / R6 arch) — a sanctioned dramatic use, deferred.

Framing (operator): these axes/knobs are a composable **toolbox**, not a fixed
pipeline — the value is in the orthogonal primitives, combined per piece.

## Operator ruling on the opening (2026-07-02)

The generator opened every prelude with the bass on the very first attack
(`solo_chords=0`). The operator's directive: *"Bach's preludes usually start
with the soprano solo and bass entering after a starting flourish."* To ground
it, the 26 openable inventions + little preludes/praeambula in `samples/bach`
were dissected from their `.note` openings (offsets in whole notes; solo length
= the offset at which two-voice texture begins ÷ bar length). The distribution is
**bimodal — there is no moderate solo**:

- **7/26 open with no solo** (both voices on the downbeat): BWV939, 941, 942,
  926, 927, 780, 783.
- **11/26 open with a *sliver*** — a bass note on the downbeat, the running
  figure joining one 16th later (≈ our current 784-style texture): BWV784, 846a,
  924, 999, 932, 568, 782, 776, 777, 778, 785.
- **8/26 open with a genuine ½–2-bar soprano solo**: BWV775, 773, 774 (2 bars);
  779, 781, 930 (1 bar); 928 (½); 786 (¼).

**The decisive fact:** every one of the 7 *substantial* (≥ ½-bar) solos is
answered **imitatively** — the second voice enters restating the subject
transposed (BWV775 = subject two octaves down; BWV779 = an octave down as
arpeggiated 8ths); **0%** of the short/zero openers are imitative. So a real
soprano-solo opening is *inseparable* from an imitative answer — it rides the
carrier-swap dialogue, not a held or broken accompaniment.

**Ruling (operator ear-choice 2026-07-02):** the production default is the
**invention solo-and-answer** opening — the soprano states the head **alone for
~1 bar (3 chords)**, then the low voice enters as the **voice-led answer** (grammar
non-negotiable #2: solved, not copied) and the running role trades every 4 chords.
Implemented as the production recipe in `figuration/fortspinnung/audition.py`
(`PRODUCTION_SOLO_CHORDS=3`, `PRODUCTION_CHORDS_PER_LEAD=4`); the static
broken-bass texture remains reachable (`--chords-per-lead 0`). The repro golden
(`solo_chords=0`) is untouched, so `s1_low.mid` stays byte-identical. Guarded by
`check_production_default_opens_with_invention_solo` (the low voice must enter
strictly after the soprano; the no-solo render is the rejected fixture). The
*in-idiom minimal* alternative (a 1-chord non-imitative sliver, matching the
846a/924/999 arpeggio-prelude family) was auditioned and **not** chosen.

## Operator rulings on the engine library (2026-07-02)

The four engines were auditioned (each in its natural texture). Verdicts:
**descending_fifths** (default), **imitation_restate** ("nice") and
**descending_step** ("very nice") landed; **pedal_point** needed two fixes. The
per-engine `.note`-grounded faithfulness pass found the library root-skeleton
faithful but harmonically degenerate — the shared gap is that the vocabulary had
no seventh chords. Three rulings, all now implemented (`figuration.fortspinnung`;
the three winners + the repro golden stay byte-identical):

- **Seventh chords.** Every exemplar sounds its 7ths (779 = C7/B(o)7/A7/Gm7/F7;
  846 = G7/V7sus4; 775 = A7). Added a `seventh:` step flag (`EngineStep` ->
  `scale.chord_pcs` stacks the diatonic 1-3-5-7); `pedal_point` uses it for the
  846 G7 the bare triad threw away. (The genuine Move-2 ask -- a *modulating*
  descending-fifths with chromatic secondary dominants, BWV 784 -- remains a
  larger vocabulary build, deferred.)
- **Cadences too frequent -> halve them.** Each prelude was one 8-chord circle
  then a close, so the arrival landed too often. `render_period(repeats=N)` spins
  the circle N times before the single cadence; production ships `repeats=2`.
- **A harpsichord drone must not sound one pitch for a whole bar.** A held pedal
  cannot sustain; it must move *before* its own continuous time reaches a bar and
  return -- "the drone is 2 pitches". Realised as a per-run octave oscillation in
  `bass.pedal_octave` (the held bass flips an octave just before a full bar of
  the same pitch elapses); a moving bass never triggers it, so it is byte-safe.
  The broken/sparse (moving-bass) pedal was rejected -- it loses the pedal identity.
  (Amended 2026-07-03, #0120 Tier 1: the rock's direction is geometric. The
  original unconditional +12 lift could climb above the running figure's dive
  floor -- an unintentional voice crossing surfaced by the liquidated lock --
  and an unconditional -12 dip reached subcontra pitches the operator ruled
  "silly". The pedal rocks UP exactly when its upper octave stays strictly
  below the figure's floor (soprano_anchor - ladder_half; the arch only ever
  raises the anchor), else DOWN -- the 846 register, the LOW dominant G.)

## Known gaps — what the nine pieces under-cover (do NOT claim these are solved)

- **Invertible counterpoint only at the octave.** No double counterpoint at the 12th
  (the workhorse of the more chromatic invention/sinfonia writing).
- **No chromatic sequence engine** (chromatic 5-6, omnibus, chromatic-4th bass) — a
  whole prelude idiom absent from the sample.
- **No phrase structure / hypermetre** — these are continuous-spin textures;
  antecedent-consequent, hemiola, elision, cadence-then-restart are not modelled here.
- **Liquidation under-covered** — how the running texture *dissolves* into the cadence
  (surface thinning, motivic liquidation) is described for only 847/942; it is what
  makes an ending feel earned rather than stopped.
- **Global register migration** as a spanning shape (only 999/926 hint at it).
- **≥3 implied voices** — 846 is voiced as *five* pitches; the latent bass / inner-pedal
  / arpeggiated-upper structure is under-modelled at 2 voices.
- **Bar-numbering caveat**: the reductions mix notated-bar and half-bar conventions
  (e.g. 785/775 are half-bar-numbered). Re-derive bar units from `Offset` before
  trusting any bar index.

## Provenance

`D:\projects\Barok\barok\db\bach.db`, tNote(midiNote, Offset/Duration in whole
notes), track==voice for the 2-part pieces. Pieces (id): 846=1744, 847=1777,
999=1495, 926=1497, 942=45, 784=8, 785=9, 775=13, 779=17. Analysis: 9 per-piece
grammar reductions + a synthesis + an adversarial completeness critic, each claim
re-derived from the note data.
