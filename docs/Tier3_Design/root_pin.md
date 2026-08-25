# Root-statement by construction — the per-slot RootPin

**Status:** design (paper-first), 2026-08-25. Folds findings #0314, #0329, #0331 into one root
fix. Ear-gated (a texture change); build staged, checker-throw last.

## The invariant, and why it is a fact not a preference

Every planned harmonic slot must **sound its root pitch-class** (and any dim/aug quality-naming
tone) within its own time window. Corpus-warranted, directly, over the canonical DB:

> 504 strict-2-voice movements / 23,470 `tHarmony` windows: Bach omits the **root 0.00%**, the
> chordal **third 17.6%** (11% in fast passages), and the root is present in **100%** of
> third-absent windows.
> — `workflow/completed/20260823-084749547701_overnight-0314-...`

So the root is *never* absent in Bach's two-voice writing. `chord_not_stated` is therefore not an
over-strict checker; it catches a real defect. The canonical route is to make the defect
**unreachable by construction** and demote the checker to a **throwing hygiene assert** — once the
planner guarantees the root, a fired check can only mean a planner bug, and must be loud.

## The current seam — why the root goes missing today

The plan commits to `slot.root_pc` — a pitch **class** — but never to *a pitch at an onset*
(`harmonic_planner_resolve.py:244`). The realizer is then free to state it or not, and declines in
four traceable places:

1. **Upper-led figures open on the third, deliberately** — root+root would be a bare octave, so
   the figure "leaves the root to the voice below" (`spun_cell.py:78-92`). That second voice does
   not reliably sound it.
2. **The one real pin — `opens_on_root` (#0329) — is advisory.** `_bar_opens_on_root`
   (`spun_gesture.py:53-72`) **drops** it when the register seats the root at an unplayable leap,
   falling back to the third-opening. *This back-off is the "maybe it's acceptable this time"
   reflex, encoded.*
3. **The register trajectory optimizes octave for continuity only.** `_seated_root`
   (`figure_register_trajectory.py:165-199`) ranks octave seats by `|m−home|, |m−prev|`; "admits a
   playable root-opening" is not a term, so it seats the root where the pin cannot be honored — the
   #0331 collision.
4. **Sequences replay a fixed cell over moving harmony** — `transposition_interval == 0`
   (`render_certified_arpeggio.py:143-171`), the #0314 seam.

## The model — `RootPin`

A first-class planned object, one per slot:

```
RootPin(voice: int, onset: Fraction, pitch: int)   # pitch is concert MIDI; pitch % 12 == slot.root_pc
```

The **planner emits it and proves it placeable**; the **realizer honors it unconditionally**; the
**checker asserts it held**. Responsibility moves *into* the planner — the realizer loses the
freedom to decline, and an unplaceable pin is a planner feasibility bug caught **before a note
exists**, not a checker fault after.

### Voice policy (corpus + bare-octave law)

The root is stated by the **lower voice of the slot**, at the slot's **first onset** — the anchor
Bach restarts each chord on. A bass root never forms a bare octave against the upper voice's chord
tone, so this is always consonant-safe. Two refinements:

- **Sub-bar slots** (episode half-bars; `plan_episode_progression` gives a degree per half-bar):
  the figure holds one register across the bar, so the **companion/second voice** carries each
  sub-bar root. This keeps `figure_register_trajectory` per-bar (unchanged) and matches Bach's
  moving bass under a running upper figure.
- **Upper-led figure spans** where the *figure* should sound the root (a lead on the root): use the
  #0329 **6th-below shadow** (`spun_parallel.opens_on_root`) so the figure opens on the root
  parallel-clean, not a bare octave. This is a per-span texture commitment the planner makes, not a
  per-bar realizer gamble.

### Who honors the pin — the second voice, across families (corrected 2026-08-25)

The first cut of this doc framed Stage 2 as a register-trajectory filter. Reading the realizer
corrected it: the register trajectory already **root-anchors the figure's octave** per bar
(`figure_register_trajectory._seated_root`); the leak is not the octave but **which voice sounds
the root pitch class**. Per family:

- **Bass-led figure** — the figure *is* the low voice and opens on the root
  (`spun_cell.figure_opening_offset`, bass offset 0). Already states the root. ✓
- **Upper-led figure** — opens on the **third**, deliberately (bare-octave avoidance), leaving the
  root to the low **second voice**. That voice is where the root goes missing:
  - **Held support** (`spun_support._ranked_support_positions:168`) has a root term, but it is the
    **5th tiebreak, below the imperfect-consonance preference** — so it sits on a 3rd/6th and the
    root is unstated. Key fact: a support **on the root** against a figure **on the third** is a
    3rd/10th — *itself an imperfect consonance* — so honoring the pin here does **not** fight the
    support's consonance aesthetic; it re-ranks within it.
  - **Dialogue peer** (`spun_peer._ranked_peer_positions`, `states_want`) — #0329 promoted the root
    term for this family already; the pin formalizes it as the single obligation.
  - **Parallel 6th** (`spun_parallel`, `opens_on_root=True`) — the figure opens on the root and the
    6th-below shadow states it; already correct **except** the playability back-off (below).

**The pin honoring rule:** when the figure does not itself state the slot root this bar, the low
second voice takes the **pinned root as a hard top term** (above imperfect-consonance / seat /
line); the root is guaranteed present in the candidate set by the seat, and is consonant against
the figure's third. Where the root is genuinely unreachable in compass, the plan changes (Stage 3
feasibility), never a silent third.

### The parallel-family playability back-off

`_bar_opens_on_root` (`spun_gesture.py:53-72`) drops the parallel figure's root-opening when it
would exceed the physical leap from the prior close. This is the one place a *register* choice
defeats the pin. It is folded into the Stage-3 feasibility ladder: the register solve prefers an
octave where the root-opening is playable, and only where none exists does the plan reassign the
root to the other voice — never a silent back-off.

### Feasibility ladder (terminating)

When no seat admits the pin, the planner **changes the plan** — it never emits-and-fails. In order:

1. **Reassign** the root to the other voice (the companion states it).
2. **Merge / slow the slot** (harmonic rhythm ↓) so a re-anchored figure states the root with room.
3. **Reject the cell at the draw** — the seat gate already exists (`cell_seats_spans`).

Termination is provable: at one chord per *N* bars the figure trivially re-anchors on the root, so
some harmonic rhythm always seats the pin. "Impossible by construction" = the plan is *proven*
statable, not attempted.

### Sequences (#0314)

`transposition_interval` is set to the **slot root motion** (never 0 over moving harmony), and
`_all_slots_diatonic` checks the **whole chord** for every rep, not only modulating ones. Each rep
then re-anchors on its own root by construction.

## Robustness — the asserts

- **`RootPin` construction:** `assert pin.pitch % 12 == slot.root_pc`; `assert slot.start <=
  pin.onset < slot.end`; `assert 0 <= pin.voice < scoring.voice_count`.
- **Planner (`plan_figure_register` / pin assignment):** `assert` every slot carries a pin whose
  seat is admissible, *or* the feasibility ladder resolved it — never a silent third-opening (L021:
  state the compass decision, do not paper over it).
- **Feasibility ladder:** `assert` it terminates — a slot at the harmonic-rhythm floor always
  seats a root; a fall-through is a bug, not a fallback.
- **Realizer post-condition:** after honoring a pin, `assert` the pinned pitch sounds at its onset
  in its voice — the realizer proves it did what the plan required.

Every assert names the slot, its root, and the pin, so a failure points at the fix (make the
message make the fix obvious).

## The checker becomes a throwing hygiene gate

`check_chord_stated` keeps its detection logic and its **monophony exemption**, but on an absent
root (or dim/aug quality tone) it **raises** instead of appending a `chord_not_stated` fault — the
message naming the slot, its root, and the voice that should have carried the pin. It can now only
fire on a planner bug. The report path for *other* harmony faults (parallels, crossing,
unrooted_arrival) is unchanged.

## Build staging — checker-throw is the capstone

Flipping the checker first would crash every existing piece, so it lands **last**, after the plan
guarantees the pin:

1. **`RootPin` object + per-slot planner commitment** (voice policy, asserts). Checker still soft.
   **✓ landed** — `common/domain_harmony.py`, `planner/root_pin.py`, `tests/root_pin_test.py` (7
   pass); additive, byte-identical.
2. **The second voice honors the pin, family by family** (support → peer → parallel/suspension):
   the low voice takes the pinned root as a hard top term when the figure does not state it. Each
   family lands with a prediction + one compose + the error-delta; first sound-changing stage,
   ear-gated.
3. **Feasibility ladder** (reassign voice → slow slot → reject cell at draw); folds in the
   `_bar_opens_on_root` playability case.
4. **Sequence transposition fix** (#0314).
5. **Flip the checker to throw.** By this point a `chord_not_stated` is structurally unreachable;
   the throw guards against regression.

## Stage 3 — the statability gate (planner-side; unifies with #0328)

**Measured residual after Stage 2** (seeds 1–24, 6 seeds fault): the root is now stated; what
remains is the chord's **other essential tones**. The checker's essential set is `chord_pcs`
minus the perfect fifth and one third — so:

| chord | essential tones | count |
|---|---|---|
| triad | root | 1 |
| 7th chord | root, seventh | 2 |
| diminished / augmented triad | root, dim/aug fifth | 2 |
| diminished 7th, altered | root, dim/aug fifth, seventh | 3 |

Stage 2 guarantees the **root** (the low-voice pin). A triad's essential set is *just* the root, so
**every triad is statable by construction**. A quality-bearing chord adds 1–2 more essential tones,
and a thin two-voice texture can only state them if a voice actually sounds each — consonantly, no
parallel, no unison. Neither voice is a reliable chord-arpeggiator here: the figure spins a fixed
melodic **cell** (not re-snapped to chord tones — `spun_cell.py:116`), so it does not dependably
sound the seventh/dim-fifth; the low voice is spent on the root anchor.

### Corpus refutation — "more time" is not the lever (measured 2026-08-25)

The intuition was "give a complex chord more space (time)". The corpus refutes it. Median harmonic
**span by complexity**, 504 strict-2-voice movements / `tHarmony`:

| essential tones | example qualities | n | median span | mean span |
|---|---|---|---|---|
| 1 (triad) | major, minor | 8 673 | **0.250** | 0.333 |
| 2 (7th / dim) | dom7, maj7, min7, diminished | 13 441 | **0.250** | 0.339 |
| 3 (dim7 / altered) | halfdim7, dim7 | 1 356 | **0.250** | 0.309 |

Bach gives a dominant seventh the **same quarter-note** as a triad (ratio 1.00 at every complexity).
He does not buy statement with time. So the space is not the *span* — it is the **onsets within
it**: a quarter-note chord under a sixteenth figure has four onsets, ample to sound root-third-
fifth-seventh. The space is already there; the figure just isn't spending it on the chord.

### The design — turn the figure upside down (the #0291 core)

Today the fixed melodic **pitches** are the skeleton and the harmony travels underneath, so the
figure "discards the planned chord" (archived #0291) — `spun_cell.py:116` states outright that the
cell is *not re-snapped to chord tones*. **Invert the primacy:** the **chord tones are the
skeleton**, and the cell's *(rhythm, contour-signs)* pattern travels over them. A cell's "up / down
/ repeat" no longer means a fixed diatonic interval — it means **step to the next / previous chord
tone, or repeat**. Same shape, same rhythm, same recognizable figure; the pitches are always the
current chord's. Over C⁷ a rising three-note cell sounds C–E–G; the same cell over the next chord
sounds *its* tones.

**This ALIGNS with #0330, it does not fight it.** #0330 already mines a cell's identity as
*(rhythm, contour signs)* — up/down/repeat — **not** as fixed intervals (`extract_cell_vocab.py`).
So the identity model is already chord-tone-shaped; only the *realizer* spins fixed intervals. This
change makes the realizer spin what the mine already means.

**The statement obligation, met by construction.** The chord's essential set is *root + any quality
tone* (third and fifth are the figure's free notes — see the essential-tone logic above). So the
arpeggiation fills its chord-tone slots in a fixed **priority order**:

> `root  →  quality tone(s)  →  third  →  fifth`

- **root, quality tone(s)** — essential (the checker's requirement); filled first, so a 2-onset
  figure over C⁷ takes **root, seventh** and stops.
- **third** — omissible, but preferred over the fifth: it carries the chord's *major/minor colour*,
  so sounding it makes the quality *audible* rather than merely implied. Bach bears this out — he
  omits the third only 17.6%, the redundant fifth far more freely.
- **fifth** — last: a perfect fifth is redundant over the root (it names no quality, the ear
  supplies it), so it is the emptiest tone and the figure spends an onset on it only when it has one
  to spare.

So over C⁷ a 4-onset figure sounds **C, B♭, E, G** in that priority — root, seventh, then the
colour-bearing third *before* the empty fifth. With the bass already pinned to the root (Stage 2),
**every essential tone sounds within the span the chord already has** — `chord_not_stated` becomes
unreachable, at no cost in time, voices, or the figure's rhythmic identity (so #0330's variety is
untouched).

**The decoration model — what keeps it a figure, not a bare arpeggio.** Two onset tiers, assigned by
the metre's own beat hierarchy:

- **Structural onsets** (metrically strong) carry the **chord-tone spine** — successive structural
  onsets step through the chord's tones in the priority order above, following the cell's contour
  (up = next chord tone up, down = previous, repeat = hold). The essentials always land here, on
  accented onsets, so they are clearly *heard*, never buried.
- **Decorative onsets** (metrically weak, between the structural ones) carry **non-chord tones**: a
  **passing tone** stepwise between two flanking chord tones a skip apart (C→[D]→E), or a
  **neighbour tone** stepping away-and-back from one (C→[D]→C). Direction comes from the cell's
  contour sign at that onset. These are unaccented dissonances — idiomatic and checker-legal (the
  metric-consonance rule only polices strong beats).

**This is exactly where the cell's character survives — and it answers the open question.** The
mined contour's *ratio of steps to skips* maps directly onto **decoration density**: a stepwise cell
realises as heavily-decorated scalar figuration (many passing tones between few chord skips), a
disjunct cell as sparse arpeggiation (chord skips with little decoration). So a figure's identity —
whether it *runs* or *leaps* — is preserved as its decoration profile, not lost. The distinctive
*size* of a mined leap is the one thing that becomes chord-relative (a "skip up" is a third over a
triad, a wider interval over a spread chord); whether that reads as the same figure is the ear-gate
below.

`#0291`, `#0314`, `#0329` all dissolve together: a figure built *from* the chord cannot discard it,
a sequence rep re-arpeggiates each new chord by construction, and the root/quality are stated
without the low-voice wrestling of Stage 2's `want` term.

**Where it lives.** A redesign of the figure's pitch-mapping in `spun_cell.spin_bar_figure` /
`rotation_anchors`: from diatonic-interval spinning to chord-tone-relative spinning over an
essential-first slot ordering. The harmonic grid it reads is already per-slot; the cell it reads is
already *(rhythm, contour)*. No new voice, no plan simplification, no coupling of quality-draw to the
realizer.

**Robustness / asserts.** After spinning, `assert` each slot's essential set ⊆ the figure's sounded
pcs ∪ the bass root — the arpeggiation's own postcondition, caught at the realizer before the
checker. The checker-throw (Stage 5) then guards a property the construction already guarantees.

### The open design question (the real one)

A cell's *distinctive leap* — a mined sixth, say — becomes a **chord skip whose size varies with the
chord** (a "step through the chord" is a third over a triad, a different interval over a seventh).
So the mined contour's *character* can drift as the harmony changes. Bach's answer is that the leaps
*are* the chord skips and read as idiomatic; ours must preserve enough of the mined contour to stay
recognizable. **That is the design's live gate, and it is ear-gated** — does a chord-tone-relative
figure still sound like a distinctive figure, or like generic arpeggiation? Resolve it on paper
against the mined contours, then by ear.

### ~~Rejected: the simplify-gate~~ (superseded by the corpus refutation)

The first Stage-3 draft admitted a quality-bearing chord only where the two voices could state it,
else dropped to a triad — trading harmonic colour for guaranteed statement. **Rejected:** the corpus
shows Bach keeps the colour (62% of prelude chords are 7ths/dims) *and* states it in the same span,
by arpeggiating the chord. Simplifying is a retreat from a problem the upside-down figure dissolves.
Kept here as the fallback only if the contour-character question above proves unresolvable.

## Verify plan (gate order per CLAUDE.md)

1. Predict per-seed: for seeds 1–10, state each slot's pin voice and whether the ladder fired.
2. Compose 1–10; **E010 must be zero** `chord_not_stated` — and after Stage 5 it is *impossible*
   to be non-zero without a raised assert.
3. Bob: does root-per-slot read as *grounded*, or *pedantic* (a chord-tone bass overstated)? → Chaz.
4. Ear-gate: the texture change (per-slot root anchoring) is the operator's call.

## What this retires

One root fix closes **#0314** (sequence transposition), **#0329** (advisory → hard pin), and
**#0331** (register solves through the pin instead of fighting it) — and **unblocks #0330's
rhythm-variety work**, which was only ever deferred because sparser cells re-exposed exactly this
seam. Rhythm variety is safe once every slot states its root by construction.

## Honest ceiling

The pin guarantees the root **sounds**; it does not guarantee the root is *metrically prominent*.
A slot whose only root onset is a weak passing note satisfies the invariant but may read thin — a
separate, perceptual (Bob/ear) question, not a correctness one. Do not oversell the pin as
controlling salience.
