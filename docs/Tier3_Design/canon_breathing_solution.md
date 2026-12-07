# The canon breathes — the solution, and the build instructions

**Status: BUILT 2026-09-05 (Stages 0, A1, A2, B, C), then SCOPED DOWN by operator ruling the same
day — see "Scope ruling" at the end: harmonic travel and the bass register trajectory are dropped,
every preset runs the default four lag-cycles, the audition set is the octave and the three
accompanied genres. §§4–10 below are the design as written on 2026-09-04; § Stops is the build
record.**

> **Note (2026-12-07):** the canon genre files became variants of `data/genres/canon.yaml` on
> 2026-11-20 (`83cb7a2d9`): `canon_engine` is the `octave_accompanied` variant and
> `canon_contrary_accompanied` the `contrary_accompanied` variant; the third and fifth canons survive
> as presets in `data/canon/presets/` only. Since 2026-11-24 both variants plan a key journey
> (`key_plan: journey`) and size their bodies from it, so the scope ruling's one-key, 8-bar product
> describes 2026-09-05; current: `canon_engine.md` status header and §11.14.

This answers
`canon_breathing_brief.md` (the open problem, its arithmetic and its ten failed approaches). It is
written for an implementing session and is deliberately explicit: every stage names the modules, the
prediction, the falsifiers, the one confirming compose and the gate. The Tier 4 contracts for every
module named below are in `docs/Tier4_Specs/canon_breathing_specs.md` (a companion to
`canon_engine_specs.md`; each of its sections states which canon-spec section it becomes at landing).

Read first, in this order: `workflow/way_of_working.md` (governs), `canon_breathing_brief.md` §3–§4
(the constraints and the failures — nothing there is re-proposed here), `canon_engine.md` §4, §5.1,
§8, §11.7–§11.9, `canon_engine_specs.md` §6–§7, §9–§10, §13–§14, §17, and
`sg_engaging_subjects_solution.md` §4.1–§4.5, §8, §10.

---

## 0 · Verdict

Bob's three complaints trace to three roots, and **not one of them is a knob**. Each is a piece of
specified or ruled design that was never built, or built half:

1. **It does not breathe** because the canon genres never adopted the composed subject. Every engine
   genre draws at the default intricacy `ordinary`, i.e. from the committed 2-bar library of
   sixteenth-note DCP prizes; the gesture-first product-A composer (S1–S3, "shape is right") is reached
   only by `--intricacy solo`, and the sg design's own line — *the canon family draws product A*
   (`sg_engaging_subjects_solution.md` §4.4/§4.5) — was landed as an opt-in and never made the
   default. Every measurement in `canon_engine.md` §11.6–§11.9 and Bob's verdict were made on a library
   prize. And product A itself cannot yet hold a note longer than a crotchet (its duration window is
   the fixed `(1/4, 1/4)`; the sg design's fork 6 — *draw `longest`, crotchet mostly, minim sometimes* —
   is unbuilt) and cannot rest (no channel). The corpus says Bach's canonic voices hold at least a
   minim in every one of the thirteen canons and rest 4–20 % of the time in the Goldberg canons (§2).
2. **It does not travel** because there is no harmonic plan. `canon_engine.md` §11.9 named the three
   degenerate surrogates; the fix is the spec's own, unbuilt, `inferred` grid (Tier 4 §14, R-5), read at
   the unit the corpus implies harmony at — the **beat** — and the free bass composed against it (Tier 4
   §13) instead of against one goal degree per journey phase. The bass's chromatic content is a flat
   zero for a structural reason nobody named: `canon_bass` realises every note through a purely diatonic
   position map (`key_pos_midi`), so it has **no channel** through which an accidental could ever
   sound. The channel exists elsewhere (the grid's `raised_natural_pcs` + `spell_line`, the L025 raise
   component) and is wired in here.
3. **The idea disappears** because nothing restates a placed cell transposed. The span schedule draws a
   FAMILY per span; Fortspinnung — *heads sequenced by step* — is named in `canon_engine.md` §8 and has no
   vocabulary entry. A `seq` cell family (a head cell restated at a fixed descending step, 2–3 times) makes
   the schedule able to draw it. This is additive to the domain and asks the pair for nothing.

Build order: **0 (measure) → A1 (material: long values) → A2 (material: rests) → B (the shared harmonic
plan) → C (Fortspinnung)**. A before B because Bob's verdict did not move when the previous attempt built
a plan alone (brief §5.4); B before C because a sequence rides harmony. Each stage is additive, ear-gated,
and stands on its own; a stop in one does not undo the others.

---

## 1 · Complaint → root → fix (the map this document follows)

| Bob / operator | Traced to (Chaz) | Stage |
|---|---|---|
| *"fourteen bars without a rest, without a long note"* · *"no one ever stops to let anyone else speak"* | the material is a library sixteenth prize; product A is capped at a crotchet and has no rest channel | A1, A2 |
| *"the bass is a pump"* · *"no dominant can be prepared, no key tonicised"* · operator *"there's no journey"* | no shared harmonic plan; the bass solves against `[1]×7+[5]×3+[1]×6`; its realisation is diatonic-only | B |
| *"the idea disappears after bar 7"* | the schedule draws families, nothing sequences a cell | C |
| *"the ending falls over"* (#0352 and its 3-voice sibling) | the appended close; R-10's `follower_completes` is ruled and unbuilt | **not here** (§7) |
| *"three parallel corridors"* (register) | the dux arch `_DUX_ARCH_SPAN`; loosening it re-opens the shrill follower (§11.2/§11.7) | **not here** (§7) |

---

## 2 · Corpus facts this rests on (measured 2026-09-04, `canonical.db`, read-only)

Method: the thirteen movements of `canon_engine.md` §2.1/§2.2 (Goldberg var. 3, 6, 9, 12, 15, 18, 21, 24,
27 = `tMovement` 576–600 step 3; AoF canons 176–179). Per actuator, inter-onset intervals (IOI) in
whole-note units; a REST is `next onset − release_tick`, counted when ≥ 1/32 (below that is articulation);
the canonic pair is actuators of ordinal 1–2, the free bass ordinal 3 (§11.9's alignment finding; the
Stage-0 mine re-verifies it by register). **Stage 0 commits this as data; the numbers below are what the
harness must reproduce.**

### 2.1 Bach's canonic voices breathe by LONG VALUES and RESTS, not by a slower base

| movement (metre) | base value | IOI ≥ 1/4 | IOI ≥ 1/2 | longest IOI | rest share of time | free bass |
|---|---|---|---|---|---|---|
| AoF 8va 176 (9/16) | 1/16 | 0.03 | 0.00 | 9/8 | 0.085 | — |
| AoF 10ma 177 (12/8) | 1/8 | 0.18 | 0.09 | 7/8 | 0.017 | — |
| AoF 12ma 178 (4/4) | 1/8 | 0.16 | 0.02 | 3/4 | 0.039 | — |
| AoF aug. 179 (4/4) | 1/16 | 0.25 | 0.05 | 1 (37/12 at the entry) | 0.024–0.045 | — |
| Goldberg 3 unison (12/8) | 1/16 | 0.15–0.18 | 0.06 | 9/8, 21/8 | 0.095 / 0.197 | 1/16, rest 0.00 |
| Goldberg 6 second (3/8) | 1/16 | 0.16 | 0.04 | 1/2, 3/4 | 0.042 / 0.059 | 1/16, rest 0.08 |
| Goldberg 9 third (4/4) | 1/8 | 0.16 | 0.03 | 5/8, 3/2 | 0.024 / 0.123 | 1/16, rest 0.02 |
| Goldberg 12 fourth (3/4) | 1/16 | 0.09 | 0.04 | 1, 11/8 | 0.172 / 0.156 | 1/16, rest 0.07 |
| Goldberg 15 fifth (2/4) | 1/16 | 0.08 | 0.02 | 5/8, 3/4 | 0.133 / 0.158 | 1/16, rest 0.06 |
| Goldberg 18 sixth (4/4) | 1/8 | **0.55** | **0.43** | 1 | 0.056 / 0.079 | 1/4, rest 0.02 |
| Goldberg 21 seventh (4/4) | 1/16 | 0.08 | 0.01 | 9/16, 13/16 | 0.150 / 0.125 | 1/16, rest 0.03 |
| Goldberg 24 octave (9/8) | 1/8 | 0.13 | 0.04 | 11/4, 37/8 (the swap) | 0.206 / 0.198 | 1/8, rest 0.12 |
| Goldberg 27 ninth (6/8) | 1/16 | 0.07 | 0.01 | 9/8 | 0.133 / 0.146 | — |

Pooled over all 26 canonic voices, sliding 2-bar windows (1,883 windows): **37 % contain an IOI ≥ 1/2, 82 %
contain an IOI ≥ 1/4, 37 % contain a rest ≥ 1/16.** Rest lengths: 1/4 (33 %), 1/16 (21 %), 1/8 (19 %),
1/2 (7 %), 3/16 (5 %), 3/8 (4 %).

Three readings, each a correction to something on file:

- **The base is a SIXTEENTH in 8 of 13 movements**, including six of the nine Goldberg canons that the
  `_accompanied` genres model. Finding #0349's "8th base" came from the AoF-heavy `canon2v` slice and
  does not describe the accompanied canon. This is why the S3 eighth-base currency slice was "boring"
  and was reverted: it slowed the base, which Bach does not, and omitted what he does — hold and rest.
- **Every canonic voice holds at least a minim somewhere; most hold a whole bar or more.** Ours (§2.2)
  hold a crotchet at most on the third and contrary canons.
- **Rests are a texture feature, not an exception**: the Goldberg pairs rest 4–20 % of the time while
  the free bass runs (its rest share is lower and its base often faster than the pair's). Bob's *"no one
  stops to let anyone else speak"* is this number at zero.

### 2.2 Ours (current master, the `canon_span_sweep` / `canon_third_span` outputs, C/1000, body 16 bars)

| genre | pair base | pair IOI ≥ 1/4 | ≥ 1/2 | longest | pair rest | staggered attacks* | bass distinct pitches / span / chromatic |
|---|---|---|---|---|---|---|---|
| canon_third_accompanied | 1/16 | 0.09 | 0.00 | **1/4** | 0.000 | 0.40 | 6 / 9 st / 0.000 |
| canon_engine (octave) | 1/16 | 0.08–0.12 | 0.01 | 1/2, 1 | 0.000–0.007 | 0.44 | — |
| canon_fifth_accompanied | 1/16 | 0.06–0.08 | 0.01 | 1/2, 1 | ≤ 0.007 | 0.52 | — |
| canon_contrary_accompanied | 1/16 | 0.02–0.03 | 0.00 | **1/4** | 0.018 | 0.30 | — |
| canon_third (bare) | 1/16 | 0.04 | 0.00 | **1/4** | 0.000 | 0.43 | — |

\* share of attack instants at which only one strict voice attacks; Bach 0.75–0.79 (#0349).

The pair at the BEAT (third_accompanied, post span-schedule): on-beat non-chord-tone fraction **0.229**
(Bach 0.18–0.20), 3.69 pitch classes per beat (Bach 3.0–4.5) — near band. The bass is the out-of-band
voice on every axis §11.9 named, unchanged.

### 2.3 What the composer produces today on the 2-bar canon frame (`compose_batch`, archetype `scalar`, seed 1000)

20 subjects: values 1/16 (47 %), 1/8 (37 %), 1/4 (14 %), 3/16 (2 %); **longest value = 1/4 in all
twenty**; 13–21 notes per two bars (Bach's 2-bar pair windows carry 12–18). The window is the limiter,
not the base.

---

## 3 · What is already specified or ruled, and unbuilt — the build is a transcription

| Item | Where it is written | State |
|---|---|---|
| The canon family draws product A (`solo`) | `sg_engaging_subjects_solution.md` §4.4 row "canon_engine family", §4.5 | built as `--intricacy solo`; not the genres' default |
| `longest` drawn per subject (crotchet mostly, minim sometimes) so held heads exist | sg §8 fork 6 (recommended); `counterpoint/duration_window.py` docstring ("drawn per D018 when the minim opening is wanted") | unbuilt: `default_window()` is fixed |
| The breath and the close are figures with mined currencies (`F.hold`: crotchet 84 / minim 12 / whole 4) | sg §3 table, §4.2 steps 4–5 | built as constants `_BREATH_CELLS = 4`, `_MAX_CLOSE_CELLS = 4` (L029) |
| `harmonic_grid: inferred` — the grid read off the fixed canonic voices, serving the free voices, the checker and the close | `canon_engine.md` §3.3, §5 (`build_spans`), R-5; Tier 4 §14 `canon_grid_infer.infer_grid`; grammar §10.1 (default `inferred`) | unbuilt; every preset says `ground` |
| The free voice solves against the inferred grid's chord tones per beat | `canon_engine.md` §5.1; Tier 4 §13 `canon_free.solve_free_voice(…, grid, …)` | built as `canon_bass` against its own surrogate plan |
| A chord is implied per BEAT | `canon_engine.md` §11.9 (0.177 on-beat NCT at the beat; 82–94 % on-beat chord tones) | genres declare `harmonic_rhythm: bar` |
| `build_spans` runs the solver once and stores `CanonSolution` on the plan (`FormalPlan.canon`) | Tier 4 §17; `canon_engine.md` §1.3 (CI-4's "rehearse once") | unbuilt: the render re-solves |
| Fortspinnung: heads sequenced by step, the schedule drawing WHICH family | `canon_engine.md` §8, §11.8 (last paragraph); Tier 4 §6–§7 | no sequenced cell exists |
| The false relation belongs to the bass — decline a raise the pair contradicts at that instant | brief §4 "two things that worked" | the principle; no code |

---

## 4 · The solution, stage by stage

Conventions for every stage: worktree first (`wt.cmd canon-breathing-<stage>`), the checkout's own
`.venv\Scripts\python.exe`, BLAS caps before any compose (runbook §0), new modules ≤ 80 SLOC / functions
≤ 30 (M008 — measure directly), unique filenames (M006), fixtures written with the code and run only at
the gate (E009), every checker with a fixture it rejects (E007), no golden compares (E008), a piece with
an error is not auditioned (E010). The audition set is the four the operator listens to: `canon_engine`,
`canon_third_accompanied`, `canon_fifth_accompanied`, `canon_contrary_accompanied`, at `--home-key C
--seed 1000`; the bare `canon_third` / `canon_fifth` / `canon_contrary` must also compose 0-error (they are
not auditioned, R-5). Renders for the ear go to `d:\downloads\serenda\canon_breathing\<stage>\`.
*(2026-09-15: this audition set is closed without a listen — canons were closed by operator ruling
2026-09-14, `canon_engine.md` §11.13.)*

### Stage 0 · Measure, and commit the bands (no engine change)

**Why first.** The brief's own item 1: Bob's complaint has no band. §2 above is the band; this stage makes
it reproducible and turns it into the data the composer draws from (A003/D018 — never a constant).

**Build.**
1. `canon/canon_metrics_rhythm.py` (new, pure): per-voice IOI events; `value_shares` (share ≥ 1/4,
   ≥ 1/2, ≤ 1/16, base value, longest IOI); `rest_time_share`; `staggered_attack_share(a, b)` (attack
   instants at which exactly one voice attacks); `dissonant_dyad_share(a, b)` at attack instants, the
   consonance read from `PIECE_CONSONANT_SEMITONE_CLASSES` (L017 — the checker's own set, never a private
   one). Fixtures: an all-legato line reads rest 0; a line with one minim reports it as longest and as
   the ≥ 1/2 share; two voices attacking together read stagger 0; a fifth reads consonant, a second not.
2. `tools/canon_measure.py`: a BREATHING block per voice and a PAIR block (stagger, dissonant dyads),
   each beside its band from §2.1.
3. `tools/research/mine_canon_rhythm.py` + `analysis/device/extract_canon_rhythm.py` → `data/mined/_corpus/
   canon_rhythm.yaml`, the `mine_peer_rhythm.py` pattern (corpus stamp, population as a QUERY never as
   ids, staged to `_corpus`): population `vMovement WHERE genre = 'canon' AND actuators IN (2, 3)`;
   canonic voices = ordinals 1–2, free bass = ordinal 3, **asserted** per 3-actuator movement by register
   (the bass's median pitch below both pair voices — a mis-ordered file refuses, L021). Tables per metre
   class (simple: den 4 or 2; triple-simple: 3/8; compound: 6/8, 9/8, 12/8, 9/16), for the canonic
   voices and for the bass separately: IOI value share; long-value share (the ≥ 1/4 values' relative
   shares: 1/4, 3/8, 1/2, 3/4, 1); rest time share (median_low, p10, p90, per movement); rest-length
   share; the 2-bar-window shares (with a minim, with a quarter, with a rest); the longest IOI per voice.
   A class with fewer than three movements is written with `insufficient_n` and no draw may read it.
   Fixtures: the extractor on a hand-built two-voice movement; the mine refuses a population whose
   "bass" is not lowest.

**Gate.** The harness on the thirteen movements reproduces §2.1 (rounding aside — this is instrument
calibration, not comparison with past output). Log; ask before commit. No compose.

### Stage A1 · The material — product A on the canon frame, with long values

**The change, in one sentence.** The seven engine genres draw the composed subject by default, and the
composer, when composing for a canon, draws its duration window, its breath and its close from the
Stage-0 table instead of the invention constants — so a subject can hold a minim where the corpus does.

**Build.**
1. **Genre data.** `intricacy: solo` and `subject_rhythm_source: canon` in the seven engine genre YAMLs
   (`canon_engine`, `canon_third`, `canon_fifth`, `canon_contrary`, `canon_third_accompanied`,
   `canon_fifth_accompanied`, `canon_contrary_accompanied`). The shipped `canon.yaml` (v1 lock) is NOT
   touched (R-1: the measurement baseline). `subject_rhythm_source` is a new genre key, default
   `inventions`, resolved onto `ResolvedBrief` (brief_resolver reads it like `intricacy`; grammar.md gains
   the key).
2. **`counterpoint/gesture_rhythm.py` (new): `RhythmSource`.** Two sources. `inventions` returns exactly
   today's behaviour — window `(1/4, 1/4)`, breath 4 cells, close final 4 cells — so every non-canon
   caller is unchanged. `canon` reads `data/mined/_corpus/canon_rhythm.yaml` for the frame's metre class
   and draws per subject (the composer's `rng`, A005): `window` — `longest` ∈ {1/4, 1/2} with
   P(1/2) = the class's 2-bar-window minim share (≈ 0.37 pooled; the class value governs), ratiospan set
   so the grid unit stays 1/16; `breath_cells` — a value ≥ 1/4 drawn from the class's long-value share,
   clipped to the window; `close_final_cells` — the same draw (the Kadenz arrives on the largest value,
   sg §4.2 step 4). A class marked `insufficient_n` refuses (L021), never falls back to inventions.
3. **`counterpoint/gesture_compose.py`.** `compose_subject(..., rhythm: RhythmSource)`: the drawn window
   replaces `default_window()` for the head draw (`draw_head` already filters the corpus opening rhythms
   to window-legal values, so minim heads become drawable exactly when the window admits them); the
   breath and the close take the drawn cells; `_CLOSE_RESERVE` becomes the drawn final. The `gesture`
   provenance string records the window and the breath (`…+hold(1/2)+close(1/2)`).
   `DcpSubjectSource.generate_subject` builds the source from `brief.subject_rhythm_source`.
4. **The fake countersubject of a solo pair.** `_pair_from_subject` copies the subject into the CS1
   fields (marker `cs1_transform == "solo"`); `canon_engine.countersubject_lines` therefore feeds the
   subject AGAIN as `CS1[…]` cells and the schedule's `cs` family is a mislabel doubling the domain. Fix
   at source: `countersubject_lines` returns `()` for a solo pair; `build_ctx` draws the schedule over the
   families that HAVE material (the declared `cell_families` filtered to those with ≥ 1 cell), asserts
   the result non-empty, and traces any family dropped. This is not a fallback: the distribution is
   defined over the material that exists, and a solo canon has no countersubject by construction.

**Prediction (fill this table in BEFORE the compose; the compose confirms or stops).**

| measurement (harness of Stage 0) | now | predicted | corpus band |
|---|---|---|---|
| composed subjects with longest ≥ 1/2 (100 draws, canon source) | 0/20 | ~~≈ the drawn P (0.37 ± sampling)~~ **CORRECTED at Stage 0, see below: ≈ 0.06–0.10** | 2-bar windows with a minim 0.365 (mined) |
| composed subjects holding LONGER than a crotchet (3/8 or 1/2) | 0/20 | ≈ 0.24 | long values are 30 % of Bach's ≥ 1/4 attacks in this class |

**Correction to the first row, made when Stage 0 produced the table this document was estimating
from (operator-approved 2026-09-05).** 0.37 is `two_bar_window.with_minim` — how often the composer
is ALLOWED a minim. Whether a subject then CONTAINS one is a second draw, whose distribution is
`long_value_share`, and that number did not exist when this table was written. For the `simple`
class the mine reads `{1/4: 0.696, 3/8: 0.120, 1/2: 0.080, 3/4: 0.065, 1: 0.039}`; restricted to a
minim window it renormalises to `{1/4: 0.777, 3/8: 0.134, 1/2: 0.089}`. The breath and the close
arrival are two independent channels, so P(a subject holds ≥ 1/2) ≈ 0.365 × (1 − 0.911²) ≈ 0.06,
rising toward 0.10 with both channels and a minim head; P(holds > 1/4) ≈ 0.365 × (1 − 0.777²) ≈
0.24. **Measured: 0.100 and 0.243** — the composer does exactly what the corpus table says. The row
above named the wrong quantity; the spec's own falsifier (S1.2, the DRAW within ± 0.1 of the table
value) is the precise one and passes at 0.365.
| pair IOI ≥ 1/4 share (third_accompanied) | 0.09 | 0.10–0.20 | 0.08–0.18 |
| pair longest IOI | 1/4 | ≥ 1/2 in every strict voice | ≥ 1/2 in every voice |
| staggered attacks | 0.40 | rises (holds in one voice against motion in the other are oblique by construction) | 0.75–0.79 |
| on-beat NCT at the beat | 0.229 | falls or holds (fewer notes per beat) | 0.18–0.20 |
| errors, all seven genres | 0 | 0 | — |
| refusals at the draw | 0 | 0 (a minim in the subject REMOVES verticals; it cannot make a canon less feasible) | — |

**Falsifiers (fixtures).** A `RhythmSource("canon")` draw over 200 rng seeds lands the minim share within
the class value ± 0.1 and never draws a value the window excludes; `inventions` yields the constants
(window, 4, 4) for every rng; a composed subject whose breath is a minim carries it in `durations` and
the head-cell restatement and ends-on-tonic predicates of Session 1 still hold; `cell_vocabulary` of a
subject with a minim contains cells whose duration ≥ 1/2; `countersubject_lines` of a solo pair is
empty; a schedule for a solo pair never draws `cs`.

**The one confirming compose.** The seven genres at C/1000. Then the harness. A genre that errors, a
draw that refuses, or a number that moves AGAINST its prediction is a **stop**: write the diagnosis into
§"Stops" below and report — no second compose on the same change, no knob.

**Gate.** Bob (blind, `.note` only) → Chaz; then the operator ranks A (master) against B (this stage) on
the four audition genres. Log; ask before commit.

### Stage A2 · The material — rests

**The change.** A subject may rest at its breath seam (sounding shorter than its inter-onset interval),
and the rest travels through the canon like every other property of the material: the cells carry it,
the images inherit it a lag later, the invariant re-derives it.

**Where the rest lives — the design decision (operator fork F1, recommendation below).** The pitch
model has no rest. The honest representation is a per-note SOUNDING length beside the IOI:
`WeaveLine.sounding: tuple[Fraction, ...] | None = None` (None = legato, today's meaning; else
0 < sounding[i] ≤ durations[i]), carried by `sliced` / `transposed` / `inverted` (`weave_line.transposed` deleted at the parts core's W, 2026-09-30: no caller). This is an additive
optional field on the weaver's geometry — every existing caller passes nothing and is byte-unchanged
(`canon_engine.md` §4.6's "nothing in `src/weave/` changes" was a statement about the weaver's
behaviour, which this keeps). The alternative — a canon-private parallel structure keyed to line indices
— was rejected: it must be sliced and re-based in step with every slice, a second geometry (L017).

**Build.**
1. `Subject.sounding` / `GeneratedSubjectPair.subject_sounding` (optional, default None;
   `_pair_from_subject` copies) / `WeaveLine.sounding` / `canon_engine.subject_line` passes it /
   `Generator` carries it through `append_cell` and `line()` / `canon_image.images` mints
   `Placed.duration = min(sounding, kept)` with the onset still from the IOI (R016 truncation applies to
   the sounding length) / the link note is legato / `canon_admit`, `cell_images`, `derivation_breaches`
   need no change beyond passing the line (they mint through `images`).
2. `RhythmSource("canon").draw_rest(rng, breath_cells)`: with probability = the class's 2-bar-window rest
   share (≈ 0.37 pooled), the breath note sounds `breath − rest`, the rest drawn from the class's
   rest-length share, clipped so the note still sounds ≥ 1/16. `inventions` never draws a rest.
3. Engraving: the writers already render a gap inside an active voice as a rest (`output/staff_layout.py`
   `hidden_rest_indices` — "a genuine rest in an active voice … is NOT hidden"; `NotatedNote.is_rest`).
   Confirm with a fixture through the existing notation path; do not touch the writers.

**Prediction.** Pair rest share 0.00 → 0.05–0.15 (band 0.04–0.20); staggered attacks rise again; the
dissonant-dyad share falls (a resting voice makes no dyad); `derivation_breaches` stays empty; 0 errors.
**Falsifiers.** A line with `sounding < durations` mints images with the shorter durations and unchanged
onsets; the invariant passes on them and REJECTS an image whose sounding was lengthened; a `sounding`
entry > its duration or ≤ 0 refuses at construction; `to_notes` durations equal the sounding lengths.
**Confirming compose / gate** as A1.

### Stage B · The shared harmonic plan — inferred at the beat, the bass on it, travel in the bass

**The change, in one sentence.** The pair is solved on voice-leading as today; the harmony it IMPLIES is
read off it per beat into the one `HarmonicGrid` the bass, the checker and the close all read; the
planned journey's tonicisations become applied dominants declared on that grid only where the pair does
not contradict them; the bass sounds them through the L025 spelling channel.

This is R-5 (*inferred harmony*) and Tier 4 §13/§14/§17 as written. It asks the PAIR for nothing — no
cost, no veto, no target — so brief §3(a) does not bite, and §3(b)/(c) are respected by construction: the
travel lives in the free bass (§11.9's own conclusion).

**Build.**
1. **`theory/harmony_infer.py` (new): `implied_root(notes, key) -> int`.** The ONE reader of "which
   diatonic triad do these sounding notes imply" — `canon_metrics.best_triad` hoisted and restricted to the
   seven diatonic triads of `key`, scoring by sounding-duration overlap, ties broken by the lowest
   on-beat note's degree if it roots a candidate, then by the previous slot's root (continuity).
   `canon_metrics` then reads it too (L017: one detector, two consumers). Fixtures: a C–E dyad with a
   G passing note reads I; a bare D–A reads ii; an empty window refuses; a chromatic rub is never read as
   a chord (only diatonic triads are candidates).
2. **`canon/canon_grid_infer.py` (Tier 4 §14): `infer_grid(...)`.** Windows of one BEAT over the body
   (`inferred_unit: beat` on the preset — a new `canon:` key, grammar §10.1; the genre's `harmonic_rhythm`
   stays what it is, it names the subject frame); per window the sounding pair notes → `implied_root` →
   a planner `Proto`; then the applied-dominant pass (3); the appended close's bars take the cadence
   protos the planner already builds (`harmonic_planner_cadence`); **no dominant-prep override on body
   slots** (the pair sounds what it sounds; a stamped V/V over a pair sounding F natural would declare a
   raise the pair contradicts); the planner's resolve pass mints the `HarmonicSlot`s (the B2 forced
   dominant — a degree-5 D slot resolving to T takes the true dominant — comes with it, so minor keys get
   their leading tone declared). Make `_resolve` and `_Proto` public in the planner (a rename, no
   behaviour); never copy them. Assert the grid tiles `[0, total)`.
3. **`canon/canon_grid_applied.py` (new): the journey's applied dominants, with the veto.** Read
   `plan_journey(...)` (the same call `canon_bass_plan.progression` makes today; the prelude vocabulary is
   what every genre uses — a canon vocabulary is a later mine, §7). Scale the phases onto the body as
   `progression` does (its L028 justification carries over: bars to bars). For each phase whose goal
   `tonicises` with `goal.key ≠ home`: a body slot whose inferred root is the degree of the goal's
   dominant root AND whose next slot's root is the goal degree (the applied dominant resolves — 85 % of
   Bach's bass chromatics resolve upward) AND whose raised pitch classes (`dominant_triad_pcs(goal.key)`
   minus the home scale) have NO natural form SOUNDING in the pair inside the slot window — becomes
   `secondary_target = goal.key`, `numeral_override = applied_dominant_numeral(from_key=home,
   incoming=goal.key)` (reuse the planner's: public since fingerprints W3, 2026-09-23, in
   `planner/harmonic_planner_seam_grade.py`; it was `harmonic_planner_seam._applied_dominant_numeral`).
   That last clause is the brief's escape hatch made a rule of construction:
   the bass alone can see the whole texture, so the bass alone declares. Non-tonicising phases declare
   nothing. Fixtures: a V-phase with a pair sounding D–A on the slot before a G slot declares V/V; the
   same with the pair sounding F in the slot declares nothing; a slot not followed by the goal declares
   nothing.
4. **The free bass on the grid (Tier 4 §13).** `canon_bass.solve_free_bass` takes the grid:
   `chord_tones_per_beat = chord_context_at_onsets(grid, key, onsets)`, `leading_tone_per_beat =
   leading_tone_context_at_onsets(grid, key, onsets)` (the checker's authorities), the motivic units'
   `figure_targets` anchored to the SLOT root at each unit's start; the alternating motivic/running
   texture (`mixed_grid`) is KEPT (operator-approved texture, "can I have both?"); `progression()` and its
   prelude-vocabulary import are deleted with the plan they served. Realisation: the diatonic MIDIs go
   through `spell_line(midis, onsets, grid)` — the L025 raise component — before `Placed` is built, so a
   declared raise SOUNDS; `to_notes` carries `local_key`. `chord_degrees_in_frame` gains
   `declared_only: bool = False` and the bass passes True: today the reader admits a degree a semitone
   BELOW a chord tone unconditionally (so degree 7 is a "chord tone" of a plain tonic — brief §4.9); with
   `declared_only` a lowered-by-one natural counts only when the slot declares that raise. Default False
   keeps every episode byte-identical; file a finding proposing to flip the default after measurement.
   `leading_tone_bonus` stays at its config value (brief §4.8 — not a knob).
5. **`build_spans` solves once and stores the solution (Tier 4 §17).** `PlanSpans.canon` and
   `FormalPlan.canon` (`CanonSolution | None`, default None) threaded through `formal_planner`;
   `canon_engine_model.build_spans` calls `solve_pair`, builds the inferred grid from `sol.placed`, returns
   both; `render_model_body` asserts `plan.canon` and renders from it (the render's re-solve goes). The
   draw's feasibility solve stays (L021: infeasibility is settled at the draw; `canon_admit.refusal` alone is trivially
   None at a 2-bar lag).
6. **Data.** The accompanied presets: `harmonic_grid: inferred`, `inferred_unit: beat`; the engine genres
   drop `ground:` (the refusal "ground without `ground:`" no longer applies; `inferred` needs none).
   `canon_bass_plan` keeps `mixed_grid` and `triad`.

**Prediction.**

| measurement | now (third_accompanied) | predicted | band |
|---|---|---|---|
| bass on-beat chord agreement, beat window | — (0.372 at the bar) | 0.65–0.90 | 0.647–0.924 |
| bass distinct pitches / span | 6 / 9 st | ≥ 12 / ≥ 18 st | 12–25 / 20–36 |
| bass chromatic pcs per bar | 0.000 | > 0 when the journey tonicises and the bass lands on a declared third | 0.156–1.50 |
| `chord_not_stated` warnings | several | fewer (the grid is the pair's own harmony) | — |
| errors (`unwarranted_chromatic` is an ERROR) | 0 | 0 — the declaration rule is the falsifiable gate | — |
| the strict pair | — | **byte-identical to Stage A2's** (B changes the grid and the bass only; a determinism check, not acceptance) | — |

**Falsifiers.** The fixtures of 1–3 above; a bass note on degree 4 under a declared V/V slot is spelled a
semitone up and the piece checker files no `unwarranted_chromatic`; the same note under an undeclared
slot is NOT raised; a grid built from a pair sounding I–V–I reads those numerals (Tier 4 §14's own
fixture); `render_model_body` refuses a plan without `canon`.

**Stops to expect and what each means.** Zero chromatic content after B is NOT a failure of B: it means
the veto declared nothing on this seed (the pair sounds the natural at every candidate slot) or the
bass never landed on a declared third — report both counts (declared slots; declared slots where the
bass sounded the third) and let Bob → Chaz → the operator judge. Do not reach for `leading_tone_bonus`,
a chord-tone weight, or a cost on the pair.

### Stage C · Fortspinnung — the `seq` cell family

**The change.** The vocabulary gains SEQUENCED cells: a head cell (a slice opening the subject, 2–5 notes)
restated at a fixed descending diatonic step, 2 or 3 times — `gesture_spin.sequence`'s verb on a
`WeaveLine` (Bach's ~1-beat motif at −2 semitones, several reps; `canon_engine.md` §2.3, memory of
2026-09-02). The span schedule draws the family `seq` like any other; the cost prefers a `seq` cell in a
`seq` span. Nothing asks the pair to prefer anything: a sequenced cell is one more candidate, gated
lazily like every candidate (brief §3(a) does not bite; brief §4.6's cost-term failure is not repeated).

**Build.** `canon/canon_vocab_seq.py` (new): `sequenced(cell, step, reps) -> WeaveLine` (degrees and
pitch levels of restatement r shifted by `−step·r`, durations kept, name `S[0:4]~seq(-1x3)`);
`cell_vocabulary(..., sequences=CANON_SEQUENCE_SHAPES)` appends them for every head cell, the run cap
applied to the concatenation; `cell_family` reads `~seq` → `"seq"`; `CELL_FAMILIES` and
`CANON_CELL_FAMILIES` gain `seq` (one weight to start; ear-tunable data); the family filter of A1.4 keeps
a bare-2-voice canon honest. `CANON_SEQUENCE_SHAPES = ((1, 2), (1, 3), (2, 2))` — the DESCENT magnitude, since `sequenced` asserts `step >= 1` and applies it as `-step*r`; the minted names read the shift's own sign (`~seq(-1x3)`) — in
`constants_canon` (an alphabet, like the link steps).

**Prediction.** `sequenced_shapes` at cell width (the harness, `w=4/5`) rises above the current 7/3 on
the audition seed with at least one `seq` cell placed; repeated-figure coverage stays in band (a
transposed restatement is not a `(pitch, duration)` repeat); solve nodes within budget (the domain grows
by tens of candidates per span); 0 errors. **Falsifiers.** A `seq` cell's images pass the invariant; a
span drawn `seq` orders a `seq` cell cheapest when soft counts tie (the existing
`check_span_family_changes_which_cell_is_cheapest` pattern); no `seq` cell exceeds the run cap.
**Gate** as A1; Bob is asked specifically whether the idea returns.

---

## 5 · Method (binding on the implementing session)

1. **One stage per session** unless the operator says otherwise. Read §4's stage, then the Tier 4
   contracts, then the code the contract names — in that order.
2. **Predict before you compose.** Fill the stage's prediction table with numbers before the first
   compose. The compose is a confirmation, not an experiment.
3. **One confirming compose** per genre in the audition set (plus the bare genres for 0-error). Run the
   Stage-0 harness on each. Then STOP composing.
4. **A surprise is a full stop** — a refusal, an error, a number moving against its prediction, or a
   follow-on fault. Write the diagnosis into a `## Stops` section appended to this document (what, the
   number, the suspected root, what it touches) and report to the operator. Never a second compose on the
   same change; never a weight, cost, cap, band, clamp or budget to move a number.
5. **Bob → Chaz**, in that order, never mixed. Bob reads the `.note` blind. Then the operator's ear ranks.
6. **Targeted tests only, at the gate** (E009): `tests/canon_*`, `tests/counterpoint/gesture_*`, the new
   fixtures. Never the full suite.
7. **Log** (`.venv\Scripts\python.exe workflow\tools\log.py "…"`, body on stdin) and **ask before commit**.
   The outstanding list is empty at the commit gate (way_of_working § *When you find an issue*).
8. **Doc drift in the same commit**: §9 below.

---

## 6 · Are some subjects impossible for a canon? (operator's question, 2026-09-04)

Yes — and the engine already treats it as a fact to REFUSE on, never to bend around (L021):

- A strict canon needs the subject to be consonant with its own image at the canon's (delay, interval,
  inversion) wherever the two overlap — the operator's *"stricter than stretto"*. `canon_admit.refusal`
  tests exactly that on the subject's own span at the draw, and names the refusal. At the engine's
  presets (a 2-bar subject at a 2-bar lag) the images do not overlap, so it returns None and
  the burden moves to the CONTINUATION: the solver must find cells that are gate-clean against the images
  of what the leader already played. When no continuation exists within the node budget the solve
  returns `None` and the draw moves to the next subject, up to 40 times, then refuses naming the fix.
- What makes a subject hard: dense unbroken sixteenths (many verticals to satisfy, few gate-clean
  continuations — the 2026-09-02 memory: a one-bar octave echo of dense prize material is near-
  unsatisfiable, a simple hand subject solves in 43 nodes); a mirror map with a contour whose inversion
  runs parallel to itself; an octave/unison map with a subject that cannot be re-tiled consonantly
  against itself. What makes one easy: long values and rests — fewer verticals. **Stages A1/A2 therefore
  make canons MORE feasible, not less; a refusal after them is a surprise (stop and analyse), not a
  budget to raise.**
- Bach's answer is the engine's: state the subject verbatim, then COMPOSE the continuation under the
  constraint (`canon_engine.md` §1.4, §8). A subject is "impossible" only when its own entry against
  itself is illegal, or when no continuation exists — and then it is not this canon's subject. The sg
  design already anticipates recording `canon_admits` per preset as a measured capability of product A
  (§4.1); when Stage A lands, the refusal rate per genre is a number the harness should print.

---

## 7 · What this does not address (stated, not hidden)

- **The pair's own modulation** (`key_plan: journey` on the strict pair): parked by ruling; it depends on
  whether the lock may GIVE at a cadence as Bach's tonal locks do (§11.3 as narrowed by §11.7, Goldberg 27
  modulating as a bare pair). The operator's to rule; nothing here depends on it.
- **Rests beyond the breath seam** and **chromatic passing notes in the bass** (a figural warrant the
  checker already grants) — later, corpus-first.
- **Register / apex** (the dux arch): §11.7 forbids loosening it; Bob's "corridors" wait for a register
  design, not a knob. *(The SEATING half of that parked item is no longer parked: #0354 landed
  2026-09-05 — the keyboard gate is the instrument's compass and the seat is the preset's own map. The
  dux ARCH and the apex are untouched, and #0355 leaves an inverted image still probed by level.)*
- **The close**: R-10's `follower_completes` (the lock holds to the end, the bass carries the cadence
  over the inferred grid's cadence slot, §7.1) is ruled and unbuilt and needs a cadence-engine seam of its
  own; #0352 (the 2-voice hammered final) is filed. Stage B's inferred grid is its prerequisite.
- **A canon journey vocabulary**: `plan_journey` reads the prelude mine; a canon slice for
  `mine_prelude_journey.py` needs the Goldberg canons staged as a slice (the banalyser). Later.
- **The minor-key leading tone in the strict pair**: `canon_image` mints a minor home key on the natural
  minor lattice and the subject's melodic alteration is not carried into the `WeaveLine`; observed in
  the code, not confirmed by a compose — confirm and file if real.

---

## 8 · Do not (consolidated; each is a measured failure or a ruling)

- Anything in `canon_breathing_brief.md` §4 (ten approaches) — in particular no chord-tone cost or veto on
  the pair (§4.1–§4.5), no Fortspinnung as a cost term (§4.6), no new draw on the schedule's RNG stream
  (§4.7), no `leading_tone_bonus` (§4.8), no `chord_degrees_in_frame` as a target without `declared_only`
  (§4.9).
- The eighth-base currency slice (S3, reverted): the corpus base IS a sixteenth in 8 of 13 canons.
- Augmentation to slow the surface ("papering over", operator 2026-09-03).
- Loosening `_DUX_ARCH_SPAN`, raising `node_budget`, widening `_STEPS`, or any solver weight. (The
  2026-09-05 adjacent-neighbour re-scoping is NOT an exception to this: it changes which voices a
  register term is measured AGAINST, and leaves every configured value -- the critical, tight, ideal
  and wide bands, the ceiling, the crossing weights -- exactly as it found them. Scope of measurement
  is design; the value of a term is the knob this list forbids.)
- A key journey on the strict pair (parked; the seam).
- Any post-render pass that shortens, rests, spells or moves a note (D008). Rests are composed in the
  material (A2); accidentals are spelled from the grid at realisation (B4).
- Editing the shipped `canon` genre or its v1 lock path (R-1).
- Filing a finding for a defect in the work at hand; it goes on the outstanding list and is fixed at the
  next clean state (way_of_working).

---

## 9 · Documents to update in the landing commits

`canon_engine.md` (an §11.10 as-built per stage; §8 "Rhythm is the cell's own" gains the rest; §5.1 and
§11.1's bass description); `canon_engine_specs.md` (fold each `canon_breathing_specs.md` section into the
§ it names; STATUS line); `sg_engaging_subjects_solution.md` §4.4/§4.5/§8 fork 6 (built), §9 (rests no
longer out of scope after A2); `subject_gesture_first.md` §11; `grammar.md` (`subject_rhythm_source`,
`inferred_unit`, `intricacy` on the canon genres); `data/canon/presets/_readme.md`; `src/canon/_readme.md`;
`data/mined/_corpus/_readme.md` (the canon rhythm table); `canon_engine_specs.md` §11 and §21 and
`src/canon/_readme.md` again for #0354's compass/seat split; finding #0349 (an Update per stage; the "8th
base" correction); `workflow/todo.md` § *Canon needs a subject stricter than stretto* (§6 above);
`canon_breathing_brief.md` STATUS (superseded by this document for direction, kept as the failure log).
Where a stage touches the episode solver rather than the canon subsystem, add
`docs/Tier4_Specs/episode_solver.md` (HC2 and the spacing / crossing cost sections),
`docs/Tier3_Design/nvoice_readiness.md` R5.1 (what survives of the frozen multi-voice fold) and
`docs/Tier3_Design/nvoice_checker_rules.md` §3 (so the solver's adjacent-neighbour MEASUREMENT is not
read as the operator-gated adjacent-pair CHECKER rule, which stays un-reinstated).

---

## 10 · Forks for the operator (proceed on the recommendation unless ruled otherwise)

| | Fork | Recommendation |
|---|---|---|
| F1 | Where a rest lives (A2) | `WeaveLine.sounding`, an additive optional field |
| F2 | `intricacy: solo` as the default of the seven engine genres (A1) | yes; the shipped `canon` genre keeps the library |
| F3 | The inference unit | the beat (`inferred_unit: beat`), the corpus fact |
| F4 | `chord_degrees_in_frame` over-admission | additive `declared_only` now; a finding to flip the default after measuring the episodes |
| F5 | The dominant-prep override on inferred body slots | none (the pair sounds what it sounds; the appended close keeps its cadence protos) |
| F6 | The `seq` alphabet and weight | `((-1,2), (-1,3), (-2,2))`, one `seq` weight in `CANON_CELL_FAMILIES`; the ear tunes |

## Stops

*(appended by the implementing session when a hard stop fires — see §5.4)*

### Stop 1 — Stage B moved the GRID but not the BASS (2026-09-05, the confirming compose)

Everything was built (Stages 0, A1, A2, B, C) and one confirming compose was run over the seven
engine genres at `--home-key C --seed 1000`. **Every genre composes 0-error**, so E010 is met and
the material stages did what they were predicted to do. Two of Stage B's prediction rows did not
move, and the causes are structural rather than a matter of degree, so no second compose was run and
no weight, cap, budget or band was touched (§8).

**A1/A2, all seven genres at C/1000** (leader voice; §2.2's "now" column where it has one):

| genre | body | longest IOI (was) | rest share (was) | IOI ≥ 1/4 (was) | stagger (was) | errors |
|---|---|---|---|---|---|---|
| `canon_engine` | 8 | **1/2** (1/2, 1) | **0.042** (0.000–0.007) | 0.088 (0.08–0.12) | 0.505 (0.44) | 0 |
| `canon_third_accompanied` | 16 | **1/4** (**1/4**) | **0.000** (0.000) | 0.070 (0.09) | 0.345 (0.40) | 0 |
| `canon_fifth_accompanied` | 8 | **1/2** (1/2, 1) | 0.000 (≤ 0.007) | 0.056 (0.06–0.08) | 0.579 (0.52) | 0 |
| `canon_contrary_accompanied` | 16 | **1/2** (**1/4**) | **0.083** (0.018) | 0.050 (0.02–0.03) | **0.477** (0.30) | 0 |
| `canon_third` (bare) | 16 | **1/2** (**1/4**) | **0.054** (0.000) | 0.048 (0.04) | **0.502** (0.43) | 0 |
| `canon_fifth` (bare) | 8 | **1/2** (—) | **0.042** (—) | 0.033 (—) | 0.500 (—) | 0 |
| `canon_contrary` (bare) | 16 | **1/2** (—) | **0.036** (—) | 0.027 (—) | 0.464 (—) | 0 |

**Six of seven genres now hold at least a minim, five of seven rest inside the Bach band
(0.04–0.20), and every one composes 0-error with no refusal at the draw.** The crotchet ceiling and
the zero rest share — the two things Bob was describing — are gone from the engine as a whole.

**But the gain is per-SUBJECT stochastic, and `canon_third_accompanied` is the genre it missed on.**
The window is drawn once per subject: P(minim window) = 0.365 and P(rest) = 0.346, so a given seed
has a ~41 % chance of drawing neither. Seed 1000 on that genre drew a crotchet window and no rest,
so it reads longest **1/4** and rest **0.000** — unchanged — and its stagger fell 0.40 → 0.345.
That genre is the one every §2.2 and §11.9 baseline was measured on, so the design's whole
before/after comparison lands on the single draw where nothing happened.

This is not a failure of the mechanism (six other genres show it working on the same code and the
same seed); it is that **a per-subject draw cannot be judged on one subject per genre**, which the
prediction table implicitly assumed it could. The A1 falsifier that is stated over a POPULATION —
100 draws: 24.3 % of subjects hold longer than a crotchet, 30.0 % rest, against 0 % and 0 % on the
invention grammar — passes.

`IOI ≥ 1/4` reaches 0.027–0.088 against a predicted 0.10–0.20: the same arithmetic as the corrected
A1 row above. Only the seam breath and the close arrival are drawn long, two notes out of ~17, so
the share cannot reach that band while the head and the spin draw at the mined figure currencies.

**What did NOT move (Stage B), and why.**

*The grid itself works.* `canon_contrary_accompanied`'s inferred grid is **68 beat slots** over a
16-bar body plus the close, carrying **seven distinct numerals** — I 20, vi 17, IV 14, iii 8, ii 5,
V 3, vii 1 — in place of a `[1, 4, 5, 1]` ground the piece contradicted. `chord_not_stated` warnings
fell to 3–10 per piece. That half of R-5 is done.

*Zero applied dominants were declared, and the veto is not the reason.* The planned journey at
seed 1000 in C is `I (13 bars) → V/G tonicising (5) → I (13)`, so a tonicising phase exists and
scales onto body time `[6.71, 9.29)` — about ten beat slots. A declaration additionally requires,
inside those ten, a slot whose inferred root is **degree 2** immediately followed by one whose root
is **degree 5**. Over the whole body ii occurs 5 times and V 3 times, and no ii→V adjacency falls in
the window. **The veto never ran; there was no candidate to veto.** So the declaration rule as
specified (§4 B.3) is conditioned on an adjacency the pair's own harmony produces only by luck —
`_pair_contradicts` is sound and untested in anger.

*The free bass did not widen, and that has a cause the design did not name.* Predicted ≥ 12 distinct
pitches and ≥ 18 semitones; measured **8 pitches / 12 semitones** (`canon_contrary_accompanied`) and
**6 / 8** (`canon_fifth_accompanied`), against §2.2's 6 / 9. The grid it harmonises is now varied,
but `canon_bass` derives the solver's pitch-level bounds from the FIGURE TARGETS themselves —
`pl_low = min(set_figs + [0]) - 2`, `pl_high = max(set_figs + [0]) + 2` — so the bass's whole
register is its own targets' span plus two diatonic steps either side, however varied the harmony
under it. `_root_pos` further seats each root in the octave NEAREST `bass_base0`, which keeps the
targets inside a few steps by construction. **Stage B changed WHAT the targets are; it did not
change what BOUNDS them, and the bound is what the 12-semitone span is.** *(SUPERSEDED TWICE. Stop 3
measured the bound to be non-binding -- the cost put the bass where it sat. Stop 4 then measured the
register COST to be non-binding either: what decides this line is the figure target at 5.0 per step
and the octave-nearest seat that places it. Read this as the first of three candidate causes.)* Chromatic content is
0.000 as a consequence of the paragraph above, which §4's "Stops to expect" explicitly allows.

**Not proposed here** (§8 governs, and this is the operator's ruling to make): widening `pl_low` /
`pl_high`, relaxing the ii→V adjacency, or reaching for `leading_tone_bonus`. The two roots named
above are what a next session would have to answer.

### Stop 2 — the solve is one to two orders of magnitude slower than §11.8 measured

The 16-bar-body presets (`third_above`, `third_accompanied`, `contrary`, `contrary_accompanied`)
took tens of minutes each where §11.3 measured `canon_third` at 27 s and `canon_contrary` at 89 s,
and §11.8 measured a whole body in 21 nodes. All of them still complete and all are 0-error, so this
is a cost regression, not a correctness one — but `CANON_SOLVER_DEFAULTS`' own justification ("2000
caps a hopeless one at ~3 minutes") no longer holds, and a refusal would now take far longer than
the draw's 40 attempts were budgeted for.

Measured cause, on the audition material: a node costs **~0.9 s at a 78-cell vocabulary and ~4.6 s
at a 130-cell one**, against the ~100 ms §11.7 assumed. `span_candidates` mints every candidate's
images and measures its true soft counts, so the per-node cost is linear in the vocabulary, and a
COMPOSED product-A subject is longer than a library prize (up to 20 notes against 18–19), which is
quadratic in slices. **The `seq` family is NOT the cause** — removing the sequenced cells leaves the
per-node cost unchanged (55.0 s vs 54.4 s over 60 nodes).

No fix attempted: the design forbids touching the budget (§8), and whether the answer is a cheaper
candidate ordering, a narrower vocabulary or a longer wall-clock allowance is a design decision.

**RESOLVED 2026-09-05 (operator ruled the cheaper ordering, P3 + P3b).** Three roots, none of them
the budget, and every fix verified by recomposing and diffing the `.note` — byte-identical on every
genre with a trustworthy baseline, which is a determinism check and not a golden compare (E008).

1. **The ordering is lazy.** `candidate_bound` is the cost less its clash term and so a lower bound
   on it, and `canon_span_order.ordered_candidates` yields under that bound in the full sort's exact
   order, evaluating only what the bound forces open. A node that takes its first clean candidate no
   longer mints the whole domain.
2. **The mint is cached** per (line, contour offset, voice, local keys) per solve
   (`canon_image_cache`). *Keyed on the LINE, and that mattered*: a link-padded candidate is named
   for its cell and its link's STEP, but the link note lasts the room left in the span, so one name
   is two different lines at two span budgets. Keying on the name served one of them the other's
   durations and composed a different canon — caught by the byte-identity check on `canon_contrary`,
   which diverged from bar 10.
3. **The soft-count walk was the real hot loop** (P3b, found in the debugger *after* 1 and 2 landed).
   `soft_counts` scanned the whole fixed list twice for every note of every candidate. It now reads
   an indexed `VerticalWindow` by bisect, both counts share one narrowing, and notes pass through the
   `Vertical` protocol so no `Note` is built per candidate.

Measured: the six healthy genres compose in **7–14 s**. The bound's ceiling is
`w_arch * _DUX_ARCH_SPAN + w_fidelity` = **1.85** against a clash weight of 1.0, so laziness prunes
nothing at a node whose cheapest candidate already carries two clashes — it helps material that
breathes, and dense material still measures its whole domain. That is why `canon_engine` stayed slow
until its own root was found: `octave_accompanied` declared no `max_fast_run`, whose absent value was
0 = OFF, which disabled the draw's dense-subject filter, the candidate breathing filter and the
vocabulary run cap together. The operator ruled it onto 4 with its siblings and it went from never
completing to **8 s**; the general rule is now **L031** (a default may not select a disabling value)
with `max_fast_run` required of every preset, and its D003 corollary is `canon_progress` — the draw
reports every attempt, its rejection reason and its effective configuration, *while it runs*, because
the trace is serialised only when a compose ends and a grinding draw used to write nothing at all.

Not resolved by this: `canon_third_accompanied`, whose pair was seated by
`canon_compass._keyboard_bands` an octave apart under a rule written for the OCTAVE canon (finding
#0354). It is a register-seating problem, §7's parked work, and it is why the ear gate ran on three of
the four audition genres.

**RESOLVED 2026-09-05 (#0354, its own session).** Not a collision — a cage. The two authored bands
intersect in 14 semitones for the third against 18 for the octave, and the subject already occupies 10
to 15 of it, so nearly every candidate failed the RANGE gate and the search visited its whole domain at
every node; the octave canon lived in the same cage with two more semitones of slack, which is why it
composed and the third did not. One function was choosing the SEAT (a register plan, which belongs to
the tessitura anchor) and defining the GATE's range (which on a keyboard is the whole instrument —
`Scoring.voice_compass` already unions the two hands for the render), and applying one authored octave
where the preset's map already states the interval. Split in two: `notional_compass` gates in the
instrument's compass read off the render's own `Scoring`, `seat_centres` seats the upper image voice on
the tessitura anchor and transports every other by its own map. `canon_third_accompanied` now composes
in **12 s at 81 nodes, 0 errors** (it never completed before); `canon_engine` is byte-identical (same
seats, same 32 nodes, same placed notes); all seven engine canons are 0-error in 7–14 s. **The ear gate
runs on four of four.** Two findings were filed off it: #0355 (an inverted image is seated against a
line it never sounds — pre-existing, and the old bands were hiding it) and #0356 (the presets' declared
`crossing_exempt` never reaches the checker, so the pair's now-real crossings read as unplanned --
since fixed: the declaration rides the spec to the plan and is exempted PAIR-SCOPED over the body
spans, so the images go silent and the composed free bass does not).

### Stop 3 - Problem 2 built as ruled, and the bass did not move at all (2026-09-05)

Both parts of the Problem-2 ruling are built and both execute. The three accompanied genres compose
0-error in 7-14 s, and every one of their `.note` files is **byte-identical to the run before the
change**. The prediction (distinct pitches 6 -> 12, span 9 -> 18 semitones) is not merely missed; the
measurement does not move by one pitch.

| genre | distinct pitches | span (semitones) | predicted |
|---|---|---|---|
| `canon_engine` | 5 -> **5** | 6 -> **6** | 12 / 18 |
| `canon_fifth_accompanied` | 6 -> **6** | 8 -> **8** | 12 / 18 |
| `canon_contrary_accompanied` | 8 -> **8** | 12 -> **12** | 12 / 18 |

**The change is not inert; the mechanism is.** Probed directly: `_compass_levels(band=(36, 72),
base0=14)` returns `(0, 21)` where the figure-target derivation gave about `(-5, +7)` -- the solve
range is three times wider. And `_root_pos` does follow its new per-unit target. Two separate
reasons neither reaches the notes:

1. **The old bound was never binding.** The bass sits where the COST puts it -- the spacing cost
   against the two frozen `is_above` neighbours, plus the figure targets -- and `pl_low`/`pl_high`
   merely coincided with where the cost already wanted the line. *(Half superseded by Stop 4: the
   spacing cost is no longer charged by both neighbours, and removing the far charge moved the line
   by 1-2 semitones. Of the two terms this sentence names it is the FIGURE TARGETS that decide.)* Widening a bound the optimum never
   touched changes nothing by construction. Stop 1 read the narrow range as the CAUSE of the narrow
   bass; it was a symptom of the same cost, measured on the same notes.
2. **The per-unit seat is quantised to the octave.** `_root_pos` chooses among OCTAVES, and
   `_DUX_ARCH_SPAN` = 7 keeps the pair within +-7 diatonic steps, so "an octave below the lower
   strict voice" varies by well under an octave over a body. Measured: a target sweeping midi 43 to
   52 selects the same position 21 throughout. The statements DO now follow the texture; the texture
   does not move far enough for an octave-granular seat to notice.

**What this says about the remedy, stated and not acted on.** The free bass's register is decided by
the cost, not by its bounds and not by the octave its targets are seated in. Moving it therefore
needs either a register TRAJECTORY the plan supplies to the support voice, or figure targets that
differ by more than an octave -- which an octave-nearest seat cannot express whatever it is anchored
to. Both are design decisions and both are the register-authority work section 7 parks. *(A THIRD
remedy was found and taken -- re-scoping the register facts to the ADJACENT neighbour, Stop 4 -- which
this paragraph's "decided by the cost" wrongly forecloses. It was built and it is not enough; the
measurement in Stop 4 puts the SECOND of the two remedies above, the octave-nearest seat, at the
centre.)* The ruling
anticipated a residual gap to Bach's 20-36 belonging to that design; the measurement says the gap is
not residual, it is the whole distance.

No second fix was attempted and nothing was reached for -- no weight, no band, no arch, no
`leading_tone_bonus` (section 8). The built change is byte-identical, so it is neutral to keep or to
revert; it is left in place only because it removes the figure-target-derived bound this stop names
as a false root, and because a register design would have to remove it anyway. That is the
operator's call.

### Stop 4 - Problem 2, the ADJACENCY ruling: built exactly as specced, and the bass moved by 1-2 semitones (2026-09-05)

The ruling is built, verified, 0-error and byte-identical everywhere it promised to be. Its
PREDICTION is not met, and the probe that motivated it does not reproduce on the tree it was
measured against. No second fix was attempted (operator standing instruction).

**What was built.** `episode.solver_adjacency.adjacent_neighbours`: per grid position, among the frozen
neighbours flagged above take the one whose realised level (`pl + reg_off`) is lowest, among those
flagged below the highest; the spacing cost, the hard spacing ceiling (HC2) and the voice-crossing
cost are measured against those two only. Pitch-class facts keep the full fold. Ties take the
earlier tuple position. Every configured value is untouched. Fixtures
`CheckAdjacentNeighbourSelection` / `CheckRegisterFactsUseTheAdjacentNeighbourOnly` in
`tests/episode_solver_test.py`; the ceiling fixture is infeasible under the old fold and solves under
the new one, so it is falsifiable, and both classes hold the guard that one neighbour per side stays
charged.

**Everything the ruling said would not move did not move.** Six canon genres at `--home-key C --seed
1000`, all **0 errors**: `canon_third` / `canon_fifth` / `canon_contrary` are byte-identical `.note`;
on the three accompanied genres the strict PAIR is byte-identical and only the bass track differs.
417 targeted tests pass; lawcheck reports no new violation on the changed files (the one L028 hit in
`solver_path.py` is the pre-existing `(up_d - lo_d) % 7` site, present at HEAD).

*A baseline note that cost a false alarm and is worth recording: the `gate/` outputs are NOT a valid
baseline for this change -- `canon_admit.py`, `canon_engine.py`, `canon_image.py` and
`canon_compass.py` were edited after that run, and `canon_fifth_accompanied`'s draw stream differs
because of it. The baseline used here is the same working tree with `adjacent_neighbours` forced to
all-True, which is the old fold exactly.*

**The prediction.** Distinct pitches 6 -> at least 10-12; span 6-12 semitones -> 15-20. Body window,
`tools/canon_measure.py`:

| genre | distinct pitches | span (semitones) | predicted |
|---|---|---|---|
| `canon_engine` | 5 -> **6** | 6 -> **8** | 10-12 / 15-20 |
| `canon_fifth_accompanied` | 7 -> **7** | 11 -> **11** | 10-12 / 15-20 |
| `canon_contrary_accompanied` | 8 -> **7** | 12 -> **10** | 10-12 / 15-20 |

One genre moved two semitones; one did not move; one got NARROWER.

**The probe does not reproduce, and that is the finding.** Recomputing the ruling's own measurement --
the spacing cost the chosen path pays against each canonic voice, in the solver's diatonic-step frame
with `solver_config.yaml`'s bands -- over the whole piece:

| | vs LOWER (adjacent) | vs UPPER (far) | far voice's share |
|---|---|---|---|
| `canon_engine` baseline | 176 | 198 | 53 % |
| `canon_fifth_accompanied` baseline | 237 | 91 | 28 % |
| `canon_contrary_accompanied` baseline | 292 | 158 | 35 % |

The ruling measured 426 against the upper and 24 against the lower on `canon_engine` -- 95-96 % --
and a bass sitting 7-13 steps under the leader, comfortably inside the free band and dragged upward
off it by the far well. The tree measures roughly half, and the opposite distribution: **16 of 43
bass notes sit 4-6 (or fewer) diatonic steps under the ADJACENT voice, in the tight or critical band,
paying 10-45 apiece to be there** (`canon_fifth_accompanied` 22 of 43, `canon_contrary_accompanied`
42 of 97). The bass is not pinned at a fixed offset by a distant well pulling it up; it is pinned
ABOVE its own free zone, paying the adjacent voice's own cost to stay. Releasing the far voice
therefore removes cost the path was paying but not the term that DECIDES it -- `canon_engine`'s
adjacent-voice cost falls 176 -> 154 and three more notes land in the ideal 7-14 band, which is the
whole of the effect.

**What decides it, read from the code, not inferred.** `canon_bass_plan.mixed_grid` alternates units:
odd units state the subject and give every note a `figure_target`, pulled at `figure_target_cost` =
**5.0 per diatonic step** -- the strongest term in this solve, above every spacing band. `_root_pos`
seats each statement's root in the octave NEAREST `unit_target` = the lower strict voice less an
octave, i.e. at 7 diatonic steps: the TOP EDGE of the free band. The subject's own rising contour then
carries the statement above that edge, into the tight band, and pays for it. The running units carry
no figure target and are pulled by `contour_cost_per_step` = 1.5 toward an arch computed over the
whole compass -- also upward, since the compass midpoint is above the bass's seat. Neither term is a
register fact, so the ruling could not reach either.

**Three probes, three terms, none of them binding.** Stop 1 named the pitch-level BOUND; Stop 3
refuted that and named the spacing COST; this stop refutes that and names the FIGURE TARGET and the
octave-nearest seat that places it. The pattern is worth stating because it will otherwise repeat: a
term can carry a large share of a path's cost and still not be what selects the path, and a probe
that measures only cost SHARE cannot tell the two apart. The next probe should measure what the
optimum does when a term is removed, which is what this stop finally did.

**Nothing was reached for**: no weight, no band, no arch, no budget, no `leading_tone_bonus`
(section 8). The built change is not neutral this time -- it changes three pieces -- so keeping or
reverting it is a real decision and it is the operator's:

- **Keep.** It is a genuine defect fix on its own terms: a voice was priced on a gap it does not
  stand in, and the 21-step ceiling was applied across a voice between it and its neighbour, which
  would have bounded any register design built on top. It is spec'd, tested, 0-error, and two of the
  three pieces are the same or slightly wider.
- **Revert.** `canon_contrary_accompanied` narrows (8 -> 7 distinct, 12 -> 10 st), and the ear has
  not heard any of the three. Nothing else in the tree depends on it.

**The open question for the next session** is not another cost re-scoping. It is whether the free
bass's motivic statements should be seated by an octave-nearest rule at all, and if not, what supplies
their register -- section 7's parked register-authority work, now with a measurement pointing straight
at it.

---

## Scope ruling (operator, 2026-09-05)

> **Note (2026-12-07):** superseded in part. The genres below were consolidated into
> `data/genres/canon.yaml` on 2026-11-20, leaving `octave_accompanied` and `contrary_accompanied`;
> canons were reopened on 2026-11-24 and both variants now plan a key journey and size their bodies
> from it (`canon_engine.md` §11.14). The cut to `canon_grid_applied` and to the bass's register
> trajectory stands.

*"We've been on this for 2 days now, the canon journey was too ambitious. How about discarding the
hard parts and supplying less varieties of canon?"* Ruled on the recommendation below, and landed.

**Cut the ambition, not the rows.** Fewer canon varieties would have saved almost nothing: the seven
genres are data rows on one engine, and every hard part of the two days lived in the shared machinery
— harmonic travel under a strict pair, the free bass's register, the node cost. None was caused by an
interval or an inversion.

**Dropped, not parked.**

- Harmonic travel for canons: the journey's applied dominants on the inferred grid
  (`canon_grid_applied`, deleted — Stop 1 measured it declaring nothing on a pair that sounds the whole
  key), the seventh/flat-side channel, a canon journey vocabulary. The inferred grid stays in the home
  key; the bass follows it (functional harmony, no travel). §4 Stage B.3 and Tier 4 S3.3 are the record
  of what was built and why it could not fire.
- The free bass's register trajectory. Of the Problem-2 changes, the adjacency rule for register
  facts (Stop 4) is KEPT — a voice was being priced on a gap it does not stand in, and the 21-step
  ceiling was applied across an intervening voice — and the two inert ones are REVERTED: the
  compass-wide solve range (it framed the solver's contour arch in the pair's register) and the
  per-unit octave-nearest seat (it selects the same octave as the anchor). The bass keeps its anchor
  and its figure-target frame; its span stays short of Bach's 20–36 semitones, stated not worked.
- Tuning the bare two-voice canons. They keep composing as R-5's special case; they leave the audition
  set.

**Length back to the corpus.** Every preset runs the default four lag-cycles, an 8-bar body. The
16-bar bodies existed only so a journey's phases could exceed the lag (§11.3). Bach's own short canons,
the fourteen on the Goldberg ground, run 9 to 13 bars in one key; the corpus median for a canon
movement is 13 bars; at that length a single key with a cadence is idiomatic and the "no journey"
complaint mostly dissolves.

**Kept.** The span schedule; the accompanied texture on all four intervals; the composed subject with
its mined window, breath and rest (Stages 0/A1/A2 — the ear's first complaint); the inferred grid in
the home key with the bass solved and spelled against it (Stage B without B.3); the `seq` family
(Stage C); the #0354 reseat; the adjacency rule.

**The product.** Four genres — `canon_engine`, `canon_third_accompanied`, `canon_fifth_accompanied`,
`canon_contrary_accompanied` — short, breathing, in one key, gated by ear on the shortened bodies and
on a seed whose subject drew a hold and a rest (Problem 4's instrument).

**For later, not now.** The engine composes the pair first and infers the harmony afterwards; Bach
composed every accompanied canon we measured over a given bass skeleton, so the harmony existed before
the pair. That is the cantus row `canon_engine.md` §3.4 already holds and R-8 already rules mined. If
travel is ever wanted back, it comes from there, as a design pass of its own, replacing the inferred
grid rather than extending it.
