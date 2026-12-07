# Canon engine — a general, data-driven derivation engine for every canon type

**Status: DESIGN 2026-09-02, SCOPE-RULED 2026-09-05 (§11.11), CLOSED 2026-09-14 (§11.13), REOPENED
2026-11-24 (§11.14 — read that before proposing anything).
Stages 0-1 built (Stage 0: the v2 spec loader with the v1 translation,
`CanonSpec` beside `CanonLock`; Stage 1: the map algebra, image minting, and the general derivation
invariant -- `twisted`/spiral deferred to Stage 6, the enigma solver to Stage 7). Stage 2 (the cell
solver + the `canon_engine` Form) built and taken through its EAR gate, then carried into a Stage-4
ACCOMPANIED canon (a free bass, R-5) -- OPERATOR-APPROVED by ear 2026-09-02 (§11.1). Stage 3
(non-octave tonal intervals + diatonic inversion, on distinct-body consorts) built 2026-09-03 (§11.2);
Bob-clean and register-separated, but harmonically static (§11.2). The BREATHING stages then landed
@`55af8e76` (2026-09-05, `canon_breathing_solution.md`): the engine genres draw a COMPOSED
product-A subject with the mined duration window, seam breath and a REST channel
(`subject_rhythm_source: canon` on every engine row, today the two accompanied variants of
`data/genres/canon.yaml`; `WeaveLine.sounding`); the INFERRED harmonic grid at the BEAT as the ONE
grid the free bass, the checker and the close read (`src/canon/canon_grid_infer.py`); the bass
solved and SPELLED against it; the sequenced-cell family (`canon_vocab_seq.py`); the span schedule
(§11.8); the #0354 keyboard reseat (`canon_compass.py`); the #0356 pair-scoped checker crossing
@`ef6e562e`. Stages 5-7 not built. The harmonic journey has had three fates. (a) `key_plan: journey`,
the melodic per-span key stations, was BUILT ENTIRE @`647bf774` and PARKED on the operator's ear
2026-09-03/04 (§11.3). (b) Harmonic TRAVEL in the accompanied canon — the journey's applied dominants
declared on the inferred grid (`canon_grid_applied`, deleted), any seventh/flat-side channel, a canon
journey vocabulary — together with the free bass's register trajectory and the 16-bar bodies, was
DROPPED by the operator's scope ruling of 2026-09-05 (§11.11), and canons were closed on 2026-09-14
(§11.13). (c) The operator REOPENED canons on 2026-11-24 (`f626ea7d0`, `3f6b4bc24`, `70be82cd0`):
both accompanied variants of `data/genres/canon.yaml`, `octave_accompanied` and
`contrary_accompanied`, set `key_plan: journey` over their presets' `key_plan: single`
(`canon.canon_spec` overlays the genre's `canon:` block on the preset), and
`CanonEngineModel.journey_labels` plans a tonic, excursion, tonic arch
(`src/composition_model/canon_engine_model.py`). The per-span machinery of (a) carries it —
`canon_schedule.key_spans`/`key_at`, `SolveCtx.spans`, the per-span cell mint and the per-span
`canon_invariant` re-derivation — with the chord inferred on either side of each seam. A journey
canon sizes its body from the key arch and any duration request, so the contrary canon now runs
31-33 bars, and its dux is planned as phrases (§11.14). Remaining canon work is the open findings
queue (`todo.cmd`).** Companion spec:
`docs/Tier4_Specs/canon_engine_specs.md` (module contracts, fixtures). This document supersedes
the 2-voice strict-canon design recorded in finding #0136's resolution and `src/canon/_readme.md`
for *direction*; the shipped code stays the measurement baseline until the engine below replaces
it stage by stage (§11).

> **Note (2026-12-07): genre names.** Commit `83cb7a2d9` (2026-11-20) folded the canon genre files
> into variants of `data/genres/canon.yaml`; the dated sections below keep the names they were
> measured under. `canon_engine` is now `--genre canon --variant octave_accompanied`,
> `canon_contrary_accompanied` is `--variant contrary_accompanied`, and the shipped v1 canon is the
> `standard` variant. `canon_third`, `canon_fifth`, `canon_contrary`, `canon_third_accompanied` and
> `canon_fifth_accompanied` are retired as genres; their rows live on as the presets `third_above`,
> `fifth_inverted`, `contrary`, `third_accompanied` and `fifth_accompanied` in
> `data/canon/presets/` (`_readme.md` there is the current inventory).

Governing rules cited throughout: A003 (rules are data), A005 (RNG in the planner, determinism in
the executor), A008 (pure core), D008 (generators construct, nothing repairs), D010 (guards detect,
generators prevent), D013 (parallels at common offsets), D017 (only the final close is hard), L004
(crossing keyed by body topology), L017 (single source of truth), L021 (no degrading fallback),
M008 (80/30 SLOC caps), M009/M010 (`canon` is a technique name; no genre hard-coded), R015/R016,
E007 (every checker ships its reject fixture), E008 (no golden files).

---

## 0 · Verdict

The shipped canon is a **correct 2-voice octave canon over a periodic 4-bar ground**, and nothing
more. Its strictness invariant is sound and should be kept as the special case of the general
invariant (§9). Everything else in `src/canon/` is shaped by three couplings that a general engine
cannot inherit:

1. **Interval = octave, distance = ground period, one key** (`canon_lock.py`). These are not
   properties of canons; they are the conditions under which a *greedy, no-backtracking* seat
   placer over a *pre-fixed periodic harmony* is guaranteed to be consonant with itself. Remove
   the greedy placer and the harmony pin, and the three restrictions have no reason to exist.
2. **Register by construction** (`canon_band.py`): the dux is caged in a band exactly one
   interval wide so the comes cannot cross it. The cage is what makes the unison collapses
   (§1.2, CI-5) and it has no analogue for inversion, augmentation, or a canon at the fifth.
3. **The subject re-barred, rotated and re-seated** (`canon_cells.py`, `canon_seat.py`): the
   dux is a random walk within ±2 scale steps of a chord-sequenced target, so the listener never
   hears a subject; the comes strictly imitates a line that was never a melody.

The contrary-accompanied variant uses its planned key journey for the strict pair and chord inference, with a return to the home key before the close. The bass checks realised parallels, spacing, overlap and similar-motion runs against both images. The trace records selected cells and the harmonic coverage of sustained notes.

The standard strict canon plans D022 departures from recurring moving openings. Its seed
prefers a profile of one or more holds. A single hold spans at least two beats, while
one-beat departures occur in pairs or alongside a stronger hold. The other voice keeps
moving at each departure and its answer. The subject must admit a profile to seat.

The general engine (§3–§9) replaces the *treatment* while keeping the *material* seam (the
subject library), the *gate* (the checker's own authorities), the *invariant* (as a special case)
and the *draw-time feasibility* principle (L021). It models a canon as **one or more generator
melodies, each voice an affine image of a generator in (time, degree) space, plus free and cantus
voices**, solved by a **generator-index-ordered constraint search with backtracking** against a
harmonic frame that may be periodic, journeyed, spiralling (per tonos) or cantus-derived. Every
named canon type in the operator's list is a *row of data* under that model (§3.4); no type gets
private code (M009/M010 direction).

---

## 1 · The canon as it is — audit

Read in full: `src/canon/{canon_lock,canon_band,canon_cells,canon_seat,canon_gate,canon_line,
canon_spans,canon_draw,canon_invariant}.py`, `src/composition_model/canon_model.py`,
`src/common/domain_canon.py`, `data/genres/canon.yaml`, `tests/canon_invariant_test.py`, finding
#0340 and its resolution, `workflow/todo.md` § *Canon needs a subject stricter than stretto*.
Confirming composes (worktree `s/canon-engine-design`, master `31c17bbf`): `canon C` seeds 1000,
42, 13.

| seed | bars | notes | errors | warnings |
|---|---|---|---|---|
| 1000 | 26 | 386 | 0 | 3 × `voice_unison` |
| 42 | 22 | 262 | 0 | 4 × `voice_unison` |
| 13 | 22 | 294 | 0 | 1 × `voice_unison`, 1 × `exposed_second`, 1 × `parallel_perfect` (bar 21, the coda) |

"0 errors" is severity tiering, not construction: `parallel_perfect`, `voice_crossing`,
`voice_unison` and `chord_not_stated` were demoted to warnings on 2026-08-28
(`common/constants_piece.py` `PIECE_WARNING_KINDS`, `checker_bach_calibration.md`). Before that
demotion every seed above was an error-carrying piece; the engine did not change.

### 1.1 What is right and must survive

- **The invariant as a bijection** (`canon_invariant.py`): the multiset of derived sounds equals
  the multiset of comes sounds, exact Fractions, no tolerance, asserted on every compose, with
  five reject fixtures. This is the correct *shape* of a derivation invariant and generalises
  directly (§9).
- **The gate reads the checker's own authorities** (`canon_gate.py`: `PIECE_CONSONANT_SEMITONE_
  CLASSES`, `PIECE_VERTICAL_MIN_DURATION`, `is_strong_beat_onset`, `find_pair_parallels`), so
  the canon passes the checker for the reason it passes the gate (L017, D010).
- **Feasibility settled at the draw, refused loudly** (`canon_draw.py`): a subject that admits
  no canon is rejected before any plan exists (L021).
- **The lock rides the brief as a frozen domain type** (`domain_canon.py`, A009).
- **The comes is minted in the same breath as the dux** (`canon_line.py`): strictness is a
  property of construction, never restored by a pass (D008).

### 1.2 Issues — structure (CI = canon issue)

**CI-1 The lock is three restrictions posing as a definition.** `canon_lock.py` refuses any
interval that is not a multiple of 12 and any distance ≠ `len(ground)`. Bach's canons are
overwhelmingly at intervals other than the octave (the Goldberg canons run unison → ninth; the
Musical Offering's *fuga canonica* is at the fifth) and at distances of one bar or less, over
harmony that is not periodic. The restrictions exist because the placer is greedy (CI-4) and the
harmony is pinned (CI-2), not because canons need them.

**CI-2 Harmony is pre-fixed and periodic; the canon cannot modulate.** `plan_spine` returns one
key and zero cadences; `canon_grid` tiles `ground: [1, 4, 5, 1]` for the whole body. The
ground is a genre constant — a template, exactly what `way_of_working.md` says decent baroque is
not. A canon in one key with a four-chord loop for 20–28 bars is the boredom failure the operator
has named before (`surface-variety-is-not-real-variety`).

**CI-3 Two voices only, hard-coded.** `_DUX_VOICE = 0` / `_COMES_VOICE = 1` in four modules;
`dux_band` reads `voice_compass()[0]` and `[1]`; `canon_breaches` counts voices 0 and 1; the
coda writes voices 0 and 1; `_canon_plan` in the register step frames "both voices" from one
band. There is no notion of a free voice, a cantus voice, or a second generator.

**CI-4 Greedy placement with no backtracking; the search is over subjects, not seats.**
`build_canon` walks left to right and returns `None` at the first note with no legal seat;
`draw_canon_pair` then discards the whole subject and draws another (8 attempts). A dead end at
bar 17 throws away 16 bars of legal music because the placer cannot revise bar 16. The #0136
resolution's "32 of 32 briefs admitted a canon on the first draw" is not evidence of a solved
search — it is evidence that the ±2-step tolerance (CI-6) makes almost anything feasible.

**CI-5 The band is the crossing guard, and it manufactures unisons.** `dux_band` returns an
*inclusive* band of width exactly |interval| = 12, seated on the tonic; `band_ladder` offers
`range(band[0], band[1] + 1)`, so both the floor and the ceiling are the tonic. A dux note at
the floor sounds against the comes image of any earlier dux note at the ceiling: identical
pitch. Confirmed on every seed composed: seed 1000 bar 7 beat 1.75 (dux C4 held, comes C4 —
the model was C5 four bars earlier); seed 42 bar 6 beat 1 (dux C4 attacks with comes C4). The
collapse is *on the tonic*, the note the dux most wants, so it recurs 3–4 times per piece. The
#0325-class fault in `workflow/todo.md` is this, not a subject defect. For any non-octave
interval the band construction has no meaning at all (a "fifth-wide band" cannot hold a melody),
and for inversion the image moves the other way, so the band cannot be the crossing guard of a
general engine (§6).

**CI-6 The subject is not stated; the comes imitates a walk.** Three transformations sit
between the drawn subject and what sounds: (a) `bar_cells` re-bars it and `cell_for_bar` rotates
the bars one place per cycle; (b) `sequenced_degree` re-counts every degree from the slot's
chord root, so the same cell sounds a fourth higher over IV; (c) `motive_candidates` admits any
seat within ±2 diatonic steps of the target (5 seats), ranked by soft-clash count first and
fidelity second. Net: the dux's first four bars — heard *alone*, with nothing to be consonant
with — are already not the subject. The library subject's certification (invertibility, stretto
self-consonance) buys nothing because what is placed is not the subject.

**CI-7 The close is a two-bar hard-coded voicing template.** `_CODA_LOWER_DEGREE = (5, 1)`,
`_CODA_UPPER_DEGREES = ((2, 7), (5, 3))` in `canon_line.py`: fixed degrees, fixed rhythm, in
every key, every seed. It is precisely the kind of stamp the unified close (`close_append.py`,
Stage 3, `unified_close.md`) was built to replace with a *retrieved Bach final at every voice
count*; the canon was exempted ("a Form with no cadence stamp appends nothing") and so kept its
private template. Seed 13's only real fault is this template: bar 21's first vertical (2 over
V = a fifth) follows the body's last vertical (a fifth) — `parallel_perfect C4/F3 → D4/G3`. The
template cannot know what precedes it.

**CI-8 The length ignores the brief.** `canon_length` draws 5–7 ground cycles from the seed and
adds 2; `--bars` is not honoured (the #0346 family). A general engine sizes from the request
and the spiral/cycle structure (§7).

**CI-9 Rhythm has one source and cannot vary.** The comes rhythm is the dux rhythm (correct for
a strict canon), but the dux rhythm is the subject's bars looped for 20+ bars: the piece is one
rhythmic cell for its whole length. No augmentation, no diminution, no mensural relation is
expressible because `CanonLock` has no time-scale term.

**CI-10 Register and body topology are ignored for the *derived* voice.** `canon.yaml` binds
`consort: harpsichord` — a shared-body pair, for which L004 makes every crossing a fault. A canon
at the unison or the fifth on this consort *must* cross (Bach's *canon a 2 violini in unisono*
crosses constantly); the engine has no crossing policy because the band made the question moot.

### 1.3 Issues — smaller, concrete

- `canon_cells.cell_for_bar` with a one-bar subject (`len(cells) == 1`) has no rotation: dux
  and comes sing the same cell in lock-step every bar, note against note.
- `_place_note` seeds `prev` at the band midpoint, so the first note's "nearest the previous
  note" tie-break is against a pitch that was never sounded.
- `seat_penalty`'s parallel walk looks back `_PARALLEL_LOOKBACK = 2` dux notes but the comes
  window is cut at `candidate.onset + duration`; a parallel formed with a comes note that
  attacks inside the *next* dux note is caught only when that note is placed — fine for a
  gate, but it is the reason a dead end surfaces one note late (CI-4).
- `canon_model.render_model_body` re-runs `build_canon` and asserts the result is not `None`
  — the whole solve executes twice per compose (draw rehearsal + render). Harmless at 2 voices;
  a general solver must rehearse once and hand its solution forward (A005: the plan carries the
  drawn result).
- `tests/canon_invariant_test.py::check_composed_canon_is_strict_and_clean` is knowingly RED
  (operator directed no change, 2026-08-28). With CI-5 diagnosed, the red is a *band* defect,
  not the subject defect the todo attributes it to; the fix belongs to the engine below, not to
  the subject generator.
- Doc drift: `unified_close.md` line 138/190 records the canon as "no cadence stamp; total =
  body" while the canon in fact carries a 2-bar cadential coda inside its body (CI-7). Either
  statement is fine; both together are drift. Cleared by §7 (the canon joins the unified close).

### 1.4 The operator's note re-read

*"A strict canon needs a subject stricter than a stretto subject"* (2026-08-28) is exact **for
the shipped design**: because the dux is the subject looped, the subject must be consonant with
itself at the ground offset, everywhere. Under the general engine the burden moves: the subject
is stated verbatim in the leader's solo opening (nothing to be consonant with), and the
*continuation* is composed by the solver against the images — the self-consonance requirement
becomes a solver constraint, not a library certification. A self-consonant subject remains
valuable for exactly one case, the perpetual canon whose leader *is* the subject repeated (§7.2),
and the library's stretto certification is the right filter there (§8).

---

## 2 · Corpus grounding (`canonical.db`, measured 2026-09-02)

Method: per movement, every ordered actuator pair aligned exactly — follower `(onset, pitch)`
against leader `(onset + lag, pitch + shift)` for lags in half-beats up to 8 bars and shifts
−24..+24 semitones, and the same in **degree space** (scale-step shift) to separate tonal from
real; chromatic and diatonic inversion, 2× augmentation and retrograde tested where the title
calls for them. `f` = fraction of follower notes matched over the movement. `data/mined/` holds
no canon material beyond `genre_length.yaml` (33 `canon` movements, median 13 bars) — a mining
gap this design creates work for (R-8/R-9). **Not in the DB:** Musical Offering canons 1
(cancrizans), 3 (contrary motion), 6 (*fuga canonica*), *a 4*, *perpetuus*; BWV 769a. Two Offering
canons (2 *in unisono*, 4 *per augmentationem*) encode both canonic voices on one channel and are
unmeasurable; BWV 769 has a mid-piece metre change and instrument channels — not trusted.

### 2.1 The Goldberg canons (BWV 988) — the accompanied-canon model

| Var | interval | metre / bars | lock | lag | tonal / real | free bass | lock span |
|---|---|---|---|---|---|---|---|
| 3 | unison | 12/8, 32 | shift 0, f 1.00 | 1 bar | identical | yes | 2–32, no break |
| 6 | 2nd | 3/8, 64 | +1 step, f 0.86 (semitone 0.68) | 1 bar | **tonal** | yes | breaks at 15, 31–32 (half-close) |
| 9 | 3rd | 4/4, 32 | **−2 steps (3rd below)**, f 0.82 | 1 bar | **tonal** | yes | 2–32 |
| 12 | 4th, inverted | 3/4, 32 | **diatonic inversion**, f ≈ 0.9 per half | 1 bar | tonal | yes | upper leads 2–16, **lower leads 18–32** |
| 15 | 5th, inverted | 2/4, 64, minor | inversion, f 0.69 | 1 bar | mixed | yes | breaks at 4, 13, 20, 29, 37–41, 53–57 |
| 18 | 6th | 4/4, 64 | +5 steps, f 0.93 (0.59) | **½ bar** | **tonal** | yes | breaks 36, 52 |
| 21 | 7th | 4/4, 32, minor | lower leads, +6 steps, f 0.72 | ½ bar | ≈ real | yes | breaks 6, 8, 14, 16 |
| 24 | octave | 9/8, 64 | −12, f 0.9 per half | **2 bars** | identical | yes | leader **swaps** at the half |
| 27 | 9th | 6/8, 64 | ±8 steps, f ≈ 0.9 per half | 1 bar | tonal | **no — 2 voices** | lower leads 2–32, upper 34–64 |

Every free bass aligns to nothing (best ≤ 0.25). The lock holds to the **final bar**: the
follower simply finishes one lag later; the only systematic breaks are the double-bar cadences.

### 2.2 The Art of Fugue canons (BWV 1080) — the long-lag, free-coda model

| canon | metre / bars | lock | lag | span, coda |
|---|---|---|---|---|
| alla Ottava | 9/16, 179 | −12, f 1.00 | **4 bars** | 5–179, **no break, no coda** |
| alla Decima | 12/8, 81 | +9 steps (10th, tonal) then roles exchanged at the octave | 4 bars | **free coda 79–81** |
| alla Duodecima | 4/4, 145 | +19 semitones (12th, real), then exchanged | **8 bars** | **free coda 134–145** |
| per Augmentationem in contrario motu | 4/4, 109 | 2× augmentation + **chromatic** inversion, f 0.83 | 4 bars | 5–52; second half exchanges roles |

### 2.3 The Musical Offering, the Goldberg-ground canons, the standalone canons

- **Per tonos** (BWV 1079/5, 49 bars, 3 voices): royal theme as cantus; follower **+P5 real** at
  1 bar, f 0.99; every voice self-locks at **8 bars + 2 semitones** (f 0.83): six modulating
  8-bar turns, bar 49 closes. Exactly the §3.3 `spiral {cycle_bars: 8, step: 2, cycles: 6}`.
- **Quaerendo invenietis** (BWV 1079/9, 82 bars, 2 voices, no cantus): **chromatic inversion**
  (f 0.98; diatonic 0.44), lag **2.5 bars**, breaks only at 45–46.
- **BWV 1087** (14 canons on the Goldberg ground, 2/4, 9–13 bars): the ground is a literal cantus
  in every canon **and the generator of the canonic voices** — #1 ground vs its retrograde,
  simultaneous; #2 retrograde inversion; #3/#4 diatonic inversion at 2 bars; #5 two inversion
  pairs (4 voices); #6/#8 chromatic inversion pair + ground; #11 two chromatic pairs + ground
  (5 voices); #13 **three** diatonic-inversion pairs at 1 bar (6 voices). #7, #9, #12, #14 (the
  *semifusam* and augmentation/diminution rows) need finer lags / 4× ratios — not resolved.
- **Standalone:** BWV 1075 *perpetuus* (unison, 1 bar, f 1.00 to the end, no close); BWV 1074
  *a 4* (entries every **½ bar** at the 5th, 7th, 11th **below**, tonal, f 1.00); BWV 1078 *a 7*
  (unison, entries every bar, over a cantus); BWV 1076 *triplex a 6* (three diatonic-inversion
  pairs at 1 bar); BWV 1077 *doppio* (chromatic inversion pair at 1 bar + soggetto).

### 2.4 What the corpus says — and what it changes in §3–§7

1. **Distance:** 1 bar dominates; ½ bar for the close intervals and *a 4*; 2 bars over a ground;
   4 / 8 / 2.5 bars only in the Art of Fugue and the Offering riddle. → presets default to 1 bar
   (delay = `bar_length`), never the shipped 4-bar ground period.
2. **Interval / mode:** unison, octave and the fifth are **real**; every imperfect interval
   (2nd, 3rd, 6th, 7th, 9th, 10th, 11th) is **tonal** (degree alignment beats semitone alignment by
   0.2–0.35). **Inversion splits:** chromatic (real axis) in the Offering, BWV 1077 and half of
   BWV 1087; diatonic in Goldberg 12 and BWV 1076. → §3.2's `mode` rule is **corrected**: `real`
   is legal for level ∈ {0, ±4, ±7k}, for any `inversion`, and under a spiral; refused otherwise.
3. **Free bass / cantus:** 8 of 9 Goldberg canons and every Offering / 1087 canon carry a voice
   that aligns to nothing. Pure 2-voice canons are the exception (Goldberg 27, the four Art of
   Fugue canons, 1075, Offering 9). → the 3-voice accompanied row is the default *genre*, the
   2-voice row the special case (R-5).
4. **Leader/follower exchange at the midpoint** (Goldberg 12, 24, 27; three Art of Fugue canons):
   the second half re-assigns the maps across voices (invertible counterpoint at the double bar).
   → a `sections` term in the time structure (§3.3), a permutation of the image maps per section.
5. **Endings:** keyboard canons hold the lock to the last bar and let the follower **finish a lag
   late** over the bass's cadence; the Art of Fugue adds a **free coda** (3 / 12 bars); 1075 is
   perpetual. → §7.1 gains `close: follower_completes` as the corpus default for accompanied
   canons, `appended` (the unified close) and `free_coda` as the alternatives (R-10).
6. **Length:** ground / riddle canons 7–13 bars; Goldberg 32 or 64 (the variation frame); Art of
   Fugue 81–145; per tonos 6 × 8 + 1. → `body_bars` bands per preset family, mined (R-9).
7. **The generator may be the cantus** (BWV 1087, 1076): a given line with images under inversion
   / retrograde / augmentation. The §3.1 model already says so (`material: cantus` + images).

---

## 3 · The general model

### 3.1 One sentence

> A canon is a set of **generator lines** (composed), a set of **image voices** (each the image of
> one generator under one **transport map**), zero or more **cantus voices** (given lines) and zero
> or more **free voices** (composed last, against everything fixed), over a **time structure**
> (open, periodic, or spiral) and a **key plan**; the engine composes the generators so that every
> image is gate-clean against every other sounding voice, then realises the free voices, then
> asserts the derivation invariant.

Every named canon type is a row of data under this sentence (§3.4). The engine has no branch on
a type name (M010 direction): it reads maps.

### 3.2 The transport map

The pitch representation is the weaver's **diatonic geometry** (`weaver_algorithm.md` §2.1,
`weave.weave_line.WeaveLine`): a line is 1-based degrees, whole-note durations and cumulative
diatonic **pitch-levels** (staff positions, octave-unwrapped); placement into MIDI is
`weave_place.realize_line` via the L025 `diatonic_pos_to_midi` path. The canon engine adds no
second pitch model (L017): a transport map is an affine map on (time, staff position).

```
time:   t'   = delay + scale * ( t                      if not reverse
                                  span - t - duration    if reverse )      scale in Q>0, delay >= 0
        dur' = scale * dur
pitch:  p'   = level + ( +p    if not inversion
                         -p    if inversion )     level in Z (diatonic steps; 7 per octave)
        seat: the image's pl=0 reference sits in seat_octave (chosen by the seating layer, §6)
mode:   tonal  -- p' is a staff position in the SHARED local key; accidentals are the slot's
                  (raised leading tone etc., exactly `canon_seat.slot_pc` today = the weaver's
                  ficta). The follower stays in key. Bach's default for every non-octave canon.
        real   -- p' is a semitone shift (the follower keeps the leader's exact intervals).
                  Legal (corpus §2.4 item 2) for level in {0, +-4, +-7k} (unison, fifth, octaves:
                  where Bach's canons ARE real), for any `inversion` (a chromatic axis: the
                  Offering riddle, BWV 1077, half of BWV 1087) and under a spiral (§3.3), where
                  the image voice's local key is itself shifted. Any other request (a real canon
                  at the second or the sixth) is REFUSED at load (L021): no such canon is attested.
```

`WeaveLine` already has `transposed(line, level)` (`weave_line.transposed` deleted at the parts core's W, 2026-09-30: no caller), `inverted(line, axis)` and `sliced`; the map
adds `time_scaled`, `reversed` and `delayed` (spec §3, `canon_map`). Composition of maps is a map, so a canon
"per augmentationem contrario motu" is one map `{scale: 2, inversion: true, level: k}`.

**Delay is in whole-note units** (definitions §14), never bars: Bach's canons are at a bar, half a
bar, a beat. **Level is in diatonic steps**: `0` unison, `4` fifth above, `-3` fourth below, `7`
octave above, `-7` octave below (definitions §6 degree convention, §10 voice index convention).
The shipped `interval_semitones: -12` is `level: -7, mode: real`, identical to `mode: tonal`.

### 3.3 The time structure and the key plan

| `time_structure` | Meaning | Solver consequence | Close |
|---|---|---|---|
| `open` | finite: the generator spans the body; images run past its end by their delays | no wrap | the tail of every image past `body_bars` is dropped and the unified close is appended (§7) |
| `periodic` | perpetual (*canon perpetuus*, circular): the generator is one cycle; every voice repeats it | the images of the cycle's end sound against the cycle's start: wrap-around verticals | none: the engraving marks the repeat; the audition renders `cycles` turns and may append the close after breaking out |
| `spiral` | *per tonos*: as periodic, but every turn is the previous one transposed by `step` (real, semitones) | wrap-around verticals are checked **transposed by `step`** (the follower's tail in turn c sounds under the leader's head of turn c+1) | as periodic; `cycles` defaults to the least c with `c*step == 0 (mod 12)` (6 for a tone, 4 for a minor third, 3 for a major third, 12 for a fifth) -- the "trailing step" family is the set of admissible `step` values, all data |

**Sections and the leader/follower exchange.** `sections: N` (default 1) splits an `open` body
into N equal parts at the double bars; each section carries its own **voice permutation** of the
image maps (`exchange: [[0, 1], …]`), so the second half of Goldberg 12 / 24 / 27 and the Art of
Fugue canons — the lower voice now leading, the upper following an octave up — is one row of
data. The solver treats a section boundary as a span boundary with the maps re-assigned; the
derivation invariant is checked per section (§9).

| `key_plan` | Meaning |
|---|---|
| `single` | one key throughout (the shipped canon) |
| `journey` | a planner-drawn key journey (the imitative Form's `journey_labels` machinery, dwell-weighted from `data/mined`); the generator's continuation cells are transported into each station (§4.2) and the images follow them |
| `spiral` | implied by `time_structure: spiral`; the key rises by `step` per turn |

`harmonic_grid`: `ground` (the shipped periodic progression, kept as the special case that makes
`distance == ground period` *sufficient* for a periodic solve) or `inferred` (the grid is read off
the fixed canonic voices after the solve, slot by slot, and serves the free voices, the checker's
harmony rules and the unified close's key/cadence protos).

### 3.4 Every canon type as data

| Type (Latin / Bach's title) | generators | image maps | other voices | time / key |
|---|---|---|---|---|
| canon at the unison / second / ... / ninth, above or below | 1 | `{delay: d, level: 0 .. +-8}` | optional free bass | open, journey |
| canon in contrary motion (*per motum contrarium*, *al roverscio*) | 1 | `{delay: d, inversion: true, level: k}` | -- | open |
| crab (*cancrizans*) | 1 | `{delay: 0, reverse: true, level: 0}` | -- | open only (needs the span) |
| table canon (retrograde inversion) | 1 | `{reverse: true, inversion: true}` | -- | open |
| *per augmentationem* (usually *contrario motu*) | 1 | `{delay: d, scale: 2, inversion: true}` | -- | open; the augmented image spans twice the generator, so the body is the image's span |
| *per diminutionem* | 1 | `{delay: d, scale: 1/2}` | -- | open; the fast image overtakes -- it is written as the **leader** (the generator IS the slow line) |
| mensuration canon | 1 | `{delay: 0, scale: s}` for s in `{1, 2, 3, 4}` or `{1, 3/2, 2}` | -- | open |
| canon a 3 / a 4 on one leader | 1 | `{delay: k*d, level: k*l}` for k = 1..n-1 | -- | open or periodic |
| double canon | 2 | two images per generator | -- | open |
| triple canon (a 6) | 3 | two images per generator | -- | **out of the `voice_count in {2,3,4}` cap -- ruling R-3, §12** |
| accompanied canon (the Goldberg model) | 1 | 2 images | 1 free bass | open, journey |
| canon on a cantus firmus (*in unisono* over the royal theme; BWV 1087 on the Goldberg bass; BWV 769) | 1 | 2 images | 1 cantus | open (the cantus fixes the body) |
| *per arsin et thesin* / stretto canon (*sine pausa*) | 1 | `{delay: < 1 bar}` (a beat, a half-bar) | -- | any |
| *canon perpetuus* (circular) | 1 | any | any | periodic |
| *per tonos* (spiral, "different trailing steps") | 1 | any | optional cantus (the royal theme) | spiral `{step: 2, cycles: 6}`, or `{step: 3, cycles: 4}`, `{step: 7, cycles: 12}` ... |
| finite | any | any | any | open + close appended |
| infinite | any | any | any | periodic / spiral, no close |
| enigma (*quaerendo invenietis*) | any | any | any | + `presentation: enigma` (§10): the leader is engraved alone with the rubric; the solution is a separate artefact |

Any cell of this table combines with any other (a spiral canon in contrary motion at the fifth over
the royal theme is a legal row). The engine's only structural limits are the `voice_count` cap,
the compass of the consort (§6) and the search budget (§4.4), each refused loudly (L021).

---

## 4 · The solver

### 4.1 What is searched, and what is not

The shipped placer searches **per note** (5 seats within +-2 steps of a chord-sequenced target).
The general solver searches **per cell** under certification transport (`weaver_algorithm.md` §0):
the generator's continuation is a sequence of **cells** -- slices of the subject (and of its
countersubjects where the library supplies them) under diatonic transposition, optional inversion,
and a seat -- and the variables are the cell choices and their transport coordinates, never the
individual pitches. Consequences:

- The leader is **motivically saturated by construction** (Bach's canons are made of the head);
  no seat tolerance dissolves the motive (closes CI-6).
- The domain per span is small (cells x levels x seats, tens not thousands) so backtracking is
  affordable (closes CI-4).
- The gate remains the sole authority: every candidate's images are checked with the checker's own
  rules through `weave_gate.gate_faults` on the touched window (D010, L017).

Per-note freedom survives in exactly one place: the **link** notes between cells (at most a beat),
whose candidates are scale seats by step from the cell's last note -- the operator's "gestures not
statistics" applies: a link is a gesture, not a walk.

### 4.2 Variables, domains, order

Let `G` be a generator with a planned **span schedule** (A005: drawn in the planner):
`opening` (the subject verbatim, `subject_length_bars`, no variable) then spans `s1 .. sm`, each
carrying a key station from the key plan and a rhythm budget. For each span the variable is a
**cell transport** `(cell_id, level, inversion?, seat_octave)` from the cell vocabulary
`V(G)` = `{sliced(subject, a, b)} + {countersubject slices}` with at least 2 notes per cell; the
domain is filtered to cells whose duration fits the span's budget (a cell may be padded with one
link note, never truncated mid-note -- R016 at the cell boundary).

**Order.** The constraint between generator notes i and j exists iff some image of i overlaps
some image of j in real time. Whichever of i, j is placed later carries the check, so **any total
order is complete**: the solver never needs a constraint it cannot evaluate. Order therefore only
sets search *efficiency*, and is a strategy chosen from the map set (spec §4):

| map set | order | why |
|---|---|---|
| delays only (direct, inversion, at any interval) | generator index (left to right) | the images of i lie later than i; the check at j sees everything |
| any `reverse` map | outside-in: `0, n-1, 1, n-2, ...` | the reverse image of i overlaps the direct note near n-1-i; pairing them keeps the deferred constraint depth at 1 |
| any `scale != 1` map | index order of the **fastest** voice's material | the slow image of i is met by later fast notes; index order keeps the deferral bounded by `scale` |
| `periodic` / `spiral` | index order, wrap constraints deferred to the last span | the first span is composed with no wrap knowledge; the last span pays; the budget (§4.4) bounds it |

### 4.3 The check

Placing cell `c` in span `s` mints its images in every image voice of `G` (and, for `periodic` /
`spiral`, the wrapped copies transposed by the twist). The window is the union of those images'
real-time extents, widened by one bar of lookback for D013's common-offset parallels. The gate is
`weave_gate.gate_faults(notes=window + fixed notes overlapping it, metre, compass)` filtered to
`PAIR_GATE_HARD_KINDS`; a non-empty result rejects the candidate. Soft counts (the shipped
`seat_penalty` "soft clash" idea) become the **cost** that orders surviving candidates:

```
cost = w_clash * soft_clashes + w_arch * |seat - register_target| + w_fidelity * (cell is not a head)
```

with the three weights in the genre YAML under `canon.solver` (A003), defaults in
`common/constants.py`.

> **As built (§11.8).** The fidelity term reads against the SPAN's drawn family, not a fixed
> "head" — `w_fidelity * (cell is not of this span's family)`. A single family for the whole body is
> its degenerate case and cannot break a walk out of a repeated cell. `soft_clashes` is
> `canon_gate.soft_counts` (the shipped `_clashes` count generalised over all fixed voices); it was
> hardcoded to 0 from Stage 2 until then, so `w_clash` ordered nothing (§11.7).

### 4.4 Search

Depth-first with forward checking over the span order, candidates by ascending cost, deterministic
(A005: the only RNG is the planner's span schedule and the subject draw). On exhausting a span's
domain the solver backtracks one span; a node budget (`canon.solver.node_budget`, default in
constants) bounds the walk. Exhausting the budget is a **refusal**, not a relaxation: the draw
(§8) tries the next admitted subject exactly as `canon_draw` does today, and after its budget
refuses with a message naming the map, the span and the fix (L021).

### 4.5 Feasibility at the draw (kept from #0136, generalised)

`canon_admit.refusal(subject, spec, compass, centres)`: the reason the subject's own images under
the map set, over the subject's span, are NOT gate-clean -- or `None` when they are; the reason names
which gate refused, the seat or the clash (#0354). The images are gate-clean -- the weaver's stretto table (`weave_stretto.stretto_entries`, §4.4 of its design)
generalised from `{delay in {1/4, 1/2, 3/4}, direct}` to the canon's `(delay, level, inversion,
scale, reverse)`. A subject that fails is not this canon's subject; the draw moves on. This is the
operator's *stricter than stretto* requirement made exact: the library's stretto certification is
the `delay`-only column of a table the canon engine reads in full.

### 4.6 What is different from the weaver, and why not just use it

The weaver transports a **certified complex** and never edits material; its plan space excludes
"cyclic coordinates" by design (`weaver_algorithm.md` §0, *the loop*). A canon's images are
cyclic in exactly the sense the weaver excludes (the follower *is* the leader again), and its
leader is *composed*, not certified in advance. So the canon engine is a **sibling station engine**
that shares the weaver's geometry (`weave_line`), seating (`weave_place`), gate (`weave_gate`) and
placed-note type (`weave_note.Placed`, whose `role`/`prov` carry the dux/comes provenance for the
trace and the engraving), and adds the map algebra, the cell search and the derivation invariant.
Nothing in `src/weave/` changes.

---

## 5 · Where it plugs in (the seams, with what each one needs)

The engine keeps `form: canon` and the `CanonModel` registry entry (`composition_model/__init__.py`)
and re-implements the Form contract (`composition_model/base.py`) as follows. Nothing outside the
canon package changes shape; four seams gain a canon *reader*.

| Seam | Today | General engine |
|---|---|---|
| `brief_resolver._resolve_canon_lock` → `ResolvedBrief.canon` | `CanonLock(distance_bars, interval_semitones)` from the `canon:` block, validated against `ground:` | `CanonSpec` (§10) from the `canon:` block or a preset, validated against `voice_count`, metre and the consort's body topology. `brief.canon is not None` stays the M010-clean membership signal every other seam already keys on (#0340). A v1 block is **translated**, not refused: `distance_bars: 4` → `delay = 4 · bar_length`; `interval_semitones: -12` → `level: -7, mode: real` |
| `generate_pair` | `draw_canon_pair`: rehearse the whole piece per subject | `canon_engine.draw_engine_pair`: `canon_admit.refusal(subject, spec, ...)` per subject (§4.5); the whole solve is NOT run at the draw |
| `body_bars` | `canon_length`: 5–7 ground cycles + 2 | `open`: `--bars`/scope minus the appended final (#0346 pattern), else the corpus-mined canon length band (§2). `periodic`/`spiral`: `cycles · cycle_bars` |
| `plan_spine` | one key, zero cadences | `key_plan` → the key journey (`single` / `journey` via the inherited `journey_labels` + `allocate_key_bars` / `spiral`); `open` → ONE final `CadenceSpec` at `body_bars`, then `close_append.append_final_cadence` (the ritornello pattern, `ritornello_model.py:109-118`); `periodic`/`spiral` → zero cadences |
| `build_spans` | tiles the ground; `plan_harmonic_grid` | draws the **span schedule** (A005: the one RNG use), runs the **solver** (deterministic), stores the `CanonSolution` on the plan (generators as `WeaveLine`s, maps, seats), and returns `PlanSpans` whose `entries` are one `EntrySpec` per image entry (`delay` = the map's delay — the slot already exists, `domain_plan.EntrySpec.delay`; `treatment` from `TREATMENT_VOCABULARY`: `imitation`/`stretto`/`inversion`/`augmentation`/`diminution`/`retrograde`), and whose `harmonic_grid` is the `ground` grid or the **inferred** grid read off the solution (`canon_grid_infer`) |
| `render_model_body` | `build_canon` again, then the invariant | emit the images from the solution (`weave_place.realize_line` per image, pure), truncate past `body_bars` (R016), solve the free voices (§5.1), assert the derivation invariant (§9), trace `Placed.role`/`prov` per voice |
| `register_driver_step._canon_plan` | one band for both voices | a per-voice `RegisterFrame` from the solution's seats (still report-only, regime `legacy`, until the N-voice frame of `register_authority.md` §6.8 lands); `attach_register_plan`'s `brief.canon` guard unchanged |
| close (`driver._render_cadences`) | none (private coda) | the unified appended close, N-voice retrieved final (`unified_close.md` §"The canonical target"); nothing canon-specific |
| checker (`driver_pipeline._gate_and_score`) | `check_piece` with `harmonic_grid=plan.harmonic_grid` | unchanged call; `voice_bodies` from the consort decides L004 (since the parts core's K9a the formation's pair input, `checker.pair_scope.formation_scope`: the same-body pairs, oriented by the body's order; `nvoice_parts.md` S10.6 items 85-86); a `crossing_exempt` preset (R-4, §12) declares its IMAGE pairs on the plan, and `driver_spans` stamps them on the body spans as a pair-scoped exemption -- the free bass is not an image, so its crossings still report (#0356) |
| annotation | none | `annotation.model.Span` on `LAYER_THEMATIC` per image voice: `"dux"`, `"comes a 5 sopra, 1 bar"`, `"cantus firmus"`, `"free"` — from the solution, so the label always matches the music (the annotation validator's rule) |
| CLI | `--genre canon` | unchanged; variants are genre YAMLs or `--canon-preset <name>` (a `data/canon/presets/*.yaml` stem overlaying the genre's `canon:` block, A003). There is no `--voices`; voice count stays a genre scalar (axes.md §6). *(As built: the variants are the `variants:` of `data/genres/canon.yaml`, chosen with `--variant`, each naming its preset in its `canon:` block; `--canon-preset` was not built.)* |

### 5.1 Free voices, cantus voices

A **cantus** voice is a generator with **given** material (a `WeaveLine` from `data/cantus/<name>.yaml`,
mined from the corpus where the source is Bach's — the royal theme, the Goldberg bass, *Vom Himmel
hoch*) and one identity image; it enters the solve as fixed notes before any composed generator.

A **free** voice is composed **after** every canonic generator is solved, by the episode
counterpoint solver behind the injected `counterpoint_solver.CounterpointSolver` protocol:
`solve_voice(rhythm_grid, knots, existing_voice, pl_low, pl_high, opening_degree, metre, mode,
config, chord_tones_per_beat=…, frozen_neighbours=…)` (`src/counterpoint_solver.py:41-66`) —
one line through a rhythm grid against an `ExistingVoiceGrid` plus an ordered tuple of
`FrozenNeighbour`s (`episode/solver_types_data.py:22-60`). The PITCH-CLASS costs — dissonance,
parallel-perfect, direct-perfect, interval quality — fold over every neighbour; the REGISTER facts —
the spacing cost, the hard spacing ceiling and the voice-crossing cost — are measured against the
ADJACENT neighbours only, the nearest voice on each side at that grid position
(`episode.solver_adjacency.adjacent_neighbours`, 2026-09-05). For the free bass that is the LOWER canonic
voice: it does not stand in the gap to the voice a tenth or an octave above that one, so it is not
priced on it and is not bounded by it. That is exactly "a bass under two fixed canonic voices". Its inputs are the inferred grid's chord tones per beat, a rhythm from the span
schedule (the free bass's rhythm is *data*: the Goldberg bass walks in crotchets and quavers — §2),
and the fixed voices as neighbours.

*(Built §11.10, and this is what the accompanied genres now do.)* The chord tones it is pulled
toward come from the piece's ONE grid — inferred from the pair itself (`canon_grid_infer`) — read
with `declared_only=True`, so a natural a semitone below a chord pitch class counts only where the
slot declares that raise; without that a plain tonic makes degree 7 a "chord tone" and the bass is
pulled onto a leading tone under a chord that has none. Each motivic statement anchors to that
grid's own root at the statement's start rather than to a per-phase surrogate. And the realised MIDI
passes through `spell_line` against the grid before the note is built: that is the CHANNEL the free
bass never had. Every note used to realise straight through a diatonic position map, so a declared
accidental could not sound whatever the plan said, and the bass's zero chromatic content was a
structural fact about the code rather than a musical fact about the piece. The weaver is **not** the free-voice realiser: it has no
input for externally fixed lines (`weaver_search._assemble` accumulates only its own
candidates) and its contract forbids one (`weaver_algorithm.md` §0).

---

## 6 · Register and crossing

The band cage goes (CI-5). Register is the **seating layer's** business, per image voice:

- each image voice seats its material by `weave_place.seat_to_apex` inside its **own compass**
  (`Scoring.voice_compass()`, per body) under the arc's `register_apex`, or by `seat_octave_for`
  toward a centre when no apex is planned. **That centre is the preset's own map, not an authored
  interval** (`canon_compass.seat_centres`, #0354): the upper image voice takes the instrument's
  tessitura anchor and every other is transported from it by the real semitones of its offset
  difference, an inverted map's mirror about the axis folded into the same number. On a keyboard the
  compass the seat sits INSIDE is the whole instrument -- both hands are one body -- so the register
  is chosen, never clamped, exactly as the next bullet says;
- the seat is a solver variable per span (§4.2), and `|seat − register_target|` is a cost term, so
  the register arch is *chosen*, never clamped (the register campaign's #0335 lesson);
- **unison collapse** is a cost (count of `voice_unison` faults in the window), never a cage.

**Crossing is decided by L004, not by the canon.** The engine computes each image pair's
*crossing class* from the map alone: `structural` when the images must cross (|level| < 7, any
`inversion`, any `reverse`, any `scale ≠ 1` — the follower's register sweeps through the leader's)
and `seatable` otherwise (|level| ≥ 7 direct: a seat keeps them apart, as today). At load, a
`structural` pair on a **shared-body** consort is a refusal naming the fix ("a canon at the unison
on one keyboard needs two hands in one register: choose a distinct-body consort, e.g.
`violin_duo`, or rule the pair crossing-exempt") — unless ruling R-4 (§12) marks canonic pairs
`crossing_exempt` (the L004 "intentional and marked" clause). Bach's own practice is the
distinct-body answer (*a 2 violini in unisono*; the Goldberg canons on two manuals).

---

## 7 · The close

### 7.1 Finite canons (`open`)

The body is `body_bars`. Three attested close modes, all data (`close:`), the private 2-bar coda
template (CI-7) deleted under every one of them:

| `close` | What happens | Corpus |
|---|---|---|
| `follower_completes` | the leader's material ends `delay` before `body_bars`; every follower **completes its image** to the body's last bar (the lock holds to the end); the free bass carries the final cadence under the follower's last notes, composed by the free-voice solver against the inferred grid's cadence slot (§5.1). No stamp is appended. | the Goldberg canons: 8 of 9 hold the lock to the final bar (§2.1); the corpus **default for accompanied canons** |
| `appended` | every image is truncated at `body_bars` (R016) and the **unified close** appends the retrieved N-voice Bach final (`close_append`, `unified_close.md` Stage 3) | the engine's one shared mechanism; the 2-voice rows, where no bass can carry the cadence |
| `free_coda` | as `follower_completes`, then `coda_bars` of free counterpoint for every voice, composed by the free-voice solver, landing on the appended final | the Art of Fugue canons (3 and 12 bars, §2.2) |

The derivation invariant covers the strict body (up to the last image note under
`follower_completes`, `body_end` otherwise), exactly as today's `body_end` parameter does. A
`--bars` request is honoured as `body_bars = requested − appended bars` (the #0346 pattern; the
canon joins that finding's fix rather than re-inventing it). Which mode a genre defaults to is
ruling R-10 (§12).

### 7.2 Perpetual canons (`periodic`, `spiral`)

No close is appended. The plan carries `cycles`; the render emits `cycles` turns (a spiral returns
home on the last); the engraving marks the repeat and the rubric (*canon perpetuus* / *per tonos*).
The audition needs a stop: `close: appended` on a perpetual canon renders `cycles` turns, then
breaks out and appends the final exactly as §7.1 — a performance decision recorded as data. The
self-consonance of the wrap (the leader's tail against its own head) is the solver's last-span
constraint (§4.2), so a perpetual canon's leader *is* the stricter-than-stretto subject the operator
named, found by search rather than demanded of the library.

---

## 8 · Material

- **The opening is the subject, verbatim.** The leader's first `subject_length_bars` are the drawn
  library subject with no variable; the follower's entry is its image. The listener hears a subject
  and hears it imitated — the thing the shipped canon never does (CI-6).
- **The continuation is cells of the subject** (and of its countersubjects, CS1/CS2 from the 2v/3v
  library frames) under transport: heads sequenced by step (Fortspinnung), tails, inversions where
  the map set already contains inversion (so the material and the device agree). The cell vocabulary
  is `sliced(subject, a, b)` for every window of ≥ 2 notes, plus the CS slices; the planner's span
  schedule draws *which* family each span prefers (a distribution, A005), the solver chooses the
  instance. *(Built §11.10: **Fortspinnung is a family**, `seq` — a head cell restated a fixed
  diatonic step down, two or three times (`canon_vocab_seq`). Until it existed, "heads sequenced by
  step" was written here and nowhere else: nothing in the vocabulary restated a placed cell
  TRANSPOSED, so however the schedule was drawn the idea could only recur at pitch or not at all.
  A solo pair has no countersubject, so `cs` is filtered out of its distribution rather than
  mislabelling more of the same line.)*
- **Links** between cells are ≤ one beat, by step from the cell's last note, scale seats of the
  slot — a gesture, not a walk. *(Built §11.8: `canon_span_domain.linked`, offered wherever a link
  completes the span the cell sits in. Unbuilt from Stage 2 until then, which is why every cell butted
  onto the last and no figure could re-enter at a new pitch level.)*
- **Rhythm** is the cell's own; augmentation / diminution / mensuration scale it per image; the
  free bass's rhythm is a mined per-type distribution (§2).
- **A voice may STOP.** *(Built §11.10.)* `durations` is the inter-onset interval, so a line
  carrying only it can never rest: the next note simply follows. `WeaveLine.sounding` is the
  per-note SOUNDING length beside it — `sounding[i] ≤ durations[i]`, the difference being silence,
  `None` meaning legato — and the rest travels through the canon like every other property of the
  material: the slice keeps it, the transports carry it, the generator appends it, the image mint
  takes its ONSETS from the interval and its LENGTHS from the sounding, and the derivation invariant
  re-mints through the same function, so a strict canon stays strict while breathing. Nothing
  downstream shortens a note (D008): by the time the notation path sees it the voice simply has a
  gap, which `output.rest_fill` already engraves and `hidden_rest_indices` already declines to hide.
- **The library is no longer the source for the ENGINE genres.** *(Built §11.10.)* All seven draw a
  COMPOSED product-A subject (`intricacy: solo`, the sg design's own line — the canon family draws
  product A), whose duration window, seam breath, that breath's rest and close arrival are one draw
  per subject from the CANON rhythm mine (`subject_rhythm_source: canon`). Every measurement in
  §11.6–§11.9 and Bob's verdict were made on a library sixteenth prize, which is the material Bob's
  *"fourteen bars without a rest, without a long note"* was describing. The shipped `canon` genre
  keeps the library (R-1). The draw filter is `canon_admit.refusal(subject, spec, ...)` (§4.5). The prize certificate (invertible at 10 and 12, self- and
  mirror-strettable) is a good *prior* for canonic subjects and is kept as the pool; it is not the
  test, because `evaluate_stretto_offset` cannot parametrise the imitation interval
  (`subject_dcp_stretto.py`, fixed reference registers) — `canon_admit` is the general test and may
  later be certified offline into the manifests as a `canon_admits` column beside `stretto_offsets`.

---

## 9 · The invariant, generalised, and the enigma solver

**Derivation invariant.** For every image voice `v` of generator `G` with map `T`, over the strict
body `[0, body_end)`:

```
multiset{ (T.time(n.onset), realize(T.pitch(n.pos), seat_v, slot), T.dur(n.duration)) : n in G }
   ==  multiset{ (m.onset, m.pitch, m.duration) : m in notes, m.voice == v, m.onset < body_end }
```

— the shipped bijection (`canon_invariant.canon_breaches`) with the shift replaced by the map and
the pitch realised through the **independent** L025 path (`diatonic_pos_to_midi` + the slot's
accidentals), so the checker re-derives every image from the plan's generator and map and never
trusts the emitter (E007). Cantus voices: identity with the given line. Free voices: exempt from
the derivation (they are gate-checked, not derived). Wrapped copies (`periodic`/`spiral`) are
images too, transposed by the twist. Reject fixtures, one per map term: a follower note off by a
step (level), by a beat (delay), mirrored wrongly (inversion axis), at the wrong speed (scale), the
wrong way round (reverse), un-twisted on the second turn (spiral), a cantus note altered, a dropped
and an added image note; and a negative control that a mutated *free* note raises nothing.

**Enigma solver.** `canon_enigma.solve(leader, key, metre, compass, candidates) →
list[TransportMap]`: for a candidate grid of maps (delays in beats up to the leader's span, levels
−9..+9, inversion on/off, reverse on/off, scale in a small set), the maps whose images of the
leader are gate-clean. Pure, deterministic. Three uses: the **riddle engraving** (`presentation:
enigma` engraves the leader alone with the rubric *quaerendo invenietis* and writes the solution set
as a sidecar artefact — the answer is a fact of the leader, not a secret the engine keeps); a
**fixture generator** for the invariant (every solution is a strict canon by construction); and,
later, a **draw objective** (a leader admitting ≥ 2 solutions is Bach's *canon a 2 quaerendo
invenietis*) — ruling R-7.

---

## 10 · The data

### 10.1 The `canon:` block (v2)

```
canon           ::= preset: STRING                       # data/canon/presets/<stem>.yaml, overlaid
                  | generators: [generator+]
                    voices: [voice+]                     # exactly voice_count entries, indices 0..N-1 once each
                    time_structure: time_structure
                    key_plan: "single" | "journey" | "spiral"
                    harmonic_grid: "ground" | "inferred"
                    close: "follower_completes" | "appended" | "free_coda" | "perpetual"   # §7
                    coda_bars: POS_INT                     # free_coda only
                    sections: POS_INT                      # default 1; open only (§3.3)
                    exchange: [[INT+]+]                    # one voice permutation per section after the first
                    presentation: "plain" | "enigma"
                    solver: { node_budget: POS_INT, w_clash: NUM, w_arch: NUM, w_fidelity: NUM }
generator       ::= id: STRING
                    material: "subject" | "cantus"
                    cantus: STRING                       # data/cantus/<stem>.yaml, required iff material == cantus
                    span: "body" | "cycle"
voice           ::= voice: INT                           # definitions §10: 0 = top
                    kind: "image" | "free"
                    from: STRING                         # a generator id, required iff kind == image
                    time:  { delay: FRACTION, scale: FRACTION, reverse: BOOL }    # whole-note units; defaults 0, 1, false
                    pitch: { level: INT, inversion: BOOL, axis: INT }             # diatonic steps; axis a degree, default 1
                    mode:  "tonal" | "real"              # default tonal
time_structure  ::= { mode: "open" }
                  | { mode: "periodic", cycle_bars: POS_INT, cycles: POS_INT }
                  | { mode: "spiral",   cycle_bars: POS_INT, step_semitones: INT, cycles: POS_INT? }
```

Refusals at load (L021, each naming the fix): a voice index missing or repeated; an image whose
`from` names no generator; a generator with no image; `mode: real` with `level` not in
`{0, ±4, ±7k}` on a non-inverted map outside a spiral (§3.2); `reverse` outside `open`;
`sections > 1` outside `open`, or an `exchange` that is not a permutation of the image voices;
`coda_bars` without `close: free_coda`; `scale <= 0`; a spiral whose `cycles` is absent and whose step
does not divide 12; a `structural` crossing class on a shared-body consort without R-4;
`harmonic_grid: ground` without a `ground:`; `close: appended` under `presentation: enigma` (the
riddle has no close); the count of voices ≠ `voice_count`.

### 10.2 Presets (`data/canon/presets/`)

| stem | rows |
|---|---|
| `octave_below` (the shipped canon, v2 form) | 1 generator; v0 `{delay: 1, level: 0}`, v1 `{delay: 0, level: -7}`; open; single; ground |
| `goldberg_fifth_inverted` (var. 15) | 1 generator; v0 `{delay: 1/2, level: 4, inversion: true}`, v1 `{delay: 0}`, v2 free bass (its grid is `canon_bass_plan.mixed_grid`; the preset key `rhythm:` was parsed and never read, deleted 2026-10-03); open; journey; inferred |
| `unison_violins` (BWV 1079, *in unisono*) | 1 generator + cantus `royal_theme`; v0 `{delay: 1, level: 0}`, v1 `{delay: 0}`, v2 cantus; open; single |
| `crab` (BWV 1079 cancrizans) | v0 `{delay: 0}`, v1 `{reverse: true}`; open |
| `augmentation_contrary` (BWV 1079 / 1080) | v0 `{delay: 1, scale: 2, inversion: true}`, v1 `{delay: 0}`; open |
| `mensuration_3` | v0 `{scale: 1}`, v1 `{scale: 2}`, v2 `{scale: 3}`, delay 0; open |
| `per_tonos_tone` (BWV 1079) | cantus `royal_theme`; v0 `{delay: 1, level: 4}`, v1 `{delay: 0}`; spiral `{cycle_bars: 8, step_semitones: 2, cycles: 6}` |
| `per_tonos_minor_third` | as above with `step_semitones: 3, cycles: 4` |
| `perpetual_octave` | v0 `{delay: 1}`, v1 `{level: -7}`; periodic `{cycle_bars: 8, cycles: 3}`; `close: appended` |
| `double_fourth_fifth` | generators A, B; v0 A `{delay: 1, level: 3}`, v1 A `{}`, v2 B `{delay: 1, level: 4}`, v3 B `{}`; open; voice_count 4 |
| `enigma_fifth` | as `goldberg_fifth_inverted` without the bass; `presentation: enigma` |

Presets default to `close: follower_completes` when a free voice is present and `appended`
otherwise (R-10); `goldberg_*` rows carry `sections: 2` with the midpoint exchange where the
corpus row does (§2.1). Every preset is a **row**, not a module. A genre YAML is `canon: {preset: goldberg_fifth_inverted}`
plus its own metre / consort / voice_count / subject frame; `--canon-preset` overlays at the brief.

---

## 11 · Migration — additive, staged, ear-gated

Standing constraint (operator rulings, `way_of_working.md`): *additive, never replacing*; *implement
the ruling, not its generalisation*. The shipped canon keeps composing until the new engine has
been auditioned against it (A/B ranking, the operator's instrument), and only then is the old
treatment deleted — with the operator's explicit approval at that gate.

| Stage | Builds | Gate |
|---|---|---|
| 0 | `canon_spec` v2 loader with the v1 translation; `CanonSpec` on the brief beside `CanonLock` | every current genre resolves byte-unchanged; reject fixtures for every §10.1 refusal |
| 1 | map algebra (`canon_map`), image minting (`canon_image`), the **general invariant**, the enigma solver | the shipped canon passes the general invariant as the `level: -7, delay: 4 bars` special case; one reject fixture per map term |
| 2 | the cell solver for one generator, delay-only maps, `open`, `single`, no free voice; the unified close; per-voice register frame | **A/B by ear** vs the shipped canon on the three pinned seeds; the RED test `check_composed_canon_is_strict_and_clean` goes green *by design*, not by edit (R-2) |
| 3 | intervals ≠ octave, inversion, `journey`; crossing class + consort refusal (R-4) | a Goldberg-model 2-voice canon at the fifth in contrary motion, error-clean, auditioned — **intervals + inversion BUILT 2026-09-03 (§11.2): `canon_third`, `canon_contrary` on `violin_cello`, distinct-body register via `canon_compass`; `journey` deferred as the next step. Register REWRITTEN 2026-09-05 (#0354): the keyboard gate is the instrument's compass and the seat is the preset's map, so a keyboard canon at the third is no longer refused at the draw** |
| 4 | free voices via `solve_voice`; cantus voices; inferred grid | the accompanied canon (3 voices) and *in unisono* over the royal theme |
| 5 | `scale`, `reverse`, the outside-in order | crab, augmentation in contrary motion, a mensuration canon |
| 6 | `periodic`, `spiral`, the twist; engraving rubric + repeat | *per tonos* at a tone and at a minor third, back home after 6 / 4 turns |
| 7 | two generators (double canon, 4 voices); `presentation: enigma` | a double canon; a riddle engraving with its sidecar solution |
| — | **delete** `canon_band`, `canon_cells`, `canon_seat`, `canon_line`, the coda half of `canon_spans`, the v1 lock's two refusals | after Stage 2's ear gate, with approval |

Each stage: new modules ≤ 80 SLOC / functions ≤ 30 (M008 — measure directly: since #0279 a module
absent from HEAD is NEW, but `gitdate` still fails open on unknown provenance — no resolvable HEAD, a
dateless shallow clone), unique filenames (M006), tests written as built and run at the gate only,
one confirming compose predicted on paper first, Bob → Chaz, log entry, approval to commit.
**Regression anchors:** three pinned `--subject` prizes per stage (the weaver's procedure), diffed
for determinism only — never as acceptance (E008).

### 11.1 · As built — Stage 2 and the accompanied canon (2026-09-02, operator-approved)

Built and taken through the ear gate as the `canon_engine` Form. Its settings now live under `octave_accompanied` in `data/genres/canon.yaml`; the
shipped `canon` treatment is UNTOUCHED (still composes; delete only on the operator's word, R-1). Five
findings shaped what shipped, three of them corrections to this design's assumptions:

- **The 2-voice octave pair cannot carry a journey — the journey lives in a FREE BASS (R-5).** **This measurement is INVALID — §11.7:
  `soft_clashes` is hardcoded 0, so the cost's dominant term is dead and no weight could move it.** Measured:
  a register-target cost on the dux walk changed the output BYTE-for-byte nothing on the audition seed
  (the octave self-consonance gate, not any soft cost, decides the walk) — steering the pair is a dead
  lever. So the accompanied canon is the journey's home: the strict octave pair (voices 0-1) rides on
  top, a composed free bass (voice 2) carries the harmony. The pair modulating (§3.3 `key_plan: journey`
  on the *pair*) is REFUSED for the octave case; the key plan stays `single` and the journey is
  FUNCTIONAL-in-key (the bass walks `plan_journey` read as functional stations, the pair being diatonic
  home). `canon_engine` = `octave_accompanied` preset, `voice_count: 3`, consort `harpsichord3`.
- **`body_bars = lag × 4` is a FEASIBILITY ratio, not decoration.** The pair solve backtracks over
  `body/lag` self-consonance cycles: ~4 is fast, ~8 thrashes (delay 4 / 16 bars fast; delay 2 / 16 bars
  timed out). So a shorter lead-in *necessarily* gives a shorter piece — length and lag are coupled by
  the solve, and `body_bars_for` keeps the coupling. Shipped lag is 2 bars (a 2-bar lead-in) ⇒ ~10-bar
  piece.
- **The free bass is the shared episode `CounterpointSolver`, and it is MOTIVIC + alternating.** Not the
  mined-rhythm free bass of §5.1's first sketch: the bass ALTERNATES motivic subject statements (the
  subject's rhythm, contour root-anchored via `solve_voice`'s `figure_targets`) with free running
  passagework (Goldberg-gait walking cells), so all three voices share material (operator: liked both,
  "can I have both?"). `figure_targets` is a soft pull — it reproduces the subject's rhythm exactly and
  its contour gesturally, not a literal pitch-quote (a literal quote needs a cell-placer, unbuilt).
  Modules `canon.canon_bass_plan` (the plan: functional progression + alternating grid) and
  `canon.canon_bass` (the realisation: anchor, resample the fixed pair as `FrozenNeighbour`s, solve).
- **Bass register:** seated an octave below the pair's centre (`voice_compass` returns the whole
  keyboard for every keyboard voice, not a per-voice band); the pair FLOOR is ~2 octaves under the top
  and overran the solver's spacing ceiling → no solve. *(The ceiling half of that no longer holds: since
  2026-09-05 the ceiling is measured against the ADJACENT neighbour only, so the voice at the top of the
  pair no longer bounds how far the bass may sink — §11.10.)* The `is_above` neighbours keep the bass
  under the pair moment to moment, the lower of them charging the register facts.
- **Voice-count decoupling:** the dux subject is drawn at `voice_count 2` (`_SUBJECT_VOICE_COUNT`,
  `canon_engine.py`) whatever the genre's sounding count — the subject is the 2-voice pair; the free bass
  is composed, not drawn, so the 3-voice DCP subject frame is not needed (and is not swept).

The strict derivation invariant is unchanged and still asserted on every compose (it exempts the free
voice, §9). The report `harmonic_grid` stays the declared `ground`; a 3-voice accompanied canon draws
`chord_not_stated`/`voice_crossing` WARNINGS (tolerated, R-4/R-5), zero errors. The `inferred` grid
(§3.3) is still future work. Regression is the determinism diff on `canon_engine C` seeds 1000 / 42.

### 11.2 · As built — Stage 3, non-octave intervals + inversion (2026-09-03)

Built as three `canon_engine` genres, additive siblings of the octave canon (which stays byte-identical):
`canon_third` (a canon at the third, the follower a third above), `canon_contrary` (contrary motion,
the follower a diatonic inversion of the leader) and `canon_fifth` (a canon at the fifth BY inversion --
level 4 + inversion together, the design's Stage-3 gate example / Goldberg 15's type, verifying the
engine composes two transforms at once), all `voice_count: 2` on the `violin_cello` distinct-body
consort, all error-clean. Four findings shaped what shipped:

- **The interval carries the pair's harmony (§0, §3.4) — confirmed.** Where the octave pair doubles one
  line ("aimless"), a non-octave interval makes the two voices sound *different* pitch classes, so the
  pair states real two-part harmony with no accompanying voice. Bob (isolated, per-`.note`) reads both
  as "two clear, followable lines"; the contrary-motion pair earns the stronger verdict — "each line has
  an arc rather than a wriggle... both go somewhere" — the contrapuntal independence a parallel interval
  cannot give. `cell_images`' fast-path anchor gained the contour SIGN FLIP the inversion mirror needs
  (exact for tonal maps; the derivation invariant re-derives and agrees, so a contrary canon is strict).
- **Register is the CONSORT's, not a keyboard cage (§6) — the key Stage-3 mechanism.** A non-octave
  interval is a *structural* crossing (the images' registers sweep through each other), so a shared
  keyboard body FUSES the two voices: `seat_octave_for` moves in whole octaves toward each band's centre,
  and one keyboard's two bands admit the subject at the SAME octave, so the pair collapses (Bob heard the
  keyboard trial fuse). The corpus answer (R-4, Bach's two manuals / two instruments) is a distinct-body
  consort: `canon_compass.notional_compass` derives the per-voice band from the brief — a keyboard keeps
  the shipped split; a consort seats each voice in its own instrument's real compass, the same band the
  render gate uses. On violin/cello the two lines hold a twelfth of daylight and never fuse. Draw and
  render derive it identically, so the solve is deterministic; the octave keyboard canon is byte-unchanged.

  > **NARROWED 2026-09-05 (#0354).** The *fusion* was real but it was the AUTHORED OCTAVE's doing, not
  > the shared body's: both keyboard bands were an octave apart by construction, whatever interval the
  > preset declared, so a keyboard third sounded at the tenth and a keyboard fifth-by-inversion at the
  > twelfth. Seat the pair by its OWN map and a keyboard third sounds a third, in one register,
  > crossing -- which is what Bach's canons at the second, third and fourth on one manual do (the nine
  > Goldberg canons' pair medians: unison +1, second -2, third +5, fourth +10, fifth by inversion -12,
  > sixth -8, seventh +10, octave +12, ninth on two manuals +14 semitones; the bass 8 to 22 semitones
  > below the lower canonic voice). A distinct-body consort is still the right answer where the two
  > lines should hold their own registers; it is no longer the ONLY answer, and the preset's
  > `crossing_exempt: true` is the shared-body one. The R-4 load refusal is unchanged, and since #0356
  the same declaration also reaches the checker, pair-scoped to the images.
- **The harmony is still static — `key_plan: journey` is the unanimous next step.** *(SUPERSEDED
  2026-09-05 — it is NOT the next step. `key_plan: journey` was built entire @`647bf774` and parked on
  the operator's ear 2026-09-03/04, §11.3; the accompanied canon's harmonic travel — the applied
  dominants on the inferred grid, `canon_grid_applied` — was DROPPED, not parked, and deleted, §11.11.
  The grid stays in the home key, `src/canon/canon_grid_infer.py`. Kept below as the 2026-09-03 record
  of why it looked like the next step. Since 2026-11-24 both accompanied variants run
  `key_plan: journey` again, §11.14.)* Every Stage-2/3
  canon (octave, third, contrary) draws the SAME deep verdict from the operator's ear and Bob's: clean
  counterpoint, real vertical harmony, but "never leaves the room" — not one accidental, no tonicisation,
  no modulation, no leading-tone doing real work. The vertical harmony (the interval) is solved; the
  *horizontal* direction is absent because the dux is composed in one key (`journey_labels == [tonic]`).
  §3.3's `key_plan: journey` is the fix — the dux composed span-by-span, minted in each station's LOCAL
  KEY; self-consonance-safe for the non-octave TONAL pair (both voices re-key a span together, verticals
  preserved), unlike the octave pair whose journey needs the free bass (§11.1). It re-keys the solve,
  the mint, the invariant and the window gate — an invariant-touching, ear-gated layer to build WITH the
  operator's steer (a soft register/weight cost is a proven dead lever here — the mole-whack trap). This
  is the foundation R-9 anticipated, not a later polish.
- **The appended close is not compass-clamped (an open cadence-machinery gap).** The retrieved final
  seats its soprano from a fixed template octave; `cadence_render_pipeline` clamps only the deceptive
  bass (#0079), so a narrow treble (recorder/flute, top G6) overflows on a high tonic final while a wide
  one (violin, top C7) holds it — the reason these canons are scored on violin/cello, not recorders. Fix
  at the cadence realiser, not the canon.

The strict derivation invariant is unchanged and still asserted on every compose. Regression is the
determinism diff on `canon_engine`/`canon_third`/`canon_contrary` `C` seed 1000.

**Audition-feedback fixes (operator ear, 2026-09-03).** Three register/lead-in defects, each fixed at
its ROOT (never a post-hoc clamp -- D008):

- **The octave canon sat an octave too low.** The keyboard notional band was a fixed absolute split
  `{0: (48,84), 1: (36,72)}` -- a footgun that also overflows a tighter keyboard. Now `canon_compass`
  DERIVES the split from the instrument's right-hand `tessitura_high` (voice 0 an octave-and-a-half
  below the comfortable top, voice 1 an octave under it), read from the consort's keyboard or the
  harpsichord default. The octave canon rises into its singing register (~C5) and the band tracks any
  keyboard's own compass -- no absolute constant to overflow.
- **A contrary-canon follower climbed to the violin's C7.** Root cause (measured): the cell-walk dux
  DRIFTS monotonically -- in A minor it descended to the cello floor -- and the inversion image mirrors
  that descent into the follower's ascent to the compass extreme. Not a register to clamp: a register
  ARCH on the dux. `canon_solver._within_arch` keeps the composed dux within +-`_DUX_ARCH_SPAN` (two
  octaves) of its opening register, so it cannot wander out of its register; the follower then stays in
  the comfortable range (E6, not C7) by construction, and the dux gains a real melodic register (a Bach
  dux does not drift three octaves). Bounds only the drift -- a canon that already arched is unchanged
  in shape, re-solved cleanly.
- **A 4-bar lead-in is never acceptable (ruling).** The engine's presets delay the follower 2 bars
  (`octave_accompanied`/`third_above`/`contrary`/`fifth_inverted`); the shipped `canon` Form's 4-bar
  lead-in is STRUCTURAL (its distance must equal its ground period, CI-1) and one more reason the
  engine's decoupled delay supersedes it (R-1). The engine complies; no engine preset delays past 2 bars.

### 11.3 · The harmonic journey — feasibility and the build plan (BUILT, then PARKED)

> **Narrowed by §11.7 (2026-09-04).** What is established is that a lock of `f = 1.00` cannot
> modulate. Bach's imperfect-interval locks are tonal and GIVE at cadences (§2.1: Goldberg 6
> f 0.86, 15 f 0.69, 21 f 0.72, break bars listed), and Goldberg 27 — a strict 2-voice canon
> with no free bass — modulates to D and cadences there. The seam clash follows from an
> unbreakable lock, not from canon.

**STATUS (2026-09-03): BUILT and it modulates — then PARKED on the operator's ear.** The layer below
was built entire: `canon_schedule.py` (per-span key = the pipeline's `allocate_key_bars` journey, so
the melody mints in the harmonic grid's own keys), `canon_image._region_tables` (the per-note key —
**home-lattice + applied-leading-tone ALTERATION, never a re-root**: a re-root transposes the line, so
it leaps a fifth at every seam and the speller rejects it beyond a double accidental — the correction to
this section's original "re-key the region" shorthand), threaded through `SolveCtx.key_at` / the cell
mint / the window gate / the derivation invariant, over a per-preset `body_cycles` (×8 = a 16-bar body,
so phases exceed the lag). `canon_contrary` C/1000 modulated C→G→C, strict, error-clean, 18 F#s doing
the dominant's leading-tone work; the octave canon stayed byte-identical. **It was KILLED BY THE SEAM,
not the harmony:** a strict follower lags a whole phase into the OLD key while the leader is in the NEW,
so at the return the two voices sound a *simultaneous* F♮/F♯ held a quarter (bar 15) — operator "horrid",
Bob "a grinding false relation", and the piece checker MIS-DEMOTED it to a `cross_relation` WARNING
instead of an error (a checker gap: a simultaneous same-letter chromatic clash is not a mild false
relation). Deeper, the operator drove the root past the seam: **the canon surface IS the subject, and
the drawn subjects are gestureless** (finding #0349) — a journey on a noodling subject is still
noodling. So `key_plan: journey` is removed from the genres (the code is retained, parked); the journey
is re-auditioned once a gesture-first subject exists (§11.5, #0349). The design below stands as the
mechanism; the STATUS above is what shipped.

**UPDATE (2026-09-04): the re-audition happened, and the journey does NOT rescue a strict pair — the
accompanied canon (R-5) is the answer instead.** With the subjects now SHAPED (`gesture_shape`: the
head's gesture develops into a leap-fill arch or a broken-chord arpeggio, not a flat wiggle — #0349),
the journey was re-enabled on `canon_contrary` and split into two failure modes, neither clean: a
subject that USES the altered degree modulates, but the lagging follower sounds the old-key spelling
against the new-key grid (an `unwarranted_chromatic` ERROR — the seam, now caught as an error, not the
mis-demoted warning above); a chord-tone subject that DODGES the clash also dodges the modulation (C
and G are the same notes when F is never touched) and just `literal_repeat`s. This is structural: a
STRICT pair is either static or clashing, whatever the subject. So the strict pair's variety comes from
an ACCOMPANYING FREE BASS (R-5, §11.1), exactly as the octave pair's does — the new
`contrary_accompanied` preset / `canon_contrary_accompanied` genre (the `contrary` pair plus a
`kind: free` walking bass on the distinct-body `wind_trio`), operator-approved by ear 2026-09-04,
error-clean and free of `literal_repeat`. `key_plan: journey` stays parked as built: it is the variety
mechanism for a FREELY-composed line (the free bass reads it as functional stations, §11.1), never for
the strict pair.

Every canon the engine composes so far — octave, third, contrary — draws the SAME verdict from the
operator's ear and from Bob's isolated per-`.note` read: clean counterpoint, the interval carries the
*vertical* harmony, but the piece "never leaves the room" — not one accidental, no tonicisation, no
modulation. The vertical harmony is solved; the missing thing is *horizontal* harmonic direction. This
section settles the two questions a build has to answer first — **is it self-consonance-safe** and **is
the current geometry feasible** — so the layer is built once, on paper, not by trial.

**The mechanism: a per-region LOCAL KEY, not a per-degree ficta.** `key_plan: journey` composes the dux
span by span, each span minted in its station's local key (`plan_journey`'s itinerary, e.g. C -> G -> C
over the body). For a **non-octave TONAL** pair this is self-consonance-safe *within a region*: both
image voices realise that span in the SAME local key (`canon_image` already keys the mint), so the
vertical between them is the same scale-step interval merely transposed into the new key — a diatonic
third stays a consonant third in G exactly as in C. This is the key correction to the earlier framing:
re-key the REGION (both voices together), do NOT raise a single degree in one voice (§11.1's octave note
described the octave case, where the two voices are one pitch class so a per-degree raise *is* a shared
re-key; the non-octave pair is two pitch classes, and only a shared local-key change keeps the verticals
clean — a lone raised degree in one voice cross-relates against the other).

**The hard part is the SEAM, and it is a geometry problem, not a harmony one.** The follower lags the
leader, so at a station boundary the leader has entered the new key while the follower is still a lag
behind in the old one: for the length of the lag the two voices sound in DIFFERENT keys (leader's F#
against follower's F natural) — a cross-relation the window gate will reject, forcing the solver to
compose the seam around it or backtrack. This stays tractable only when each **phase is longer than the
lag**, so the mixed-key overlap is a small fraction of the phase (Bach's modulating canons obey this —
his phases run tens of bars over a 1-4 bar lag; AoF alla Ottava modulates only across its 179 bars). The
shipped Stage-3 canon does NOT obey it: `body_bars_for = max_delay x _BODY_CYCLES` gives an 8-bar body at
a 2-bar lag, so a 3-station journey is ~2.7-bar phases ≈ the lag — the seam dominates. **So the journey
needs a coordinated lag/length retune first** (longer phases: a longer body, or a shorter lag), and that
retune is itself the feasibility knob `_BODY_CYCLES` guards — the octave pair timed out at a 16-bar body,
but the non-octave pair is LESS constrained (the follower is not a rigid echo) and may carry a longer
body the octave could not. **Measured 2026-09-03 (probe, `_BODY_CYCLES` 4->8): at a 2-bar lag and a
16-bar body, `canon_third` solves clean in 27 s and `canon_contrary` in 89 s, while the octave
`canon_engine` thrashes past 200 s (times out) — the non-octave pair carries the long body the octave
cannot.** So a 3-station journey at ~5-bar phases over a 16-bar body clears the phases-over-lag bar with
room to spare: the geometry is feasible on the non-octave canon. (The probe was reverted; the lag/length
retune is step 1 of the build below, ear-gated.)

**The build plan, in order.** (1) Retune the non-octave canon's lag/length so phases exceed the lag —
ear-gated, and confirm the solve stays tractable on the freer non-octave form. (2) Thread a per-span
local key through the solve: `SolveCtx.key: str` becomes a key-by-onset lookup consumed by
`canon_image` (mint), `canon_window`/`canon_admit` (gate) and `canon_invariant` (re-derive per span with
that span's key) — the invariant is the safety net (a mismatched re-derivation fails LOUDLY, so a wrong
seam cannot ship silently). (3) `journey_labels` returns the real itinerary (`plan_journey`), replacing
`[tonic]`. Do NOT reach for a soft register/weight cost to fake direction — it was measured DEAD on the
octave pair (the self-consonance gate, not any cost, decides the walk) and it is the mole-whack trap the
`way_of_working` names. This is the FOUNDATION R-9 anticipated (`key_plan: journey`), ear-gated and
operator-steered; the interval and inversion of Stage 3 are the surface that will ride it.

### 11.4 · Stage 5 (scale / reverse) — the architecture to confirm before building

Stage 5 adds `scale` (augmentation / diminution / mensuration) and `reverse` (crab, table). Analysis of
the Stage-2/3 solver surfaces two non-obvious points the build must settle FIRST (transcribe a settled
design, not discover it under compose — `way_of_working`):

- **A reverse image's SPAN must be the fixed piece length, threaded consistently.** `image_time` places
  a reverse note at `delay + scale*(span - onset - duration)`, so its position depends on `span`. Today
  `cell_images` passes the CELL's span, `canon_candidate.image_notes` and `canon_invariant` pass
  `gen.total` — all fine for a direct map (span-independent) but three DIFFERENT spans for a reverse one.
  The crab's reverse image belongs to the whole piece, so every mint (solve, final, invariant) must use
  ONE fixed span = `body_end` (and the generator must fill exactly to it, or the last cell's overshoot
  shifts the reverse). The cell fast path cannot fold a reverse into a delay (as it does the direct
  onset) — it computes the reverse onset directly from `body_end`; keep the `scale == 1 and not reverse`
  assert until this lands, then replace it with the reverse branch. With the fixed span, the FORWARD-grow
  DFS still works: the forward images fill from 0 and the reverse images from `body_end`, they meet in the
  middle and are gate-checked there (`canon_order`'s outside-in is an efficiency choice, not a correctness
  one — any total order is complete). Determinism holds because the span is fixed, not growing.
- **A `scale` image needs a scale-aware delay fold and a scale-aware body.** The fast-path delay fold
  becomes `m'.delay = v.map.delay + v.map.scale * g_onset` (identity at `scale == 1`, so Stage-3 is
  byte-unchanged); position is unaffected by scale. `body_bars_for` must size to the SLOW image's span
  (an augmented image spans `scale x` the generator, §3.4: "the body is the image's span"), or R016 lops
  the augmentation's tail. Feasibility is the open risk — a slow image must be consonant with several fast
  notes it spans, more constrained than a same-speed canon; predict it on a hand subject before the pool.

Neither is built; both are un-auditioned (R-1) and secondary to the journey (§11.3). Recorded so the
build is a transcription.

### 11.5 · Breathing — the fast-run cap (BUILT, LIVE on the non-octave presets)

The operator's verdict on every engine canon: **too dissonant**, even off-beat. Measured on the
static non-octave canons: **38–45 % of vertical dyads dissonant** (third 45, contrary 38), against
Bach's own 2-voice canons at **12–27 %** — roughly double. The root is *lockstep*: the two strict
voices attack apart only 50–53 % of the time versus Bach's **75–79 %** (`data/mined/canon2v`), so
every dissonance is an exposed fresh dyad instead of a passing tone against a held note. Bach's
non-octave canons breathe because they are 8th-based with fast (≤ 16th) notes in short runs of 2–4
before a longer note — one voice holds while the other passes, and the offset copy interlocks.

`canon_rhythm.py` + `SolverWeights.max_fast_run` (0 = off; **REQUIRED of every preset, with no
default** — L031, and the octave `octave_accompanied` was ruled onto 4 with its siblings on
2026-09-05 after omitting the key cost it its feasibility; the v1 lock declares 0 and means it) cap
the dux's consecutive fast run: the draw drops a subject with a 32nd or an unbroken
fast run, the vocab drops a cell whose own fast run exceeds the cap, and the walk refuses a cell that
would push the run past the cap across the seam (`canon_solver._breathes`). A longer note therefore
breaks every fast passage. **This is a partial lever, and it is recorded as such:** the cap trims the
worst runs but leaves the BASE a 16th (measured 45 %→41 % dissonant, 51 %→51 % 16ths), because the
surface's note values ARE the subject's (the continuation is re-tiled subject slices) and the drawn
subjects are 16th-based. Augmentation (mint the base at 2×) was rejected as *papering over* the same
root. The real fix is a gesture-first subject whose base is an 8th that breathes at the gesture seams
(finding #0349); the cap stays as the complement that keeps 16th flourishes short, and rides on that
subject. `CANON_FAST_NOTE` (a 16th) is the fast threshold; the cap value 4 is grounded in Bach's third
(runs dominantly of 4).

### 11.6 · As built — accompanied third/fifth on HARPSICHORD + the free-bass register seed (2026-09-04)

The accompanied canon (R-5) extended to the third and the fifth-by-inversion: `canon_third_accompanied`
(`third_above` pair + free bass) and `canon_fifth_accompanied` (`fifth_inverted` pair + free bass), both
`voice_count 3`. **Operator ruling 2026-09-04: compose solely for harpsichord — a harpsichord plays up to
four voices.** So, unlike the wind-trio `canon_contrary_accompanied`, these are scored on `harpsichord3`,
one keyboard: the Goldberg accompanied-canon texture (two hands, three voices). A non-octave interval is a
structural crossing, so the shared keyboard body is refused (R-4/L004) unless the preset declares the
crossing PLANNED — `crossing_exempt: true`, honest for a canon (its images are invertible by construction).
The three voices engrave on the existing two-staff `PianoStaff` (treble+bass, voices told apart by stem
direction, assigned by pitch) — **compose voices, engrave staves**, the two layers decoupled.

**The free-bass register FLOAT — fixed at the root, as an attractor, not a band.** On a keyboard every
voice's hard compass is the whole instrument (a hand reaches anywhere — `domain_scoring.voice_compass`,
S001; since #0354 the canon's own draw-time gate reads that same union, so the draw no longer
contradicts it), so register separation is a SOFT matter: the solver's spacing cost (ideal 7–14 DIATONIC STEPS —
one to two octaves, not semitones; `solver_config.yaml`) is the attractor-to-ideal and
repellor-from-clash, and voices wander freely under it. Since 2026-09-05 that attractor is a voice's
ADJACENT neighbour only (§11.10), so a bass under a pair has ONE well, not two summed. The float was a mis-seeded anchor, not a missing cage: `canon_bass._bass_anchor` seeded the free bass
an octave below the PAIR CENTRE, which a non-octave follower (then a tenth/twelfth ABOVE the leader) skews
upward, planting the bass in the leader's own register where its motivic subject-statement then climbs
over the leader (blind-Bob: *"the bass keeps abandoning its register… no low anchor"*; 21 leader/bass
warnings on the third). The octave canon escaped only because its follower isn't up there skewing the
centre. *(#0354, 2026-09-05: on a keyboard that follower now sits a third or a fifth above the leader,
not a tenth or a twelfth — the skew this fix diagnosed was the authored octave's, and the §11.6
measurement below was taken under that superseded seating. The fix itself stands: seeding off the LOWER
strict voice is right whatever the interval above it.)* Fix: seed an octave below the **lower strict voice** (not the pair centre) and let the spacing
repellor keep the wandering bass clear — no fixed register band, no clamp. Result, all C/1000
(**measured 2026-09-02, under the then-uniform neighbour fold**; §11.10 re-scoped the register facts to
the adjacent neighbour on 2026-09-05 and its own measurements supersede these): third
21→3 warnings, fifth 8→3, octave `canon_engine` 4→1 with its strict PAIR **byte-identical**;
`contrary_accompanied` **byte-identical**. Additive across every accompanied canon; the approved
octave/contrary derivations are untouched (only their free bass reseats, lower and cleaner).

**Still static — the JOURNEY is the open core (#0349).** Operator on all three by ear (2026-09-04):
*"they are all rather repetitive… there's no journey."* The register fix is texture; it does not make the
music travel. The strict pair cannot modulate (the seam, §11.3), and the free bass is held to
functional-in-key harmony (§11.1) to avoid clashing with the home-key pair — harmonic rhythm, no harmonic
travel. The next session (finding #0349) gives the free bass a real tonicizing/modulating itinerary
(secondary dominants, real accidentals), composed against the fixed pair so the solver gates the clash —
travel without a full key change (the seam still blocks that), reopening §11.1's functional-in-key choice,
ear-gated.

### 11.7 · DIAGNOSIS — the dux is a limit cycle: the span schedule was never built (2026-09-04)

Operator, on `canon_third_accompanied` C/1000: *"bars 5 onwards soprano melody is repeated verbatim
several times (validator should have caught this) … i think we're not respecting the specs, due to
whack a mole? … fiddling with the bass won't fix these problems."* All three readings are correct.
This section is the analysis; no code changed. It supersedes §11.1's *"steering the pair is a dead
lever"* and narrows §11.3's structural claim.

**The symptom, measured** (`.note`, track 1 = the dux, 202 notes, 18 bars):

| | this dux | real Bach canon leader |
|---|---|---|
| notes inside a repeated 8-note (pitch,duration) figure | **85 %** | 0–6 % (AoF 176–179), 25 % (Goldberg 27) |
| longest verbatim self-repeat | **31 notes**, mid-phrase (bar 3 b1 → bar 6 b4.75) | 1–12 notes; a long one occurs at a written-out double bar, once |
| times the most-common 8-gram recurs | **13** (bars 3,3,6,7,7,9,10,11,11,13,14,15,16) | 2–3 |
| pitch levels those recurrences sit at | **1** (all 23 repeated grams) | 2–3 — Bach *sequences* the shape |
| distinct pitches | **10** | 13–18+ over the same window |
| pitch classes / notes outside the key | **7 / zero** | 11–12; Goldberg 27's bare 2-voice leader sounds C♯ 11× and cadences in D |
| intervals | rising 4th 25 % of all steps; C4+B3 = half the line | — |

Bach's leaders score 77–100 % on the naive whole-line statistic too, so it must be read with the
written-out sectional repeat stripped; once it is, the separation is 13× and the *kind* differs — his
is one restatement at a double bar, ours is a mid-phrase loop.

**The root — one cause.** The engine's continuation is a **memoryless greedy walk over a periodic
constraint field**, so it is a finite-state machine and must cycle.

1. **The span schedule of §4.2 / §8 (Tier4 §7) was never built.** Tier4 specifies
   `SpanSlot(start, end, key, family: "head"|"tail"|"cs")` and `span_schedule(…, rng)` — *"the ONE
   RNG use of the engine (A005)"*, drawing each span's cell family and length. The built `SpanSlot`
   (`canon_schedule.py`) has `start/end/key` and **no `family`**; `span_schedule` exists nowhere in
   `src/`. Deferred in the Stage-2 commit `2adebc8c` (*"Deferred to later stages: the span-schedule
   RNG"*) and never returned to. `canon_solver._extend` therefore has no spans at all: it appends
   one cell at a time until `gen.total() >= body_end`. **The engine's only designed source of
   span-to-span contrast does not exist.**
2. **Candidate order reads one integer.** `canon_candidate.ordered_candidates` reads exactly
   `gen.pitch_levels[-1]`; cost is `w_arch·|last_pl + step − 0| + w_fidelity·(not head)` = a
   restoring spring to pitch-level 0 (0.25/step) against a head preference (0.1), tie-broken by cell
   name then step. **Nothing records what has already been played.**
3. **The field is periodic by construction.** The images are the generator delayed by the canon
   distance, and `canon_spans` states the intent: *"the chord at bar b equals the chord at bar
   b − distance."* The transition's remaining state is bounded — `_within_arch` reads the same
   integer, `_breathes` a 0–4 counter — so the machine is roughly
   `(last_pl ∈ [−7,+7]) × (trailing_fast ∈ 0..4) × (phase mod cycle)`. Small, hence it cycles fast:
   it enters the cycle at note 21, the first note after the subject, and never leaves.
   `sol.nodes = 87` for ~30 cell appends — the DFS takes the first candidate almost every time.
4. **The only force opposing the cycle is the checker, inside the solver's own gate.**
   `literal_repeat` is in `TWO_VOICE_HARD_ERROR_KINDS` ⊂ `PAIR_GATE_HARD_KINDS`, and it fires at
   **3** consecutive strict-period copies. So the walk converges on the most repetitive line that
   stays legal: **every periodic run in the dux is exactly 2 copies, never 3** — the period-8 run is
   23 events where 24 would be a fault. The piece is checker-clean because the generator is
   optimising the checker. That is the failure mode `way_of_working.md` names by name.

**Three more spec items unbuilt, each sharpening the cycle:**

- `soft_clashes` / `unisons` are **hardcoded `0`** at the only call site (`canon_candidate.py:99`),
  so `w_clash` — the largest weight, 1.0 — multiplies zero. Tier4 §9 requires the shipped
  `canon_gate._clashes` soft count generalised over the fixed voices; that function exists and its
  only reachable caller is `seat_penalty` → `canon_line.py`, **the retiring v1 stack**. The cost the
  spec designed is wired to the dead engine.
- **The countersubject slices never reach the vocabulary.** `cell_vocabulary` takes `extras`;
  `canon_engine.build_ctx` never passes it. Every cell is a slice of one line, so all cells share one
  contour and one rhythm.
- **No link notes.** Tier4 §10 lists the solution as *"opening + cells + links"*; §4.1/§8 make the
  link the one place per-note freedom survives, *"a gesture, not a walk"*. `append_cell` butts cells
  together. With no link there is nothing to perturb a repeated cell choice.

Of the spec's four per-span variables `(cell_id, level, inversion?, seat_octave)` only `cell_id` and
a ±1/±2 step are searched. R-1 commissioned the engine to *replace the greedy line*; what shipped is
a greedy line with cells for notes.

**The whack-a-mole trail.** Each ear complaint was answered with a constraint on the walk, never with
the missing plan — and every constraint **shrank the walk's state space, tightening the loop**:
`canon_parallel` / `CANON_SIMILAR_RUN_LIMIT` (*"the bars-7-9 weakness the ear caught"*), `_breathes`
(§11.5, measured insufficient at the time), `_within_arch` (§11.2, added for the shrill Am follower —
a register clamp, the exact "knob" the hard stops forbid). Fixing register made repetition worse.

**§11.1's key measurement was invalid.** *"A register-target cost on the dux walk changed the output
BYTE-for-byte nothing … steering the pair is a dead lever"* — it changed nothing **because the cost's
dominant term is a hardcoded zero**. It measured a stub, not the lever. Everything that follows from
it — R-5 as *conclusion*, the free bass as the journey's only home, §11.1's functional-in-key holding,
and the briefed journey task — rests on that void inference. R-5 may still be a good design; its
stated justification is not evidence. And the preset comment already conceded the defect in writing:
*"a self-similar gesture subject loops (literal_repeat, #0349). The free bass carries the harmonic
VARIETY"* — i.e. a varied bass was bolted onto a line known to loop.

**Nothing reads the harmonic grid.** `canon_engine_model.build_spans` plans the I-IV-V-I ground and
the trace prints it, under its own comment: *"The figuration reports the declared ground; the engine's
lines gate on voice-leading, not on it."* `SolveCtx` carries `key` and a per-span **key** schedule and
no chord anywhere. The free bass does not read that grid either — `canon_bass_plan.progression`
builds its own stations from `plan_journey`. Three harmonic plans coexist; none is shared, and the
pair is bound by none. The strict pair is a self-consonant noodle with a ground drawn under it.

**§11.3 is narrower than stated.** The corpus table in §2.1 is our own evidence against the
structural claim: Bach's imperfect-interval locks are **tonal and give at cadences** — Goldberg 6
f 0.86 (breaks 15, 31–32), 15 f 0.69 (six break regions), 21 f 0.72 (breaks 6, 8, 14, 16). Goldberg
27 is a strict **2-voice canon with no free bass** that modulates: G→D→G→D→A→D, PAC in D at bar 16,
its leader sounding C♯ eleven times. The engine holds f = **1.00** and asserts it
(`derivation_breaches`). So it is stricter than Bach at every imperfect interval, and the seam clash
that killed the journey is a consequence of *an unbreakable lock*, not of canon. What remains true:
a lock of f = 1.00 cannot modulate. What is not established: that a canon cannot.

**The checker is not defective; it has a blind spot the corpus can close.** No shipped rule was
violated. `literal_repeat` needs 3 consecutive strict-period copies (missed by one note);
`bar_shape_repeat` picks the lead by mean pitch — here v0, the **image**, not the dux (a canon's plan
seats no span texture, so the planned-runner seat of prelude_voices.md S1.0 C18 does not apply) — then compares
only *adjacent* bars, and the repeating cell is ⅝ of a bar, out of phase with the bar grid by
construction; `monotone_pitch_field` wants 32 bars and the piece is 18. The measure that does
separate is **non-periodic quasi-repeat coverage** plus a per-voice distinct-pitch floor: over
202-note prefixes the dux reads 0.851 against a median 0.080 / max 0.356 over 76 real two-part
invention streams and ≤ 0.064 over the AoF canon lines, the only high real-Bach values being
written-out `|: :|` repeats (performance, not composition — A004). Scope for a canon: measure the
**dux only** (the image is a derived verbatim copy and must be exempt wholesale; the free bass is
judged separately). There is no canon-scoped repetition check anywhere today.

**Consequence for the briefed journey work.** Giving the free bass a tonicizing itinerary would put
travel underneath a line that is a loop — the operator's *"fiddling with the bass won't fix these
problems"*, confirmed by measurement: the free bass already reads **0 %** 8-gram coverage, inside
Bach's band. The rut is entirely in the strict pair, and the pair is the voice the ear follows. The
journey is downstream of this.

**The fix is the unbuilt spec, not a new lever** — build `span_schedule` with its `family` draw, feed
the real `soft_clashes`, pass `extras`, add the links; and only then reopen the journey. Numbers,
scope and the operator's ruling: finding #0349. **BUILT — §11.8**, same session: the dux's repeated-figure
coverage falls 85.1 % → 11.7 % (0.0 % over the composed body of `canon_third`), 0 errors on every
engine canon.

### 11.8 · As built — the span schedule, and the limit cycle broken (2026-09-04)

Operator ruling 2026-09-04, on §11.7's diagnosis: **build the unbuilt spec, nothing more; the
journey is downstream and stays parked.** So this section builds §4.2/§4.3/§8 and Tier4 §6/§7/§9 as
written, and changes no ruled decision.

**What was missing, now built.**

| Spec | Was | Is |
|---|---|---|
| Tier4 §7 `span_schedule` | absent from `src/`; `SpanSlot` carried keys only | `canon_span_plan.span_schedule` draws each span's cell FAMILY and length; `SpanSlot.family` carries it |
| §4.3 / Tier4 §9 `soft_clashes` | hardcoded `0`, so `w_clash` (1.0) multiplied zero | `canon_gate.soft_counts` — the shipped `_clashes` soft count generalised over all fixed voices, plus the unison count |
| §8 countersubject cells | `extras` never passed | `canon_engine.countersubject_lines` feeds CS1/CS2 into the vocabulary |
| §4.1/§4.2/§8 link notes | absent; `append_cell` butted cells together | `canon_span_domain.linked` — one note, a diatonic step from the cell's last, ≤ one beat |
| §4.3 head-fidelity | `is_head`, a constant property of a cell | `in_family` — the same term read against the SPAN's drawn family, so it varies with position |

The solver walks the schedule (`canon_solver._extend` takes the span containing `gen.total()`), and
`canon_span_domain.span_candidates` builds each span's domain, mints every candidate's images once,
measures its real soft counts and orders by TRUE cost; the expensive hard gate stays lazy, run in
that order — §4.4's "candidates by ascending cost, forward-checked".

**One design correction, forced by measurement.** §4.2 reads as one cell per span, exactly filling
it. Built that way it **does not terminate**: a span of a half bar admits only cells of exactly that
duration (± a beat of link), so feasibility depends on the vocabulary being duration-DENSE. On the
real 19-note audition subject (171 cells) a whole 16-bar body solves in **21 nodes with no
backtracking**; on an 8-note all-quarter line (28 cells) the clean-candidate branching factor is
1.9 over 16 spans and the search runs for minutes without reaching the end. The equality buys no
music — the family preference that breaks the limit cycle works the same over a region — and costs
feasibility, so **a span is a REGION**: one or more cells fill it, the last optionally link-padded
to its end, and the family biases the cost throughout. Feasibility is then the old walk's, and the
`canon_span_plan.span_at` docstring carries the measurement.

**The node budget is re-scaled, 50000 → 2000.** A Stage-2 node ordered candidates by a cost that
read one integer and gated them lazily; a span node builds its whole domain, mints every candidate
and measures its soft counts — ~100× the work (~100 ms against ~1 ms). The budget bounds an honest
REFUSAL, and a refusal must stay seconds because the draw then tries the next subject up to 40
times, so it comes down by that factor. The healthy case uses 21-84 nodes: two orders of headroom.

**Measured — `canon_third_accompanied` C/1000, the piece the operator flagged.** The dux:

| | before (`aa621aa8`) | after | real Bach leaders |
|---|---|---|---|
| notes inside a repeated 8-note figure | **85.1 %** | **11.7 %** | 0–6 % (AoF), 25 % (Goldberg 27) |
| longest verbatim self-repeat | 31 notes | 10 notes | 1–12 |
| most-repeated figure recurs | 13× | 2× | 2–3 |
| repeated figures | 23 | 3 | — |

`canon_third` (bare, 2 voices) reads the same, and cleaner still on the composed BODY alone:
**52.0 % → 0.0 %**; its body's longest same-pitch run is 1. Piece scores moved with it — smoothness
0.575 → 0.729, stepwise 0.48 → 0.70, harmonic quality 0.516 → 0.679, key correlation 0.795 → 0.900,
mean interval 2.76 → 2.37 st. **Zero errors**, on every engine canon: `canon_engine` (the octave),
`canon_third`, `canon_fifth`, `canon_contrary` and all three accompanied genres compose 0-error at
C/1000; none refuses. Solve effort is unchanged (84 nodes against 87) — the search is guided, not
enlarged.

**What did NOT improve, and why that is correct.** The dux still sounds **10 distinct pitches and 7
pitch classes, with not one note outside C major** — exactly as before. That is the JOURNEY, and the
journey is parked (§11.3, and the operator's ruling above): a `single` key plan has no accidental to
reach for, so no amount of material variety can make the line travel. §11.7's corpus gap on pitch
classes (Bach 11-12) is untouched and stays open under #0349.

Nor did SEQUENCE appear. §11.7 predicted the link note would let a repeated figure re-enter a step
higher — Bach's Fortspinnung, his recurring shapes arriving at 2-3 pitch levels against our 1.
Measured after: shapes recurring at more than one level, **still 0**. The cycle broke so completely
that there is almost nothing left recurring to sequence (3 repeated figures, each twice). Neither
rut nor sequence is not the same as sequence; a deliberate Fortspinnung operator on the schedule is
the remaining §8 work, and it belongs with the journey.

**Two pre-existing faults these measurements surfaced, neither caused nor cured here.** #0352: the
**2-voice** appended close hammers the final tonic as 28 32nd-note attacks of one pitch (bars 17-18
of `canon_third`), byte-identical before and after, invisible to every checker because a period-1
loop is exempt as a pedal. #0351: the repetition gate flags 10 of 1221 real Bach openings — the
class it warns on by design, now measured against the live corpus and left as a rate ceiling in
`repetition_test` rather than an absolute zero. **#0351 is CLOSED `wontfix` (2026-09-21,
`workflow/findings/archive/`)**: its proposed cure was to spare a voice the plan declares a ground,
and nothing declares one — `GeneratorSpec.material == "cantus"` is written in two constructors and
read by none, `data/cantus/` does not exist, no preset sets it and no genre is a ground-bass form.
The class claim was refuted too: BWV 972/1's flagged voice is the TOP line looping a ritornello
figure, not a ground.

**Regression footing.** Additive in mechanism, but **no engine canon is byte-identical** — the body
of every one is re-composed, which is the point. The derivation invariant is asserted unchanged on
every compose and holds; the gate authorities are untouched (`weave_gate`, `PAIR_GATE_HARD_KINDS`);
`canon_solver_test` carries the new fixtures, including the two refusals `span_schedule` must make
and the check that a span's drawn family changes which cell is cheapest — the mechanism, falsifiable.

### 11.9 · CORPUS — the "thin the pair" blocker is refuted, and where Bach actually thins (2026-09-04)

Analysis only; **no code changed by this section** beyond the measurement harness it names. It
overturns the premise §11.8 closed on and re-aims the journey work.

**The premise that fails.** §11.8 closed on Bob's blind verdict — *"Ten of the fourteen body bars
contain all seven scale degrees within the canonic pair alone … a free bass cannot tonicise under a
pair sounding the whole key"* — measured at 9 of 16 body bars (56 %), and #0349 recorded the journey
as **arithmetically blocked** behind thinning the pair. Measured against `canonical.db` — the nine
Goldberg canons and the four Art of Fugue canons, 897 bars, pair identified by lag+shift alignment
(every free bass aligns at ≤ 0.27, §2.1's own test):

| pair alone, per BAR | Bach accompanied (8 mvts, 350 bars) | Bach unaccompanied (5, 547) | ours |
|---|---|---|---|
| distinct pitch classes, mean | 5.77 | 6.97 | **6.38** |
| share of bars sounding all 7 | **0.397** (0.194 – **0.929**) | 0.718 | **0.562** |
| non-chord-tone fraction | 0.411 | 0.458 | 0.495 |

Goldberg 3 sounds all seven degrees in **92.9 %** of its bars, Goldberg 21 in 87.5 %, Goldberg 12 in
76.7 %, Goldberg 9 in 71.4 % — every one **over** our 56 %, and every one carrying a free bass that
tonicises freely. Removing the bass makes the pair *denser*, not thinner (0.718 against 0.397). And
the count is a saturating function of note density:

| pair notes in the bar | 0–3 | 4–7 | 8–11 | 12–15 | 16–19 | 20–23 | 24–31 |
|---|---|---|---|---|---|---|---|
| share sounding all 7 pcs | 0.000 | 0.018 | 0.408 | 0.669 | 0.804 | 0.887 | 0.94–1.00 |

Above ~12 pair notes per bar Bach's pair sounds all seven degrees in two bars out of three. **The bar
is not where Bach thins, the statistic is a proxy for note count, and the journey was never
arithmetically blocked.**

**Where he does thin: the BEAT.** Re-fitting the best triad per metrical window over the same 897
bars (dotted beats in compound metres):

| window | pcs/window | share at 7 pcs | NCT all | **NCT on-beat** | NCT off-beat |
|---|---|---|---|---|---|
| bar | 6.50 | 0.593 | 0.440 | 0.379 | 0.510 |
| half-bar | 4.85 | 0.097 | 0.379 | 0.318 | 0.446 |
| **beat** | **3.68** | **0.012** | 0.304 | **0.177** | 0.421 |

Per movement, on-beat NCT at the beat runs 0.056–0.313: **82–94 % of the pair's metrically strong
notes are chord tones of one triad**, and every extra degree is off the beat. A chord is implied per
beat, never per bar. `harmonic_rhythm: bar` on every canon genre denies the bass that unit.

**The FREE BASS, same eight accompanied movements — and this is where the engine is really out.**
Best triad fitted per beat to all three voices, the bass then scored against it; 16-bar windows from
the comes' entry, so the register figures compare against a 16-bar body.

| free bass | Bach | ours (`canon_third_accompanied` C/1000) |
|---|---|---|
| on-beat notes that are chord tones (beat window) | 0.813 pooled, 0.647–0.924 | — |
| the same at the BAR window | 0.692 pooled, 0.567–0.858 | **0.372** |
| chromatic pitch classes per bar | 0.466 pooled, **floor 0.156, none reads zero** | **0.000** |
| share of bars carrying an accidental | 0.359 | **0.000** |
| distinct pitches | 12–25 (mean 18) | **6** |
| MIDI span | 20–36 st (mean 27) | **9 st** |
| share of notes in its 3 commonest pitches | 0.26–0.51 | **0.82** |

*(The "ours" column is the 2026-09-04 measurement, taken on `canon_third_accompanied` — a genre that
does not compose today, #0354 — under the then-uniform neighbour fold. The register rows are
re-measured on the three genres that do compose in §11.10; they have not moved into band.)*

Of his free bass's chromatic notes (8.8 % of all its notes), **85 % of the semitone-resolving ones
resolve upward** — leading-tone behaviour — and 26.5 % are literally the major third of a
major/dominant-quality slot whose root is not the home tonic. **Our free bass is 3.2–4.7 sd out on
register and reads a flat zero on chromatic content; the pair's per-bar saturation is in band.** The
defect was never the pair.

**And the engine has no harmonic plan.** Three degenerate surrogates stand in for one:

1. `canon_engine_model.build_spans` tiles `ground: [1, 4, 5, 1]` into a report grid nothing reads —
   its own comment says so: *"the engine's lines gate on voice-leading, not on it"*.
2. `canon_schedule.key_spans` carries one station (`key_plan: single`).
3. `canon_bass_plan.progression` maps `plan_journey`'s phases onto the body **one goal degree per
   phase**. For C/1000 that is literally `[1,1,1,1,1,1,1,5,5,5,1,1,1,1,1,1]` — **thirteen bars of
   tonic and three of dominant over a sixteen-bar body.** The bass has one chord to walk in. The
   same function reads `plan_journey`'s `HarmonicGoal` and **discards its `key` and `tonicises`
   fields**: the planner says *tonicise the dominant at bar 14* and the canon throws it away.

The v1 canon had a plan and the general engine dropped it. `canon_lock` refuses a brief whose
`distance_bars` is not the ground's period — *"or the comes replays its model over a different chord
and no subject admits a strict canon"*; `canon_seat.sequenced_degree` sequences the motive onto the
slot's chord, with its own measurement in the docstring (*"Without this the ground is INAUDIBLE in
the dux: two bars of a I-IV-V-I ground come out literally identical"*); `canon_seat.slot_pc` offers
a slot-raised degree and withdraws its natural. `SolveCtx` carries a key and a key schedule and **no
chord anywhere**.

**One thing settled arithmetically, so it need not be re-derived.** A strict pair cannot carry a
time-varying accidental at all: voice `v` sounds generator time `u − d_v` at real time `u`, so two
image voices agree on an alteration schedule `A` at every instant **iff `A(u) = A(u − Δ)` for the lag
difference `Δ`** — iff `A` is periodic in the lag, i.e. a fixed colour and not a journey. So §11.3
stands exactly as narrowed, the pair's 0.00 chromatic pitch classes per bar is a consequence of the
f = 1.00 lock, and **the travel has to live in the free bass** (R-5), which is also where the corpus
says the deficit is.

**A measurement correction, in §11.7/§11.8's own numbers.** Both reported *"shapes recurring at more
than one pitch level, still 0"* and concluded the engine never sequences. That was measured at the
eight-note FIGURE width. A Fortspinnung sequence re-states one CELL a step on, and a cell is four or
five notes, so an eight-note window straddles the cell seam and **cannot match a sequenced cell
whatever the line does**. At cell width the same piece reads **7**. The claim was a property of the
window. `canon_metrics.CELL_NOTES` carries the correction and `canon_metrics_test` the falsifier.

**The harness.** Every figure §11.7 and §11.8 judged the canon by came from a session's scratch
script and none was reproducible. They are now `canon/canon_metrics.py` (pure, fixture-backed) and
`tools/canon_measure.py`, which prints each statistic **beside the `canonical.db` band above**, so a
run says whether a number is in or out of band instead of leaving that to memory:

```
.venv\Scripts\python.exe tools\canon_measure.py <piece>.note --pair 0,1 --leader 1 --bass 2 \
    --key C --metre 4/4 --body-bars 16
```

**What this section does NOT do.** It changes no engine code and it does not build the plan. An
attempt to build one is written up as a separate brief — `canon_breathing_brief.md` — including
every approach that was tried and measured to fail, so none of them is re-proposed.

---

### 11.10 · As built — register facts are measured against the ADJACENT neighbour; the bass still does not travel (2026-09-05)

**The ruling.** The episode solver folds every pairwise term over every frozen neighbour
(`solver_path._find_path`). That is right for PITCH-CLASS facts — a dissonance or a parallel is a
fact between two voices however many lie between them — and wrong for the three REGISTER facts. A
bass under two upper voices was priced on the gap to a voice it does not stand next to, and the hard
spacing ceiling of 21 diatonic steps was applied across that voice too, so it could never sink more
than `21 − (the pair's own span)` steps under the leader. The fix is in the neighbour MODEL, not in a
weight: per grid position, among the neighbours flagged above take the one whose realised level is
lowest, among those flagged below the highest, and measure the spacing cost, the spacing ceiling and
the voice-crossing cost against those two only. Every configured value is untouched — the critical,
tight, ideal and wide bands and the ceiling.

**Built** as `episode.solver_adjacency.adjacent_neighbours`, read once per grid position beside `lreg`
and gating exactly three sites: HC2, `_spacing_cost`, and the crossing charge. Adjacency is read from
the realised levels (`pl + reg_off`) the solve already holds, so an inverted pair changes which voice
is adjacent where its voices cross; a tie takes the earlier tuple position. Fixtures:
`CheckAdjacentNeighbourSelection` and `CheckRegisterFactsUseTheAdjacentNeighbourOnly` in
`tests/episode_solver_test.py` — the second one's ceiling case is infeasible under the old fold and
solves under the new one, and both hold the guard that a voice with one neighbour on each side keeps
BOTH charged.

**Byte-identity, measured, not assumed.** One neighbour is trivially adjacent, so every two-voice
solve is unchanged, and a middle voice between its outer pair has both neighbours adjacent, so the
three-voice fixtures are unchanged. Confirmed on the six composing canon genres at `--home-key C
--seed 1000`: `canon_third`, `canon_fifth`, `canon_contrary` (no free bass) are byte-identical
`.note`; on the three accompanied genres the strict PAIR is byte-identical and only track 2 moves.
417 targeted tests pass; no new lawcheck violation on the changed files; all six compose **0 errors**.

**And the prediction is NOT met — this is a hard stop.** The ruling predicted the bass's distinct
pitches rising from 6 toward 10–12 and its span from 6–12 semitones toward 15–20. Body window,
`tools/canon_measure.py`, baseline = the same tree with the fold restored:

| genre | distinct pitches | span (semitones) | predicted |
|---|---|---|---|
| `canon_engine` | 5 → **6** | 6 → **8** | 10–12 / 15–20 |
| `canon_fifth_accompanied` | 7 → **7** | 11 → **11** | 10–12 / 15–20 |
| `canon_contrary_accompanied` | 8 → **7** | 12 → **10** | 10–12 / 15–20 |

**Why, measured on the same pieces.** Reproducing the ruling's own probe — the spacing cost the
chosen path pays against each canonic voice, in the solver's diatonic-step frame with
`solver_config.yaml`'s bands — does not reproduce its premise. On `canon_engine` C/1000 the baseline
path pays **176** against the LOWER (adjacent) voice and **198** against the upper one: the far voice
charges about half, not the 95–96 % the ruling measured. And the distribution is the other way round
from the one it describes: 16 of 43 bass notes sit in the TIGHT or CRITICAL band, 4–6 diatonic steps
under the adjacent voice, paying 10–45 apiece to be there. The bass is not held at a fixed offset by
a far well pulling it up; it is held ABOVE its own free zone, paying the adjacent voice's own
spacing cost to stay there. Releasing the far voice therefore removes a cost the path was paying but
not the term that was DECIDING it (`canon_engine`: adjacent-voice cost 176 → 154, notes in the ideal
7–14 band 27 → 30).

**What decides it, from the code.** Half the bass's notes are motivic-statement notes carrying a
`figure_target` (`canon_bass_plan.mixed_grid`, alternating units), pulled at `figure_target_cost`
= 5.0 per diatonic step — the strongest pull in this solve, above any spacing band. Each statement's
root is seated by `_root_pos` in the octave NEAREST `unit_target` = the lower strict voice's pitch
less an octave, i.e. at 7 diatonic steps, the TOP EDGE of the free band; the subject's own rising
contour then carries the statement above it, into the tight band. The other half (running
passagework) carries no figure target and is pulled by `contour_cost_per_step` = 1.5 toward an arch
computed over the whole compass. Neither is a register fact, so neither moved.

This is the third term measured and the third that is not the binding one: Stop 1 named the
pitch-level BOUND, Stop 3 named the spacing COST, and this measurement names the FIGURE TARGET and
its octave-nearest seat. The remedy is a design decision and belongs with §7's parked
register-authority work; nothing was reached for here — no weight, no band, no arch, no budget.
Full record and the operator's open question: `canon_breathing_solution.md` § Stops, Stop 4.

### 11.11 · RULED — scope (operator, 2026-09-05): the canon journey was too ambitious

> **Superseded in part by §11.14 (2026-11-24).** The operator reopened canons: both accompanied
> variants of `data/genres/canon.yaml` plan a `key_plan: journey` arch, and a journey canon sizes its
> body from the key arch and the duration request rather than four lag-cycles. The cuts to
> `canon_grid_applied`, the seventh/flat-side channel and the bass's register trajectory stand.

After two days and four stops (§11.10, `canon_breathing_solution.md` § Stops) the operator ruled the
scope down, and the ruling cut the ambition rather than the rows: the seven genres are data on one
engine, and every hard part lived in the shared machinery. Landed with this ruling:

- **Kept, because it landed and the ear approved it or the checker did:** the span schedule (§11.8);
  the accompanied texture on all four intervals; the composed product-A subject as the engine genres'
  material, with the mined duration window, seam breath and rest (breathing stages 0, A1, A2); the
  inferred harmonic grid at the beat as the ONE grid the bass, the checker and the close read (Stage B,
  in the home key); the sequenced-cell family (Stage C); the keyboard reseat (#0354); the adjacency rule
  for register facts in the episode solver (§11.10 — design-correct on its own terms, though not the
  pump's cause).
- **Dropped, not parked:** harmonic TRAVEL in the accompanied canon — the journey's applied dominants
  declared on the inferred grid (`canon_grid_applied`, deleted; it declared nothing on a pair that
  sounds the whole key), any seventh/flat-side channel, a canon journey vocabulary. A strict pair under
  an f = 1.00 lock cannot travel, and making the bass travel under it produced arithmetic, not music.
- **Dropped, not parked:** the free bass's register TRAJECTORY. The two inert Problem-2 changes (the
  compass-wide solve range, which framed the contour arch in the pair's register, and the per-unit
  octave-nearest seat, which selects the same octave) are reverted; the bass keeps its anchor and its
  figure-target frame. Its span stays short of Bach's 20–36 semitones, and that is now stated, not
  worked.
- **Length back to the corpus:** every preset runs the default four lag-cycles (an 8-bar body). The
  16-bar bodies existed only so a journey's phases could exceed the lag; Bach's own short canons (the
  fourteen on the Goldberg ground) run 9 to 13 bars in one key, the corpus median for a canon movement
  is 13 bars, and at that length a single key with a cadence is idiomatic.
- **The audition set** is the octave and the three `_accompanied` genres. The bare two-voice rows keep
  composing as R-5's special case and are no longer tuned.

What this leaves for a later design pass, if travel is ever wanted back: the engine composes the pair
first and infers the harmony afterwards, where Bach composed every accompanied canon we measured OVER a
given bass skeleton (the Goldberg aria's), so the harmony existed before the pair. That is the cantus
row §3.4 already holds and R-8 already rules mined; it would replace the inferred grid, not extend it.

---

### 11.12 · As built — SELECTION at the draw (2026-09-14)

**The gap this closes.** The draw was sound in what it guaranteed and blind in what it selected.
`draw_engine_pair` filtered a drawn subject for breathing (§11.5), admitted it (§4.5), and took the
**first that solved**. Nothing anywhere asked whether a subject makes a *good* canon at its preset's
(delay, interval, inversion). Measured over 40 draws at four presets: 23 of 40 clear breathing,
`canon_admit` then accepts **92 of 92** (that gate is vacuous at every shipped preset — #0363), and
the first survivor wins. The engine was picking blind from a pool it had never ranked.

**The corpus first.** `tools/research/mine_canon_register.py` measures the canon movements of `canonical.db`
with 2 or 3 actuators, **detecting** the canonic pair from the notes — a strict time lag between two
actuators, scored symmetrically over both voices' onsets — never assuming it from an actuator
ordinal. 19 of 23 detect; the movement titles are the independent check and every detection agrees
with its title, compound intervals included (`alla Decima` → +15/+16, `alla Duodecima` → +19/+18,
`alla Nona` → +14/+13, every `in Contrario Motu` classified as a mirror axis). Output:
`data/mined/_corpus/canon_register.yaml`.

Three results, and the third is the one that changed the design:

1. **DIRECT canons: the realised median gap IS the canonic interval.** Residue min −2, max +2, mean
   0.82 over eleven canons from the unison to the twelfth. `canon_compass._keyboard_centres` already
   plans exactly this. **The target was right; it is unchanged.**
2. **INVERTED canons: there is no target.** `gap = axis − 2·median(leader)` — a *pitch* sets the
   register, not an interval — and Bach's eight scatter over 27 semitones (−10 … +17). The mine
   records `target: none`. So `_keyboard_centres`' `+7` for `fifth_inverted` is a centring hint with
   no corpus warrant, and **selection deliberately does not aim at it**. This killed the obvious
   criterion ("pick the subject whose realised gap matches the plan") for half the presets.
3. **What Bach's canon subjects have that composed ones lack: their median LEAVES their opening.**
   `median − opening`, over the leader's material through one lag: Bach `zero_share` **0.067** (one
   of fifteen), spread symmetrically −7…+7, mean |offset| 2.9. The composed draw over 475 breathing
   survivors: `zero_share` **0.482**, mean |offset| 1.68. Nearly half our canon subjects hover on
   their first note.

**As built.** `canon/canon_select.py` — pure, 41 SLOC, reads the bands live. `draw_engine_pair`
splits into `_admitted` (the unchanged breathing + admit filters, still tracing every refusal) and a
ranked solve loop. `rank_key` is two booleans and **no weights**: the corpus supplies two bands and
no exchange rate between them, so a weighted sum would be an invented number wearing a
measurement's clothes. `image_seats` is lifted out of `build_ctx` as the one seat definition the
solve context, `canon_admit`'s screen and the ranking all read (L017).

**Why this is additive.** Every candidate the old draw would have tried is still tried; no gate is
relaxed, no note moves, no seat changes, and the answer is still *the first subject that SOLVES*.
Only the ORDER changes — so the same solve budget spends itself on the better candidates first.
Ranking is stable, so a preset whose first solving candidate already sits in both bands composes
**byte-identically**: confirmed at `canon_engine` C/1000, `.note` and `.mid` identical to the base
tip. Over a 52-cell sweep (4 keys × 13 seeds) **25 change and 27 are byte-identical**; every change
replaces a `smed == 0` subject with one in band, and two are the direct-gap guard firing on a pair
whose seats had split a whole octave.

**Open, carried as findings:** #0364 (the canon RHYTHM mine assumes the pair is actuator ordinals
1-2; the detector shows it is not, and re-mining moves every canon) and #0365 (the seat is chosen
from the 2-bar subject and applied to the 8-bar solved dux).

### 11.13 · RULED — canons are closed (operator, 2026-09-14)

> **Superseded by §11.14 (2026-11-24).** The operator reopened canons by asking for the journey and
> duration work; `key_plan: journey` is live on `octave_accompanied` and `contrary_accompanied`.

> "approved, reluctantly, we've gone as far as we can on canons."

Given on the §11.12 selection A/B (recorded here 2026-09-15; the ruling had lived only in session
notes). The Bob/Chaz checkpoint on both sides of that A/B said *not fit* for reasons no canon lever
reaches: no chromaticism (`key_plan: single`, travel dropped by §11.11), the image and the free bass
entering together at bar 3, the appended close, and the circling bass. Subject selection was not the
binding constraint, and what remains are the scope ruling's own cuts. **No new canon work without the
operator asking.** The open canon findings stay in the queue, and the canon-breathing audition set
(`canon_breathing_solution.md`) is closed by this ruling rather than listened to.

### 11.14 · The phrased dux — a long contrary canon planned as phrases (2026-11-25)

The operator reopened canons by asking for them (the 2026-11-24 journey and duration work), then
heard `output\composer\canon_017` (contrary_accompanied, Gm, seed 4229, 33 bars) as *"barely a
canon, more like a dirge"*, and approved this design on 2026-11-25.

**Diagnosis.** Two 2026-11-24 changes stretched the contrary canon from its 8-bar body to 31 bars:
the journey (`f626ea7d0`) and the duration target (`70be82cd0`). The span schedule that fills the
body was built for 8 bars. Past the 2-bar subject it draws a cell family for every half bar or bar
and lets the cheapest cell win. The result in canon_017 is 124 cells, each 2 to 5 subject notes,
with no phrase, no cadence and no return of the subject. The arch cost pulls every span back to the
subject's own level, so the dux stays within F3 to G4 throughout. That is the §0.3 condition,
*"the listener never hears a subject"*, reached again by length rather than by the old walk. The
octave canon gained head sequences, cadential stations and a complementary bass for its long
form, but each of those is gated `not inversion`, so the contrary canon never received them.

The accompanied canon keeps its planned key stations and infers the chord on either side of each
seam from the fixed lines. A delayed image crossing the seam uses pitches common to its minting
and sounding keys. The bass can choose a nearby opening chord tone and must satisfy the same
chromatic warrant as the piece checker. The canon body span records its extent, with the harmonic
grid carrying its local keys and chord roots.
The planner tests the bass rhythm and pitch together against the fixed images, keeping the
first complete legal accompaniment on the canon plan. Rendering reads that accompaniment.

**The corpus** (`canonical.db`, leaders of BWV 988/9, 12, 15, 21, 1080 *per augmentationem in
contrario motu* and 1086, measured 2026-11-25):

| | Bach's canon leaders | canon_017's dux |
|---|---|---|
| phrase cadence | a thinned bar of 1-3 notes every 4-8 bars (988/9: bars 8, 16, 22, 30; 988/12: 8, 17, 22; 1086: 8) | none; 4-6 notes in every bar |
| exact head return | at the section start (988/9 bar 9, 988/12 bar 18, 988/15 bar 17, 1086 bar 9) | never after bar 2 |
| register by 4-bar phrase | means move 3-9 semitones (1080 rises +9 into its second phrase, 988/12 +6 at its second half) | means within 58-62 throughout |
| pace (median inter-onset interval) | a 16th in 10 of 19 detected canons, an eighth in 5; interquartile band 1/16-1/8 (`canon_register.yaml` `leader_pace`) | a quarter (8-note subject of quarters and eighths) |

**The design.** It is a plan, not a search, and it changes only the schedule's content and the
draw's order. The solver, the gate and the derivation invariant are untouched. A preset opts in
with a `phrasing:` block, so every other preset composes byte-identically.

1. **Phrases.** Each key station is tiled into `round(bars / phrase_bars)` phrases (at least one),
   their lengths as even as the station allows. With `phrase_bars: 6`, the centre of Bach's 4-8,
   canon_017's stations of 9, 17 and 5 bars become phrases of 5+4, 6+6+5 and 5.
2. **Roles.** A span may carry a ROLE, which fixes its domain:
   - `subject`: the whole subject restated at every station arrival after the first. This is the
     section-start head return, in the new key.
   - `cadence`: the last bar of every phrase except the final one, whose cadence is the appended
     close. One cell is followed by a held arrival of at least `cadence.hold` of the bar (half),
     reached by a step and landing on a `cadence.degrees` degree of the local key (1, 3 or 5).
     This makes Bach's thinned bar. The inverted follower thins two bars later, so the texture
     thins rather than halts.
   Every other span keeps the drawn family. The span after a phrase's head is `seq`, so the head
   is spun at once; a phrase that opens on neither a station nor the opening starts on `head`.
3. **Register by formal role.** Each span carries a diatonic target offset that the arch and the
   seat cost read in place of the fixed 0. The first and last stations sit at `register.home`,
   the middle stations at `register.away`, and the middle's last phrase (the one before the
   return) at `register.climax`. This is set by role, never interpolated over the piece (L028).
4. **Pace at the draw.** A phrased canon's dux is built from its subject's cells, so the dux moves
   at the subject's pace. `canon_select.rank_key` therefore gains a third term: the subject's
   median inter-onset interval inside the mined `leader_pace` band. It is an order statistic of
   durations, so it stays within one unit (L028); a notes-per-time density would cross two. As
   with the other two terms, this is selection and not repair. It orders the admitted candidates,
   and the first that solves still wins. An unphrased preset reads 0 on it, so its order holds.

**Prediction (canon_017's brief).** The stations stay Gm@1, B♭@10, Gm@27. The subject sounds
whole at bars 10 and 27. The dux holds a note of at least a half bar in bars 5, 9, 15, 21 and 26,
and the follower does the same in bars 7, 11, 17, 23 and 28. The dux's phrase register rises
through bars 10-26 and peaks in bars 22-26 before the return. If any admitted subject falls in
the pace band, a different subject is drawn and every note moves. Hard stops: a refused solve, any
checker error, or a cadence bar that does not thin.

**As built, measured on the one confirming compose (2026-11-25).** canon_017's exact brief composes
33 bars and 609 notes with 0 checker errors and 15 warnings, all parallel kinds, which are costs.
The draw ranked draw 4 first, a 13-note subject at Bach's pace, and it solved in 71 nodes.

| prediction | measured |
|---|---|
| pace in band, every note moves | held: the dux runs 6-10 notes a bar in eighths and 16ths (153 eighths, 38 16ths, 21 quarters) |
| subject whole at bars 10 and 27 | held: the exact interval sequence in both, entering on degree 2 of B♭ and degree 3 of G minor |
| dux thins in bars 5, 9, 15, 21, 26 | held: 3, 3, 4, 3 and 3 notes, each ending on a held arrival |
| follower thins in bars 7, 11, 17, 23, 28 | held: 3, 3, 4, 3 and 3 notes |
| register rises through 10-26, peaks in 22-26 | **not held**: 4-bar phrase means stay within 57.6-61.8 |

Two gaps remain, and they share one cause. A role span's line is placed a link step (±1 or ±2)
from the previous note, so the plan decides what sounds but not where. As a result, the subject
returns on whichever degree that step reaches, rather than on its own opening degree in the new
key. The register target is only a 0.25-per-step pull on each cell's first note, against a clash
weight of 1.0, and the sequences then carry the line back down. The cure is to let the plan seat
the subject return and each phrase head: the entry degree and octave are planned, and the entry is
reached by a leap, as Bach's phrase entries are. That is a second design pass, held for the
operator's word under the one-compose rule.

**Second pass — planned entries (operator's word, 2026-11-25: "fix gaps first").** A phrase's
ENTRY is placed by the plan; the line between entries still flows by step, as before.

- A `subject` span enters on the subject's own opening degree in the local key, so the return
  sounds in the new key as the opening sounded in the home key. It takes the octave of that degree
  nearest the span's register target, with the other side's octave as the second candidate.
- An interior phrase's first span becomes a `head` role. It takes the head-family cells only, and
  it enters on a `stable_degrees` degree (the tonic triad) within `entry_reach` diatonic steps of
  the target, the exact target first. With targets of 0, 2 and 4 the entry lands on degrees 1, 3
  and 5 respectively, so the target is itself a triad tone.
- An entry is reached by whatever interval those conditions require, at most an octave and a half
  (the arch about the target bounds it), and the gate judges it like any other note. The schema
  gains `stable_degrees` (shared by the cadence arrival and the entries) and `entry_reach`.

*Prediction.* The draw is unchanged (draw 4). The subject returns at bar 10 starting on B♭ and at
bar 27 starting on G. Interior phrase heads enter at bar 6 (home), bar 16 (away) and bar 22
(climax). The dux's 4-bar phrase means rise to about +3 semitones over home in bars 10-21 and to
+5 to +7 in bars 21-26, then return. Cadence bars stay thin. Hard stops: a refused solve, a checker
error, or a phrase mean that does not move.

*Measured (one compose).* 33 bars, 603 notes, 0 errors, 11 warnings (from 15); draw 4, solved in
77 nodes. Cadence bars stay thin (3-4 notes in 5, 9, 15, 21, 26; the follower in 7, 11, 17, 23,
28). The phrase means rise to +4.5 semitones over home in bars 13-16 and +3.4 in 21-24, against
+5 to +7 predicted. **The surprise:** the bar-10 return sounds G3 B♭3 D4, the opening itself, in G
minor. A station inflects the home lattice and never re-roots it (`canon_image._region_tables`),
so a dux degree is a HOME degree, and in a B♭ station home degree 1 is still G. The entry, head and
cadence degrees were read in the home frame, so in B♭ the "tonic triad" was G minor's. The same
error drew the B♭ heads and cadences toward G minor's triad, which accounts for part of the
register shortfall: B♭'s triad sits a third higher on the lattice. The fix is to count a local
degree from the station tonic's own home degree (`theory.chord_letters.letter_degree`), tested in
`canon_phrase_plan_test`. The compose that confirms it is held for the operator's word, since this
compose was a surprise and the next is the change's second (way_of_working.md, Hard stops).

*Confirmed on the operator's word (2026-11-25).* 33 bars, 603 notes, 0 errors, 8 warnings; draw 4
solved in 74 nodes. The subject returns at bar 10 as B♭3 D4 F4 D4 E♭4 A3 C4, the subject in B♭,
and at bar 27 as the opening in G minor. The B♭ phrase heads enter on D4 (bars 16 and 22), and
the B♭ cadences hold D4 (bar 15), F4 (bar 21) and F3 (bar 26), all on B♭'s triad. Cadence bars stay
thin: the dux plays 3, 3, 3, 5 and 3 notes there, and the follower 3, 3, 3, 5 and 3 two bars later.
The register prediction is not met. Phrase means sit 2-3.4 semitones above home through bars 9-24
(60.2, 61.2, 58.7, 61.6 against 58.2) and return to 57.9, a rise at the low end of Bach's 3-9.
The climax head took its second entry (D4, not F4), and the line between entries drifts back
toward the previous level. The register target still binds only at entries, not through the
phrase. That is recorded here and not pursued: a third compose on this change is outside the
process, and the change answers the complaint it was made for.

---

## 12 · Rulings — RULED by the operator, 2026-09-02

All ten were ruled on the proposal as written below; the proposals are now the decisions.

| | Ruling |
|---|---|
| R-1 | **Build the general engine**, staged and additive; the old treatment is deleted only after the Stage 2 ear gate, with approval. |
| R-2 | The red test **stays red, unedited**, until Stage 2 turns it green by design. |
| R-3 | **Keep `voice_count ∈ {2,3,4}`**; the 5- and 6-voice rows (canon a 4 over a bass, BWV 1076/1077/1087 #11/#13) are parked pending an engine-wide N-voice ruling. |
| R-4 | A structural crossing class on a shared-body consort is **refused by default**, naming the fix; `crossing_exempt: true` on the preset opts a keyboard canon in deliberately -- both at LOAD (the refusal) and at the CHECKER, which exempts exactly the declared image pairs over the body (#0356). |
| R-5 | **Inferred harmony; the 3-voice accompanied canon is the default genre**; 2-voice rows are the special case, `chord_not_stated` tolerated there. |
| R-6 | `--bars` on periodic / spiral: **whole turns, rounded down**, never a partial turn. |
| R-7 | The enigma as a draw objective is **deferred past Stage 7**; the riddle engraving and the solver ship. |
| R-8 | **Mine the cantus firmi from canonical.db** into `data/cantus/` with provenance. |
| R-9 | **Corpus defaults** for the presets: 1-bar delay, tonal at imperfect intervals, real at unison / fifth / octave, a free bass at 3 voices, Goldberg-frame lengths. |
| R-10 | Default close is the **corpus split**: `follower_completes` with a free bass, `appended` for pure 2-voice rows, `free_coda` only where a preset asks. |

The original questions, kept for the record:

- **R-1 Direction.** Replace the canon's *treatment* (band / cells / seat / greedy line) with the
  map-and-solver engine, keeping the material seam, the gate authorities, the invariant shape and
  draw-time feasibility. Yes / no.
- **R-2 The red test.** `check_composed_canon_is_strict_and_clean` was left red under the
  "subject stricter than stretto" diagnosis. The audit attributes the unisons to the band (CI-5)
  and the parallel to the coda template (CI-7). Proposal: leave it red until Stage 2 turns it green
  by design; do not edit it.
- **R-3 Voice cap.** `voice_count ∈ {2, 3, 4}` excludes the triple canon *a 6* and the canon *a 4*
  over a free bass (5). Proposal: keep the cap; those rows wait for an N-voice ruling.
- **R-4 Crossing on shared bodies.** For a `structural` crossing class on a keyboard consort:
  refuse (Bach's distinct-body answer) or mark the canonic pair `crossing_exempt` (the L004
  "intentional and marked" clause)? Proposal: refuse by default, `crossing_exempt: true` as an
  explicit per-preset opt-in.
- **R-5 Harmony.** With `harmonic_grid: inferred` a 2-voice canon still cannot state every triad;
  `chord_not_stated` stays the warning it is, and the free bass is the harmonic completion (Bach's
  own answer). Confirm that the 2-voice rows are auditioned on that footing.
- **R-6 `--bars` on perpetual canons.** Proposal: `cycles = requested // cycle_bars`, never a partial
  turn.
- **R-7 The enigma as a draw objective** (a leader with ≥ 2 solutions). Proposal: defer past Stage 7;
  ship the riddle engraving and the solver first.
- **R-8 Cantus sources.** Mine the royal theme, the Goldberg bass and *Vom Himmel hoch* from
  `canonical.db` into `data/cantus/` (they are Bach's material, like every other mined artefact).
  Confirm.
- **R-9 Corpus defaults.** Adopt the §2 measurements (typical delay, interval, length, free-bass
  presence per type) as the presets' defaults: 1-bar delay, tonal at imperfect intervals, real at
  unison / fifth / octave, a free bass at 3 voices, Goldberg-frame lengths (32 / 64).
- **R-10 Default close.** `follower_completes` (the Goldberg practice, §7.1) for accompanied
  canons and `appended` (the unified close) for pure 2-voice rows — or `appended` everywhere for
  one mechanism? Proposal: the corpus split; both are data either way.

---

## 13 · Tests and fixtures (E007 — each checker with what it rejects)

| Module | Must accept | Must reject |
|---|---|---|
| `canon_spec` | every §10.2 preset; the v1 block | each §10.1 refusal, one fixture per clause |
| `canon_map` | composition is associative; `real` ≡ `tonal` at level 7k; a reverse map applied twice is the identity in time | a `scale <= 0` map; `real` at level 4 outside a spiral |
| `canon_order` | delay-only → index order; any reverse → outside-in permutation; both are permutations of `range(n)` | a strategy returning a non-permutation |
| `canon_admit` | a hand-built subject that strettos with itself at the fifth at a half-bar | the same subject at the second at a beat (parallel seconds) |
| `canon_solver` | a 4-bar hand subject over 8 bars at the octave, delay 1 bar: finds a solution within the budget, deterministic across two runs | an over-constrained spec (unison, delay ¼, mensuration 1:3) refuses within the budget with the message naming the span |
| `canon_invariant` | the solver's output; the shipped canon (special case) | one fixture per map term (§9) + cantus altered + dropped/added; negative control on a free note |
| `canon_enigma` | recovers the map from a canon the solver built | returns empty for a leader whose only image at every candidate map carries a hard fault |
| `canon_free` | a bass under two fixed voices is gate-clean | (the solver's own refusals) |
| end to end | one compose per preset row at Stage ≥ its stage: `error_count == 0`, invariant clean, annotation labels present | — (E010 gates the audition, not the test) |
