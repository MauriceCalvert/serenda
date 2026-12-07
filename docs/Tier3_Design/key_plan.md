> **Record note (2026-10-02):** this is the key-plan design as it stood at its STOP (S9). **ABANDONED for good
> 2026-10-02 late** after the FX dry-run failed its criterion (S9 end). Its measurement scripts and outputs live in the lane's gitignored `output/key_plan/` folder; the core readings were reproduced by the committed ruler `tools/key_stays_ruler.py` (`bach --works 772-786`, `plan <.trace>`, `sound <.note>`), deleted on 2026-10-07 (commit ae8557a7b; S9 end); git history keeps it.

# The key plan -- more, closer key changes (fingerprints charter item 33; design v1, 2026-10-02, lane D)

**Status:** DESIGN v1, before code. v0 took one critique round (2 FATAL, 6 MAJOR, 5 MINOR: S8 is the fold); a FATAL
licenses a second round, which v1 owes. Worktree `serenda-wt\key-plan`, branch `s/key-plan`, master `3c15e071c`.
Moved ahead of O and KB4 by the operator (relayed 2026-10-02), HIGH effort for this design round (his setting; the
build drops to medium). Every number here is produced by the `*.py` beside this file into the `*.txt` of the same name.

## 0 . Verdict

1. **Our planned development keys last 2.5-3x Bach's.** The plan's own interior key areas (`L1 KeyJourney` in the
   `.trace`, 12 inventions and 12 duetti, seeds 1000-1011, master): inventions p50 **10** bars (p90 11, max 14),
   duetti p50 **13** (p90 16, max 19), and the plan has only **2** interior areas per piece (p50). Bach's interior
   key areas, read HELD off `tKeyArea` (an area of 2+ bars in a new key), in his whole-note-bar movements (4/4,
   2/2): inventions p50 **4** (p90 8), sinfonias 4 (p90 6), with 3 interior areas per movement; his other metres
   p50 5 (p90 9-11). The duets: p50 5 (p90 10) in the three short-bar ones, 10 (p90 23) in BWV 805.
2. **Root 1, the duetto: the development's first key is the exposition's own dominant in 9 of 12 duetti.** The
   duetto's exposition labels are `[I, V]` (`composition_model/imitative.py:162-165`) and `draw_route` orders its
   2-3 development tokens by dwell, highest first (`imitative/imitative_journey.py:153`), so V -- the highest-dwell
   token -- opens the development: `A-E-E-Bm-A`, `C-G-G-Dm-C`, `F-C-C-Bb-F`, ... `merged_keys`
   (`planner/key_planner.py:32-42`) collapses the repeat, so the duetto's dominant runs on from the answer through
   the first development area: 14-19 bars in one key (A from bar 6 to 25 in D/1006). The route's length prior (30%
   three areas) is silently halved. Bob's *"A-minor loop bars 23-40 = the key plan, item 33"* (G/1001) is this
   class: the plan holds one key for 18 bars.
3. **Root 2, both genres: 2-3 development areas, split evenly.** `_ROUTE_LEN = 3` / `_LONG_ROUTE_PROB = 0.30`
   (`imitative_journey.py:47, 54`) and `base_journey`'s equal split (`key_planner_journey_shape.py:57-66`) over a
   30-40-bar invention or 44-50-bar duetto give 9-12-bar areas. Keys change only at arrivals: a same-key sequence
   steps diatonically, a tonicisation is chord-level (`secondary_target`), a panel never straddles an arrival.
4. **The design (KP1):** the route never draws a development key equal to the key before it (Root 1), and its LENGTH
   follows Bach's area length rather than a fixed 2-3: at resolve time the piece draws a Bach area length and the
   body length the planner will draw (the same pure seeded draw, called once), and the route takes as many
   development keys as the development span holds at that length, walked over Bach's held-key transitions. The
   placement (equal split, jitter), the area CONTENT (every area opens on a ground; today's devices and
   realisers), the reservation and the far point's pile are unchanged.
5. **The owed exchange (KP2):** shorter areas cannot seat today's exchange panel (its own statement + span +
   minimum, 9-12 bars). It moves to LS8 item 3's second way out, *the panel departs from its area's opening
   statement* (cost `entry_bars + span`: 4-6 bars), the ledger's panel and episode semantics unchanged.
6. **Not this design:** any new episode texture, any crossing panel (LS12), the sequence unit (W6 §3.6, dropped),
   the area-content rule v0 proposed (its evidence was head motifs, F1), the sinfonia and the trio formations
   (genre data keeps them on today's route; measured after), every spun Form.

## 1 . What binds it

- Charter §5.1 items 20, 22-33 (as v0 S1); the 2026-09-29 cross-references under item 33 (the refusal family at the
  conditioned development draw over exchange@8; published 003's 4-bar subject; *"the key plan cannot land without
  also changing how the exchange panel sits"*).
- LS8 item 3 (`algorithmic_fingerprints.md` §4 W1): the three ways out for the owed exchange; v1 takes the second.
- `workflow/way_of_working.md`: written prediction, one confirming compose per stage, Bob gates the FORM (item 33),
  Bach precedent overrides Bob; E011 does not bind a ruled change.
- L017 (the key path is resolved once, at resolve time): the statement gate certifies the subject pair in every key
  of `subject_key_path` (`subject_generator/subject_dcp_statement_gate.py:179`), so the KEYS cannot move to plan
  time; only their count is read off a length draw (F3 below).

## 2 . The measurement

### 2.1 Bach (canonical.db; `bach_held_areas.txt`, `bach_areas_v1.txt`)

Held reading: `tKeyArea`'s per-bar detector (`interpret_keyarea.key_areas`, a 5-bar window) coalesced, a new area
only at 2+ bars in a new key; interior = neither first nor last. By metre class, because the detector works in bars
(F4): the whole-note-bar class (4/4, 2/2) is the one our 4/4 pieces compare with.

| | class | movements | body bars p50 | interior areas p50 | interior bars p50 / p90 | interior areas closed by their own PAC/IAC |
|---|---|---|---|---|---|---|
| inventions | 4/4 | 8 | 24 | 3 | 4 / 8 | 6 of 27 (all metres: 11 of 57) |
| inventions | other | 7 | 34 | 4 | 5 / 11 | 5 of 30 |
| sinfonias | 4/4 | 7 | 24 | 3 | 4 / 6 | 6 of 24 |
| duets | 2/2 (805) | 1 | 108 | 7 | 10 / 23 | 4 of 7 |
| duets | other | 3 | 73 | 12 | 5 / 10 | 18 of 46 |

The duets are 4 movements (BWV 803 alone gives 27 of 50 interior areas): below the floor of 16, evidence only (C3).
The 2026-09-24 record's "at most 6 bars mid-piece, 41/41" is not reproduced by this ruler; its source is not in the
docs. This design targets the ruler stated here.

### 2.2 Ours (master; `ours_plan_areas.txt`, `ours_held_sample.txt`)

| | pieces | body p50 | PLANNED interior areas p50 | planned interior bars p50 / p90 / max | detector-held interior p50 / p90 / max |
|---|---|---|---|---|---|
| inventions | 12 (seeds 1000-1011) | 35 | 2 | 10 / 11 / 14 | 5 / 12 / 19 |
| duetti | 12 (seeds 1000-1011) | 47 | 2 | 13 / 16 / 19 | 5 / 12 / 18 |

The detector splits some planned areas (a sequence that tonicises reads as a 2-3-bar held key), which is why the
detector medians sit near Bach's while the TAILS (p90 12, max 18-19) do not: Bob hears the long planned areas. The
gate reads BOTH: the plan's areas (the decision) and the detector's tail (what sounds).

## 3 . The design

### 3.1 KP0 -- the ruler as data and code (dark)

- `tools/mine_key_stays.py <slice>` -> `data/mined/<slice>/key_stays.yaml` (schema-gated): per movement its metre
  class, body bars, HELD areas (start, length in bars, key as a Roman token relative to home, closed by its own
  PAC/IAC or not), and the held-key TRANSITIONS (from-token -> to-token, per home mode). The detector and the held
  rule are the corpus's own (`interpret_keyarea.key_areas`, `panel_layout`'s reading), imported, never copied.
  Slices `inventions` (15, the source the duetto and the invention draw from: C3) and `sinfonias` (evidence).
- `tools/key_stays_ours.py`: the plan's areas from `.trace` (`L1 KeyJourney`) and the detector-held areas from the
  `.note`, beside the slice's Bach numbers; a diagnostic for the gate, never a target.
- No `src/` reader: byte-identical by construction; Q1 proves it.

### 3.2 KP1 -- the route: no repeat, Bach's length (note-moving: inventions and duetti)

Under a genre data key (`journey: {draw: held_walk, slice: inventions}` in `invention.yaml` and `duetto.yaml`; the
sinfonia, which shares the Form, keeps `draw_route` -- F8):
1. **No development key repeats the key before it.** The exposition's last key is excluded from the first
   development token, and the walk never steps to the key it stands in. (This alone is Root 1's cure; it would be a
   fix on its own if KP1 did not land.)
2. **The length.** At resolve time (`ImitativeModel.journey_labels`), the piece draws ONE area length `L` (bars) by
   inverse-CDF over the slice's per-movement median interior held length in the whole-note-bar class (8 values: 3, 3, 4,
   4.5, 6, 6, 7, 8 bars, median 5; D018, its own salted stream), and calls the planner's own body-length draw (`genre_length.draw_debt_body_bars`
   with the brief's seed and genre -- pure, the same call `formal_planner._resolve_body_length` makes, so the two
   agree by construction; refused by name for a genre on the MINED length route, whose draw needs the close at plan
   time). The development span is that body minus the exposition and the return reservation
   (`imitative_reservation`, the same arithmetic); the route takes `N = max(2, min(round(span / L), span // min_area))` development keys, `min_area` the
   reservation's own per-area floor (`imitative_reservation`: entry + `MIN_EPISODE_BARS` + the carried cadence), so a
   short `L` can never ask for areas the fit check refuses.
   The body may still be raised by `minimum_body_bars` afterwards (more arrivals, a higher floor); then the areas
   are longer than `L` by that raise, which the gate reports.
3. **Which keys.** A walk over the resolvable alphabet weighted by the slice's held-key transitions from the current
   token (per home mode), no immediate repeat, revisits allowed (BWV 772: C G Dm Am D Dm C F C). The mode guard
   (`keeps_home_mode_dominant`, 0.44) is checked on the walk under the placement plan_spine will give it (the
   shape, unchanged -- F10 does not arise because placement is unchanged); a walk the guard refuses is re-walked on
   the next salted draw, at most `WALK_ATTEMPTS_MAX` (data), then refuses by name (L030).
4. **Placement unchanged:** `base_journey`'s equal split of the middle and `jittered_journey`'s +-2 (F11 does not
   arise: no drawn lengths are placed, only a count).
5. **The far point** is the farthest key the walk reaches (`development_stations`, unchanged); its pile's room is
   the reservation's (O3, unchanged), exempt from `L` (F9).

### 3.3 KP2 -- the owed exchange departs from its area's opening statement (note-moving: the same pieces)

Today an exchange panel needs `entry + shortest span + minimum` bars in ONE area (the draw's refusal text,
`development_draw.py:211-240`): 9-12 bars, which KP1's areas no longer hold, so KP1 alone would RAISE the refusal
family. KP2 takes LS8 item 3's second way out: an exchange-capable panel may take its model from the area's
OPENING STATEMENT (the ground) instead of a statement of its own, so it costs `entry_bars + span` (a 2-bar subject
with a 3-bar sequence: 5 bars; a 4-bar subject: 6-7). The panel, its exchange, the ledger station `panel`, the
draw's condition 2, the stamping (`episode_planner_build`) and `device_attest` are unchanged: only the fit check's
arithmetic and the placer's choice of the panel's model move. Bach: 3 of 30 sequences depart on the preceding
statement (fact 4) -- rare in Bach, but the only one of the three ways out not refused (the reserved area, item 22;
the crossing, LS12).

### 3.4 The carried cadence (F5)

The invention carries a cadence bar at every interior arrival (`invention.yaml:101-104`); Bach closes 6 of 27
whole-note-bar invention areas (11 of 57 overall) with a cadence in their own key. With 4-6 arrivals the invention
would cadence every 4-5 bars. v1 keeps the carried cadence EXACTLY as it is (no new rule), measures the cadence
rate at the gate, and asks him (Q2) whether to thin it to Bach's share as the next step. The area floor stays the
reservation's (`entry + MIN_EPISODE_BARS + carried cadence`).

### 3.5 What does not change

Area content (every area opens on a ground: `development_tiler` `lay_out` intact, F7), the devices, the episode
realisers (W6 §3-§3.4 as on master), W3's approaches, the exposition, the peroration, the close, the subject and its
library, the sinfonia, every spun Form, canons.

## 4 . Prediction (registered before code)

- **KP0:** every Q1 file byte-identical; the artefact reproduces `bach_areas_v1.txt`'s inventions rows exactly.
- **KP1 + KP2, on the 24-piece sample (inventions and duetti, seeds 1000-1011) and Q1 (all sets):**
  - moves every invention and duetto (Q1: I, N2's invention, X's duetto, DA, every CS duetto, B 004/005, B 003 if
    it composes); nothing else moves (every sinfonia, spun, solo and canon file byte-identical).
  - planned development keys per piece: inventions 3-6 (p50 4), duetti 4-8 (p50 6) (from 2); planned interior bars
    p50 4-6, p90 <= 8 (from 10 / 13); max <= 10 except a far point holding its pile (reported by name).
  - no duetto journey repeats the exposition's dominant (9 of 12 today -> 0).
  - detector-held tail: p90 <= 9, max <= 12 (from 12 / 18-19).
  - the refusal family: the 12 seeds composes 12/12 as today; seeds 1000-1039 in D and Dm: invention refusals from
    8 (1003m, 1017, 1018, 1023-1025, 1027, 1037) to <= 2; duetto from 3 (Dm/1004, 1017, 1034) to <= 1; published 003
    composes.
  - E010: no new error kind; the episodes per area fall (more areas, same body), so same-key panels are fewer and
    shorter -- Bob should hear fewer, not new, sequence statements.
  - Cadences: the invention's interior arrivals all carry a cadence (unchanged rule): reported (Q2).
- **Hard stops:** a sinfonia/spun/solo/canon byte moving; a refusal count above today's; a new error kind; Bob
  naming cell saturation, a denied dominant, or "a string of entries" with no episodes (the v0 risk); a second
  recompose on one stage; tuning `L`, the floor, a cap or the attempt bound to pass the ruler.

## 5 . Coordination

Lane C: one shared file, `composition_model/imitative.py` (their M3c.3 hunks at `plan_entries` / `entries_sounding`,
far from `journey_labels`); M3c.3 re-sweeps the 4-4_1bar library frame, so KP1 rebases onto it when it lands. T2 and
the organ trio do not opt in. Lanes A and B: no overlap (their files are spun). Files KP1/KP2 touch:
`imitative/imitative_journey.py` (or a new `imitative/imitative_walk.py`), `composition_model/imitative.py`
(`journey_labels`), `planner/genre_length.py` (read only), `planner/development_{draw,tiler,placer}.py` (KP2's fit and
model), `data/genres/invention.yaml`, `duetto.yaml`, the new mined artefacts and tools.

## 6 . Questions for him (few, with defaults)

- **Q1 (the duetto's first development key):** Root 1 is cured by KP1.1 alone, in a fix that moves every duetto
  whose route repeats V. Default: it lands WITH KP1 (one move, one Bob read), not before.
- **Q2 (cadences):** after KP1, thin the invention's carried cadence to Bach's share (about 1 interior area in 4-5)?
  Default: not in this design; measured and asked with the numbers.
- **C2 (the spun preludes' literal repeats, lane B's Chaz):** prelude_arch plans ONE key by design, so its
  window-for-window repeats (Eb_1016 bar 25 = 30, Bb_1010 bar 13 = 23 at the M1w gate; to re-locate) are not a route
  fault. Out of scope; reported to him with that reading.
- **C3 (the duets below the floor):** the duetto draws `L` and the transitions from the INVENTIONS slice (15
  movements, below 16 too: the inventions' own `floor_exception` question; the invention's journey dwell already
  reads it, `invention_journey.yaml`). Default: the inventions slice, stated.

## 7 . Stages

KP0 (dark, tools + artefact) -> rebase onto lane C's M3c.3 -> KP1 + KP2 as ONE note-moving stage (KP1 alone raises
the refusal family, so it never lands without KP2) -> gate: Q1 all sets, the 24-piece sample and seeds 1000-1039 in
D/Dm (refusals), E010, the ruler, Bob on a few pieces chosen for risk (duetto G/1001, an invention that refused today,
published 004's duetto), Chaz, renders of what moved to `d:\downloads\serenda\KP_*` from the tree that lands.

## 9 . STOP after critique round 2 and the simulation (2026-10-02)

**Round 2 (the last) left one FATAL, on KP2:** an exchange panel is one cell at its own start
(`development_ground.py:47-51`, asserted in `development_placer.py:97-100`); a panel departing from the ground
before it either merges into the ground's link (`device_at_gap` names the gap LINK, so the exchange is never
rendered and `_assert_exhibition_fits` refuses, `episode_planner.py:166-176`) or shrinks the ground below the
realiser's minimum. The only route to `entry + span` is the panel OPENING an area as its arrival statement, which
breaks "every area opens on a ground" (`development_tiler.py:113-114`) and still needs a trailing ground of
`minimum` unless the area fills exactly (`development_ground.py:62`). Majors: N must be computed over the shape's
middle, not body minus reservation (M-1); the journey resolves before the metre and the subject length, and
`bars_range` lives in `formal_planner` (an import cycle) (M-2); target the planned TAIL, not Bach's detector median
(M-3); a 4-5-bar statement + episode + cadence clock is "a string of entries", so Q2 must be asked BEFORE the build
(M-4).

**The simulation (no code; briefs pin `key_journey` on the unchanged engine; `sim_kp1.txt`, `sim_root1.txt`,
`sim_plan_areas.txt`):**

| route | composes | planned interior bars p50 / p90 / max |
|---|---|---|
| master (drawn) | inventions 12/12, duetti 12/12 | 10 / 11 / 14 and 13 / 16 / 19 |
| Root 1 alone (the repeated V replaced, length kept), the 9 duetti that repeat it | 7 / 9 | 10 / 12 / 14 |
| KP1's Bach-length walk (inventions I-I-V-vi-ii-IV-I, duetti I-V-vi-iii-IV-ii-V-I) | inventions 4/12, duetti 2/12 | 5 / 8 / 9 (Bach 4/4: 4 / 8) |

Refusals, all at the conditioned development draw: "too few exchange panels", "a key area cannot hold its slice",
"the key areas cannot seat this walk", "no ground block". So the target is REACHABLE at plan level -- where the
longer route composes, its areas are Bach's -- and the DEVELOPMENT LAYOUT is what refuses it: the owed exchange
panels (invention exchange@8; duetto [8, 10, 12], #0496 axis 1), each area's slice, and the far point's pile, none
of which fit 4-5-bar areas. Even Root 1 alone adds 2 refusals in 9.

**This is a hard stop (way_of_working: the analysis says this is hard because the owed devices cannot seat in
Bach-length areas), and the next decision is his.** Options, as asked:
- **A. The exchange opens an area** (round 2's restated KP2): an exchange panel may open a non-far-point area as
  its arrival statement, with a remainder rule and "every area opens on a ground" amended; designed against the
  code and dry-run on the simulated journeys before any build. Bach: his exchanges return in a new key (16/17,
  16/19), but rarely on the head (3 of 30 sequences start on an entry).
- **B. The owed exchanges are rethought** (his #0496 axis 1): e.g. the duetto owes fewer than three, or an exchange
  may sit in the return area -- his ruling to make.
- **C. Root 1 only, now:** the duetto never draws its exposition's dominant as its first development key; planned
  max 19 -> 14, the V block gone, 2 refusals in 9 accepted (or cured with A/B later).
- **D. Pause the key plan** until the episode layout is redesigned with it (W1/W6), as item 20 already ties links
  to it.
- Q2 (the carried cadence at every invention arrival: thin to Bach's ~1 in 4-5?) is owed before A or B builds.

KP0's ruler (`tools/key_stays_ruler.py` + test) is built and lands now (tools only, dark). (Deleted 2026-10-07: S9 end.)

**RULED 2026-10-02 (his answer, relayed by the summary session): C and Q2; A, B and D not chosen.**
- **C, Root 1: built, gated, and STOPPED -- not landed.** Built as `_leave_the_exposition` in `imitative_journey`
  (the development's first key never the exposition's last: the two first dwell-ordered keys swap, so V returns
  later). Only the duetto moves. Measured on the same tree before and after: the 12-seed sample 12/12 -> 10/12; seeds
  1000-1039 in D 38/40 -> 32/40, in Dm 39/40 -> 38/40; and on Q1 (all sets, `D:\q1\kp_c_q2`) it REFUSES duetto G/1000
  -- every CS consort duetto (9 that composed), X's duetto, SQ G/1000 -- his APPROVED duetto D/37 (DA), and SQ C/1000,
  C/1001, G/1001: 15 Q1 duetti that compose on master. Every refusal is one class: the owed exchanges [8, 10, 12] lose
  the area that seated them ("too few exchange panels", "a key area cannot hold its slice"). The cause, now exact:
  the "fused V block" is not a merge artefact -- G/1000's `I V V ii I` merges to `I V ii I`, the same plan as never
  drawing the second V -- it is the answer's V area serving as a MIDDLE area under the even split. Any Root-1 cure
  adds a middle area, and with it the core conflict (Bach-length areas cannot seat the owed devices). The variant
  that replaces V (`I V vi ii I`) refuses G/1000 too. His acceptance ("2 refusals in 9") rested on the 9-seed
  simulation; the Q1 cost is far larger, so this goes back to him. Under L030 none of this is a fallback question:
  the seeds refuse by name, and the duetto's length (2026-08-24) and `deploy_exchange` (#0496) are his.
- **Q2: built, gated, REFUSED by Bob 2/2 and STOPPED -- not landed.** Built as designed (S11 below:
  `data/cadences/policy.yaml` `carried_interior: {share: 1/5, minimum: 1}`, `cadence_planner_placement.carried_budget`).
  On Q1 (`D:\q1\kp_c_q2`) it moved exactly the inventions, 0 errors (5 before), no new refusal -- as predicted. Blind
  Bob refused both inventions he read on the hard stop registered in S11, *the piece does not breathe*: invention
  C/1000 -- "bars 9-27 have no arrival at all ... nineteen bars of unbroken spinning", the demoted bar-17 arrival
  "passed straight through"; published 005 -- "after bar 13 there is no breath for 26 bars ... at least one more real
  cadence between bars 14 and 28". Not a Bach override: Bach thins his cadences inside SHORT areas whose arrivals come
  every few bars (held-area p90 8 in his 4/4 inventions), so a thinned Bach invention still arrives often; ours thins
  them inside 10-13-bar areas and leaves 19-26 bars with none. The cause is the same as Root 1's: Bach's cadence rate
  only fits Bach's area lengths (the residue below), so Q2 waits for it.
- **The OPEN RESIDUE (his instruction: recorded, not built).** The length gap stands: our planned development keys
  still last p50 10 bars in the inventions and 13 in the duetti (max 14 / 19; Root 1 would make the duetti 10 / 14,
  and is stopped above) against
  Bach's 4 (his 4/4 inventions, p90 8), with 2-3 keys per
  piece where he has 3 at a third shorter length. Closing it needs the owed devices to seat in Bach-length areas
  (options A and B above), which he did not choose: the #0496 exchange layout stays as ruled for now.

**RULED A (relayed 2026-10-02 late): the owed exchange OPENS a key area -- dry-run only. It FAILED its criterion;
nothing is built.** Design and prediction: the lane's `output/key_plan/design_A.md` (A1: a panel may open an interior
area -- not the home area, the first arrival's or the far point's -- as its arrival statement, no ground in front;
A2: a panel-opened area takes its panels' bars, any remainder a ground of at least `minimum`, a remainder in
(0, minimum) refuses, L021; A3: such an area seats `len // minimum` panels, still at most `area_max`; A4: the device
budget charges a ground only to the areas that cannot open on a panel). His criterion, stated before the run: every
duetto and invention that composes on master still composes (D/37, SQ C/1000, C/1001, G/1001 named) WITH Bach-length
areas (planned interior p50 <= 6, p90 <= 8). The harness (`dryrun_A.py`) patched A1-A4 into `planner.development_draw`
in memory and composed every piece in-process on a pinned Bach-length journey (invention 4, duetto 5 development
keys, no key repeating the one before it); 89 distinct pieces: the Q1 duetti (G/1000 x 10 consorts, D/37, SQ C/G),
the 24-piece sample, the Q1 invention seeds. Tally `dryrun_A_tally.txt`:

| variant | duetti | inventions | G/1000 x consorts | D/37 | C/1000, C/1001, G/1001 | planned interior bars p50 / p90 / max |
|---|---|---|---|---|---|---|
| base (master's layout, Bach-length journeys) | 6/30 | 20/59 | 0/10 | refused | refused | 5 / 8 / 9 |
| A1-A3 | INVALID: 63 of its 71 refusals are MemoryError (run beside other sessions' Q1s) | | | | | |
| A1-A4 | 7/30 (3 of 8 plans) | 46/58 (G/1022 lost to the pool) | 0/10 | composes | refused | 5 / 7-8 / 9 |

- **The criterion fails on the duetto.** A1-A4 rescues the inventions (20 -> 46 of 59) but not the duetti (6 -> 7 of
  30): 23 duetti refuse, among them every G/1000 consort and three of the four named seeds. A1-A3 was not re-run: A4 is
  A1-A3 plus the budget, so it bounds what A1-A3 could seat, and it already fails.
- **Counted by independent plan, the duetto is 3 of 8.** The pinned journey is drawn from the seed, not the key or the
  consort, so the 30 duetti are 8 distinct area plans: G/1000's `[4, 5, 5, 6, 7, 3, 3, 8]` is one plan counted 11
  times. 3 plans compose (D/37 and the seed-1001/1004 plans), 5 refuse. "Composes" here is a `.note` written, not
  checker-clean (E010 was not read: the criterion already fails).
- **The refusal is the slice, not the budget.** Under A4 "too few exchange panels" (the budget A4 cures) dominates
  only 4 of 35 refusals; "a key area cannot hold its slice" dominates the other 31. The critic traced it to the
  design's own seam: `development_spread.slices` gives the grounds walked after an area's full quota to the NEXT
  area, so an area's slice opens on a panel only when two panels meet across a quota seam -- yet A3 seats
  `len // minimum` panels in every area that MAY open on one, so an area seated for a panel-first slice receives a
  ground-first one and overflows. On top of it, a 2-4-bar panel opening a 4-6-bar area leaves a 1-2-bar remainder,
  under the 3-bar `minimum` (L021). The duetto's three owed exchanges [8, 10, 12] (#0496) need three such areas plus
  the far point's pile; the inventions owe one and refuse only where every area is 4-5 bars.
- **The harness is faithful** (one critic, 2026-10-02): `lay_out_a`, `panel_caps_a`, `affordable_a` are the real
  functions plus exactly A1-A4, reached through their only call site (`development_draw` module globals; the spawned
  workers re-run the patch); nothing downstream assumes an area opens on a ground (the placer names a panel on an
  arrival `arrival`, `EveryArrivalStated` accepts it, travel hosts skip arrival cells, the exchange rides its panel's
  own gap) and every piece composed end to end, so no downstream refusal is hidden. A4's `min(3, segments)` charges
  one ground too many when the far point is the first arrival's area (errs toward refusing).
- **Where a piece composes, its areas are Bach's** (p50 5 against his 4, p90 7-8 against his 8): the length target is
  reachable; the owed devices' FIT is what refuses it -- the S9 conclusion, now measured with the exchange opening its
  area.
- **RULED A' (relayed 2026-10-02 night): the seam fixed, dry-run again, no build, L021 reported apart. It FAILED
  too.** A5 (`design_A.md` S5): the walk pointer keeps the grounds walked after a full quota as the filled area's
  trailing grounds when the next area may open on a panel, so an openable area's slice always opens on its panel.
  Harness `dryrun_A2.py` (A1-A4 + A5 in memory, under the machine lock, 8 workers: 16 died of MemoryError beside
  other sessions), every layout failure split into "overflow" and "L021 only"; tally `dryrun_A2_tally.txt`, 101
  pieces (B_005 dropped: its brief carries no seed, so neither run composed it; the first run also left no folder for
  the 12 sample duetti, so its 7/30 is the 30 Q1 duetti alone):

  | | duetti | of the 30 Q1 duetti | inventions | G/1000 x consorts | D/37 | C/1000, C/1001, G/1001 | interior p50 / p90 / max |
  |---|---|---|---|---|---|---|---|
  | A1-A4 + A5 | 10/42 (6 of 12 plans) | 7/30, as A4 | 45/59 (A4: 46; C/1015 flipped) | 0/10 | composes | refused | 5 / 7-8 / 9 |

  Every composed piece is error-clean (E010). **The seam was not the binding constraint.** Read on G/1000's draws
  (`dryrun_A2_why.py`): the caps count every panel at `minimum` (3 bars), but the panels are DRAWN at 4-5 bars
  (`draw_panel_bars`), so an 8-bar area "seats" two panels that need 9-10 bars, and a walked ground after a 4-bar
  panel in a 5-bar area needs 7. Master's caps carry the same mismatch; its 10-13-bar areas absorb it, and Bach-length
  areas cannot. A5 only moves where the overflow lands (into the filled area), which is why it changed one piece.
  **The L021 split (his ask):** of the 46 refused pieces, 30 (25 duetti, 5 inventions) have at least one draw that
  ONLY the short-block rule refused at layout -- a panel-opened area left with 1-2 bars -- and 16 have none, so
  relaxing L021 could not help them. In every refused piece the L021-only draws are the minority (0-21 of 64, median
  ~6, against 14-60 overflow), and the later conditions (W1 ruler, travel hosts, render) were never run on them, so
  "30 pieces" bounds what an L021 relief could rescue from above.
- **What this leaves him (asked, not built), superseding the A' line below:** the owed panels' drawn LENGTH (4-5
  bars, `development_panels`) against Bach-length areas (3-8 bars) is the residue -- B (fewer owed exchanges for
  the duetto, #0496 axis 1) or a panel length drawn to its area (a new design: the panel corpus is mined, so this is
  a grammar question), or D (pause). A second seam fix would be whack-a-mole: the caps, the slice and the fit are one
  packing problem and want one design.
- **(superseded by A' above)** (A') a second dry-run of A with the slice seam fixed -- `slices` cuts a
  panel-opened area's slice at its panels, so A3's seat and the slice agree (the critic's major; it attacks 31 of 35
  refusals but not the L021 remainder, so the duetto may still fail); (B) the owed exchanges rethought (#0496 axis 1:
  fewer for the duetto, or an exchange in the return); (D) pause. Root 1 and Q2 stay stopped behind the same residue.

**RULED PK (relayed 2026-10-02 night): "a panel's length is drawn to FIT its key area, treated as one packing
problem (caps, slicing and fit together)"; measure Bach first, design, one critique, dry-run, no build. It FAILED
the criterion, by much less.** Lane files `output/key_plan/`: `design_PK.md` (design, prediction, the fold),
`bach_runs_in_areas.py/.txt` (the measurement), `dryrun_PK.py`, `dryrun_PK_tally.txt`.
- **The grammar question (Bach, 174 interior held areas, 70 floor-3 runs; inventions, sinfonias, duetti).** His run
  length does NOT vary with his key area's length: 3 bars is the mode at every length 2..12+ (4+ bars in 7 of 27
  runs in areas <= 5, 8 of 43 in longer ones). His short areas hold a run only in 5/24 (3 bars) and 7/23 (4 bars):
  they are mostly entries and free material. 25 of 70 runs overhang their area's end (cross the arrival; the
  crossing panel stays refused). So there is no corpus length-by-area model to draw from; the design draws within
  the MINED support, conditioned on fit.
- **PK (the design):** one packer replaces `panel_caps` + `apportion` + `slices` + `draw_panel_bars` + `lay_out`.
  The walk (unchanged, A4's budget) is cut into area slices by enumerating the feasible contiguous partitions under
  one cost model (a panel = entry + a supported span; a ground `minimum`; an opener where the area cannot open on a
  panel, A1; a panel-opened remainder 0 or >= `minimum`, A2/L021; Bach's `area_max` and home rule as constraints),
  ranked by D'Hondt's density vector, the best 8 tried per walk against the real pile, realiser, W1 ruler and
  travel hosts; each panel's span is drawn from its mined histogram restricted to the spans that still fit its
  area. One critic: no FATAL; folded the objective (whole density vector, 8 partitions), the genre gate a build
  would need (sinfonia/trio byte-identical), the corpus over-claims, and Bob's likeliest fault (below).
- **Result (101 pieces, A' population, machine lock):**

  | | duetti | of the 30 Q1 duetti | inventions | G/1000 x consorts | D/37 | C/1000, C/1001, G/1001 | interior p50 / p90 / max |
  |---|---|---|---|---|---|---|---|
  | A1-A4 + A5 (A') | 10/42 | 7/30 | 45/59 | 0/10 | composes | refused | 5 / 7-8 / 9 |
  | PK | 27/42 | 17/30 | 54/59 | 0/10 | composes | refused | 5 / 7 / 10 |

  80 of the 81 composed pieces are error-clean; duetto A/1005 carries one `literal_repeat` (bass, bar 14). Every
  remaining duetto refusal is "the key areas cannot seat this walk": the WALK, drawn before the packing from the
  grammar and A4's budget, has no feasible partition (G/1000: 29 of 64 walks; 26 more lack three exchange devices).
- **The cost the critic named, measured:** the fit draw distorts the mined spans -- accepted draws `D.sequence.down`
  3:4:5 = 37:27:11 against Bach's 17:2:2, `D.sequence.up` 3:4 = 53:26 against 9:3. Under A2's remainder rule a
  panel-opened area often admits one span, so the length IS drawn from the area -- the dependence Bach does not
  show. And the likeliest fault Bob would hear (not read: no build): short panel-opened areas are head statement +
  sequence + next key every 3-6 bars, never a free episode -- "never breathes" (Q2's refusal); the W1 ruler exempts
  those gaps (`development_ruler.py:80-87`), so no gate catches it.
- **The criterion fails (named seeds refuse) -> stopped, nothing built.** What is left is the walk: a packing that
  also draws the WALK area by area (the device sequence conditioned on the areas, not priced by grammar medians),
  or B (the duetto owes fewer exchanges), or D. Either way the span distortion and the breath risk above stand
  against PK as built here.

**PAUSED -- D, decided 2026-10-02 night** (by the summary session under his delegation, "make sensible decisions in
my place"). Three designs (A, A', PK) failed his criterion; the next step, the walk inside the packing, would deepen
a design whose own result predicts the fault he has refused (short areas that never breathe) and skews the spans
from Bach's. Nothing of A, A', PK or Root 1/Q2 is in the engine; the ruler (`tools/key_stays_ruler.py`) is (until its deletion on 2026-10-07: S9 end).
**The starting point for any redesign is the corpus finding, not the packer:** at Bach's lengths a key area is NOT
"a statement plus devices". His run length is independent of his area's length (3-bar mode at every length); his
short areas (2-4 bars) hold a run only one time in four or five and are otherwise entries and free material; and
over a third of his runs (25 of 70) cross into the next key -- the sequence is often the modulating agent, where our
engine keeps every panel inside one area (the crossing panel was refused). Our planner fills each area with owed
devices at fixed costs; Bach's short areas are mostly free continuation. A future design starts from WHAT A SHORT
AREA HOLDS in Bach (`output/key_plan/bach_runs_in_areas.py`, with S8 F1's caution that `tTheme` rows include head
motifs), and from where the owed exchanges sit relative to his arrivals, before any layout arithmetic. KB4 (lane B)
is unblocked by the pause.

**ABANDONED FOR GOOD -- FX (2026-10-02 late), the one attempt the standing rule allows (`way_of_working.md` Hard
stops, master `9f371df2c`).** Design, prediction and the Bach measurement: the lane's `output/key_plan/design_FX.md`;
harness `dryrun_FX.py`; output `D:\q1\kp_fx\FX.tsv`.
- **The ruling it tested (#0496 axis 1, "fewer", relayed 2026-10-02 evening):** the duetto owes fewer exchanges and
  the invention's owed exchange may be dropped where its areas cannot seat it, on the PK packer with Bach-length
  journeys. **The Bach number (design_FX.md S1):** all 92 mined exchange events in his 4 duetti and 15 inventions are
  at the OCTAVE, and 7 of the 15 inventions have none. The mined detector is blind to diatonic exchanges (it needs
  exact semitone shapes); a diatonic scan with a must-find fixture (`bach_exchanges_diatonic.py`) re-counts duetti
  93 octave / 1 tenth / 0 twelfth and inventions 40 / 2 / 6. So the number was one exchange, at the octave.
- **His correction before the run, "showcase wins":** the duetto keeps its full showcase -- `deploy_exchange:
  [8, 10, 12]` plus the stretto -- and its long key areas; the key plan does not apply to duetti. **#0496's "fewer"
  is withdrawn for the duetto.** FX was scoped to the inventions (owe [8], drop it only when the development draw
  refuses), with the criterion: all 59 inventions of the PK population compose. Predicted 58-59/59.
- **Result: 54/59, 0 pieces dropped the exchange; the criterion fails.** All 54 composed are error-clean (E010). The
  5 that refuse all compose on master: Am/1001, C/1001, Dm/1001 and G/1001 ("the key areas cannot seat this walk" x60,
  "no ground block" x4) and G/1022 ("cannot seat this walk" x30, "a W1 run above the bound" x31, "no ground block"
  x3). Each was re-composed owing NO exchange and still refused, so the wall is not the exchange: it is the walk
  packed into Bach-length areas itself -- PK's own residue (the walk drawn before the packing), which FX left alone.
- **Disposition:** the key plan is abandoned, not paused. Nothing of Root 1, Q2, A, A', PK or FX is in the engine;
  the ruler (`tools/key_stays_ruler.py`) stayed until 2026-10-07, then was DELETED with his approval
  (`workflow/survey_2026-10-07_constraints.md` § 4: no reader; git history keeps it). The length gap (our development areas p50 10 / 13 bars against
  Bach's 4) is the recorded residue; the corpus finding above (what a short Bach area holds) is where any future
  design would have to start, on a new basis only.

## 8 . FOLD of critique round 1 (2026-10-02)

- **F1 FATAL (entry-led evidence = head motifs):** accepted. `tTheme` subject rows average ~0.31 whole notes and fall
  in most bars; KP2's v0 area-content rule is DROPPED. Area content stays today's.
- **F2 FATAL (exchange-as-entry relabels; the fallback is item 22):** accepted. KP2 is now LS8 item 3's second way out
  (S3.3); the ledger's panel semantics unchanged.
- **F3 MAJOR (keys at resolve, length at plan):** S3.2 item 2: the count is read off the planner's own pure length draw
  called at resolve; keys stay at resolve (L017; the statement gate reads them).
- **F4 MAJOR (metre skew; duplicate pieces):** S2.1 by metre class; S2.2 re-measured on 24 distinct seeds (the Q1
  sample had I_C = N2_C and repeated CS duetti).
- **F5 MAJOR (cadence per arrival):** S3.4: kept, measured, asked (Q2); the floor is the reservation's.
- **F6 MAJOR (saturation returns):** v1 adds no episode-only area and no new realiser; areas keep today's content, so
  same-key panels get FEWER and shorter. Saturation stays a named hard stop in Bob's read.
- **F7 MAJOR (lay_out broken by "no ground"):** no longer arises (every area opens on a ground). The equal-gap ruler's
  forced-gap exemption for short areas (`development_ruler.py:80-88`): the gate reports the arrival clock (bars
  between arrivals, its run of equal gaps) beside the ruler.
- **F8 MAJOR (the sinfonia would move via KP2's shared tiler):** KP2's fit change is gated by the same genre key as
  KP1; the sinfonia's tiler arithmetic is byte-identical (a hard stop).
- **F9-F13 MINOR:** the pile exempt from `L` (S3.2.5); the guard and jitter questions do not arise (placement
  unchanged); 4-6 areas is intended at OUR body length (Bach's count scales with length: BWV 785, 39 bars, has 8
  interior areas); BWV 803's weight is why the duets are evidence only (C3).
## 10 . Root 1 (ruled C, 2026-10-02): prediction, registered before the compose

Built: `imitative_journey._leave_the_exposition` -- the development's first key never equals the exposition's last
(swap the first two dwell-ordered keys), so the duetto's V returns LATER instead of fusing with the answer's V.
- Moves: only genres whose exposition ends off the tonic = the duetto (answer 5). Invention, sinfonia, trio_sonata
  (answer 8), canons, spun, solo: byte-identical. Among duetti: every seed whose drawn development opened on V/v
  (9/12 in the sample); others MAY move too if a reordered route flips its mode-guard admissibility (the weighted
  candidate list then changes for other seeds) -- reported, not hidden.
- Plan: the fused V block goes; a V-first route gains one arrival (I V x V I instead of I V x I): duetto planned
  interior max <= 15 (from 19), p50 ~9-10 (from 13), 3 interior areas where it was 2.
- Refusals: the extra arrival shortens areas, so the owed exchanges [8,10,12] seat less easily: expect 1-3 new
  refusals in the 12 sample and on seeds 1000-1039 D/Dm (baseline Dm/1004, 1017, 1034 + Dm/1030 at render).
  Ruled: handle them properly, no fallback -- diagnose each by its draw tally before any fix.
- Hard stops: any non-duetto byte; a new error kind; Bob naming a new fault class.

## 11 . Q2 (ruled YES 2026-10-02): the invention's arrival cadences thinned to Bach's rate -- design + prediction

**Today.** `planner/cadence_planner.plan_cadences` takes one candidate per key arrival (resolving at arrival - 1, in
the area it CLOSES) and keeps `cadence_budget` = max(1, body_bars // 14) of them, the lowest-tension demoted to passing
modulations (`cadence_planner_placement.apply_budget_demotion`). A 30-40-bar invention keeps 2: in the 12-seed sample
every development area closes with a carried comma (2 of 2), only the exposition's exit is demoted. Bach closes 6 of 27
interior areas of his 4/4 inventions with a PAC/IAC in their own key (11 of 57 over all metres) -- his ruling's
"about 1 interior area in 4-5".

**Design.** For a CARRIED genre only (`carry_interior_cadence: true`: the invention alone), the budget is
`max(minimum, round_half_up(share x candidates))` with `data/cadences/policy.yaml` `carried_interior: {share: 1/5,
minimum: 1}` (exact-key, loaded with the policy). The minimum is the 2026-09-19 ear ruling: the invention wants an
audible interior arrival ("never breathing"), so it keeps one. Which arrival keeps it is unchanged (highest tension).
Demoted arrivals keep the elided applied-dominant pivot (`confirm_key_seams`), so every key change is still heard;
the bar the comma held goes back to the development (`cadence_bars` come from the planned cadences), so areas gain
a bar and the fit check can only pass more often. Every non-carried genre keeps `cadence_budget` (no byte moves).

**Prediction.** Inventions: interior cadences 2 -> 1 per piece (3 candidates x 1/5 = 0.6 -> the minimum 1); every
invention .note moves (one comma becomes development material; the draw sees one more bar). Refusals: none new
(areas only grow). Every other genre byte-identical (duetto, sinfonia, trio: continuous flow; spun, canons: not
carried). Published 005 moves (republish is his call). Bob on 2 inventions: the arrival that remains still
breathes; no new fault class; the demoted arrivals pass, not stall. Hard stops: a non-invention byte; a refusal;
a new error kind; Bob hearing the piece as never breathing (the 2026-09-19 fault) -- then the minimum, not the
share, is wrong and the question goes back to him.
