# Spec: fingerprints W2 — the exhibition ledger (every certified combination once, in build order, by station)

**Status:** BUILT, on `master` 2026-09-19 (specified 2026-09-18): session S2 `d757106fb`, with
the #0505 (`e7d30977d`) and #0526 (`cfaab0bf1`) follow-ons; the invention's ledger was widened
2026-09-22 (`2194e89a7`, #0496 axis 1, §1.2). Gate NOT met: it is a blind Bob read of the FORM
on one duetto and one sinfonia (charter §5.1 item 2). Session S2, built with W1
(`fingerprints_w1_form.md`) in one worktree; this file supersedes W1's transitional treatment table.
The common contract is `docs/Tier4_Specs/algorithmic_fingerprints_specs.md`.

**Ruling record:** no ruling asked. The standing exhibition ruling (2026-08-23, `duetto_genre.md`
§2.1–§2.2: "every certified combination … where a subject certifies multiple stretto offsets the
exhibition shows each") and the 2026-08-24 length ruling ("each technique shown ~once reads better than
a padded exhibition") are both kept: every certified device × certified offset is exhibited exactly
once, ordered as a build; no combination repeats.

**Responsibility:** Replace the tension-band plateau (`treatment_for`: every development entry with
`tension >= STRETTO_DEV_TENSION` takes the tightest device, then the peroration adds another) with a
per-piece **exhibition ledger** — the certified combinations of the drawn pair, in build order —
placed at the journey's stations on the entries W1's causes create. Devices stop reading the tension
curve. The publish attestation stays as it is.

**CORRECTED BY SESSION S2's SETTLE STEP, 2026-09-19** (`algorithmic_fingerprints.md` §4 W2's
settled §S1–§S3 and §9's S2 table). Two claims are corrected in place: the far-point pile's
WARRANT (§4.3 — the station stands, its justification is restated and the pile is optional), and
§4.1's assumption that the exchange refusal is rare (it would fire on about half of all duetto
seeds; the walk is CONDITIONED instead).

**Design:** `algorithmic_fingerprints.md` §2 R2, §4 W2; `duetto_genre.md` §2.2 rows 5–8 (the
build). Corpus ground: `climax_placement`'s mined placement law ("maximum imitative compression at
the tonal far point"), S0's T2 `pile_sizes` and `pile_stations`.

**Depends on:** W1's `DevelopmentPlan`, causes and pile; `common.domain_subject.GeneratedSubjectPair`
(`invertible_at`, `stretto_offsets`, `inversion_stretto_offsets`), `counterpoint.inversion_counter`,
`planner.entry_planner_mirror` (`certified_inversion_stretto_delays`, `mirror_stretto_delay_candidates`),
`planner.entry_planner_treatment.certified_stretto_delays`, `planner.climax_placement.fifths_distance`,
`checker.device_attest`.

---

## 1 · Scope

### 1.1 In scope

Every `imitative` genre. The ledger type and its build; the placement law by station; `treatment_for`
rewritten; the specific-offset hook in `_best_candidate_for_treatment`; the peroration after the
tonic-return arrival; the plan invariants; the trace; tests and docs.

### 1.2 Out of scope, deliberately

- The arc curve (`arc_planner`) and `climax_placement`'s `CLIMAX_LATEST_END` are untouched; W2
  reads `fifths_distance` only (a key fact). The remaining tension readers are not W2's:
  `tension_at` in `cadence_planner` (:287, :313) and `composition_model/periodic.py` (:105), line
  numbers re-read 2026-12-07; `arc.tension_curve[...]`
  indexed directly in `_plan_one_episode` (`episode_planner_build.py:209-210`) and in
  `episode_planner_register.py:169`.
- The weave's own device tables (`weave_stretto._DELTAS`; `weaver_station._INVERSION_AXES` /
  `_SUBSTITUTE_DELTAS`, deploy-or-substitute in `entry_candidates` -- device-or-refuse since his R1, 2026-10-05: a device station yields its device or nothing, plan_fidelity_spec.md S22):
  a sinfonia's ledger reaches its plan (`EntrySpec.treatment`, `delay`), and the weave reads only
  `stretto` and `inversion` — W8 (#0411) owns making the woven body honour the ledger.
- `fragmentation` (in `TREATMENT_VOCABULARY`, never deployed) stays undeployed.
- The publish attestation's trigger (`publish.py`: `deploy_exchange or deploy_mirror_stretto`) and
  what it owes (#0370) are unchanged as a MECHANISM. Its POPULATION changed on **2026-09-22**: the
  operator re-opened exchange and mirror stretto for the invention (#0496 axis 1, reversing
  2026-08-16), so `invention.yaml` now declares the block and an invention publish owes the octave
  exchange its line frame certifies on every row, plus a mirror stretto wherever the drawn row
  certifies one. (Current: the 2-voice setting declares `deploy_exchange: [8, 10, 12]`, so a 2-voice
  invention publish owes each of those exchanges its pair certifies; the trigger is
  `src/publisher/publish.py`.) A sinfonia's ledger is still plan-time discipline only; nothing new is owed there.

---

## 2 · Domain — `src/common/domain_exhibition.py` (new, ≤ 80)

```python
COMBINATION_KINDS: frozenset[str] = frozenset({"exchange", "inversion", "mirror_stretto", "stretto"})
STATIONS: tuple[str, ...] = ("panel", "first_arrival", "far_point_pile", "peroration", "travel")   # where a kind is exhibited

@dataclass(frozen=True)
class Combination:
    kind: str                           # in COMBINATION_KINDS
    offset: Fraction | None             # stretto / mirror_stretto: the certified delay (whole-note units); else None
    interval: int | None                # exchange: 8 | 10 | 12; else None
    station: str                        # in STATIONS
    ordinal: int                        # position in the build (0-based)
    def treatment(self) -> str: ...     # the EntrySpec.treatment it renders as ("statement" for exchange -- an episode device)

@dataclass(frozen=True)
class ExhibitionLedger:
    combinations: tuple[Combination, ...]           # build order
    placed: tuple[int, ...] = ()                    # ordinals placed so far (functional update)
    def next_for(self, *, station: str) -> Combination | None: ...   # the first unplaced combination of that station
    def exchange_for_panel(self, *, panel_ordinal: int) -> int | None: ...  # the interval of the panel_ordinal-th exchange, None beyond
    def exchanges(self) -> tuple[Combination, ...]: ...             # the `panel`-station combinations, build order -- its length is the exchange count `development_draw` reserves
    def travelling(self) -> tuple[Combination, ...]: ...            # the `travel`-station strettos (the cap, §3 step 5)
    def mark(self, *, ordinal: int) -> "ExhibitionLedger": ...      # asserts not already placed (no repeats)
    def pile_floor(self) -> int: ...                # 1 + the number of far_point_pile combinations (the arrival entry is a statement)
    def unplaced(self) -> tuple[Combination, ...]: ...
```

`EntrySpec` gains `combination: int | None = None` (the ordinal exhibited; `domain_plan.py` 76 → 77
with W1's two fields). `common/domain.py` re-exports.

---

## 3 · Building the ledger — `src/planner/exhibition_ledger.py` (new)

```python
def build_ledger(*, pair: GeneratedSubjectPair, schedule: DeviceSchedule | None, stretto: str,
                 pile_entries_max: int) -> ExhibitionLedger
    """`schedule=None` is read as DeviceSchedule() (the byte-neutral defaults) -- one code path for
    the off-schedule genres and the test fixtures."""
```
**Owner:** the ledger is built ONCE in `imitative.build_spans` — `ledger = build_ledger(pair=pair,
schedule=DeviceSchedule.from_brief(brief), stretto=brief.stretto)` — BEFORE W1's `plan_development`
(which needs `ledger.pile_floor()` for the pile draw), then threaded into `plan_entries` (which
receives it, marks every placement and RETURNS it as `(entries, ledger)`), then into `plan_episodes`
(W1 §4.8 marks the exchanges), and the marked ledger goes to the invariants (§6) and the trace (§7).
`plan_entries` gains no `stretto`/`brief`.

The build, in this order (duetto §2.2 rows 2–8 compressed to the ruled compact scope):

1. **Exchanges** — for each interval in `schedule.deploy_exchange` that is in `pair.invertible_at`, in
   the schedule's order (8, 10, 12 = octave, tenth, twelfth): `Combination("exchange", None, i, "panel", k)`.
   A genre with no schedule (`deploy_exchange == ()`) has none.
2. **Inversion** — if `inversion_counter(pair) is not None`: one `Combination("inversion", None, None,
   "first_arrival", k)`. (The inversion panel, mid-journey; an interior inversion on an arrival is
   legal — ruling 2026-08-07, `piece_checker_harmony`.)
3. **Mirror strettos** — for each `(offset, overlap, quality)` of `pair.inversion_stretto_offsets`
   sorted best first (`certified_inversion_stretto_delays`), only when `schedule.deploy_mirror_stretto`:
   `Combination("mirror_stretto", offset, None, "far_point_pile", k)`.
4. **Self strettos** — the certified offsets `certified_stretto_delays(pair)` (best first) when
   `stretto_viable(pair)` and `stretto != "none"`: the FIRST of that list — best by `(quality,
   overlap)`, as `certified_stretto_delays` ranks; identical to duetto §2.2 row 8's "tightest" on
   every committed row today (they part only where a wider offset has the higher quality) — is
   reserved for the peroration (`Combination("stretto", best, None, "peroration", k)`); every
   further offset goes to the pile (`"far_point_pile"`), stacked after the mirror strettos (row 7,
   the super-climax: a pair whose self- and mirror-offsets coincide has them abutting).
5. **The cap** (operator ruling 2026-09-28, cap and spread) -- the pile keeps its first
   `pile_entries_max - 1` far-point combinations in build order, `pile_entries_max` being the
   largest interior pile of the genre's device slice (`pile_sizes_interior`, 4 for `inventions`;
   `build_ledger` takes it as a REQUIRED argument, L031). Every further one is relabelled
   `"travel"`: still exhibited once, on a development entry in another key (W1 §4.7c).
6. Ordinals are the build positions; `placed = ()`.

A pair with a legacy scalar `stretto_offset` and no list yields one self stretto whose
`Combination.offset` IS that scalar, and the grid tries only it (§5) — one rule; this branch is
reachable only from test fixtures (no live pair source sets the scalar: the DCP source and
`pair_export` leave it `None`). A pair certifying nothing yields an empty ledger: every entry is a
statement — lawful for the invention's line frame (`stretto: optional`), and the duetto's `grail`
rung guarantees a non-empty one.

---

## 4 · Placement — the station law

Stations come from W1's `DevelopmentPlan` and causes; the ledger never reads a bar index or the arc.
**The mapping** (W1 §4.5 `DevelopmentPlan.station_for`, one rule): the `arrival` cause on the FIRST
non-home arrival → `first_arrival` — even when that block is also the far-point pile (a journey
without V/v, e.g. I–vi–ii–IV–I or i–III–iv–i, makes the first arrival the far point; the inversion
carries an independent counter-line, #0368, so it may open the pile and the pile's combinations fill
entries 2..n); the `pile` cause → `far_point_pile`; `peroration` → `peroration`; a TRAVEL host
(`DevelopmentPlan.travel_bars`, chosen by `development_travel.travel_hosts` among the `trade`,
`panel_start` and `panel_end` entries outside the far point's key area -- never an arrival) →
`travel`; everything else → `None`. Exchanges are episode-side (`panel`), never an entry station.

### 4.1 Panels → exchanges

The `k`-th panel gap (a `D.sequence.*` or `D.modulate` episode, in bar order) exhibits
`ledger.exchange_for_panel(panel_ordinal=k)`; beyond the certified list the panel is a plain
sequence. W1's `_exchange_and_compound` calls this. A ledger with more exchanges than panels REFUSES
at plan time: `"the exhibition owes {n} exchanges but the walk gave {m} panels; the grammar {slice} at
{body_bars} bars cannot carry the certified set -- a longer body or a smaller deploy_exchange"` (L021).

**CORRECTED (S2, 2026-09-19): that refusal is NOT rare, and the walk is conditioned so it stays
rare.** The duetto owes **3** exchanges (`duetto.yaml` `deploy_exchange: [8, 10, 12]`, all three
certified by a `grail` pair). An exchange needs a two-voice MOVING panel, so its hosts are
`EXCHANGE_DEVICES` = `D.sequence.up` / `D.sequence.down` / `D.modulate` alone — `D.pedal` holds its
bass and `D.solo` sounds one voice, so widening the host set is musically wrong, not merely
unruled. `walk_panels.yaml` at 45 target bars gives those three `59 + 52 + 33 = 144` panels over 50
walks: **a mean of 2.88 against 3 owed** (3.02 at 50 target bars), so the refusal would fire on
roughly half of all duetto seeds. The three ways out are a longer body (the genre is already at
`scope: extended`), a smaller `deploy_exchange` (which overturns the 2026-08-23 full-set ruling),
or **conditioning the walk on the exhibition's own requirement** — the same move W1 already makes
for the journey's arrivals, and the only one that overturns nothing. As built, the conditioned draw
is `planner/development_draw.py` (`draw_development`): each attempt (`_attempt`) with
`len(ledger.exchanges())` owed draws its walk through `planner.development_exchange.exchange_walk`,
a complete grammar path that reserves the owed exchange panels before their sequence directions are
drawn, and the draw refuses after `WALK_ATTEMPTS_MAX` (64, `constants_form.py`) attempts. The
condition is conservative (the tiler can only raise the realised count) and the attempt count is
traced, so the confirming compose MEASURES the conditional rate. The refusal above therefore stays
as the last line of defence — reported, never tuned away.

### 4.2 The first non-home arrival → the inversion

The `arrival` entry of the first key-journey arrival after the exposition exhibits the inversion.
`treatment_for` returns `("inversion", combination)`; `_line_for_voice` gives the follower the
constructed counter-line (#0368). (The seam pivot before it and the arrival's confirmation are W3's.)

### 4.3 The far-point pile → mirror strettos, then the stacked self strettos

The pile block's first entry is the arrival — the inversion when it is also the first non-home
arrival, else a statement (the structural-arrival rule stands for strettos: no independent bass to
plant the root at a key seam). Pile entries 2 … n exhibit the pile combinations
in build order: each mirror stretto at its certified offset, then each further self stretto. W1's
`draw_pile_size(..., floor=ledger.pile_floor())` guarantees `n >= 1 + pile combinations`; a drawn
size larger than that leaves the remaining pile entries as statements (abutting entries — the trade at
its densest). The delay owed is passed to the anchor grid (§5).

**The pile is OPTIONAL, and its warrant is the engine's, not a mined attractor (S2, 2026-09-19).**
S0's T2 cannot confirm or refute "the far point takes the pile": 27 of the slice's 43 piles are the
movement's own EXPOSITION (a pile by construction in 27 of 29 works), and against the 16 interior
ones each station is at its own base rate — far point 2 observed, 1.27 expected. The law W2
inherited is `climax_placement`'s, which names a stretto pile-up, a diminution wave and a raw
density surge as *interchangeable* devices for one placement; T2 sees only the first. The station
stands because **the engine owns ONE climax concept** and the entry pile is the one of those three
devices it can state as an entry event. And 18 of the 29 works carry no interior pile at all, so a
plan whose ledger owes none places none — the rule below, now grounded rather than incidental.

A journey with no non-home arrival (no far point): when `ledger.pile_floor() == 1` (no pile
combinations — the invention's line frame routinely) there is simply no pile (W1 §4.5 step 3); when
the ledger holds pile combinations they cannot be placed and the plan REFUSES naming the journey
(`subject_key_path`) — a duetto without a tonal excursion cannot exhibit a climax. The same
conditional rule in both specs.

### 4.4 The tonic return → the peroration's self stretto

The return block starts at the tonic-return arrival (an `arrival` statement). The peroration entry is
placed at `recap_bar` by `_append_peroration_entry` as today, with one change: its cause is
`peroration`. W1 §4.7's reservation makes `recap_bar >= tonic_return + entry_bars` on every plan
(the peroration can never coincide with the return arrival — the coincidence that today makes
`treatment_for` refuse the stretto and `device_attest` then refuse the piece, "no {treatment} entry
reached the plan -- the planner never placed it"), so `_append_peroration_entry` ASSERTS that
precondition naming W1 §4.7 — no placement branch, no fallback (L021). Likewise
`_on_structural_arrival` is False for the peroration on every W1 plan (under continuous flow
`cadence_bars` holds only the final, and the peroration ends `DOMINANT_PREP_BARS_FINAL` before it):
§5's peroration row asserts it rather than branching on it. The peroration exhibits
`ledger.next_for(station="peroration")`; with none (a pair without a self stretto) it is a statement,
as today.

#### 4.4a The peroration stretto's REGISTER (ruling (a), 2026-09-23; designed before code)

**The ruling.** The tightest self stretto stays at the peroration, *"with its register fixed so it
is not buried low"* (charter §5.1 item 15). Blind Bob on duetto G/1: *"bar 1 again with an echo
underneath"* (LS10), and on the W3 landing read, bar 43: *"The lower voice then plays the subject an
octave below and an eighth behind ... heard as a smeared doubling, not as two voices."*

**The root (our side).** Nothing in the planner gives the peroration a register of its own
(`_append_peroration_entry` passes only the arc, the scoring and the seats). The leader is fitted
to `arc_planner.register_target` at the recap bar, which sits AFTER the arc's climax, where the
target is falling. The follower's octave is the first clean `cs_anchor` in the grid, 9, whose
nearest octave is the leader minus 12. And the lead-drop grid (0, 12, 5, 17) can only LOWER the
leader. Measured on the five duetto cells of the W3 matrix: the peroration's leader is at its
voice's OPENING pitch in four (G4, G4, A4, D5), an octave BELOW it in one (Am/1000: E4 against the
opening's E5), and the follower is one octave below the leader in all five.

**The corpus fact** (`tools/research/probe_peroration_register.py`, `exact` population, inventions 15
works, duetti 4):
- **A cross-voice pile at the octave stands a DOUBLE octave apart.** 8 of 8 in the inventions sit at
  24 semitones or wider: 772 +24, 773 -24, 775 -24, 776 +24, 777 -24, 779 +24, 781 -24 and -36. The
  partner is BWV 802, the duetti's one overlapping pile, whose two cross-voice pairs are at the
  single octave (±12).
- **A return pile's leader stands at its voice's HIGHEST entry level**: 2 of 2 (BWV 773: C5, equal to
  the opening, with the bass two octaves below; BWV 775: D5, its highest, an octave above its
  opening, with the bass two octaves below).
- **What the corpus does NOT support, stated so it is not re-proposed:** "the last entry climbs
  above the opening" -- Bach's final entries start at the opening pitch in 9 of 15 inventions, below
  it in 4, and sit 4 semitones under their voice's median (13 of 15 under its 90th percentile). So
  the rule lifts the peroration's leader to the highest level its voice has ENTERED at, never to a
  register the piece has not visited.

**The rule.** A peroration whose treatment is `stretto` takes a PINNED seat
(`planner/peroration_seat.py`):
- the leader's opening aims at the highest first pitch its voice has sounded at any earlier
  subject entry (statement, answer, stretto or mirror-stretto lead; an inversion is not the subject
  and is not counted);
- the follower's opening aims at 24 semitones from the leader's, on its role's side.
The seat replaces the entry's lead-drop × anchor grid by that one target pair; the delay is still
the ledger's owed offset. The registers are widened to hold the targets, because the target is the
piece's own measured seat, not the arc's. **The instrument band still outranks everything**
(`pl_anchored_octaves`: overflow outside the planning band ranks first): where the lifted line would
overflow, the leader keeps the octave the band admits, and so does the follower. That is the existing
band policy, not a fallback; no band is relaxed for this rule.

**Predictions, for the one confirming compose** (the five duetto cells of the W3 matrix; the lead
line is the subject plus cs1's tail up to the follower's end, the harpsichord upper band's ceiling
84, and the lower voice's planning floor):
- duetto G/1: leader G4 → **G5** (its highest entry was D5, bar 14; the lifted line tops at B5, 83),
  follower **G3** unchanged: spread 24;
- duetto Am/1000: leader E4 → **E5** (highest G5, bar 30; tops at C6, 84), follower **E3**: spread 24;
- duetto G/1000: leader **D5** unchanged (its highest was E5; D6 would overflow by 9), follower D4 →
  **D3**: spread 24;
- duetto C/1000 (G5 would overflow by 2) and Dm/1000 (A5 by 5), and each follower a double octave
  down would cross the floor: **unchanged**, byte-identical;
- every other entry and every episode is unchanged in plan. Notes move only in the peroration
  entry's bars and the episode or close that follows it, which is judged against the new seat.
  The error count stays at `master`'s, because the certified stretto's intervals are octave-invariant
  (the certifier states its verdicts do not depend on which voice is on top), so a double octave
  sounds the same interval classes.

**Confirmed at the one compose, 2026-09-23** (the five duetto cells, invention C/1000 and sinfonia
C/1000 as controls; before = `master` `e061a8b3c`, the same checkout):
- Every seat as predicted: G/1 G5/G3, Am/1000 E5/E3, G/1000 D5/D3; C/1000, Dm/1000, invention C/1000
  and sinfonia C/1000 byte-identical (the band, a statement peroration, the weave). Every cell 0
  errors.
- **What the prediction missed:** the notes also move in the LINK that precedes the peroration
  (duetto G/1 bars 39-42; Am bar 43; G/1000 bar 42), because an episode is realised against the
  entry it hands on to (its band and tail aim read that entry's seat). The move stays on the moved
  entry's own joins: the link into it, the entry, and the dominant preparation after it. Moved
  notes: G/1 51 (6.56 %), G/1000 41 (5.30 %), Am 23 (2.82 %); a listener named the fault, so E011's
  bar does not apply.

**Blind Bob, asked only how each piece ends** (duetto G/1, Am/1000, G/1000):
- **G/1: FIT**, and the fault he named is gone: *"The upper voice plays the subject exactly, an
  octave above the opening ... It is set apart by register and by being approached, so it reads as
  a last word"*; *"The last statement sits in the piece's top register, so it is heard as the peak."*
- **Am/1000: NOT FIT on other owners' bars** -- the return that copies bar 3, the approach to bar 44
  over a bare octave, the voices fusing at the close. The stretto itself is credited: *"The two
  voices are two octaves apart. They are independent, not one shadowing the other ... a real build
  of three entries piling up."*
- **G/1000: NOT FIT**, at the peroration the band left unchanged: the leader stays at its opening
  D5 (D6 overflows), *"it sounds like the opening again"*.

**The residue, which register cannot reach -- the operator's, recorded, not filed:**
1. **The 1/8 self stretto of a one-bar subject is an ECHO at any spacing.** G/1 and G/1000 at two
   octaves: *"The bass repeats the upper line two octaves lower and one eighth note later ... an
   echo, not a second voice"*; *"one arpeggio with an echo underneath"*. At one octave it was *"a
   smeared doubling"*. The Am piece's 7/16 stretto is heard as two voices. So the echo is the DELAY's,
   the ledger's tightest certified offset (ruling (a) keeps the tightest at the peroration), and not
   the seat's.
2. **The planning band blocks the leader's lift in three of five cells** (C/1000 by 2 semitones,
   Dm/1000 by 5, G/1000 by 9), and there the peroration stays at the opening pitch. Bach's own final
   entries sit at the opening pitch in 9 of 15 inventions, but Bob hears it as "the opening again";
   what would lift it past the band (a lower-voice lead, a different octave split) is a change to
   the lead schedule, outside the ruling's register scope.

**Landed** on the W4/W1 precedent: the named fault is cured on the named piece, the stretto is
credited where its delay lets it be two voices, nothing regressed, and the error count is unchanged.

### 4.5 Every other caused entry

`trade`, `panel_end`, and any pile entry beyond the combinations → `statement`. No device is ever
placed by a bar's position on a curve.

---

## 5 · `treatment_for` rewritten (`entry_planner_treatment.py`, 27 statements today)

```python
def treatment_for(
    *,
    span: str,                                   # "exposition" | "development" | "peroration"
    cause: str,                                  # an ENTRY_CAUSES member (W1) -- kept for the L2d Entry trace only
    ledger: ExhibitionLedger,                    # encodes the pair's certification AND the schedule (§3): no `pair`, no `schedule` here
    station: str | None,                         # the entry's exhibition station (W1's station_for), or None
    on_structural_arrival: bool,
) -> tuple[str, Combination | None]:
```
Table: `exposition` → `("statement", None)`. `development`: `station == "first_arrival"` →
the inversion if unplaced else statement; `station == "far_point_pile"` and not
`on_structural_arrival` → `ledger.next_for(station="far_point_pile")` (its `treatment()`) else
statement; `station == "travel"` → asserts `not on_structural_arrival` (a host is never an
arrival) then `ledger.next_for(station="travel")`; `station is None` → statement. `peroration` → asserts `not on_structural_arrival`
(W1 §4.7's precondition) then `ledger.next_for(station="peroration")`, a statement when the
ledger has none. Deleted: `tension`, `dev_index`, `voice_count`, `pair`, `schedule`,
`INVERSION_DEV_PERIOD`, `STRETTO_DEV_TENSION`, the L028 marker at line 107. The docstring's "the
table PROPOSES; `_build_entry` disposes … falls back to statement" is replaced by the no-fallback
contract (`device_proposals` returns exactly the treatment; ruling 2026-08-24).

**The owed offset reaches the grid.** `_best_candidate_for_treatment` gains
`delay_candidates: list[Fraction | None] | None = None`: when given (the ledger's single certified
offset), the anchor grid tries only it; an entry that renders no fault-free candidate at that offset
keeps the treatment and surfaces its residual fault for E010 — never another offset, never another
treatment. `_build_entry` gains the same keyword and threads it. When `None` the existing seeding
(`certified_stretto_delays` / `mirror_stretto_delay_candidates` / `_stretto_delay_candidates`) applies
— used only by callers outside the ledger (none on the imitative path after W2; the argument is kept
so the grid is one code path).

`_append_development_entries` and `_append_peroration_entry` (W1 §4.6) call the new signature; the
`tension_at` reads at `entry_planner_spans.py:204` and `:302` go; `plan_entries` RECEIVES the ledger
(built in `imitative.build_spans`, §3), every placement calls `ledger.mark(ordinal=...)`, and the
marked ledger is returned as `(entries, ledger)` to `imitative.build_spans` for the episode planner
(exchanges), the invariants and the trace. M008: `entry_planner_spans.py` (75/80) and
`entry_planner_build.py` (69/80) are both capped; the `delay_candidates` branch in
`_best_candidate_for_treatment` (20/30) and the keyword on `_build_entry` fit in build; spans must
SHRINK under W1's removals — both counts are measured at the gate and a count above 80 is a stop
(the station derivation lives in W1's `development_placer`, the marking in `exhibition_ledger`).

---

## 6 · Invariants — `src/planner/plan_invariants_exhibition.py` (new)

- `EachCombinationOnce`: no two entries carry the same `(treatment, delay)` when the treatment is in
  `GRAIL_DEVICE_TREATMENTS`; at most one `inversion` entry per ledger inversion; each
  `EpisodeSpec.exchange_interval` value appears at most once.
- `LedgerPlaced`: every combination in the ledger is placed (an entry's `combination` ordinal or an
  episode's `exchange_interval`); a missing one raises `ValueError` naming it, its station and the
  fix ("the far-point pile holds {n} entries; the ledger needs {m}" / "the walk gave {p} panels for
  {q} exchanges"). **Call site:** `validate_plan_invariants` (grandfathered, 62) gains
  `ledger: ExhibitionLedger | None = None` and calls `plan_invariants_exhibition.validate_exhibition(entries=,
  episodes=, ledger=)` after `validate_device_specs` (vacuous on `None`); `imitative.build_spans`
  passes the ledger as marked AFTER `plan_episodes`.
- `StationHonoured`: an entry with a `combination` sits at that combination's station (the pile
  entries in the far-point block; the inversion on the first non-home arrival; the peroration entry
  for the peroration stretto).
- `StrettoIffDelay` / `MirrorStrettoIffOffset` / `ExchangeIffShift` (existing,
  `plan_invariants_device.py`) unchanged.
Each ships a must-reject fixture.

---

## 7 · Trace

`L1 Exhibition: [exchange@8 panel#0 bars 10-13, exchange@10 panel#1 ..., inversion bar 17, mirror_stretto@1/4 bar 28, stretto@1/4 bar 43]`
(`tracer.trace_decision`, from `imitative.build_spans` after `assign_episode_progressions(plan_episodes(...))`,
reading `EpisodeSpec.exchange_interval`/`start_bar`/`bars` for the exchanges and
`EntrySpec.bar`/`combination` for the entries — it reports what was PLACED); `L2d Entry` gains
`combination=<ordinal|None>`. Chaz reads this line against the pair's certification (every certified
combination once) and the trace's `L2 Cause` lines (every device on its station).

---

## 8 · Predictions

- Duetto G/1 (`prize_C_3_03`: `invertible_at [8,10,12]`, one self offset 1/4, one mirror offset
  1/4): ledger = exchange 8, 10, 12 (panels), inversion (first arrival: D at its jittered bar),
  mirror stretto 1/4 (pile entry 2 in the Bm block, the far point of G–D–Em–Bm–G), self stretto 1/4
  (the peroration after the G return) — six combinations, each once. `pile_floor() == 2`, so the
  far-point pile holds the arrival statement and the mirror stretto. Tight devices: 4 → 2. The
  three exchanges are guaranteed by the CONDITIONED walk (§4.1), predicted in 1–3 attempts and
  traced; a refusal at `WALK_ATTEMPTS_MAX` is then a reported event, not a coin flip.
- Invention C/1000 (line frame; `stretto: optional`): ledger = inversion (+ a self stretto only if the
  row certifies one); the three tension-band strettos Bob heard collapse to at most one at the
  peroration plus the pile's if certified; the `L1 Exhibition` line lists ≤ 2 items. [2026-09-22:
  superseded by `2194e89a7` (#0496 axis 1): the invention now declares `deploy_exchange: [8]` and
  `deploy_mirror_stretto: true`, so every ledger carries `exchange@8` and runs to 2-3 items (C/1000
  `[exchange@8, inversion]`; Am/1000 and Am/1002 three); #0496, axis 1 §5.] [Current, re-read
  2026-12-07: the invention's 2-voice setting (`invention.yaml` `voice_count_settings: 2: duetto:`)
  declares `deploy_exchange: [8, 10, 12]` with `deploy_mirror_stretto: true`, the duetto's full set,
  so a 2-voice invention ledger owes every exchange its pair certifies among the octave, tenth and
  twelfth; the 3-voice setting declares the mirror stretto alone. The 2-3 item counts above are
  the 2026-09-22 measurement and were not re-measured.]
- Sinfonia: the plan's treatments follow the ledger; the weave substitutes where its own tables cannot
  certify (deploy-or-substitute; since his R1, 2026-10-05: a device station yields its device or nothing, plan_fidelity_spec.md S22, it refuses the subject) — W8's territory; read fresh.
- No `parallel_perfect`-class change is predicted by W2 itself (that is W4).

---

## 9 · Gate

The index matrix. Tests: `tests/exhibition_ledger_test.py` (build order per certification; the best
self offset reserved; empty ledger; must-rejects: a repeat `mark`, an unknown kind, a schedule
interval the pair does not certify is excluded), `tests/plan_invariants_exhibition_test.py` (each
invariant's reject fixture), `tests/stretto_delay_test.py::CheckCertifiedStretto` rewritten to
stations (`check_pile_entry_exhibits_the_next_mirror_stretto`, `check_arrival_entry_never_takes_a_stretto`,
`check_peroration_takes_the_best_self_offset`), `tests/formal_planner_test.py::check_treatment_table`
rewritten, `check_peroration_reserves_a_pre_cadential_bar` extended with a MUST-REJECT: a hand-built
`key_journey` whose tonic return sits inside W1 §4.7's reserved bars trips the peroration's assertion
(no placement case exists — the branch is unreachable by construction); every other `plan_entries`
call in that file (nine sites) rewritten to the new inputs and return shape; a `StationHonoured` /
`LedgerPlaced` fixture on a journey whose first arrival is the far point (I–vi–ii–IV–I);
`tests/duetto_devices_test.py` extended (a pile that cannot hold the combinations refuses; the
attestation still holds on a ledger-placed mirror stretto — the recover functions are unchanged).
Lawcheck `--new-only`; `validate.py`; M008 direct counts (`domain_plan.py` 77 after W1+W2, cap 80;
`entry_planner_treatment.py` (27) under 80 after the rewrite; `entry_planner_spans.py` and
`entry_planner_build.py` measured, ≤ 80). Bob blind on the climax region and the return of one
seed per genre; Chaz on the `L1 Exhibition` line; the operator's ear on whole pieces before merge.
[2026-09-22: W2 merged (`d757106fb`) before this gate ran; the gate is now a blind Bob read of the
FORM on one duetto and one sinfonia (does the peak build?), charter §5.1 item 2.]

---

## 10 · Doc drift (same commit)

`docs/Tier4_Specs/entry_planner.md` (the `treatment_for` section: the new signature and table; the
delay rule; the peroration paragraph; the test descriptions); `duetto_genre.md` §2.1/§2.2 (record
"each combination once, in build order, by station; the carrier is the ledger, not the arc"), §3.3
("proposes mirror_stretto at the climax span" → by station), §4.2 (unchanged owed table — say so), §8
("there is no bespoke sequencer" → the ledger), §9.3 (cross-reference W1); `algorithmic_fingerprints.md`
§4 W2 (the settled design), §2 R2; `arc_planner.md` (its remaining readers); `axes.md` §4 (the arc
realised as a build through the ledger, the #0207 lineage); `planner_authority_specs.md` §7.10 (the
table row at line 3221 naming `STRETTO_DEV_TENSION`) and `planner_authority_measurements.md` §6
lines 401/406 (retired); `workflow/todo.md` L028 item (closed by W1); docstrings/comments:
`entry_planner_treatment.py` (module, constants block, the `treatment_for` docstring, the
"byte-identical" comment), `entry_planner_build.py` (module docstring "falls back through the
single-line treatments" — stale since 2026-08-24; the delay-seeding comment),
`entry_planner_mirror.py` (`is_scheduled_device` docstring: "fallback chain stays intact
(byte-identical)"), `entry_planner_spans.py` (`_recap_bar`, `_on_structural_arrival`, the development
docstring), `domain_plan.py` (`DeviceSchedule` docstring "every non-duetto genre builds none …
byte-identical" is false after W2; `EntrySpec.delay` "in beats" → whole-note units),
`domain_brief.py` (the duetto block comments "at the climax", "OFF by default everywhere else …
additive proof"), `imitative.py:232-235` (the schedule-threading "behave exactly as today (additive
proof S1.5)" comment), `device_attest.py` (the owed-but-unplaced message "the planner never placed it
(entry_planner_treatment.treatment_for refuses it on a structural arrival)" — reworded to the
station rule), `duetto.yaml` comments ("at the climax" → "at the far-point pile"),
`tests/formal_planner_test.py` docstring. The charter's §4 W2 text is rewritten with three explicit
corrections recorded in its §9: the ledger is its own `ExhibitionLedger`, not a ride on
`DeviceSchedule`; G/1's pile holds the mirror stretto alone (the single self offset is the
peroration's); the inversion sits on the first arrival (D), not the Bm region.

---

## 11 · Hard stops

- A ledger the plan cannot place (panels < exchanges; pile < combinations; no far point while the
  ledger holds pile combinations): refuse at
  source with the fix named; never drop a combination, never repeat one, never place one on a
  structural arrival.
- An entry whose owed offset renders no clean candidate: it surfaces its fault (E010) — never another
  offset (the sweep certified this one) and never another treatment.
- Any `tension` read reappearing on the entry path.
- The one confirming compose per cell; a surprise is a stop.
