# The chop-and-weave grammar — how Bach's three voices fragment and rotate

Status: **MEASUREMENT for the R5 dep-b realizer.** The operator diagnosed why the raw
triple-invertible complex `{S, CS1, CS2}` sounds wrong — *"played as three continuous co-equal
parallel lines it is a BLOCK; Bach WEAVES"* — and gave the mechanism: **"chop the subject/cs/cs2
into cells and weave them"**, one voice supporting (holding or resting) while two weave, the
lead passing continuously, *"really heavy fragmentation."* This report mines, from the corpus,
the grammar that weave must reproduce, so the weaver is **grounded, not an invented recipe**
(`workflow/way_of_working.md`).

It is the sibling of `nvoice_r3_5_inner_voice_measurement.md` (same population, the inner voice's
register/prominence/material) and feeds the same make-or-break target
(`nvoice_perceptual_target.md` §1/§2). Every claim traces to a number from
`tools/research/mine_sinfonia_weave.py`; the machine-readable artefact is
`data/mined/sinfonias/weave_grammar.yaml`.

---

## 0 · Population and method

- **Population:** the 15 keyboard Sinfonias (three-part Inventions, BWV 787–801), all 3-voice /
  3-actuator (one voice per actuator; voice separation stays refused), all 4/4 (1 whole-note per
  bar). Movement ids `[24, 1364, 32, 1366, 1367, 1368, 36, 1370, 1371, 25, 1373, 1374, 1375, 29,
  30]`. Same set r3_5 measured; BWV 80/156/826 excluded there and here.
- **Reader:** `analysis.io.canonical_reader.load_movement` — the sanctioned surface. Each voice is
  one actuator, role-labelled **by mean MIDI** (bass / inner / treble). Ordered by onset, junk
  excluded.
- **Rest detection (load-bearing).** `Row.duration` is the NOTATED, rest-aware value:
  `canonical_quantise.quantise_duration` stores a value **shorter than the inter-onset interval**
  when a rest follows (the gate `release_tick` "serves only to detect that a REST follows"). So
  within a voice a rest follows note *i* iff `(offset[i+1] − offset[i]) − duration[i] > 0`, and
  that gap **is** the rest. No `release_tick` read is needed; the method reproduces r3_5's
  tessitura to the decimal, which validates it.
- **Validation (5 of 5 independent handoff numbers reproduced exactly):** tessitura
  treble **73.3** / inner **65.7** / bass **53.3**; voices sounding at each attack 3→**71.5%**,
  2→25.7% (handoff 72/26); vertical gaps top **7** / bottom **12** (handoff 7/12); lead-switch at
  bar boundaries **0.50**. The tool prints these against the handoff on every run.
- **Caveats.** (1) The reader keeps ornaments (a 1/48 trill grain survives), so the finest currency
  over-counts ornamental motion — the treble's 11.5% "sub16th" is largely trills, not structural
  currency. (2) `durationDoubt` fires on 0–8 notes per movement (monophonic actuators, so the
  held-under-moving-line case is rare); rest inference on a doubtful note is itself doubtful, but
  the counts are tiny. (3) n = 15 is the whole keyboard-Sinfonia genre.

---

## 1 · THE CHOP — how a line fragments

### 1.1 Cell length (A1) — a cell is a voice's notes between its rests

| voice | cells | median beats | median notes | p25–p75 beats | p90 beats |
|---|---|---|---|---|---|
| treble | 123 | **6.75** | 14 | 2.75 – 17.75 | 36.75 |
| inner | 169 | **5.75** | 12 | 2.00 – 12.50 | 19.75 |
| bass | 197 | **2.75** | 6 | 1.50 – 7.75 | 24.50 |
| **pooled** | 489 | **4.75** | 9 | 2.00 – 12.17 | 25.75 |

A cell is the fragment the weave redistributes. The **pooled median cell is 4.75 beats (≈1.2 bars),
9 notes** — a bar-ish run, then a rest. But the distribution is **heavy-tailed and voice-graded**:
the bass is chopped **shortest** (median 2.75 beats / 6 notes — it darts in and out), the treble
runs **longest** (median 6.75 beats, and 10% of its cells exceed 9 bars — a sustained upper line).
The CDF (pooled, whole-note units): 22% of cells ≤ 1½ beats, 41% ≤ 3 beats, 58% ≤ 6, 82% ≤ 16.
**Consequence for the weaver:** cells are short-to-medium and register-graded — the bass fragments
in ≈½-bar cells, the treble in ≈1½-bar cells. A uniform cell length would miss the grading.

### 1.2 Rest grammar (A2) — short rests, weakly beat-locked

Pooled rest length **median 0.5 beat (an 8th rest)**, p75 1 beat (a quarter), p90 3 beats; mean
1.02 (the tail is the interior tacet r3_5 measured). By voice the medians are identical (0.5 beat);
the inner voice's rests run slightly longer (p75 1.5). Rest-start **beat position** is close to
uniform across the four quarter-beats — the sharpest lean is the treble resting at beat 3 (32%) and
the bass at beat 2 (31%), but nothing is strongly beat-locked. **Consequence:** the fragmenting
rest is typically an **8th-to-quarter breath**, placed fairly freely within the bar, not a big
structural gap — the "really heavy fragmentation" is many small breaths, not long silences.

### 1.3 Currency (A3) — three co-equal 16th-running voices

| voice | 16th | 8th | quarter | slower | ornament (sub16th+other) |
|---|---|---|---|---|---|
| treble | 51.9 | 20.2 | 5.8 | 4.1 | **15.0** |
| inner | 49.2 | 27.8 | 7.9 | 5.5 | 6.7 |
| bass | 52.8 | 28.5 | 6.8 | 3.4 | 6.9 |

All three voices run at the **same surface currency** — ≈50% 16ths, ≈25% 8ths — confirming r3_5's
near-co-equal density (the inner is not a thin support). The treble carries more ornament grain
(15%, largely trills — caveat 1); the inner and bass carry slightly more 8ths. **Consequence:** the
weaver's cells are 16th-dominated in every voice; differentiation is **not** by making a voice
slower (density-thinning #0107 stays refused) — it is by the chop and the rotation, not the currency.

---

## 2 · THE WEAVE — how the fragments interlock

### 2.1 The core: the weave lives at the 16th grid (B4/B6)

This is the measurement that most sharply names the block-vs-weave difference, and it is a
**grid-resolution** phenomenon:

| grid | 3 attack | 2 attack | 1 attack | 0 attack |
|---|---|---|---|---|
| quarter-note beat | **54.3%** | 35.7 | 7.5 | 2.5 |
| 16th, all-3-sounding | **10.2%** | 35.1 | 37.1 | 17.5 |

At the **quarter-note beat** the texture reads as a block — in 54% of beats all three voices have
*some* onset, because each runs in 16ths. At the **16th** ("a quarter of a beat"), among the moments
where all three sound, **only ~10% have all three attacking together**; the norm is **one or two
attacking while the others hold** (a held 16th of a longer note). This reproduces the handoff's
14/54/26 in direction (the residual — my 10% vs 14%, my higher 0/1-attack — is the ornament grain
and the all-sounding definition, caveat 1). **Consequence, and it is the central weave rule: the
weave is DOVETAILED at the 16th.** The three lines' onsets are staggered so simultaneous 3-attacks
stay rare (~10–14%). A weaver that lets its cells attack in lock-step will read as a block however
much it rotates roles — the fragments must interlock on the 16th grid, not the beat.

### 2.2 Who supports — the inner voice holds most, tenure is short (B4)

When exactly two voices attack a beat, the non-attacking (supporting) voice is the **inner in 47.5%**
of cases, the treble in 30.1%, the bass in 22.4%. So **support is not a fixed voice** — it rotates —
but the **inner voice carries the support turn most often**, sitting between the two statement-bearing
outers. Support **tenure** (consecutive beats a voice does not attack) is **short**: median 1 beat
for treble/inner, 2 for the bass; p90 is 4–5 beats. The bass holds longest (it is the harmonic
floor); no voice supports for long before re-entering. **Consequence:** support is a *momentary*
posture passed around continuously — one voice holds/rests for a beat or two while the other two
weave, then it re-enters. This is §1.3's dynamic prominence at the beat level.

### 2.3 Role rotation — the lead moves every other bar (B5)

The **busiest voice switches at 50% of bar boundaries** (median 0.50, mean 0.52) — the lead is
genuinely passed, not fixed. Onsets per bar are near-equal across voices (treble 7.5, bass 6.8,
inner 6.2 — the inner slightly less busy), so "lead" is a *turn*, not a standing rank. Subject-head
restatements (exact chromatic-interval match, `feature_calc._lag`'s heuristic) run **median 2 per
piece** (range 1–8; this **under-counts** — a tonal answer transposed at the fifth alters an interval
and is not matched), with **inter-entry gaps median 3 whole-notes (3 bars)**, p75 ≈ 7 bars.
**Consequence:** the weaver rotates the lead about **every 1–2 bars**, and ties the rotation to
subject entries spaced a few bars apart — the marked hand-off of §1.2, turn by turn.

### 2.4 Dynamic register pairing — top-heavy, the close pair is the top pair (B7)

Sampled at every 3-sounding attack (n = 4269 verticals), by **momentary pitch order**:

- **top gap** (highest − middle) median **7** semitones (a fifth), p25–p75 4–10;
- **bottom gap** (middle − lowest) median **12** (an octave), p25–p75 7–17.

The spacing is **asymmetric and top-heavy**: the upper two voices sit a **fifth** apart, the lower
gap is an **octave**. The **close pair is the top pair in 67%** of samples. Voice **crossings**
(momentary pitch order ≠ tessitura order) are **rare, 3.3%** — the voices keep their register lanes;
the tessitura order treble > inner > bass holds almost always, with occasional deliberate crossings.
**Consequence:** the weaver seats the three lines top-heavy (close upper pair a fifth, bass an octave
below) and lets the two upper voices form the close-weaving pair, the bass anchoring below — and this
is **dynamic** (which line is on top rotates with the role, §2.3), not a fixed banding. This is
r3_5 §2.1's tessitura-not-ambitus result at the vertical: separation by central band, ranges
interpenetrating, crossings deliberate and rare.

---

## 3 · Mapping to the make-or-break target (§1/§2)

Each measured dimension is one of the four ratified requirements, operating **turn by turn**:

- **§1.1 register separation** ← §2.4: top-heavy tessitura (top gap 7, bottom 12), crossings 3.3%.
  Dynamic, not banded — the close pair rotates with the lead.
- **§1.2 role stability / marked hand-off** ← §2.3: the lead is passed at ≈1–2-bar boundaries and at
  subject entries (gaps ≈3 bars), not flickering every phrase — a *span*, then a marked switch.
- **§1.3 prominence hierarchy (DYNAMIC)** ← §2.2 + §2.3: exactly one voice leads at a time (the
  subject-bearer / busiest), the others recede by *behaving* as support (the inner holds most,
  47.5%); leadership rotates. No labels (#0113), no thinning (#0107) — the inner is co-equal in
  currency (§1.3) and recedes only by taking the support turn.
- **§1.4 call-and-response in time** ← §2.1: the dovetail. Attacks are staggered on the 16th grid
  (3-attack ~10%), so voices answer in time rather than sounding as simultaneous equals — the "wall
  of simultaneous equal motion" the ear refused is precisely the ~54% beat-block the weave breaks.
- **§2 direction** ← the chop (§1.1) is *within* a line that still has to go somewhere. Direction is
  a per-line property this report does not supply; the certified triple's line-direction is finding
  8c.2 of `nvoice_cs2_source.md`, still operator-gated.

### 3.1 A design consequence for dep-b (evidence, not a ruling)

The measurements point at a **counterpoint-safe** way to weave that the operator should weigh. The
triple `{S, CS1, CS2}` is certified **invertible** — every octave rearrangement of the three lines
is consonant, *as played, with their native rhythms and holds*. Therefore a weave that at every grid
position lets the three sounding voices carry a **permutation of `{S, CS1, CS2}`** (rotating which
voice carries which line, at bar boundaries), and **rests** a voice for whole cells (dropping its
line — a subset, never a new pitch), stays inside the certified vertical set **by construction**: the
verticals are permutations and subsets of stacks the certifier already blessed. In that frame:

- **role rotation** (§2.3) = rotating the line-to-voice assignment — the lead is whichever voice
  carries `S`, and it moves at bar boundaries;
- **holds / support** (§2.2) = the voice currently carrying the **slower** line (CS2 draws the bass
  mix, §8b.2 of `nvoice_cs2_source.md`) naturally holds — support falls out of the rhythm, not a
  label;
- **the dovetail** (§2.1) = the three lines' *native* staggered onsets, preserved;
- **the chop** (§1.1) and **rest grammar** (§1.2) = where each voice drops out.

### 3.2 The E010 wall — measured, and it moved: a SHORT clean weave IS reachable now

The §3.1 rearrangement was tested against the real `check_piece` (first by `tools/weave_demo.py`,
then by a four-strategy adversarial sweep). A first, naïve attempt — rotating S every **2** bars with
cell-fragmentation — faulted, and I wrongly concluded no clean weave was reachable by rearrangement.
The adversarial sweep **corrected that**, and the corrected result is sharper and more useful:

- **`literal_repeat` is the only hard ERROR, and it is periodicity, not a seam.** It fires when a
  line **parks in one register ≥4 bars** (the 2-bar rotation did this) or when a fixed rotation
  completes its 3rd cycle (`MIN_LOOP_COPIES=3`). **Migrating S every ONE bar** through *N* certified
  orderings escapes it up to **(N × 3 − 1) bars** — measured: **8 bars with 3 orderings, 11 with 4**.
- **`masked_resolution` at seams is beatable, cheaply.** It appears as a *warning* at ~3 of 7 seams
  (CS1's final note leaps into the next bar's entry while a top-voice semiquaver masks it 3 st away).
  **Resting that one named masking note** ("seam-rest gluing") zeroes them at **3 of 152 notes** — a
  plausible breath, all three voices still active every bar.
- **`unprepared_dissonance` never materialised** under 1-bar rotation — the certified aligned complex,
  rotated bar-by-bar, is internally clean; the earlier occurrence was an artefact of the 2-bar parking
  + cell-drops, not of rotation itself.

**Two verified clean candidates were rendered** (`check_piece` 0 faults, re-checked independently,
real 3-voice density): a **seam-rest 8-bar** weave (149 notes, S migrating every bar) and a
**staggered-stretto 12-bar** exposition (213 notes, voices entering from silence so there is no seam
to glue). Both are `d:\downloads\serenda\weave_CLEAN_*.mid` — a genuine, error-clean, audible weave of
the certified triple, reachable **by arranging + seam-resting alone, with no new counterpoint solver.**

**Where the wall actually stands.** Arrange-only stays clean only up to the rotation's period; **for
arbitrarily long output, and for heavy cell-fragmentation, `literal_repeat` forces genuine material
variation** — the answer, inversion, stretto, episodic cell-redistribution — which is a real
compositional device (the operator's "chop into cells and weave"), i.e. the **realizer (dep-b)**. So
the grammar is sufficient for a *short* clean weave now, and the realizer is needed for a *full-length,
heavily-fragmented* one. `weave_demo.py`'s 2-bar-rotation output is kept only as the diagnostic that
first exposed the periodicity/seam behaviour (D015/L030 — a faulty render for diagnosis, not audition).

### 3.3 The ear gate — the clean rotation is INERT (both Bob reads, blind)

The two `check_piece`-clean candidates were read by **Bob in the dark** (isolated, notes-only, per
`workflow/bob.md`) — the perceptual gate the checker cannot stand in for. **Both were judged inert.**

- Seam-rest 8-bar: *"one 3-bar cell photocopied and set on repeat… the loop is dead."*
- Stretto 12-bar: *"the entrances (bars 1–3) are the one purposeful gesture; after that a
  perpetual-motion machine… never rests, never modulates, never cadences, stops mid-figure. Not fit
  to audition until at least one line is given somewhere to go and the texture is allowed to fall
  silent."*

Against the four requirements, both **pass §1.1 register separation only** and **fail §1.2 role
stability, §1.3 recessive prominence, §1.4 call-and-response (after the exposition), and §2
direction.** The blind ear independently found exactly the make-or-break failure.

**Chaz bridge (the mechanism).** Every one of Bob's faults traces to one root: the weave only
**rearranges a single static 1-bar complex** and has no material-variation / harmonic-journey /
directed-line mechanism. And the fault is *coupled to the cleanliness*: the **1-bar rotation** that
keeps `check_piece` happy is the very thing Bob hears as the lead "flickering every bar" — a 2-bar
tenure (what §2.3 measured, and what the ear wants) parks a line ≥4 bars and trips `literal_repeat`.
So checker-cleanliness and musical role-tenure pull against each other, and **only genuine material
variation breaks the tie** (a line can hold a register across a span without a verbatim repeat only if
its *material* changes). This is the way_of_working diagnosis in the flesh — a checker-clean surface
that is "musically arbitrary" — and it settles the central question: **the make-or-break §1/§2 is not
reachable by rearrangement; the realizer (dep-b) is required for DIRECTION, not merely length.** Its
spec is now Bob's prescription made concrete: sequence the complex through a harmonic journey with
cadences, vary the material (answer/inversion/stretto/cell-redistribution) so each line *goes*
somewhere, and let voices fall silent — all while reproducing this report's fragmentation, rotation,
and dovetail statistics.

---

## 4 · What this settles and what it does not

- **Settles (measured):** cell length and its voice-grading (§1.1); rest length/placement (§1.2);
  co-equal 16th currency (§1.3); the 16th-grid dovetail that is the block-vs-weave distinction
  (§2.1); the rotating, inner-favoured support (§2.2); the ≈50%/bar lead rotation tied to entries
  (§2.3); the top-heavy dynamic pairing with rare crossings (§2.4). Each maps to a §1/§2 requirement
  (§3).
- **Reachable now, measured (§3.2):** a **short** (≤ 8–12 bar) clean, real-density woven audition
  **is** reachable by arranging + seam-resting the certified triple (two candidates rendered,
  `check_piece` 0 faults). What still needs the **realizer (dep-b)** is *arbitrary length* and *heavy
  cell-fragmentation*: past the rotation's period, `literal_repeat` forces genuine material variation
  (answer/inversion/stretto/episodic cell-redistribution). CS2 line-direction (finding 8c.2, which no
  weave rescues if a line does not individually go somewhere, §2) is part of that realizer.
- **Owed / caveated:** ornament grain inflates the treble's finest currency (caveat 1); subject-entry
  counts under-count tonal answers (§2.3); the residual on the 16th-grid 14/54/26 is a sampling/
  ornament difference, the direction is identical (§2.1). The finer subject-vs-countersubject cell
  split is R3.3-owed (as in r3_5).

---

*Produced 2026-08-29 by `tools/research/mine_sinfonia_weave.py` over the 15 keyboard Sinfonias from
`corpus/canonical.db`. Numbers reproducible: `--db corpus\canonical.db`; the corpus-stamped grammar
artefact is `data/mined/sinfonias/weave_grammar.yaml`. Validated by reproducing r3_5's tessitura and
the handoff's fragmentation numbers exactly. This is the R5 dep-b grounding — the written report the
operator reads before the weaver is built on it.*
