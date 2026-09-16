---
id: 346
slug: bars-request-not-exact-under-appended-close
severity: low
disposition: implemented
scope: driver
rules: [L017, L021]
blocked_by: []
---

## Problem

`--bars N` is specified as the PIECE TOTAL, "N bars end to end" (`planner_authority_specs.md`
S4.4). The driver narrows the request to the body's share by subtracting `ClosePlan.span_bars`
(`driver.compose`: `body_request = total_bars - close.span_bars`), the S5.3 close BUDGET
(lead-in 3 + departure 1..15 + resolution 1 = 5 or more bars). But the close the engine actually
appends is the final cadence's own span (`close_append.append_final_cadence`: a 2-bar retrieved
Bach final, or a 2/3-bar template close) -- the S5.4-S5.9 lead-in/departure engine that
`span_bars` budgets for was never built (`unified_close.md` Stages 1-3 built the appended Bach
final instead). So the piece comes out `N - close.span_bars + final.bars`, i.e. 3 to 16 bars
SHORT of N.

The same gap sits on the MINED length route (`genre_length.draw_debt_body_bars`): a mined PIECE
total has `close.span_bars` taken off it to make the body, and the appended close gives back only
`final.bars`, so a mined genre (the sinfonia, the sarabande) composes ~3 bars shorter than Bach's
distribution says.

Before Stage 3 (carve-out) the request was even further off (`N - close.span_bars`, the close
carved INSIDE that): Stage 3 moved it from 5-off to 3-off and made the arithmetic visible, it did
not introduce it.

## Repro

```
compose --genre prelude --home-key C --seed 1000 --bars 32 --no-pdf --out output\lab
```

`batch_summary.txt` reports 29 bars (body 27 + a 2-bar appended final), not 32.

## Coverage

`--bars` on any bar-planned genre (device_schedule honours the request exactly as a BODY request;
the imitative/periodic debt routes take it the same way); every mined-length genre.

## Impact

Low: auditions use the genres' own lengths, and the discrepancy is a constant per piece, not a
musical fault. But the spec's sentence "the piece comes out at exactly N" is false as built, and
`ClosePlan.span_bars` now budgets for music that does not exist.

## Fix sketch

Decide what `ClosePlan.span_bars` IS now. Either (a) the S5.4-S5.9 lead-in engine gets built and
the budget becomes real, or (b) the request is narrowed by the final's own span -- which is known
only after the final is drawn, so `--bars` would have to be honoured by drawing the final FIRST
(the periodic spine already does this) and the mined route would take `final.bars` off the mined
total instead of `span_bars`. (b) also retires `close.span_bars` as a length term and leaves it
only to the bar-context multipliers. Operator's call; both are ear-neutral for un-requested lengths.

## Update 2026-09-05 — operator ruled (b); the analysis found what (b) has to break first

**Ruling (operator, 2026-09-05): take (b)** — retire `close.span_bars` as a length term, narrow the
request by the final's own span, drawing the final first.

Analysis before building found an obstacle the Fix sketch did not know about, plus a latent defect
that (b) turns out to be the cure for. Both are stated here because they change what (b) costs.

### The obstacle: the final's identity is CIRCULAR on body length

The final cannot simply be "drawn first", because **the drawn final depends on the body length it is
supposed to determine**:

```
cadence_planner.build_cadence_spec:  variant = cadence_rng.randint(0, _VARIANT_MAX)
cadence_planner.plan_cadences:       interiors are built FIRST, in bar order, then the final
```

`variant` comes off a single shared seeded stream, so the final's variant is a function of **how many
interior cadences were built before it**. That count depends on `body_bars` twice over — arrivals are
filtered by `resolution >= body_bars - 1`, and `apply_budget_demotion(total_bars=body_bars)` drops the
lowest-tension survivors against the budget. So `body_bars -> interior count -> stream position ->
final.bars`, and (b) needs `final.bars -> body_bars`. A driver-side pre-draw would consume the stream
at a different position and predict a DIFFERENT final from the one the planner then draws.

Everything else (b) needs is already available at the driver's narrowing point:
`brief.metre`, `brief.mode`, `brief.home_key`, `brief.seed`, `len(scoring.assignments)`, and
`running_subdivision` — which is pure brief arithmetic (`Fraction(1, brief.base_subdivision)` when
`rhythmic_archetype` is running or `continuous_flow`, `composition_model/base.py:205`). The variant is
the only circular term.

### The latent defect this exposes: `--bars` silently swaps the closing gesture

Because the final rides the interiors' stream position, **changing `--bars` changes which Bach final is
drawn** — `--bars 31` and `--bars 32` can close with different gestures, for no musical reason. The
same is true of any change that adds or drops one interior cadence. This is invisible today and is not
what a length request should do. It needs no separate finding: (b) is its cure.

### What (b) therefore requires

1. **The final draws its variant from its OWN seeded stream** (`random.Random(seed + <final salt>)`),
   independent of the interiors and of body length. This is the load-bearing change; it is also the
   defect fix above, and it makes the final's identity a property of the piece rather than of its
   length.
2. **A pure `final_span_bars(...)`** the driver calls to narrow the request, sharing the draw with
   `build_cadence_spec` so the two cannot diverge — retrieved path returns `retrieved.bars`, template
   path returns `load_cadence_template(draw.template).bars`. Neither needs the arc or `total_bars`
   (only `_octaves_for` does, and it is past the span decision).
3. `driver.compose`: `body_request = total_bars - final_span_bars(...)`, and
   `genre_length.draw_debt_body_bars`: `body = total - final_span_bars(...)`, both replacing
   `close.span_bars`.
4. `ClosePlan.span_bars` stops being a length term and is left to the bar-context multipliers.
5. E007 guard: a fixture asserting `final_span_bars(...) == plan_cadences(...)[-1].bars` across a
   matrix of (mode, metre, subdivision, seed), so the shared-draw contract is falsifiable.

**COST, and why it needs the ear before it is built:** step 1 changes the final's variant, so **every
piece's closing gesture changes once** — a strictly larger blast radius than #0352's (which kept the
same drawn final and only stopped re-striking held notes). It is a one-time, deliberate change, and it
buys both an exact `--bars` and a close that no longer depends on the piece's length. That trade is the
operator's, and it was not visible when (b) was chosen.

## Update 2026-09-15 — operator ruled BUILD (b) on a branch, blind A/B before anything lands

**Ruling (operator, 2026-09-15):** build route (b) exactly as the 2026-09-05 steps 1-5 say, on branch
`s/f0346-exact-bars`, and hand him a BLIND A/B (master vs branch, each piece at its own default length,
harpsichord, unhumanised `.mid`). His ear decides; nothing lands before the verdict. Disposition stays
`open`.

### What the 2026-09-05 analysis under-stated (re-read against `master` 5bf772b7, before building)

1. **The final's inputs are NOT pure brief arithmetic shared by every model.** `running_subdivision`
   (retrieved Bach final vs family-drawn template) is decided per MODEL: the shared spine
   (`composition_model/base.py`) gives `1/base_subdivision` when the archetype is `running` or the
   piece is `continuous_flow`; `device_schedule_model.plan_spine` ALWAYS passes it; the periodic spine
   NEVER does (a `Freude` minuet is `running` yet closes on a template); the canon appends no final at
   all. So the driver cannot rebuild the draw from the brief: the model must state its final ONCE and
   both its spine and the length routes must read that one statement. Built as
   `CompositionModel.final_cadence_request` (policy hook `final_running_subdivision`, overridden by
   device_schedule and periodic; the canon returns None).
2. **Not every interior keeps its stream position.** The periodic spine draws the FINAL FIRST (its
   span decides the binary midpoint), so today the final is shared-stream draw 0 and the medial
   double-bar is draw 1. Moving the final to its own stream makes the medial draw 0. The medial's
   template is fixed by its slot (`comma`, 1 bar) and its bar is `(body + final.bars) // 2`, so only
   its WEIGHT label (`comma`/`light`) can flip -- and both weights carry identical gesture traits
   (`weight.yaml`: 1 bar, no suspension/trill/hemiola) and nothing renders off the label, so the medial's
   NOTES are unchanged; the trace label may change. Base-spine interiors are drawn before the final in
   bar order and are unchanged.
3. **`--bars` reaches only the device_schedule model (the prelude).** `draw_debt_body_bars` never reads
   `brief.schedule_bars` and neither canon model's `body_bars` does, so on the imitative, periodic,
   prelude_arch and canon genres `--bars` is ignored today and stays ignored. The Coverage line above
   ("the imitative/periodic debt routes take it the same way") is wrong. Exact `--bars` is delivered for
   the prelude; the other routes are a separate problem (not fixed here).
4. **The latent "--bars swaps the final" defect is unreachable through `--bars` in today's roster.** The
   only genre `--bars` reaches is `continuous_flow` (zero interiors), so its final was already draw 0
   whatever the length: `--bars 31` vs `--bars 32` on the prelude drew the same final BEFORE this change
   too, and that compose cannot discriminate. The cure is proven instead by a unit fixture that changes
   the interior COUNT under a fixed request and asserts the final is identical.
5. **On the MINED route more than the close changes.** body = total - `final.bars` instead of total -
   `span_bars`, so a mined piece comes out at exactly its mined total and its body grows by
   `span_bars - final.bars` (at least 2, typically 3): the key journey, entries/gait and midpoint move
   with it. The mined genres in the roster are `sarabande` (periodic) and `sinfonia` (imitative).
6. **`ClosePlan` loses both plan-time consumers.** `formal_planner` drew it only for `--bars` and the
   mined route; with both replaced it is no longer drawn at plan time (`close_shape.yaml` stops being a
   planning dependency), `FormalPlan.close_plan` stays None, and `span_bars` keeps only its S5.3 budget
   meaning for the unbuilt lead-in engine. The bar-context resolver (`close_context`, unwired) reads
   `ClosePlan.bars`, never `span_bars`.

### Design as built (no generation knobs, no fallbacks)

- `planner/cadence_final_draw.py` (new): `FinalCadenceRequest`, `draw_final_cadence` (the ONE draw,
  variant off `SEED_CADENCE_FINAL_SALT` = 431), `final_span_bars`, `appended_close_bars` (0 for a Form
  with no final), and `assert_final_span_agrees` (the plan-time gate, run by `formal_planner.plan` for
  every model: the final the spine appended spans what the request draws).
- `cadence_planner.build_cadence_spec`: an interior draws off `cadence_rng`; the FINAL takes `final=` (the
  request) and never touches `cadence_rng`. `plan_cadences(final=...)` replaces
  `final_family`/`running_subdivision`.
- `driver.compose`: `body_request = total_bars - appended_close_bars(model.final_cadence_request(...))`.
  `genre_length.draw_debt_body_bars(final_bars=...)`: body = mined total - final span.
- M008: `device_schedule_model.py` sits on the 80-statement cap, so its spine's journey selection moved
  verbatim to `device_schedule_spine.schedule_key_journey` (behaviour-neutral) to make room for its
  final-policy override.

### Prediction (written before the confirming composes)

Seeded change: the final's variant moves from the shared stream (draw k, k = interiors before it) to
its own stream. Per shipped genre, at the genre's own length:

| genre (model, length route) | predicted change |
|---|---|
| `canon` (canon, derives) | **byte-identical** -- no cadence, no request |
| `prelude` (device_schedule, derives) | final redrawn; body bars unchanged. Same final span -> bars 1..body byte-identical, only the close differs; different span -> piece length +-1 and the spine journey/tiling (scaled to the piece) may move body seams |
| `invention`, `duetto` (imitative, authored) | final redrawn (retrieved); body bars unchanged; body notes identical unless the span changes (end-anchored register gather) |
| `prelude_arch` (prelude_arch, authored) | final redrawn (template, `dotted` affect, not continuous); body unchanged |
| `bourree`, `minuet`, `hornpipe` (periodic, authored 16) | final redrawn (template); medial stays at bar 9 (`(16+2)//2 = (16+3)//2`), label may flip, notes identical; body identical; piece 18 or 19 |
| `sarabande` (periodic, MINED) | piece = mined total exactly; body grows; midpoint, journey and gait move -- the whole piece changes |
| `sinfonia` (imitative, MINED) | piece = mined total exactly; body grows -- the whole piece changes |
| 7 `canon_engine` genres (canon_engine, derives) | **canon collateral**: final redrawn (retrieved); body unchanged |

Weaver anchors (`sinfonia --seed 1000 --subject prize_Am_1013_08 / prize_C_1010_13 / prize_C_1022_24`):
mined route, so each anchor's body length AND close change; their "re-compose -> byte-identical body"
regression is broken by design and needs re-baselining once the operator rules. Not composed here.

`--bars` confirmation (prelude C/1000): `--bars 32` -> exactly 32 bars (master: 29); `--bars 31` -> 31
(master: 28); both draw the same final (true before too -- item 4).

**Per-piece numbers, computed from the built draw before composing the branch side** (old = shared
stream draw 0, new = own stream; master composed from the main checkout at 5bf772b7):

| piece | master (A) | predicted branch (B) |
|---|---|---|
| prelude C/1000 (default) | 22 bars, final BWV 1087 | **byte-identical `.note`**: the new variant lands on the same stampable survivor, BWV 1087 (the retrieved walk collapses to a few finals; 7 of seeds 1000-1012 keep theirs) |
| prelude C/1000 `--bars 32` / `31` | 29 / 28 bars | **32 / 31 bars**, body 30 / 29, final BWV 1087 in both |
| prelude C/1001 | 41 bars, BWV 1027 (2 bars) | 41 bars, BWV 916 (2 bars): body identical (same span, same tiling), the last 2 bars differ |
| invention C/1000 | 37 bars, BWV 821 (2 bars) | 37 bars, BWV 990 (2 bars): bars 36-37 differ; the adaptive episode ending the body sees the close's notes, so bars 34-35 may re-voice; bars 1-33 identical |
| duetto C/1003 | 48 bars, BWV 862 (2 bars) | 48 bars, BWV 531 (2 bars): bars 47-48 differ, 45-46 may re-voice, the rest identical |
| bourree D/1000 | 19 bars, `cadenza_grande` (3-bar grand flourish), medial bar 9 `light` | **18 bars**, `cadenza_piana` (2-bar descent): bars 1-16 identical (same non-cadence bars, both templates self-prepared), medial bar 9 label `comma`, notes identical; the close is one bar shorter |
| minuet C/1000 | 19 bars, `cadenza_grande`, medial `light` | 18 bars, `cadenza_piana`, medial `comma`; bars 1-16 identical (spare, not auditioned) |
| sarabande Am/1000 (mined) | 29 bars (27 body + 2), `cadenza_finale` (turn, octave) | **32 bars** = the mined total (30 body + 2), `final_neighbour` IAC on a tenth with a Picardy major third; medial moves bar 14 -> 16, the key journey and gait move: the whole piece differs |

Seeds rejected for the audition: prelude C/1000 (identical on both sides -- nothing to hear; kept as the
byte-identity confirmation), duetto C/1002 (master itself fails: episode bar 7 has no clean rhythm
transform, L030).

### Confirmation (one compose per piece, branch side) -- every prediction held

Master composed from the main checkout (5bf772b7), branch from the worktree, `--mechanical --no-pdf`,
outputs in the worktree `output\f0346_ab\{A,B}`. Checker errors: 0 on every piece, both sides.

| piece | result |
|---|---|
| prelude C/1000 default | `.note` AND `.mid` byte-identical to master |
| prelude C/1000 `--bars 32` / `31` | **32 / 31 bars** (master 29 / 28); the closing two bars identical in both, and identical to the default piece's close |
| prelude C/1001 | 41 bars both; only bars 40-41 differ |
| invention C/1000 | 37 bars both; only bars 36-37 differ |
| duetto C/1003 | 48 bars both; bars 45-48 differ (predicted 47-48, with 45-46 allowed to re-voice) |
| bourree D/1000 | 19 -> **18**; bars 1-16 identical; medial bar 9 `comma`; final `cadenza_piana` |
| minuet C/1000 | 19 -> **18**; bars 1-16 identical; medial `comma`; final `cadenza_piana` |
| sarabande Am/1000 | 29 -> **32** (30 body + 2); medial bar 14 -> 16; journey Am@1 Em@15 Am@17; final `final_neighbour` IAC; bars 1-3 identical, 4-32 differ |

Targeted tests: 184 passed (`cadence_final_draw_test` new -- matrix contract, interior-count
independence, must-rejects for a diverged final and a mis-slotted request; `genre_length_test`,
`formal_planner_test`, `close_append_test`, `close_engine_test`, `periodic_test`,
`key_journey_spine_test`, `device_schedule_walk_test`, `cadence_policy_test`, `cadence_family_test`,
`prelude_derivation_test`, `canon_spec_test`). Lawcheck `--new-only` clean; M008 measured directly:
`cadence_final_draw.py` 44 statements, `device_schedule_model.py` 78, `device_schedule_spine.py` 41.

### HARD STOP 2026-09-15 -- the A/B was NOT delivered: Bob hears the branch sarabande's close as broken

**Bob (perceptual, sarabande Am/1000, branch vs master, from the `.note` alone).** Master ends with a
quick falling turn in the treble that lands squarely on the tonic, treble and bass an octave-plus
apart: a full stop. The branch ends with the treble stepping down, then LEAPING UP a fifth to a note
it holds a fourth above the bass -- the last sound hangs, a question with no answer, and no rising
leading note ever pulls into it. Broken, not merely different: the piece does not end.

**Chaz (architectural).** The branch drew `final_neighbour` IAC, voicing `tenth`, `third_quality`
major (the minor Picardy tenth): soprano degrees 1-7-1 with the IAC substitution 1 -> 3, which should
sound A4 - G#4 - C#5 over D2 - E2 - A2. It sounds A4 - G4 - **D5**. Cause, from the code and the plan
data (the grid, not the label): `harmonic_planner_cadence` gives the Picardy resolution bar a
`picardy_third` proto, which `harmonic_planner_resolve` turns into a MAJOR tonic slot (A C# E), so
`cadence_render_pipeline._select_pitches` -> `spell_lines` already spells the soprano's C as C#5;
then `cadence_voice_geometry._apply_picardy` raises the final soprano pitch ANOTHER semitone ("applied
AFTER spelling, so it holds on both the grid and the pre-grid path"), giving D5. A double raise on the
grid path. (The approach G4 falls in the planned iv half of bar 31, so no leading tone is spelled --
observed, not traced further.)

**It is PRE-EXISTING, not introduced by #0346.** No cadence renderer or grid code changed. Counted from
the pure draw over seeds 1000-1999 (minor mode, authentic profile, every template metre): the Picardy
tenth is drawn by 98 seeds on master and 99 on the branch -- the same ~10% exposure. The branch did not
make the defect likelier; it moved sarabande Am/1000 onto it. But every template-final genre in a minor
key (sarabande; bourree/minuet/hornpipe with a minor `--home-key`) closes on this broken sonority for
about one seed in ten, on master today.

**State left for the operator.** The #0346 change is complete, confirmed and uncommitted on
`s/f0346-exact-bars`; composed A/B material sits in the worktree `output\f0346_ab` but nothing was
copied to `d:\downloads\serenda\f0346_close_ab` and no blind key was written. Disposition stays
`open`. Questions: (1) fix the Picardy double raise first as its own finding (it is a separate
renderer defect, and any A/B that happens to draw it misleads the ear), or (2) deliver the A/B now on a
sarabande seed whose branch close avoids the Picardy tenth -- a seed choice that would hide, not
change, what the branch does ~10% of the time.

## Update 2026-09-15 — the bar-context multipliers are gone

The operator refused the rhythm plan and its planner-axis artefact (`planner_authority_rejected.md`
§9), and `close/close_context.py` and `planner/rhythm_plan_context.py` were deleted with them. Item 4
above kept `ClosePlan.span_bars` only for those multipliers, so once (b) lands the field has no
consumer at all: retire it outright rather than keeping it for them.

## Update 2026-09-15 — operator ruled LAND ON PRINCIPLE; rebased onto master and confirmed

**Ruling (operator, 2026-09-15): land on principle, no A/B.** The final is redrawn from its own stream,
one random draw against another, so neither version is better in expectation. The weaver-anchor
re-baseline is accepted with the ruling. This supersedes the blind-A/B ruling and the hard stop above:
the Picardy double raise that stopped the A/B was fixed on master as #0387 (`3e83fde8`).

### Rebase

The uncommitted route-(b) work was moved onto master `3e83fde8` by patch (no stash, no commit). Every
code and doc hunk applied cleanly. The one textual conflict was this finding (master's "bar-context
multipliers are gone" update against the branch's build update): both kept, in the order they were
written. No hunk names anything master deleted (`close_context`, `rhythm_plan_context`, the 13 retired
constants). Master has since gained #0380 (`dbad4132`, `6ab939cc`), which shares no path with this change.

### `ClosePlan.span_bars` retired — and `ClosePlan` has no production consumer left

The property is gone from `close/close_length.py`. Docs: `planner_authority_specs.md` §4.3, §4.4, §5.1 and
§5.3 (a retirement note there covers the unbuilt engine's §5.2, §5.9, §5.10 and §13 references) and
`unified_close.md`; docstrings in `plan_invariants.py` and `tests/genre_length_test.py`. No test read the
field.

**`ClosePlan` as a whole has no production consumer.** Nothing in `src/` constructs one or calls
`plan_close_length` (only `tests/close_engine_test.py` does); `FormalPlan.close_plan` is never assigned or
read; `lead_in_bars` has no production reader, because `register_events.py` and `register_frame_draw.py`
read the `CLOSE_LEAD_IN_BARS` constant directly; `load_close_shape` has only test callers too. Only
`inverse_cdf`, in the same module, is live (`genre_length`). None of the rest was deleted: the ruling named
`span_bars`, and whether `ClosePlan` becomes the home of a drawn lead-in is #0386's decision, where this is
now recorded.

### Confirmation (predicted before composing, one compose per piece)

Predictions were written to the worktree's `output\f0346_rebase\PREDICTIONS.md` first. Baseline = master
`3e83fde8` exported with `git archive` and selected by `PYTHONPATH` in the same checkout (git_sop *Before/after
baseline*); the main checkout was not used because `maurice` sat behind master without #0387 and #0370.
`--mechanical --no-pdf`, outputs in `output\f0346_rebase\{A,B}`.

| piece | predicted | result |
|---|---|---|
| prelude C/1000 (default) | byte-identical: BWV 1087 on both sides | `.note` AND `.mid` byte-identical; 22 bars, 0 errors |
| prelude C/1000 `--bars 32` | exactly 32 (master 29) | **32** (master 29); 0 errors |
| sarabande Am/1000 (mined) | 32 = 30 body + 2; `final_neighbour` IAC, tenth, Picardy; ends C#5 over A2; 0 errors | **32** (master 29); bar 32 **C#5 over A2**; 0 errors, 3 warnings (master 4); bars 1-3 identical |
| invention C/1000 | same length; BWV 990 (master 821); last 2 bars differ, the 2 before may re-voice | 37 both; only bars 36-37 differ; 0 errors, 1 warning both |
| duetto C/1003 | same length; BWV 531 (master 862); same shape | 48 both; bars 45-48 differ; 0 errors, 8 warnings both |

The sarabande's bar 31 is A4 G4 over D2 E2: G natural, no leading tone, then G4 to C#5. That is the
pre-existing #0393 exposure (the cadence grid's half-bar split against a triple-metre `final_neighbour`),
predicted, not introduced here.

### Weaver anchors re-baselined

`sinfonia --seed 1000 --subject prize_Am_1013_08 / prize_C_1010_13 / prize_C_1022_24` (mined route): each
now **31 bars = 29 body + 2 close**, the mined total exactly (was 26 + 2 = 28, the 5-bar budget taken off);
finals BWV 578 (Am) and BWV 787 (both C); **0 errors, 0 warnings** each (the C anchors carried 1 warning);
12 entries, 8 episodes (was 11/7). All predicted. Every committed file replaced file for file; the three
`.flac` renders were REMOVED, not replaced, because they sounded the superseded 28-bar pieces. **They are
re-rendered at integration, once #0382 (the consort fill fix that lets `sinfonia_trio` render in
temperament) is on master; #0382 is being integrated now. Until then the anchors carry `.mid`/`.note`
only** (with the rest of the score bundle), no audio. Not rendered here. Recorded in
`weaver_algorithm.md` §11-§12, whose regression is now "re-compose and every `.note`/`.mid` is
byte-identical, all 31 bars".

### Canon collateral

`canon` (canon model) states no final: byte-identical by construction. The seven `canon_engine` genres
(`canon_engine`, `canon_contrary`, `canon_contrary_accompanied`, `canon_fifth`,
`canon_fifth_accompanied`, `canon_third`, `canon_third_accompanied`) inherit the base spine, so each redraws
its retrieved final off the final's own stream. Their body length is derived and unchanged, and their
interiors keep their stream positions, but a piece gains or loses one bar wherever the new final's span
(2 or 3) differs from the old one's. Not composed or auditioned (canons are closed by ruling); no
exemption added.

### Gate

Targeted pytest: **262 passed** (19 files: the 12 named in the work order plus every test file
referencing `ClosePlan`, `span_bars`, `close_length` or `appended_close_bars`). Lawcheck `--new-only` clean
on the 18 changed `.py` files. M008 measured directly: `cadence_final_draw.py` 44 (largest function 10),
`device_schedule_model.py` 78 (`build_spans` 28), `device_schedule_spine.py` 41, `cadence_planner.py` 65,
`formal_planner.py` 54, `close_length.py` 15. `driver.compose` counts 33 statements on master too (a
2026-06-10 file, exempt): unchanged here. `validate.py` OK.

### Bob -> Chaz checkpoint (invention C/1000, branch vs master)

**Bob was isolated.** He received only `workflow/bob.md` and the two `.note` files under neutral names
(X = branch, Y = master), with no goal, diff or context.

**Bob (perceptual, blind).**
- Bars 1-35 are identical; the files differ only in bars 36-37.
- **X, bar 36: BROKEN at beat 1.**
  - The treble leaps from A3, at the bottom of its range, to C6 for one semiquaver, then drops a seventh.
    It sounds like a wrong octave, and the tritone over the bass F#3 is left hanging in that register.
  - After that the close is textbook: E-D-C over G-C, 3-2-1. But each note is a quaver late, the tonic
    arrives off the beat, and the last downbeat is the bass alone.
- **Y, bars 36-37: works, weak.**
  - A pedal with a trilled flourish: the dominant never gets its third on a beat.
  - The bass reaches the tonic under the trill, a beat early.
  - Nothing breaks. **He prefers Y.**
- **Shared body, bars 1-35, identical on both: not fit.**
  - Clockwork entries every three bars.
  - Unprepared sevenths and ninths held across beat 3 in the entry bars.
  - Bare octaves on 34 of 64 strong beats.
  - Stretto collapsing into octave doubling in bars 24, 27 and 33.
  - Contrary-motion octaves in bars 17-22.
  - Bars 34-35 stuck on a hanging fourth over the dominant pedal.
- **Density:** the countersubject out-notes the subject in every entry bar (9 to 5); the registers fuse in
  bars 34-35.

**Chaz (architectural).**
1. **X bar 36 beat 1 (the break).** Three pre-existing layers; #0346 contributes only which final is drawn
   (BWV 990 instead of BWV 821).
   - (a) **Retrieval geometry.** BWV 990's window (movement 844) has three voices and the piece has two, so
     `cadence/finals_geometry.strata_from_window(n=2)` keeps the top and bottom sounding pitch per attack.
     The top stratum takes C6 and D5 from Bach's running middle voice, then E5 D5 C5 from the upper voice
     entering at 1/8. The splice fabricates the seventh drop and strands the tritone, whose continuation was
     in the discarded middle stratum. The three-voice draw reads actuator lines instead
     (`finals_geometry.py` 44-61); the two-voice draw does not.
   - (b) **Seat.** `cadence_gesture_render._octave_shift` (lines 67-84) centres the resolution on the gather
     target stamped by `register_driver_step._stamp_close_handover` (line 160, `{0: 70, 1: 47}`). The
     spliced peak is tested only against the instrument ceiling.
   - (c) **Seam.** Body bars 34-35 realise the upper voice at median 60 against the planned window
     (72, 69-75), delta -12 (trace `R2`/`R3`), byte-identical on master. No seam-leap law exists since
     `c87fa7b3`.
   - **Disposition: filed as #0394** (all three layers, own session, ear-gated). Not fixed here: every
     candidate fix changes the retrieval or seat of every retrieved-final piece, outside #0346's ruling.
2. **Quaver-late 3-2-1, tonic off the beat, last downbeat bass-only.** Bach's own window timing (the upper
   voice attacks at 1/8, 3/8 and 5/8), plus `_render_voice_line` holding a strata frame's last note to the
   bar line (lines 125-127). That is #0352's contract, operator ear-gated 2026-09-15. No fix.
3. **Y's weak pedal close.** Master's BWV 821 draw through the same path; #0346 no longer draws it.
4. **Shared body faults (bars 1-35).** Byte-identical on both sides and produced upstream of the close, so
   outside #0346's diff; not traced here. They are pre-existing invention-body faults.

**What the checkpoint means for landing.** No fault originates in #0346's code. But the confirmation seed's
new close is audibly broken, by a pre-existing retrieval defect that the redraw moved it onto. This is the
same shape as the sarabande hard stop above (#0387): one random draw against another. **Operator question:
land #0346 on principle with #0394 open, or hold it until #0394 is fixed.**

## Resolution

Route (b), as ruled 2026-09-05. **Landed on principle by operator ruling 2026-09-15** (no A/B), rebased onto
master `3e83fde8`.

- **The final draws off its own stream.** Its variant comes from `SEED_CADENCE_FINAL_SALT`, in
  `planner/cadence_final_draw.py`. That is ONE draw: the spine builds the final from it, the length routes
  read its span, and `formal_planner.plan` asserts the two agree.
- **Each model states its final once** (`CompositionModel.final_cadence_request`); the canon states none.
- **Exact lengths.** `--bars N` narrows by the final's own span, so the prelude comes out at exactly N. A
  mined genre (sarabande, sinfonia) comes out at its drawn total (`genre_length.draw_debt_body_bars(final_bars=)`).
- **`ClosePlan` retired as a length term.** It is no longer drawn at plan time, and `ClosePlan.span_bars` is
  gone from code, spec and tests. `ClosePlan` has no production consumer left; recorded on #0386, nothing
  else deleted.
- **Confirmed**, each predicted before one compose:
  - prelude C/1000: byte-identical `.note`/`.mid`;
  - `--bars 32`: 32 bars;
  - sarabande Am/1000: 32 bars ending C#5 over A2, 0 errors;
  - invention C/1000 and duetto C/1003: 0 errors, only the close bars differ.
- **Bob -> Chaz** on invention C/1000: the redrawn close is broken at bar 36 beat 1. The cause is three
  pre-existing layers, the two-voice strata splice first, and it is filed as #0394. The operator question
  above stands.
- **Weaver anchors re-baselined**: 31 bars (29 + 2), 0 errors, 0 warnings each. Their FLAC renders were
  removed. They are re-rendered at integration, once #0382 (the consort fill fix that lets `sinfonia_trio`
  render in temperament) is on master; #0382 is being integrated now. Until then the anchors carry
  `.mid`/`.note` only, no audio.
- **Canon collateral:** the seven `canon_engine` genres redraw their retrieved finals; not composed (canons
  closed). `canon` is untouched.
- **Gate:** 262 targeted tests passed; lawcheck `--new-only` clean; M008 measured; `validate.py` OK.

### Integration 2026-09-16 — rebased onto master `8ebca3b1`, re-confirmed, anchors re-composed

The branch was rebased onto master `8ebca3b1` (26 commits on, notably #0393 `c7ada6da`, #0375
`8ebca3b1` and the whole prelude break-plan arc). **The rebase was clean — no conflict.** The
confirmation was re-predicted from the rebased code, not carried over from the run above, because
#0393 had landed in between; predictions went to `output\f0346_integrate\PREDICTIONS.md` first.

| piece | predicted | result |
|---|---|---|
| prelude C/1000 `--bars 32` | exactly 32; the break-plan work changed the prelude's figures, not the walk's arithmetic | **32 bars**, 0 errors, 0 warnings |
| sarabande Am/1000 | 32; 0 errors; ends on the major third (C#5 over A2); and with #0393 now on master the bar-31 approach should carry **G#**, the leading tone the earlier run lacked | **32 bars**, 0 errors, 3 warnings; bar 32 **C#5 over A2**; bar 31 is A4 then **G#4** over D2 E2 |
| invention C/1000 | 0 errors | **37 bars**, 0 errors, 1 warning |

All three held; the #0393 exposure recorded above is closed by #0393's own landing, exactly as
predicted from the rebased code.

**Weaver anchors re-composed on the rebased tip (`weaver_algorithm.md` §12).** The 2026-09-15 anchors
were humanised before #0382 (`33f7155e`) cut the consort connection fill to 1.0 tick, so their
`.human.mid` still carried ducked-note overlaps and `publisher/temperament.temper_track` refused the
render (`tick 2752, channel 0: note 71 starts while [72] still sound`). Re-composed with the §12
recipe, each **31 bars, 0 errors, 0 warnings**, and `.note`/`.mid` came out **byte-identical** to the
committed files on all three — the weaver regression held exactly. Read as MIDI, the old `.human.mid`
files carried 215 / 228 / 182 same-channel note overlaps; the new ones carry **zero**. `.brief` loses
`codetta` (#0375) and gains `contract` / `draw_chord_quality`; `.trace` prints half-bars as `5+1/2`.

**The anchors carry `.note`/`.mid` only — no FLAC — and that is now blocked on the render, not on
#0382.** Their audio is NOT re-rendered here: the open defect *some voices render equal-tempered while
the mix-level check passes* is being fixed on another branch (filed there as **#0409**, integrated
under that id). Rendering now would bake a known defect into a committed reference. The FLACs
are re-rendered once that fix lands. Confirmed by READING the `.human.mid` files, never by rendering
them.
**[Correction 2026-09-16, #0409 integrated]** The fix has landed, and it was not a render defect: the
bends reach every voice; the gate read the mix and decided on a bare comparison, and now certifies each
voice or refuses. So the anchors may be re-rendered — but they play through `sinfonia_trio`, whose
voices the measurement cannot certify (#0412, awaiting an operator ruling), and a render there now
writes its FLAC and refuses to certify it. Re-rendering the anchors as references waits on that ruling.

Gate re-run on the rebased tip: the targeted pytest set green, `validate.py` OK, lawcheck `--new-only`
clean. Committed and integrated 2026-09-16 under the operator's standing authorisation for this
unattended session.
