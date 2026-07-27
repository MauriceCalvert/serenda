# Requantisation Spec — recovering dotted notes and tuplets from the corpus

**Status:** design approved by operator 2026-07-27, not started.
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

### 5.1 Packaging boundary — `src/` is NOT importable from `bach_clean`
*(verified independently; adversarial check CONFIRMED, high confidence)*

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

**Law A009 permits the edge.** `workflow/tools/lawcheck/check_a009.py:24` maps `common → infra`;
the only edge rejected for `gestures/` is importing `analysis`. The constraint is purely
`sys.path`, not law.

**Latent proof of the gap:** `gestures/source/utility/inferkeysignature.py:10` already imports
`common.keysignature` and is unimportable under every documented gestures invocation. It survives
only because nothing imports it.

### 5.2 Recommended home for the shared constants
`src/common/constants_duration.py`, a cohesive sibling in the existing facade family
(`constants_notation.py`, `constants_figuration.py`, `constants_humanisation.py`,
`constants_piece.py`, `constants_cadence.py`, `constants_form.py`, `constants_taxonomy.py`), with
every public name re-exported from `src/common/constants.py` so all three trees import it as
`from common.constants import ...`. `constants.py:1-10` states the rule: *no value is defined in
the facade; edit the owning sibling*.

**Note the operator's plan said `durations.py`; the convention-matching name is
`constants_duration.py`.**

Four path changes required:
1. Create the module + add its import block to the `constants.py` facade. `analysis/` and `src/`
   then work unchanged.
2. `gestures/tools/bach_clean/build.py:7` docstring and `analysis/build_bach_clean.cmd:2`:
   `PYTHONPATH=gestures` → `PYTHONPATH=gestures;src` (Windows `;`).
3. `gestures/pytest.ini:3`: `pythonpath = .` → `pythonpath = . ../src`, or the two
   `gestures/tests/bach_clean_*_test.py` files break the moment bach_clean imports `common`.
   Update the `pytest.ini:2` comment and `runtests.cmd:3-4` which document the old value.
4. `analysis/build_bach_clean.cmd:4`: `set PYTHONPATH=.` → `.;src` *if* the decoration/interpret
   modules start consuming the constants.

### 5.3 There are already FOUR duration vocabularies, and they DISAGREE
This is pre-existing (L002 / A007) debt the new module must settle, not paper over:

| site | contents |
|---|---|
| `src/theory/sg_constants_tables.py:113` `VALID_DURATIONS` | `{1/2, 3/8, 1/4, 3/16, 1/8, 1/16}` — the L006 source of truth |
| `src/planner/thematic_transform.py:22` `VALID_DURATIONS_SORTED` | 10 values, **additionally admits 1/32, 3/32, 3/4, 1/1 — which L006 forbids** — and uses them to gate augmentation/diminution and to snap at `:160` |
| `gestures/tools/midi_to_note.py:22` `VALID_DURATIONS` | 10 values, marked `# lawcheck: vendored` at line 9 |
| `docs/Tier4_Specs/music_math.md:45-48` | states a fourth set and still names `andante/shared/constants.py` as canonical — **stale doc** |

`src/planner/thematic_transform.py:22` is the **one unambiguous, semantically load-bearing hoist**
in the whole codebase.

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
`midi_populate` (metre) → `requantise` (Offset/Duration) → `rebar` (bar) → views.

New module `gestures/tools/bach_clean/requantise.py`, mirroring `rebar.py`'s shape: per-piece,
reads `tTimeSignature` segments + `tNote.rawOffset/rawDuration`, writes `Offset`/`Duration`,
returns a counts dict. Add the import at `p6_hygiene.py:11` and update the `p6_hygiene.py:1-6`
docstring in the same commit.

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

#### `bar_unreliable` interaction
The 5 residual `fallback_meter` pieces (`midi_populate.py:29-32`) have only a single tMeta-derived
segment at onset 0. Requantise must consult the same flag and **skip** them — snapping to a metre
already declared untrustworthy would corrupt otherwise-intact data, and `a17dc76`'s policy for such
pieces is flag-and-keep, never transform.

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
set PYTHONPATH=gestures;src
python -m tools.bach_clean.build --source gestures/corpus/bach.db --target gestures/corpus/bach_clean.db
set PYTHONPATH=.;src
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

### 6.1 LIVE BUG — `cadence_build.py:85` orders by the wrong axis *(blocking)*
Commit `3f7fed9` fixed `cells_build` / `theme_build` to `ORDER BY Offset, midiNote` because they
ordered the voice stream by `rawOffset` while storing and comparing quantised `Offset`.
**`analysis/interpret/cadence_build.py:85` still does `... WHERE t.piece = ? ORDER BY n.rawOffset`**
— the fix landed one file short.

`cadence_scan.py` consumes that list **positionally** (`final_arrival` uses `bnotes[-_FINAL_REGION:]`
and `bnotes[i-1]`; `interior_arrivals` breaks on `n.offset >= final_onset`) while every value it
stores is the quantised `Offset`. A requantise that reorders notes relative to `rawOffset` will
pick the wrong approach/arrival degree.

**Fix to `ORDER BY n.Offset, n.midiNote` before requantising.** File a finding.

### 6.2 Same trap, currently benign
`analysis/decoration/rows.py:29` also orders by `rawOffset`, but every Tier-1 consumer re-sorts by
`(offset, midi)` (`line.py`, `figures._by_voice`, `slices.frames`, `nct_context.ordered_voices`,
`nct_suspension._voice_index`) or is order-independent (`metrics`, `spans`, `keyarea`). Safe today,
one careless consumer away from 6.1.

### 6.3 `tNote.beat` goes stale with no rebuild path
`p6_hygiene` / `rebar.py` recompute only `tNote.bar` from `Offset`; `beat` is never recomputed by
any phase. It is loaded into `NoteRow.beat` and exposed by `vNoteDeco` / `vNoteRole` but is not used
in any computation (`beat_strength` derives from `Offset` minus bar-start). A stale display column
rather than a correctness break — extend rebar or drop the column. File a finding.

### 6.4 `analysis/build_bach_clean.cmd` hardcodes `--run-date 2026-07-23`
Re-running it verbatim mis-stamps the E008 dated snapshot. Parameterise it or edit before the
rebuild. (Also currently **untracked** in git status — confirm before editing.)

### 6.5 `tCell.id` is not stable across rebuilds
`cells_build` mints ids by `INSERT lastrowid` over dict iteration order, so `tCellOccurrence.cell`
is valid only within one build. Any external citation of a cell id is invalidated by the rebuild.

### 6.6 Doc drift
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
§6.1 `cadence_build` ordering, plus findings filed for §6.2–6.6.

### Step 2 — provenance measurement + flag (own commit)
Pure measurement, no mutation. Per-piece exactness → a `timing_unreliable`-style `tMeta` flag
mirroring `bar_unreliable`. Immediately useful on its own: in bach it identifies the voice-tangled
pieces too (§3.3).

### Step 3 — `src/common/constants_duration.py` (own commit)
Two clearly-named vocabularies per D5. Settle the four-way disagreement in §5.3 explicitly. Wire
the facade re-export and the four path changes in §5.2. Fold in
`src/planner/thematic_transform.py:22`.

### Step 4 — `gestures/tools/bach_clean/requantise.py` + Phase 6 wiring (own commit)
Per D1/D2/D3/D4 and §5.4. **Design note:** keep the recognition core a pure function
(`raw → Fraction | None`) in its own module so it is unit-testable standalone against any DB; the
build phase is a thin wrapper. The operator's "test on a smaller db" requires this separation,
since the phase itself is bach-specific.

### Step 5 — constant sweep (separate commit — see risk R5)
Hoist **vocabularies only**. See §8.

### Step 6 — full rebuild + certify
§5.6. Then re-run the decoration stack and confirm `certify_build` passes.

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
1. `analysis/io/corpus_reader.py:22` `_DUR_NAMES` — structurally a *name table keyed by duration*
   (like `output/rhythm_split.py:24`), but its keyset doubles as the analysis reader's duration
   vocabulary and it alone admits `0.09375` (dd-8th), which no engine vocabulary has.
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

---

## 11. Acceptance criteria

1. `bach_clean.db` contains dotted durations (`0.375`, `0.1875`, `0.75`, `0.09375`) and tuplet
   values where the source has them — currently **zero** such values exist.
2. Every piece is either fully requantised or flagged unquantisable; no mixed state (D3).
3. `p7_certify` round-trip gate passes, with reject fixtures proving the marker fires.
4. Build is byte-identical on re-run.
5. The 882-piece corpus membership is **unchanged** from the current build.
6. `certify_build` (T7) passes after the full decoration rebuild.
7. No composed music changes — `VALID_DURATIONS` untouched.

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
