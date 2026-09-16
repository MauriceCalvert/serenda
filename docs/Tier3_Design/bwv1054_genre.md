# Genre `bwv1054` — design (occasion `concerto` × form `ritornello` × idiom)

*Opened 2026-07-08. Parent analysis: [bwv1054_grammar.md](bwv1054_grammar.md)
(verified; source analysis dossier retired in the canonical.db rebuild (#0269)). Taxonomy parents:
[genre_taxonomy.md](genre_taxonomy.md), `composition_model_registry.md` (pruned at `6d27e2b8`; the
live registry is [src/composition_model/_readme.md](../../src/composition_model/_readme.md)).*

> **CUT (status noted 2026-09-15).** Nothing below is reachable. The `bwv1054` preset was deleted in
> the M010 roster cull (`ca21c0b0`, 2026-08-06), and the `ritornello` Form this genre was designed on
> was cut entire on 2026-09-02 (`76c3e711`, rename_hygiene.md Phase 3). `genre_taxonomy.md` keeps this
> design, with `bwv1054_grammar.md`, for a future rebuild.

**Verdict first: `bwv1054` is a genre preset for the triple (occasion:
`concerto`, form: `ritornello`, idiom: seed-drawn ∈ {broken_chord, scalar}),
where `ritornello` is a NEW, sixth Form model.** The sectional Form cannot
carry it: sectional's "return" is an alternating texture palette with no
material recall, and the generic cadence planner budget-demotes exactly the
interior arrivals a ritornello frame is made of. The two defining relations of
this Form — a recurring thematic frame surgically truncated/transposed at each
return, and episodes that travel between pinned key stations — are new
machinery. The registry was built for this: one `CompositionModel` subclass +
one registry entry + YAML (`src/composition_model/_readme.md`; the cited
`composition_model_registry.md` §5 was pruned at `6d27e2b8`).

What the goal requires that this design does not address (CLAUDE.md,
Designing): (a) minor-mode home keys — the verified minor schema differs
structurally (dominant-minor stations, flat-side gravity) and is **out of v1
scope** (throw on minor `--home-key` with a message naming this doc); (b) the
inner-string suspension-chain tension in the B section is reduced to what two
voices can carry — flagged untested-by-ear in the dossier (IV.6.7).
**Addressed (finding #0145):** the B2 axis engine's upper strand now carries a
real prepared-suspension chain (a held dotted-8th chord tone resolving down by
step at every half-bar harmony change), and the Epilog P/K cells carry 4-3
suspensions — the two-voice realisation of the inner-string chains, no longer a
struck-only monoculture. The *remaining* gap this approach does NOT address: the
suspension resolves ACROSS a mid-bar strong beat (beat 3), not across the
barline, so consecutive bars do not tie one held note into the next (per-bar
renderer purity forbids cross-bar coupling without a two-bar figure); a true
barline-tied chain would need a suspension-pair figure spanning two axis legs.

---

## 1. The vector layer

- **Occasion `concerto`** (group `free`, like toccata/prelude — a rhetorical
  function, not a new group; avoids widening `VALID_OCCASION_GROUPS`):
  `default_form: ritornello`, `legal_forms: [ritornello]`.
- **Form `ritornello`**: registered sixth model. `legality.yaml forms:` gains
  `ritornello: {legal_idioms: [broken_chord, scalar]}` — the idiom biases the
  episode-travel vocabulary (broken_chord → chord-spin/leap-cascade family;
  scalar → turn-descent/fifths-scale-chain family). Ritornello limb cells are
  the Form's own and are not idiom-switched.
- **Genre YAML `data/genres/bwv1054.yaml`**: name/occasion/form as above,
  idiom omitted (seed-draw), `metre: [4, 4]` (fixed — the beat-3 grammar
  presumes it), `voice_count: 2`, `tempo: 120` (house default idiom tempo,
  operator ruling 2026-07-06; audition may revise), `humanisation_intensity:
  0.35` (standing listening chain), `scope: extended`, harpsichord instrument
  profile.
- `--home-key`: any **major** key; minor throws (§ scope above). No key is
  banned: all cell instances are freshly generated, so D major is legal; the
  plagiarism gate (§7) is what enforces distance, not key avoidance.

## 2. The form program (the plan, all critique gaps ruled)

Bar accounting: segments occupy **integer bar spans**; a landing bar belongs to
the unit that closes in it; elision is realised inside the closing unit's final
bar — the PAC lands on beat 3 and beats 3.5–4.5 carry the next unit's
anacrusis/link material, composed by the closing unit's renderer according to
the joint's seam figure. All ratios (3:4:3, tutti:solo, far-point position) are
computed on these integer spans.

Keys relative to major home key K. Arrival enum:
`PAC_PILLAR | IAC_LIGHT | HC_JOINT | DECEPTIVE_THIRD | EVADED | PLATEAU`.

| seg | bars | key | content | ends (arrival, seam figure) |
|---|---|---|---|---|
| R1 | 9–11 | K | H T · F1 · M×3 · C · E(Y P P K Z) | PAC_PILLAR beat 3; **elide** (tail-run) |
| E1 | 2–3 | K | solo link: F5 head-diminution launch, F6 close | none; **butt-joint** into R2 |
| R2 | 2–3 | K | H T F1′ (F1 truncated to 2 C-cells + dominant hold) | HC_JOINT; **carrier swap** |
| E2 | 6–8 | K → V | chord-spin on V-as-plateau: **dominant-annexation plateau 3–4 bars (tonic-pedal-motor texture on the new tonic = the arrival certificate)**, then confirm V with its own dominant; wave-crest close | IAC_LIGHT in V, held arrival; **dovetail**; DECEPTIVE_THIRD into R3's motor |
| R3 | 9–10 | V | M×3 · C · E (tail-only) + echo extension 0–2 bars | PAC_PILLAR in V; **elide** |
| E3 | 3–5 | V → K | F8/F6 travel back; ends ON the dominant of K held (half-bar), **flat-7 anacrusis converts it to V7-of-K** | HC_JOINT; DECEPTIVE_THIRD (motor enters a 3rd below) |
| R4 | 3–5 | K (flat-7 tilt) | H staircase (1-bar stamps ×3, inversion-start melody, subdominant lean), solo-led figuration between | none (kinetic); **elide** |
| R5 | 9–10 | K | M×3 · C · E, **re-elaborated** (§4) with inserted 1–2-bar solo cascade carrying the registral summit | PAC_PILLAR beat 3; **modulating elision** (lament link) into B |
| B1 | 4 | vi | lament-tetrachord launch: bass 8-7-6-5 of vi, 1 step/bar, steps tonicised; SPIN over fused root+broken-chord LH | HC_JOINT (dominant of vi) |
| B2 | 7–10 | vi orbit | F9 axis-descent engine (axis −1 step per 1–2 bars, quarter-note circle walk beneath), then F10 pendulum; ends **2-bar dominant standing on V-of-vi** | PLATEAU → resolution IS the seam; **butt-joint** into B3 |
| B3 | 8 | vi → down 2 rungs | **head-quote ladder**: 2-bar H+T tutti-state quotes stepping down (rung step: −2nd default, −5th seed alt), hinged by 1-bar DIALOGUE solo links = applied V7 of the next rung | none; **scale-walk link** |
| B4 | 3–4 | subdominant side | motor package re-aimed stepwise down the minor circle (M steps −1/bar) | runs on |
| B5 | 8–12 | IV → v → ii of K | **chromatic-lift loop**: each dominant-7th prolonged 2 bars, bass walks to its root then lifts a semitone into the next dominant's first inversion; rungs fixed IV, v, ii; **interior solo PAC at ii** (IAC_LIGHT scoring: solo takes it nearly alone, relaunch in the same bar) | IAC_LIGHT; instant relaunch |
| B6a | 4–6 | ii → V7-of-K | F11 falling-fifths retransition, progressive re-sharpening | PLATEAU (held V of K) |
| B6b | 4+1 | K (false) | **false home reprise**: C-cascade + climb material at tonic pitch, full tutti-state drive to the held dominant — then **EVADED**: bass leaves degree 5 by chromatic step-descent (1 bar) | EVADED; **subvert/hijack** |
| B7 | 10–12 | iii (minor) | far point: 3 bar-long stations (V7-of-iii over its 3rd → iii → iv-of-iii) with **H augmented in one-beat canon** (RH halves, LH answer at 1 beat); **4-bar dominant pedal** (PEDAL-BARIOLAGE, peak +1 step/bar); **2-bar dim7 plateau** (F12 over frozen bass, bar 2 = keyboard-only echo an octave down); Epilog-vocabulary cadence in iii; **cadenza gate** (half cadence on V-of-iii, written silence, ~2-octave solo sweep touching the summit, bare iii quarter-chord) | PAC_PILLAR in iii then the gate; **third-relation splice** |
| A′ | = A | K | **exact plan replay of R1…R5** with R5's trailing Epilog cells (its P/K+Z close) dropped at the limb seam and replaced by the pinned grand close (`cadenza_grande`, 3 bars); no retransition (#0148) | final PAC, held |

Standings budget (critique gap 9): A-part gates are **≤1-bar dominant holds**
(half-bar to 1 bar); 2-bar standings are B-section normal; the single 4-bar
standing is B7's pedal. One EVADED arrival per movement (B6b). Summit rationing:
tonic-of-K in octave 6 (capped to the RH compass), exactly twice — inside R5's
inserted cascade and in B7's pedal/gate zone (A′ replays R5's).

Length policy: `total = 2·A + B` where `A = R1+E1+R2+E2+R3+E3+R4+R5 ∈ [43, 55]`
and `B ∈ [48, 62]` ⇒ legal band ≈ **[134, 172]**. `--total-bars` inside the band
is honoured (B stretchables absorb first: B2, B5, B6a; then A episodes);
outside it, **throw** naming the band (L021 — no silent clamp). Unspecified:
seed-draw inside the band. Far-point check: B6b's evasion must land at
0.58–0.66 of total — the program builder asserts it after fitting.

## 3. Vocabulary and parameters (data, A003)

Cell classes and bass classes are exactly bwv1054_grammar.md §3; sequence-model
parameter ranges §5. They ship as YAML under `data/grammars/ritornello/` — the whole
BWV-1054 dialect lives there and the code is a reusable concerto-allegro
machine: `cells.yaml` (the figures' vocabulary tables — turn/spin/chain/Y/P/K/Z
contours, arity-validated), `skeletons.yaml` (named harmonic FRAGMENTS of
`[degree, quality, span]` chord rows + per-kind RECIPES composing them; the
part language is deliberately dumb — names, params, repeats, nothing else),
`program.yaml` (the stretchable-length table whose order is the draw AND walk
order, the odd-delta field set, the rung ladders, and the ordered A/B segment
lists with key symbols resolved in `grammar/key_resolver.py`; segment bar counts
DERIVE from the composed skeleton span sums), and `bar_programs.yaml` (per-
recipe figure scripts a generic interpreter walks over the figure registry).
Seed-drawn per-instance parameters (contour start degree, turn direction, echo
count 0–2, chain legs within range, rung step −2nd/−5th, E2 plateau length
3–4) are all drawn **in the planner** (A005) and recorded in the plan;
renderers are pure functions of the plan.

## 4. Re-instantiation policy (critique gap 8)

- **A′ = exact plan replay** of A's segment plans (same cell instances — the
  witness's da capo is pitch-literal), replayed WHOLE: the program IS the body, and the
  `cadenza_grande` engine close is APPENDED past it by the shared close engine
  (`close.close_append`, unified_close.md Stage 3) rather than carved out of R5's Epilog.
  Implementation: A′ renders from the SAME frozen segment plans; no re-roll, no MIDI copy
  (the notes are re-emitted by the same pure renderers — composition-level, unlike A004
  performance repeats). The former limb-seam truncation (`_truncation_seam`,
  `replay.truncated_at`, `grid_builder._truncated`, finding #0148) is GONE — it served the
  carve-out, and the append replaced it.
- **R5 vs R3/R1** (mandatory transforms, the 2-voice translation of Bach's
  ~30% re-elaboration): fresh sub-seeded instance parameters for T-turn and
  C-cascade contours; motor bass octave displacement; echo count re-drawn;
  the inserted solo cascade (identity transform of R5); recomposed close
  approach. Phase order + downbeat harmonies + cell classes invariant.
- **R3 vs R1**: transposition to V plus fresh 2-octave S-sweep opener in the
  Epilog (the witness's R2b surgery), echo extension seed-drawn.

## 5. Two-voice realisation

Texture-state machine and micro-rules: bwv1054_grammar.md §7, adopted whole.
Limb→state bindings (critique gap 11):

| unit | state (RH / LH contract) |
|---|---|
| H | HAMMER (tops arpeggiate triad across 3 strikes / root octave-alternated low) |
| T | TURN (degree-5 axis figure / 1-2-3-2 walk in 8ths) |
| F1 | SPIN (C-cells + S-sweep / first-inversion walk-up, hold dominant from beat 3) |
| M | RECITE (octave-alternated motor pitch / rising octave 16th sweep, then both hands contrary-motion arpeggio of the applied dominant = cell D) |
| C | SPIN (chained returning cells / stepwise broken-octave descent converging on the dominant) |
| Y | SPIN — RH sigh-pairs displaced one 16th past the beat over walking LH bass (**ruling**: accept the inner-suspension loss; the displaced re-attacks carry the dissonance clock; audition judges) |
| P | statement→answer (RH pairs, LH rests or anchor; restated with LH answering in parallel 10ths, octave-leaped); the statement top is HELD over the IV→V7 beat-3 change into a 4-3 suspension resolving down by step (finding #0145) |
| K | SPIN (zigzag climb / octave-hop walk) |
| Z | close: RH overlapped step-descents; LH cadence-walk 1-6-4-5-1 in half-beats. The terminal tonic lands on beat 3 as a **cadential 4-3 suspension** — the descent is held over the V7→I change into a dissonance resolving down to the tonic third, sustained to beat 4 (finding #0145); the beat-3 arrival stands, now with ache, honouring the light-interior-close rule (D017) |
| E1/E3 travel | SPIN; E2 plateau | PAD-SPIN (octave-rocking pedal LH) |
| B3 links, echoes | DIALOGUE | B7 pedal | PEDAL-BARIOLAGE | gate | CADENZA |

Compass: RH E3–D6 (MIDI 52–86), LH C2–G4 (36–67) — Bach's own hands in the
witness; per-voice `Scoring` ranges. Tutti states: hands ≥2 octaves apart, LH
floor C2–D3; solo states: ≤2 octaves, LH floor lifted. Homorhythm ⇔ tutti.

## 6. Engine integration (seams)

- **`plan_spine`** (model-owned, PeriodicModel's pattern — `plan_cadences` has
  no pin parameter, so the model hand-builds): `key_journey` = the concerto
  tour as `[(arrival_bar, key)]` from the fitted program; `cadences` =
  **exactly one engine CadenceSpec — the final PAC** via
  `cadence_planner.build_cadence_spec(bar=body_bars, slot=CADENCE_SLOT_FINAL,
  local_key=home, final=<the model's FinalCadenceRequest with force_template="cadenza_grande">)`
  (since #0346 the pin rides on the request the model's `final_cadence_request` builds, so the
  length routes see the grande's 3-bar span too), then `close_append.append_final_cadence`
  moves it past the body. The close is **PINNED to
  the grand 3-bar descent** (`force_template`, finding #0148): the concerto
  tutti demands the broad `cadenza_grande` (6-5-4-3-2-1 over a grounded bass),
  the operator's catalogued grand final flourish — NOT the seed-drawn thin
  2-bar turn, whose light rhetoric a concerto tutti does not want. (The pin once also
  kept the da-capo truncation off a mid-Epilog cut; that truncation is gone — the close
  now appends past the whole replay — so the pin now stands on rhetoric alone.) The final
  gesture is fixed grammar
  (§8), so the model pins it rather than letting the seeded realisation draw a
  light close; `build_cadence_spec`/`realise` assert the pinned template is a
  legal final-PAC candidate. The shared driver renders those 3 final bars with
  the ear-approved cadence engine (the one sanctioned hard close under the
  house flow rule); A′'s Epilog runs full-tilt into it (…M · C · Y → grand
  close), the replay dropping its own trailing P/close cells at the seam. ALL
  interior landings (R1/R3/R5 closes, B5 interior, B7 far-key) are composed by
  the limb renderers (Z + cadence-walk), elided/covered per the flow rule —
  they are deliberately NOT engine cadences, so the budget-demotion default
  never sees them and the checker's cadence-scoped error tier (D012) does not
  harden them.
- **`build_spans`**: emits the segment plans as the model's own frozen
  dataclasses (a `RitornelloPlan` carried alongside `PlanSpans.figurations`
  spans that mirror the segment grid, so `validate_figuration_invariants`'
  coverage contract — figuration ∪ cadence bars own every bar exactly once —
  holds), and **builds the HarmonicGrid DIRECTLY** (confirmed supported:
  downstream reads the grid only through pure queries; provenance is never
  inspected). Slots are free-form time spans: half-bar slots for the
  falling-fifths chain (each applied-dominant 7th as explicit `chord_pcs`,
  `raised_natural_pcs` via `theory.grid_harmony.raised_from_chord`), 4–5
  slots in cadence-walk bars, bar-long dim7 plateaus (function label `D`).
  The model's own grid validator re-asserts the planner's contract
  (contiguity, coverage `[0, total)`, `function ∈ {T,PD,D}`,
  `len(chord_pcs) ≥ 3`). Warrant audit: every chromatic in the grammar is
  sharp-side (D♯/G♯-class leading tones, the ascending G→G♯ lift, E♯/B♯ in
  the dim7 region) — `grid_harmony_warrant.pitch_is_licit` licenses all of them from
  `raised_natural_pcs`; the flat-7 pivot chord is declared in its DESTINATION
  key (A7 in local_key D = fully diatonic), so no flat-side warrant is ever
  needed; descending chromatic passing tones ride the figural pass
  (≤ crotchet, semitone-resolved).
- **`render_body`**: iterates segments → limb/episode renderers → texture
  states → `Note` lists; pure, no RNG (A005); R016 respected (all notes
  truncated at segment ends; the elision anacrusis lives inside the closing
  segment). Renderers query `slot_at`/`chord_degrees_in_frame` **at each
  note's own onset** — never once per bar — because the grid is sub-bar
  (this is also why the existing figuration/gait renderers, which sample the
  barline slot only, are not reused for chain spans). The da-capo replay of A runs
  WHOLE to the program's end; the pinned grand close is APPENDED past it by the shared
  close engine (`close.close_append`, unified_close.md Stage 3), so R5's Epilog is never
  truncated and no note-tail is clipped. The former `_truncation_seam` /
  `replay.truncated_at` / `grid_builder._truncated` machinery (finding #0148) is deleted —
  it existed only to carve the close out of the replay, which the append no longer does.
- **`body_bars`** (the model's length method): band-check + seed-draw as §2 -- the PROGRAM total (the body); the close appends its own bars past it (close_append).
- **Registry/tests**: `MODELS` + `VALID_COMPOSITION_MODELS` gain `ritornello`;
  `_FORM_DEFAULT_MIN_BARS`/`_FORM_DEFAULT_BARS_RANGE` gain its geometry;
  `composition_model_test` interface check covers it automatically;
  `vector_resolver_test` gains the concerto/bwv1054 triples + illegal-cell
  fixtures.

Module layout (M008: every new module ≤80 SLOC, functions ≤30). Re-homed onto
the shared grammar engine (analysis_harness.md move E): a thin strategy
`RitornelloModel` registered in `composition_model.MODELS` but living in the
genre package. **Shared engine — `src/grammar/`:** `plan_types.py` (frozen
records + the generic `ProgramFit`/`Segment`), `program_types.py` /
`program_loader.py` / `program_validate.py` (the
`data/grammars/ritornello/program.yaml` table: parse + the load-time closure
that replaced the SEGMENT_KINDS set — every kind must have a skeleton recipe AND
a bar program), `program_fit.py` (fit walk; totals derive from composed
skeletons), `segments.py` (entry expansion → frozen Segments), `key_resolver.py`
(key-symbol resolver registry), `skeleton_lang.py` (`skeletons.yaml`
fragments/recipes), `tables.py` (`cells.yaml` vocabulary loader), `emit.py`
(emission primitives), `registry.py` (the engine-owned figure registry, A001 dict
dispatch), `bar_interpreter.py` (`bar_programs.yaml` script walker),
`render_dispatch.py` (entry), `replay.py` (the da-capo replay). **Genre half —
`src/grammar/figures/ritornello/`:** `model.py` (the strategy + the da-capo
A-B-A′ orchestration), `plan.py` (`RitornelloPlan`), `plan_builder.py`,
`grid_builder.py`, `figure_registry.py` (REGISTERS the genre figures into the
engine registry), and the figures (`figures_tutti.py`, `figures_solo.py`,
`figures_episode.py`, `figures_chain.py`, `figures_walkup.py`, `figures_b.py`,
`render_epilog.py`, `render_far.py`).

## 7. Plagiarism gate (mechanical, falsifiable)

`tools/plagiarism_scan.py` + `src/checker/interval_ngram.py`: encode each voice
as (interval, duration-ratio) pairs; any 8-interval window (9 notes) exactly
matching any witness voice in `samples_full/bach/` (1256, 1697 + the five
siblings) = FAIL; plain-scale (all ±1/±2 steps, monotone) and full-triad-
arpeggio windows whitelisted; generated head pair vs the 1054/1042 head:
≥6-interval identity = FAIL. Wired as a pre-audition gate next to the
repetition gate; errors (not warnings). Unit tests use committed micro-fixtures
(a planted quote must FAIL, a fresh cell must PASS — E007); the full scan
requires the witness extracts and **throws** if they are absent (L021), it
never silently skips.

## 8. Fixed grammar vs seed-varied (the D016 knobs)

**Fixed** (violating breaks the genre): limb contracts and legal order; Z
terminal-only; beat-3 landings + universal elision; motor entry by falling
third keeping the common tone; M×3; Epilog ≈3 bars with Y before Z; key-stamp
certificate (head or tonic-pedal-motor plateau); gearbox freeze→walk→sprint
with pre-cadential freeze; standings budget (§2); exactly one EVADED arrival;
B owns the minors + register ceiling; far point = iii in the 0.58–0.66 band;
da-capo frame + third-relation splice; **the grand final close is pinned
(`cadenza_grande`, 3 bars) — the concerto tutti closes at full tilt, not on a
seed-drawn light turn (#0148)**; texture-state freeze inside blocks + ≥3-flip
seam rule; 16th currency, 32nds only at cadence eruptions/cadenza; summit
rationing.

**Seed-varied**: home key (CLI); idiom draw; all cell instance contours within
class schemes; chain legs/lengths in range; rung step (−2nd/−5th); B5 loop
extent (2 vs 3 rungs); episode lengths in range; echo counts; E2 plateau
length; cascade insertion point in R5's Epilog; total bars in band.

## 9. Tests (E003/E004 acceptance)

- **Positive technical**: seed-42 compose runs fault-clean at error tier;
  A′ segment plans structurally equal A's (same dataclasses) with recomposed
  final bar; every pinned arrival lands beat 3; LH 100% monophonic, RH
  monophonic; ranges in compass; R016 clean.
- **Negative technical**: minor home key throws; total-bars outside band
  throws; (concerto, figuration) and (minuet, ritornello) legality fixtures
  throw; unknown idiom throws.
- **Positive musical**: head fingerprint (3 unison quarter strikes, triad
  unfold, beat-4 gap + 2-16th anacrusis) present at bar 1 and at every
  head-return station key; harmonic-rhythm gearbox accelerates ≥3× into pillar
  bars; 16th continuity across every seam.
- **Negative musical** (fixtures the validators must reject): a Z-cell placed
  mid-segment; a drone bar-sequence with no gearbox; a planted 9-note witness
  quote (plagiarism gate); a hammer group with repeated same-register LH pitch.

## 10. Risks (E006), scaled to blast radius

1. **Grid expressiveness** — half-bar applied-dominant warrants are the one
   integration unknown; mitigation: confirmed against harmonic_planner/checker
   before code freeze; worst case the grid builder declares per-bar functions
   with the chain aligned to bar boundaries (chain legs = 1 bar, still
   grammar-legal) — a bounded musical compromise, not a blocker.
2. **Length** — a ~170-bar movement is 4–5× existing genres; checker/render
   cost is linear and the witness file (8393 notes) bounds it; acceptable.
3. **Ear risk** — Y's 2-voice sigh evocation and the B-section tension are
   flagged untested; the audition (3 seeds, standing chain) is the gate; if
   flat, the fallback design is MORE dissonance clock in DIALOGUE states, not
   texture fattening (voice_count is charter-fixed). **Partly retired
   (finding #0145):** the B-section tension is no longer struck-only — the B2
   axis engine and the Epilog P/K cells carry real prepared suspensions (held
   chord tone → dissonance → down-step resolution) at every half-bar harmony
   change, the "MORE dissonance clock" the fallback foresaw, realised as genuine
   held suspensions rather than added re-attacks. The ear still judges quantity.
4. **Repetition gate** — M motors and pedal states are <3-bar loops or
   climb per bar; the da capo is separated, not consecutive; expected clean.
   If the gate warns on the A′ replay, that is a gate-calibration finding, not
   a design change (the replay is the genre's identity).
