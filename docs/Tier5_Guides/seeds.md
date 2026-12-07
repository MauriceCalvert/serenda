# Seeds — what the seed governs, when, and the musical effect

A **seed** is one integer per piece. It is the *only* dial that makes two pieces of the
same brief differ, and it does so by choosing values the brief left open — never by
changing anything the brief fixed. Same seed + same brief ⇒ **byte-identical `.note`**.

`--seed N` on `tools/compose.py`; repeatable (`--seed 1 --seed 2 …`) to compose **one
piece per seed** in a batch. With no `--seed`, the brief's own `seed:` is used, defaulting
to **42** ([`compose.py`](../../tools/compose.py), [`brief_resolver_journey.py`](../../src/brief/brief_resolver_journey.py)).

---

## The determinism model — where a seed may and may not reach

There are three sources of variation in the pipeline. **Only the first is seed-governed.**

| Regime | Governed by | Law | Reaches |
|---|---|---|---|
| **Planner RNG** | `random.Random(seed + salt)` | A005 (RNG in the planner) | the engraved `.note` |
| **Executor stable-hash** | a hash of the drawing site's own *coordinates* — **not** the seed | A005 (determinism in the executor) | the engraved `.note` |
| **Humanisation** | reserved render-time RNG (S001) — **not yet built; deterministic today** | S001 exception (ruling 2026-06-22) | the rendered `.mid` only, **never** the `.note` |

- **Planner RNG** is the seed. Every seed-varying choice is drawn in the planner from an
  injected `RngSource` and the *resolved value* — never the generator — is passed across the
  engraving boundary ([`rng.py`](../../src/rng.py)). The realisation layer takes no RNG; a
  signature guard falsifies that ([`rng_port_test.py`](../../tests/rng_port_test.py)).
- **Stable-hash** (`hashdraw.unit_interval` / `weighted_choice`,
  [`hashdraw.py`](../../src/common/hashdraw.py)) is a deterministic md5 of a token built from
  the *position* being drawn at — bar, slot, interval. It varies **with the note stream, not
  with the seed**. It exists so the executor can vary a figure across positions without an RNG
  (figure-select geometry, counterpoint diminution). Reseeding a piece does **not** move these.
- **Humanisation** is the one *sanctioned* render-time RNG (S001), but the touch/drift models
  that would use it are **not built** — the current pass is deterministic per-note shaping
  ([`humanisation.md`](humanisation.md), [`humanisation/engine.py`](../../src/humanisation/engine.py)).
  So the seed does **not** vary the `.mid` performance today; when the RNG lands it will shape
  the `.mid` only, leaving the `.note` byte-stable.

### The seed's two channels: RNG *and* direct arithmetic

Within that first regime, the seed reaches the music through **two** kinds of channel, and
only one is an RNG. Almost every seed-varying choice is a `random.Random(seed + salt)` draw —
but not all. One compose-time musical decision depends on the seed by **plain arithmetic**:

- **The DCP subject draw** — a deterministic walk over the *committed* subject pool that
  starts at a seed-derived index ([`subject_source_dcp_select.py`](../../src/subject_source_dcp_select.py),
  `pool[(start + k) % len(pool)]`, tagged `# lawcheck: L028`), not a `Random()` stream. The start
  is `brief.seed` for a two-line frame and `brief.seed * stride % n` (a golden-ratio stride) on the
  weave's three-line frame ([`subject_source_walk.py`](../../src/subject_source_walk.py)
  `walk_start`); where the brief carries the work's opening cell, the pool is first ranked by it
  and walked from its head instead ([`subject_head_rank.py`](../../src/subject_head_rank.py)
  `ranked_walk`). The pool is narrowed by mode, then intricacy, then — when the
  brief binds a real per-voice consort (a monophonic-instrument list; a keyboard consort is a
  no-op) — **consort admissibility** (`consort_admits`, #0345): rows whose internal leap or span
  the consort cannot play are dropped before the index, so the seed never lands on an unplayable
  subject. On a two-line imitative frame with two single-line players the seed's row is then
  SUBSTITUTED -- the walk moves forward, as it does past a non-answer-clean row -- when its subject,
  answer or countersubject has no octave seat on a player's compass in the home key or its dominant
  (`subject_source_exposition_seats`: a span is octave-invariant, a seat is not). A substitution, not a
  filter, so every draw whose row seats keeps its subject. It is a lookup over an already-fixed table — one row per
  (frame, mode, intricacy, consort, seed), deterministic, no retry loop — so an RNG would be pointless
  indirection over a static list and would invite a draw-and-retry. A seed-indexed walk gives
  exactly one row per seed, cleanly.
- **The suite / assembly per-movement offset** — each movement is composed at
  `seed + index * salt` ([`suite_composer.py`](../../src/assembly/suite_composer.py)), a
  third, in-between case: the seed→movement mapping is arithmetic, but each movement then
  composes through the normal RNG streams underneath.

Both channels are deterministic; only the first is an "RNG". So the honest statement is *not*
"every seed-dependent choice is an RNG draw" — the subject choice is the exception, seeded by
arithmetic rather than a generator. The remaining two determinism mechanisms — the **hashdraw**
(keyed on note coordinates) and **humanisation** — are not seed channels at all; reseeding
never moves them.

---

## Streams and salts — why the seed splits

Every planner draw runs on its own stream: `random.Random(seed + SALT)`, a distinct integer
salt per decision ([`axis_streams.py`](../../src/axis_draw/axis_streams.py)). This is not
decoration — it is what keeps the choices independent **within one piece**:

- **Within a piece** two decisions sharing a salt draw from the *identical* sequence, so they
  move together — and that is audible. One salt per axis prevents it
  ([`constants_form.py`](../../src/common/constants_form.py)).
- **Adding a new axis** must not re-roll the ones already there. A shared stream would mean
  every seed composes differently the day a new draw is wired; separate salts keep old draws
  byte-identical ([`constants_planner_axes.py`](../../src/common/constants_planner_axes.py)).
- **Across pieces** salts alias harmlessly: a collision needs `seed₁+salt₁ == seed₂+salt₂`, so
  equal salts force equal seeds (the same piece). Every real collision is therefore two
  *different* axes in two *different* pieces reading one sequence in incompatible ways (one
  draws a bar count, the other picks a key) — nothing correlates. Salt magnitude and primality
  are irrelevant to this ([`constants_form.py`](../../src/common/constants_form.py)).

Three **base streams** carry no salt:

- `Random(seed)` — the **home-key** draw ([`brief_resolver_journey.py`](../../src/brief/brief_resolver_journey.py))
- `Random(seed + 1)` — the **archetype** draw ([`brief_resolver_journey.py`](../../src/brief/brief_resolver_journey.py))
- `Random(seed + 90210)` — the **idiom** draw ([`vector_resolver.py`](../../src/brief/vector_resolver.py))

---

## How the salt values are chosen

The only property a salt value **must** have is that it is **distinct** from every other
salt. Almost everything else about the specific numbers — the primes, the magnitudes, the
hex spellings — is convenience or mnemonics, not mathematics.

**The one real requirement — distinctness.** Two decisions sharing a salt draw from the
identical `Random(seed + salt)` sequence, so within one piece they move together, and that is
audible. Every salt must therefore be unique. This is the only invariant, and the only one
guarded: [`axis_draw_test.py`](../../tests/axis_draw_test.py) asserts the axis salts are a
distinct set, that they do not overlap the pre-existing salts, and that they clear a floor —
*"nothing in the tree guaranteed salt distinctness before this: no registry, no enum, no
fixture"* ([`constants_planner_axes.py`](../../src/common/constants_planner_axes.py)).

**What is *not* required.** Magnitude and primality do nothing for the RNG. Cross-piece
aliasing is *equality of sums* (`seed₁ + salt₁ == seed₂ + salt₂`), not a shared factor, so a
big prime is no safer than a small composite. Primality is the right tool for **modulus
resonance** (e.g. `CARRIER_SWAP_COPRIME_BARS`, where a period must not divide the bar count)
and is irrelevant to additive salts ([`constants_form.py`](../../src/common/constants_form.py)).
The axis salts *are* consecutive primes (617, 619 … 653; 601, 607 and 613 were retired 2026-09-15
with the refused rhythm plan), but that is just a cheap way to hand-pick distinct, spread-out values
— not a property being exploited.

**The constraints the numbers do honour:**

1. **Clear of the base streams.** Home key is unsalted (`seed + 0`) and archetype is
   `seed + 1`, so the axis salts sit at a `≥ 601` floor *"so no stream collides with the brief
   resolver's unsalted `Random(seed)` / `Random(seed + 1)` base streams or with the existing
   salts"* ([`constants_planner_axes.py`](../../src/common/constants_planner_axes.py)).
2. **Banded by subsystem, for legibility.** Form draws live at 100–450 (bars 101, jitter 211,
   exordium 313, lead 409, metre 421, episode-harmony 433), cadence/content at
   419 / 523, axes at 617–653, idiom off alone at 90210. The bands are documentation — read a
   salt, know which subsystem drew it — not maths.

**Why some decisions get *two* salts.** A salt does not only decorrelate; it **isolates a
draw's stream position** so adding or changing one draw does not perturb the byte output of the
others:

- **Quality profile (641) vs per-chord quality (643).** The profile is drawn once per piece,
  the qualities many times; one shared stream would let *the number of chords a piece happens
  to contain re-roll the piece's own colour*.
- **Peer density (647) vs peer trajectory (653).** Here the reason is a *measurement* problem:
  drawing the trajectory off the density's salt would consume one value between the density
  draw and the per-bar coins, so every bar's rhythm re-rolls and a with/without comparison
  shows reseeding noise rather than the trajectory. A separate salt keeps the existing draw
  byte-identical ([`constants_planner_axes.py`](../../src/common/constants_planner_axes.py)).
- **Exordium (313) split out of tier2 (307)** *"so the two axes cannot correlate"* — a shared
  salt, harmless only because both draws are frozen off, was separated defensively anyway. The
  tier2 salt and its entry voice-order draw were then deleted at the parts core's K10
  (nvoice_parts.md S10.6 item 124): the imitative exposition's order is the formation's lead
  cycle (`common.imitative_parts.lead_cycle`), never a seed draw.

**The per-occurrence extension.** Where one decision recurs, the salt gains a running index
rather than a new salt: `seed + 433 + i` (per episode), `seed + _DEVELOP_RNG_SALT + start`
(per develop span, keyed on start bar). Same salt, an independent stream per occurrence —
cheaper than minting a salt each.

**The mnemonic hex salts.** The device-schedule and prelude salts are **hexspeak** — the value
spells the decision, so it is self-documenting and obviously distinct: `0xCE11` = *cell*,
`0xC0FACE` = *companion*, `0x6A7E` = *gate*, `0x5C4ED` = *sched*, `0xC0DA11` = *currency*.
Purely for human legibility; any distinct integers would serve.

So: pick distinct values, keep them off the `seed + 0` / `seed + 1` base streams, and give each
decision its own so new work does not disturb old — beyond that the actual digits are free.

---

## Catalogue — every seed-governed decision

Each row is active **only in the stated circumstance**; an explicit brief/flag pin always
beats the draw (A005: an explicit pin is not a draw).

### A. The piece's identity (brief resolution)

| Decision | Stream | Active when | Musical effect |
|---|---|---|---|
| **Home key** | `Random(seed)` | `--home-key` / `home_key:` absent | which key, drawn from the affect's mode-filtered key set |
| **Idiom** | `Random(seed + 90210)` | `--idiom` and genre preset leave it open | the surface manner (broken_chord, chromatic, walking_bass, …) from the (occasion, form) legal set |
| **Composing metre** | `seed + 421` | genre's mined vocabulary attests **several** metres (today: prelude) | a different metre per seed instead of always 4/4; a single-metre genre is a **no-op** ([`brief_resolver_metre.py`](../../src/brief/brief_resolver_metre.py)) |
| **Journey archetype** | `Random(seed + 1)` | `archetype:` absent, model gives a bias | the modulation-plan shape drawn from the model's bias |
| **DCP subject** | seed-indexed walk over the pool | imitative/DCP genres, no `--subject` | which committed subject row is realised; `--intricacy` then consort admissibility (`consort_admits`, #0345) narrow the pool first ([`subject_source_dcp_select.py`](../../src/subject_source_dcp_select.py)) |
| **Exordium** | `seed + 313` | **inert** — behind `SEED_FORM_VARIES_EXORDIUM=False` | would vary the opening gesture, once un-frozen ([`constants_form.py`](../../src/common/constants_form.py)); which part enters first is not a seed draw: the formation's lead cycle orders the exposition (the voice-order draw and its salt 307 were deleted at the parts core's K10) |

### B. Form and length

| Decision | Stream | Active when | Musical effect |
|---|---|---|---|
| **Total bars** | `seed + 101` | bar-planned genres, no `--bars` | the piece's length ([`genre_length.py`](../../src/planner/genre_length.py)) |
| **Key-arrival jitter** | `seed + 211` | multi-key journeys | shifts the bar each later key arrival (and the interior cadence placed there) lands on, by up to ±2 bars ([`formal_planner.py`](../../src/planner/formal_planner.py), [`key_planner_arrival_jitter.py`](../../src/planner/key_planner_arrival_jitter.py)) |
| **Canon cycles** | `seed + 101` | canon model | how many cycles the canon runs ([`canon_model.py`](../../src/composition_model/canon_model.py)) |

### C. Harmony and colour

| Decision | Stream | Active when | Musical effect |
|---|---|---|---|
| **Piece quality profile (Q1a)** | `seed + 641` | genres that draw chord quality | the piece's **overall harmonic colour**, drawn **once** — one prelude full of diminished chords, another with almost none ([`quality_draw.py`](../../src/planner/quality_draw.py)) |
| **Per-chord quality (Q1b)** | `seed + 643` | as above | each chord's quality, the pooled `(degree, mode)` row tilted by the piece profile ([`quality_draw.py`](../../src/planner/quality_draw.py)) |
| **Episode moving-bass walk** | `seed + 433 + gap-index` | episodes | each episode's own half-bar root motion; the gap index makes every episode of one piece an independent sequence ([`constants_form.py`](../../src/common/constants_form.py)) |
| **Cadence family variant** | `seed + 419` | every cadence | the final family — weight, octave/tenth voicing, soprano clausula, Picardy third — and the light interior gesture ([`cadence_select.py`](../../src/cadence/cadence_select.py)) |
| **Root-motion grammar walk** | injected planner RNG | the harmonic-grammar path | each bar's root motion — class drawn from a transition table, then direction — as integer tickets out of 10 000, so the bar-to-bar harmony is the seed's ([`harmonic_grammar_sampler.py`](../../src/planner/harmonic_grammar_sampler.py)) |

### D. Texture and density (planner axes, `planner_authority` §6)

All read `axis_rng(seed=…, salt=…)`.

| Decision | Salt | Musical effect |
|---|---|---|
| **Hull blend** | 631 | the register frame's hull point: the k≥3 movements whose register parameters the piece blends ([`register_frame_draw.py`](../../src/planner/register_frame_draw.py)) |
| **Register centre** | 617 | where the piece sits on the instrument |
| **Close length** | 619 | how many bars the close runs ([`close_length.py`](../../src/close/close_length.py)) |
| **Peer density / trajectory** | 647 / 653 | spun-dialogue peer voice: its density and how that density moves across the piece |
| **Content variant** | 523 | the periodic gait melody — a **different minuet per seed, same key** ([`constants_cadence.py`](../../src/common/constants_cadence.py)) |
| **Woven lead rotation** | 409 | the lead-rotation draw on the woven path |

### E. Device-schedule / prelude figuration

The device-schedule path (preludes and the mined-grammar realizer) draws its spun surface
from `brief.seed +` a **module-private** salt per decision — which mined cell fills each
seat, which figure, the companion voice, whether a gather occurs, the note currency:

- cell / figure / companion / schedule / develop draws
  ([`device_schedule_seat.py`](../../src/composition_model/device_schedule_seat.py),
  [`device_schedule_model.py`](../../src/composition_model/device_schedule_model.py),
  [`device_schedule_geometry.py`](../../src/composition_model/device_schedule_geometry.py))
- **gather** rate — whether a dominant-pedal gather fires ([`device_schedule_gather.py`](../../src/composition_model/device_schedule_gather.py))
- **currency** — eighth-note vs. other prevailing motion ([`device_schedule_currency.piece_currency`](../../src/composition_model/device_schedule_currency.py)); a 3/8 moving-peer dialogue piece never draws the eighth (operator ruling 2026-09-23, peer_rhythm_grammar.md §6)

Effect: the seed chooses the *content* of the figuration — which idiomatic cells are strung
through the piece — while the schedule's *skeleton* (where figures sit, the harmonic plan) is
fixed by the genre.

---

## What the seed does **not** govern

- **Structure the brief/genre fixes** — occasion, form, the cadence plan's grammar, the
  harmonic-function skeleton, the fixed metre of a single-metre genre. These are the piece's
  spec, not a draw.
- **Figure-select geometry and diminution** — hashed from *position*, not the seed
  ([`hashdraw.py`](../../src/common/hashdraw.py)). Reseeding does not move them.
- **Humanisation** — deterministic per-note timing/dynamics today; the seed does not vary the
  `.mid` performance.
- **Anything pinned by a flag** — `--home-key`, `--idiom`, `--form`, `--subject`, `--bars`,
  `--affect`, `--consort` each override the corresponding draw. A pin is the composer's
  decision; the seed only fills what is left blank.

---

## Circumstances that shrink or widen a seed's reach

- **Explicit pins beat draws.** Every draw above has an override; pinning it makes that seed
  slot inert while leaving the rest of the seed's reach intact.
- **Single-metre genres** (every non-prelude genre today) resolve the metre draw to the sole
  metre for every seed — a no-op ([`brief_resolver_metre.py`](../../src/brief/brief_resolver_metre.py)).
- **The frozen tier-2 knob** (`SEED_FORM_VARIES_EXORDIUM`) keeps the exordium draw inert until
  flipped in the lab. (Its sibling, `SEED_FORM_VARIES_VOICE_ORDER`, was deleted at the parts core's
  K10 with its salt: the exposition's order is the formation's lead cycle.)
- **Emergent-length genres** (fortspinnung's self-sizing spun tour) ignore `--bars`; their
  length is not a seed slot at all. Bar-planned genres draw length from `seed + 101` unless
  `--bars` pins it ([`compose.py`](../../tools/compose.py)).

---

## A note on the *other* "seed"

`GestureSeed` ([`gestures_seed_build.py`](../../src/theory/gestures_seed_build.py)) is **not**
this seed. It is a stored vocabulary primitive — one concrete head gesture (a signed interval
tuple + coupled rhythm) the surface engine opens phrases from. "Seed" there means *germ of a
gesture*, not a PRNG seed; it has no connection to the integer above. The name collision is
incidental.

---

## Practical

- **Reproducibility.** A `(brief, seed)` pair reproduces the exact `.note` every run; the
  `.mid` adds deterministic humanisation on top, so it too is reproducible.
- **Auditioning across seeds.** Pass `--seed` repeatedly; `compose.py` composes one piece per
  seed and prints a **dashboard row per seed** (`bars notes errors … harm_q key_corr`) so you
  can see how the seeds differ before you listen. The exit code is a **status** (0 = every
  requested piece produced), never a fault count ([`compose.py`](../../tools/compose.py)).
- **Finding a seed you like.** The seed is the search space — sweep a range, read the
  dashboard, audition the survivors, then pin the winner's seed (and, if you want to fix one
  facet, the matching flag) in the brief.
