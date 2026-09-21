# The two-voice peer rhythm is DRAWN, not authored

**Status: BUILT @`2e9db53c` (2026-08-15), §4 phases A and B; the mined artefact is
`data/mined/_corpus/peer_rhythm.yaml`, not `data/grammars/<schedule>/` (§3). (Corrected 2026-09-15; this
line read "DESIGN, measured, ready to implement. Not started.")** Operator ruling 2026-08-14:
*"hard coded things like `_PEER_FLOOR_STEP` are forbidden — they must be drawn."* The moving-peer
rhythm (`src/realizer/spun_peer.py`) was built from authored constants; this replaces them with a
corpus-mined grammar drawn per piece and per bar. Applies to **every spun genre** (the peer is the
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

## 4 · Build order and gates

| phase | change | gate |
|---|---|---|
| **A** | mine → artifact + loader | reproduces §2 numbers; loader rejection fixtures green |
| **B** | planner draw + spec field; `spun_peer` reads it, constants deleted | realised density/shape match §2 within tolerance; **no** new `parallel_perfect` over a spun sweep; per-metre coverage |
| **C** | audition across spun genres (prelude, invention, others) | Bob→Chaz + **operator ear** — the shared-authority blast radius means the gate is an audition, not a metric (#0278) |

**Do not** land B without C: it is an ear-gated texture change on every spun genre.

## 5 · Ruled / rejected

- **Keeping any `_PEER_*` constant "for now" — rejected** (operator, 2026-08-14). They are drawn or
  deleted; a tuned magic number is the same defect at a luckier value.
- **A per-bar shape *cycle* (even mined-length) — rejected.** The density is an overdispersed
  per-piece rate (§2.2); a fixed clock cannot express it. It is a draw.
- **Authoring per-metre weights — rejected.** Each metre's profile is mined from its own bars or the
  metre is not composed.
