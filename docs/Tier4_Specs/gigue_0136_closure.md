# Closing #0136 — the imitative 6/8 gigue

> **HISTORICAL RECORD (banner 2026-12-07).** This document records how finding #0136 was closed in
> July 2026; its subject is retired. The `gigue` genre left the roster in the cull of 2026-08-06
> (`ca21c0b06`, law M010: the roster culled to 7), and no `data/genres/gigue.yaml` exists; the
> current roster is `data/genres/` (`data/genres/_readme.md`). The other genres named below
> (canzona, fantaisie_canon, fughetta, ricercar, fortspinnung_form, siciliano, arioso, gavotte)
> left with it. Many code paths cited below are gone too (`theory/rhythm_km_templates.py`,
> `subject_generator/cell_tables_tick_geometry.py`, `generate_statement_gate.py`,
> `kopfmotiv_search_select.py`, `kopfmotiv.py`, `continuation_replay.py`, the `gesture_pool_bias`
> tunable); the line numbers are July 2026's, the surviving modules included. Compound metres reach the
> engine today through the subject library's 6/8 and 12/8 frames
> (`data/counterpoint/subjects/_readme.md`). Read everything below as history.
>
> **Change 1 RETIRED 2026-09-16 (#0419):** the metre-relative km selector
> (`theory.rhythm_km_templates`, `theory.rhythm_km_ratio`) and `km_rhythm_templates.yaml` are
> deleted — no caller survived the joint subject path. The Change 1 sections below are history.
>
> **Change 2 closed WONTFIX 2026-07-19:** finding #0167 was closed by operator ruling when its
> repro went stale (`workflow/findings/archive/0167-imitative-development-sustain-straddle-parallel.md`,
> § WONTFIX); the follow-up named below was never run under that finding.

Status (as of 2026-07-17): **Change 1 + Change 3 IMPLEMENTED** on `s/metre-relative-heads` (2026-07-17),
together with the register fix
[#0160](../../workflow/findings/archive/0160-ricercar-voice0-register-overflow.md) that
the gigue's dominant fault turned out to be. The imitative 6/8 gigue now ships and is
**7/8 clean**. **Change 2** (development parallels) is deferred to finding
[#0167](../../workflow/findings/archive/0167-imitative-development-sustain-straddle-parallel.md)
— the empirical diagnosis (§ below) sharpened its scope past the `solver_pair` core, and
it re-auditions the imitative corpus, so it is a separate ear-gated follow-up. Revised
after two adversarial-evaluation rounds — see §9 changelog. Closes
[#0136](../../workflow/findings/archive/0136-canon-invariant-gigue-metre.md) blocker 1; blocker 2
= #0167.

Three coordinated changes, each a canonical root-fix:

1. **Metre-relative head rhythms** (blocker 1) — a head's rhythm is a metre-agnostic
   *proportion* instantiated onto the metre's grid, filling the km zone only where the
   authored catalogue is empty for that metre.
2. **Realised-pitch parallel authority in the imitative development** (blocker 2) —
   give every un-gated realised-vertical surface (entry treatments, episodes, **seams**,
   organum) **source-prevention** via `find_pair_parallels` (widen-or-throw *locally*),
   the authority every other generator uses, so no parallel can be emitted. `check_piece`
   stays the report-only oracle (D010); the compose contract and every non-imitative
   genre are untouched.
3. **Gigue preset** — a data-only `gigue.yaml` rewrite once 1 + 2 land.

### Safety posture — what "won't break anything" means, precisely

The adversarial evaluation established two different guarantees for the two changes:

- **Change 1 (heads) is a strict superset** under the recommended starvation-gated
  policy (§1.4): **no genre that generates a subject today changes at all** — including
  the ear-approved siciliano. Only the gigue's currently-*empty* 6/8-running cell fills.
  This is provable, not a diff.
- **Change 2 (development parallels) deliberately moves the auditioned imitative
  corpus** — it swaps a degree-space approximation for the realised-pitch authority,
  which both catches real parallels the approximation missed *and* clears the
  approximation's false vetoes (§2.4). The operator has accepted this and will
  **re-audition** the imitative genres. E008 governs: no byte-identity guard.

So the hard guarantee (proven by the §8 evaluation) is on **correctness and
robustness** — no crash, no off-grid duration, determinism preserved, and **no
silently-shipped parallel** (prevent-or-throw, never "left to the checker"). The
audition-level movement is bounded and enumerated (§2.5) so re-audition is tractable.

---

## 1. Change 1 — Metre-relative head rhythms (blocker 1)

### 1.1 Root of the starvation

The head (kopfmotiv zone) rhythm comes from `enumerate_km_rhythm_patterns`
(`src/theory/rhythm_km_templates.py:81-146`), filtering a catalogue of **absolute**
duration-lists (`data/rhetoric/km_rhythm_templates.yaml`) against a metre-derived
budget: `min_zone = bl/3`, `km_dur_cap = (total_dur − min_zone)/2`, with
`total_dur = bl · subject_length_bars`. Every `running` template sums to 3/4; in 6/8
(`bl = 3/4`, 2-bar → `km_dur_cap = 5/8`) all are rejected and the function hard-asserts.
The km pattern *is* the head zone; fort/kad absorb `total_dur − km_dur` downstream
(`continuation_replay.py:48-63`) and are already metre-relative — **untouched**.

### 1.2 The grid lattice (hard)

`SLOTS_PER_WHOLE_NOTE = 16`; `VALID_DURATIONS = {1/2,3/8,1/4,3/16,1/8,1/16}` =
slot-counts **{1,2,3,4,6,8}** (`sg_constants_tables.py:113-116,122`). **5 and 7 slots
are unrepresentable.** The only *crash* gate downstream, `frac_to_tick`
(`cell_tables_tick_geometry.py:22-28`), asserts a multiple of 1/16 — *weaker* than
`VALID_DURATIONS`, so the engine must also assert membership.

### 1.3 The engine

A head is a **ratio vector** `r` (integers, lowest terms), instantiated at an integer
tick-scale `t` → slot-counts `r_i·t`. Ratios are derived from the catalogue at load
(no YAML schema change): `slots = [round(16·d)]`, `r = slots / gcd(slots)`,
`t_authored = gcd(slots)`. The admissible instantiations of `r` at a metre are a tiny
finite set:

```
admissible(r) = { t in 1 .. 8 // max(r)
                  |  every r_i * t in {1,2,3,4,6,8}
                  and min_zone <= sum(r)*t/16 <= km_dur_cap
                  and KM_MIN_NOTES <= len(r) <= subject_length_bars + KM_MAX_NOTES_OFFSET
                  and every r_i * t / 16 >= min_duration }
```

`KM_MIN_NOTES = 3`, `KM_MAX_NOTES_OFFSET = 3` (`sg_tunables.yaml:26` — pin or read;
**not** 2). Grid soundness is by construction: the membership test is exactly
`VALID_DURATIONS`, so 5/16 or 7/16 can never be emitted; the `t`-range upper bound
`8 // max(r)` is exact (a valid `t` needs `max(r)·t ≤ 8`) and finite. *(Evaluation E1
enumerated running/dotted/suspensive/mixed × {4/4,6/8,9/8,12/8} × L∈{1,2,3}: zero
off-grid leaks; 9/8 running instantiates on-grid at t_authored=2; a genuinely
unrepresentable cell, e.g. 12/8 L=1 running, correctly throws — §1.5.)*

### 1.4 Selection policy — starvation-gated (recommended)

Per **(archetype, metre, length)**:

> Instantiate each ratio at `t_authored`. If **any** ratio yields an admissible
> `t_authored` instantiation, return exactly that set (= today's absolute catalogue
> output, unchanged). **Only if the whole set is empty**, return the down-scaled set:
> each ratio's *largest* admissible `t`, or nothing.

This is one engine with one emptiness-keyed policy — *not* a Pass-1/Pass-2 fork, *not*
a per-metre catalogue. Consequences, proven exhaustively by the evaluation (E2, E6):

- **Every currently-generating cell is unchanged** — all 4/4 genres, and **siciliano**
  (6/8 dotted: its authored set is non-empty — the 1/2-sum template fits — so the
  policy returns it alone, exactly as today).
- **The gigue's 6/8-running cell is empty today → fills**: all six running ratios
  down-scale to `t=1`, total 3/8 (one dotted-quarter compound beat), giving six
  metre-native heads.
- **Off-grid / no-fit** → the ratio contributes nothing; an all-empty archetype throws
  loudly naming metre+archetype+cap (L021 — never 5/16, never round, never borrow
  another metre's list).

The pool feeds a deterministic scorer + one fixed per-seed `rng.shuffle`
(`kopfmotiv_search_select.py:168`); the engine adds no RNG and iterates the catalogue
in YAML order → pure (A005), deterministic.

**Opt-in alternative — maximal reach (`authored-scale-preferred`, per ratio):** each
ratio uses `t_authored` if admissible, else largest admissible `t`. This *rescues*
individual length-dropped templates, delivering "radically more heads" — but it moves
**three** existing genres: `fantaisie_canon` and `arioso` (+1 suspensive head each,
the length-2 1.0-sum template rescued at 1/2) and **`siciliano`** (6/8 dotted, pool
1→4: gains `[3/16,1/8,1/16]`, `[1/16,3/16,1/8]`, `[3/16,1/16,1/8]` from the down-scaled
dotted templates). Because siciliano is ear-approved and this couples the head
re-audition onto Change 2's development re-audition, the maximal policy is **not** the
default; take it per-genre, deliberately, after audition. *(Two of the down-scaled 6/8
heads — `[1/4,1/16,1/16]`, `[1/16,1/16,1/4]` — place a 4-slot value inside the 6-slot
compound beat, cutting across the triple subdivision; on-grid and legal but flag for
the ear.)*

### 1.5 Metres beyond 6/8

The engine serves 9/8 on-grid (running instantiates at t_authored). Some
(metre, archetype, length) cells are genuinely unrepresentable on the 1/16 lattice
(e.g. 12/8 L=1 running: the zone is exactly 1/2 and no integer `t` gives `sum(r)·t = 8`
for a 6-unit ratio) — those **throw** (L021), correctly. Compound triple/quadruple
metres (9/8, 12/8) additionally need the §2.3 strong-beat generalisation before they
are gate-correct; the head engine alone does not certify them.

### 1.6 Touch points

| File | Change |
|------|--------|
| `src/theory/rhythm_km_templates.py` | Replace the `speed is None` accept/reject loop (`:120-134`) with the ratio engine + starvation-gated policy; add a `VALID_DURATIONS`-membership assert on every emitted duration. |
| `src/theory/gestures_seed_build.py` + `rhythm_km_templates.py` | Extract the shared zone/note-count/min-duration predicate into **one** helper both call (`gestures_seed_build.py:108-133` is a hand-copied mirror). **This path is LIVE** (`gesture_pool_bias = 0.5`, `sg_tunables.yaml:88`) and draws `rng.random()` per admitted gesture (`gestures_seed_build.py:134-140`), so the extraction's neutrality rests on the helper being a **byte-exact no-op**, not on dormancy: any predicate drift changes the gesture admit count → shifts the whole rng stream → moves every seed in every genre. The two current predicates are identical; unification must preserve that verbatim (exact `Fraction` arithmetic, not rounded slots). Gesture-path *scaling* stays out of scope (a separate, bias-live change). |
| `data/rhetoric/km_rhythm_templates.yaml` | Header note: entries are the authored grid instantiation of a ratio; no data change. |

The `speed=` branch (`_running_patterns_at_speed`, used by `spun_cell.py`) deliberately
relaxes the `min_zone` floor and stays byte-identical — an intentional non-participant
in the shared predicate; do not fold it in (it would starve device_schedule preludes).

---

## 2. Change 2 — Realised-pitch parallels in the imitative development (blocker 2)

### 2.1 Root cause (Phase-A, hypothesis refuted)

The 6/8 leak is **not** a compound-metre strong-beat bug (the subject/CS
`strong_indices` is already compound-aware; the parallel veto is metre-independent; the
episode classifier's `{0, bl/2}` strong set is coincidentally correct at 6/8). The
root is that **the realised-pitch parallel authority `find_pair_parallels`
(`checker/piece_checker_parallels.py:74`) does not gate every realised subject-pair
vertical in an imitative piece.** Specifically:

- The **plain statement** subject+cs1 **is** backstopped: the pair gate realises it and
  runs `check_piece` (`generate_statement_gate.py:122-130`) in every journey-mode key.
  Parallels are octave-class-invariant, so plain restatements at other seatings/keys
  inherit that safety. *(The CS **solve** itself uses a degree-%7 approximation,
  `cs_contributions_parallel.py` → `solver_seam_parallel.py`, but the pair gate's
  `check_piece` backstops it for the plain pair.)*
- **Un-gated surfaces** (the real gaps): development **entry treatments** —
  inversion/stretto/fragmentation change the vertical the statement gate never saw
  (`entry_renderer.py`, no parallel check); **episodes** — free counterpoint gated only
  by the degree-%7 attack-sampled kernel (`solver_path.py:397-416`,
  `solver_pair.py:467-476`), the documented #0023/#0028 leak class; **seams** —
  `render_seams.py:150-156` and `render_free_tail_seam.py:145-156` return an unresolved
  parallel "left to the checker" (the free-tail pedal branch is structurally
  unresolvable, so it *always* ships); and the former **D015 organum fallback**
  (`render_repetition_solve.py`) which disabled hard blocks and shipped residue --
  DELETED 2026-08-21 (L030): that path now throws/rejects instead of shipping organum.

6/8 doesn't cause the leak; its staggered-eighth running texture produces far more
attack-vs-sustain straddles (the kernel's blind spot) than coincident-attack 4/4
fugues, exposing the pre-existing gap on ~2/8 seeds. This is the **same root-fix
proven in the device-schedule VM** and used by figuration/arioso/surface/realizer.

### 2.2 The fix — route every realised-vertical surface through the authority

Migrate all four un-gated surfaces to `find_pair_parallels`, matching the proven
widen-or-throw pattern in `realizer/realize_parallel_filter.py:37+`
(`introduces_parallel` + `clean_own_side`), and **make residue impossible**:

- **Episodes** (`solver_path.py:397-416`, `solver_pair.py:467-476`): reject a
  follower/pair candidate iff `find_pair_parallels` over the **realised MIDI** window
  (moving lead + sustained follower, all common offsets) reports a parallel — not only
  at its own attacks.
- **Entry treatments** (`entry_renderer.py`, after `seat_into_compass`/`spell_to_notes`
  `:131-135`, in `_emit_treatment` for inversion/stretto/fragmentation): gate with
  `find_pair_parallels` and re-seat/re-solve the free counter-voice; **bounded** re-seat
  count, **throw on exhaustion** (no unbounded loop, no silent give-up).
- **Seams** (`render_seams.py::_end_seam_follower_knots` [deleted 2026-09-30, dormant since #0499: a last
  repetition's end seam is the entry-seam law's, `fingerprints_w1_form.md` §4.7c],
  `render_free_tail_seam.py::_free_tail_seam_resolve`): **delete** the "left to the
  checker" returns; widen the movable knot through a bounded ladder, else **throw**
  (name metre/bar/register). The fixed-pedal seam that cannot break the pair must throw,
  never ship.
- **Episode boundary point-checks** (`render_seams.py:78,130` [also a seam],
  `render_free_tail_seam.py:200`, `render_repetition_lines.py:130`,
  `render_knots_decouple_rules.py:89`, `solver_pair.py:684`): these already use
  `is_parallel_perfect_pair` on **realised MIDI** (semitone-based, better than the %7
  kernel) — but only at a *single* boundary vertical, not the full common-offset sweep,
  so they miss sustain-straddles between the checked points; and several "leave it to
  the checker" when they cannot resolve. Upgrade each to the full `find_pair_parallels`
  sweep at its join and make it widen-or-throw. *(These two — repetition-lines and
  knots-decouple — were not in the first-draft surface list; V2 found them, confirming
  the exhaustiveness gate below is load-bearing.)*
- **Organum fallback** (`render_repetition_solve.py:347-354`): post-render
  `find_pair_parallels` reject-or-throw — an enforced mechanism, not a prose
  requirement. Change 1's feasibility makes the joint solve succeed so the fallback is
  rarely reached at 6/8.

**Prevention at source, not a global pipeline gate.** The guarantee is that each
surface above *cannot emit* a parallel (it widens, or throws locally). `check_piece`
and the driver stay **exactly as today** — a report that penalises the score
(`driver_pipeline.py:221` feeds `hard_fault_count`), writing output unconditionally
(`driver.py:277-289`). We deliberately do **not** convert that report into a global
hard-raise: that would fire for *every* genre (figuration, periodic, variation, …),
breaking any currently-shipping genre/seed that today ships a score-penalised fault and
changing the compose contract corpus-wide. Prevention-at-source is the correct D010
model — the checker remains the independent oracle that would catch a *generator bug*
(a surface that emits without going through its gate), the same safety net every other
generator relies on. The surface list above **must be confirmed exhaustive at
implementation** by grepping every parallel-check and realised-vertical emitter in the
imitative path — concretely `is_parallel_perfect_pair`, the degree-`%7`
`PERFECT_INTERVAL_CLASSES` kernel, and any raw two-voice vertical emission across
`src/entry/*`, `src/episode/*`, `src/subject_generator/codetta.py`, the exordium cell
parade, and the realised answer/comes vs CS — any hit joins the widen-or-throw set.
V2's manual grep already extended the list from four surfaces to six (adding
repetition-lines and knots-decouple); treat that as evidence the grep, not the prose
list, is authoritative.

`find_pair_parallels` is metre-independent → one fix, all metres, no metre branch.

### 2.3 Compound strong-beat correctness (folded in for 9/8+; simple-metre byte-identical)

Latent for 6/8 (coincidentally correct) but mandatory for 9/8/12/8 — fix in the same
sweep, **branching on `is_compound_metre` so simple metres keep the current formula
byte-for-byte**:

- `episode/solver_types_grid.py:59-67` `classify_beat` — compound: strong via
  `is_strong_beat_onset`, intra-beat eighths labelled *weak* (today wrongly *moderate*).
- `subject_generator/subject_checker_cells.py` `_strong_beat_offsets_in_bar` — additive
  compound-beat offset (fed the stretto `CellStretchMap`); simple metres unchanged. *(Both the
  helper and `CellStretchMap` were removed in the Stage F dead-code sweep, 2026-09-03.)*
- `subject_generator/cell_tables_tick_geometry.py:84` `strong_set` — exposition path;
  derive from `is_strong_beat_onset` (no-op at 4/4 and 6/8; corrects 9/8/12/8).

### 2.4 What moves in 4/4 — a correction, not a "tightening"

The migration is **not** a pure tightening (evaluation E5 refuted that). The %7 kernel
works in degree space (`PERFECT_INTERVAL_CLASSES = {0,4}`), so it vetoes same-direction
motion between *any* two diatonic fifths — including **unequal fifths** (d5→P5, e.g.
B/F→C/G stepping up), which are a *false* veto (consecutive unequal fifths are
permitted). `find_pair_parallels` works in semitone space (`{0,7}`), distinguishing a
d5 (6 st) from a P5 (7 st). So swapping the kernel for the authority **both**:

- **catches** real parallels the kernel missed (sustain-straddles, octave-seating
  flips), *and*
- **clears** the kernel's unequal-fifth false vetoes.

Both directions move the auditioned imitative 4/4 corpus (canzona, capriccio,
fantaisie_canon, fughetta, fugue, invention, ricercar, fortspinnung_form). This is a
net musical improvement, but it is audible → **all re-audition**. Do not frame it as
"never loosens." **Feasibility risk:** the realised gate may make some 4/4 seeds harder
to solve; the widen-or-throw discipline means a newly-infeasible seed **throws loudly**
for triage — it must never fall back to residue. The §8 evaluation must run the full
imitative corpus and enumerate any seed that goes infeasible.

### 2.5 The complete audit-movement set

- **Heads (Change 1, starvation-gated):** nothing that generates today moves; gigue
  gains six 6/8 heads (new).
- **Development (Change 2):** every imitative genre moves (canzona, capriccio,
  fantaisie_canon, fughetta, fugue, invention, ricercar, fortspinnung_form) + the new
  gigue. The **arioso-idiom periodic** genres also draw a subject and restate it, but
  their bodies run through `render_surface`/periodic, not the imitative development — so
  they are touched by Change 2 only insofar as they use the imitative entry/episode
  machinery (verify per genre in the §8 sweep; arioso/bourree/gavotte/siciliano).

---

## 3. Change 3 — Gigue preset (data-only)

Once 1 + 2 land, shipping is a `data/genres/gigue.yaml` rewrite; **no**
`legality.yaml`, cadence, answer, or key-plan work (all 6/8-ready).

### 3.1 `gigue.yaml`

Rewrite `periodic`/`broken_chord` → `imitative`/`dialogue` (`broken_chord` is illegal
for the imitative form, `legality.yaml:33-34`), mirroring `invention.yaml`:

```yaml
form:                imitative
idiom:               dialogue
subject_length_bars: 2          # MANDATORY — §3.2
inversion_distances: [7]
stretto:             expected
opening_degree:      1
codetta:             optional
subject_modulates:   false
continuous_flow:     true
answer_interval:     5           # tonal/fifth answer; 8 = octave fallback
exordium:            standard_exposition
archetype_bias:      [scalar, sequence, triadic, compound]
development_journey_major: [V, vi, ii]
development_journey_minor: [III, v, iv]
# KEEP: occasion gigue, metre [6,8], voice_count 2, default_affect Freude,
#       harmonic_rhythm bar, scope medium, opening_octave 4,
#       humanisation_intensity 0.5, tempo 168 (crotchet BPM = 112 dotted-quarter x 1.5)
```

`legality.yaml:116` already declares `default_form: imitative` — **verify only**.

### 3.2 `subject_length_bars: 2` is mandatory

6/8: `L=1 → km_dur_cap = 1/4` rejects even the scaled 3/8 head; `L=2 → km_dur_cap =
5/8` admits it. So `L=2` is required. (Open musical question §7: is a 2-bar dux right,
or should the head target ~1/4 to allow `L=1`?)

### 3.3 Already 6/8-ready; one minor variety gap

All cadence schemas the imitative model selects at 6/8 have branches; the fifth/octave
answer and key plan are metre-independent. **Minor:** `cadenza_piana`/`cadenza_grande`
lack a 6/8 branch, so a *major* gigue's final never varies (always `cadenza_finale`) —
not a crash; add the two 6/8 branches if the ear wants final-cadence variety.

---

## 4. Determinism, purity, laws

- **A005 / A008:** head engine pure (no RNG); development gate is a deterministic
  realised-pitch check. Same brief+seed → same bytes.
- **L017 / D010:** `find_pair_parallels` becomes the single authority across the
  imitative development, **prevented at source** (each surface widens or throws
  locally); `check_piece` stays the report-only oracle, unchanged — no global pipeline
  raise, so the compose contract and non-imitative genres are untouched.
- **L006 / D008 / L012:** every emitted duration is a `VALID_DURATIONS` member by
  construction + assert; no quantise-down, no lattice widening.
- **L021:** starved head cell → throw; infeasible development seat → throw (locally, at
  the surface); seam/organum that cannot clean → throw. No "left to the checker."
- **E008:** no golden files / byte-identity guard. The head superset invariance and the
  simple-metre `classify_beat` invariance are pure-function unit contracts, not render
  diffs.

---

## 5. Sequencing

1. **Change 1** (independent; unblocks 6/8 subject generation).
2. **Change 2** (the `find_pair_parallels` migration across episodes/entries/seams/
   organum + the pipeline throw + the compound `classify_beat` sweep).
3. **Change 3** — preset, compose, audition.

**Change 1 / Change 2 are code-independent but audit-coupled** only under the *maximal*
head policy (a rescued head feeds the subject generator's CS solve). Under the
recommended starvation-gated policy no existing head changes, so the coupling is void
and the two changes' auditions are cleanly separable.

9/8/12/8/6/4 dances are not shipped here; Change 2's compound sweep makes them
correctness-ready, presets deferred to their own audition.

---

## 6. Tests (falsifiable — each ships a fixture it must reject)

**Change 1**
1. 6/8 non-starvation: `running` @6/8 L=2 returns ≥1 pattern, all in `VALID_DURATIONS`,
   all sums ≤ `km_dur_cap`. *Reject:* today's absolute-only code asserts.
2. Off-grid rejection: a ratio off {1,2,3,4,6,8} at every `t` yields nothing; an
   all-off archetype throws. *Reject:* a round-to-nearest variant.
3. No-fallback throw (L021): a metre/length with no admissible instantiation raises,
   naming metre+archetype+cap. *Reject:* returning another metre's list.
4. **Superset invariance:** every currently-generating cell — all 4/4 genres **and
   siciliano (6/8 dotted)** — returns its exact head set unchanged; only the gigue's
   6/8-running cell newly non-empty. *Reject:* the maximal policy (moves fantaisie_canon/
   arioso/siciliano) fails this.
5. Purity/determinism: two calls identical; extend `check_generate_deterministic`
   (`sg_generate_test.py:117-124`) with a 6/8 brief.
6. Membership on the assembled head (guards the `frac_to_tick`-weaker gap).
7. **Mirror parity at the shipped bias:** at `gesture_pool_bias = 0.5`, the extracted
   shared predicate leaves the gesture admit set **and the `rng.random()` draw count**
   identical for a representative brief. *Reject:* a predicate that rounds slots
   (dropping a boundary-sum gesture) shifts the draw count.

**Change 2**
8. Realised-parallel catch: a sustain-straddle parallel the %7 kernel passes but
   `find_pair_parallels` catches is rejected/repaired. *Reject:* the pre-fix kernel.
9. **Unequal-fifth clearance:** a d5→P5 same-direction motion the %7 kernel falsely
   vetoed is now admitted (documents the §2.4 loosening is intended). *Reject:* a
   union-with-%7 gate that keeps the false veto (if strict containment were chosen).
10. Seam no-residue: an unresolvable seam (fixed-pedal) **throws** at the surface, never
    ships "left to the checker". *Reject:* the current return-unchanged path.
11. Compose-contract unchanged (blast-radius guard): a **non-imitative** genre still
    composes and *reports* faults (does not raise); only imitative surfaces gained
    source-prevention. *Reject:* a global driver raise-on-fault (would fail this).
12. Whole-piece clean across N seeds: gigue **and** 4/4 fugue/invention emit zero
    `find_pair_parallels` faults from the gated surfaces (major+minor); enumerate any
    seed the surface widen-or-throw makes infeasible (must throw locally). *Reject:* a
    known-leaky pre-fix seed.
13. `classify_beat` simple-metre byte-identity (4/4, 3/4) **and** compound correctness
    (6/8 eighth = weak). *Reject:* a non-branched rewrite.

**Change 3**
14. Gigue composes fault-clean @6/8 across seeds, major+minor.
15. `subject_length_bars: 1` @6/8 running asserts (proves L=2 mandatory).

`archetype_steer_test.py` (4/4, seed 42) must pass unchanged for Change 1; under
Change 2 its head-character pins may move (development change) — treat as an ear-gate.

---

## 7. Doc-drift (same commit)

- `rhythm_km_templates.py:102`, `kopfmotiv.py:89` — reword "byte-identical" docstrings.
- `subject_generator/rules.md:51` (stale module name) **and `:55`** (`KM_MAX_NOTES_OFFSET`
  stated 2, actual 3).
- `docs/Tier4_Specs/subject_generator.md`, `docs/Tier4_Specs/episode_solver.md` —
  document the metre-relative head path and the `find_pair_parallels` development gate.
- `km_rhythm_templates.yaml` header — ratio-derivation note.
- Finding **#0136** — `disposition: implemented` + `## Resolution` when done.

---

## 8. What the evaluation must prove (all claims now REVISED post-refutation)

- **C1 (grid soundness):** no emitted duration off {1,2,3,4,6,8}/16; finite correct
  `t`-search. *(E1: HOLDS.)*
- **C2 (6/8 served):** running@6/8 L=2 non-empty, on-grid. *(E1: HOLDS.)*
- **C3 (superset, no existing head moves):** under starvation-gated, every
  currently-generating cell incl. siciliano is byte-unchanged; only the gigue fills.
  *(Replaces the refuted two-genre claim; test 4.)*
- **C4 (determinism/purity + predicate neutrality at bias 0.5):** no RNG in the engine;
  the shared-predicate extraction is a byte-exact no-op verified by an rng-draw-count
  invariant at the shipped bias. *(E3: rests on fidelity, not dormancy.)*
- **C5 (no silent fault):** every realised-vertical surface — episodes, entry
  treatments, **seams**, organum, and any other confirmed emitter — prevents at source
  (widen-or-throw locally), so no parallel can be emitted; `check_piece` stays a
  report-only oracle (no global raise). Enumerate any seed a surface makes infeasible
  (must throw locally). *(E4: seams added; V3: source-prevention, not a global driver
  raise — that would break the corpus-wide compose contract.)*
- **C6 (Change 2 direction stated honestly):** simple-metre `classify_beat`
  byte-identical; the `find_pair_parallels` swap both catches sustain-straddles and
  clears unequal-fifth false vetoes (not a pure tightening). *(E5.)*
- **C7 (completeness):** no un-gated realised-vertical path remains (the subject
  generator's plain statement is backstopped by the pair gate's `check_piece`; treatments/
  episodes/seams/organum are the gaps Change 2 closes); the head-mover set is exactly
  {gigue} under starvation-gated. *(E6.)*

---

## 9. Changelog — adversarial-evaluation fixes folded in

- **E2/E6 (blocker):** the maximal head policy also moved siciliano (1→4 heads), not
  just two 4/4 genres → switched the recommended policy to **starvation-gated** (true
  superset; siciliano and all others unchanged); documented maximal as an opt-in.
- **E3 (major):** `gesture_pool_bias = 0.5` — the gesture path is **live**, not dormant;
  rewrote §1.6 so neutrality rests on byte-exact predicate fidelity + an rng-draw-count
  test (7).
- **E4 (blocker):** added the **seam** contract to Change 2 (§2.2); C5 now covers all
  four surfaces.
- **V3 (blocker, convergence pass):** the first-round "pipeline throw" fix was
  over-broad — a global driver raise-on-fault fires for *every* genre and would break
  any currently-shipping genre/seed with a score-penalised fault, changing the compose
  contract corpus-wide. Replaced with **source-prevention at each imitative surface**
  (widen-or-throw locally); `check_piece`/`driver` stay report-only and unchanged (§2.2,
  §4, test 11). Surface list made an implementation-exhaustiveness gate.
- **V2 (major, convergence pass):** the four-surface list missed two episode
  point-check surfaces — `render_repetition_lines.py:130` and
  `render_knots_decouple_rules.py:89` (both `is_parallel_perfect_pair`). Added to §2.2
  and the exhaustiveness gate rewritten to grep `is_parallel_perfect_pair` + the `%7`
  kernel as the authority (not the prose list).
- **V1 (holds by construction):** `t_authored = gcd(slots)` gives `r_i·t_authored =
  slots_i` exactly, so the starvation-gated policy reproduces each authored duration
  list byte-for-byte and, when non-empty, returns today's filtered set in YAML order —
  the superset is exact for all 12 cells.
- **E5 (blocker):** dropped the "pure tightening" framing; §2.4 states the migration
  both catches and clears (unequal-fifth false vetoes); test 9 added.
- **E6/E1 (minor):** corrected `KM_MAX_NOTES_OFFSET = 3`; clarified the subject-generator
  CS %7 solve is backstopped by the statement pair gate for the plain pair.
