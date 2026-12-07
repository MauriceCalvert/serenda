# The two-voice peer rhythm is DRAWN, not authored

**Status: BUILT @`2e9db53c` (2026-08-15), §4 phases A and B; the mined artefact is
`data/mined/_corpus/peer_rhythm.yaml`, not `data/grammars/<schedule>/` (§3). (Corrected 2026-09-15; this
line read "DESIGN, measured, ready to implement. Not started.") Since 2026-09-23 a dialogue piece
never runs its figure in 8ths in 3/8 (operator ruling), and the peer profile is also measured per
figure currency. Since stage M1w the peer's rates are DRAWN per figure currency: ruling 2's condition, a
held-note check, is met (§6).**
Operator ruling 2026-08-14:
*"hard coded things like `_PEER_FLOOR_STEP` are forbidden — they must be drawn."* The moving-peer
rhythm (`src/realizer/spun_peer.py`) was built from authored constants; this replaces them with a
corpus-mined grammar drawn per piece and per bar. Applies to **every spun genre** (today only the prelude's
two Forms carry a spun_dialogue span -- census 2026-09-23, §6; the peer is the
shared second voice of `spun_dialogue`). Precondition met: **#0278** removed the illegal
`_first_parallel_free` fallback, so the busy/equal class is now realisable.

## 1 · The authored constants this deletes

All in `spun_peer.py`, each a musical decision taken from a fixed number (D018, and the operator
ruling above):

- `_PEER_CURRENCY_RATIO = 1` — asserts the peer runs at the figure's own density.
- `_PEER_FLOOR_STEP = 1/8` — asserts the peer never attacks faster than an 8th.
- `_PEER_SHAPE_CYCLE` (four hand-authored shapes) + `_PEER_RHYTHM_CYCLE_BARS = 7` — a fixed clock.
- `_note_value_at_or_above`, `_peer_step` — the machinery that applied the above.

The one that STAYS is `_DENSITY_FLOOR_NPB = 16` (in `device_schedule_cells`), because it carries a
measurement (Bach dashboard p10). The test is: a number with a corpus measurement behind it is
grammar; a number chosen because it sounded right is a template and is forbidden.
*(Corrected 2026-12-07: `_DENSITY_FLOOR_NPB` was deleted 2026-08-19 with the generator figure cell,
`d5fceccf1`; the prelude's cell comes from the mined vocabulary, `analysis.device.extract_cell_vocab`.)*

## 2 · The measured grammar (canonical.db, 262 two-voice movements, 14,325 bars)

> **The census moved to 251 movements / 13,590 bars on 2026-09-21 (#0523).** The mine now refuses
> solo-string sources — the peer is the second voice of a CLAVIER dialogue, and an unaccompanied
> violin or cello is one line whose double stops the encoding spreads across two actuators, which
> `actuators == 2` alone reads as a dialogue it never was. Eleven BWV 1002 / 1003 / 1004 / 1007
> movements left, **none entered, and not one surviving movement's own row moved**; only the four
> metres those eleven sat in (4/4, 3/4, 6/8, 12/8) changed a bar count. The POOLED numbers below
> therefore shift by the eleven's own weight and no more, and the shape of every claim survives:
> per-piece density median 0.60 unchanged with the spread 0.35–0.83 now 0.33–0.80 (§2.1), and the
> 4/4 profile over 2,916 bars now reading 0.89 downbeat / 0.72 / 0.77 / 0.73 against 0.87 / 0.71 /
> 0.75 / 0.71 (§2.3). The numbers in place below are the ones the design was built on and are left
> as the dated measurement; `data/mined/_corpus/_readme.md` and the artefact carry the live ones.

**2.1 — peer/figure onset-density ratio is a PER-PIECE DRAW, not 1.** Pooled per-bar median 0.57,
mean 0.60; **per-piece median 0.60, spread 0.35–0.83**. Buckets: ~½ 32%, 0.6–1 30%, <½ 22%,
=1 (equal count) 15%. So the peer runs at ~60% of the figure's density, drawn per piece from the
measured population — never the authored 1.0.

**2.2 — the peer reaches full figure density (no 8th floor).** 15% of bars are equal-count
(ratio 1) and p90 ratio = 1.0; equal-count bars per movement median 0.108, p90 0.359 (an
overdispersed per-piece rate, matching #0278's §5.24 0.094/0.32 — a *draw*, not a constant). A hard
8th floor forbids exactly this class, which #0278 just unblocked.

**2.3 — the onset SHAPE is a METRICAL WEIGHT profile, not four shapes** (3320 4/4 bars). Peer attack
rate by 16th slot:

| position | rate |
|---|---|
| beat 1 (downbeat) | 0.86 |
| beats 2/3/4 | 0.71 / 0.78 / 0.72 |
| 8th off-beats ("and"s, slots 2/6/10/14) | ~0.47 |
| 16th off-beats | ~0.19 |

Per-metre (4/4 here; 3/4, 3/8, 6/8, 12/8, … each mined from their own bars). When the peer attacks
it coincides with a figure onset 0.61–0.91 of the time (highest on beats): it **reinforces the
figure's pulse**, dense on strong beats, sparse between — the interlock (~0.23 of peer onsets fall
in figure gaps) is the residue, not a hocket.

## 3 · The model (all drawn)

- **`data/grammars/<schedule>/peer_rhythm.yaml`** (mined, provenance-stamped, per-metre weight
  profiles + the per-piece density population). New analysis phase
  `analysis.device.extract_peer_rhythm`, house pattern of `extract_cell_vocab` (pure core + thin DB
  reader + counted exclusions).
- **Loader** `peer_rhythm_table.py`, validated like `quality_table` (every field checked, throws on
  anything untrusted).
- **Planner draw (A005):** draw the piece's density from the population on its own salt, then —
  PER BAR — throw an independent weighted coin per 16th slot, attacking it with probability
  `rate × tilt` where `tilt = density / population-median`; carry the per-bar patterns on the spec
  (the repurposed dead `figure_variant` → `peer_grammar` field, `common.peer_grammar.PeerBarGrammar`;
  the executor reads plain data, never importing the planner — A009). The `relief_schedule` pattern
  (draw in planner, realise by reading).

  **Corrected 2026-08-14 (operator ear).** The first cut scaled the count to `density × figure_onsets`
  and placed it on the highest-weight slots deterministically. That was wrong twice: deterministic
  top-k gives the SAME peer rhythm every bar a uniform figure tiles (killing the §2.2 variance — "one
  rhythm repeated ad nauseam"), and scaling to the figure made the peer ~0.60 of a running figure that
  is DENSER than the corpus's ~10-onset average bar, so it doubled the figure instead of contrasting
  it. Drawing by the ABSOLUTE per-slot rates (§2.3), stochastically per bar, fixes both: every bar
  differs, and the peer runs at Bach's own sparse rate (~6 onsets in 4/4) so it reads as a
  counter-voice. Figure-coincidence is emergent (the high-weight slots are the strong beats the figure
  also hits) rather than an explicit bias.
- **`spun_peer`:** consume the per-bar pattern; **delete** every constant in §1. `peer_onsets_in_bar`
  adds the figure-dependent bounds the planner draw is blind to — the mandatory strong-beat figure
  onsets (R015) and the never-out-move cap — then reads the drawn slots. It also respects the
  actuator's compass (born-in-compass, `_playable`), since #0278 widened its candidate band.
  *(Since M1, 2026-10-01: the candidates and their compass/side filter are `realizer.spun_peer_rank`'s.)*

## 4 · Build order and gates

| phase | change | gate |
|---|---|---|
| **A** | mine → artifact + loader | reproduces §2 numbers; loader rejection fixtures green |
| **B** | planner draw + spec field; `spun_peer` reads it, constants deleted | realised density/shape match §2 within tolerance; **no** new `parallel_perfect` over a spun sweep; per-metre coverage |
| **C** | audition across spun genres (prelude, invention, others; since the invention moved to the imitative Form, the prelude's two Forms only -- §6) | Bob→Chaz + **operator ear** — the shared-authority blast radius means the gate is an audition, not a metric (#0278) |

**Do not** land B without C: it is an ear-gated texture change on every spun genre.

## 5 · Ruled / rejected

- **Keeping any `_PEER_*` constant "for now" — rejected** (operator, 2026-08-14). They are drawn or
  deleted; a tuned magic number is the same defect at a luckier value.
- **A per-bar shape *cycle* (even mined-length) — rejected.** The density is an overdispersed
  per-piece rate (§2.2); a fixed clock cannot express it. It is a draw.
- **Authoring per-metre weights — rejected.** Each metre's profile is mined from its own bars or the
  metre is not composed.

## 6 · The figure's currency: a refusal, and a measured split (2026-09-23; drawn from since M1w)

**The fault, by ear.** Operator, P4 hearing of prelude seed 15 (Bb, 3/8, a figure running in 8ths
throughout): *"weird, lots of parallel rhythm"*. The peer struck exactly the figure's onsets in 15 of
29 bars. Bob, blind, said the same ("lockstep").

**The root.** §2.3's profile is keyed by metre alone and pooled over every two-voice bar, the largest
share of which (49%; 69% in 3/8) run their figure in 16ths -- so in 3/8 it is close to Bach's peer
against a 16th figure: every slot within 0.05 except the 8th after the downbeat (0.63 pooled, 0.72
against 16ths). Against a figure running in 8ths its high-rate slots are
exactly the figure's onsets, and `spun_peer.peer_onsets_in_bar` keeps the drawn slots
highest-rate-first up to the figure's onset count, so a 3-onset 8th figure in 3/8 gets a peer on 0, 2
and 4 whenever the coins land there.

**The measurement** (canonical.db, the §2 population; each bar classed by its figure's currency --
the figure actuator's modal gap between consecutive onsets in the bar, binned by
`common.figure_currency.modal_currency`, the rule the planner classes a drawn cell by; the profiling
floor of 100 bars, `analysis.device.peer_currency_profile.MIN_PROFILE_BARS`, applies to every
(currency, metre)). WHERE the peer attacks depends on what the figure runs in; HOW MANY times barely
does (peer:figure ratio 0.53-0.64 for 16th and 8th figures alike). Against an 8th figure the peer
keeps the downbeat and the beats, strikes the 8ths between less often than the pooled profile says,
and the 16ths almost never -- except in 3/2, and in 3/8, which shows no drop:

| metre | 8th-figure bars | slot 2 (the 8th after the downbeat) 8th / pooled | 16th slots, 8th figure |
|---|---|---|---|
| 3/4 | 1314 | 0.21 / 0.46 | 0.03-0.08 |
| 4/4 | 904 | 0.25 / 0.44 | 0.00-0.02 |
| 2/2 | 493 | 0.18 / 0.23 | 0.01-0.03 |
| 2/4 | 309 | 0.34 / 0.44 | 0.00-0.05 |
| 12/8 | 287 | 0.37 / 0.46 | 0.00-0.08 |
| 3/2 | 259 | 0.14 / 0.11 | 0.00-0.02 |
| 9/8 | 162 | 0.31 / 0.45 | 0.00-0.01 |
| 6/8 | 153 | 0.16 / 0.36 | 0.00-0.05 |
| 3/8 | **100** | 0.61 / 0.63 | 0.30-0.31 |

The artefact carries these as `currency_profiles` beside `metre_profiles`, which the re-mine left
byte-identical (`data/mined/_corpus/_readme.md`). The mine's split lives in
`analysis.device.peer_currency_profile`; the currency rule, once, in `common.figure_currency`.

**Ruling 1 (operator, 2026-09-23): 8ths in 3/8 are REFUSED** -- re-ruled the same day on a corrected
count. First reported at 96 bars (under the floor, refused like 8/4); under the engine's own currency
rule, which the mine must share, four tied bars flip class and the count is exactly 100. Refused
anyway, by ruling: 74 of the 100 bars are BWV 848/1, 777 and 830/3, averaging 848's peer on the 8ths
against a busier voice with 777/830's hocket on the off-beat 16ths; only 49 run straight 8ths as
prelude 15 does; and even that profile, drawn against prelude 15's figure, keeps the high-rate 8th
slots -- simulated on its own density and shape draw, lockstep 55% of bars -> 52%, where Bach's peer
is in lockstep in 13 of those 100 bars.

The refusal is DATA, `data/grammars/peer_rhythm_refusals.yaml` (reason in full), loaded with the table
(`planner.peer_rhythm_refusals`); an entry must name a metre the artefact profiles, else it refuses
nothing and the load throws. `planner.peer_rhythm_source.serves_figure` asks it, and a dialogue
piece's cell draw never admits a refused currency: `composition_model.device_schedule_seat.
seat_spun_cell`'s `seats` (so the currency, shape, head and companion draws see one admissible set),
`_rederive_cell` (a dialogue liquidation whose augmentation would run 8ths in 3/8 plays the head, as a
transform the head cannot carry does), and the arch's `draw_cell` (the gate as its `seats`, after the
shuffle, so every admitted cell draws as before). `stamp_peer_grammar` throws, naming the ruling, on a
dialogue span that slipped past the gate.

**Ruling 2 (operator, 2026-09-23), the SPLIT: the peer's rates stay the METRE's; the per-currency
profiles are measured and not drawn from.** A draw keyed by (metre, figure currency) was built and
composed. It made the peer against an 8th figure sparser, as Bach's is -- and exposed a pre-existing
blind spot: `spun_peer` picks a peer note's pitch against the figure note at the peer's own onset,
never against the figure onsets it sounds THROUGH. A sparser peer holds longer, so prelude 24 (4/4,
8ths) gained eight clashes the metre-keyed draw did not make (parallel 7ths and 9ths at bars 15 and
17; fourths and a tritone at 5, 7, 8, 18), though its dissonant attack points fell 56 -> 46 overall;
it did not reach the lockstep runs Bob named in bars 5, 9, 12, 16 and 17, all present before. Blind
Bob refused the piece; Chaz traced the new clashes to the held note. So the keying waits on a
held-note consonance check in `spun_peer._ranked_peer_positions` (score a candidate by its worst
interval against every figure onset in [onset, end)) -- which moves every dialogue piece, 16th pieces
included, and so is its own ear-gated change. **Not built.** The invariant of both rulings: every
piece whose figure is not refused comes out note-identical.

**Ruling 2's condition met; the keying BUILT by stage M1w** (`output/nvoice_parts/m1w/design_c.md` S4.1).
M1w solves the peer's line once per span (`figure_memory.md` S4.2 "M1w") and checks every held note: a
skeleton note is a chord tone (`sits`), no note is a semitone off a figure note under its sustain (`rub`),
and L keeps c2 (consonance over the held note) relative to G. The check is harmonic, not the literal
"worst interval against every figure onset": that reading would price a chord tone held under the
figure's own passing notes, which Bach writes. So each dialogue span's slot thresholds are its cell
currency's profile (`PeerRhythmTable.currency_profile`, a missing pair a throw), drawn on today's coin
stream (one coin per (bar, slot), in today's order, the density and shape draws unchanged): only the
thresholds move (`planner.peer_rhythm_source.stamp_peer_grammar`). The invariant above no longer holds:
every dialogue piece moves its rhythm, as ruling 2 foresaw, and it is gated with M1w.

**Ruling 3 (operator, 2026-09-23): a one-bar relief BREATH is exempt.** A breath bar
(`planner.relief_schedule`) augments the 16th head into 8ths for one bar, which in a 3/8 dialogue piece
is the refused currency for that bar, and the peer can strike with it there. The fault the ear named
was SUSTAINED lockstep, and the operator approved prelude 4 with its two breaths (bars 5 and 11) in
it; so the refusal governs the figure a span is SEATED with -- its cell and its augmented liquidation
-- and not a breath. Prelude 18 breathes five times in 3/8; prelude 1 and 15 never; the arch has no
breath.

**Blast radius, measured** (the same seeds composed before and after in one checkout, `.note` diff):

| piece | before -> after |
|---|---|
| prelude 1, 3, 6, 8, 22, 23, 24; prelude_arch 1000, 1001 | **note-identical** |
| prelude 15 (3/8) | redrawn as a 16th figure; lockstep bars 15/29 -> 0/29. Bob, blind: the 16ths now "genuinely pass between" the voices in bars 3-15; he refuses the piece on the prelude engine's standing faults (one-bar cell restated at pitch, no interior cadence), not on its rhythm |
| prelude_arch 1014 (3/8) | redrawn as a 16th figure; lockstep bars 25/36 -> 4/36 |
| prelude_arch 1015 (3/8) | redrawn as a 16th figure; lockstep bars 20/41 -> 3/41 |
| prelude 4 (3/8) | bars 17-19 only: the augmented liquidation now plays the 16th head |

Census of what can move (262 plans, 2026-09-23): only the prelude's two Forms carry a `spun_dialogue`
span -- the invention, duetto and sinfonia plan with no FigurationSpec at all, and the toccata carries
none. Of prelude 1-24 and prelude_arch 1000-1024, four plans run an 8th dialogue figure in 3/8
(prelude 4's close, 15; prelude_arch 1014, 1015).

**What Bob found that this change does not own**, traced by Chaz and carried to the prelude work:
`spun_parallel` strikes one repeated pitch per bar when the cell returns to its head on every 8th
(prelude 15 bars 20-24, a drum bass); weak-onset peer notes rank consonance ninth of ten keys
(`spun_peer.py`, the dissonances at prelude 15 bars 6, 9, 14, 15); the grid's cycling roots restate
the one-bar cell at pitch; `continuous_flow` plans no interior cadence.

## 7 · A rhythmic unit per span (his Q2 ruling, 2026-10-02; replaces 2026-08-14's every-bar draw)

**The fault.** Bob, blind, on M1w's cured pieces: "the left-hand support changes rhythm almost every bar with no
motif behind it". Measured (`output/nvoice_parts/m1w/q2/q2_measured.md`): Bach's slower voice restates its previous
bar's rhythm in .431 of bars (the 15 keyboard preludes, 692 bars), ours in .227 -- the every-bar independent draw of
S3. His ruling: **"yes, a rhythmic unit per span"**, replacing the 2026-08-14 per-slot draw, a stage of its own.

**The measurement.** The restatement rate is a per-PIECE population, as the density is (S2.1): over the same
two-actuator clavier population, one rate per movement -- the share of its consecutive two-voice bars whose peer
attacks the same 16th slots -- median .256, deciles .06-.63 (248 movements; `data/mined/_corpus/peer_restate.yaml`,
mined by `analysis.device.extract_peer_restate` from `tools/research/mine_peer_rhythm.py`). The figuration-prelude slice
alone reads higher (prel2fig median .382) but holds 14 rates, under `HULL_MIN_POPULATION`; drawing from it is his
call, not built.

**The draw** (`planner.peer_rhythm_source`): off its own salt (`SEED_AXIS_PEER_UNIT_SALT`) the piece draws ONE
movement's rate from the population, then one restate coin per bar; each LATER bar of a dialogue span whose coin
falls under the rate restates the span's FIRST bar's draw (its pre-lift slot set). The drawn rate is a
previous-bar repeat share used as a restate-to-the-unit chance -- a different quantity; on our 1-4-bar spans the
surface previous-bar repeat lands near it (`output/nvoice_parts/q2/design.md` S10: .227 -> .290 measured). The density, shape and slot coins are unchanged;
the lift (prelude_break_plan.md A4) is applied last. A one-bar span -- the figure trading hands every bar -- has no
later bar and keeps its own draw: carrying a unit across hand-overs is beyond "per span" and needs his ruling.
What the ear hears is the SURFACE: a chord split (a window's start is always struck), a breath's approach grid and a
relief bar's figure grid still change a restated bar's onsets, and fill 2 re-solves every pitch.
