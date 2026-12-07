# Spec: entry_planner.py

**Responsibility:** Plan the entry sequence — bars, voice assignments,
treatments, register targets, explicit octaves.

**Files:** `src/planner/entry_planner.py` (the facade that re-exports the public names) and its
family `entry_planner_{answer,build,crossing,lines,mirror,octaves,registers,seam,sequence,spans,treatment,veto}.py`:
`plan_entries` is in `entry_planner_sequence.py`, `treatment_for` in `entry_planner_treatment.py`,
`assign_octaves` and `register_fits` in `entry_planner_octaves.py`, `fit_register` and the S10/S11
checks in `entry_planner_registers.py`, the span builders and `development_leads` in
`entry_planner_spans.py`.

As-built deltas from the original draft (code wins):
- **Realisation-aware treatment gate (v1.1 item 2, #0009):**
  `treatment_for` proposes from the table; `_build_entry` renders the
  proposed treatment across the anchor-candidate grid and seats the
  best candidate AS that treatment -- no fallback to another treatment
  (ruling 2026-08-24). A best candidate that still carries a checker
  ERROR refuses the subject (plan_execute.md S7.4.1 (C)).
- **Seam context in the gate (v1.5 N6, #0008):** the gate renders the
  deterministic sections adjoining the entry window ahead — the
  cadence ending at the entry's start, the already-planned
  development/peroration entry ending there, and the cadence starting
  at the entry's end (`_adjacent_context_notes`) — and checks each
  candidate WITH them, counting only the faults the candidate adds
  (`_new_faults`, count-aware baseline subtraction). The cross-seam
  D013 pair walk then rejects seam parallels at selection time (the
  C_13 18.4 class: a cadence-to-entry parallel no candidate-local
  check can see). Exposition entries are excluded from context (the
  exordium recipe realises them, not render_entry).
- The pair type is `GeneratedSubjectPair` (the generator's product;
  the hand-authored SubjectPair library is retired). Stretto
  viability is `pair.stretto_offset is not None` — the generator only
  stores an offset after its stretto gates pass, so presence implies
  quality; the draft's `(offset, quality)` list does not exist on the
  generated pair.
- Registers are soft targets (L003): when a degree line does not fit
  the arc-derived register, `fit_register` widens it progressively
  (3, 6, 9, ... semitones, clamped to the instrument), then tries an
  octave shift either way, then the full instrument range, and raises
  only when the line fits nowhere on the instrument. The draft's
  single widen-by-3 ladder failed routinely near the climax, where
  arc registers are only ~7 semitones wide.
- v1 plans exactly two voices (v1_plan ruling 2).

### The key-arrival SNAP is RETIRED (fingerprints W1, 2026-09-19)

`align_journey_to_entries` and `entry_planner_grid.development_starts` are DELETED. The snap
moved a planned key arrival onto the density grid's nearest entry start so nothing straddled a
key change; W1 removes the grid, so there is nothing to snap to, and the constraint is imposed at
the DRAW instead. `ImitativeModel.journey_bounds` hands `key_planner.allocate_key_bars` four
bounds -- an area at least one subject plus the shortest renderable episode, a first arrival past
the exposition by the same, a last area holding the return statement, its link, the peroration
and the dominant preparation, and (the O3 fix, 2026-09-23) the far point's area holding the pile
the exhibition ledger owes there as well -- so the jitter can only place arrivals the development can state
(D008: nothing downstream repairs a musical decision). The journey's KEY SEQUENCE (L017, from the
brief) was untouched by the snap and is untouched by this.

### `plan_entries(key_journey, cadences, arc, pair, voice_count, total_bars, scoring, *, development: DevelopmentPlan, ledger: ExhibitionLedger, ...) -> tuple[list[EntrySpec], ExhibitionLedger]`

Returns the EntrySpecs covering the exposition, development and peroration, AND the exhibition
ledger with every combination this span placed MARKED. `development` is where each development
entry goes and why (`planner.development_placer`); `ledger` is which certified device x offset
each station exhibits (`planner.exhibition_ledger`). Both are built once, in
`imitative.build_spans`, because the pile's size reads the ledger's floor and the episodes' voice
exchanges read it after this call.

**Exposition:** One entry per part of the formation's LEAD CYCLE, stated once in order: entry `i` is
led by `lead_cycle(scoring.formation)[i]` (`common.imitative_parts`: the formation's `eligible` parts
in part order; the parts core's K10, nvoice_parts.md S10.6 item 124), and the rotating entries cycle
the same parts. A scoring with no formation is refused by name, and so is a cycle of fewer than two
parts or one longer than the pair's lines (`GeneratedSubjectPair.line_count`: the subject and CS1,
plus CS2) -- an N=4 imitative waits for a 4-line library. Each entry after the first seats its lead's
COMPANION beside it (`common.imitative_parts.companion`: the foundation beside the first part, the
first part beside every other lead); the first sounds alone.
First entry at bar 1. Successive entries separated by
`ceil(subject_bars)` bars where
`subject_bars = sum(pair.subject_durations) / pair.bar_length`.
All exposition entries use treatment `"statement"`.

Note: for 3–5 voice fugues the opening voice is musically significant
(bass-first = learned/solemn; soprano-first = bright/dance-like). It is
the formation's first eligible part; the seed-drawn voice order that
once sat behind a frozen flag was deleted at the parts core's K10.

**Development:** Every entry has a CAUSE, and `planner.development_placer` assigns them before
this module runs (fingerprints W1, `docs/Tier4_Specs/fingerprints_w1_form.md`). The walk over the
genre's promoted `device_grammar` cuts the span into a GROUND block and its PANELS, laid out
key area by key area between the arrivals: each panel is its departing statement plus a span
drawn from Bach's own run lengths (`development_panels`), the panels are spread over the key areas
by the corpus's caps and a divisor rule (`development_spread`, `development_tiler`), and the
ground blocks are sized by their cells (`development_ground`), all under one conditioned draw
(`development_draw`, the W1 layout settle). Then a key arrival places a
statement that establishes its key, a panel places one to depart from and the ground block after
it one to land on, the far point's ground block stacks the exhibition PILE where the ledger owes
one, and the ground's remaining cells are TRADES whose links are drawn from the slice's measured
entry spacing (`development_links`: the positive `gap - subject` series in subject lengths,
rendered at the piece's subject and blended over k works with the register frame's hull
discipline). Between causes there is no entry.

This retires the DENSITY GRID -- one entry every `entry_bars + DEVELOPMENT_EPISODE_GAP_BARS` bars
from the end of the exposition to the recap -- which placed statements on a period no listener
could account for (Bob: "clockwork entries every three bars") and which every seed of a genre
shared. D018's falsifiable half is two tests: `tests/development_distribution_test.py` (five
seeds, pairwise different entry grids) and `tests/development_ruler_test.py` (no plan's entry list
carries a run of equal gaps longer than a subject beyond Bach's own longest, which is also the
draw's fifth condition). The ruler replaced the bin-share envelope check in the W1 layout settle
(2026-09-23): bins in bars against Bach's bars were never commensurate across his subject lengths,
and the envelope admitted the very clock Bob heard.

The DEVICE each caused entry enters under comes from the piece's exhibition LEDGER by STATION
(`treatment_for`, below), never from the tension curve.

**Peroration:** One entry ending `DOMINANT_PREP_BARS_FINAL` (2) bars
before the final cadence begins (v1.2 Phase H item 4): the gap left
behind becomes an episode the harmonic grid overrides into the
dominant preparation of the close (V/V then a V pedal). When the
shifted position does not fit (below bar 1, or colliding with a
cadence or an earlier entry), the entry falls back to a position that
still reserves `DOMINANT_PREP_BARS_INTERMEDIATE` (1) bar,
`final_start - entry_bars - 1` -- one bar of V pedal before the close.
When *neither* reservation fits, **no peroration entry is placed**: the
bars before the cadence stay episode-owned and the grid overrides them
into the close's preparation. The pre-#0035 flush fallback
(`final_start - entry_bars`, leaving zero episode bars) is gone -- it
left the terminal PAC with no bar for its preparation, so
`_apply_dominant_prep` skipped the dominant preparation entirely
(finding #0035). A terminal PAC's preparation is a reserved obligation
(D002), not discretionary fill. Treatment chosen by
`treatment_for(span="peroration", cause="peroration", ledger=..., station="peroration", ...)`.
Same `delay` assignment rule as development.
Development lead voice: `LeadSchedule.lead_for(dev_index)`, except a far-point pile cell that opens a
LATER wave (a `pile` cause not abutting the entry before it) -- it takes the next voice the schedule names
that differs, so the second wave does not restate the first's cell (operator ruling 2026-10-02, duetto
D/37 bar 22 = bar 18; `entry_planner_spans.development_leads`).
Peroration lead voice: the schedule continues from development, `LeadSchedule.lead_for(dev_index)`,
the peroration taking the index after the last development entry.

**entry_bars:** For every EntrySpec constructed, set
`entry_bars = ceil(sum(pair.subject_durations) / pair.bar_length)`.
This value is constant for all entries in a plan (it depends only on
the pair, not on bar position or treatment) and is used by `note_writer`
to compute section extents without receiving `pair`.

**Register — active voices only:** For the lead voice and each CS voice
active in this entry (the one CS voice assigned by the pairing logic),
derive an initial `register` from `arc_planner.register_target`. Silent
voices (present in the piece but not participating in this entry) are
**not** included in `spec.register`. The register dict's keys are exactly
`{lead_voice} | {active_cs_voice}` — matching the domain.md invariant
on `EntrySpec.register`.

**Octave assignment:** After the register dict is finalised, compute
`spec.octaves` for each active voice using `assign_octaves`.

- For statement, imitation, augmentation, diminution, fragmentation,
  dialogue_invert: `spec.octaves[lead_voice] = assign_octaves(pair.subject_degrees, local_key, spec.register[lead_voice])`.
  `spec.octaves[cs_voice] = assign_octaves(pair.cs_degrees, local_key, spec.register[cs_voice])`.

- For stretto: `spec.octaves[lead_voice]` as above. For the CS voice:
  `spec.octaves[cs_voice] = assign_octaves(pair.subject_degrees, local_key, spec.register[cs_voice])`
  (the stretto imitating voice plays the subject, so octaves are assigned
  over the subject degree sequence in the CS register).

- For inversion: compute the inverted degree sequence first:
  `anchor_degree = pair.subject_degrees[0]`;
  `inv_degrees = [((2 * anchor_degree - d - 1) % 7) + 1 for d in pair.subject_degrees]`.
  Assign `forward_octaves = assign_octaves(pair.subject_degrees, local_key, spec.register[lead_voice])`.
  `anchor_midi = degree_and_octave_to_midi(anchor_degree, forward_octaves[0], local_key, raise_lt)`.
  For each inverted degree `inv_d` at index `i`, find octave `o` that minimises
  `abs(degree_and_octave_to_midi(inv_d, o, local_key, raise_lt) - (2 * anchor_midi - degree_and_octave_to_midi(pair.subject_degrees[i], forward_octaves[i], local_key, raise_lt)))`.
  `spec.octaves[lead_voice] = [o_0, o_1, ..., o_n]` (the inversion octaves).
  `spec.octaves[cs_voice]` as per statement case, over the FREE COUNTER-LINE's degrees and pitch levels
  (`counterpoint.inversion_counter`, #0368), never the countersubject's: Bach sets free counterpoint
  against an inverted subject (19 of 23 tolerant statements, none the countersubject inverted).
  The renderer's `apply_treatment` for inversion reads these stored octaves
  directly; it does not recompute them.

**Scope of S10 and S11 (`entry_planner_registers._registers_for_entry`):** both checks apply to
each pair of voices adjacent top to bottom in the formation's vertical order
(`common.imitative_parts.vertical_order`: part order under `Formation.partner_side`'s interim;
nvoice_parts.md S10.6 item 121) whose two parts share ONE body
(`formation.pair_class(a, b) == PAIR_SHARED`) and are not both home-seated (`PartSpec.apex_above`
declared on both). A pair on two bodies, or of two home-seated parts, is the homes' to place
(T1, `weave_place.home_seat`), so no order or proximity is planned for it here.

**Register separation check (S10):** After deriving registers for all
active voices in this entry, assert that for every such pair of voices
(voice i, voice j), voice i above,
the minimum MIDI pitch of voice i's
register exceeds the minimum MIDI pitch of voice j's register by at
least 3 semitones. If not, raise `ValueError` naming the two voices
and their computed register bounds. Adjacent parts on one body whose targets overlap are seated jointly within their existing planning bands. The planner preserves each target's width and minimises squared distance from the arc targets. The separation check then verifies the resulting bounds.

Each voice's line is then fitted by `fit_register(degrees, key, register, instrument_range,
voice, bar)`, which returns the register unchanged when `register_fits` holds, and otherwise
tries in order:
1. Symmetric widening by 3, 6, 9, ... semitones, clamped to the instrument's range.
2. An octave shift up, then down (kept only when at least `MIN_REGISTER_WIDTH`, 7, wide).
3. The instrument's full range.

If all three fail, raise `ValueError` naming the voice,
the key, and the bar. This raise indicates an inconsistent plan — a
subject that genuinely cannot be placed in any octave that fits the
instrument and the arc register target. It is not a routine musical
situation.

**Register proximity check (S11):** After S10 passes, assert that for
every pair in S10's scope (higher voice i, lower voice j), the gap
between the floor of the higher register and the ceiling of the lower
register does not exceed 16 semitones:
`register[i][0] - register[j][1] <= 16`.
If this is violated, compress the registers toward each other in equal
steps of 1 semitone (raising `register[j][1]`, lowering `register[i][0]`)
until the gap is <= 16, stopping before either register narrows below 7
semitones or the S10 non-overlap invariant (>= 3 semitones between
`register[i][0]` and `register[j][1]`) would be broken. If compression
cannot satisfy both the 7-semitone minimum width and the 16-semitone
proximity bound simultaneously, raise `ValueError` naming the two voices,
their arc-derived registers, and the gap. A gap above 16 semitones places
the voices more than a major tenth apart at their closest approach, which
in a two-voice keyboard texture produces independent monodies rather than
counterpoint.

No entry may overlap with a cadence's bar range. If a development entry
would land inside a cadence, it is shifted 1 bar earlier.

### `treatment_for(*, span: str, cause: str, ledger: ExhibitionLedger, station: str | None, on_structural_arrival: bool) -> tuple[str, Combination | None]`

The DEVICE an entry enters under, and the ledger COMBINATION it exhibits (fingerprints W2,
`docs/Tier4_Specs/fingerprints_w2_devices.md`). The tension-band table this replaces gave the
tightest device to every development entry above `STRETTO_DEV_TENSION` and another to the
peroration, so a piece's devices were a function of `f(bar / total_bars)` and one combination
could sound three times. Both constants are RETIRED with the table.

The piece's `ExhibitionLedger` is built ONCE in `imitative.build_spans`
(`planner.exhibition_ledger.build_ledger`) and already encodes the pair's certification AND the
genre's device schedule, so neither reaches here. `station` comes from
`DevelopmentPlan.station_for`; `cause` is carried for the trace alone.

| span | station | result |
|---|---|---|
| `exposition` | any | `("statement", None)` |
| `development` | `first_arrival` | the ledger's inversion, else a statement |
| `development` | `far_point_pile`, not on a structural arrival | the next pile combination, else a statement |
| `development` | `far_point_pile`, ON a structural arrival | `("statement", None)` |
| `development` | `None` | `("statement", None)` |
| `peroration` | `peroration` | the best certified self offset whose overhang lands on a beat (the best of all where none does; ruling 2026-10-02), else a statement |

A stretto states the subject in BOTH voices, so it has no independent bass to plant a structural
arrival's chord root -- which is why the pile refuses one there, and why the INVERSION may stand
on an arrival (its constructed counter-line can, #0368, ruling 2026-08-07). The peroration
ASSERTS that it is not on an arrival: W1's journey reservation makes the recap at least one
subject after the tonic return, so no branch is needed.

There is no fallback: `device_proposals` returns exactly the planned treatment (ruling
2026-08-24). An entry whose best candidate still carries a checker ERROR refuses the SUBJECT: the
planner asserts and the block path's plan walk draws the next (`driver_weave.plannable`,
plan_execute.md S7.4.1 (C)). A struck 2nd on the entry's last notes, a voice sounding up to an
episode not yet planned, is OPEN and no fault of the seat: the episode settles it (S7.4.1 (A)). The ledger owes at most one OFFSET per entry, and `_build_entry(delay_candidates=[offset])`
seeds the anchor grid with that offset alone -- the sweep certified this combination, and a
cleaner-sounding neighbour would be a different one.

### `register_fits(degrees: list[int], key: str, register: tuple[int, int]) -> bool`

Returns True if `assign_octaves(degrees, key, register)` keeps every note of the one line inside
`register`. It returns False at once for an empty or inverted register (`lo >= hi`) and when no
octave places the first degree inside it. It judges one line at a time; the instrument's range
reaches it through the register `fit_register` passes. Its callers are `fit_register`,
`cadence_planner_octaves` and `register_final_clearance`.

### `assign_octaves(degrees, key, register, first_target=None, last_target=None) -> list[int]`

Returns a list of octave integers, one per degree, using a greedy
nearest-octave strategy.

Algorithm:
1. Let `lo, hi = register`. `centre = first_target if given else (lo + hi) // 2`.
   `raise_lt = (parse_key(key)[1] == "minor")`.
2. For the first degree, try every octave from `MIDI_OCTAVE_MIN` to
   `MIDI_OCTAVE_MAX`. Pick the octave `o` such that
   `degree_and_octave_to_midi(degrees[0], o, key, raise_lt)` is closest
   to `centre` and the resulting pitch is within `[lo, hi]`.
   Raises `ValueError` if no octave satisfies the range constraint.
3. For each subsequent degree at index `i`, compute `prev_midi` from
   the previous degree and its assigned octave. First enumerate only
   octaves whose resulting pitch lies within `[lo, hi]`; among those,
   pick the one nearest to `prev_midi`. If no in-register octave exists,
   expand the search to include pitches in `[lo - 12, hi + 12]`
   (one-octave tolerance beyond the target). If still no octave is found
   within that extended range, pick the globally nearest octave regardless
   of register. Among ties at any stage, prefer the lower octave.
   This policy keeps subsequent notes inside the register wherever melodic
   motion permits, preventing indefinite drift.
4. When `last_target` is given, the LAST degree is aimed at it instead of at
   `prev_midi` — same pools, same tie-break. It is for a line whose structural
   note is where it ARRIVES rather than where it starts: the final cadence's bass
   root, which P1.3 grounds and the forward walk otherwise leaves wherever
   proximity puts it (#0417). None leaves the walk byte-identical.
5. Return the list of octaves.

This is L025-compliant: every MIDI pitch is computed from an explicit
(degree, octave) pair, not from proximity or bounds inference.

---

## Design Decisions

**Vertical placement is role-aware (register-collision fix, 2026-07-18).**
`_fit_and_assign` anchors the counter voice a clean interval from the lead's realised
opening pitch, on the side the FORMATION seats it (`Formation.partner_side`; the parts core's K10):
a CS whose part sits above the lead's rides ABOVE the lead, one below it below. Anchoring below
unconditionally collapsed the upper
voice into the lower's octave whenever the LOWER voice led the subject (the answer's soprano
CS over a bass-led subject must ride above it, invertible counterpoint). The development
realisation gate (`_search_anchor_grid`) then adds a **register-collision tiebreaker**
(`entry_planner_crossing.muddy_crossing_count`) ranked AFTER errors/warnings: among fault-equal
candidates it prefers the one whose two voices do not smear (interval outside the open band
(-octave, minor-third)), so it never trades a clean vertical for a fault and ignores clean
octave crossings. STRETTO is EXEMPT -- its vertical is the canon's device, not a free register
choice, and optimising it drove the follower to a register extreme that broke the
(episode-planned-later, grid-invisible) entry seam (historically a ricercar physical-leap
regression, before that ceiling was excised). This
covers the ENTRY register only; the episode voice-exchange smear is a separate subsystem
(workflow/findings/0169).

**Tension-band decisions (historical).** Two decisions recorded here belonged to the retired
tension-band table: a peroration stretto gated by a 0.6 tension threshold, and inversion assigned
to development entries at tension 0.5-0.7. Both went with the table (fingerprints W2); the device
an entry enters under is now its station's, from the exhibition ledger (`treatment_for`, above).

---

## Tests

The real `check_*` names, and what each holds the module to.

| test | holds |
|---|---|
| `entry_treatment_test::check_treatment_table` | the station table above, including that a placed combination is not placed twice |
| `entry_treatment_test::check_the_peroration_refuses_a_structural_arrival` | the peroration's assertion (no branch) |
| `entry_treatment_test::check_peroration_reserves_a_pre_cadential_bar` | #0035: the recap slot is free and the peroration never lands flush |
| `entry_treatment_test::check_a_blocked_recap_refuses_rather_than_sliding` | MUST REJECT: the retired one-bar-prep fallback |
| `formal_planner_test::check_plan_*` | coverage, octaves, the appended final, the tonal answer's windows |
| `stretto_delay_test::check_pile_entry_exhibits_the_next_mirror_stretto` | the pile takes the ledger's combinations in build order |
| `stretto_delay_test::check_arrival_entry_never_takes_a_stretto` | the structural-arrival refusal |
| `stretto_delay_test::check_peroration_takes_the_best_on_beat_self_offset` | the reservation of the best offset whose overhang lands on a beat |
| `development_lead_test` | the pile's later wave opens on another voice than the wave before (`development_leads`) |
| `exhibition_ledger_test` | build order, stations, and eight must-rejects |
| `plan_invariants_exhibition_test` | each combination once, all placed, each on its station |
| `plan_invariants_development_test` | every entry caused, every arrival stated, every arrival preceded by a joint |
| `development_layout_test` | the key-area layout (caps, apportionment, slices, the fit), the trade cells and the pile |
| `development_panels_test` | the panel-span histograms: six must-reject artefacts, and no span drawn under the floor |
| `development_links_test` | the link population in subject lengths, rendered at the subject, and its blend members |
| `development_ruler_test` | the equal-gap ruler and Bach's bound, and no composing plan above it over every imitative genre |
| `development_distribution_test` | D018: five seeds differ, and every arrival and entry is caused |
