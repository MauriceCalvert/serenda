# Canon engine — a general, data-driven derivation engine for every canon type

**Status: DESIGN, 2026-09-02. Stages 0-1 built (Stage 0: the v2 spec loader with the v1 translation,
`CanonSpec` beside `CanonLock`; Stage 1: the map algebra, image minting, and the general derivation
invariant -- `twisted`/spiral deferred to Stage 6, the enigma solver to Stage 7). Stage 2 (the cell
solver + the `canon_engine` Form) built and taken through its EAR gate, then carried into a Stage-4
ACCOMPANIED canon (a free bass, R-5) -- OPERATOR-APPROVED by ear 2026-09-02 (§11.1). Stage 3
(non-octave tonal intervals + diatonic inversion, on distinct-body consorts) built 2026-09-03 (§11.2);
Bob-clean and register-separated, but harmonically static -- the `key_plan: journey` layer is the
unanimous next step (§11.2). Stages 5-7 not built.** Companion spec:
`docs/Tier4_Specs/canon_engine_specs.md` (module contracts, fixtures). This document supersedes
the 2-voice strict-canon design recorded in finding #0136's resolution and `src/canon/_readme.md`
for *direction*; the shipped code stays the measurement baseline until the engine below replaces
it stage by stage (§11).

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

`WeaveLine` already has `transposed(line, level)`, `inverted(line, axis)` and `sliced`; the map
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

### 4.4 Search

Depth-first with forward checking over the span order, candidates by ascending cost, deterministic
(A005: the only RNG is the planner's span schedule and the subject draw). On exhausting a span's
domain the solver backtracks one span; a node budget (`canon.solver.node_budget`, default in
constants) bounds the walk. Exhausting the budget is a **refusal**, not a relaxation: the draw
(§8) tries the next admitted subject exactly as `canon_draw` does today, and after its budget
refuses with a message naming the map, the span and the fix (L021).

### 4.5 Feasibility at the draw (kept from #0136, generalised)

`admits(subject, maps)`: the subject's own images under the map set, over the subject's span,
are gate-clean -- the weaver's stretto table (`weave_stretto.stretto_entries`, §4.4 of its design)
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
| `generate_pair` | `draw_canon_pair`: rehearse the whole piece per subject | `canon_draw`: `admits(subject, spec)` per subject (§4.5); the whole solve is NOT run at the draw |
| `body_bars` | `canon_length`: 5–7 ground cycles + 2 | `open`: `--bars`/scope minus the appended final (#0346 pattern), else the corpus-mined canon length band (§2). `periodic`/`spiral`: `cycles · cycle_bars` |
| `plan_spine` | one key, zero cadences | `key_plan` → the key journey (`single` / `journey` via the inherited `journey_labels` + `allocate_key_bars` / `spiral`); `open` → ONE final `CadenceSpec` at `body_bars`, then `close_append.append_final_cadence` (the ritornello pattern, `ritornello_model.py:109-118`); `periodic`/`spiral` → zero cadences |
| `build_spans` | tiles the ground; `plan_harmonic_grid` | draws the **span schedule** (A005: the one RNG use), runs the **solver** (deterministic), stores the `CanonSolution` on the plan (generators as `WeaveLine`s, maps, seats), and returns `PlanSpans` whose `entries` are one `EntrySpec` per image entry (`delay` = the map's delay — the slot already exists, `domain_plan.EntrySpec.delay`; `treatment` from `TREATMENT_VOCABULARY`: `imitation`/`stretto`/`inversion`/`augmentation`/`diminution`/`retrograde`), and whose `harmonic_grid` is the `ground` grid or the **inferred** grid read off the solution (`canon_grid_infer`) |
| `render_model_body` | `build_canon` again, then the invariant | emit the images from the solution (`weave_place.realize_line` per image, pure), truncate past `body_bars` (R016), solve the free voices (§5.1), assert the derivation invariant (§9), trace `Placed.role`/`prov` per voice |
| `register_driver_step._canon_plan` | one band for both voices | a per-voice `RegisterFrame` from the solution's seats (still report-only, regime `legacy`, until the N-voice frame of `register_authority.md` §6.8 lands); `attach_register_plan`'s `brief.canon` guard unchanged |
| close (`driver._render_cadences`) | none (private coda) | the unified appended close, N-voice retrieved final (`unified_close.md` §"The canonical target"); nothing canon-specific |
| checker (`driver_pipeline._gate_and_score`) | `check_piece` with `harmonic_grid=plan.harmonic_grid` | unchanged call; `voice_bodies` from the consort decides L004; the canon adds `crossing_exempt` spans only under ruling R-4 (§12) |
| annotation | none | `annotation.model.Span` on `LAYER_THEMATIC` per image voice: `"dux"`, `"comes a 5 sopra, 1 bar"`, `"cantus firmus"`, `"free"` — from the solution, so the label always matches the music (the annotation validator's rule) |
| CLI | `--genre canon` | unchanged; variants are genre YAMLs or `--canon-preset <name>` (a `data/canon/presets/*.yaml` stem overlaying the genre's `canon:` block, A003). There is no `--voices`; voice count stays a genre scalar (axes.md §6) |

### 5.1 Free voices, cantus voices

A **cantus** voice is a generator with **given** material (a `WeaveLine` from `data/cantus/<name>.yaml`,
mined from the corpus where the source is Bach's — the royal theme, the Goldberg bass, *Vom Himmel
hoch*) and one identity image; it enters the solve as fixed notes before any composed generator.

A **free** voice is composed **after** every canonic generator is solved, by the episode
counterpoint solver behind the injected `counterpoint_solver.CounterpointSolver` protocol:
`solve_voice(rhythm_grid, knots, existing_voice, pl_low, pl_high, opening_degree, metre, mode,
config, chord_tones_per_beat=…, frozen_neighbours=…)` (`src/counterpoint_solver.py:41-66`) —
one line through a rhythm grid against an `ExistingVoiceGrid` plus an ordered tuple of
`FrozenNeighbour`s (`episode/solver_types_data.py:22-60`), with spacing, crossing, dissonance and
parallel-perfect costs folded over every neighbour. That is exactly "a bass under two fixed
canonic voices". Its inputs are the inferred grid's chord tones per beat, a rhythm from the span
schedule (the free bass's rhythm is *data*: the Goldberg bass walks in crotchets and quavers — §2),
and the fixed voices as neighbours. The weaver is **not** the free-voice realiser: it has no
input for externally fixed lines (`weaver.py:80-107`, `_assemble` accumulates only its own
candidates) and its contract forbids one (`weaver_algorithm.md` §0).

---

## 6 · Register and crossing

The band cage goes (CI-5). Register is the **seating layer's** business, per image voice:

- each image voice seats its material by `weave_place.seat_to_apex` inside its **own compass**
  (`Scoring.voice_compass()`, per body) under the arc's `register_apex`, or by `seat_octave_for`
  toward a centre when no apex is planned;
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
  schedule draws *which* family (head / tail / CS) each span prefers (a distribution, A005), the
  solver chooses the instance.
- **Links** between cells are ≤ one beat, by step from the cell's last note, scale seats of the
  slot — a gesture, not a walk.
- **Rhythm** is the cell's own; augmentation / diminution / mensuration scale it per image; the
  free bass's rhythm is a mined per-type distribution (§2).
- **The library** stays the sole subject source (`subject_source.DEFAULT_SUBJECT_SOURCE`); the draw
  filter is `admits(subject, spec)` (§4.5). The prize certificate (invertible at 10 and 12, self- and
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
                    rhythm: STRING                       # free voices only: a mined rhythm family stem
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
| `goldberg_fifth_inverted` (var. 15) | 1 generator; v0 `{delay: 1/2, level: 4, inversion: true}`, v1 `{delay: 0}`, v2 free bass `rhythm: walking_bass`; open; journey; inferred |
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
| 3 | intervals ≠ octave, inversion, `journey`; crossing class + consort refusal (R-4) | a Goldberg-model 2-voice canon at the fifth in contrary motion, error-clean, auditioned — **intervals + inversion BUILT 2026-09-03 (§11.2): `canon_third`, `canon_contrary` on `violin_cello`, distinct-body register via `canon_compass`; `journey` deferred as the next step** |
| 4 | free voices via `solve_voice`; cantus voices; inferred grid | the accompanied canon (3 voices) and *in unisono* over the royal theme |
| 5 | `scale`, `reverse`, the outside-in order | crab, augmentation in contrary motion, a mensuration canon |
| 6 | `periodic`, `spiral`, the twist; engraving rubric + repeat | *per tonos* at a tone and at a minor third, back home after 6 / 4 turns |
| 7 | two generators (double canon, 4 voices); `presentation: enigma` | a double canon; a riddle engraving with its sidecar solution |
| — | **delete** `canon_band`, `canon_cells`, `canon_seat`, `canon_line`, the coda half of `canon_spans`, the v1 lock's two refusals | after Stage 2's ear gate, with approval |

Each stage: new modules ≤ 80 SLOC / functions ≤ 30 (M008 — measure directly; `gitdate` fails open
on uncommitted files), unique filenames (M006), tests written as built and run at the gate only,
one confirming compose predicted on paper first, Bob → Chaz, log entry, approval to commit.
**Regression anchors:** three pinned `--subject` prizes per stage (the weaver's procedure), diffed
for determinism only — never as acceptance (E008).

### 11.1 · As built — Stage 2 and the accompanied canon (2026-09-02, operator-approved)

Built and taken through the ear gate as the `canon_engine` Form (`data/genres/canon_engine.yaml`); the
shipped `canon` treatment is UNTOUCHED (still composes; delete only on the operator's word, R-1). Five
findings shaped what shipped, three of them corrections to this design's assumptions:

- **The 2-voice octave pair cannot carry a journey — the journey lives in a FREE BASS (R-5).** Measured:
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
  and overruns the solver's spacing ceiling → no solve. `is_above` neighbours keep the bass under the
  pair moment to moment.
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
- **The harmony is still static — `key_plan: journey` is the unanimous next step.** Every Stage-2/3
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
`kind: free` walking bass on the distinct-body `sinfonia_trio`), operator-approved by ear 2026-09-04,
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

`canon_rhythm.py` + `SolverWeights.max_fast_run` (0 = off, the octave canon's default; the non-octave
presets set 4) cap the dux's consecutive fast run: the draw drops a subject with a 32nd or an unbroken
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
S001), so register separation is a SOFT matter: the solver's spacing cost (ideal 7–14 semitones,
`solver_config.yaml`) is the attractor-to-ideal and repellor-from-clash, and voices wander freely under
it. The float was a mis-seeded anchor, not a missing cage: `canon_bass._bass_anchor` seeded the free bass
an octave below the PAIR CENTRE, which a non-octave follower (a tenth/twelfth ABOVE the leader) skews
upward, planting the bass in the leader's own register where its motivic subject-statement then climbs
over the leader (blind-Bob: *"the bass keeps abandoning its register… no low anchor"*; 21 leader/bass
warnings on the third). The octave canon escaped only because its follower isn't up there skewing the
centre. Fix: seed an octave below the **lower strict voice** (not the pair centre) and let the spacing
repellor keep the wandering bass clear — no fixed register band, no clamp. Result, all C/1000: third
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

---

## 12 · Rulings — RULED by the operator, 2026-09-02

All ten were ruled on the proposal as written below; the proposals are now the decisions.

| | Ruling |
|---|---|
| R-1 | **Build the general engine**, staged and additive; the old treatment is deleted only after the Stage 2 ear gate, with approval. |
| R-2 | The red test **stays red, unedited**, until Stage 2 turns it green by design. |
| R-3 | **Keep `voice_count ∈ {2,3,4}`**; the 5- and 6-voice rows (canon a 4 over a bass, BWV 1076/1077/1087 #11/#13) are parked pending an engine-wide N-voice ruling. |
| R-4 | A structural crossing class on a shared-body consort is **refused by default**, naming the fix; `crossing_exempt: true` on the preset opts a keyboard canon in deliberately. |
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
