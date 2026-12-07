# Spec: fingerprints W1 — the imitative development placed by causes (the walk with fixed points)

**Status:** BUILT, on `master` 2026-09-19 (specified 2026-09-18): session S2 `d757106fb`, S2b
`68437bdce`, extended by `840c9dc65` (§4.7a), `d57a6b338` (§4.7b, #0495) and `e7d30977d` (#0505).
The LAYOUT was rebuilt by the layout settle (2026-09-23, `s/w1-layout`; campaign doc §4 W1,
*Settled design -- the layout settle*, LS1-LS8): see *As built -- the layout settle* below and the
corrections in §1.2, §4.2-§4.5, §6 and §8. It landed with ruling (b), the journey placed by the
slice's measured station shares (campaign doc LS10). Gate NOT met: it is a blind Bob read of the
FORM on one duetto and one sinfonia (charter §5.1 item 2), which replaces §10's "the operator's ear
on whole pieces before merge". Bob's two faults on master (the clock, and the home key held for 43 %
of the piece) are gone from his re-read. What he refuses now is listed with owners in the campaign
doc's LS10. W1's own part is a panel departing with a FULL statement where Bach departs on a head
(fact 4). Session S2 of the
campaign, built together with W2 (`fingerprints_w2_devices.md`) in one worktree: W1 gives every
development entry a CAUSE and every episode a DEVICE; W2 decides which certified combination each caused entry exhibits. The common
contract is `docs/Tier4_Specs/algorithmic_fingerprints_specs.md`.

**Rulings (2026-09-18, approved):** (1) the imitative development takes the device walk with fixed
points, retiring the grid constant and the three generic clocks; each imitative genre names its
grammar slice — `inventions` for the invention, and `inventions` as an EXPLICIT PROXY for the duetto
and the sinfonia until their own mined grammars are promoted (ruling 5); (2) the Device E odd/even
interleave (ear-approved 2026-08-24) is replaced by the device-driven choice.

**Responsibility:** Replace the development grid (`entry_planner_grid.py`), the key-arrival snap
(`entry_planner_alignment.py`), and the index clocks in `entry_planner_treatment`,
`episode_planner_build` and `episode_planner_skeleton` with: a walk over the genre's promoted grammar
tiled at the key journey's arrivals, trade cells inside the ground with corpus-drawn links, a pile at
the far point, the peroration at the tonic return, and per-gap devices that choose skeleton, lead and
carrier by cause. One engine (A002): the walk and the tiler are the prelude's, called as pure pieces.

**CORRECTED AT THE FIRST COMPOSE, 2026-09-19: §4.2's tiler.** `device_schedule_geometry.tile`
allocates PROPORTIONALLY over the whole run and then splits a chunk at every required boundary, so
the ground (mined span 20 against a ~30-bar target) takes two thirds of the development, the
panels compress into the tail, and an arrival near a chunk's end leaves a two-bar block. Every
block must hold a statement and its episode, and the arrivals are fixed at least that far apart,
so an eight-bar arrival gap admits exactly ONE chunk edge — **64 draws of invention C/1000 were
rejected, every one for a block under the minimum.** The prelude's tiler is proportional BECAUSE a
prelude derives its journey from its own walk. `planner.development_tiler` replaces it with this
spec's own brief: each ARRIVAL SEGMENT takes a share of the walked PANELS at their MINED spans and
the GROUND takes the residual. Two consequences recorded with it: a groundless walk is a rejected
DRAW (the grammar does not guarantee one) and an interior cadence owns its own bars (a segment
stops at one and resumes after it). §9 of the campaign doc carries all three. [2026-09-23: that
layout is itself superseded by the layout settle -- every panel at its floor, the walk
front-loaded into the first key area and the residual split equally rebuilt the retired grid.
§4.2's second correction carries what replaced it.]

**CORRECTED BY SESSION S2's SETTLE STEP, 2026-09-19** (`algorithmic_fingerprints.md` §4 W1's
settled §S1–§S4 and §9's S2 table — read them before this file). Six claims below were found false
on S0's own artefacts and are corrected in place: the pile-size population (§4.4), the trade-link
population (§4.3, wrong twice over), the pile's universality (§4.5), the walk's exchange capacity
(§4.2, W2 §4.1), the panel count a prediction names (§9), and the `plan_spine` threading (§4.7).

**As built (2026-09-22)** — where the code on `master` departs from §4's names; the body below is
left as specified.
- §4.2's `walk_development(..., seed, ..., min_exchange_panels, ...)` is
  `development_walk.draw_walk(*, grammar, rng, span_bars, bars_of, max_devices)`: ONE walk. The
  attempt loop is `development_placer._blocks`, on the one `SEED_FORM_WALK_SALT` stream, and it
  accepts a walk on FOUR conditions: a ground block (`has_ground`); at least
  `len(ledger.exchanges())` exchange-capable panels (`exchange_panels`); a tiling whose every block
  holds a statement and a `MIN_EPISODE_BARS` episode; and, since #0505 (`e7d30977d`), a far point
  that seats the pile the ledger owes (`development_walk.pile_seats`). `span_bars` is
  `tileable_bars` and `max_devices` is `affordable_devices` (§4.7b). [2026-09-23: superseded by
  the layout settle, below -- the loop is `development_draw.draw_development`, on three streams,
  under SIX conditions (five at the settle; the sixth, the travelling strettos, joined 2026-09-28, §4.7c);
  `_blocks` and `pile_seats` are deleted.]
- §4.3's `draw_links` takes `rng` (the piece's one link stream, which the cells continue), not `seed`.
  [2026-09-23: and `entry_bars` and `floor`, to render the population at the piece's subject.]
- §4.4's `draw_pile_size` takes a `ceiling` (#0505): the ledger's floor is owed, the drawn surplus
  above it is clamped to what the far-point block can stack.
- §4.5's `plan_development` takes `entry_bars`, `dev_start`, `recap_bar`, `ledger` and
  `cadence_bars` in place of the pair, the cadences, the voice count, the seed and `pile_floor`.

**As built -- the layout settle (2026-09-23, `s/w1-layout`).** The design is the campaign doc's
§4 W1 *Settled design -- the layout settle* (LS1-LS8, facts 1-7 and the build plan); §4.2-§4.5,
§6 and §8 below carry what it corrected, each in place. Where the code departs from the names in
§4 and from the settle's own build plan:
- **Deleted.** `development_walk.tile_development`, `pile_seats`, `blocks_fit` and
  `_rotate_panel_off_far_point`; `development_tiler._devices_per_segment`, `_admits` and
  `_fill`; `development_placer._blocks`. `development_walk` keeps `draw_walk`, `has_ground`,
  `exchange_panels`, `tileable_bars`, `affordable_devices` and `WALK_ATTEMPTS_MAX = 64` (since S4g.2 in `common/constants_form.py`, shared with the key journey's conditioned arrival draw);
  `development_tiler` keeps `segments_of` and `ground_of`.
- **The conditioned draw** is `development_draw.draw_development(*, brief, entry_bars,
  key_journey, dev_start, recap_bar, ledger, waves, cadence_bars) -> DevelopmentDraw` (§4.5's
  correction), with its per-attempt body `_attempt`. A rejected attempt returns the NAME of the
  condition it failed, and those names are the refusal's tally.
- **New modules.** `development_panels` (`PanelCorpus`, `load_panel_corpus`, `draw_panel_bars`),
  `development_spread` (`panel_caps`, `apportion`, `slices`), `development_ground` (`realise`),
  `development_ruler` (`equal_gap_run`, `forced_gaps`, `bach_bound`, `EQUAL_GAP_TOLERANCE`,
  `PILE_BAND`), and the mine `src/analysis/form/panel_layout.py` + `tools/research/mine_panel_layout.py`,
  which writes `data/mined/<slice>/panel_layout.yaml`. Its `span_runs` come from
  `analysis/device/extract_span_bars.span_runs`, the same histograms the grammar's `span_bars`
  medians are taken from (one computation).
- **`lay_out` takes `quotas`, not `caps`.** The draw calls `panel_caps`, then `apportion`, then
  `lay_out`, which cuts the slices itself; so "the key areas cannot seat this walk" and "a key area
  cannot hold its slice" stay two tallies.
- **Cells carry every cause.** `lead_cell` and `trade_cells` take `start_bar` (and `trade_cells`
  `bars`) instead of a `DevelopmentBlock`, because blocks are stamped with their stations after
  the draw; `lead_cell` returns the cells, not a bare link. A PANEL block carries ONE `TradeCell`
  -- its departing statement, the link set to its span -- so the placer builds every cause from
  cells.
- **The ruler's entry list.** The exposition is read as `range(1, dev_start, entry_bars)`, with an
  assert that `dev_start == 1 + brief.thematic_voices * entry_bars`, and the peroration as `recap_bar`.
- **The refusal's "an exchange panel needs" figure** takes the shortest playable span over ALL
  exchange devices -- `D.modulate`'s 2 -- so it names 8 bars for the 2-bar invention, where the
  settle's LS6 prose says 9 (the sequence's 3).
- **The trace's `pile=K@bar B`** keeps its old meaning: `B` is the first entry caused `pile`
  (duetto G/1: 29), not the far point's arrival entry that opens the pile (28).

**Design:** `algorithmic_fingerprints.md` §2 R1, §4 W1, §9. Corpus ground: S0's
`data/mined/<slice>/entry_spacing.yaml` (T2), `walk_panels.yaml` (T7), the promoted
`data/grammars/device_schedule/inventions.yaml`; since the layout settle also
`data/mined/<slice>/panel_layout.yaml` (`tools/research/mine_panel_layout.py`: the panel-span histograms
and the key-area caps).

**Prerequisites:** S0 landed (the artefacts above exist on `master` with the frozen stamp). The
corpus frozen.

**Depends on:** `device_schedule.device_schedule_walk.walk_schedule`,
`device_schedule.device_schedule_grammar_load.ScheduleGrammar`,
`composition_model.device_schedule_geometry.grammar_for`, `.tile`, `.recipes`,
`axis_draw.axis_hull.simplex_weights`, `planner.key_planner` (`allocate_key_bars`, `key_at_bar`),
`planner.climax_placement.fifths_distance`, `common.domain_plan` (`EntrySpec`, `EpisodeSpec`,
`LeadSchedule`, `DeviceSchedule`), `common.voice_layout.dense`, `common.constants`. *(As built, 2026-09-29:
`common.voice_layout.dense` was retired for the episode lead at the N-voice parts core's K10, replaced by
`common.imitative_parts` `episode_lead` / `companion` -- nvoice_parts.md S10.6 item 122.)*

---

## 1 · Scope

### 1.1 In scope

The development span of every `imitative` genre (invention, duetto, sinfonia; since then also fugue,
fugue_a_due, trio and trio_sonata -- every `data/genres/*.yaml` with `form: imitative`): from
`dev_start = 1 + voice_count * entry_bars` (as built, `brief.thematic_voices`) to the peroration. The exposition (bars
`1 + i * entry_bars`, one statement per voice, `exposition_key`) and the peroration placement
(`_append_peroration_entry`, `_recap_bar`) are unchanged except where §4.6 names a change. The
episode planner's per-gap choice of skeleton, lead voice, carrier and exchange interval. The genre
declaration of the grammar slice. The trace and the invariants. The tests and docs listed.

### 1.2 Out of scope, deliberately

- The tension curve stays `f(bar / (total_bars − 1))` (`arc_planner.plan_arc`) for the register
  frame and the episodes' fragmentation/transform density; W1 stops the FORM from reading it (the two
  `tension_at` reads in `entry_planner_spans` go with W2's `treatment_for`). The curve is R2 debt,
  named in the campaign doc.
- The woven sinfonia reads `plan.entries`, `plan.body_bars`, `plan.voice_count` and
  `plan.arc.register_apex` (`weave/weaver.py`); W1 changes only the first. Its gaps are its own
  `march_candidates`. W1's causes reach its plan and its entries' sound; its panels do not (W8, #0411).
- A 1-bar link is unrenderable today: an episode needs ≥ `MIN_EPISODE_BARS = 2` bars (two knots,
  `constants_form.py`). Links are floored at that bound (§4.4); the distribution test excludes the
  `1-2` bin (§8). A trade cell that renders its own 1-bar link is renderer work outside W1.
  [2026-09-23, the layout settle: no link is floored any more. A value that renders under the
  bound at the piece's subject is outside the population there and is left out, never raised onto
  it (§4.3), and a panel's span is drawn only from the lengths at or above it (§4.2). The bin check
  is retired for the ruler (§8).]
- The harmonic grid, the seam pivot (W3), the register seats (W5), the carriers' contents (W4, W6).

---

## 2 · The genre declaration — `device_grammar`

A new genre key, data not code (M010, L029):

```yaml
# data/genres/invention.yaml
device_grammar: inventions        # the promoted grammar the development walks (data/grammars/device_schedule/<slice>.yaml)
# data/genres/duetto.yaml and sinfonia.yaml
device_grammar: inventions        # EXPLICIT PROXY (ruling 2026-09-18): no duetti/sinfonias grammar is promoted yet; replace when one is (ruling 5)
```

*(As built: the later imitative genres -- fugue, fugue_a_due, trio, trio_sonata -- declare the same
`device_grammar: inventions` proxy.)*

- `src/brief/brief_keys.py`: `device_grammar` added to the closed key list (#0380).
- `src/common/domain_brief.py` `ResolvedBrief`: `device_grammar: str = ""` with the comment "the
  promoted device grammar an imitative genre's development walks; `""` = the genre declares none,
  which the imitative model REFUSES at plan time (L021). Distinct from `schedule_type` (the
  device-schedule Form's own slice; its metre palette and mined gate read that key, never this one)."
  71 → 72 statements.
- `src/brief/brief_resolver.py`: `device_grammar=str(merged.get("device_grammar", ""))` inside the
  existing `ResolvedBrief(...)` construction (a keyword line inside one call: no new statement; the
  module is grandfathered at 90 and must not gain a statement under `--new-only`).
- Path-component validation as `brief_resolver_subject_length` does (no `/`, `\`, `.`, `..`).
- `data/genres/_readme.md`: document the key beside `schedule_type` and say why they are two keys.
- `docs/Tier1_Normative/grammar.md` (the genre YAML grammar), `docs/Tier4_Specs/brief_resolver.md`:
  the key.

**Why not `schedule_type`:** `brief_resolver_metre` draws the composing metre from
`mined_metres(schedule_type)` and `brief_mined_gate` keys on it; giving the invention
`schedule_type: inventions` would route its metre through the inventions cell pool — collateral in a
subsystem the campaign never named (`way_of_working.md` § *Implement the ruling, not its
generalisation*).

---

## 3 · Domain types — `src/common/domain_development.py` (new, ≤ 80)

```python
ENTRY_CAUSES: frozenset[str] = frozenset({"exposition", "arrival", "trade", "pile", "panel_start", "panel_end", "peroration",
                                          "pair"})   # pair: the partner restating at once (planner.entry_pairs.PAIR_CAUSE; toccata_implement.md S4c item 7)
GROUND_DEVICES: frozenset[str] = frozenset({"D.trade", "D.imitate"})   # ground-class blocks realised by trade cells: D.imitate IS a subject statement in the imitative context (inventions.yaml: its detector reports a point; 8 of 15 member paths carry it)
GROUND_DEVICE: str = "D.trade"          # the grammar's ground: the imitative fabric itself
CLOSE_DEVICE: str = "D.close"
PANEL_DEVICES: frozenset[str] = frozenset({"D.sequence.down", "D.sequence.up", "D.modulate", "D.pedal", "D.solo"})
EXCHANGE_DEVICES: frozenset[str] = frozenset({"D.sequence.down", "D.sequence.up", "D.modulate"})  # the panels a voice EXCHANGE can be exhibited on: two voices, both moving. D.pedal holds its bass and D.solo sounds one voice, so neither can exchange -- W2 S4.1's host set, named here beside the classes it subsets
LINK_DEVICE: str = "link"               # an episode inside a ground block (between two trade entries)
PREP_DEVICE: str = "dominant_prep"      # the episode after the peroration (DOMINANT_PREP_BARS_FINAL bars, outside the span)

@dataclass(frozen=True)
class DevelopmentBlock:
    start_bar: int                      # 1-based
    bars: int                           # >= 1
    device: str                         # in GROUND_DEVICES | PANEL_DEVICES -- every walked device minus D.close is classed; an unclassified one is REFUSED by name (must-reject fixture)
    starts_on_arrival: bool             # a key-journey arrival begins this block
    station: str                        # journey_stations-style token: "middle" | "far_point" | "return"

@dataclass(frozen=True)
class EntryCause:
    bar: int
    cause: str                          # in ENTRY_CAUSES
    block_index: int                    # index into DevelopmentPlan.blocks

@dataclass(frozen=True)
class DevelopmentPlan:
    blocks: tuple[DevelopmentBlock, ...]
    causes: tuple[EntryCause, ...]      # sorted by bar; the exposition is NOT here (it precedes dev_start)
    link_members: tuple[str, ...]       # the S0 works whose link populations were blended ("BWV 772", ...)
    link_weights: tuple[float, ...]
    def block_at(self, bar: int) -> DevelopmentBlock: ...      # asserts the bar is inside the development span [dev_start, recap_bar - 1]; a caller with a bar outside it (the dominant-prep gap after the peroration) never calls this
    def device_at_gap(self, *, gap_start: int, recap_bar: int) -> str: ...   # PREP_DEVICE when gap_start >= recap_bar; else LINK_DEVICE for a ground block, else the block's device
    def __post_init__(self) -> None: ...                        # asserts: blocks contiguous, causes sorted and inside blocks, every cause in ENTRY_CAUSES
```

`EntrySpec` gains `cause: str = ""` and `EpisodeSpec` gains `device: str = ""` (`domain_plan.py`
74 → 76 statements; the defaults keep every existing constructor call valid). `common/domain.py`
re-exports the three new types. `plan_invariants_development.py` (§7) asserts the fields are set on
every imitative plan.

---

## 4 · The mechanism

### 4.1 `src/planner/development_grammar.py` (new)

```python
def development_grammar(*, brief: ResolvedBrief) -> ScheduleGrammar
    """grammar_for(schedule_type=brief.device_grammar) after asserting brief.device_grammar is
    non-empty: 'genre {brief.genre!r} declares no `device_grammar:`; an imitative development walks a
    promoted grammar under data/grammars/device_schedule/<slice>.yaml -- name the slice in the genre
    file (the invention names `inventions`; a genre without its own mine names `inventions` as an
    explicit proxy, ruling 2026-09-18)'."""
def bars_of_grammar(*, grammar: ScheduleGrammar) -> Callable[[str], int]
    """lambda dev: grammar.bars_of(dev, base=recipes().span_bars(dev)) -- the same expression
    span_bars_of builds from a brief; device_schedule_geometry is at 79/80 statements, so the
    brief-keyed wrapper delegates to this one when that module is next touched, not now."""
```

### 4.2 `src/planner/development_walk.py` (new) — the walk, and the tiling at fixed points

**CORRECTED BY THE LAYOUT SETTLE, 2026-09-23 -- the tiler** (campaign doc §4 W1, LS2.1-LS2.2).
`tile_development` below was replaced at the first compose (the header's first correction), and
its replacement rebuilt the retired grid in its turn. `development_tiler._admits` / `_fill` sized
every panel `max(entry_bars + MIN_EPISODE_BARS, bars_of(d))` off ONE median, so all 35 panels in 15
composed pieces were exactly `entry_bars + 2`. The greedy `_devices_per_segment` filled the first
key area first -- 4 of duetto G/1's 5 walked devices, in the home key. And the ground's residual
was split equally.
Rule (2), the far-point rotation, is DELETED: every key area now opens on a ground block and the
far point is always an area's first bar, so it could never fire, and `development_tiler.lay_out`
asserts that invariant instead. The layout is three pieces, each a draw or a rule read from data:
- **A panel is its departing statement plus a DRAWN span** (`development_panels.draw_panel_bars`).
  The block is `entry_bars + s`. `s` is drawn from the slice's mined run-length histogram for that
  device (`data/mined/<slice>/panel_layout.yaml`, `span_runs`), restricted to `s >=
  MIN_EPISODE_BARS`: conditioned, never clamped. `D.solo` {1: 6, 2: 3} always draws 2, and a
  sequence draws 3/4/5 at 17:2:2. One `rng.choices` per walked panel, in walk order, on the span
  stream (`SEED_FORM_SPAN_SALT`, §6). The mined span is the SEQUENCE ALONE (fact 4: an exact entry
  starts in a run's first bar in only 3 of 30), which is why the statement is added and not
  counted inside it. `load_panel_corpus` refuses a histogram whose `median_low` is not the
  grammar's `span_bars` (one population, or neither is trusted), a walked panel device the file
  lacks, and `home_only != 0`. `ScheduleGrammar.bars_of` stays the MEDIAN: it prices the walk's
  length (`walk_schedule`), which the prelude shares.
- **The walk is SPREAD over the key areas** (`development_spread`).
  - CAPS: an area SEATS `(len - opener) // minimum` of the smallest panels beside its opening
    ground (`opener` is `pile_opener` at the far point when the ledger owes a pile --
    `sum(waves) * entry_bars + len(waves) * MIN_EPISODE_BARS` over the pile's waves, §4.7c --
    else `minimum`). Its cap is that, held to `area_max` (fact 2: 0 of 174 held
    areas hold three sequences). The HOME area, the development's first, is held to `home_max`
    when the walk's first panel is a `D.sequence.*` and to 0 otherwise (fact 3: 8 of 8 runs in the
    opening home area after the exposition are transitions into the first arrival). Both are read
    from `panel_layout.yaml` (`max(sequences_per_area)`, `transitions_per_work_max`).
  - APPORTION (divisor, D'Hondt): each panel in turn goes to the area with the most bars per panel
    once it holds it, among those under their cap; ties go to the LATER area. No area with room:
    *"the key areas cannot seat this walk"*, a rejected draw.
  - SLICE: the walk is cut in order by a pointer that moves on when an area's quota fills, so the
    grounds walked after it open the next area. Every seam inside an area is a walked transition
    (S2's Chaz rule, kept), and the home area's panel is its LAST block.
- **The FIT** (`development_tiler.lay_out(*, segments, devices, panel_bars, quotas, minimum,
  far_point, pile_opener) -> tuple[SegmentLayout, ...] | None`). An area whose slice is empty or
  opens on a panel is given the walk's ground first (`ground_of`). The draw is rejected unless
  every area holds `sum(panel bars) + opener + minimum x (its other grounds)`: *"a key area cannot
  hold its slice"*. A `SegmentLayout` is the area and its ordered `(device, bars)` items, a
  ground's bars 0 until its cells size it (§4.4).

A panel still never straddles an arrival. A third of Bach's sequences cross a held arrival, at
chance; that is recorded in the settle (fact 7) and not changed.

```python
SEED_FORM_WALK_SALT: int = 457          # home: common/constants_form.py beside the other SEED_FORM_* salts; distinct from every salt listed there
WALK_ATTEMPTS_MAX: int = 64             # the conditioned walk's attempt bound (a design bound, not a musical number)
def walk_development(*, grammar: ScheduleGrammar, seed: int, span_bars: int, bars_of: Callable[[str], int],
                     min_exchange_panels: int, tracer: Tracer = NULL_TRACER) -> tuple[str, ...]
    """walk_schedule(grammar, rng=random.Random(seed + SEED_FORM_WALK_SALT), target_bars=span_bars,
    bars_of=bars_of, forbid_start=IMITATIVE_FORBIDDEN_OPENERS | recipes().non_tonic_pedal_openers(among=grammar.start))
    with the terminal D.close removed. Asserts the result is non-empty and contains GROUND_DEVICE at
    least once: 'the grammar walk for {span_bars} bars yielded {devices}: no ground block; the
    promoted grammar {grammar.type_name} cannot carry an imitative development'. (L021: no floor
    device.)

    **CONDITIONED on the exhibition (S2, 2026-09-19).** `min_exchange_panels` is W2's owed exchange
    count (`len(ledger.exchanges())`; 0 for every genre without a device schedule -- the invention
    and the sinfonia, whose walk is therefore byte-unconditioned) [2026-09-22: no longer the
    invention: since `2194e89a7` (#0496 axis 1) `invention.yaml` declares `deploy_exchange: [8]`,
    so its walk is conditioned on one exchange panel; the sinfonia's count is still 0]. Successive
    walks are drawn from the ONE salted stream until one carries at least that many
    EXCHANGE_DEVICES blocks; after WALK_ATTEMPTS_MAX it REFUSES naming the grammar, the span and
    the owed count (L021: a conditioned draw, never a relaxed requirement). MEASURED WHY: the
    duetto owes 3 exchanges and the promoted inventions grammar gives 2.88 exchange-capable panels per walk at 45 target bars
    (`walk_panels.yaml`: 59 + 52 + 33 over 50 walks), 3.02 at 50 -- so W2 S4.1's refusal would
    otherwise fire on about half of all duetto seeds. The condition is CONSERVATIVE: tile_development
    may split a walked device at a journey boundary into several same-device blocks, which can only
    raise the realised panel count. The attempt count is traced, so the confirming compose measures
    the conditional rate rather than assuming it."""
def tile_development(*, first_bar: int, last_bar: int, devices: tuple[str, ...], bars_of: Callable[[str], int],
                     boundaries: frozenset[int], far_point: int | None, floor: int) -> tuple[tuple[int, int, str], ...]
    """device_schedule_geometry.tile(free_bars=list(range(first_bar, last_bar + 1)), devices=list(devices),
    bars_of=bars_of, required_boundaries=boundaries) -- the prelude's own tiler, unchanged: proportional
    to bars_of, then split so every boundary starts a block. Then two W1 rules the prelude's tiler
    does not have: (1) a PANEL block shorter than `floor` (MIN_EPISODE_BARS) is REFUSED naming the
    device and its span (the prelude's `tile` floors every chunk at 1 bar; a 1-bar D.solo opener --
    D.solo is a start device with mined span 1 and no incoming transition -- would be an unrenderable
    1-bar episode); (2) when `far_point` (the far-point arrival bar) begins a PANEL sub-block, the
    panel is ROTATED to follow the ground block that the boundary then opens (the panel keeps its
    span; the pile needs a ground block at the far point) -- traced. Asserts every boundary lies in
    [first_bar, last_bar] (a boundary outside the span is a journey/jitter defect, named)."""
```

`walk_development`'s `forbid_start` is the recipes' `non_tonic_pedal_openers(...)` UNION
`IMITATIVE_FORBIDDEN_OPENERS = {"D.solo"}` (`development_grammar.py`: the exposition already stated
the subject solo; `forbid_start` is derived from recipes, so the imitative caller passes the union
rather than changing a recipe). Rule (1) still ships its 1-bar-panel must-reject fixture.

The span is `[dev_start, recap_bar − 1]` where `recap_bar = _recap_bar(cadences, key_journey,
entry_bars)` (unchanged); the peroration occupies `[recap_bar, recap_bar + entry_bars)` and the
dominant-prep episode follows it as today. The boundaries are the key journey's arrival bars inside
the span (`{b for b, _ in key_journey if dev_start < b <= last_bar}`). The tiler may split one
walked device into several same-device blocks at boundaries; each block keeps its device.

**Precondition on the journey (established in §4.7, not assumed):** every arrival inside the span is
≥ `dev_start + MIN_EPISODE_BARS` and the arrivals are ≥ `entry_bars + MIN_EPISODE_BARS` apart, so an
arrival entry always has an episode bar before it (W3's seam pivot needs the bar before an arrival
episode-owned) and a block can hold at least an entry and a link. Today's clamp
(`key_planner_arrival_jitter`: `MIN_KEY_AREA_BARS = 3` between arrivals, no bound against
`dev_start`) does NOT establish it for a 2-bar subject (3 < 4), and the snap that used to move
arrivals (`entry_planner_alignment`) is deleted — so §4.7 adds the two bounds to the jitter.

### 4.3 `src/planner/development_links.py` (new) — the trade-link draw (D018, hull blend)

**CORRECTED (S2, 2026-09-19): `links_in_ground` is NOT the population, twice over.** Read against
`entry_spacing_report._stations`, that key is every gap classed `link` as an ONSET-TO-ONSET
distance. (1) A trade cell is `[entry: entry_bars][link: L]`, so the quantity wanted is
`L = gap − subject`, not `gap` — drawing the gap makes every episode one whole subject too long
(a 2× error on the duetti). (2) The `link` CLASS is the one-subject-wide window
`0 < L < subject`: the inventions' six values are L = 0.33, 0.33, 0.5, 1.0, 1.5, 2.25 bars,
**five of six below `MIN_EPISODE_BARS`**, and normalised by the subject the pooled sixteen are
roughly uniform on (0, 1) — a window, not a mode. The name is also a misnomer: nothing in the
artefact knows where a ground block is.

The corpus population is S0's `data/mined/<slice>/entry_spacing.yaml` →, for each work of the
grammar's slice, the **positive `gap − subject` series over the ruled population**: every
`per_work.<work>.<ruled>.gaps_bars` value minus that work's subject length in bars
(`subject_whole_notes / Fraction(*metre)`), keeping only the strictly positive ones (a `pile` gap
yields 0 or less and is not free material). The `link` class is its low tail. Populated for every
slice: inventions n = 30 over 10 works (p10 0.50 / p50 5.50 / p90 14.0 / max 19.0), duetti n = 15
over 4 works (1.88 / 6.75 / 17.5 / 24.0), sinfonias n = 15 over 6 works (0.25 / 5.00 / 13.3 /
29.5). `HULL_BLEND_K = 3` fits every member count.

**CORRECTED BY THE LAYOUT SETTLE, 2026-09-23 -- the unit, and what the draw is conditioned on**
(campaign doc §4 W1, fact 6 and LS2.3). The link depends on the subject's length: the inventions'
positive series is 0.5 / 4.5 / 13.7 bars at p10 / p50 / p90, but 0.25 / 3.25 / 9.0 SUBJECT
LENGTHS (SL). BWV 777's 12- and 14-bar links are 3 and 3.5 lengths of its 4-bar subject, and drawn
in bars for a 1-bar subject they became 12 and 14 lengths. All 12 long draws in the five traced
cells came from works with 2-4-bar subjects. So, as built:
- `load_link_populations` returns `(gap - subject) / subject` per work, in SL, each over that
  work's own subject. The positive-gap definition, the ruled population, the hull blend
  (`HULL_BLEND_K`, `HULL_MAX_WEIGHT`) and the single stream (461) are S2's and unchanged.
- `draw_links(*, slice_name, rng, entry_bars, floor, k=HULL_BLEND_K)` RENDERS each value at the
  piece's subject, `int(v * entry_bars + 1/2)`, and keeps the values `>= floor`. A value under the
  floor is outside the population at this subject and is left out, never pushed onto the floor:
  `max(floor, ...)` turned the below-floor third of the draws into exactly the floor period. The
  members are sampled from `sorted(works with a renderable value)`, so which works CAN blend
  depends on the subject (BWV 785's one value renders at neither 1 nor 2 bars). At a 1-bar subject
  20 of the 30 values render; at 2 bars, 24. `LinkDraw.populations` holds whole bars.
- `next_link` loses the clamp. It picks a member by weight and a uniform value of its rendered
  population, and REFUSES a value under `floor` (a draw built some other way), never raises it
  (L021).

```python
SEED_FORM_LINK_SALT: int = 461          # constants_form.py
HULL_MAX_WEIGHT: float = 0.50           # MOVED from axis_draw.axis_hull._HULL_MAX_WEIGHT to common/constants_planner_axes.py beside HULL_BLEND_K (L002: now two readers), re-exported through the common/constants.py facade (which defines no value); axis_hull imports it; the constants_planner_axes.py header comment saying it "belongs to axis_hull.py" changes in the same commit
@dataclass(frozen=True)
class LinkDraw:
    members: tuple[str, ...]            # k works, sorted
    weights: tuple[float, ...]          # simplex weights, max <= HULL_MAX_WEIGHT
    populations: tuple[tuple[Fraction, ...], ...]   # each member's links_in_ground in bars
def load_link_populations(*, slice_name: str, path: Path | None = None) -> dict[str, tuple[Fraction, ...]]
    """Exact-key loader of entry_spacing.yaml: per work, the POSITIVE `gap - subject` values of the
    ruled population, in bars (`per_work.<work>.<population_ruling>.gaps_bars` minus
    `subject_whole_notes / Fraction(*metre)`). Refuses a missing file naming
    tools/research/mine_entry_spacing.py, a missing key naming the work, a non-'n/d' value, a
    non-positive subject length, and a work with an EMPTY positive population (it cannot be a
    member). NEVER reads `links_in_ground` -- see the correction above."""
def draw_links(*, slice_name: str, seed: int, k: int = HULL_BLEND_K) -> LinkDraw
    """rng = random.Random(seed + SEED_FORM_LINK_SALT); members = rng.sample(sorted(works), k);
    weights = axis_hull.simplex_weights(rng=rng, k=k, max_weight=HULL_MAX_WEIGHT). Asserts k <= the
    number of works with a link population."""
def next_link(*, draw: LinkDraw, rng: random.Random, floor: int) -> int
    """One link span in whole bars: choose a member by its weight (rng.random() against the
    cumulative weights), then a uniform member of its population (rng.choice), rounded to the
    nearest whole bar (half rounds up), then max(floor, that). `floor` is MIN_EPISODE_BARS -- the
    renderer's feasibility bound, passed in, never read here."""
```

The rng that draws each cell's link is one stream per piece (`random.Random(seed +
SEED_FORM_LINK_SALT)` continued after the member draw), so the sequence of links is a function of
the seed alone (A005). `HULL_BLEND_K` already exists in `common.constants`. This is the register
frame's hull discipline (R5: a blend of k movements, never one movement's fingerprint), applied to
one axis.

### 4.4 `src/planner/development_cells.py` (new) — trade cells and the pile

```python
@dataclass(frozen=True)
class TradeCell:
    entry_bar: int
    link_bars: int                      # 0 only inside a pile
def trade_cells(*, block: DevelopmentBlock, entry_bars: int, links: LinkDraw, rng: random.Random,
                pile_entries: int, floor: int) -> tuple[TradeCell, ...]
    """The block realised as [entry][link][entry][link]... : the first `pile_entries` cells (0 when
    the block is not the pile) take link_bars 0 (entries one subject-length apart -- the pile), every
    later cell draws its link with next_link(draw=links, rng=rng, floor=floor). Cells are appended
    while entry_bars + link fits before the block end; the LAST cell's link absorbs the remainder so
    the block ENDS ON AN EPISODE BAR of at least `floor` bars (the next boundary is preceded by an
    episode: the seam pivot's precondition). Refusals, each naming the block and the fix (the journey's
    spacing, the body length; L021, never a shorter link, never a trimmed pile): a block with
    bars < entry_bars + floor; a pile block with bars < sum(pile) * entry_bars + floor * len(pile) (a
    wave of n entries fills n * entry_bars exactly, so the bound must leave each wave its link,
    §4.7c; W2 needs every pile combination placed). Fixture: a pile that exactly fills its block is
    refused."""
def pile_entries_for(*, block: DevelopmentBlock, pile_size: int) -> int
    """pile_size when block.station == 'far_point' and block.device in GROUND_DEVICES and
    block.starts_on_arrival, else 0. The far-point block's pile includes its arrival entry."""
def draw_pile_size(*, slice_name: str, seed: int, floor: int) -> int
    """Weighted draw from the INTERIOR pile-size series, rng = random.Random(seed +
    SEED_FORM_PILE_SALT (463)); max(floor, drawn). `floor` is W2's ledger requirement (1 + the
    combinations the pile must hold) -- a feasibility bound named by its caller.

    **CORRECTED (S2, 2026-09-19): NOT `pooled.<ruled>.pile_sizes`.** That series is 63 % EXPOSITION
    by construction (27 of the slice's 43 piles are the movement's own exposition, which is a pile
    in 27 of 29 works), so drawing from it draws the exposition. The interior series is derived
    exactly from the committed artefact -- `per_work.<work>.piles` carries `[size, lo, hi, station]`
    per run -- by keeping the runs whose station is not `exposition`; no re-mine. Pooled over the
    three imitative slices it is `{2: 8, 3: 2, 4: 5, 5: 1}` (mode 2; every size >= 4 comes from
    BWV 781 or BWV 802). `pile_sizes_interior(*, slice_name, path=None) -> dict[int, int]` is the
    loader, beside load_link_populations."""
```

**CORRECTED BY THE LAYOUT SETTLE, 2026-09-23 -- the cells SIZE the ground, and a pile of n is n
entries** (campaign doc §4 W1, LS2.3). The S2 layout split the ground's residual equally between
its blocks, and `trade_cells` then drew a link and overwrote it with the remainder: 6 of duetto
G/1's 7 link draws were overwritten, and the one kept drew the 2-bar floor. Inside a key area the
panels now keep their drawn bars, and the ground blocks share the rest by their CELLS
(`development_ground.realise(*, layouts, entry_bars, links, rng, far_point, pile_size, floor,
minimum) -> (blocks, cells_per_block)`, area by area):
- **Every ground block but the area's LAST is ONE cell** --
  `lead_cell(*, start_bar, room_max, entries, entry_bars, links, rng, floor) -> tuple[TradeCell,
  ...]`: the arrival or trade statement, or the far point's pile of `entries` abutting, and one
  link. The link is drawn and capped by `room_max`, the room that leaves every later ground its
  `minimum`: `min(next_link, room_max)`. A long draw fills the room and is not redrawn. When
  `room_max == floor`, nothing is drawn and the link is the floor.
- **The area's LAST ground holds cells while another one fits** -- `trade_cells(*, start_bar, bars,
  entry_bars, links, rng, pile_entries, floor)` (was `block=`). A drawn link is kept when it leaves
  room for another cell and its episode (`L <= room - entry_bars - floor`). Otherwise that draw
  ENDS the block and the cell's link is the remainder. Where the room admits only one value
  (`room < entry_bars + 2 x floor`), nothing is drawn. The block still ends on an episode of at
  least `floor` bars, so the bar before the next boundary is episode-owned (W3's seam pivot).
- **A pile of n is n entries.** The first n - 1 cells abut and the n-th draws its link. As
  specified above ("the first `pile_entries` cells ... take link_bars 0"), the n-th cell ALSO
  abutted, so the next cell's entry landed on the pile: duetto G/1's traced `pile=3` sounded four
  entries at bars 28-31, and invention C/1001's `pile=2` three at 20-22.
- **A PANEL block carries one cell**: the statement it departs from, its link the panel's span.
  So every cause is built from cells (§4.5).
- `pile_entries_for` is unchanged. `pile_size_for(*, brief, layouts, far_point, ledger,
  entry_bars, minimum)` reads the far point's `SegmentLayout`: its capacity is `(len - panels -
  minimum x (grounds - 1) - MIN_EPISODE_BARS) // entry_bars`, and the layout's fit check has
  already seated the ledger's floor. `draw_pile_size` keeps its interior series, floor and
  `ceiling` (#0505).

The result is one undrawn remainder per AREA, not one per block. The link stream is the piece's
one (461), continued cell by cell and across the draw's attempts (A005).

The pile is the trade chain at its densest — BWV 802's bars 18–21 — and it is placed at the far
point. **The warrant, restated after S2's re-derivation (campaign §4 W1 settled §S1):** not "Bach
piles entries there" (T2 cannot measure it: `climax_placement`'s law names a stretto pile-up, a
diminution wave and a raw density surge as *interchangeable*, and T2 sees only the first), but that
**the engine owns ONE climax concept** — the tonal far point `climax_placement.fifths_distance`
already computes — and the entry pile is the one of those three devices this engine can state as an
entry event. The corpus PERMITS it: against the 16 INTERIOR piles and each station's share of the
non-exposition bars the distribution is flat (middle 10 / 11.67 expected, return 4 / 3.06, far point
2 / 1.27). The station is that ruled literal (`far_point`), not a read of the artefact. And the
pile is OPTIONAL: 18 of the 29 measured works carry no interior pile at all, so a plan whose ledger
owes no pile combination places none (§4.5 step 3).

### 4.5 `src/planner/development_placer.py` (new) — causes

```python
def plan_development(*, brief: ResolvedBrief, pair: GeneratedSubjectPair, key_journey: list[tuple[int, str]],
                     cadences: list[CadenceSpec], voice_count: int, seed: int, pile_floor: int,
                     tracer: Tracer = NULL_TRACER) -> DevelopmentPlan
    """`pile_floor` = W2's ledger.pile_floor() (1 + the far-point-pile combinations). The ledger is
    built in imitative.build_spans BEFORE this call (W2 §5) and threaded on into plan_entries."""
```
Algorithm, in order:
1. `entry_bars = _entry_bars(pair)`; `dev_start = 1 + voice_count * entry_bars`;
   `recap = _recap_bar(cadences, key_journey, entry_bars)`; `last_bar = recap − 1`. Assert
   `last_bar − dev_start + 1 >= entry_bars + MIN_EPISODE_BARS` (else refuse: the body cannot hold a
   development; name `body_bars`).
2. `grammar = development_grammar(brief=brief)`; `devices = walk_development(grammar=, seed=,
   span_bars=last_bar − dev_start + 1, bars_of=bars_of_grammar(grammar=),
   min_exchange_panels=len(ledger.exchanges()), tracer=tracer)` — the exhibition's own fixed point
   (§4.2; 0 for every genre without a device schedule, so the invention's and sinfonia's walks are
   unconditioned) [2026-09-22: the sinfonia only; the invention owes `exchange@8` since `2194e89a7`,
   #0496 axis 1].
3. `boundaries` = the arrivals inside the span; `far_point` = the arrival with the greatest
   `fifths_distance(key=arrival_key, home=key_journey[0][1])`, ties → the later arrival (as
   `climax_block` ties), or `None` when the journey has no non-home arrival; `blocks =
   tile_development(..., far_point=far_point, floor=MIN_EPISODE_BARS)` (§4.2's two rules), each
   block stamped `starts_on_arrival` and `station` (`far_point` = the block starting at that bar;
   `return` = a block inside the last home-key area; `middle` otherwise). **No far point:** no pile
   when `pile_floor == 1` (the ledger holds no pile combinations — the invention's line frame
   routinely: `invertible: false`, no mirror stretto), else REFUSE naming the journey (W2 §4.3 states
   the same conditional rule). Traced either way. [2026-09-22: the invention deploys the mirror
   stretto since `2194e89a7` (#0496 axis 1), certified by about one committed line-frame row in ten
   (52 of 512, `invention.yaml`) until the six-frame re-sweep, so `pile_floor == 1` is its usual
   case, not its only one.]
4. `links = draw_links(slice_name=brief.device_grammar, seed=seed)`; `pile_size =
   draw_pile_size(slice_name=, seed=, floor=pile_floor)`.
5. For each block: if `device in GROUND_DEVICES`: `trade_cells(...)` → causes `arrival` for the first
   cell when `starts_on_arrival`, `pile` for the first `pile_entries` cells otherwise, `trade` for the
   rest; the first cell of a ground block that follows a panel block and is not an arrival gets
   `panel_end` (the sequence lands on a statement). If `device in PANEL_DEVICES`: ONE entry at the
   panel's start — cause `arrival` when it starts on an arrival, else `panel_start` (the charter's
   own mechanism: "each panel's onset and end places one — a sequence departs from a statement and
   lands on one"; it also makes every gap a single block, §4.8) — then the panel realises after it;
   a panel block of `bars < entry_bars + MIN_EPISODE_BARS` is refused naming the fix. Any other
   device: refused by name (the must-reject fixture of §3).
6. Trace: `L1 Development: walk=[D.trade:31, D.sequence.down:4, ...] links=[BWV 772, BWV 775, BWV 783] weights=[0.41, 0.34, 0.25] pile=3@bar 27` and one `L2 Cause bar N <cause> block=<i> station=<w2-station|->` per cause (`tracer.trace_decision`).
7. Return `DevelopmentPlan(blocks, causes, link_members, link_weights)`.

**CORRECTED BY THE LAYOUT SETTLE, 2026-09-23 -- steps 2-5 are ONE conditioned draw, and it has a
FIFTH condition** (campaign doc §4 W1, LS2.4). `plan_development` asserts step 1's bound, then calls
`development_draw.draw_development`. That draws the link members ONCE, before the loop
(`draw_links` on `random.Random(seed + SEED_FORM_LINK_SALT)`, §4.3), then per attempt, in order:
1. the WALK (`draw_walk`, stream 457);
2. `has_ground` -- else *"no ground block"*;
3. `exchange_panels >= len(ledger.exchanges())` -- else *"too few exchange panels"*;
4. the PANEL SPANS (`draw_panel_bars`, stream 479), only for a walk that passed 2-3;
5. the caps, then `apportion` (*"the key areas cannot seat this walk"*), then `lay_out` (*"a key
   area cannot hold its slice"*) -- §4.2's correction;
6. the pile (`pile_size_for`: its own salted draw, clamped to the far point's capacity, the floor
   already seated by the fit check);
7. the cells (`realise`, the link stream continued) -- §4.4's correction;
8. **the RULER, the fifth condition**: the plan's whole entry list -- the exposition
   (`range(1, dev_start, entry_bars)`), every cell's statement and the peroration (`recap_bar`)
   -- with its gaps in subject lengths. A draw whose W1 run exceeds Bach's bound for the slice is
   rejected (*"a W1 run above the bound"*). The statistic, the bound and the forced gaps are §8's.
   Why a condition and not only a test: in the settle's paper model the draws above, left
   unconditioned, still coincide into a W1 run of 3 or more in 4 of 21 inventions, 3 of 19 duetti
   and 2 of 21 sinfonias -- lumpy per-work link populations against panels that are 4 bars long
   at a 1-bar subject 81 % of the time.

The three streams (walk, span, link) are one per piece each, continued across attempts, and the
pile's draw is re-seeded from the seed alone, so the accepted draw is a function of the seed (A005).
After `WALK_ATTEMPTS_MAX` the draw REFUSES, naming the six conditions (the sixth, the travelling strettos,
§4.7c), the
key areas' lengths, the owed exchanges, the bars an exchange panel needs in one key area, the pile
the far point owes, Bach's bound and the rejection tally -- *"never a shortened block or a relaxed
bound (L021)"*. Step 3's rotation and step 5's per-block `trade_cells` call are gone. Step 5's
CAUSES are built from the draw's cells by the unchanged rule: a panel's ONE cell is the statement
it departs from (`arrival` or `panel_start`), and a ground's cells take `arrival`, `pile`,
`panel_end` or `trade`. Step 6's first trace line is now
`L1 Development: walk=[...] attempts=N rejected={...} spans=[<device>:<span>, ...] quota=[...]
links=[<work> <weight>, ...] pile=K@bar B ruler=W1 r/bound journey j` (D003), followed by
`L1 Development blocks=[...]`; the `L2 Cause` lines are unchanged.

**The station mapping W2 reads** (one rule, here): the `arrival` cause on the FIRST non-home arrival
→ W2 station `first_arrival` (even when that block is also the far-point pile: the inversion carries
an independent counter-line, #0368, so it may open the pile; the pile's combinations then fill
entries 2..n); the `pile` cause → `far_point_pile`; `peroration` → `peroration`; every other cause →
`None`. `DevelopmentPlan` exposes `station_for(cause: EntryCause) -> str | None` computing exactly
this; W2's `treatment_for(station=...)` receives it (§4.6).

Invariants asserted here (and re-checked in §7): every boundary bar has an `arrival` cause; no two
causes closer than `entry_bars`; no cause in the last `MIN_EPISODE_BARS` bars of its block unless the
block is the last and the peroration follows; the bar before every boundary is not an entry bar; the
bar before the block end of every block is not an entry bar (a pile never fills its block).

### 4.6 `entry_planner_spans._append_development_entries` — rewritten to the causes

Signature unchanged except `dev_index` bookkeeping and `schedule` become `development: DevelopmentPlan`
and `schedule` (75 → fewer statements: the period walk, `abutted`, the collision nudge and the
`tension_at` read are removed). Body: for each `EntryCause` in order: `lead =
lead_schedule.lead_for(dev_index)` (the round-robin over voices: a cyclic index into the voice
rotation, the existing marked identity); `local_key = key_at_bar(...)`; `treatment, combination =
treatment_for(span="development", cause=cause.cause, ledger=ledger,
station=development.station_for(cause), on_structural_arrival=_on_structural_arrival(...))` (W2's
signature: no `pair`, no `schedule` — the ledger already encodes both); `spec = _build_entry(...,
delay_candidates=...)` then `entries.append(replace(spec, cause=cause.cause, combination=...))` and
`ledger = ledger.mark(...)` where a combination was placed. `_recap_bar` and
`_append_peroration_entry` unchanged except: the peroration's cause is `peroration`, its treatment
comes from the ledger (W2 §4.4), and the tonic-return reservation (§4.7).

`entry_planner_grid.py` and `entry_planner_alignment.py` are DELETED; `imitative.align_journey`
override removed (the base no-op stands); `plan_entries(...)` gains `development: DevelopmentPlan`
and `ledger: ExhibitionLedger` and RETURNS `(entries, ledger)` — the marked ledger (W2 §5). Every
`plan_entries` call in `tests/formal_planner_test.py` (nine sites, none passing a schedule, all
indexing the list result) is rewritten to the new inputs and return shape (§10). `MIN_EPISODE_BARS`'s
readers become `episode_planner_gaps.split_gaps_at_journeys` (kept as a guard: with every arrival on
a block boundary it never cuts) and the new modules' `floor` arguments; `constants_form.py`'s comment
is rewritten (it names the grid). `entry_planner_spans.py` is at 75/80 and `entry_planner_build.py` at
69/80 (both capped): the session measures both after the rewrite; the station derivation and the
ledger marking live in `development_placer` / W2's `exhibition_ledger`, not in spans, so spans
SHRINKS (the period walk, `abutted`, the nudge and the tension read go) — a count above 80 in either
is a stop.

### 4.7 The journey's last area reserves the return

`key_planner_arrival_jitter.jittered_journey` clamps every later arrival with `MIN_KEY_AREA_BARS = 3`
and has no bound against `dev_start`. The journey is allocated over `body_bars` and the final is
appended past it, so `final_start = body_bars + 1`; `_recap_bar` = `min(max(tonic_return,
final_start − entry_bars − DOMINANT_PREP_BARS_FINAL), final_start − entry_bars − DOMINANT_PREP_BARS_INTERMEDIATE)`.
The tonic return must hold an arrival statement, its link, the peroration and the dominant
preparation — the return block `[tonic_return, recap − 1]` needs `entry_bars + MIN_EPISODE_BARS` bars
(§4.4's bound), so the reservation is `2 * entry_bars + MIN_EPISODE_BARS + DOMINANT_PREP_BARS_FINAL`
bars before `final_start` (with `entry_bars + entry_bars + DOMINANT_PREP_BARS_FINAL` the worked case
body 30 / 2-bar subject / jitter 0 gives `tonic_return = 24`, `recap = 27`, a 3-bar return block, and
§4.4 refuses it). Three keywords on `jittered_journey` and `allocate_key_bars`, passed by the
imitative model's `plan_spine` override (new; `base.plan_spine` unchanged for the other models — it
calls `allocate_key_bars` with the default `MIN_KEY_AREA_BARS`):
- `last_area_min_bars = 2 * entry_bars + MIN_EPISODE_BARS + DOMINANT_PREP_BARS_FINAL`;
- `min_area_bars = entry_bars + MIN_EPISODE_BARS` (every later arrival at least that far from the
  previous; replaces the bare `MIN_KEY_AREA_BARS` for this caller);
- `first_arrival_min_bar = dev_start + entry_bars + MIN_EPISODE_BARS` — **CORRECTED
  2026-09-19**, from `dev_start + MIN_EPISODE_BARS`. The development is cut at its arrivals
  and EVERY segment, the first one included, must hold a statement and an episode
  (`development_tiler._fill`; since the layout settle, the fit check in
  `development_tiler.lay_out`), so the first arrival sits a full `min_area_bars` past the
  exposition — which is what this section's own prose already said ("the first arrival sits
  that far past the exposition") and what the code did not do. Invisible at 1–2 bars, where
  the drawn body puts the first arrival near bar 13 and the clamp never binds; at 4 bars it
  left a 2-bar first segment no block fits in, and every walk was refused.
This ESTABLISHES §4.2's precondition; a journey violating it after the clamp is the placer's
refusal, never a snap. **The three bounds also FLOOR the length draw** (2026-09-19):
`ImitativeModel.minimum_body_bars` is `key_planner_arrival_jitter.minimum_total_bars`, the clamp
inequality solved for `total_bars`, read off this same dict — see §4.7a. **Threading — CORRECTED (S2, 2026-09-19): none is needed.** `plan_spine`
receives no `pair`, but it receives the BRIEF, and `ResolvedBrief.subject_length_bars` is the very
key the DCP subject-library frame is indexed by, so `_entry_bars(pair) == brief.subject_length_bars`
by construction. The override reads the brief; `imitative.build_spans` ASSERTS the identity naming
the fix ('the frame {brief.subject_length_bars}-bar subject spans {entry_bars} bars: the journey
reservation and the entry grid would disagree'), so the assumption is falsifiable rather than
silent. `base.plan_spine` and the canon / device_schedule / periodic / solo_line overrides keep
their signatures — four models this ruling never named (`way_of_working.md` § *Implement the
ruling, not its generalisation*). **AMENDED 2026-09-23 (the O3 fix): the pair IS threaded now.**
The reservation gained a fourth bound, the far point's area holding the pile the exhibition ledger
owes there (§4.7a), and the ledger is the PAIR's — its certified self and mirror strettos — which
no brief field carries. `plan_spine`, `journey_bounds` and `minimum_body_bars` take `pair` on the
base and on every override (the other models ignore it); the S2 correction stands for
`entry_bars` only. Must-reject fixtures: a
return block of exactly `entry_bars` bars; a first arrival inside the exposition; two arrivals
`entry_bars + 1` apart. The values are arithmetic on real terms, no fraction of a total.

### 4.7a The length draw is FLOORED by the reservation (2026-09-19)

§4.7 reserves bars at the arrival DRAW, but the body those arrivals are drawn over was resolved
earlier, by `formal_planner._resolve_body_length`, from a mined per-genre CDF that knows neither
the subject's length nor the key path. Everything downstream scales with the subject — the
exposition costs `voice_count x entry_bars`, each area `entry_bars + MIN_EPISODE_BARS` — and the
draw respected none of it. Invisible while every invention subject was 1–2 bars (a 12–16 bar
need against a 30–40 bar draw); an imported 4-bar subject over `Dm-Am-F-Dm` needs 38 and drew 35,
and the placer refused all 64 walks.

The circularity breaks cleanly: `allocate_key_bars` takes its KEYS from the brief, so the arrival
COUNT is known before the length is drawn — only the arrivals' bars depend on it. So:

- `CompositionModel.minimum_body_bars(brief, pair) -> int` returns 0. Every other model is
  untouched and its drawn length stands exactly as before.
- `ImitativeModel` overrides it as `minimum_total_bars(arrivals=arrival_count(...),
  **self.journey_bounds(brief=brief, pair=pair))` — the same dict, by the same keywords, as the
  clamp. There is no second authority on the span arithmetic, and no number restated in two
  places. (`pair` since the O3 fix, 2026-09-23 — see below.)
- `_resolve_body_length` floors the drawn body by it. A CONSTRAINT on the draw, not a repair of
  one (L021); if the genre's range cannot reach the floor it refuses, naming the subject length,
  the key path and the floor.

`minimum_total_bars` lives in `key_planner_arrival_jitter` beside the clamp it inverts: the clamp
bounds arrival `idx` between `first_arrival_min_bar` and
`total - last_area_min_bars - min_area_bars * remaining - extras + 1` (`extras`: what
`area_extra_bars` reserves for area `idx` and every later one), and a body admits the journey
exactly when that window is non-empty at the first arrival. Solved for the total that is
`(first_arrival_min_bar - 1) + min_area_bars * (arrivals - 1) + last_area_min_bars` plus every
area's extra.

**The two authorities agree exactly, and that is the check that the number is derived rather than
tuned.** At the floor the development span comes out at `min_area_bars * (arrivals + 1)` — the
placer's own stated necessary bound ("with N key arrivals splitting the span this needs at least
`minimum * (N + 1)` bars") — plus, since the O3 fix (2026-09-23, below), the far point's pile
extra.

**`min_area_bars` also pays for the interior cadence** (2026-09-20, after #0490). An area gives up
its LAST bar to the carried comma that resolves at the next arrival minus one, and
`development_tiler` tiles around those bars, so an area that did not reserve one is an area no
block fits in. `cadence_interior_span.interior_arrival_bars` reads the span off the templates (the
carried family declares one bar in every metre, and the assert holds the members to one number)
and returns 0 for a continuous-flow genre — which is every imitative genre except the invention,
so nothing else moves. Worked: Dm, 4-bar subject, 2 voices, `Dm-Am-F-Dm` → `min_area` 7, floor 41,
journey 1/16/23/30, development 9–35.

**The far point's area also pays for the PILE** (the O3 fix, 2026-09-23). The fit check opens the
far point's area on the pile the ledger owes, `development_draw.pile_opener` = `pile_floor *
entry_bars + MIN_EPISODE_BARS` for a pile that runs back to back (plus an episode per extra wave
where it cannot, §4.7c), where every other area opens on `minimum`; the uniform reservation
never paid the difference. Sinfonia C/1 (3 voices, 1-bar subject, `C-G-Am-Em-C`, a pair
certifying two self strettos, so `pile_floor` 2) drew a 21-bar body — exactly the uniform floor —
so every arrival was clamped one area apart, the Em far point got 3 bars against a 4-bar opener,
and `lay_out` refused all 64 walks. The reservation is now **exactly what the fit check demands of
each area**: `area_extra_bars = {far: pile_opener - minimum}`, one entry per piled combination
and an episode per extra wave, on
top of the area's cadence bar (the opener tiles what the cadence leaves, so the two never compete).
The far point is `development_stations.far_point_index` on the merged key path, the rule
`far_point_bar` reads over the arrivals; the ledger is `exhibition_ledger.ledger_for`, the builder
`build_spans` uses. A journey that never leaves home (every canon, which inherits this
reservation) reserves nothing and never builds the ledger. Worked: floor 22, journey
1/7/10/13/17, development areas 3/3/3/4/3. No new number, no relaxed bound, no shortened block
(L021).

### 4.7b The development's own two bounds (#0495)

The span is not what the blocks get, and the blocks are not free:

- **`development_walk.tileable_bars`** — an interior cadence owns its bars, so `draw_walk` is
  targeted at what `segments_of` leaves, read off that same function. Equal to the raw span for
  every continuous-flow genre, which is why the difference went unnoticed until #0490.
- **`development_walk.affordable_devices`** — `tileable // minimum` blocks is all the span can
  hold, less the ground each unreached arrival segment keeps, and `walk_schedule` takes that as
  `max_devices` (defaulting to its old defensive bound, so the prelude's schedule is untouched).

The second exists because the tiler's block floor is SUBJECT-relative while the grammar's device
spans are bar-absolute. The inventions grammar was mined on 1- and 2-bar subjects: a device costs
about 3 bars and the budget is roughly twice what a walk draws, so the cap never binds. At 4 bars
every block costs 6 while the walk still adds a device every 3 bars — it over-populates two to one
at EVERY length, and no body length converges. Capping the draw is not a shortened block (L021):
the walk stops, and the ground takes the bars it would have filled, which is what a ground is. The
result is an all-ground development (four trade blocks for the 4-bar subject); whether that is
what a long subject should sound like was #0495's ruling, RULED 2026-09-20 by ear ("excellent,
approved", `e57160f9c`): the all-ground development is the built behaviour and #0495 is
`implemented`.

### 4.7c The pile is laid out in TIME: waves (operator ruling 2026-09-28)

A pile cell's follower opens its certified delay in and still owes the whole subject, so where the
subject fills its claim the next cell is entered that whole delay late (#0526's slide) and a
contiguous pile drifts by the running SUM of its delays. Every sizing statement above counted the
pile in ENTRIES (`pile_floor * entry_bars + MIN_EPISODE_BARS`), and `slide_chain_admissible` is
bar arithmetic, so nothing bounded that sum. Duetto D/37 `--subject prize_C_42_09` owes six
(7/16, 1/4, 1/2, 3/8, 7/16, 1/2): its bar-23 stretto sounded two bars late, ran half a bar into
bar 26's arrival, and left the 2-bar link after the pile -1/2 of room -- a refusal, first raised by
the renderer with a message blaming #0499, now by `episode_planner_build._plan_one_episode`.

A pile above 4 is the ledger's floor alone -- the corpus draw reads the `inventions` slice's
interior piles, `{2: 7, 3: 1, 4: 2}`, for every imitative genre -- so a pile of 7 is a subject
certifying many strettos, not a draw. Asked whether such a pile should drift unbroken
(later strettos up to two bars late, the link after it lengthened) or split, **the operator ruled:
break into bursts.**

- **ONE CLAIM** (`pile_waves.within_claim`): no entry hands the span after it a whole claim or
  more. `entry_planner_spans._append_development_entries` asserts it on every entry it builds.
- **The waves** (`pile_waves.pile_waves`): the ledger's `far_point_pile` combinations, in the order
  `next_for` hands them out, folded with the builder's own `entry_overhang`. A wave CLOSES before
  the cell whose overhang would reach a claim; that cell opens the next wave, unslid. The first
  wave opens on the arrival statement (undelayed), so the waves sum to `pile_floor()`; a ledger
  owing no pile is `(1,)`. D/37: `[3, 2, 2]`, handing on 11/16, 7/8 and 15/16.
- **The layout**: every wave abuts; every wave but the last closes on a `MIN_EPISODE_BARS` link
  (undrawn -- the reservation pays exactly that); the last wave's last cell draws its link as
  before. `pile_opener = sum(waves) * entry_bars + len(waves) * MIN_EPISODE_BARS`, read by the
  reservation, the caps, the fit, the capacity (`pile_size_for`) and `_assert_fits`. The corpus
  surplus above the floor owes no combination and joins the LAST wave (`sized_waves`). Causes are
  untouched: the first `pile_size` cells are still the pile.
- **Inert** wherever the running overhang never reaches a claim: the pile is one wave and lays
  out byte-identically. D/37's far point grows from bars 17-25 to 17-29: 17 18 19 | link | 22 23 |
  link | 26 27 | link. The trace carries `waves=[...]` on the `L1 Development` line.

Not addressed by the waves alone, and recorded so it is not re-derived: inside a wave the slide is
still the running sum (Bach's own far-point pile in BWV 781 overlaps its pairs instead -- the next
leader over the previous follower -- which is the "pull the next section forward" the #0500 ruling
refused), and a pile of 7 is larger than any interior pile Bach wrote, because the ledger routes
every surplus certified offset to it.

**Blind Bob refused D/37 built with the waves alone (NOT FIT), and the operator agreed ("bob is
right").** Bob's worst fault was the pile itself: bars 17-29 circling in B minor, the top voice of
bars 18, 22 and 26 note-for-note identical, and the slid entries of bars 19-20 and 27-29 sounding a
sixteenth off the beat ("the ear loses the barline"). Two further rulings followed, 2026-09-28:

- **CAP AND SPREAD.** The pile holds at most Bach's interior size -- 4 entries, the arrival plus 3
  strettos (the `inventions` slice's interior maximum). The surplus strettos are still exhibited
  once each, at other development entries in other keys, so the devices travel instead of circling
  in one key.
- **ROUND UP TO THE BEAT.** When a stretto's follower runs past the barline, the next ENTRY waits
  until the next beat; the earlier leader carries its countersubject tail over the extra, so
  nothing goes silent and every entry starts on a beat.

**Built** (session decisions under the operator's unattended /goal, each recorded here; the three he was asked about
were RATIFIED 2026-09-29, *Rulings, 2026-09-29* at the end of this section):

- **The cap** is `max(pile_sizes_interior(brief.device_grammar))` -- 4 for `inventions`, the slice
  every imitative genre reads -- applied in `exhibition_ledger.build_ledger` (a REQUIRED argument,
  L031): the first `cap - 1` far-point combinations in build order stay (the mirrors first), the
  rest move to a new ledger station `travel`, ordinals untouched. `pile_floor`, the waves, the
  reservation and the capacity all read the capped pile unchanged.
- **The hosts** (`development_travel.travel_hosts`): a `trade`, `panel_end` or `panel_start` entry
  outside the far point's key area. The ruling's example "arrivals" is NOT taken: the documented
  structural-arrival rule (W2 §4.3 -- a stretto has no independent bass to plant an arrival's
  root) stands, and `treatment_for` asserts it. Key areas are offered middle-first in journey
  order, then the return, then home, one host per area per pass; inside an area a ground cell
  before a panel's departure. A SIXTH draw condition refuses a walk that cannot seat every
  travelling stretto; the chosen bars ride `DevelopmentPlan.travel_bars`, `station_for` maps them
  to `travel`, and StationHonoured refuses a travelling combination anywhere else.
- **The beat** is `theory.metre.beat_length`; `beat_ceiling` rounds. A DELAYED entry hands on its
  overhang rounded up to the beat and records the difference as `EntrySpec.carry`;
  `lead_line_with_continuation` holds cs1's last note that much longer (no note added, the follower
  silent, so nothing the certifier judged changes). An undelayed entry hands its exact overhang,
  and `entry_planner_spans` asserts every hand-off lands on a beat. `pile_waves` folds on the same
  rounded hand-off (`entry_handoff`, A007), closing a wave before any cell whose rounded hand-off
  would reach a claim, so the corpus surplus always joins the last wave on a beat.
- **Every span, not only entries** (session decision, 2026-09-28). As first built, an EPISODE after
  a delayed entry kept its exact `start_offset` (#0500), which the ruling did not name. Blind Bob
  then refused D/37 with the travelling stretto at bar 33 handing the bar-34 exchange panel 7/16:
  *"both voices slip a sixteenth ahead of the beat together; the pulse evaporates"* (bars 34-36,
  and more mildly after bar 13 and after the peroration at bar 44, the latter older than this
  work). A listener named it, so the rounding was extended to every span after a delayed entry:
  the episode opens on the beat and the leader carries the difference, exactly as for an entry.
  This moves every piece whose stretto hands an episode an off-beat overhang -- the peroration's
  dominant preparation included.
- **D/37 under all three**: pile `[arrival, 7/16, 1/4] | [1/2]` in bars 17-22 (the far point 8
  bars, where the waves alone gave 13); bar 19's entry opens on beat 3, bar 18's leader holding G5
  a sixteenth; the self strettos 3/8, 7/16 and 1/2 travel to bars 13 (A), 33 (E minor) and 40 (the
  D return); the peroration keeps 5/16 at bar 43; the exchange panels at 14 and 34 and the dominant
  preparation at 44 open on beat 3. 47 bars, 0 errors. Blind Bob, third read: still NOT FIT, but
  on faults this work does not touch -- the close (bars 46-47, no root-position V-I, the tonic on a
  weak beat), the countersubject's sour C natural in bar 2, the episodes' one-voice tapping, the
  leaps at bars 4, 8 and 43. The pile fell from his first fault ("twelve bars go nowhere") to a
  medium one (the second wave restates the first's shape in B minor), the lost pulse at 34-36 is
  gone, and he named the travelling and piled strettos among what the notes earn.
- **The close, fixed 2026-09-29** (not this section's work; recorded here because D/37's fault list
  lives here). D/37 and A/1005 closed on BWV 604's two-voice reduction, a chorale tune over a pedal
  with no V-I in its two lines; the imitative Form's close now refuses such a frame
  (`cadence/finals_clausula.py`, cadence_redesign.md §11 "The authentic frame"), and D/37 closes on
  BWV 1066's frame: V7-V6-I-IV-V over A2-D2, tonic on the downbeat of bar 47. Blind Bob, fourth read:
  still NOT FIT, the close now among what the notes earn ("a correct clausula"). His remaining faults,
  all in bars the close did not move: the tapping episodes (5-12, 21, 28-32, 38-39, a third of the
  piece), bar 2's countersubject C natural, the B-minor circle (bar 22 = bar 18), and two he named
  for the first time -- bar 35's left hand leaping in parallel tenths (F#2/A3, E2/G3, C2/E3), and
  the peroration stretto stalling at bar 44 beats 1-3 on an unprepared B-minor sonority. The same
  screen's other reads name, in their own bodies: A/1017, both hands syncopating a sixteenth off the
  beat together at bars 7, 13-14, 22, 33-34 and 37-38 (a delayed module with no voice keeping the
  beat); A/1005, bar 8's follower doubling the leader at the octave one sixteenth late, and a hollow
  octave-doubled summit at bars 14 and 38.
- **The cost, measured**: the eight 1-bar duetto prizes that owe a surplus (`prize_C_42_09`,
  `_C_10_20`, `_C_21_16`, `_Am_2_31`, `_Am_2_53`, `_Am_42_57`, `_Am_70_82`, `_Am_82_02`; 8 of 306)
  already refuse many seeds -- seeds 1005 and 1007 refuse on the old tree and the new alike. Over
  seeds 1003-1007 they went from 23 produced / 17 refused to 21 / 19, and at seed 1002 five of
  them now refuse where the old tree composed. Every such refusal is the conditioned draw's, and
  the tally names the cause: `development_spread.panel_caps` counts a key area's panel SEATS in
  `minimum`-bar panels while the drawn exchange panels run longer, so the smaller far-point opener
  (8 bars, not 9) raised the far point's cap to one panel, the divisor rule put one there, and no
  drawn panel fits beside the pile. The optimistic seat is the draw's standing behaviour, older
  than this work; making it read the drawn spans would move the quotas of most pieces, so it is
  recorded here and not changed.
- **The bar-2 countersubject, fixed 2026-09-29** (recorded here with D/37's other faults). Against the tonal answer
  (A A D D F# F# C# C# | C# A, the subject's A A answered at the fourth) the countersubject B G F# D F# B -- a third
  down then a step, at every subject statement -- sounded F#5 C5 C#5 A4 C#5 F#5: each note took the answer's step at
  its ONSET, and the G, attacked on the half-beat under the mutated A but held through beat 2 against the unmutated
  F#3, took the exact fourth, C natural (a V7/IV), reached by the tritone F#-C and left by the chromatic C-C#. Now a
  note takes the fourth only when attacked under a fourth run AND stressed there (its metrically strongest sounding
  point); every other note takes the fifth (`counterpoint.answer_countersubject`). Bar 2 is F#5 D5 C#5 A4 C#5 F#5.
  The rule moves a note only OUT of the fourth: a first build that also pulled a note attacked at the fifth INTO the
  fourth gave invention A/1013 an `unwarranted_chromatic` (D natural in an E-major slot -- the planner keys harmony at
  the onset, #0436), and was withdrawn at that follow-on fault. Bach, read 2026-09-29 over the 24 tonal answers of the
  inventions, sinfonias and WTC fugues: the nearest case, BWV 847 (a one-eighth mid-subject run), keeps its
  countersubject at the fifth in both later statements; his one regular note held across a run's edge (BWV 863) takes
  the prevailing step; under a fourth run his line sounds none of 68 notes outside both keys and crosses the 35 step
  changes by no chromatic semitone and no tritone. Cost, measured on the committed frames (the gate unchanged): the
  duetto frame's second entry moves in 93 of its 366 tonal rows and 7 more rows are refused as not answer-clean (the
  line frame: 5 of 322, none refused; the 2-bar frames 200 of 365 / 15 and 22 of 332 / 1). Over duetti and inventions
  1000-1019 and D/37, three pieces move: D/37 and duetto D/1016 one note each (both a C natural become D), and duetto
  D/1012 redraws its subject (`prize_C_40_166` is refused), 0 errors. The operator approved D/37 with the fix
  (2026-09-29; he stopped the blind Bob read and released it himself). **Left, measured, for a ruling** [RULED
  2026-09-29, *"Stay in the home key"*: *Rulings, 2026-09-29* below]**:** a note wholly
  under a fourth run still takes the EXACT fourth (#0436), which above a major subdominant is the lowered seventh (in
  minor the lowered second or raised third), a note Bach never sounds there; the duetto frame still carries such a
  note in 13 tonal rows (24 before) and a transport-made augmented or diminished interval in 50 (53 before). Two ways
  to close them were built in simulation and set aside: spelling the note as the home key's own fourth (keeps the 3rd
  a 3rd, but amends #0436's ruled exactness for rows no listener has named) and trying the fourth, then the fifth (a
  fallback, forbidden). **At 24-25** [a first build STOPPED 2026-09-29, *The 24-25 seam* below; BUILT 2026-09-30 as one law, *The entry seam* below]**:** the
  F#5-C5 tritone there is a different root -- the episode of bars 23-24 has no free tail, so its last certified
  arpeggio ends on the figure's top (F#5) rather than walking into the countersubject's opening C5 (#0435 directs only
  a free tail at the next entry's first pitch).
- **Rulings, 2026-09-29** (operator, in chat).
  - **"Ratify all three"**: the session's three /goal decisions above are his. (1) The beat rounding reaches the
    EPISODE after a delayed entry, not only the entry (*Every span, not only entries*; the landing's screen moved 34
    of 40 duetto seeds 1000-1039). (2) A travelling stretto never hosts on a key arrival: W2 §4.3's
    structural-arrival rule is kept (*The hosts*). (3) The yield cost is recorded, not fixed: the 8 duetto prizes (of
    306) that owe a surplus lose seeds, because `development_spread.panel_caps` counts optimistic panel seats (*The
    cost, measured*).
  - **The exact-fourth residue: *"Stay in the home key"*.** A countersubject note wholly under a fourth run shifts a
    fourth but takes the home key's own scale step -- the first of the two ways set aside above. It amends #0436's
    exactness for countersubject notes only. BUILT 2026-09-29 (*The exact fourth, built* below).
  - **The authentic-frame close gate governs the invention and the duetto only** (*"Invention + duetto"*, answering
    whether the 2-voice preludes and the praeludium should get it: they do not). Already recorded as ruled in
    cadence_redesign.md §11 "The authentic frame" (*Scope, ruled*), `unified_close.md` and `cadence_planner.md`.
  - **The BWV 883/893 key: *"Fix source now, rebuild after K10"*** (built below, *The WTC keys*).
- **The exact fourth, built 2026-09-29** (the ruling above). A countersubject note that takes the FOURTH against a tonal
  answer moves a diatonic fourth and sounds the home key's own scale step there, unaltered
  (`counterpoint.answer_transposition.countersubject_alterations`); a note at the fifth keeps the exact fifth, and the
  answer itself keeps #0436's exact transposition. Decision, named: "the home key's own scale step" is the step with NO
  alteration, not the note's own alteration carried over. In minor the two differ, and only the first stays in the home
  key: the raised seventh carried over a diatonic fourth is the raised THIRD (G#-C# in A minor), which the ruling's own
  residue names, and a raised sixth becomes a raised second (F#-B#). So the cure reaches 20 duetto-frame rows the "13
  rows" count did not: that count was notes outside BOTH keys, and C# lies in E minor's raised sixth. Measured on the
  committed frames: the duetto frame's second entry moves in 33 of its 366 tonal rows (11 major, 22 minor), none
  refused; the line frame 45 of 322, none refused; the 2-bar frames 64 of 365 / 69 of 332, with 1 and 4 A-minor rows
  newly refused as not answer-clean (a home-key C against the answer's C# a sixteenth later, or an unprepared B over A);
  the 3-voice frames 16 of 226 and 15 of 111. After it, 0 duetto-frame rows sound a note under a fourth run outside the
  home key (33 before) or outside both keys (13 before); transport-made altered intervals at a run's edge fall from 50
  rows to 45 (line frame 54 to 44) -- that residue is not what the ruling addresses and stays. D/37 does not move (its
  countersubject takes the fifth throughout since the bar-2 fix). Over duetti and inventions 1000-1019 one piece moves,
  as predicted: invention D/1016 bar 2, the countersubject's C5 becomes C#5 (B C# D C# over the answer's D C# D, where
  the C natural sounded a false relation with the C#3 a sixteenth before). The same seeds in D minor (a screen of its
  own, the default affect drawing only major): invention Dm/1012 bar 2, D#4 becomes E4 (F4 E4 D4), and no piece
  redraws its subject. #0436's record carries the amendment. **Blind Bob, 2026-09-29** (four isolated reads, runbook
  §5, each moved piece beside its pre-change self under one prompt): D/1016 before, *"NOT FIT, narrowly"*, fault 8
  *"Bar 2: the C natural sounds like a wrong note"*; after, the C-natural fault is GONE, bar 2 drawing only an older
  remark (the left hand's tonal answer loses the subject's opening leap, five D3s in nine notes). Dm/1012 before and
  after: the same top faults both times and no new one. The supervisor judged the change RELEASED (the named fault
  gone, nothing new above the old top fault, nothing credited lost). Bob's other faults in these two pieces are
  PRE-EXISTING, not this change's: D/1016's hands landing on the same note every beat (bars 19-26), a dead stop at
  30, and bass-less returns at 28, 32 and 38; Dm/1012's octave-doubled sequence (21-23), idling (9-11, 29-30), the
  stretto collision at 28 beat 4.5, and bar 2's right-hand lurch (the tritone E4-Bb3 and the augmented fifth
  C4-G#4), named in both reads.
- **The 24-25 seam: a first build, STOPPED 2026-09-29 on a follow-on fault, and reverted.** The root is wider than
  D/37: since #0499 every planned episode ends in a directed free tail, and it is EMPTY when the statements fill the gap
  exactly -- 297 of the 335 episodes of the 41-piece screen (duetti and inventions 1000-1019 plus D/37). There the last
  repetition abuts the next stamp, and nothing looks across that seam at the melody: the arpeggio carrier's register
  band is interpolated toward the departure pitch, not its final note, and the certified paths seat the ranker's first
  candidate that clears their gates, none of which reads the melody into the next stamp.

  *Built:* a module `episode.render_seam_melody`, read by the certified paths' shared seam gate
  (`render_certified_exchange._clears_seams`, since folded into `render_certified_seams.seam_faults`): at the last repetition of an exactly-filled episode (read by time,
  `rep_onset + statement_span >= episode_end`), no voice may enter the next stamp by an EXPOSED TRITONE (#0062/#0063:
  six semitones its next note does not leave by step) or a FALLING AUGMENTED SECOND (L007; Bob's "the D# points at E
  and is then dropped ... ugly"), each note spelled off its own degree and key; the driver handed each episode the next
  stamp's first two SOUNDED notes per voice. The falling second was in the rule because D/37's next-ranked candidate
  closed D#5-C5, predicted from the candidate lists (a probe over every abutting last repetition, selection untouched)
  before the build. *Confirmed as predicted* on the screen: 4 of 41 pieces moved, each in one episode's last
  repetition, 0 errors -- D/37 bar 24 closing B4 into C5 (was F#5), duetto C/1015 bar 22, A/1018 bar 14 (every
  certified exchange refused, falling through to the plain arpeggio), F/1002 bar 17; afterwards the 670 episode-end
  seams held no exposed tritone.

  *The stop.* The same seeds in D minor (a reach screen of its own; the default affect draws only major) moved 9 of 35
  pieces at one seam each, and two replacements leap a SEVENTH into the stamp: invention Dm/1019 bar 17, the upper
  voice F4-B4-G#4 (an exposed tritone) became C4-B4-G#4 (a major seventh up, left by a leap), and duetto Dm/1000 bar
  36, the bass C#3-Bb3 (a falling augmented second) became the upper voice C6-D5 (a minor seventh down). A fix that
  spawns a new fault is a hard stop: the design is wrong, and the reason is its shape. A gate that REFUSES named
  intervals hands the seam to the ranker's next candidate, and the ranker knows nothing of the seam, so it can land on
  any other bad leap -- blacklisting the seventh next would be the whack-a-mole the method forbids. The whole build is
  reverted, and nothing of it is on master; this record is what keeps it from being re-derived.

  *The next attempt's design, not built:* a POSITIVE law at that seam, complete by construction -- each voice enters
  the next stamp by a repeat, a step, or a consonant leap (third, fourth, fifth, sixth, octave), and by a dissonant leap
  (tritone, seventh, beyond the octave) only where the stamp's next note resolves it by step; a falling augmented
  second never. First measure Bach's own episode-to-entry junctions in the inventions and duetti (the interval each
  entering voice takes, and the exceptions) so the law is the corpus's, then predict with the same probe which
  repetitions change and which fall through to the joint path (whose seam this law does not reach), and confirm with
  one screen in major AND minor. D/37 bars 24-25 stay as approved until then. [Measured and built 2026-09-30: *The
  entry seam* below.]
- **Found and recorded, not changed: the #0008 end-seam contract is dormant.** `_RepFrame.has_free_tail` is the PLAN's
  flag, and #0499 set it on every planned episode, so every "last repetition, no free tail" branch -- the D013 parallel
  veto against the next stamp's opening (`render_repetition_boundary._cross_rep_boundary`), the follower's end-seam
  knots and the pedal seam tail (`render_repetition_lines`), the underfill guard -- has not fired for a planned episode
  since 2026-09-21, including the 297 exactly-filled ones. Restoring it is a one-line change, but it re-gates the last
  repetition of nearly every episode of every piece composed and approved since (39 of the 41 screen pieces hold one),
  so it is a decision with its own screen and reads, not a side-fix of this seam. **Ruled 2026-09-29: *"Fold into the
  seam redesign"*.** The dormant parallel veto is NOT re-enabled on its own: it becomes part of ONE entry-seam rule,
  measured on Bach, which is the next seam work (*The next attempt's design* above) -- the parallels into the next
  stamp and the melody into it, judged together at the last repetition of an exactly-filled episode. That rule reads
  the time itself, as the stopped build did, rather than this flag. BUILT 2026-09-30 (*The entry seam* below).
- **The entry seam: ONE law, measured on Bach, built (2026-09-30, lane `s/entry-seam`).** *The next attempt's design*
  above, with #0008 folded in as ruled. Measurement, law and prediction were written here before the confirming screen.

  *Measured* (`tools/research/mine_entry_seam.py`, core `analysis/form/entry_seam_read.py`, written to
  `data/mined/{inventions,duetti,sinfonias}/entry_seam.yaml`). At every join where a corpus `tTheme` episode row ends and
  an entry row begins: each voice's move from its last note before the join into its first note of the entry, classed
  by the LAW'S OWN classifier (`counterpoint.entry_seam_law.join_move`, so the measurement tests the law as written),
  both pitches spelled sharp-only in the arrival bar's `tKeyArea` key; and every pair that attacks together at the join,
  judged for parallel perfects (a voice holding across the join makes the next vertical oblique). Two populations,
  `analysis.form.entry_population`'s: `exact` (head, answer, ritornello, exact subject restatement) and `all` (plus the
  contour restatements).

  | population | joins | moves lawful | step | consonant leap | repeat | dissonant leap left by step | parallel perfects |
  |---|---|---|---|---|---|---|---|
  | inventions + duetti, exact | 47 | 89/90 | 64 | 14 | 4 | 7 | 0/36 |
  | inventions + duetti, all | 129 | 249/254 | 156 | 73 | 9 | 11 | 0/89 |
  | sinfonias (3-voice control), exact | 15 | 43/43 | 21 | 16 | 4 | 2 | 0/15 |
  | sinfonias, all | 63 | 179/186 | 94 | 66 | 15 | 5 | 0/71 |

  By kind it does not move: in the exact 2-voice population a join out of a detected sequence is 24/24 lawful, one out
  of free writing 65/66; the ENTERING voice is 43/43 (29 steps), the CONTINUING voice (the one that takes the
  countersubject, D/37's case) 46/47 (35 steps). **Counterexamples, every one named.** Exact: BWV 780 bar 5, the
  continuing upper voice E4 up a diminished fourth to A-flat4, left by a leap to F5. The `all` population adds BWV 781
  bar 30 (a contour entry: the bass D3 down a seventh to E2, then up the octave -- an octave-displaced step) and three
  the SPELLING makes: BWV 785 bar 20, 804 bar 32 and 805 bar 85 read as augmented seconds, but each is a LOWERED note
  Bach writes (A-flat in G minor, F natural in G major) which the sharp-only reading spells as a raised one (G#, E#); in
  Bach's letters each is a minor third. So no augmented second enters a Bach entry, and no parallel perfect crosses a
  join in any slice or population. The sinfonias' `all` exceptions are compound leaps and BWV 791's leaping bass (bars 8
  and 37). #0435's older reading agrees from the other side: the continuing voice steps into 296 lower-led development
  entries at a median of 2 semitones (`episode_renderer_v2.md`, the end seam's positive half).

  *The law* (`counterpoint.entry_seam_law`), stated as what is ALLOWED, a spine and four partners. Each voice moves from
  its last episode note into the stamp by a STEP (the spine, 64/90), or by a consonant leap (a third, fourth, fifth,
  sixth or octave BY ITS LETTERS -- an augmented or diminished one is not consonant), a repeat into an opening that then
  MOVES, or a dissonant leap (a tritone, a seventh, an altered third or sixth, anything beyond the octave) that the
  stamp's next note in that voice leaves by step. Never an augmented second, and never a repeat into an opening that
  repeats its first note (the joint condition, added 2026-09-30 on Bob's D/37 read: *Bob's first reads* below). The
  pair: the episode's closing vertical does not move into the stamp's
  opening vertical by parallel perfects (D013's own `is_parallel_perfect_pair`). Both pitches of a move are spelled in
  ONE key, the ARRIVAL's: the seam is where the key changes, and D/37's next-ranked candidate (D#5 raised in B minor's
  V/iv, into C5 in E minor) is an augmented second only in E minor's letters. Bach: 89/90 exact, 0/36 parallels. It is
  complete by construction: a candidate it admits is lawful whatever it sounds, so it cannot hand the seam to a seventh
  the way the stopped refusal gate did. Must-reject and must-accept fixtures: `tests/entry_seam_law_test.py` (D/37's
  tritone, the falling augmented second, the stopped build's two sevenths, a thirteenth into a repeat, a diminished
  fourth left by leap, D/37 bar 42's repeat into a repeated head, parallel octaves; the spine, every partner, a repeat
  into a moving opening (BWV 802 bar 19), a step and a leap into a repeated head, Bach's own resolved seventh, oblique
  and contrary perfects).

  *Where it acts* (session decisions, named). **Timing:** `render_entry_seam.abuts_next_stamp` -- the last repetition
  whose SCHEDULED span reaches the episode's end (an augment counts two spans, as the underfill guard reads it), never
  the plan's `has_free_tail`. **The arrival:** the driver hands each episode the next stamp's opening per voice -- its
  first two sounded pitches and the first's own `local_key` (`driver_spans.stamp_openings`, read off the rendered stamp
  as the #0008 verticals are); the parallel half reads the #0008 contract's own opening vertical (`next_seam`).
  **What sounds:** a candidate's last note is judged through the speller's own raise (`spell_line`, a note with no
  successor raised where its slot raises it). **The certified carriers** (the scheduled interval exchange, the compound
  and plain arpeggio carriers, the D3 exchange): their shared seam gate `_clears_seams` admits only a candidate the law
  admits, so each carrier seats its first ranked LAWFUL candidate and a carrier with none declines to the next in the
  existing order -- the law is one more gate of the same shape as the chord-statement and cross-rep gates.
  *(Corrected by the operator ruling of 2026-10-07: the law RANKS, it never gates. The carriers' shared seam faults,
  `render_certified_seams.seam_faults`, add an `ENTRY_SEAM_KIND` fault for a candidate the law refuses
  (`render_entry_seam.hands_over_lawfully`), which ranks it below every other fault; each carrier seats its best-ranked
  candidate, lawful where one exists. `_clears_seams` is gone.)* **Never a
  degrade:** where no carrier has a lawful candidate, the carriers seat as they would with no stamp to enter (a trace
  line names the seam); a rep is never handed to the joint solve for a seam, because the joint solve's leader is pinned
  by its skeleton and could not repair it either (the probe below: the joint path found a lawful final vertical at 2 of
  the 13 unlawful seams it realises). **The joint solve:** its termination prefers a final vertical the law admits
  (`entry_seam_boundary`, the `PairBoundary` the #0008 contract used, now carrying the law), in #0023's own tier order.
  **Not reached:** the dominant-pedal path (the leader solved alone over a held pedal; the one lever there is declining
  the pedal, which #0465's *"the hold owns the whole stretch"* forbids), and the directed free tail, which keeps #0435's
  positive half and its #0008 targets. **#0008 folded:** the dormant end-side branches that read `has_free_tail` (the
  last-rep boundary, the follower's end-seam knot, the pedal seam tail) are deleted; their parallel veto is the law's
  parallel half, judged by time. A stamp of either kind abutting an episode (an entry or a cadence) is judged, as #0008
  judged both; Bach was measured at entries.

  *Predicted before the confirming screen* (a candidate-list probe, selection untouched: every abutting repetition's
  ranked candidates on every carrier with the existing gates' verdict and the law's, and the joint solve's final layer
  with the law's pick beside the chosen one; its notes byte-identical to master's, checked on four pieces). On master
  `18a3f9824` (after the imitative-errors and Dm/1030-crossing lanes; the same probe on `1f2bd51e9` gave the same
  counts, one baseline bass note apart), duetti and inventions, seeds 1000-1019, keys D, D minor and A minor, plus D/37
  (121 composes, 109 composing; the 12 refusals are the plan's own and older): **703 abutting repetitions, 591 already lawful (84%)**. The law changes **89 of them in 57
  pieces**: 27 scheduled interval exchanges hand the rep to the plain arpeggio carrier, 26 keep the exchange on another
  candidate, 16 arpeggio and 16 compound reps take another candidate of their own carrier, 1 compound rep goes to the
  arpeggio and 1 arpeggio rep to the D3 exchange, and 2 joint-solve reps take a lawful final vertical. **23 stay
  unlawful**: 11 joint-solve reps with no lawful final state, 9 carrier reps with no lawful candidate on any carrier, 3
  on the pedal path -- nearly all a REGISTER gap, the stamp opening a voice more than an octave from where the episode
  holds it (duetto D/1000 bar 29: the bass D2 into the stamp's G4). That gap is the plan's (the stamp's seat against
  the episode's band), not the seam's, and is recorded, not chased. By screen: duetto D 13 pieces, D minor 13, A minor
  10; invention D 5, D minor 10, A minor 5; D/37. **D/37 moves at three seams**, each predicted to the note: bar 16, the
  scheduled exchange's bass C#3 up a seventh into the pile's B3 B3 (all 7 exchange candidates unlawful) becomes the
  plain arpeggio closing F#5/F#3; bar 24, the listener-named F#5 into C5 becomes B4 into C5 (the arpeggio's third
  candidate, the bass B2 into E3); bar 42, the exchange's bass F#2 up a thirteenth into D4 D4 becomes the arpeggio
  closing D5/D4, both voices repeating into the stamp's D5/D4. Predicted: no new checker error (every admitted
  candidate passes the same certified gates), notes moved only inside the 89 repetitions.

  *Confirmed, the first build* (ONE screen, the same 121 composes with the law on, master `18a3f9824`): **as predicted, to the rep.** 57
  pieces moved, every one of the 89 predicted repetitions moved, and no note moved outside a predicted repetition; the
  other 52 composing pieces are byte-identical, and the same 12 seeds refuse. **514 of 77,548 notes moved (0.66%)**;
  per moved piece 0.2% to 3.0% (median 1.2%), D/37 24 of 793 (3.0%). E011's bar does not bind: the seam is a
  listener-named fault. **E010: no error moved** -- every screened piece's error count is unchanged (106 carry none;
  three carry one older `literal_repeat` each, before and after: duetto A minor/1014, D/1006, invention A minor/1014).
  Warnings across the screen: `parallel_perfect` 41 -> 27 (the law's parallel half), `beat_octaves` 412 -> 410,
  `chord_not_stated` 502 -> 501, and `metric_parallels` 609 -> 618. That last is recorded, not a new fault class: the
  carriers' gates do not price metric parallels anywhere (the beat-parallels lane's C2, analysed and not built), so a
  replacement candidate carries them at the carriers' own rate (5.6 per piece). Of the 10 added, 2 are the metric
  shadow of a D013 parallel the law removed (duetto D/1004 bar 9: E4/E2 into A4/A2 now passes through G#4; invention A
  minor/1015 bar 30), 2 sit where a beat octave was removed (invention D minor/1015 bars 15-16), and 6 are new. **Bob** reads D/37 and
  three moved pieces, each beside its before under one prompt: duetto D minor/1000 (the scheduled exchange's last rep
  handed to the arpeggio, whose upper voice now leaps C6 down a seventh into D5 and steps on to E5 -- the stopped
  build's second "follow-on", which the measured law admits as Bach does 7 times in 90), invention D minor/1019 bar 17
  (the stopped build's other case: F4 into B4 and D4 down a seventh, both left by leap, now D4 up a sixth and G3 down a
  third) and duetto D/1007 (two exchange hand-offs, bars 23 and 34, and one new metric octave at bar 23).
  *Bob's first reads, and the amendment (2026-09-30).* Eight isolated blind reads under one prompt, each moved piece
  beside its master self. FIXED, in his words: invention D minor/1019 before, *"the ugliest approach to a cadence in
  the piece"* (bar 17 into 18, F4 a tritone up to B4), after, *"the one passage with real direction ... then a clean
  cadence"*; duetto D/1007 before, *"the right hand drops a major seventh (B5 to C5)"* at 23-24 and again at 34-35,
  after, no drop named, only the predicted metric octave at bar 23; duetto D minor/1000 before, *"the bass C#3 drops an
  augmented second to B-flat2"* at 36-37, after, gone, the new C6-D5 seventh named at medium confidence and *"barely
  noticed"*. The FOLLOW-ON FAULT, D/37 after, his fault 3 of 4: *"Bar 42 into 43: the left hand plays D4 D4 and then its
  entry begins D4 D4, so four D4s sound in a row and the entry cannot be heard to begin"* -- this law's bar-42 choice,
  both voices REPEATING into a stamp whose subject itself opens with a repeated note. Neither D/37 read names bar 24-25
  either way. A follow-on fault means the design was wrong, so the partner was re-measured, not tweaked.

  *Measured* (the same tool, `entry_seam.yaml` re-mined): in the inventions and duetti NO voice's opening at any join
  repeats its first note (0 of 254 moves), and every repeat into an entry, 9 of 9 (exact 4 of 4), enters an opening
  that moves (BWV 802 bar 19, E4 into E4 F#4). In the sinfonias seven openings repeat their first note; one is entered
  by a repeat (BWV 801 bar 20, a contour entry, E4 into E4 E4), the others by a step, a consonant leap or a dissonant leap; the
  sinfonias' repeats enter a moving opening 14 of 15 times. So the partner is JOINT: **a repeat is lawful only into an
  opening that then moves** (`REPEAT_INTO_REPEAT`, never lawful), n/n 13/13 in the two-voice slices, 14/15 in the
  control (sinfonias `all` now 179/186). The engine's library subjects open on a repeated note far more than Bach's do
  (D/37's A A D D F# F#), which is why the partner Bach never needed the condition for bit here.

  *Predicted before the second confirming screen* (the probe re-run on master, byte-identical to master): against master,
  **93 abutting repetitions change in 58 pieces** (46 to the arpeggio carrier, 27 to another exchange candidate, 17 to
  another compound candidate, 2 joint, 1 D3 exchange); 560 of 703 already lawful. Against the first build, 17
  repetitions differ: 9 NEW changes, master's own repeats into a repeated head that a lawful candidate now replaces
  (duetto A minor/1002 bar 44, A minor/1007 bar 8, A minor/1015 bars 13 and 36, A minor/1018 bar 5, D/1009 bar 17,
  D/1015 bar 47, D minor/1007 bar 14, D minor/1014 bar 27); 5 of the first build's changes WITHDRAWN, because every
  lawful candidate there was a repeat into a repeated head, so the carriers seat as on master (**D/37 bar 42 keeps its
  exchange**, as the operator approved it; duetto D/1009 bar 21, A minor/1015 bar 8, D minor/1015 bars 8 and 18); and 3
  take another candidate (A minor/1015 bar 47, D minor/1011 bar 40, D minor/1018 bar 5). D/37 moves at bars 16 and 24
  only. **50 stay unlawful**, 33 with no lawful carrier candidate: 22 of those are master's own repeats into a repeated
  head, and the carriers cannot avoid them because the arpeggio band is AIMED at the next entry's first pitch
  (`render_certified_arpeggio._register_frame`, #0518: the carrier lands where the entry opens) -- with a repeated-note
  head every candidate lands on it. That is a systematic source, the carrier's register design, recorded here and not
  chased in this lane.

  *Confirmed, the amended law* (ONE screen, the same 121 composes): **as predicted, to the rep** -- all 93 predicted
  repetitions moved and no note moved outside them; 58 pieces moved, the other 51 composing pieces byte-identical to
  master, the same 12 seeds refusing. **532 of 77,548 notes moved (0.69%)**, per moved piece 0.2% to 3.0% (median 1.2%);
  against the first build, 12 pieces and 92 notes differ. D/37 moves 15 of 793 notes (1.9%), at bars 16 and 24 only;
  bars 41-43 are master's note for note. E010: no piece's error count changed (the same three older `literal_repeat`
  errors). Warnings across the screen: `parallel_perfect` 41 -> 27, `beat_octaves` 412 -> 411, `chord_not_stated` 502
  -> 501, `metric_parallels` 609 -> 618.

  *Bob's D/37 pair, the amended law, RELEASED 2026-09-30* (master beside the amended piece, two isolated blind reads
  under one prompt). **Bars 24-25**: master names *"the RH leaps a tritone, F#5 -> C5, into the E minor entry"*; the
  amended read does not -- the listener-named fault this lane was opened for is gone. **Bar 42**: round one's *"four
  D4s in a row"* is gone; nothing at 42-43 beyond the older stretto limp at 43. **Bar 16 is a TRADE, not a gain**:
  master, *"the bass leaps a tritone, G#3 -> D3 ... the peak note C#6 is doubled by C#3 in the bass, which sounds hollow
  at the climax"* (low-medium); amended, *"Bar 16 makes it worse. The climb to a syncopated A#5 (beat 3.75) is dropped:
  A#5 goes to F#5 and then G5, and the B appears only in the bass"*, filed inside his *"structural arrivals land blurred
  (17, 25, 37)"*, which master also lists (*"Bar 17: B minor arrives on G5 over B3"*). Both reads' top faults are the
  same older classes (inert episodes 5-7, 10-12, 26-32; stretti a semiquaver off the beat; bar 22 = bar 18), no new
  fault above them. Round one's other pairs stand as improvements (invention D minor/1019 bars 17-18, duetto D/1007
  bars 23-24 and 34-35, duetto D minor/1000 bars 36-37).

  **A noted limit, for the next seam work (not built, no recompose in this lane):** the law judges each voice's move
  INTO the stamp -- the last note to the first two -- and not what the last notes before the seam were doing. At D/37
  bar 16 the chosen arpeggio is lawful at the seam (F#5 into G5 by step) yet abandons the line's own goal: the rising
  climb to a syncopated A#5, the leading tone of the B-minor arrival, is cut off and falls back to F#5, so the leading
  tone never resolves in its own voice and the tonic B arrives only in the bass. The law cannot see a leading tone's
  resolution (or any approach the episode set up before its last note); a future rule that reads the approach -- a
  leading tone sounded in the last beat must reach its tonic in the same voice, or at least not be abandoned for a
  lawful but goal-less candidate -- would have to measure that on Bach first, as this one did.

- **Found while screening, recorded elsewhere:** the D-minor screen surfaced an older error class, the minor close's
  `unwarranted_chromatic` in 14 of 35 pieces, present before this lane's close work (cadence_redesign.md §11).
- **The WTC keys, corrected at source 2026-09-29** (not a D/37 fault; found by the bar-2 work). The catalogue divides
  every WTC pair into a prelude and a fugue with no key of its own, so each movement took its source's key-signature
  byte, whose mode flag those files leave at zero. `tMovement.key` reads the relative major for BWV 883 (A for F#
  minor, both movements), 893 (D for B minor, the fugue), 879 (G for E minor, the prelude), 881 (A-flat for F minor,
  the prelude), and 872's fugue reads D-flat for C# major. Every movement record of those five works in
  `bach_catalogue.yaml` now carries its work's key (the #0475 precedent; must-accept and must-reject in
  `tests/corpus/canonical_plan_key_test.py`). The DB changes only on a rebuild; by his ruling it came after K10, and
  the rebuild and the re-mines it forces are recorded in `data/mined/_readme.md`, *The 2026-09-29 re-mine*
  (`tonal_answer.yaml` relabels BWV 883's and 893's fugue degrees; the pipeline slices, `preludes` included, read the
  work key and move by stamp alone). Scoped to the five works whose preferred reading contradicts the catalogue: keying
  all 96 WTC movements would also give a key to the ones that read none today, which moves populations at the re-mine.
- **Left, analysed 2026-09-29, not built** (D/37's remaining Bob faults, each outside what this lane could predict and
  build canonically):
  - *Bars 17-24's B-minor circle (bar 22 = bar 18).* The pile's cells alternate leaders (17 v1, 18 v0, 19 v1, 22 v0),
    so the second wave's cell has bar 18's leader, key and octave, and a mirror stretto's leader states the subject
    itself: the top line repeats note for note. Cure candidates, each a pile-layout decision under the 2026-09-28
    rulings: the second wave's leader in the other octave, or the surplus wave travelling out of the far point's key
    as the capped strettos do.
  - *Bar 35's left hand in parallel tenths by leap (F#2/A3, E2/G3, C2/E3).* Device D, the pseudo-third voice
    (`episode.pseudo_third`) over the 10th exchange of bars 34-36: the lower line doubled a diatonic TENTH above as a
    double-stop in its own hand. Its gates (coincidence, compass, no parallel perfect, at most 3 beats) test neither
    the hand's span nor the line's motion, so the left hand stretches tenths while the bass leaps. The tenth is the
    operator's registration (2026-08-24, a bare third inaudible); a stepwise gate would drop only C2/E3, and Bob named
    all three, so the cure is a registration ruling (the double in the other hand, or no double over a leaping bass).
  - *Bar 44's stalled stretto.* The peroration stretto (delay 5/16) hands the dominant preparation a half-bar overhang;
    by the beat rounding the prep opens on beat 3 and the leader carries D5, so beats 1-2 sound the entry's tail D-F#-B
    against a grid that plans the prep's V/V from the bar line (the checker's two `chord_not_stated` warnings at bar 44).
    The grid gives an entry's overhang no chord of its own. Cure: plan the overhang span under the entry's closing
    harmony and start the V/V where the episode opens -- harmonic-planner work that moves every piece whose stretto
    hands the prep an overhang.
- **RULED 2026-10-02 (relayed) and BUILT: the pile and bar 44** (lane D). (1) The pile's second wave is led by the
  OTHER voice, accepting the break in the alternation (`entry_planner_spans.development_leads`: a `pile` cause not
  abutting the entry before it opens a later wave): bar 22 is now led by the left hand, the inversion in the right,
  and no longer restates bar 18. (2) The final stretto prefers a delay whose overhang ends on a beat
  (`exhibition_ledger._peroration_offset`, the best-ranked such offset, else the best): D/37's peroration enters at
  1/2, its overhang ends on beat 3 and no carry is held; 5/16 travels (bar 13) in its place. Moved bars 13-14, 20-24,
  33-34, 40-41, 43-44; 0 errors. Blind Bob (paired): the ruled version better -- bar 22 "turns the voices round ...
  gives the lower hand its turn", bars 43-44 clean where the approved crowded bar 44; its costs a lopsided snap
  rhythm at bar 14 (the 5/16 stretto travelling there) and a cramped bar 24. Bar 44's V/V `chord_not_stated` stays
  (beats 1-2 still sound the entry's B minor; the grid's overhang harmony is unchanged). Render delivered for his
  ear before it replaces the approved version. Bar 35 remains his.
- **His ear, 2026-09-30: D/37 APPROVED again with the entry-seam changes.** Rendered from master `d130254e9`
  (`d:\downloads\serenda\duetto_D_37\`; 47 bars, 792 notes, 0 errors): bar 24 now steps B4 into the countersubject's
  C5, bar 42 keeps its exchange (= master before the law), bar 16 is the recorded trade. His word, in chat:
  *"D/37 approved"*. The piece he approved on 2026-09-29 is superseded by this one as the taste baseline.
- **His ear, 2026-10-06: the 2026-10-02 rulings version heard and kept** ("Heard, keep it"): it is the taste baseline.
  On master `9c1b451c7` D/37 composes 47 bars, 787 notes, 0 errors, 15 warnings (M3's pin scope moved it, 2026-10-02).
- **RULED 2026-10-06: bar 35 -- no double over a leap** (his answer to the registration question: "No double over a
  leap"). Device D keeps a double only where its HEAD -- the real lower-line note it doubles, in its own part -- is
  reached AND left by at most a step (a second, 2 semitones; a repeated pitch is no leap; a voice's first or last note
  has no neighbour on that side). A fourth at-source gate in `episode.pseudo_third.doubled_notes`, after the binding
  to the real attacks and before the parallel certification (so the parallel drop certifies the final set). Why both
  sides: Bob named all three of bar 35's tenths, and its bass is A3 -> F#2 (a leap into the first), F#2 -> E2 -> C2
  (a leap out of the second) -> C3; a gate on the motion between doubled notes alone keeps two of them.
  - **Measured on master before the build** (scratch census of every two-notes-at-one-onset on a part): D/37 holds 3
    doubles, all bar 35, all dropped; duetto C and Am seeds 1000-1009 hold 12, the gate keeps 6 (C/1008 4 of 4, C/1001
    1 of 3, Am/1003 1 of 2; Am/1000 0 of 1, Am/1009 0 of 2). Device D survives where its lower line steps.
  - **Prediction (one confirming compose, same checkout):** D/37 loses exactly its 3 doubles (A3, G3, E3 at bar 35
    beats 3-4) and nothing else in its `.note` moves; its trace may change only in a part-top kind at bar 35 (the left
    hand's top falls to the bass there); 0 errors. Of the 20 duetti, only C/1001, Am/1000, Am/1003 and Am/1009 move,
    each by its dropped doubles alone (2, 1, 1, 2 notes); the other 16 are byte-identical. No other genre reads Device D.
    A note moved outside a dropped double, a new error, or a surviving leapt double is a stop.
  - **Bob:** D/37's AFTER alone, blind, the standard prompt; then the render for his ear (the baseline moves by his
    ruling). E011 does not bind: a listener named the fault.
  - **Built and landed** (master `78382c607`): the prediction held on the old library and again on the re-swept one
    (`6ced6e124`, which leaves D/37 note for note); his Q1 moved 8 duetti, each only by its leapt doubles (23 notes).
    Bob (blind, alone): NOT FIT on inherited faults only, bar 35 no longer named.
  - **His ear, 2026-10-07: APPROVED** ("duetto_D_37_bar35 approved"; `d:\downloads\serenda\duetto_D_37_bar35\`, 47
    bars, 784 notes, 0 errors). This is the taste baseline now, superseding the 2026-10-02 rulings version.
  - **Not addressed:** the published 004 bundle's bar-22 doubles (4 of its 7 sit over a leap) -- its recompose refuses
    on master (M3c.2's record), so republishing it is his call; duetto Am/1005's two `literal_repeat` errors on master
    (bars 12-13, both voices loop a cell 4x) are not Device D's: they are the episode fall-through's, and a
    restatement veto there was tried and reverted the same day (`counterpoint_solver_legal_set.md` S19, the wall).

### 4.8 The episode planner — device-driven choices (`episode_planner_build`, new `episode_planner_material.py`)

`plan_episodes` gains `development: DevelopmentPlan`, `recap_bar: int` and `entries` already
sorted. **One gap = one block:** `_find_gaps` merges contiguous uncovered bars, and with §4.5's
`panel_start` entry every panel begins on an entry, so a ground block's trailing link and the
following panel are always two gaps; `split_gaps_at_journeys` stays as a guard. Fixture: a
`[ground link][panel]` adjacency yields two episodes with two devices. Per gap:

- `device = development.device_at_gap(gap_start=gap_start, recap_bar=recap_bar)` →
  `EpisodeSpec.device` (`PREP_DEVICE` for the dominant-prep gap after the peroration — outside the
  span, 1 or 2 bars as today (`DOMINANT_PREP_BARS_INTERMEDIATE` / `_FINAL`); `LINK_DEVICE` inside a
  ground block; else the panel's device). `EveryEntryCaused` (§7) covers the prep gap too.
- **Skeleton** (`episode_planner_material.skeleton_for(*, device, skeletons, previous_entry: EntrySpec | None, next_entry: EntrySpec | None) -> PairedSkeleton`;
  `previous_entry`/`next_entry` are the hook W6's CS-led sources condition on. *As built (2026-09-29, the
  N-voice parts core's K10, nvoice_parts.md S10.6 item 129): the signature carried `layout: VoiceLayout`
  as a third hook; nothing read it, and it was deleted at K10 -- a CS-led source adds its own formation
  argument when it is built.*): the first
  VIABLE source of a preference list. **CORRECTED, session S2b 2026-09-19 — the device alone is a
  CONSTANT, not a condition.** Most gaps in a development are links and every link has the same
  device, so the rule below gave every link `_HEAD_FIRST` and consecutive episodes spun the same
  skeleton at different transpositions: blind Bob's *"the same thought said louder"*. What differs
  gap by gap is the two SEAMS — the statement the episode ANSWERS and the statement it DELIVERS —
  and both are audible. `preference_for(*, device: str, seams: GapSeams)` reads them, in order:
  1. the gap TOUCHES an inversion entry, behind it or in front of it →
     `("inverted_kopfmotiv", "kopfmotiv", "kadenz", "fortspinnung")`. W1 had the backward half of
     this rule only; the forward half is what separates two sequence panels that were otherwise the
     same thought at the fifth.
  2. the gap DRIVES INTO a key arrival (`next_entry.cause == "arrival"`) →
     `("fortspinnung", "kadenz", "kopfmotiv", "inverted_kopfmotiv")`: the travelling episode spins
     out, which is the idiom's modulating device.
  3. the gap DEPARTS a key arrival, or it is a two-voice PANEL (`D.sequence.*`, `D.modulate`,
     `D.pedal`) → `("kadenz", "fortspinnung", "kopfmotiv", "inverted_kopfmotiv")`: the settling
     episode confirms the key it has just reached; W1's panel rule, unchanged.
  4. anything else, `D.solo` and `PREP_DEVICE` included →
     `("kopfmotiv", "inverted_kopfmotiv", "kadenz", "fortspinnung")`: the head answers the head.

  `GapSeams` is a frozen DTO (`previous_treatment`, `next_treatment`, `from_arrival`,
  `into_arrival`) built by `seams_of`; `next_entry_after(entries, bar)` is its forward reader.
  Viability is `extract_all_skeletons`' capability set (a 1-bar subject has no tail zone: the list
  falls through — a capability, not a clock; W7's frame decision unlocks the tail).
  `_select_skeleton` and `_SKELETON_CYCLE` are deleted. Fixtures:
  `tests/episode_material_seams_test.py`, each falsifiable against the constant.
- **Lead voice** (built here in `episode_planner_material`, off the dense layout; since the parts core's
  K10 `common.imitative_parts.episode_lead(formation, previous_lead) -> int`, nvoice_parts.md S10.6
  item 122): the voice that did not lead the preceding entry — the hand-off (the formation's first
  part if the previous lead was its foundation, else the foundation; the layout's `top` / `bass` until
  K10). Its follower is the lead's companion, planned as `EpisodeSpec.follower_voice`. The
  `gap_idx % 2` line is deleted.
- **Exchange** (`_exchange_and_compound` rewritten; W2 owns the interval order): an exchange fires on
  a PANEL gap whose device is a sequence or modulation, at the interval W2's ledger assigns to that
  panel's ordinal (`ledger.exchange_for_panel(ordinal)`; `None` beyond the certified list → a plain
  panel). The compound carrier (Device E, when `schedule.implied_polyphony`) fires on a LINK gap of
  `bars >= COMPOUND_LINK_MIN_BARS` — the relief between trades, where the two-band texture has room;
  `COMPOUND_LINK_MIN_BARS: int = 3` is a feasibility bound of the carrier (three bars of two bands),
  home `common/constants_figuration.py`. No parity. Off-schedule genres keep the generic
  `voice_exchange_viable` exchange on panels only.
- `_plan_one_episode` keeps the arc's tension read for `_fill_schedule` (fragmentation and transform
  density) — that is the episode's density, not the form.

---

## 5 · Trace

- `L1 Development: …` and `L2 Cause bar N <cause> block=<i>` (§4.5).
- `tracer_plan_lines.plan_lines`: `L2 Entry   bar {e.bar} {e.local_key} {e.treatment} voice={e.lead_voice} cause={e.cause}`
  and `L2 Episode bars {a}-{b} {from} -> {to} device={ep.device}` (18 statements; two f-strings
  edited). `L2d Entry …` unchanged.

---

## 6 · Constants and their homes

| name | value | home | kind |
|---|---|---|---|
| `SEED_FORM_WALK_SALT` | 457 | `common/constants_form.py` | mechanism (salt) |
| `SEED_FORM_LINK_SALT` | 461 | same | mechanism (salt) |
| `SEED_FORM_PILE_SALT` | 463 | same | mechanism (salt) |
| `SEED_FORM_SPAN_SALT` | 479 | same | mechanism (salt): the panel-span draw, added by the layout settle; 467/469 are reserved for W6 and 733 for W3, so none of them was free |
| `EQUAL_GAP_TOLERANCE` | 1/4 SL | `planner/development_ruler.py` | mechanism parameter (D018): the widest tolerance at which the ruler's corpus fact (0 of 29 works) does not change |
| `PILE_BAND` | 1 SL | `planner/development_ruler.py` | vocabulary: the entry-spacing mine's own `pile` class (gap <= subject); the ruler exempts gaps up to `PILE_BAND + EQUAL_GAP_TOLERANCE` |
| `HULL_MAX_WEIGHT` | 0.50 | `common/constants_planner_axes.py` (moved; facade re-export) | mechanism |
| `IMITATIVE_FORBIDDEN_OPENERS` | `{"D.solo"}` | `planner/development_grammar.py` | design bound (the exposition is the solo) |
| `EXCHANGE_DEVICES` | `{D.sequence.down, D.sequence.up, D.modulate}` | `common/domain_development.py` | vocabulary (the panels a voice exchange can sound on) |
| `WALK_ATTEMPTS_MAX` | 64 | `common/constants_form.py` (since S4g.2) | design bound (the conditioned walk's search cap) |
| `PREP_DEVICE` | `"dominant_prep"` | `common/domain_development.py` | vocabulary |
| `COMPOUND_LINK_MIN_BARS` | 3 | `common/constants_figuration.py` | feasibility bound |
| `MIN_EPISODE_BARS` | 2 (existing) | `constants_form.py` | feasibility bound (comment rewritten) |

Retired: `DEVELOPMENT_EPISODE_GAP_BARS`, `INVERSION_DEV_PERIOD`, `STRETTO_DEV_TENSION` (W2),
`_SKELETON_CYCLE`, `align_journey_to_entries` (`entry_planner_alignment.py`) and the imitative
`align_journey` override. `ARRIVAL_JITTER_MAX` and `jittered_journey` stay (they gain the three
bounds of §4.7). No new fixed musical number: the link, the pile size and the panel spans are drawn;
the arrivals come from the journey. [2026-09-23: this sentence became TRUE with the layout settle.
Before it the panel spans were not drawn: each was the grammar's median (`bars_of`), floored at
`entry_bars + MIN_EPISODE_BARS`, so every panel sounded exactly its floor. Now each span is drawn
from the slice's run-length histogram (§4.2), and the numbers the layout reads beside it are DATA,
not constants: `area_max` and `home_max` from `panel_layout.yaml`, and the ruler's bound computed
from `entry_spacing.yaml` at load time (§8).]

---

## 7 · Invariants — `src/planner/plan_invariants_development.py` (new)

Called from `validate_plan_invariants`, which gains `key_journey: list[tuple[int, str]]` and
`development: DevelopmentPlan` keywords (its one production caller, `imitative.build_spans`, passes
them; the `formal_planner_test` callers go through the re-export and are rewritten under §10, so no
`None` default is needed), after `validate_device_specs`:

- `EveryArrivalStated`: every key-journey arrival bar inside the development span is an entry bar
  with `cause == "arrival"`.
- `EveryEntryCaused`: every development entry's `cause` is in `ENTRY_CAUSES` and not `""`; every
  episode's `device` is non-empty (the dominant-prep gap carries `PREP_DEVICE`).
- `ArrivalPrecededByEpisode`: for every arrival bar `b > 1`, bar `b − 1` is episode-owned.
- `NoOrphanBoundary`: the peroration's cause is `peroration`; the exposition entries' cause is
  `exposition`.
Each raises `ValueError` naming the bar and the fix; each ships a must-reject fixture.

---

## 8 · The distribution test (D018's falsifiable half) — `tests/development_distribution_test.py`

Compose-free: build the plan (`formal_planner.plan` with a fixture brief whose `device_grammar` names
the roster's invention slice via `tests/genre_fixture.form_field(form="imitative", field="device_grammar")`
— M010) for seeds 1000–1004 on one pair, extract the development entry bars, and assert:
- the five entry-bar lists are pairwise different (the D018 signature test);
- each seed's gap histogram over the bins of `entry_spacing.yaml` (excluding `1-2`, the renderer's
  floor, named in the test) has every bin share inside the corpus's per-work p10–p90 envelope read from
  the committed artefact (`pooled.<ruled>.per_work_bin_shares`, which S0's T2 writes for this
  purpose — `fingerprints_s0_measure.md` §4.2);
- every arrival is an entry, every entry has a cause (the invariants, exercised end to end).

**CORRECTED BY THE LAYOUT SETTLE, 2026-09-23 -- the bin envelope is RETIRED, and the RULER replaces
it** (campaign doc §4 W1, fact 5 and LS2.4). The second bullet admitted the very clock Bob heard:
the failed duetto G/1's list sat inside the envelope (its 2-3 bin at 0.571 against a p90 of
0.667). Bins in bars, compared with Bach's bars across his subjects of 1/2 to 6 3/8 bars, were
never commensurate. `check_each_seeds_gap_histogram_sits_inside_bachs_envelope`, `_bin_of`,
`_corpus_envelope` and `_EXCLUDED_BIN` are deleted; the pairwise-different and causes checks stay.

**The ruler** (`planner/development_ruler.py`) is Bob's sentence made falsifiable. Bach never
writes three equal gaps longer than a subject: 0 of 29 works, on the ruled population and on
`all`, at any tolerance up to 1/4 SL.
- **Statistic** (`equal_gap_run(*, gaps_sl, forced) -> (W1 run, journey run)`). Take the plan's
  whole entry list -- exposition, development, peroration -- with its gaps in subject lengths. A
  RUN is consecutive gaps above `PILE_BAND + EQUAL_GAP_TOLERANCE` (`1 + 1/4` SL), each within
  1/4 SL of the run's FIRST gap; every start is tried. A gap at or below the band is exempt:
  an exposition chain or a pile IS equal spacing, and Bach writes both.
- **Journey runs are named, not hidden** (`forced_gaps`). A gap is FORCED when it runs from the
  first bar of a development area shorter than `2 x minimum` to the next arrival (or the
  peroration) with no entry between. Such an area seats its arrival cell and nothing else, and no
  draw of W1's can move an arrival. A run whose gaps are ALL forced is the key planner's JOURNEY
  run: traced (`journey j`), never conditioned. Every other run is W1's.
- **The bound is data** (`bach_bound(*, slice_name, path=None)`): the max over the slice's works of
  the same statistic, each work's ruled `gaps_bars` over its own subject, read from the committed
  `entry_spacing.yaml` at load time. It is 2 on `inventions`, which every imitative genre walks
  (ruling 5). A slice promoted later brings its own.
- **Enforced twice.** As the conditioned draw's fifth condition (§4.5's correction), and in
  `tests/development_ruler_test.py`. Its authored must-rejects include the failed duetto's own list
  (bars 1 2 3 6 9 12 15 18 22 25 28 29 30 31 34 38 43 at a 1-bar subject: a W1 run of 5), `3, 13/4,
  3` SL (a run of 3), a 6-bar area's entries 18 21 24 27 (a W1 run of 3, not the journey's), an
  unordered entry list, a forced index outside the gaps, and faulty artefacts. The exempt side
  includes `1 2 3 4` and five 3-bar areas at a 1-bar subject (W1 0, journey 5). Its plan-level
  half is compose-free (`formal_planner.plan`) over every `imitative` roster genre
  (`genre_fixture.roster_genres_of`) x seeds 1 and 1000-1004 x keys C and G. It asserts that every
  plan that composes stays within the bound, that every refusal carries the key-area message, and
  that each genre composes at least once.

The `[2.5, 3.5)` SL share and the floor-period share remain DIAGNOSTICS that a confirming compose
reports. They are never gates. An alternating period (3, 4, 3, 4) is not a run of equal gaps, and
the floor-period share is what reports it.

---

## 9 · Predictions (written before the one confirming compose per cell)

Re-derived by S2 on the committed S0 artefacts; the campaign doc §4 W1 settled §S5 carries the same
list with its numbers. **The panel count a prediction names is W1's OWN class, which is NEITHER of
S0's two keys** (`panels_per_walk` 2–11 counts `D.imitate`, which W1 puts in the ground;
`sequence_panels_per_walk` 1–6 omits `D.modulate` / `D.pedal` / `D.solo`, which W1 puts in the
panels). From `panels_by_device` at 45 target bars, W1's class is `(59 + 52 + 33 + 13 + 8) / 50` =
**3.3 panels per walk, range 2–8**. [2026-09-23: the layout settle's own predictions -- entry
lists bar for bar per confirming cell, and refusal and attempt rates over 21 seeds -- are LS6 in
the campaign doc §4 W1.]
- Duetto G/1: journey G–D–Em–Bm–G unchanged in KEY (L017), arrival BARS moved by §4.7's
  reservation; walk = one ground + 2–8 panels (mean 3.3), drawn under the exhibition's
  `min_exchange_panels = 3` in 1–3 attempts; entries ≈ 2 (exposition) + 4 (arrivals) + 1–2 panel
  causes + a 2-entry pile + peroration + trades ≈ **8–13, down from 17**; every episode ≥ 2 bars;
  no two of seeds 1000–1004 share the entry list.
- Invention C/1000 (1-bar and 2-bar): no exchanges, `stretto: optional`, `invertible: false`, so
  `ledger.pile_floor() == 1` on most rows and **there is no pile** — the corpus's majority case (18
  of 29 works). Bob's "clockwork entries every three bars" leaves his read: the ground's links are
  drawn, not a period. [2026-09-22: "no exchanges" is false since `2194e89a7` (#0496 axis 1):
  every invention ledger now owes `exchange@8` (C/1000: bars 8-9), plus a mirror stretto where the
  drawn row certifies one (Am/1000 piles it at bar 22); #0496, axis 1 §5.]
- Sinfonia: entries and treatments change; the body is read fresh (never diffed).
- Matrix error-clean counts not below the pre-W1 counts; a seed refusing on "block too short" is
  reported with its journey (the refusal is the signal). [2026-09-23, the layout settle: NOT met.
  Over seeds 1 and 1000-1019 the count is 16 of 18 inventions and 16 of 19 duetti, against master's
  18 and 18. Every new error is an episode `literal_repeat`, four of the five in a same-key
  `D.sequence` panel, which Bach's 3-5-bar spans now make long enough to loop. The cure is W6 §3, and
  the seeds are its must-clear set (campaign doc §4 W1, LS9).] [2026-09-23, with ruling (b) (LS10):
  MET. The imitative journey is placed by the slice's measured station shares, and the count is 18
  of 18 inventions (master 18 of 19) and 19 of 21 duetti (master 18 of 19); the duetto refuses
  nothing. One W6-class error remains: duetto G/1001 at bar 36.]

---

## 10 · Gate

The index spec's matrix; `tests/formal_planner_test.py` (its `check_treatment_table` rewritten to
W2's table; `_make_brief` gains `device_grammar` via the roster idiom; every `plan_entries` call
rewritten to the `development`/`ledger` inputs and the `(entries, ledger)` return; the
`validate_plan_invariants` callers pass `key_journey` and `development`), the new tests of §7–§8,
`tests/episode_planner_form_test.py`, `tests/stretto_delay_test.py` (W2), `tests/device_schedule_walk_test.py`
(unchanged, the walk is untouched), `workflow/tools/lawcheck/lawcheck_test.py` (a verbatim reject
fixture for each retired clock; the `lead_for` cyclic index keeps its marker); lawcheck `--new-only`;
`validate.py`; M008 counts measured directly. `tests/key_arrival_alignment_test.py` is deleted with
its module. Blind Bob on the development of one seed per genre; Chaz reads each trace's walk against
the grammar's transitions (an absent transition is a defect) and the causes against the journey; the
operator's ear on whole pieces before merge. [2026-09-22: W1 merged (`d757106fb`) before this
gate ran; the gate is now a blind Bob read of the FORM on one duetto and one sinfonia, and the
operator's 2026-09-19/20/22 hearings are not taken as it (charter §5.1 item 2).]

---

## 11 · Doc drift (same commit)

`docs/Tier4_Specs/entry_planner.md` (as-built deltas; `align_journey_to_entries` section removed; the
`plan_entries` section: development by causes; `treatment_for` per W2; the Tests list rewritten to
real `check_*` names); `episode_planner_v2.md` (§3.1 signature, step 2 skeleton by device, step 7
lead by hand-off, §3.2 `_select_skeleton` removed, §5.2 tests); `planner.md` (`plan` signature, the
order list); `key_planner.md` (`jitter_rng`, `last_area_min_bars`, the snap paragraph removed);
`arc_planner.md` (the form no longer reads tension); `planner_authority_specs.md` §16.2 (rows for the
retired constants) and §3.7/§3.8 (fixtures); `planner_authority_measurements.md` §6 lines 401/406
(retired); `planner_authority.md` §9 (pointer); `duetto_genre.md` §2.2 and §9.3 (the interleave
replaced under the 2026-09-18 ruling; the 2026-08-24 ear approval recorded as superseded);
`algorithmic_fingerprints.md` §2 R1 corrections named by the extraction (the spine route is the live
prelude journey; `MIN_EPISODE_BARS` has no renderer reader; `brief_mined_gate` is vm-scoped) and the
settled-design section; `workflow/todo.md` L028 inversion-clock item closed; docstrings and comments:
`entry_planner_spans.py` (the BWV 775/780 grid text), `entry_planner_treatment.py`, `entry_planner_sequence.py`,
`entry_planner.py` facade list, `episode_planner_build.py` (`_exchange_and_compound`, the lead comment,
the follower comment stays), `episode_planner_skeleton.py`, `episode_planner_gaps.py`, `episode_planner.py`,
`domain_plan.py` (`LeadSchedule`; `DeviceSchedule` per W2), `constants_form.py` (`MIN_EPISODE_BARS`),
`imitative.py` (module docstring, `build_spans` comments, the `align_journey` override removed),
`constants_planner_axes.py` (its header: `_HULL_MAX_WEIGHT` no longer "belongs to axis_hull.py"),
`base.py` (`plan_spine`'s new keyword),
`src/planner/_readme.md` (the `entry_planner_*` family and the `development_*` modules),
`src/episode/_readme.md`, `src/device_schedule/_readme.md` (the walk has an imitative caller),
`src/composition_model/_readme.md`, `data/genres/_readme.md`, `data/grammars/device_schedule/_readme.md`
("the inventions half is not live" is false after this), `src/common/domain_brief.py` (`schedule_type`
comment). Findings: #0468's resolution gains a note that W1 supersedes the grid; #0033's skeleton
cycle is replaced (a note on the archived finding).

---

## 12 · Hard stops

- The walk yields no ground block, or a block cannot hold an entry and a link: refuse, name the
  journey and the length; never shorten a link below the floor or drop a cause.
- A journey arrival inside the exposition or within `MIN_EPISODE_BARS` of `dev_start`: the journey
  is wrong (jitter clamp), not the placer.
- Any surviving `%` on an index selecting a musical value outside the one marked `lead_for` rotation
  — `lawcheck_run.py` on every touched file before the gate; the retired parity line
  (`episode_planner_build.py`'s `layout.bass if gap_idx % 2 == 0 else layout.top`, which the checker
  DOES flag) becomes a verbatim reject fixture in `lawcheck_test.py`.
- A follow-on fault at the first compose, a second recompose on one change, a surprise: stop and
  re-analyse (`way_of_working.md`).
