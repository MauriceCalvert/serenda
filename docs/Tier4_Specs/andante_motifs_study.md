<!-- Provenance: this is a STUDY of external prior art -- the andante/motifs
fugue system at D:/projects/Barok/barok/source/andante/motifs -- captured by a
fan-out agent survey (2026-07-18). It documents andante's mature, beat-strength-
aware stretto criterion and selection, which informed serenda's subject_stretto.py
(the stretto-delay criterion). Reference material, not a serenda contract. -->

# andante/motifs — study dossier

## 1. Architecture map

andante composes fugue subjects by **enumerating thousands of candidate subjects, hard-gating on stretto viability, then ranking the survivors on an aesthetic score with a tightness tiebreak**. The stretto gate is the mature prior art the operator remembers. It exists in **two parallel implementations** using different pitch spaces, both beat-strength-aware; the *live production* gate is the semitone one (mirrored on GPU), while the *docs* and a diatonic sibling state a mod-7 form. Everything downstream (answer, countersubject, transforms, episodes) works in **0-indexed diatonic degrees + `Fraction`/float whole-note durations** — close to serenda — and converts to MIDI only for the consonance math.

- **`subject_gen/planned_selector.py`** — LIVE selector: plan → rhythm → pitch → contour filter → **stretto gate** → aesthetic gate → rank → diversity pick.
- **`motifs/stretto_constraints.py`** — LIVE consonance criterion (CPU reference): beat-strength check-points + **semitone-space** `evaluate_offset` with dissonance-cost + quality gate. `subject_gen/stretto_gpu.py` is its vectorised mirror (used in selection).
- **`motifs/stretto_analyser.py`** — sibling **diatonic mod-7** stretto checker, `Fraction` time; its data model matches serenda 1:1 but its gate is weaker (lets a weak-beat 7th through).
- **`subject_gen/scoring.py`** — aesthetic `score_subject()` (0–12.5) + diversity feature vector.
- **`motifs/countersubject_generator.py`** — CP-SAT invertible-counterpoint generator; contains a clean **solver-free `verify_countersubject`** (diatonic beat-strength gate) worth mining.
- **`motifs/answer_generator.py`**, **`thematic_transform.py`**, **`catalogue.py`/`fragment_catalogue.py`**, **`extract_kernels.py`/`episode_kernel.py`/`episode_dialogue.py`** — tonal answer, the five motivic transforms, fragment/kernel libraries, and two-voice episode assembly (later prior art).
- **Docs** — `subject_generator_rules.md` (rules 39–41 = the stretto gate), `rules.md` (§7 gate + author's scorer self-critique), `STRATEGY_CHEATSHEET.md` (subject base constraints). Frozen `.subject`/`.fugue` corpora carry pre-scored stretto tables.
- **Constants** — `shared/constants.py` (`CONSONANT_INTERVALS`, `STRETTO_MIN_QUALITY`, `TRITONE_SEMITONES`, …); `subject_gen/constants.py` (`MIN_STRETTO_OFFSETS`, `X2_TICKS_PER_WHOLE`, …).

---

## 2. The stretto evaluation (the part we need now)

andante's criterion **is beat-strength-aware**, in direct contrast to serenda's binary parallels-only check. It classifies every collision by whether it lands on a strong or weak beat and applies a different consonance rule to each, then reduces the offset to a `quality` ratio with a **0.6 floor**. There are two consistent statements of it — a semitone one (live code) and a diatonic mod-7 one (docs + `stretto_analyser.py`). Spec of each:

### 2a. Live semitone gate — `stretto_constraints.evaluate_offset` (port this)

Pitch metric: `semitones = abs(leader_midi − follower_midi) % 12`.

Constants (verbatim, `shared/constants.py`):
```
CONSONANT_INTERVALS            = {0, 3, 4, 5, 7, 8, 9}   # uni, m3, M3, P4, P5, m6, M6
CONSONANT_INTERVALS_ABOVE_BASS = {0, 3, 4, 7, 8, 9}      # P4 excluded
STRETTO_MIN_QUALITY            = 0.6
STRETTO_OFFSET_COUNT_CEILING   = 6
TRITONE_SEMITONES              = 6
_SEMITONE_INTERVALS = {1, 11}   # m2 / M7   (module-local)
_SEMITONE_COST      = 4         # weak-beat semitone penalty, in slots
```

Strong-beat slots (bar-relative, 16 slots/whole): `_STRONG_BEAT_SLOTS = {(4,4):{0,8}, (3,4):{0}, (2,4):{0}, (6,8):{0,6}, (3,8):{0}, (2,2):{0}}` — beat 1, plus beat 3 in 4/4 and the dotted-crotchet group in 6/8.

Per-check verdict:
- **Follower-onset alignment (evaluated first, hard reject):** the *first* follower onset must coincide with a leader onset; every *later* follower onset that does not land on a leader onset must **finish on or before the next leader onset** (may not straddle one). `stretto_analyser.py` lacks this rule.
- **Strong beat:** `if semitones not in CONSONANT_INTERVALS: reject` (viable=False, quality=0). ⚠ Docstring claims `CONSONANT_INTERVALS_ABOVE_BASS`, but code + GPU LUT use `CONSONANT_INTERVALS`, so **P4=5 and P5=7 are allowed on strong beats** here — a live doc/code drift.
- **Weak beat:** `semitones == 6` (tritone) → **hard reject**; `semitones in {1,11}` → `cost += 4`; `semitones in CONSONANT_INTERVALS` → `consonant_count += 1`; else → `cost += collision_slots` (dissonance weighted by how long the clash sounds, `collision_slots = min(leader_remaining, follower_remaining)`).
- **Quality gate:** `quality = consonant_count / total_count`; `if quality < 0.6: viable=False`. Empty overlap → viable, quality 1.0.
- **No parallel-perfect check in this file.**

Candidate offsets: leader note onsets in the **first bar only** (`1 ≤ onset < bar_slots`).

### 2b. Diatonic mod-7 gate — docs rules 39–41 / `stretto_analyser.py`

Pitch metric: `interval = abs(leader_deg − follower_deg) % 7` (0=uni/8ve, 1=2nd, 2=3rd, 3=4th, 4=5th, 5=6th, 6=7th).
```
STRONG_BEAT_CONSONANCES = {0, 2, 5}            # uni/8ve, 3rd, 6th  — EXCLUDES the 5th and 4th
WEAK_BEAT_CONSONANCES   = {0, 1, 2, 4, 5, 6}   # only the 4th (class 3) is fatal
MAX_WEAK_DISSONANCES    = 1
```
- Strong beat: interval ∉ {0,2,5} → hard reject. This is the **invertible-consonance** set (excludes the 5th, because in stretto you don't know which voice is lower).
- Weak beat: interval ∉ {0,1,2,4,5,6} → reject (only the 4th is fatal); if the interval is not also in the strong set it counts as a dissonance, and `> 1` weak dissonance → reject.
- **Parallel-perfect check (only one in either implementation):** `if interval == prev_interval and interval in {0, 4}: reject` — consecutive equal unison/octave (0) or fifth (4).
- `quality = consonant_count / total_count` over the strong-consonance set.

**This mod-7 form is what let serenda's struck 7th through:** a 7th (class 6) is in `WEAK_BEAT_CONSONANCES`, so on a weak beat it passes, capped only by `MAX_WEAK_DISSONANCES=1`, with no cost and no strength-scaled tolerance.

### 2c. `score_stretto` weighting (LEGACY — defined, never called live)

```
viable = [r for r in offsets if r.viable]; count = len(viable); if count==0: return 0.0
s_count     = min(count / 6, 1.0)                              # ceiling = 6
s_tightness = mean(1.0 - r.offset_slots / total_slots)         # tighter → 1
avg_cost    = mean(r.dissonance_cost)
s_quality   = max(0.0, 1.0 - avg_cost / total_slots)
return 0.50*s_count + 0.30*s_tightness + 0.20*s_quality        # count 50 / tightness 30 / quality 20
```

### How it differs from serenda's check
serenda: **binary, parallels-only, no beat-strength, no quality ratio.** andante: **every collision tagged strong/weak by `slot % bar_slots`**, strong beats take a hard consonance gate, weak beats tolerate costed passing dissonance, and the offset is reduced to a `consonant/total` ratio gated at **0.6**. The beat-strength tag plus the 0.6 floor are the two mechanisms serenda is missing.

---

## 3. How andante SELECTS subjects

**Generate-many-then-rank, with stretto as a hard GATE, not a weighted term.** Live path (`planned_selector.py:366–424`):

```python
combined_count = len(viable_offsets) + len(inv_offsets)   # unison + inverted
if combined_count < MIN_STRETTO_OFFSETS:  continue        # GATE 1: stretto viability (==1)
aesthetic = score_subject(...)
if aesthetic < MIN_AESTHETIC_SCORE:       continue        # GATE 2: aesthetic (==8.0)
min_offset = min(r.offset_slots for r in all_offsets)     # TIGHTEST offset
scored.append((aesthetic, min_offset, ...))
scored.sort(key=lambda x: (-x[0], x[1]))                  # aesthetic DESC, then min_offset ASC
```
Final N chosen by score-weighted greedy max-min feature distance (diversity).

**Correcting the operator's model ("keep only those that stretto, ideally the most valid offsets"):**
- "Generate many" — **TRUE** (exhaustive plan enumeration → thousands of scored candidates).
- "Keep only those that stretto" — **TRUE, and it is a hard gate**: `MIN_STRETTO_OFFSETS = 1` (≥1 clean unison-or-inverted offset). Note: `rules.md` says "≥3 viable offsets" but the code uses 1 — doc/code drift; copy the code, decide the number deliberately.
- "Ideally the most valid offsets" — **FALSE.** Offset *count* only feeds the ≥1 gate. Ranking is by **aesthetic score**, tie-broken by the **tightest** (smallest) offset — never by count. The count-weighted formula exists (`score_stretto`, 50/30/20) but is **dead code**. If serenda genuinely wants "most offsets wins," that is a *new* term to add — `score_stretto` is the ready-made formula, currently unwired.

---

## 4. Concrete port plan for serenda's current fix

**Goal:** serenda's subject generator must ship only strettoable subjects, judged by a good (beat-strength-aware, quality-scored) criterion instead of the binary parallels-only check.

**Recommended minimal canonical port — render to MIDI, use the semitone gate, keep the diatonic parallel check.** serenda already has degrees→MIDI machinery. A pure mod-7 gate is a **trap**: in a diatonic 2-voice subject the only tritone is degree 7 vs degree 4, which mod-7 sees as class 3 (a plain "4th"), indistinguishable from a consonant-ish diatonic 4th — so mod-7 cannot rank a struck tritone below a struck 4th. Semitone space distinguishes m3/M3, P4/tritone, and the 7ths that leaked. This is also what andante's *live* path uses.

**What to port, where:**

1. **Overlap sampler / offset slider** — take the *structure* from `stretto_analyser._build_timeline` (it is already in serenda's degrees + `Fraction` units): build `(onset, degree)` step-functions for leader and offset-shifted follower, slide the follower across offsets quantised to the smallest note, take check-points at the sorted union of onsets in the overlap window, require `overlap_count ≥ 3`. `subject_loader.vertical_genome()` (L237–320) is a second, tested reference for the same held-note sampler in degree+Fraction space.
2. **Replace the verdict with `stretto_constraints.evaluate_offset` (semitone)** — at the check boundary, realise both degrees to MIDI (serenda's scale table), compute `abs(midi_L − midi_F) % 12`, and apply: strong-beat → `∈ consonant-set else reject`; weak-beat → tritone(6) fatal, `{1,11}` costed +4, else quality-counted; `quality = consonant/total`, reject if `< STRETTO_MIN_QUALITY = 0.6`. Carry over verbatim: `TRITONE_SEMITONES=6`, `STRETTO_MIN_QUALITY=0.6`, `_SEMITONE_COST=4`.
3. **Strong-beat consonance set — decide deliberately.** For a stretto (invertible) genre the musically correct set is **invertible consonances only** (the mod-7 `{0,2,5}` rule = *exclude the 5th*). In semitone terms that is **`{0,3,4,8,9}`** (unison/8ve, m3, M3, m6, M6 — P4=5 and P5=7 excluded), *not* andante's live `CONSONANT_INTERVALS` (which allows P4/P5 via the docstring bug). Use the invertible set on strong beats; this is stricter and safer and matches the doc rules 39–41 intent.
4. **Beat-strength source** — tag each check-point strong/weak from `onset % bar_length` against strong beats (4/4→beats 1&3, 3/4·2/4→beat 1, 6/8→beats 1&4). Compute directly from serenda's `Fraction` durations (`countersubject_generator._get_strong_beats` + `_compute_beat_positions` and `subject_loader.degree_affinity`'s `{0, bar_length/2}` weighting are tested references) — **no integer slot grid needed**.
5. **Keep the parallel-perfect check** that the semitone file *lacks*: port `stretto_analyser`'s `interval == prev and interval in {0,4}` (mod-7 unison/octave + fifth), computed in degree space alongside the semitone consonance check. Do not drop it.
6. **Follower-onset alignment** — port the first-follower-lands-on-a-leader-onset rule (and later onsets must finish before the next leader onset) or you admit rhythmically impossible strettos.
7. **Selection** — adopt the live shape: hard gate (≥1 viable offset) then rank, tightest-offset tiebreak. Only if serenda specifically wants a continuous stretto score, revive `score_stretto` (0.50 count / 0.30 tightness / 0.20 quality, `STRETTO_OFFSET_COUNT_CEILING=6`) as an explicit ranking term.

**Porting gotchas (concrete):**
- **Degree base.** andante is **0-indexed** (0=tonic, signed, unbounded — keeps register); serenda is **1-based 1..7**. Convert `andante = serenda − 1`; when folding to 1..7 you lose octave, so **compute intervals from the signed degrees before folding**. Beware negative modulo (andante's idiom: add `abs(min)+7` before `% 7`).
- **Two pitch spaces coexist in andante.** The docs' rules 39–41 and `stretto_analyser.py` are **diatonic mod-7**; `stretto_constraints.py`/`stretto_gpu.py` and `shared/constants.py` numbers are **semitone mod-12**. Do not mix them. `TRITONE_SEMITONES=6` is meaningless in mod-7. You are porting the semitone lineage.
- **Time units.** andante's semitone file is integer **slots**, `X2_TICKS_PER_WHOLE = 16` (slot = 1/16 whole; `offset_slots=8` = `Fraction(1,2)`), durations `(1,2,3,4,6,8)`. serenda uses `Fraction` whole-notes — **stay in `Fraction`** and derive beat-strength by `onset % bar_length`; convert to slots only if you reuse `collision_slots`-style costs, choosing a resolution where every serenda duration is an exact integer of slots (avoid float drift). `collision_slots` needs per-note remaining duration at the collision onset; without it, fall back to a flat per-dissonance cost. Keep the cost unit and the `total_slots` normaliser in the same space or the 0.6 threshold breaks.
- **Candidate-offset window.** andante's live path tests offsets at leader onsets **in the first bar only** (a tightness bias appropriate to a stretto genre); the diatonic sibling tests every offset. Pick deliberately.
- **Strong-beat slot table is calibrated to 16 ticks/bar** — recompute positions for serenda's resolution (or just use `Fraction` beat positions).
- **Field name.** `analyse_stretto` reads `subject.scale_indices`; serenda's field differs.

---

## 5. Other reusable prior art (later), ranked by value

- **`countersubject_generator.verify_countersubject` (highest for future CP work)** — solver-free diatonic beat-strength verifier: strong-beat interval ∈ consonances, inverted interval consonant, no tritone (class 3), no consecutive unisons, no parallel 5ths/8ves. The exact scalar-evaluator shape; plus its soft-weight table (`DISSONANCE_NOT_PASSING=200` dominant, `PARALLEL_MOTION=10`, `CONTRARY_MOTION=+15`, `LARGE_LEAP=30`, …) as a ready graded-quality design. **Do not port the ortools/CP-SAT solver** (out of scope in serenda) — extract the criterion + verifier only.
- **`answer_generator.py`** — deterministic **tonal** answer as a per-note region remap: tonic region (degrees 1–4) +4 diatonic steps, dominant region (5–7) +3; `mutation_points` = indices where the transposition changes. Tiny, directly adoptable; region test becomes `(deg−1)%7 in (0,1,2,3)` for serenda.
- **`thematic_transform.py` — the five transforms** in signed-diatonic-step space: `invert` (negate steps, diatonic), `retrograde` (reverse + negate + reverse durations), `augment`/`diminish` (×2 / ÷2 with nearest-valid-duration clamping), `transpose` (identity). Cleanest pure algebra in the codebase; clamp against serenda's own duration grid. The `_ZONE_TRANSFORMS` phrase-arc idea (identity→invert/retrograde→diminish across a phrase) is a portable *design* for fortspinnung shaping. Do **not** port the `Knot`/`Key`-bound realisation code.
- **`head_generator.py` — leap+gap-fill validity predicate** (leap ≥3 followed by contrary stepwise motion, ≥2 distinct durations) — a compact head-quality gate.
- **`catalogue.py` / `fragment_catalogue.py`** — head/tail/16th-cell splitters in **degree + `Fraction`** space (serenda's exact representation) — near-drop-in fragment source for a future episode/figuration layer.
- **`extract_kernels.py` + `episode_kernel.py`** — two-voice kernel mining (slice both voices at shared onsets → normalise → keep 2–4-note cells → add inversions → dedup) + bounded-DFS chaining to fill N bars with variety and no adjacent repeats. Architecture for two-voice episode assembly. **Strip the `[EPI-6]` print spam, the constructor MIDI side-effect, and the seeded `random.Random(42)`** (A005 forbids RNG in realisation — replace with deterministic rotation).
- **`episode_dialogue._apply_consonance_check` (L298–355)** — semitone verticals at shared onsets against `CONSONANT_INTERVALS_ABOVE_BASS={0,3,4,7,8,9}`, nudging the lower voice on a clash. A second, simpler reference for the semitone consonance check (no beat-strength — add downbeat weighting).
- **`melodic_features.py`** — pure cognitive-research feature library + memorability scorer (weights: pitch_entropy 0.15, triadic 0.12, …). Provides the `metric_strength > 0.5` strong-beat convention and a ready **subject ranking** function (the operator's "shift to RANKING/A-B" note). Needs MIDI.
- **Fixtures** — `library/surprise.subject` (minimal `degrees` + `Fraction`-string `durations` — closest to serenda's own format, good test-fixture idiom); `subjects/*.fugue` frozen stretto tables (regression corpus for a ported scorer).
- **`validator.is_melodically_valid`** — cheap MIDI-space melodic pre-filter (forbids melodic tritone, m7/M7, consecutive same-direction leaps).

**Ignore:** `base_generator.py` (all commented), `simple_subject.py` (broken imports), `enumerator.py`/`scorer.py` (superseded prototypes), `developmental._evaluate_stretto` (**degenerate** — vertical collapses to `abs(transpose%7)`, no beat-strength, mod-7 blind to tritones; it is *the same class of bug*, not the fix), `memorable*.py` / `extract_melodies.py` (stochastic / one-off scripts), `library.yaml` (legacy incompatible format).

---

## 6. Verbatim design principles

Stretto gate (`subject_generator_rules.md` rules 39–41):
> **39.** Strong beats (tick 0 and bar midpoint): interval mod 7 must be in **{0, 2, 5}**
> **40.** Weak beats: interval mod 7 must be in **{0, 1, 2, 4, 5, 6}**; **at most 1 weak-beat dissonance per offset**
> **41.** No consecutive parallel unisons or 5ths (interval mod 7 in {0, 4})

Stretto evaluation gate (`rules.md` §7):
> Strong-beat dissonance → **instant reject** for that offset · Weak-beat tritone → **instant reject** · Quality floor: **consonant/total < 0.6 → not viable** · Max offset: **first half of subject only**

Selection (`rules.md` §6 / `subject_generator_rules.md` §38):
> "Stretto minimum: ≥3 viable offsets." · "Stretto potential: count of valid self and inversion stretto offsets / 4.0, **weight 0.50**." *(Note: live code uses `MIN_STRETTO_OFFSETS = 1` and does not use this weighted term — doc/code drift.)*

Subject base constraints (`STRATEGY_CHEATSHEET.md`):
> Range ≤12 semitones (P8) · Stepwise % ≥70% · Triad outline: first 4 notes hit ≥2 triad tones · Climax: single peak, single trough · Gap fill: leaps ≥m3 followed by contrary step · Duration 2–4 beats · Note count 4–8 notes

Author's own scorer self-critique (`rules.md` — heed this before porting the *aesthetic* scorers):
> "The **zigzag bias** comes from the pitch scorer… A Bach-like subject that steps C-D-E-F-G-A-G-F-E-D would be penalised… The scorer is actively hostile to the subjects you want."
> "Now that CP-SAT + stretto gives you a large pool of structurally valid subjects, the scorers are the bottleneck. They enforce a narrow aesthetic that excludes most baroque idioms."

**Takeaway:** port the **hard structural stretto consonance gate** (beat-strength + weak-dissonance budget + parallel guard + 0.60 floor + viable-offset gate). Do **not** import andante's aesthetic pitch/rhythm scorers — the author found them counter-productive.

---

**Key source paths (absolute):**
- `D:\projects\Barok\barok\source\andante\motifs\stretto_constraints.py` (live criterion + cost + `score_stretto`)
- `D:\projects\Barok\barok\source\andante\motifs\stretto_analyser.py` (diatonic template + the only parallel-perfect check)
- `D:\projects\Barok\barok\source\andante\motifs\subject_gen\stretto_gpu.py` (vectorised mirror; confirms strong-beat uses `CONSONANT_INTERVALS`)
- `D:\projects\Barok\barok\source\andante\motifs\subject_gen\planned_selector.py` (gate-then-rank, L366–424)
- `D:\projects\Barok\barok\source\andante\shared\constants.py` (L70–91, 248: the numbers)
- `D:\projects\Barok\barok\source\andante\motifs\subject_gen\constants.py` (`MIN_STRETTO_OFFSETS=1`, `MIN_AESTHETIC_SCORE=8.0`, `X2_TICKS_PER_WHOLE=16`)
- `D:\projects\Barok\barok\source\andante\motifs\subject_loader.py` (L142–320: `vertical_genome`, `degree_affinity` — degree+Fraction overlap sampler)
- `D:\projects\Barok\barok\source\andante\motifs\countersubject_generator.py` (`verify_countersubject`, `_get_strong_beats`, `_compute_beat_positions`)
- Docs: `subject_generator_rules.md`, `rules.md`, `STRATEGY_CHEATSHEET.md`; fixtures under `subjects\`, `library\*.subject`, `library\surprise.subject`
