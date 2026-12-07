# Root-statement by construction — the per-slot RootPin

> **SUPERSEDED IN PART — operator ruling 2026-08-26, "perfection is not reachable."**
> `chord_not_stated` and `unrooted_arrival` are **demoted from error to warning**
> (`PIECE_WARNING_KINDS`); they no longer gate an audition. The construction stages below that
> already landed (the prelude path, root-pinned clean) stand and remain the right design. But the
> campaign's terminal step — **Stage 5, "flip the checker to throw"** — is **abandoned**: the
> remaining plan-gaps on the invention/episode and dance/periodic paths were diminishing-returns
> whack-a-mole, and the operator's call is to let the warning inform-and-steer rather than chase
> every path to zero. Read the "flip to throw" / "E010 must be zero" passages below as history, not
> as pending work. The corpus fact (the root is never absent in Bach) is unchanged and still
> warrants the warning.

**Status:** design (paper-first), 2026-08-25. Folds findings #0314, #0329, #0331 into one root
fix. Ear-gated (a texture change); build staged, checker-throw last. (Status 2026-12-07: Stages 1-2
landed and the pin is wired as a per-span `RootPinRule` (#0381); Stage 3's first slice (the weave and
the relief statability gate) landed; Stage 5 is abandoned per the banner above.)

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

(Corrected 2026-12-07: this section records the seam as it stood on 2026-08-25. `_bar_opens_on_root`
and its playability back-off were deleted 2026-08-31 with the per-instrument leap ceiling (`c87fa7b3f`),
and since the N-voice parts core's M1 the parallel family's root-opening is planned through the span
frame's `opens_on_root` (`realizer.spun_window.span_frame`); the line numbers below are those of 2026-08-25.)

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
3. **The register trajectory optimizes octave for continuity only.** `seated_root`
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
tone, so this is always consonant-safe. *(As built since the parts core's K6: the pinned voice is the
formation's FOUNDATION, `Formation.foundation()`, in the spun spans and the imitative episodes alike --
never a register rank (`nvoice_parts.md` S38). The loader keeps the foundation the last part, so at every
shipped formation it is the voice this section calls the lower one.)* Two refinements:

- **Sub-bar slots** (episode half-bars; `plan_episode_progression` gives a degree per half-bar):
  the figure holds one register across the bar, so the **companion/second voice** carries each
  sub-bar root. This keeps `figure_register_trajectory` per-bar (unchanged) and matches Bach's
  moving bass under a running upper figure.
- **Upper-led figure spans** where the *figure* should sound the root (a lead on the root): use the
  #0329 **6th-below shadow** (`spun_parallel.opens_on_root`) so the figure opens on the root
  parallel-clean, not a bare octave. This is a per-span texture commitment the planner makes, not a
  per-bar realizer gamble. *(Since the N-voice parts core's M1 the opening is planned at plan time by fill 1
  of the line plan: the span frame's `opens_on_root` (`realizer.spun_window.span_frame`), set for the parallel
  family, opens the figure on the root through `spun_cell.figure_opening_offset`: `figure_memory.md` S3.5.)*

### Who honors the pin — the second voice, across families (corrected 2026-08-25)

The first cut of this doc framed Stage 2 as a register-trajectory filter. Reading the realizer
corrected it: the register trajectory already **root-anchors the figure's octave** per bar
(`figure_register_trajectory.seated_root`); the leak is not the octave but **which voice sounds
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
  - **Dialogue peer** (`spun_peer._ranked_peer_positions`, now `realizer/spun_peer_rank.py`; `states_want`) — #0329 promoted the root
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
root to the other voice — never a silent back-off. (Superseded: the back-off was deleted 2026-08-31;
see the note under *The current seam*.)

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
   pass); additive, byte-identical. *(Its every-slot planner, `plan_root_pins`, never gained a
   production caller and was DELETED at the parts core's K6 (address or delete, 2026-09-28;
   `nvoice_parts.md` S10.6 item 65); the `RootPin` type stays.)*
2. **The second voice honors the pin, family by family** (support → peer → parallel/suspension):
   the low voice takes the pinned root as a hard top term when the figure does not state it. Each
   family lands with a prediction + one compose + the error-delta; first sound-changing stage,
   ear-gated. **✓ landed** (commit 26352484) — seeds 1-24 residual is quality tones only.
   **✓ WIRED 2026-09-21 (#0381, operator ruling).** It had landed as the EFFECT WITHOUT THE
   OBJECT: four inline `state_root` spellings in the executor plus a dead fifth in the planner,
   one decision with five homes (L017). The planner now stamps a per-span `RootPinRule` -- the
   per-family onset rule as DATA -- which rides the `FigurationSpec` (A009 forbids the executor
   importing the planner), and `realizer.spun_request.window_root_pin` resolves it into the
   window's `RootPin`; the four families read that pin and derive nothing. Note-identical BY
   CONSTRUCTION and proven so: 20 pieces across prelude / praeludium / prelude_arch (all
   five spun families exercised) and invention / sinfonia / duetto as controls, every `.note`
   and `.mid` byte-identical. `plan_root_pins` (the EVERY-SLOT policy) was deliberately left
   unwired: it pins onsets the families do not, so it moves notes, and that stays a separate
   decision (the function itself was deleted at the parts core's K6, stage 1 above).
3. **Feasibility ladder** (reassign voice → slow slot → reject cell at draw); folds in the
   `_bar_opens_on_root` playability case. **First slice landed 2026-08-26**: the quality-tone
   weave (`spun_weave`) + the relief statability gate (`relief_schedule`, the ladder acting on
   the rhythm plan) — see *The staged build* below. Seeds 1-24: `chord_not_stated` 7 → 0, no
   other fault kind moved. The full ladder (voice reassignment, slot slowing, cell rejection)
   remains.
4. **Sequence transposition fix** (#0314).
5. **Flip the checker to throw.** By this point a `chord_not_stated` is structurally unreachable;
   the throw guards against regression. NOT yet flippable: the weave declines where its guards
   leave no candidate, `anchor_bar`-keyed spans read their source bar's relief (no longer: `anchor_bar`
   was deleted with its only writer, the derivation prelude's chain, at the parts core's K3, and
   `spun_bar` keys the relief on the bar itself), and sub-bar slots
   still anchor per bar (the honest ceiling in *The staged build*). The **episode / invention**
   path is the last live `chord_not_stated` class (its sub-bar slots leak the root where the chord-
   stating arpeggio falls through to the grid-blind figure solve) — designed in the companion
   `episode_root_statement.md`; the throw flips for all genres only once that lands. [That design was RETIRED 2026-08-26 ("perfection is not
   reachable"; `chord_not_stated` stays a warning) and the fall-through stands as the 2026-08-20 hybrid (`counterpoint_solver_legal_set.md` S19).] **Finding
   0332's `want` bias is retired here** (operator ruling 2026-08-26: the weave supersedes it —
   remove the peer/suspension/support `want` term as superseded).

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
melodic **cell** (not re-snapped to chord tones — `spun_cell.py:128`), so it does not dependably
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

### The staged build (2026-08-26) — the decoration tier first, the inversion later

Two surgical attempts at the full inversion inside `spin_bar_figure` both failed and were reverted
(essential-first snap-steal; priority-greedy spine — the 2026-08-25 handoff records both). The shared
root: they rewrote the figure's **strong beats and openings**, which are load-bearing contracts — the
opening tone is the second voice's bare-octave/arrival premise (Stage 2), and a re-pitched strong
beat re-frames every consonance the second voice ranks against. The full inversion also cannot land
without the ear (the contour-character question above), so it stays the horizon, not this stage.

What lands now is the design's own **decoration tier**, alone — the subset that touches nothing the
two failures touched:

- **The weave** (`realizer/spun_weave.py`, applied in `spun_bar.bar_fig_notes` on the elaborate
  path): after the cell is spun (rotation or rosalia), each **quality tone the bar's slot owes**
  (`quality_tone_pcs` — a seventh, a dim/aug fifth) that the figure did not sound **takes one WEAK
  onset**: the eligible note (weak attack, never the bar's first note, inside the slot's window)
  nearest an octave-realization of the owed tone is moved onto it. Minimal displacement (≤ a fourth),
  a stutter guard against equal neighbours, spelled-compass bounds, and the bar's register envelope
  may widen only on the figure's free side (away from the second voice) or by ≤ 2 semitones toward
  it. Ranked: displacement, then a step-tie to a neighbour (the passing/neighbour idiom), then
  envelope discipline, then the later onset (the seventh leans toward the chord change).
- **Why weak onsets are correct, not a compromise**: the dissonant quality tones idiomatically sit
  unaccented (the model above says exactly this), R015 polices strong beats only, and the strong
  beats stay literal per the 2026-07-13 ruling (no flattening the subject). One moved note per owed
  tone per bar is the decoration model's own density, not a snap.
- **Why this is co-designed, not a figure-only edit**: the weave runs **before the second voice
  seats** — `render_spun_span` computes the second voice from the woven `fig_notes`, so every
  consonance/clearance/parallel choice is made against the figure that actually sounds. The
  openings, the rotation anchors, and every strong beat are untouched, so the Stage-2 contracts
  (root pin, third-opening, arrivals) hold by construction.

**The relief collision, and its corpus answer.** One residual class sits outside the weave's reach:
a **relief bar** (`bar_rhythm_cell`, ×2 augmentation) can truncate to a single onset, and a
one-onset bar cannot state a seventh however the pitches fall. Measured (2026-08-26, measurements
§10.4): Bach **does breathe on quality-bearing harmony** (42.9% of relief-bar windows are
seventh-bearing — a hard "no relief on sevenths" veto is REFUTED), but his breathed bars never
starve the chord: quality-bearing relief bars keep a **median 6 busiest-stream onsets, and only 1 of
86 has fewer than 3**. So the rule is not *where* to breathe but *what a breath may cost*:
`draw_relief_bars` now **drops a drawn relief bar whose slot owes quality tones the augmented cell
leaves no eligible weak onsets to state** (`planner/relief_schedule.py`). The rng stream is drawn
exactly as before and filtered after, so every other bar's schedule is byte-identical. This is the
feasibility ladder acting on the rhythm plan: the planner changes the plan, the realizer never
emits-and-fails.

**Honest ceiling of this stage.** The weave declines (bar unchanged) when no candidate passes its
guards; a span keyed on `anchor_bar` reads its SOURCE bar's relief, which the filter does not map
(`anchor_bar` is gone since the parts core's K3, so this case with it);
and sub-bar slots still anchor the figure per bar (§4 subtlety 2). So `chord_not_stated` is driven
to zero on the measured seeds but is not yet **provably** unreachable — the Stage-5 checker-throw
stays deferred until the feasibility ladder covers those cases.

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

## The episode bass's home chord — `ROOT_PIN_WINDOW_TONIC` (operator ruling 2026-09-28)

The salience question above came back as a named fault. Duetto Am/2468 moved into E minor at bar
10 and the operator heard *"a major key ... too happy"* from bar 12: across bars 10–16 the bass
stood on the local tonic on no strong beat and put degree 3 (the relative major's root) under every
tonic chord, so i sounded as III. Measured against Bach's two-part inventions (read from
`canonical.db`): in 11 of 11 minor areas of four or more bars the lower voice reaches the tonic on
a strong beat within 4 bars of the arrival (median 1.5), and degree 3 takes at most 2 of the first
8 strong beats; on strong-beat tonic triads the lower voice holds the root 47% of the time.

**Not the arrival downbeat.** The literal rule — the new key's root in the bass on the arrival's
first downbeat — was put and refused on the corpus: Bach does it on 12% of minor arrivals, and the
2026-08-22 revision (`piece_checker_harmony.py`, 2/26) already reversed exactly that. At an arrival
that is an ENTRY the bass is frozen counterpoint anyway.

**The rule, as ruled.** In an imitative EPISODE, every chord that is its local key's tonic
(function T on the key's own root — not III, not an applied V/iv on the tonic root) and starts on
a metrical strong beat (`theory.metre.is_strong_beat_onset`: 4/4 beats 1 and 3) stands on its
ROOT in the register bass, at the octave nearest the bass's line.

**Where it lives.** The planner stamps `RootPinRule(voice=bass, windows=ROOT_PIN_WINDOW_TONIC)` on
every episode (`planner.root_pin.stamp_episode_root_pins`, from `formal_planner`; the bass is the
formation's FOUNDATION since the parts core's K6, `nvoice_parts.md` S38); the executor's
one resolve (`realizer.spun_request.window_root_pin`, L017) answers it per slot; the
chord-outlining carrier (`counterpoint.arpeggiate`, via `episode.render_root_pin`) opens a pinned
slot on its root (`arpeggio_anchor.slot_shift`), which OUTRANKS the #0414 joint anchor — the
continuity the anchor bought by inversion is bought by the member voicing's octave instead. A
SUPPORTING bass already opens every slot on its root, so it needs nothing.

**The pin binds only the slot's OPENING** (operator ruling 2026-10-02). A carrier line that meets
a pinned slot after its start -- a one-beat rep entering on beat 2, C/1000 bar 20 -- owes nothing
there: the slot's root was owed where the slot began, and the entering rep's joint takes the #0414
anchor like any unpinned one. `episode.render_root_pin.carrier_root_owed` is asked with the onset
where the line meets the slot, and answers False off the slot's start. A joint INSIDE its slot
(pinned or not) is still on its previous rep's chord, so the anchor's nearest member there is the
close itself; the anchor skips it (`arpeggio_anchor.anchor_shift(inside=True)`), so the freed rep
moves to another member instead of re-striking -- the stammer Bob named at every such joint (blind
paired reads 2026-10-02: AFTER preferred at C/1000, D/37 and Am/1003, BEFORE refused at each).

**What it cannot reach.** Entry bars (the bass is the pair's frozen line), certified-exchange reps
(frozen subject/countersubject), the transform and knot re-derivation paths, and whether the
episode's harmony walk puts a tonic chord on a strong beat at all.
