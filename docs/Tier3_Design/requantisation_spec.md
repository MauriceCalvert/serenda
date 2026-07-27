# Requantisation Spec — recovering dotted notes and tuplets from the corpus

**Status:** design approved by operator 2026-07-27, not started.
**Revised 2026-07-27** (§5.1, §5.2, new §5.2b, §5.3, §5.4, §5.6, §6, §7, §8, §10, §11): the
packaging fix is reversed — the project now makes **zero `sys.path` changes** and keeps
`bach_clean` import-clean. Everything else stands.
**Scope:** analysis fidelity only. **No music changes.** See §1.
**Prepared from:** a measurement session on `bach.db` / `all.db` plus a 7-agent verification
sweep of the repo. Every number below was measured, not assumed; every file:line was verified.

---

## 1. Purpose and scope

The corpus DBs were written by an upstream quantiser (`BarokV4/source/utility/quantise.py`)
whose duration vocabulary is **binary only**. It destroys every dotted note and cannot represent
any tuplet. The true values survive in `rawOffset` / `rawDuration`, which serenda currently uses
only as a sort key.

This project makes the **analysis** side read the truth. It does **not** touch composition:
`VALID_DURATIONS` keeps its 1/16 floor and gains no tuplets, so no composed music changes as a
result of any of this work. That constraint is what makes it safe to land.

A follow-on project (**out of scope here**) would give the composer a rhythmic-gait axis and
tuplet representation. Do not conflate the two.

### Deliverable
`bach_clean.db` whose `Offset` / `Duration` reproduce the source notation exactly for every
quantisable piece, with unquantisable pieces flagged and left untransformed.

---

## 2. What is broken (measured)

### 2.1 The upstream quantiser
`BarokV4/source/utility/quantise.py`:
- `SIMPLE_DURATIONS` = `1, 1/2, 1/4, 1/8, 1/16, 1/32, 1/64` — powers of two only.
- `ALL_DURATIONS = SIMPLE_DURATIONS` (line 13). Nothing else exists.
- `quantise_duration` clamps to `[1/64, 1]` then takes nearest by `min(..., key=abs diff)`.
- `MAX_DURATION = 1.0` clamp: everything longer collapses to a whole note.

Its predecessor `BarokV4/source/utility/quantiseV1.py` **had the full vocabulary** —
`STANDARD_DURATIONS` with dotted values down to `3/64`, plus
`TRIPLET_DURATIONS = (2/3, 1/3, 1/6, 1/12, 1/24)`. It was abandoned and reduced to binary,
leaving the comment `# Careful of rounding from fractions` at `quantise.py:12`.

### 2.2 Measured damage on `bach.db` (3,833,224 notes)
Distinct stored `Duration` values are **exactly** the binary ladder — no dotted value ever
appears in the corpus:
`0.015625, 0.03125, 0.0625, 0.125, 0.25, 0.5, 1.0`

| true value (from `rawDuration`) | rows | % corpus | snapped to |
|---|---|---|---|
| dotted quarter (0.375) | 35,990 | 0.94% | 0.5 (19,352) / 0.25 (16,638) |
| dotted eighth (0.1875) | 47,744 | 1.25% | 0.25 (24,065) / 0.125 (23,679) |
| dotted half (0.75) | 15,475 | 0.40% | 1.0 (8,160) / 0.5 (7,315) |
| double-dotted eighth (0.09375) | 44,623 | 1.16% | 0.125 (34,223) / 0.0625 (10,400) |
| 1.5 | 2,299 | 0.06% | 1.0 (all — the MAX clamp) |

**217,713 notes (5.68% of the corpus) are dotted, and 100% of them are distorted.**
The split is roughly 50/50 longer/shorter, not systematically long — real `rawDuration`
values scatter a few % either side of the exact midpoint.

### 2.3 Tuplets
Onset subdivision classes on `all.db` (strip factors of 2 from the best-rational denominator):

| class | share |
|---|---|
| binary | 91.75% |
| **triple** | **5.83%** |
| 15 (3×5) | 1.31% |
| 5 (quintuplet) | 0.49% |
| junk (denominators 359, 481, 719, 721) | 0.08% |

`VALID_DURATIONS` contains no tuplet value at all. The binary onset lattice bottoms at 1/64,
and 1/24 is not a multiple of 1/64, so triplet onsets cannot land on it and are displaced.

### 2.4 The 1/16 composition floor excludes whole genres
Confirmed by inter-onset interval (immune to articulation), not just note length:

- 1,522 / 1,883 bach pieces (81%) contain sub-1/16 notes
- 585 pieces (31%) are ≥10% sub-1/16; 197 (10%) are ≥30%
- bwv944 Fantasia **99.7%**, bwv923 Prelude **89.5%**, bwv860 Prelude (WTC I No. 15) **82.1%**,
  bwv897 Prelude **79.4%**, Goldberg Var. 26 **76.8%**, English Suite 3 Allemande **76.6%**

Median `Duration`/IOI = **1.000** across a 200-piece sample (only 6/200 detached), so these are
genuine 32nd surfaces, not written 16ths played staccato. bwv944, bwv923 and bwv897 run at a
true 1/32 IOI. **These are not ornaments** — the standing "fantasia stays on 1/16; ornaments →
humanisation" ruling rests on a premise the corpus contradicts. Recorded here as a fact for the
gait-axis project; **not actioned by this spec**.

### 2.5 1/64 is genuine — keep it
63,098 notes (1.65%). 57,242 (91%) have a `rawDuration` genuinely ≈1/64; only 5,856 were clamped
up from below 1/128. Spread across 899 pieces. Removing 1/64 from the vocabulary would destroy
57k real demisemiquavers. **Keep 1/64.**

---

## 3. Timing provenance — the corpus is heterogeneous

`E:\Music\midi` is the entire contents of classicalarchives.com: crowd-sourced, so some files
were sequenced from score and others played in. Exactness is a **per-contributor** property.

`all.db` (39.9M notes, 12,879 pieces, 2,952 composers), seeded random sample of 80k notes:
**96.3% exact**. Baroque is the *dirtier* half — **94.0%** vs 97.2% non-baroque.

Per-composer spread: Ravel 67.2%, **Scarlatti 70.3%**, Byrd 71.0%, **Corelli 90.0%** …
Pachelbel / Wagner / Sousa / Stravinsky / Smetana 100%.

### 3.1 Full corpus-DB scan (complete, not sampled — supersedes an earlier bad estimate)
Exactness test: a note is exact if `|rawOffset*3840 − round(rawOffset*3840)| < 1e-6`
(3840 = 2⁸·3·5 — binary to 1/256 plus triplets and quintuplets).

| db | pieces | notes | note-exact | pieces ≥99% |
|---|---|---|---|---|
| bach | 1,883 | 3,833,224 | 97.72% | 95.59% |
| **bach_clean** | 882 | 1,040,073 | **99.88%** | **98.98%** |
| corelli | 21 | 69,886 | 95.16% | 85.71% |
| handel | 508 | 1,325,307 | 98.46% | 90.16% |
| pachelbel | 64 | 100,684 | 98.95% | 85.94% |
| purcell | 76 | 127,451 | 98.43% | 94.74% |
| **rameau** | 27 | 43,380 | **99.90%** | 96.30% |
| **scarlatti** | 561 | 628,542 | **58.11%** | **10.87%** |
| telemann | 102 | 195,591 | 97.21% | 96.08% |
| vivaldi | 210 | 597,622 | 97.16% | 91.91% |

Note `bach_clean.db` is already **99.88%** — the existing cleaning pipeline has largely selected
for well-encoded sources, so the requantise operates on nearly-clean input.

### 3.2 Distribution shape
Per-piece exactness is **sharply bimodal** where it matters: bach puts 97.6% of pieces in the two
extreme bins (≥99.9% or <70%), handel 96%. Scarlatti genuinely smears (44.7% middle-ground) but
is so lopsidedly dirty (470/561 below 70%) that no fine threshold is needed.

### 3.3 Provenance predicts voice tangling — in bach
Within `bach.db`, controlling for composer, timing exactness strongly predicts whether tracks are
usable as voices (r = −0.350):

| bach pieces | n | median same-track overlap |
|---|---|---|
| clean (≥99.9% exact) | 1,781 | **0.5%** |
| dirty (<70% exact) | 53 | **38.5%** |

Clean Bach tracks are effectively monophonic — each track *is* a voice. **One flag catches both
defects.**

### 3.4 Scarlatti: hypothesis REFUTED — do not act on it
r = −0.077 (no relationship). Scarlatti's *clean-timed* pieces have 32.7% median overlap,
essentially identical to its dirty ones at 35.9% (vs clean Bach's 0.5%). **Scarlatti's voice
problem is not a timing artifact and cleaning the timing will not unlock it.** The existing
parking stands for the reason originally given (free hand-based keyboard texture, no fixed voice
count to recover). Do not re-open Scarlatti on the strength of this project.

### 3.5 The two-stage grid, measured on `bach_clean.db` *(Step 2 result, 2026-07-27)*
The §3.1 figures are single-grid (3840) and **understate how clean the corpus is**, because a
legitimately nested-triplet piece fails that grid without being damaged. Escalating coarse →
fine (D2) separates the two populations cleanly. Both `rawOffset` **and** `rawDuration` are
tested — requantise writes both columns, so both must be recognisable:

| grid | pieces 100% exact | of 882 |
|---|---|---|
| coarse `3840` = 2⁸·3·5 | 869 | 98.5% |
| **+ fine `23040`** = 2⁹·3²·5 | **876** | **99.3%** |
| neither → `timing_unreliable` | **6** | **0.7%** |

*(Revised after §3.6: the flag now tests **onsets only**. The first cut also tested
`rawDuration` against the grid, which was measuring nothing — a gate time sits on the grid
whenever the sequencer's tick does, since 1/192 and 1/480 both divide 3840. Dropping that
half moved coarse-exact 851 → 869 and flagged pieces 8 → 6. The two pieces released were
never damaged; they had been condemned by their gate times.)*

**The fine grid rescues 23 pieces, and they are almost all WTC Book II** (BWV 870–885) — a
single contiguous contributor block, exactly the per-contributor pattern of §3. Their values
need one further factor of 2 and of 3, i.e. nested triplet subdivision, not repair.

The flagged pieces, worst first: BWV1032 Vivace (10.6% of notes fit), BWV0137 Chorale (35.9%),
piece 1649 (un-nameable, 80.8%), BWV0137 Chorus (88.4%), BWV0564 Toccata (90.6%), BWV0531
Prelude (92.3%). *(BWV0562 Fantasia and BWV0568 Prelude appeared here in the first cut and
were released by the onsets-only revision above.)*

**There is no threshold to tune.** The worst *kept* piece is 100.0% and the best *flagged*
piece is 99.5% — the predicate is literally "every note fits, or the piece is flagged", which
is D3's whole-piece rule with no arbitrary constant in it.

**The visible cost of D3** is BWV0568 Prelude: 12 notes out of 2,565 put an otherwise intact
piece entirely out of scope. That is the operator-decided trade (no mixed state);
`timing_exactness` is stored for every piece so the call can be revisited without a re-scan.

Scan cost: 1.3 s over 1,040,073 notes.

---

## 3.6 `rawDuration` is a GATE TIME, not a notated duration *(measured 2026-07-27)*

**Halt lifted 2026-07-27.** This section invalidated the duration half of the project's
original premise; the design that replaces it is D7/D8/D9 below, ruled by the operator.
`rawOffset` is unaffected and remains authoritative.

Building Step 4 and running it on a copy of `bach_clean.db` turned the stored `Duration`
vocabulary from 7 values into **965**, whose second most common value is `11/192` (164,165
notes, 15.8% of the corpus). That is not a note value. The pattern is unmistakable:

| stored `rawDuration` | notes | true value | shortfall |
|---|---|---|---|
| `11/192` | 164,165 | **1/16** | 1/192 |
| `23/192` | 122,361 | **1/8** | 1/192 |
| `47/192` | 33,358 | **1/4** | 1/192 |
| `29/480` | 33,692 | 1/16 | 1/480 |
| `59/480` | 26,712 | 1/8 | 1/480 |
| `73/1920` | 9,931 | 1/24 | 7/1920 |

Every one is a clean value minus a **fixed per-file tick** — a sequencer's note-off gap.
Corroborated independently by inter-onset ratio over 48,179 pairs in 60 pieces:
`rawDuration / IOI` is ≥0.999 for 51.9% of pairs and in **[0.90, 0.999) for 43.2%**, with p25
= 0.9583. Notes are systematically released early.

**§2.4 reached the opposite conclusion by measuring the wrong column.** Its "median
`Duration`/IOI = 1.000, only 6/200 detached" was computed on the *quantised* `Duration`,
where the upstream quantiser had already rounded the gate back up to the notated value. On
the raw column the detachment is pervasive. §2.4's *onset*-based findings are unaffected.

### What survives and what does not
- **`rawOffset` is still authoritative.** Onsets are onsets; §2.3, §3.1 and §3.5 stand, and
  the 217,713 displaced onsets of §2.2 are still recoverable exactly as designed.
- **`rawDuration` cannot be read as a rational and written to `Duration`.** Doing so
  replaces a clean 7-value vocabulary with 965 values of which the second commonest is a
  detached sixteenth. This is R1 exactly: nothing crashes, and every downstream duration
  statistic silently becomes an articulation statistic.
- **§3.5's provenance flag over-claims.** It tested `rawDuration` against the grid, which the
  gate times happen to satisfy (1/192 and 1/480 both divide 3840). Grid-alignment of a gate
  time says nothing about notatability, so the flag's duration half is measuring noise. The
  *offset* half stands, and the 8 flagged pieces remain correctly flagged.
- **Acceptance criterion 1 is unreachable as written** — recovering "0.375" from a gate time
  yields `71/192`, not `3/8`.

### Why gate-only recovery was rejected *(measured, 2026-07-27)*
The obvious repair — estimate the per-file gate constant, add it back, recognise the result —
was built and measured before being discarded. Fitting both an additive and a multiplicative
model per piece and taking the better:

- **55 of 882 pieces (6.2%)** recover every note. 161 reach ≥99%.
- Audited against the onset grid (a recovered duration may never overrun the next same-voice
  onset), **0.53% of recovered durations are provably wrong** even among the 55 that "pass".

The limit is informational, not algorithmic: a quarter followed by a quarter rest and a
*staccato* quarter in a running line produce **the same gate time**. Nothing in the MIDI
separates them. And 90.2% of successful recoveries land exactly on the inter-onset interval
— i.e. wherever the gate model works, the onsets had already determined the answer. Gate-only
recovery re-derives what onsets give for free and adds an error rate doing it.

### D7 — the onset axis and the duration axis get DIFFERENT rules *(operator ruling 2026-07-27)*
D3's whole-piece granularity is right for onsets and fatal for durations, because the two axes
have different error structures.

- **Offsets: D3 unchanged.** Exact, so 874 of 882 pieces requantise entirely and 8 are
  flagged. There is no threshold to tune (§3.5).
- **Durations: D3 with a doubt budget.** *No* piece recovers 100% of its durations — every
  one of the 882 carries at least one questionable note — so all-or-nothing yields nothing.

### D8 — duration recovery reads the SCORE, not the performance *(operator ruling 2026-07-27)*
*"We're trying to recover the score, not what was played."* The notated length of a note in a
continuous voice **is the inter-onset interval**, measured on the trusted onset axis. The gate
is not the duration; its one job is to reveal whether a rest follows.

Per piece, let `δ` = the modal `(IOI − rawDuration)` over consecutive same-voice pairs — the
file's articulation constant. Then for each note:

| branch | rule | share |
|---|---|---|
| **fill** — `IOI − gate ≤ δ` | `Duration := IOI` (from onsets; nothing guessed) | 86.5% |
| **rest** — gate clearly short | `Duration :=` nearest notatable to `gate + δ`, capped at `IOI` | 12.6% |
| **F1 final sonority** — onset = the piece's last onset | `Duration :=` nearest notatable to `rawDuration`, **no δ** | 67.2% of finals |
| **F2 voice drops out early** | rest-branch rule, capped at `piece_end − onset` | 32.8% of finals |

`Duration ≤ IOI` holds **by construction**, so the 0.53% overrun class that killed gate-only
recovery cannot occur.

**Why F1 takes no δ:** sequencers do not gate the final note — nothing follows it, so no
note-off gap is needed. Measured: for finals whose onset is the piece's last onset,
`gate / (piece_end − onset)` is **1.0000 at every percentile p05…p95**, and 96.5% fill to the
end exactly. The raw value *is* the notated value. Cross-check: every voice of the closing
sonority must resolve to the same instant, which is falsifiable rather than assumed.

**Estimator choice is measured, not assumed.** Against snapping up from the bare gate,
`nearest(gate + δ)` leaves an invalid result on 0.91% of rest-branch notes instead of 4.22%,
and an unnotatable leftover on 32.8% instead of 38.6%. Use `gate + δ`.

### D9 — the 2% doubt budget, and the residue is declared *(operator ruling 2026-07-27)*
A note is **questionable** when its recovery is a guess that does not check out: the
rest-branch leftover does not notate as a rest, the estimate exceeds its `IOI` cap, or a final
has no rule. Corpus-wide that is **4.76% of notes** — and it is spread across *every* piece
(median piece 0.82%, p25 0.46%, p75 2.78%), which is why whole-piece perfection is
unreachable.

**Ruling: a piece whose questionable share is ≤ 2% has its `Duration` column rewritten
entirely; above 2% it is left untouched on the binary ladder.** Whole-piece semantics survive
— no piece is ever part-old and part-new — while the error inside a rewritten piece is bounded.

| threshold | pieces | % of corpus notes | guesses inside | corpus doubt avoided |
|---|---|---|---|---|
| 0.5% | 249 | 34.5% | 1,115 (0.31%) | 97.7% |
| 1% | 501 | 59.8% | 2,923 (0.47%) | 94.1% |
| **2% (chosen)** | **631** | **70.9%** | **4,600 (0.62%)** | **90.7%** |
| 5% | 704 | 79.6% | 7,611 (0.92%) | 84.6% |

*(These counts predate the F1/F2 final-note rules, which remove 2–4 automatic strikes from
every piece and disproportionately help short ones. 631 is therefore a floor.)*

**Unlike the offset axis, this threshold is arbitrary** — there is no natural gap in the
curve, only a knee around 1–2%. That is the honest cost of recovering durations at all.

**And the residue is marked, not hidden.** Every questionable note inside a rewritten piece
carries a per-note flag. D3's rationale was that per-note salvage pushes mixed-state handling
onto consumers; that does not apply here, because the status quo is not clean — it is
*uniformly wrong and unmarked* (§2.2: 217,713 dotted notes, 100% distorted, nothing saying
which). A consumer ignoring the flag is no worse off than today; one reading it is far better
off.

D5 is unaffected throughout — the composition vocabulary is untouched.

### Second, minor discrepancy found in the same run
The on-disk `bach_clean.db` (built 2026-07-23) carries `bar_unreliable` values
`degenerate_meter` (51) and `meter_change` (62) — 113 pieces, the **pre-`67a01a3`** state. §5.4's
"5 residual `fallback_meter` pieces" describes the post-fix build, which this artefact predates.
Probe skip counts taken from it are therefore not representative; only a full Step 6 rebuild
gives the real figure. Not a defect, but do not benchmark against the on-disk file.

---

## 4. Decisions taken (with rationale)

### D1 — Recognition, not lattice snapping. **Do not port the old algorithm.**
The core of both old quantisers is `_build_onset_lattice` (BFS reachable-sum lattice) plus
nearest-neighbour `argmin`. That design cannot work for mixed subdivisions, for three compounding
reasons: float-keyed dedup at 1e-9 on values with no exact float representation (`1/3`) fills the
lattice with near-duplicates; adding triplets densifies it combinatorially; and once dense, every
input sits a hair from *some* grid point, so the binary-vs-triple choice becomes arbitrary and
flip-flops within a run. **Copying it in imports the failure.**

Because `rawOffset` is already an exact rational for ~96% of notes, there is no timing noise to
see through. The correct operation is to *read the rational the value already is*:

```python
f = Fraction(raw).limit_denominator(N)   # exact; no epsilon, no lattice, no BFS
d = f.denominator
while d % 2 == 0: d //= 2
# d == 1 -> binary, d == 3 -> triplet, d == 5 -> quintuplet
```

Take from `quantiseV1.py` only its **tables** (`STANDARD_DURATIONS`, `TRIPLET_DURATIONS`) as
reference data. **Do not introduce a `torch` dependency** — both old files import it.

### D2 — Two-stage bound, and fail loudly
With a generous denominator bound, a *noisy* value will always find some fraction. That would
silently convert performance garbage into confident, wrong notation — worse than failing. Try a
small denominator first, require residual ≈ 0, escalate only on clean failure, and **never accept
a fit with meaningful residual**. Marking a piece unquantisable is the correct outcome.

### D3 — Whole-piece granularity for v1 *(operator decision, 2026-07-27)*
A piece is either requantised entirely or marked unquantisable and left untransformed. No mixed
state. Rationale: bimodality (§3.2) makes the middle band small, and per-note salvage would push
mixed-state handling onto every downstream consumer.

### D4 — Flag, never delete
Grace notes and off-grid notes are **two independent populations**: ~5,856 notes have
`rawDuration` < 1/128; a separate ~0.08% have junk denominators at any length. A duration
threshold catches the first and misses the second, and risks eating legitimate fast notes in the
1/64-heavy pieces. Deletion also changes note counts (the `Notes` header), perturbs the
`(rawOffset, -midiNote, rawDuration)` ordering the `.note` serialisation depends on, and is
irreversible on a gitignored, main-checkout-only DB.

Follow the established precedent: rebar (`a17dc76`) **kept** 113 pieces and flagged
`bar_unreliable`. Flag, filter downstream, delete never.

### D5 — Two vocabularies, never merged
The corpus vocabulary (1/64, 1/32, dotted, tuplets) and the composition vocabulary
(`VALID_DURATIONS`, floor 1/16, no tuplets) are different sets with different normative force.
Merging them either lets the subject generator emit 1/64 subjects or re-floors analysis at 1/16
and loses the data being recovered.

### D6 — Never mutate in place
The DBs are gitignored and main-checkout only. The build's `copy_source` discipline
(`build.py:29`) is the model: read source, write target, never touch the source.

---

## 5. Verified implementation facts

### 5.1 Packaging boundary — `src/` is NOT importable from `bach_clean`, and this project keeps it shut
*(verified independently; adversarial check CONFIRMED, high confidence. Facts re-verified at
`a84a6f3`; the **conclusion was reversed** by operator review 2026-07-27 — see **Decision** below.
The facts stand; only what to do about them changed.)*

There is **no packaging mechanism at all**: no `pyproject.toml`, `setup.py`, `setup.cfg`,
`sitecustomize.py`, or `.pth`. `PYTHONPATH` is unset ambiently. `src/` reaches consumers by three
explicit routes only:

- `pytest.ini:7` — `pythonpath = src .` (rootdir = repo root). Covers `tests/` and
  `analysis/tests/`. **This is the only reason `analysis/ → common` works in tests.**
- Manual `PYTHONPATH` for analysis CLI runs.
- Per-script `sys.path.insert` in `tools/` and `publisher/` (e.g. `tools/compose.py:44-46`).

Only two files under `analysis/` import `src`: `analysis/device/device_probe.py:26` and
`analysis/device/figure_run.py:10`. `analysis/decoration/*` and `analysis/interpret/*` import
**no** src module — which is why `analysis/build_bach_clean.cmd:4` gets away with
`set PYTHONPATH=.`.

Empirically, from the repo root:
- `PYTHONPATH=gestures python -c "import common"` → `ModuleNotFoundError` (sys.path holds only
  cwd + `gestures`)
- `PYTHONPATH=".;src" python -c "import analysis.device.figure_run"` → OK

The gestures **test** route is equally blind: `gestures/pytest.ini:3` is `pythonpath = .`
(rootdir = `gestures/`), run via `runtests.cmd:16-17`.

**Law A009 does not police the edge.** `workflow/tools/lawcheck/check_a009.py:24` maps
`common → infra`; `_REJECTED` (`:29`) holds only executor→planner and checker→planner, and the
only edge rejected for `gestures/` is importing `analysis` (`:32-33`). A `gestures → src` import
therefore passes lawcheck **silently**. The constraint today is purely `sys.path` — which means
`sys.path` is the *entire* guard, and opening it removes the guard rather than relaxing it.

**Latent proof of the gap:** `gestures/source/utility/inferkeysignature.py:10` already imports
`common.keysignature` and is unimportable under every documented gestures invocation. It survives
only because nothing imports it. Filed as **#0196**.

**`bach_clean` is currently import-clean, and that is load-bearing.** Every module under
`gestures/tools/bach_clean/` imports only the standard library, `mido`, and `tools.bach_clean.*`
— verified exhaustively at `a84a6f3`. That self-containment is why the phase pipeline runs under
`pythonpath = .`, why `gestures/tests/bach_clean_*_test.py` need no path setup, and why §5.4's
insertion point is cheap.

#### Decision — do not open the boundary; remove the need to cross it
*(operator decision, 2026-07-27; supersedes the earlier "four path changes" plan)*

The boundary is only a problem if the corpus-side requantiser imports `src`. It need not, for
three reasons:

1. **D5 forbids merging the two vocabularies; a shared `common.constants` home merges them.**
   Re-exporting both through the facade yields
   `from common.constants import VALID_DURATIONS, <corpus vocabulary>` — adjacent lines in one
   namespace, in a file whose own header says *no value is defined here*. The normative
   separation would survive only as a naming convention, in the single place most likely to
   invite conflation. That is precisely the failure D5 names.
2. **The reach does not include `src/`.** Corpus-vocabulary consumers are
   `gestures/tools/bach_clean/requantise.py` (writer) and `analysis/io/corpus_reader.py:22`
   `_DUR_NAMES` (reader). Composition-vocabulary consumers are `src/theory` and `src/planner`.
   **Zero overlap.** Under *constants live at minimal scope by reach*, `src/common` is not the
   minimal scope covering gestures+analysis — it is a third tree neither consumer lives in.
3. **Per D1 the recogniser needs denominator bounds, not a duration list.** The core is
   `Fraction(raw).limit_denominator(N)`, strip factors of 2, classify the residual denominator.
   It never consults a table; the `quantiseV1` tables are reference data for reporting only. So
   the thing that wanted sharing is *build policy numbers*, not a vocabulary.

**Net: this project makes ZERO `sys.path` changes.** `gestures/pytest.ini`, `runtests.cmd`,
`analysis/build_bach_clean.cmd:2` and the `gestures/tools/bach_clean/build.py:7` docstring are all
untouched. See §5.2 (composition side) and §5.2b (corpus side).

### 5.2 Home for the COMPOSITION vocabulary — `src/`-internal, no path changes
`src/common/constants_duration.py`, a cohesive sibling in the existing facade family
(`constants_notation.py`, `constants_figuration.py`, `constants_humanisation.py`,
`constants_piece.py`, `constants_cadence.py`, `constants_form.py`, `constants_taxonomy.py`), with
every public name re-exported from `src/common/constants.py` so `src/` imports it as
`from common.constants import ...`. `constants.py:1-10` states the rule: *no value is defined in
the facade; edit the owning sibling*.

**Note the operator's plan said `durations.py`; the convention-matching name is
`constants_duration.py`.**

It holds **only** the composition vocabulary, and its job is to settle §5.3 (finding **#0195**) by
absorbing `src/planner/thematic_transform.py:22`. Both the declaration and every consumer live
under `src/`, which `pytest.ini:7` (`pythonpath = src .`) already covers.

**One path change, and it is a file creation:** create the module and add its import block to the
`constants.py` facade. Nothing else moves. *(The earlier draft of this section listed four
`sys.path` changes — to `build.py:7`, `analysis/build_bach_clean.cmd:2`, `gestures/pytest.ini:3`
and `analysis/build_bach_clean.cmd:4`. All four are **withdrawn** per §5.1's Decision.)*

### 5.2b Home for the CORPUS vocabulary — inside `gestures/`, no path changes
Two artefacts, split by kind:

- **`gestures/tools/bach_clean/rational.py`** — the pure recognition core of D1, signature
  `raw → Fraction | None`. Standard library only (`fractions`); **no project imports at all**, not
  even `tools.bach_clean.constants`, with the policy numbers passed in as arguments. That keeps it
  unit-testable standalone against any DB (§7 Step 4's design note) and importable from anywhere
  under any invocation.
- **`gestures/tools/bach_clean/constants.py`** — already exists and is already the right shape
  (*"Build-wide constants for the bach_clean pipeline (minimal-scope per CLAUDE.md: these carry
  normative force / are shared across phase modules)"*). It gains the requantise **policy**: the
  D2 two-stage denominator bounds, the admitted residual denominators `{1, 3, 5}`, the residual
  tolerance, and the `timing_unreliable` threshold. Single-tree reach, nothing shared outward.

`analysis/io/corpus_reader.py:22` `_DUR_NAMES` **stays exactly where it is** — this settles §8's
"needs a human call" item 1. It is a *display name table keyed by duration*, not a vocabulary, and
it shares no value semantics with the recogniser because the recogniser never asks for a name.
Extend it in place with the dotted/tuplet names the requantise makes reachable.

**Residual A007 exposure:** none today — one side holds bounds, the other holds names, and the
sets are not the same set. *If* they genuinely converge later, the shared reach is
gestures+analysis and the home is a repo-root module: the repo root is already on `sys.path` for
both build invocations (`python -m` prepends the cwd, and both `.cmd` files run from the repo
root). That is **not** free, however — `gestures/pytest.ini` has rootdir `gestures/`, so it would
need `pythonpath = . ..`. One change, not four. **Do not build it speculatively.**

### 5.3 There are already FOUR duration vocabularies, and they DISAGREE
Pre-existing (L002 / A007) debt the new module must settle, not paper over. **Filed as #0195**,
which owns the membership decision; this section is the measurement behind it:

| site | contents |
|---|---|
| `src/theory/sg_constants_tables.py:113` `VALID_DURATIONS` | `{1/2, 3/8, 1/4, 3/16, 1/8, 1/16}` — the L006 source of truth |
| `src/planner/thematic_transform.py:22` `VALID_DURATIONS_SORTED` | 10 values, **additionally admits 1/32, 3/32, 3/4, 1/1 — which L006 forbids** — and uses them to gate augmentation/diminution and to snap at `:160` |
| `gestures/tools/midi_to_note.py:22` `VALID_DURATIONS` | 10 values, marked `# lawcheck: vendored` at line 9 |
| `docs/Tier4_Specs/music_math.md:45-48` | states a fourth set and still names `andante/shared/constants.py` as canonical — **stale doc** |

`src/planner/thematic_transform.py:22` is the **one unambiguous, semantically load-bearing hoist**
in the whole codebase. Note that all four sites are inside `src/`, `gestures/tools/midi_to_note.py`
(vendored, left alone) or a doc — so settling this needs **no** packaging change (§5.1). The
disagreement is a composition-side defect that merely happens to be about durations; it is not
what makes the corpus side want a shared module.

### 5.4 Insertion point — inside Phase 6, between `midi_populate` and `rebar`
*(verified independently; adversarial check CONFIRMED, high confidence — an exhaustive grep for
`Offset|Duration|bar|beat|raw*|quantise` across `gestures/tools/bach_clean/*.py` found no
undisclosed earlier consumer)*

Add `report.update(requantise.run(conn))` to `gestures/tools/bach_clean/p6_hygiene.py` between
line 20 and line 22 — after `midi_populate.rebuild_time_signature(conn)`, before `rebar.run(conn)`,
and before the view DROP/CREATE at `:23-26`. Three hard constraints pin it there:

1. **Must FOLLOW `midi_populate`.** The grid is a subdivision of the beat, so it needs the
   authoritative per-change metre. `tTimeSignature` does not exist in usable form until
   `midi_populate.py:20-22`. Before Phase 6 the only metre available is the known-corrupt
   whole-piece `tMeta` pair — the exact defect `67a01a3` fixed. Requantising against it would snap
   BWV1080 Contrapunctus 13b's 2/2 body to a 1/4 grid.
2. **Must PRECEDE `rebar`.** `rebar` derives `bar` purely from `Offset` (`rebar.py:35, :50-53`).
   Run requantise after it and all ~1.04M `bar` values derive from superseded offsets — silently,
   because nothing recomputes `bar` afterwards. Run it before and rebar repairs `bar` for free
   with **zero change to `rebar.py`**. `p7_certify._assert_bars_scrubbed` (`p7_certify.py:47-54`)
   then becomes a genuine end-to-end guard instead of a tautology.
   **Requantise must not write `bar`** — that would duplicate rebar's segment-accumulation formula.
3. Must precede the view rebuild so views are created over final data.

Ordering inside Phase 6 is therefore a strict chain:
`midi_populate` (metre) → `provenance` (timing flag) → `requantise` (Offset/Duration) →
`rebar` (bar) → views. `provenance` (Step 2, landed) precedes requantise because requantise
consults its flag.

New module `gestures/tools/bach_clean/requantise.py`, mirroring `rebar.py`'s shape: per-piece,
reads `tTimeSignature` segments + `tNote.rawOffset/rawDuration`, writes `Offset`/`Duration`,
returns a counts dict. It is the thin DB wrapper only — the recognition itself lives in
`rational.py` (§5.2b). Add the import at `p6_hygiene.py:11` and update the `p6_hygiene.py:1-6`
docstring in the same commit.

Like every existing phase module, both new files import **only** the standard library, `mido` and
`tools.bach_clean.*`. Preserving that (§5.1) is a hard constraint on this step, not a preference.

**Alignment bonus:** `midi_meter.py:31` computes segment onsets as `tick / (ppq * 4)` — exact MIDI
tick positions, the same axis `rawOffset` lives on, *not* the quantised `Offset` axis. Today rebar
compares quantised `Offset` against raw-derived onsets and works only because they are close. A
requantise anchored on the `tTimeSignature` onsets **tightens** that agreement.

#### Deliberately left upstream on the old quantisation
- **`p5_dedup`'s `quantiseError` rank (`p5_dedup.py:81-83`) must STAY upstream.** It ranks how
  faithful each *source* encoding is — exactly what requantise repairs. Move requantise ahead of
  p5 and every survivor's error collapses toward zero, the tie-break degenerates to note count,
  and a different canonical encoding wins per BWV — i.e. **you would silently change which 882
  pieces the corpus contains.** Leaving requantise at Phase 6 keeps corpus membership byte-stable.
- `p1`/`p3` seam detection (`p1_identity.py:59-65` → `vSeams`, consumed at `p3_segment.py:42-46`)
  stays stale but is **safe**: the seam threshold is ≥ 1 whole note and a requantise perturbs
  onsets by far less, so the cut set is effectively invariant — and the split is internally
  self-consistent. Stale, not wrong.

#### Flags requantise must consult and SKIP
- **`bar_unreliable`.** The 5 residual `fallback_meter` pieces (`midi_populate.py:29-32`) have
  only a single tMeta-derived segment at onset 0. Requantise must consult the flag and **skip**
  them — snapping to a metre already declared untrustworthy would corrupt otherwise-intact data,
  and `a17dc76`'s policy for such pieces is flag-and-keep, never transform.
- **`timing_unreliable`.** The 8 pieces of §3.5 sit on no small rational grid; there is nothing
  to recognise. Skipping them is D3 (whole-piece) and D4 (flag, never delete) together.

Both are `tMeta` types, so one query gathers the skip set. Requantise therefore transforms at
most 874 of 882 pieces, and the certify round-trip gate (§9) must exempt exactly the skipped set
— not silently pass because a skipped piece was never touched.

### 5.5 Blast radius — total within the decoration stack, zero outside
Every one of the 9 Tier-1 decoration tables and all 8 Tier-2 interpret tables must be rebuilt.
There is no partial rebuild: every driver DROPs+CREATEs over the whole corpus, and `cells_build`'s
df/idf are corpus-wide aggregates.

Only three stored *values* survive unchanged (`tNoteDeco.degree/inflection/pitch_class`,
`tVoiceSpan.ambitus_lo/hi` + register, `tVertical`'s per-frame interval arithmetic) — but their
rows still move because offsets move.

`tDurHist` is the most directly invalidated table: it *is* the histogram of quantised `Duration`.

**Nothing outside `analysis/decoration` + `analysis/interpret` consumes these tables.** `src/` (the
composition engine) reads none of them.

**Natural scope boundary:** `analysis/io/corpus_reader.py`, `analysis/features/`, `analysis/form/`,
`analysis/run.py`, `analysis/device/*` and `gestures/tools/build_samples.py` are a separate read
path selecting pieces by *workset*, and **no workset names `bach_clean.db`** (bach_concerto /
bach_invention / bach_prelude / wtc_prelude → `bach.db`; rameau_clavecin → `rameau.db`;
telemann_fantaisie → `telemann.db`). Since this project writes only `bach_clean.db` and leaves
`bach.db` untouched, they are **out of scope and unaffected**. Requantising `bach.db` itself would
invalidate everything under `analysis/runs/`, `docs/Tier3_Design/*_analysis/`, and `samples/*.note`
— **do not do that in this project.**

### 5.6 Rebuild sequence
Run from the repo root of the main checkout. Substitute a real ISO date for `<DATE>`; `--run-date`
is argparse-required on the six interpret builds and is **not** accepted by `decorate.py` or
`certify_build.py`.

```bash
set PYTHONUTF8=1
set PYTHONPATH=gestures
python -m tools.bach_clean.build --source gestures/corpus/bach.db --target gestures/corpus/bach_clean.db
set PYTHONPATH=.
python -m analysis.decoration.decorate        --db gestures/corpus/bach_clean.db
python -m analysis.interpret.build            --db gestures/corpus/bach_clean.db --run-date <DATE>
python -m analysis.interpret.harmony_build    --db gestures/corpus/bach_clean.db --run-date <DATE>
python -m analysis.interpret.nct_build        --db gestures/corpus/bach_clean.db --run-date <DATE>
python -m analysis.interpret.cadence_build    --db gestures/corpus/bach_clean.db --run-date <DATE>
python -m analysis.interpret.cells_build      --db gestures/corpus/bach_clean.db --run-date <DATE>
python -m analysis.interpret.theme_build      --db gestures/corpus/bach_clean.db --run-date <DATE>
python -m analysis.interpret.piececlass_build --db gestures/corpus/bach_clean.db --run-date <DATE>
python -m analysis.interpret.certify_build    --db gestures/corpus/bach_clean.db
```

Actual DAG (the linear order is one valid topological sort):
```
decorate -> interpret.build(tKeyArea) -> harmony_build -> nct_build -> cadence_build -> piececlass_build
decorate -> cells_build
decorate -> theme_build -> piececlass_build
everything -> certify_build   (last; asserts all 7 HARD checks are 0 and throws otherwise)
```
`analysis/build_bach_clean.cmd` (added at `67a01a3`) already encodes this sequence and is the
authority — **but see §6.4.**

---

## 6. Pre-existing defects that MUST be fixed first

Filing status at `a84a6f3`: §6.1 → **#0193** (high, ready); §6.2 → recorded under #0193
*Related*; §6.3 → **#0194** (low, ready); §6.6 → recorded under #0195 *Related doc drift*;
§5.1's dead `src` import → **#0196** (new). §6.4 and §6.5 are deliberately **not** findings — see
each below.

### 6.1 LIVE BUG — `cadence_build.py:85` orders by the wrong axis *(blocking — #0193)*
Commit `3f7fed9` fixed `cells_build` / `theme_build` to `ORDER BY Offset, midiNote` because they
ordered the voice stream by `rawOffset` while storing and comparing quantised `Offset`.
**`analysis/interpret/cadence_build.py:85` still does `... WHERE t.piece = ? ORDER BY n.rawOffset`**
— the fix landed one file short.

`cadence_scan.py` consumes that list **positionally** (`final_arrival` uses `bnotes[-_FINAL_REGION:]`
and `bnotes[i-1]`; `interior_arrivals` breaks on `n.offset >= final_onset`) while every value it
stores is the quantised `Offset`. A requantise that reorders notes relative to `rawOffset` will
pick the wrong approach/arrival degree.

**Fix to `ORDER BY n.Offset, n.midiNote` before requantising.** Filed as **#0193**.

### 6.2 Same trap, currently benign *(#0193 Related)*
`analysis/decoration/rows.py:29` also orders by `rawOffset`, but every Tier-1 consumer re-sorts by
`(offset, midi)` (`line.py`, `figures._by_voice`, `slices.frames`, `nct_context.ordered_voices`,
`nct_suspension._voice_index`) or is order-independent (`metrics`, `spans`, `keyarea`). Safe today,
one careless consumer away from 6.1.

### 6.3 `tNote.beat` goes stale with no rebuild path *(#0194)*
`p6_hygiene` / `rebar.py` recompute only `tNote.bar` from `Offset`; `beat` is never recomputed by
any phase. It is loaded into `NoteRow.beat` and exposed by `vNoteDeco` / `vNoteRole` but is not used
in any computation (`beat_strength` derives from `Offset` minus bar-start). A stale display column
rather than a correctness break — extend rebar or drop the column. Filed as **#0194**.

### 6.4 `analysis/build_bach_clean.cmd` hardcodes `--run-date 2026-07-23` *(fix in Step 6, no finding)*
Re-running it verbatim mis-stamps the E008 dated snapshot. Parameterise it or edit before the
rebuild. *(The earlier draft flagged it as untracked; it is **tracked**, committed at `67a01a3`.)*
Not filed: it is a one-line edit inside this project's own Step 6, so a finding would outlive its
own fix.

### 6.5 `tCell.id` is not stable across rebuilds *(property to know, no finding)*
`cells_build` mints ids by `INSERT lastrowid` over dict iteration order, so `tCellOccurrence.cell`
is valid only within one build. Any external citation of a cell id is invalidated by the rebuild.
Not filed: this is a documented property of a rebuildable derived table, not a defect — the ids
are never intended to be stable. Recorded here so the rebuild does not surprise anyone.

### 6.6 Doc drift *(#0195 Related doc drift)*
- The chain documented in `CLAUDE.md` (and the memory index) stops at `piececlass_build` and omits
  both `certify_build` (T7, landed at `3f7fed9`, already in HEAD) and the source-side
  `tools.bach_clean.build` step — the only place a requantise can enter.
  **The memory line "T7 certify remains" is stale.**
- `docs/Tier4_Specs/music_math.md:45` still names `andante/shared/constants.py` as the canonical
  duration source.
- `tools/composition_guide/digests.json` quotes duration constants in generated prose and will go
  stale if they move.

---

## 7. Work plan (ordered)

### Step 0 — worktree
`wt.cmd requantise` → branch `s/requantise` at `serenda-wt\requantise`. Before any exploration.

### Step 1 — fix the blockers (own commit)
§6.1 `cadence_build` ordering (**#0193**, the only true blocker). Findings for the rest are
already filed — #0194, #0195, #0196 — and each is fixed in its own step below, not here.

### Step 2 — provenance measurement + flag (own commit) — **DONE 2026-07-27**
Pure measurement, no mutation. Per-piece exactness → a `timing_unreliable`-style `tMeta` flag
mirroring `bar_unreliable`. Immediately useful on its own: in bach it identifies the voice-tangled
pieces too (§3.3).

Delivered as `gestures/tools/bach_clean/provenance.py`, wired into Phase 6 between
`occasion_relabel` and `rebar` (the slot requantise will occupy, which must see the flag).
Writes `timing_exactness` for every piece and `timing_unreliable = 'off_grid'` for the 8 that
fail both grids. Results and the escalation rationale in §3.5. Test:
`gestures/tests/bach_clean_provenance_test.py` — four fixtures, two of them rejects.

### Step 3 — `src/common/constants_duration.py` — composition side only (own commit) *(#0195)*
The **composition** vocabulary alone, per §5.2. Settle the four-way disagreement of §5.3
explicitly — decide whether the planner's extra `1/32, 3/32, 3/4, 1/1` are legal, do not take the
union — fold in `src/planner/thematic_transform.py:22`, wire the facade re-export, correct
`docs/Tier4_Specs/music_math.md:45`. **No `sys.path` change.** Entirely inside `src/`, so it
neither blocks nor is blocked by Step 4; sequence it for review convenience only.

D5 is enforced here by **tree separation**, not by naming: the corpus vocabulary never enters
`src/`, so no future editor can reach both from one import.

### Step 4 — `rational.py` + `requantise.py` + `durations.py` + Phase 6 wiring (own commit)
Two axes, two modules, per D7: `requantise.py` owns `Offset` (exact, whole-piece, D3) and
`durations.py` owns `Duration` (IOI+gate per D8, 2% doubt budget per D9, per-note flag).
`provenance.py` tests **onsets only** — grid-alignment of a gate time is meaningless (§3.6).
Per D1/D2/D3/D4, §5.2b and §5.4. **Design note:** the recognition core is a pure function
(`raw → Fraction | None`) in `gestures/tools/bach_clean/rational.py`, stdlib-only with the policy
numbers passed in as arguments, so it is unit-testable standalone against any DB; `requantise.py`
is the thin build-phase wrapper. The operator's "test on a smaller db" requires this separation,
since the phase itself is bach-specific. Build policy lands in the existing
`gestures/tools/bach_clean/constants.py`.

**DONE 2026-07-27.** Modules: `rational.py` (pure grid + notated-value recognition),
`requantise.py` (offsets), `duration_recover.py` (pure D8 recovery), `durations.py` (D9 budget
+ per-note flag). `tNote.durationDoubt` added in `dbio.add_columns`. Two new certify gates:
the offset round-trip and `Duration <= IOI`. Measured on a copy of the current
`bach_clean.db` (9.6 s for 1.04 M notes, both gates passing):

| phase | result |
|---|---|
| `provenance` | 882 scanned · 869 coarse · 7 fine-rescued · **6 flagged** |
| `requantise` | 764 pieces · **642,130 offsets corrected** |
| `durations` | **599 rewritten** · 165 over budget · 4,634 notes marked doubtful (0.72%) |

599 of 764 eligible pieces = **78.4%**, ahead of the 71.5% D9 predicted before the F1/F2
final-note rules existed — they land as expected. Recovered vocabulary, previously seven
binary values: 1/16 (42.8%), 1/8, 1/4, 1/32, **3/16 dotted-8th (10,687)**, 1/2, **3/8
dotted-quarter (8,308)**, 3/32, **1/24 and 1/12 triplets (10,798 / 10,857)**, dotted half
2,537. Acceptance criterion 1 is met.

**These counts understated the real build.** The artefact measured carried 113 stale
`bar_unreliable` pieces from before `67a01a3` (§3.6); a current build has 5, so ~110 more
pieces were expected to become eligible. **Step 6's rebuild confirmed it — the true figures
are in Step 6 below. The prediction landed: 764 → 871 requantised, i.e. +107.**

### Step 5 — constant sweep (separate commit — see risk R5)
Hoist **vocabularies only**. See §8.

### Step 6 — full rebuild + certify — **DONE 2026-07-27**
Fix §6.4's hardcoded `--run-date` first, then run §5.6 and confirm `certify_build` passes.

`build_bach_clean.cmd` was parameterised (§6.4) and hardened: it previously had **no error
checking at all**, so a mid-chain failure would have run on into `certify_build` against a
half-rebuilt corpus. Every step now aborts the chain.

The first run died in Phase 1 with `database disk image is malformed` — **#0200**, not a fault
in this project's work: `dbio.copy_source` deleted the target `.db` but not its `-wal`/`-shm`,
so SQLite applied a previous run's WAL to the freshly-copied file, yielding a 1282-piece hybrid
of `bach.db` (1883) and the old clean build (882). Phase 0 now clones through SQLite's backup
API and gates the result. Fixed, then re-run clean.

#### The true figures *(run by the operator, 2026-07-27)*

| phase | Step 4 (stale artefact) | **Step 6 (true build)** |
|---|---|---|
| `provenance` | 882 scanned · 869 coarse · 7 fine · 6 flagged | **identical — 869 / 7 / 6** |
| `requantise` | 764 pieces · 642,130 offsets | **871 pieces · 713,691 offsets** |
| `durations` | 599 rewritten · 165 over budget | **686 rewritten · 185 over budget** |
| doubtful notes | 4,634 | **5,470** (0.53% of the corpus) |
| `bar_unreliable` | 113 (pre-`67a01a3`) | **5** (`fallback_meter`) |
| `rebar` beats | — | **488,026 fixed** (#0194) |

`requantise_skipped` = 11 = the 6 `timing_unreliable` plus the 5 `fallback_meter`, which is the
skip set §5.4 specifies. Duration-rewrite rate held at 686/871 = **78.8%** (Step 4: 78.4%), so
the F1/F2 final-note rules scale as designed. The §3.5 provenance figures reproduce **exactly**,
which is the strongest evidence the two-stage grid is a property of the corpus and not of one
artefact.

`certify_build` passes with all **7 HARD gates at 0**. Corpus membership unchanged at 882 pieces
/ 1,040,073 notes (criterion 5).

#### Acceptance criterion 1, measured on the rebuilt DB

Dotted values recovered: **3/16 → 14,259 · 3/8 → 9,957 · 3/4 → 2,955**. Tuplets: **1/24 → 3,404 ·
1/12 → 3,151**. Previously **zero** of these existed. The top of the vocabulary is now
1/16 (40.8%), 1/8 (30.2%), 1/4 (9.0%), 1/32 (8.6%), 1/2 (2.0%), 3/16 (1.4%), 1/64 (1.0%),
3/8 (1.0%) — every one a notated value, where §3.6's naive read had `11/192` as its second
commonest.

**On the 524 distinct stored values.** Classified: **33** distinct single-notehead values cover
**99.14%** of notes, and every note in an untouched piece is notatable. The 0.86% remainder
(8,945 notes) is in rewritten pieces and is itself two populations — the larger is *tied*
durations (5/16, 5/8, 9/16, 5/32, 5/4: a quarter tied to a sixteenth and friends), which are
perfectly notatable and merely not single noteheads; the smaller carries sequencer-tick
denominators (5/192, 7/384, 7/192, 1/60, 7/480) and arises where D8's rest branch hits its IOI
cap. That residue is what `durationDoubt` exists to mark (D9), it sits far inside the 2% budget,
and it is **declared rather than hidden**. Not a defect — but a reader counting distinct values
will be alarmed before they classify them, so it is recorded here.

### Deferred, not in scope
Composition-side tuplet representation, the rhythmic-gait axis, and any change to
`VALID_DURATIONS`' 1/16 floor.

---

## 8. The constant sweep — hoist vocabularies, keep policies local

A blind sweep would destroy intent. The inventory found **72 module-policy sites**, almost every
one carrying a written musical rationale in its own comment ("a tune is not faster than 1/8",
"a prelude spins FAST", "the parallel is a lighter highlight, not a wall of parallel 16ths").
These equal a vocabulary member only because the vocabulary is the alphabet they draw from.
Welding `_PRELUDE_SPEED`, `THREAD_GRAIN`, `_SHADOW_GRID` and `_PEER_STEP` into one shared constant
would mean a future ear-driven change to one silently moves the other three. Per the operator
ruling *constants live at minimal scope by reach*, **all 72 stay local.**

**Hoist:** `src/planner/thematic_transform.py:22` (§5.3) — the one unambiguous case.

**Leave alone:** `_GESTURE_VALID_DURATIONS` (a legitimately derived extension,
`VALID_DURATIONS | {3/4}`); `gestures/tools/midi_to_note.py` (`# lawcheck: vendored`);
`gestures/source/utility/quantise.py` (the *reader's* lattice, down to 1/64 — unifying it with
`VALID_DURATIONS` would make the corpus reader unable to read 32nds and 64ths).

**Real duplication worth fixing (policy-level, not vocabulary-level):**
- `_SIXTEENTH = Fraction(1,16)` declared four times in the same package —
  `figuration/fortspinnung/{answer,bass,heads,head_space}.py`. One package, one reach → hoist to
  the **fortspinnung package**, not to a global module.
- `MIN_CELL_B_DURATION` (`subject_checker_cells.py:31`) and `MIN_CELL_B_LENGTH`
  (`subject_scorer_cells.py:11`) — same 1/4 concept, two names, same package.
- Five inline unnamed magic numbers (violating *never inline a magic number*):
  `fortspinnung/bass_engines.py:167`, `subject_generator/countersubject_scoring.py:92`,
  `analysis/device/device_labels.py:123`, `analysis/features/features.py:62`,
  `subject_mining/mine_voices.py:23`.
- `_PEDAL_STRIKE` / `_DRONE_STRIKE` are twins **but the mirroring is deliberately documented** —
  leave them.

**Good patterns already in place — do not "fix", follow:**
`realize_pack.py:17` `_MIN_GRAIN = min(VALID_DURATIONS)`; `realize_resolve.py:22` `_VALID_DENOMS`;
`rhythm_km_ratio.py:17` `_VALID_SLOTS` (derived *and* asserted); `score_source.py:28` `_GRID`;
`rhythm_budget.py:78` `_LONGEST = max(VALID_DURATIONS)`. These derive rather than re-list.

**Needs a human call before sweeping:**
1. ~~`analysis/io/corpus_reader.py:22` `_DUR_NAMES`~~ — **CALLED 2026-07-27: stays put, unhoisted**
   (§5.2b). Structurally a *name table keyed by duration* (like `output/rhythm_split.py:24`); its
   keyset looked like it doubled as the analysis reader's duration vocabulary, and it alone admits
   `0.09375` (dd-8th), which no engine vocabulary has. But the recogniser is table-free (D1) and
   never asks for a name, so the two never share a value — there is nothing to hoist. Extend it in
   place with the dotted/tuplet names the requantise makes reachable.
2. `fortspinnung/slot_figure.py:24` `_GRAINS` — set-shaped and asserted at `:43`, so it looks like
   a vocabulary, but hoisting would make every figure engine legally 8th-or-16th. Its mirror
   `forms_parse.py:18` `_GRAIN_NAMES` is the YAML-facing half; the two move together or not at all.
3. `grammar/emit.py:24-28` and `gestures/source/utility/constants.py:11-15` — a pure *naming* layer
   (SEMIBREVE/MINIM/…); the one group where a shared "note value names" module is arguably
   defensible.

**Explicitly NOT durations — a sweep must not touch these dyadic literals** (they are ratios,
positions, weights or thresholds): `surface/surface_rhythm.py:23-25` `_LILT_BEAT`/`_RUN_BEAT`/
`_HELD_BEAT` — **the single most misleading site in the repo**: the comment says
"dotted-8th, 16th, 8th" but the values (1/2, 1/6, 1/3) are proportions of one dotted beat;
`episode/rhythm_transform_subdivide.py:44-74` (subdivision multipliers);
`transform_catalogue.py:77` (diminution factor); every `*_BAR_FRACTION` /
`*_MIN_OVERLAP_FRACTION`; `subject_stretto.py:57-63` `_STRONG_BEATS` and `CANDIDATE_DELAYS`
(bar-relative onsets); `output/cross_staff.py:19` `_BEAM_BASE` and
`constants_notation.py:79-80` (**staff spaces, not time**); `humanisation/curve.py:105`;
`theory/metre.py:77` (a float epsilon); all `analysis/interpret/*` `_STRONG=0.75` and
`decoration/music.py` beat-strength weights. Also `figuration/arioso_rhythm.py:27` `_BAR_PATTERNS`
— fractions *of a bar* that sum to 1, coinciding with absolute durations only in 4/4.

---

## 9. Testing

Per E007 and the project rule that *a validator which never fails proves nothing*, every checker
ships with fixtures it must reject.

**Round-trip gate (add to `p7_certify`):**
- requantised `Offset` reproduces `rawOffset` within tolerance
- note ORDER preserved — the `(rawOffset, -midiNote, rawDuration)` contract
- no `Duration` overruns the next same-voice onset beyond tolerance
- byte-identical output on re-run (the build's existing determinism contract)

**Test beds (measured, §3.1):**
- **CLEAN happy path — `rameau.db`.** 27 pieces / 43,380 notes / 4.5 MB (smallest corpus DB),
  99.90% notes exact, 96.30% of pieces 100% exact. Full scan takes 0.04 s. Its single imperfect
  piece (ID 9468, Sarabande from the *Nouvelles suites*, 42 of 590 notes) is off by exactly ⅓ tick
  and is 100% exact on a 23040 grid — **nested-triplet subdivision, not corruption**, so rameau
  has literally zero unquantisable material. That makes it a good positive-control *and* a good
  test of the escalating-denominator logic (D2).
- **DIRTY marker proof — `corelli.db`.** 6.7 MB, 21 pieces. Contains **genuine** unquantisable
  material, not a grid artefact: piece 3698 (Christmas Concerto, 5. Allegro, 3,251 notes) is only
  17.29% exact, and refining the grid to 7680 rescues it merely to 24.42% — proving the offsets sit
  on no small rational grid. 3 of 21 pieces are below 99%, 18 are clean, so one small fixture
  yields **both true positives and true negatives** for the marker.
- **Single maximally-dirty unit fixture:** `handel.db` piece 5138 (Concerto Grosso Op. 6 No. 5
  HWV323, 6. Menuetto) — 0.24% exact, residuals uniformly spread over [0, 0.5] ticks = fully
  unquantised performance timing. Runner-up: `vivaldi.db` piece 12393 (11.67% exact, 7,658 notes).

Run validators, lawcheck and sweeps **only at the end**, before presenting.

---

## 10. Risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | **Silent subtle corruption** — mis-recognition shifts notes slightly, nothing crashes, harmony/cadence analysis becomes quietly wrong. The one that costs months. | Round-trip assert in `p7_certify` (§9) |
| R2 | **`limit_denominator` fitting noise** into confident wrong notation | D2: two-stage bound, residual ≈ 0 required, fail loudly |
| R3 | **Losing the corpus** — gitignored, main-checkout only; re-deriving means the 4 GB `all.db` and possibly the lossy path | D6: copy-then-write, never mutate source |
| R4 | **Cascade staleness** if requantise runs post-hoc on a built DB | §5.4: it is a build phase, not a standalone tool |
| R5 | **The sweep breaking the composer** | §8: vocabularies only; separate commit; A/B compose in ONE checkout (never across checkouts) |
| R6 | **Corpus membership churn** — moving requantise ahead of p5 silently changes which 882 pieces exist | §5.4: leave `p5_dedup.quantiseError` upstream |
| R7 | `torch` dependency creeping in from the ported file | D1: port tables, not code |
| R8 | `bar_unreliable` pieces corrupted by snapping to an untrusted metre | §5.4: skip the 5 `fallback_meter` pieces |
| R9 | **Packaging coupling** — putting `src` on the gestures path to share one constant opens an edge lawcheck does not police (§5.1), and lands the corpus vocabulary next to `VALID_DURATIONS` in one namespace, which is the D5 failure | §5.1 Decision: zero `sys.path` changes; corpus side stays inside `gestures/` (§5.2b), composition side inside `src/` (§5.2) |

---

## 11. Acceptance criteria

**Status after Step 6 (2026-07-27): 1, 2, 2a, 3, 5, 6, 7 and 8 MET — see Step 6 for the
measurements. 4 (byte-identical re-run) was demonstrated at Step 4 on the source build and has
not been re-demonstrated across the full seventeen-table chain, which would cost a second
multi-hour rebuild; it is the one criterion resting on earlier evidence rather than this run.**

1. `bach_clean.db` contains dotted durations (`0.375`, `0.1875`, `0.75`) and tuplet values
   (`1/12`, `1/24`) where the source has them — currently **zero** such values exist.
   *(`0.09375` is dropped from the list: double-dotted eighths were an artefact of reading
   gate times, not a recovered notated value — §3.6.)*
2. **Offsets:** every piece is either fully requantised or flagged unquantisable; no mixed
   state (D3). **Durations:** every piece is either fully rewritten or fully untouched,
   decided by the 2% doubt budget (D9); no piece is part-old and part-new.
2a. Every questionable note inside a rewritten piece carries its per-note flag (D9), and
   `Duration <= IOI` holds for every rewritten note (D8, by construction).
3. `p7_certify` round-trip gate passes, with reject fixtures proving the marker fires.
4. Build is byte-identical on re-run.
5. The 882-piece corpus membership is **unchanged** from the current build.
6. `certify_build` (T7) passes after the full decoration rebuild.
7. No composed music changes — `VALID_DURATIONS` untouched.
8. **Zero `sys.path` changes**: `gestures/pytest.ini`, `runtests.cmd`,
   `analysis/build_bach_clean.cmd` and `gestures/tools/bach_clean/build.py`'s docstring are
   unmodified, and no module under `gestures/tools/bach_clean/` imports anything outside the
   standard library, `mido` and `tools.bach_clean.*` (§5.1).

---

## 12. Standing project rules that apply

- **No commit or prune without operator approval.** Finish, run checks, then ask.
- Work in an **external worktree** (`serenda-wt\<topic>`), never the main checkout; a PreToolUse
  hook enforces it.
- Never check out or commit on `master`; integrate by ff.
- Log completion with `log.cmd "Short title"` (body on stdin).
- Doc drift is a defect — update every document stating old behaviour in the same commit.
- Findings: `workflow/findings/NNNN-slug.md`; an `implemented` finding needs `## Resolution`.
- Analysis reads the corpus DB, not `.note` (which is gesture-only).

---

## Appendix — provenance of the numbers

All measurements are reproducible read-only queries against `gestures/corpus/*.db` and
`D:\projects\Barok\barok\db\all.db` (4 GB). Exactness test throughout:
`|rawOffset * 3840 − round(rawOffset * 3840)| < 1e-6`.

The §3.1 table is a **full scan** of every DB. An earlier estimate in the originating conversation
sampled random note IDs in `[1, MAX(ID)]` and was **wrong for the small DBs**, because they inherit
a sparse ID space from the parent `all.db` — most IDs in the range do not exist. Do not repeat that
method. The bimodality (§3.2), overlap correlation (§3.3) and Scarlatti refutation (§3.4) were
measured per-piece over full note streams.
