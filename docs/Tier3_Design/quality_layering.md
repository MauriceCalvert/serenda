# Chord-quality layering — the draw is locally-complete, the planner owns dependencies

**Status: Phase A IMPLEMENTED (2026-08-14); its ear gate CLOSED as overtaken (operator ruling
2026-09-15: every prelude and invention heard since carries it). Phase B queued as its own session
(`workflow/todo.md`); C not started.** The draw is now
restricted to the locally-complete palette (`quality_draw.draw_quality` +
`theory.locally_complete.locally_complete_qualities`); prelude seed 1000's bar-2 tonic went
from `[0,3,7]` (C minor, the reported fault) to `[0,4,7]` (C major), and `chord_not_stated`
did not regress (18→17 on that seed — the residual is the #0291/#0294 surface gap, not the
plan). See §5.1 for the one thing the design under-specified: the **LC×Q3 dead-end** and its
ruling. Extends S18 (chord quality, #0290) in
`planner_authority.md`. Ruled by the operator 2026-08-14 across the trace in §A:
**(1) secondary dominants belong to the planner, not the draw; (2) the `major 3` and `minor 7`
table anomalies are mislabels, confirmed.** This document is the architecture and the build
order. Every claim carries the file or the measurement it is falsifiable against; the analysis
was measured against `master 3340900b` and the prelude slice of `corpus/canonical.db`.

It does not restate S18. `planner_authority.md` S18 owns the two-draw mechanism
(`draw_piece_profile` / `draw_quality`); this adds the part it is missing — **which qualities
the draw is even allowed to choose, and where the rest come from.**

---

## 1 · The fault

`prelude_C_1000` (seed 1000), a prelude in **C major**, plays a bare **C-minor tonic on the
downbeat of bar 2** — C3 + E♭4, no E♮, no G — one bar after a clean Cmaj7. The trace names it:

```
b2  F.subject  soprano-led  C:C T           # local key C major, tonic function
2.1 [error] chord_not_stated -- the I slot in C plans pitch classes [0, 3, 7]
```

`[0,3,7]` = C–E♭–G = a **minor triad on the tonic degree of a major key.** The key never
changed (`KEY  C@1 G@37 C@39`); the minor is a *chord-quality* event inside C major, not a
modulation. It is unprepared, on a structural beat, and Bach never writes it (§A.5: **zero**
adjacent same-root tonic mode-flips in the whole prelude slice).

---

## 2 · Root cause

Three facts, each measured in Appendix A.

**2.1 — the draw is conditioned on the key's mode but not constrained by it.**
`harmonic_planner_resolve.resolve_protos` (named `_resolve` when this was written) fixes the key and degree first; then, per diatonic slot,
`draw_quality` (`src/planner/quality_draw.py`) picks the chord's third/seventh from the mined
row `rows.major."1"`. That row carries **5.19% `minor` mass** (§A.2). Nothing removes it: the
only vetoes are `UNEMITTABLE_QUALITIES` (`dim7`), the dominant-only `DOMINANT_VETOED_QUALITIES`,
and Q3 (no immediate repeat). **Tonic function has no veto.** The draw walks to the correct
shelf (major, degree 1) and finds a mode-contradicting chord sitting on it.

**2.2 — the mined mass is contamination, not grammar.** `tools/research/mine_chord_quality.py` reads
`tHarmony.quality`/`local_key`/`root_pc` **verbatim** — it never classifies, so it is only as
good as the corpus. The 64 slice chords behind that 5.19% are all `function=tonic`, all
internally contradictory (minor triad on a *major* key's tonic), and they arise upstream in the
interpret pass because two independent passes disagree: the chord-quality identifier
(`interpret_chords.best_quality`, which is blind to key) reads a genuine C–E♭–G sonority, while
the key-area pass plants a *major* local key over a momentarily-minor / transient sequential
stretch. `interpret_chords.function` then rubber-stamps `tonic` on root-coincidence alone (it
requires the leading tone to say `dominant`, but requires nothing to say `tonic`). See §A.3.

**2.3 — the piece profile amplifies it.** Q1a (`draw_piece_profile`) blends per-movement
profiles that *also* carry the misfiled minor mass, so seed 1000 drew a minor-heavy colour
(`minor` 0.252 vs marginal 0.143, tilt ×1.76). Q1b's tilt lifts the tonic's minor probability
from **5.19% → 11.75%** for this piece (§A.4). The mechanism is faithful and deterministic; it
propagates and amplifies an upstream mislabel.

---

## 3 · The principle

The draw runs **downstream** of the planner and is **neighbour-blind** — it stamps one quality
on one slot with no view of, and no reach to, the slots around it. Therefore the draw can only
legally choose qualities that impose **no dependency on a neighbour**:

- a **backward** dependency — modal mixture (minor-i in major) needs *preparation* before it;
  the draw cannot reach back in time to plant it. It runs after the planner has finished.
- a **forward** dependency — a secondary dominant needs its *resolution* after it; the draw
  cannot commit the following slot either.

So the cut is:

> **The draw may choose only *locally-complete* qualities — the diatonic triad and its
> diatonic seventh. Every dependency-creating chord (secondary dominant, prepared mixture) is
> the planner's, decided up front, where the neighbours can be arranged.**

This is not a new architecture — it is finishing an existing one. `DOMINANT_VETOED_QUALITIES`
already guards *one* degree (the dominant must keep its leading tone). The rule above is its
missing sibling for the other six. And the planner **already** routes applied dominants through
the non-drawing `secondary_target` / force-dominant branches of `_resolve_chord`; only the
diatonic draw's palette was left unconstrained. The causal direction is also the correct one:
structure motivates colour — you do not pick a minor chord and then retrofit a preparation to
excuse a dice roll.

---

## 4 · The locally-complete palette

**A note-stream LENGTH gate sits above the LC palette (operator ruling 2026-08-24).** A separate
veto, orthogonal to S18: `draw_quality` takes the chord's SPAN and, when it is at or under
`common.constants_harmonic_grammar.MIN_SEVENTH_SPAN` (¾ whole note, a dotted half), removes every
seventh-bearing quality (`chord_spelling.SEVENTH_QUALITIES`) from the draw, so a chord too brief
to sound a fourth distinct tone falls back to its triad. The threshold is a dotted half so a SINGLE
per-bar chord draws a triad regardless of metre: a 2/4 bar (½) always did, but a 3/4 or 6/8 bar (¾)
slipped past the earlier ½ threshold and drew a seventh the sparse per-bar figuration could not
sound — `chord_not_stated` on every 3/4 prelude, until the threshold rose (operator ruling
2026-08-24). Only a DWELLING chord (>¾) may draw the seventh. The gate is on the chord's length in
the NOTE STREAM, never a bar count — the same notes rebarred draw identically. A
triad is always locally complete, so a triad always survives; Q3's `_drawable_palette` mirror is
length-aware so the triad repeat this can force is exempt (not a draw collision). See finding 0328
(the sequences dwell to earn their sevenths back).

**Derived, never authored.** LC(mode, degree) is the diatonic triad and diatonic seventh built
from the mode's scale forms, intersected with the emittable vocabulary
(`theory.chord_spelling.QUALITIES` minus `UNEMITTABLE_QUALITIES`). Major has one scale form;
**minor is the union of natural + harmonic + melodic**, because minor genuinely uses all three
(the raised 6/7). The implementer computes this exactly as the §A.6 verification did — stack
thirds within each scale, classify the pc-set against `QUALITY_TEMPLATES`, take the union — and
asserts it reproduces this table:

| mode | deg | LC set | note |
|---|---|---|---|
| major | 1 | major, major7 | |
| major | 2 | minor, minor7 | |
| major | 3 | minor, minor7 | |
| major | 4 | major, major7 | |
| major | 5 | **major, dom7** | dom7 is diatonic **only here** |
| major | 6 | minor, minor7 | |
| major | 7 | diminished, halfdim7 | |
| minor | 1 | minor, minor7 | harmonic i7 = minmaj7 → out of vocab, dropped |
| minor | 2 | diminished, halfdim7, minor, minor7 | +Dorian ii (raised 6) |
| minor | 3 | major, major7 | harmonic III+ = augmented → out of vocab, dropped |
| minor | 4 | minor, minor7, major | +melodic IV (raised 6) |
| minor | 5 | minor, minor7, **major, dom7** | v (natural) AND V (harmonic) |
| minor | 6 | major, major7, diminished | +melodic vi° (raised 6) |
| minor | 7 | major, dom7, diminished, dim7 | VII (subtonic) AND vii° (LT) |

Two consequences the implementer must not treat as bugs:
- **Vocabulary gaps:** the 8-quality set cannot spell the harmonic-minor **i7 (minmaj7)** or
  **III+ (augmented / augmaj7)**. They are rare and Bach mostly uses the natural forms; they are
  legitimately dropped from LC.
- **`dom7` is locally-complete only on major-5, minor-5, minor-7.** Everywhere else a `dom7` is
  a secondary dominant → planner (§5.2), so restricting to LC removes it from the draw
  automatically. There is no separate "exclude secondary dominants" edit; it is the same edit.

---

## 5 · The three changes

### 5.1 · Draw restricted to LC — *the bug fix (low effort, start here)*

**Site:** `src/planner/quality_draw.py::draw_quality`. **Edit:** before the live/renormalise
step, subtract the complement of LC(mode, degree) from the live set — i.e. extend the existing
`vetoed` construction with `set(table.qualities) - lc_set(mode=mode, degree=degree)`. The one
draw then samples from LC ∩ (row > 0) ∩ (not Q3-previous). Add `lc_set` next to the table
(a small derived helper per §4; it needs `mode`, `degree`, and `QUALITIES`).

**Why it is the whole fix for bar 2:** major-1's LC is `{major, major7}`; `minor` is gone. The
tonic can only be a C-major triad or Cmaj7. It is also **lossless for correctness** — every
quality it removes is one the draw was never entitled to decide (mixture or secondary dominant).

**Fixtures it must reject** (falsifiable, per L-gate): a draw on (major, degree 1) must **never**
return `minor`/`minor7`/`diminished`/`halfdim7`, over the full seed sweep; a draw on (major,
degree 5) **may** return `dom7`; a draw on (minor, degree 5) **may** return both `major` and
`minor`. Ship the LC table itself as a fixture the derivation must reproduce.

**Dead-end guard:** `draw_quality` already asserts non-empty live mass. Verify LC ∩ row is
non-empty for all 14 slots against the current table before landing (it is, per §A.6 — LC mass
is 51–92% everywhere), and confirm the draw is only ever called with **diatonic degrees 1–7**
(`_drawn_chord` passes `proto.root_degree`, an int 1–7; the chromatic-degree rows in the table
are never drawn). Compose must not throw.

**The LC×Q3 dead-end (found in implementation; ruled 2026-08-14).** The guard above was
necessary but not sufficient: LC ∩ row non-empty does not survive Q3. On a two-member
palette — IV or I is `{major, major7}` — Q3 forbids `previous` (back) *and* `forbid` (the next
authored slot, forward). The shape `…maj7 → IV → V(major)` consumes both members, and the draw
dead-ended on **~23 of 30** prelude seeds. Q3 is a *hard* plan-checker
(`quality_invariants.validate_quality_invariants`), so relaxing it only in the draw would move
the throw, not remove it. **Ruling: LC and Q2 are hard (correctness); Q3 is the soft
no-repeat preference and YIELDS when the locally-complete palette leaves no non-repeating
quality.** The surviving repeat is *LC-forced* — the exact mirror of the applied-dominant
pair Q3 already exempts — so it is legitimate (`IV(major)→V(major)` is ubiquitous Bach), not a
violation. Two edits carry it: the draw drops the Q3 vetoes when they would empty the row (a
hard/soft split, never a default), and `quality_invariants._is_lc_forced` exempts a repeat
whose slot palette was cornered by its neighbours (a slot with any third option is never
cornered, so no genuine draw collision is excused).

**Q3 governs the draw, so a pair NEITHER slot drew is exempt (2026-09-29).** The applied-dominant
exemption reads the numeral's slash; two forced dominants across a key seam carry none -- V of A
minor then V of D (`praeludium` A/38, G/54 refused on it) -- yet both keep the B2 major triad
and neither was drawn. The resolver's own predicates now say which slots draw
(`quality_draw.draws_quality`, which `resolve_protos` reads; `quality_drawn_slots.drawn_slots` over
the grid), and `check_no_repeated_quality(drawn=...)` exempts a pair only when neither slot is in it;
a pair where either slot drew is still refused (`chord_quality_test`).

**Expected consequence — flagged, not a regression:** the palette becomes **more diatonic**
until §5.2 lands, because the off-V `dom7` secondary dominants (5–26%/degree, §A.6) leave the
draw. This is the ruling, not a loss. Gate on Bob→Chaz + operator ear; re-audition the approved
pieces (bwv1054, the approved preludes) — this shifts every seed's quality sequence, so the
change is **not** local to bar 2.

### 5.2 · Planner owns the dependency chords — *restores the colour, prepared*

The applied-dominant colour §5.1 removed from the draw comes back here, now planned and
resolved. The machinery exists: `_resolve_chord`'s `secondary_target` branch already builds
`dominant_triad_pcs` and never draws. **Edit:** in the proto/degree layer that feeds `resolve_protos`,
when the ground-degree motion approaches a diatonic target that Bach commonly tonicises
(default: the move *into* IV, V, vi, ii), optionally mark the preceding slot as a
`secondary_target` of that degree, so it is realised as its applied dominant with the resolution
already committed. The **trigger policy is the one genuinely open parameter** — start with
"tonicise the target of a root move by descending fifth, at a rate drawn from the mined off-V
`dom7` shares (§A.6)"; it is **ear-gated** and must be tuned against the operator, not to a
number. Prepared modal mixture uses the **already-wired, still-unused** `lowered_natural_pcs`
channel on `HarmonicSlot` (`src/common/domain_harmony.py:41`, *"the channel modal mixture
arrives through"*) — a planner-level, structurally-placed decision, never a draw output.
(Corrected 2026-12-07: that channel was removed by finding #0360 (operator ruling 2026-09-14). A slot's
only alteration channel is now `raised_natural_pcs` (`src/common/domain_harmony.py`); a flat reading is an
engraving decision taken downstream. Prepared mixture in Phase B needs its own channel design.)

### 5.3 · Interpret pass stops minting the bad labels — *cleans the source*

So the mined table and the per-movement profiles come out clean (removing the §2.3
amplification at its root). Two edits in `src/corpus/tools/canonical/interpret_chords.py`,
then a corpus rebuild + re-mine.

- **`function()` mode-guard:** a chord whose quality contradicts the local key's mode is not a
  `tonic`. Today `tonic` is asserted on degree ∈ {1,3,6} with no mode or cadence check
  (`interpret_chords.py:81–102`); a minor triad on a major key's tonic must not be labelled
  `tonic` (→ `other`, or the segmentation corrected). This kills the `major 1`/bar-2 family and
  is the mirror of the leading-tone requirement already on `dominant`.
- **Withholding on sparse sonorities:** the `minor 7` anomalies are transient/sparse sonorities
  labelled at high confidence where the design says withhold (§A.3.2). Tighten the withholding
  margin so a sparse profile on a short beat-window does not mint a confident subtonic chord.
- **`major 3` needs no new rule:** it is the rootless upper structure of the tonic's `dom7`
  (V7/IV), misrooted onto the third as a diminished triad (§A.3.1, proven by construction). Once
  the withholding/root-completeness gate above holds, these resolve to the applied dominant they
  are — i.e. they join §5.2's territory, not the draw's.

**Cost:** requires rebuilding `corpus/canonical.db`
(`tools\corpus\build_canonical.cmd`, main checkout only, `canonical_certify` gate) and
re-mining `chord_quality.yaml` (`python tools/research/mine_chord_quality.py --slice preludes`). Heavy;
do it last.

---

## 6 · Build order and gates

| phase | change | effort | gate |
|---|---|---|---|
| **A** | §5.1 draw → LC (+ LC×Q3 yield) | low | ✅ LC-rejection fixtures green · ✅ `chord_not_stated` 18→17 seed 1000 (non-regression) · ✅ no dead-ends over 30-seed sweep · Bob→Chaz + operator ear: closed as overtaken (operator ruling 2026-09-15) |
| **B** | §5.2 planner owns secondary dominants (+ prepared mixture channel) | medium | applied-dominant colour returns · Bob→Chaz · operator ear on the tonicisation rate |
| **C** | §5.3 interpret-pass label fix + rebuild + re-mine | high | rebuilt `major."1"` row has ~0 `minor` mass · certify green · re-mine promoted |

A stands alone and fixes the reported fault. B restores what A made diatonic. C removes the
contamination at source so A's table and B's rates are measured on clean data. **Do not** merge
A's ear-gated texture change without the re-audition (memory: *don't merge ear-gated texture
changes*).

---

## 7 · Ruled / rejected — do not re-propose

- **"Veto minor-i at the draw" as the whole fix — rejected.** A context-free veto cannot tell
  prepared mixture from a bare flip and would delete the rare legitimate case. Superseded by the
  LC principle: the draw was never entitled to *any* dependency chord, so there is nothing to
  discriminate — mixture is the planner's (§3, §5.2).
- **"Fold mode into the key state to catch it with a key-transition grammar" — rejected.** The
  fault is not a modulation; the key correctly stayed C major and the minor was injected
  *beneath* the key layer by the draw. Enriching the key state changes the layer that behaved
  correctly and never touches the draw (operator, 2026-08-14).
- **"Drop key transitions below X% of corpus" — rejected.** A frequency cut deletes the
  rare-but-real events; preparation, not frequency, is the discriminator. And the transition
  counts would be mined from the same over-segmented beat-window key labels (§A.3).
- **"Feedback pass: draw proposes colour, planner retrofits preparation" — rejected.** Inverts
  the causality. Structure motivates colour, not the reverse.

---

## Appendix A · The measurements (this session, `master 3340900b`, prelude slice)

**A.1 — the fault.** `prelude_C_1000.trace`: bar 2 = `I` slot in C major planned `[0,3,7]`
(C minor), `function=tonic`; `chord_not_stated` fired (G never sounds).

**A.2 — the contaminated row.** `data/mined/_corpus/chord_quality.yaml`, `rows.major."1"`:
`major 0.4485 · dom7 0.2636 · major7 0.2084 · minor 0.0519 · minor7 0.0187 · diminished 0.0073
· halfdim7 0.0016`. Legitimate (I, Imaj7, V7/IV) = 0.92; contamination (minor/minor7/dim/halfdim
on the tonic) = 0.08. In the slice, **64 of 1233 (5.19%)** major-key tonic chords are labelled
`minor`, **all** `function=tonic`; 46/64 span ≤ one beat; 37/64 at confidence ≥ 0.95.

**A.3 — the mislabel mechanism.**
- A concrete case (mv 1022 @ onset 42.0) sounds literally **{C, E♭, G}, no E♮** — the
  quality identifier is *correct*; the key-area pass calling it "C major" is not. The
  neighbourhood flips `F→C→G→Dm` beat by beat: over-segmented sequential key areas.
- **A.3.1 `major 3` (36% "other", diminished-heavy) is rootless V7/IV, by construction.**
  A diminished triad on `R` is the 3rd–5th–7th of a `dom7` rooted a major third below `R`; on
  degree 3 that root is the tonic. Examples: C major "E diminished" = {E,G,B♭} = C7−C; E major
  "G♯ dim" = {G♯,B,D} = E7−E. Real chord = secondary dominant → planner.
- **A.3.2 `minor 7` (32% "other") — sparse over-labels, NOT rootless misroots.** Called root is
  absent only 6% of the time (= slice baseline), so these are real-but-sparse sonorities on the
  subtonic, confidently labelled where the identifier should withhold (median conf 0.80). Fix =
  withholding margin, not root-calling.

**A.4 — the amplification.** Seed 1000's piece profile: `minor` 0.252 (marginal 0.143, tilt
×1.76), `major` 0.077 (tilt ×0.44). Tilted tonic distribution:
`dom7 0.310 · major7 0.281 · major 0.255 · minor 0.118 · …` — **P(minor tonic) = 11.75%**, more
than double the corpus 5.19%.

**A.5 — the lossless invariant.** Adjacent same-root, same-key tonic **mode-flips** in the
prelude slice: **0**. Bach never writes I→i bar-adjacent; enforcing "no such flip" cannot
suppress anything he wrote.

**A.6 — LC coverage per degree** (LC% = locally-complete mass; SD% = off-V `dom7` = secondary
dominant → planner; OTHER% = mixture/mislabel):

```
        LC%   SD%   OTHER%              LC%   SD%   OTHER%
major 1 65.7  26.4   8.0        minor 1 71.4  14.0  14.6
major 2 62.2  22.3  15.6        minor 2 53.0  18.1  28.9  (Dorian ii7, real → extend LC)
major 3 51.5  12.7  35.8*       minor 3 72.4  19.1   8.5
major 4 77.4   4.9  17.7        minor 4 58.0  26.3  15.7  (melodic IV, real → extend LC)
major 5 78.1   0.0  21.9        minor 5 92.4   0.0   7.6
major 6 70.8  12.9  16.4        minor 6 89.3   2.1   8.6
major 7 79.8   3.6  16.6        minor 7 67.6   0.0  32.4*
```
`*` = the two mislabel anomalies (A.3). After §5.2 (SD→planner) and §5.3 (labels cleaned),
OTHER decomposes entirely into planner-owned chords (secondary dominants, Picardy) plus
vanishing contamination — leaving the draw's whole legitimate remit as LC.
