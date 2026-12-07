# The long-subject invention: no owed exchange, one development key

**SHELVED by the operator, 2026-10-06 ("shelve scarborough8").** What S7 built stays on master and
composes: a long subject has no grail devices and one development key. Bob's NOT FIT on scarborough8 (S8)
is left unanswered, and no next design is owed. Reopen only on his word. Partite 013 (Scarborough Fair) is
a separate genre and is unaffected.

**Status:** v2 = S7 (his two rulings of 2026-10-05, folded after the critique round), the design that is
BUILT. S0-S6 are v1 (LS-1, the exchange on a link): NOT BUILT, kept as the record of why. Worktree
`serenda-wt\long-subject-form`, branch `s/long-subject-form`, master `63399ff58`. Operator decision
2026-10-05: *"Design the form fix"*. One critique round (way_of_working, Process weight); v2 takes no
second round (no FATAL, and v2 is his two rulings, smaller than v1).

## 0 . Verdict

1. **The wall is a contradiction between two of his rulings, not a sizing error.**
   - **2026-09-20 (#0495, by ear on published 003):** a long subject walks an ALL-GROUND development:
     trade cells only, no sequence panels between its statements. Readings (1) "spans scaled by the
     subject" and (2) "a panel need not restate the subject" are REFUSED for this purpose.
   - **2026-09-22 (#0496 axis 1):** the invention owes the octave exchange (`deploy_exchange: [8]`) on
     every seed, and today an exchange can only ride an exchange-capable PANEL
     (`episode_planner_build._exchange_and_compound`, `development_draw` condition 2).
   - When the development can afford ONE device (`development_walk.affordable_devices == 1`), the
     walk is `[D.trade]` by construction: all-ground, no panel, so condition 2 can never hold and
     every draw is refused. That is a certain refusal, not an unlucky one.
2. **It is not the 8-bar subject's problem alone.** Published 003 (4-bar subject) has refused at the same
   draw since 2026-09-22: areas [7, 6, 6, 6], one affordable device, the exchange owed
   (`workflow/completed/20260929-...publish-audit...`, `20261002-...b-003-and-b-007...`). It was parked
   on fingerprints item 33 (the key plan), which was abandoned for good on 2026-10-02. So nothing owns it.
   The 8-bar brief refuses on the same geometry: areas [10, 10, 10, 10], minimum 10, `40 // 10 - 3 = 1`
   device.
3. **The design (LS-1):** in the one-device development, the owed exchange rides a **trade LINK**:
   the link that closes each development key area OFF the home key, in development order. Nothing else
   moves. Both rulings hold to the letter: the development stays all-ground (09-20), and the exchange is
   owed, placed, marked and attested (09-22). `device_attest` already reads any episode that carries
   `exchange_interval`, whatever its device (`checker/device_attest.py:93`).
4. **Scope by construction.** The rule fires only when `affordable_devices == 1` and the ledger owes an
   exchange: exactly the draws that are certain refusals today. **Every piece that composes on master
   is byte-identical**, because a piece that composes has at least two affordable devices.
5. **Rejected:** the three candidates in the prompt (S3). Scaled key areas re-propose refused designs.
   A shorter journey does not reach the wall. Owing no exchange reverses #0496.

## 1 . The geometry, measured off the code

At `entry_bars = E`, `minimum = E + MIN_EPISODE_BARS (2)`. The journey reserves every area at
`min_area = minimum + 1` (the carried interior cadence bar,
`composition_model/imitative_reservation.py`), and the body is floored at exactly that
(`minimum_total_bars`). So at the floor every development area holds one cell, `[statement][2-bar
link]`, and the cadence bar. An exchange panel needs `E + span >= E + 2` MORE bars in one area, which
no area at the floor has.

| brief | body (floor) | dev areas | `affordable_devices` | owed exchanges | today |
|---|---|---|---|---|---|
| 003, 4-bar, Dm-Am-F-Dm | 41 | [7, 6, 6, 6] | `25 // 6 - 3 = 1` | 1 (exchange@8) | refused, 64/64 |
| scarborough8, 8-bar, Dm-Am-F-Dm | 69 | [10, 10, 10, 10] | `40 // 10 - 3 = 1` | 1 | refused, 64/64 |

The 8-bar piece at the floor (body 69 + 2-bar close = 71 bars). The cadence bars are 27, 38 and 49:

| bars | what | key |
|---|---|---|
| 1-8 | subject, top, solo | Dm |
| 9-16 | octave answer, bottom; CS top | Dm |
| 17-24, 25-26 | statement (trade), link | Dm (home area) |
| 28-35, **36-37** | arrival statement, **link = the exchange (LS-1)** | Am |
| 39-46, 47-48 | arrival statement (far point), link | F |
| 50-57, 58-59 | return statement, link | Dm |
| 60-67, 68-69 | peroration, dominant preparation | Dm |
| 70-71 | final close | Dm |

This is 003's approved shape at twice the scale (003: entries 1, 5, 9, 16, 23, 30, 36).

## 2 . LS-1, the rule

**When the development affords one device and the ledger owes exchanges, each owed exchange rides the
link that closes a development key area off the home key: one per area, in development order, in the
ledger's build order.**

- **Why a LINK.** In the one-device development the links are the only two-voice moving episodes; the
  09-20 ruling forbids a panel there. W2 S4.1 restricted the exchange to "a two-voice MOVING panel" to
  exclude `D.pedal` (a held bass) and `D.solo` (one voice). A trade link is two moving voices, so it is
  inside that criterion.
- **Why OFF the home key.** Bach's exchanges return in a new key (16/17, 16/19, `key_plan.md` S9
  option A). The home area after the exposition is a transition into the first arrival in Bach (fact 3,
  `development_spread.py`), and the return area is the tonic's.
- **Why the area's CLOSING link.** That link carries the music into the next arrival: Bach's transition.
  In the one-device development each area holds one cell, so the closing link is the area's only link.
  Over a longer body, where an area holds several cells, the closing link is still well defined.
- **Not a fallback.** The host class is decided by one geometric fact, known before the first draw:
  `affordable_devices` (computed once, `development_draw.py`). One device means link hosts and no panel
  test. Two or more means panel hosts exactly as today, including today's refusals. There is no "try a
  panel, else a link", and no third state.
- **Too few hosts** (more exchanges owed than off-home areas: a duetto owing [8, 10, 12] over a 2-area
  development) is a REJECTED DRAW named `"too few exchange links"`. The geometry is fixed, so this is a
  certain refusal, and the refusal text names it (L021: never a dropped combination).

### 2.1 What changes, file by file

| file | change |
|---|---|
| `planner/development_draw.py` | `one_device = max_devices == 1`. In `_attempt`, condition 2 tests panels only when not `one_device`; after `realise`, a `one_device` draw takes its hosts (`_exchange_links`) and refuses `"too few exchange links"` when fewer than owed. `DevelopmentDraw.exchange_links`. Refusal text names the link route. Module docstring: condition 2 restated. |
| `common/domain_development.py` | `DevelopmentPlan.exchange_links: tuple[int, ...] = ()` (each a link GAP's first bar). Invariant: every such bar lies in a GROUND block, and a plan with exchange links has no panel block (the two host classes never mix). `EXCHANGE_DEVICES` comment: the link host. |
| `planner/development_placer.py` | passes `exchange_links` through; `L1 Development` names them ONLY when non-empty, so every existing trace is byte-identical. |
| `common/domain_exhibition.py` | `exchange_for_panel(panel_ordinal)` becomes `exchange_for_host(host_ordinal)`. Same body; the ordinal counts the plan's hosts, panels or links. |
| `episode/episode_planner.py` | a LINK gap whose start is in `development.exchange_links` gets the next host ordinal. `_assert_exhibition_fits` counts hosts. |
| `episode/episode_planner_build.py` | `_exchange_and_compound`: the ledger branch reads `host_ordinal` for an exchange device OR a host link, and it is tested BEFORE the compound-carrier branch (a host link is never compound: "no episode is ever both"). A link with no host ordinal is unchanged. |
| `planner/exhibition_ledger.py`, `planner/plan_invariants_exhibition.py` | wording: an exchange rides an episode (a panel, or a link in the one-device development). |
| docs | `planner/_readme.md` (development family), `algorithmic_fingerprints.md` (the 2026-09-29 003 cross-reference under item 33: owned and cured here), this file. |

The renderer is untouched: the exchange rep is `n_reps // 2` of whatever the link holds
(`render_certified_exchange`, and the joint-solve swap when no certified candidate seats).

## 3 . The candidates weighed

1. **Key areas / body scaled from the subject length** (an exchange area of `opening ground + E + span`:
   20 bars at E = 8). This reserves an exchange area in the floor, which is fingerprints item 22,
   *"reserve the room"*: built, and refused 3/3 by blind Bob. The panel departs on its OWN statement, so
   the area would hold the subject twice in one key, back to back: 16 bars of Scarborough in A minor
   twice. Bob named exactly that, *"a lecturer repeating his last slide"* (LS9, D/37). And scaling the
   panel spans by the subject is #0495 reading (1), refused. **Rejected.**
2. **A shorter journey for a long subject** (e.g. Dm-Am-Dm). Areas stay at the floor, one cell each, so
   the exchange still has no panel seat: it does not reach the wall. The key path is resolved and
   certified at resolve time (L017, the statement gate certifies the pair in every key), so this is a
   journey-route design of its own. **Not this design.** It is a candidate for the statement-count
   question in S5.
3. **How many exchanges a long subject owes.** Zero reverses #0496 axis 1 (`algorithmic_fingerprints.md`
   lists "a dropped exchange" as not attempted for that reason). One stays owed, and LS-1 seats it.
   **One, on a link.**
4. **Also refused before, not re-proposed:** the panel departing from the preceding statement (KP2,
   round-2 FATAL: a panel is one cell at its own start), the exchange opening an area (option A:
   a sequence panel between statements is what 09-20 forbids), the crossing panel (LS12), and a raised
   `WALK_ATTEMPTS_MAX` (the refusal is certain).

## 4 . Prediction (registered before code)

1. **scarborough8 seed 1000** (`_prompts/scarborough8.brief.yaml`) COMPOSES: `bars=69 close=2`, journey
   Dm-Dm-Am-F-Dm, `walk=[D.trade] attempts=1`, blocks `D.trade:10@17, :10@28, :10@39, :10@50`, exchange
   link at **bar 36** (Am, 2 bars), entries at 1, 9, 17, 28, 39, 50, 60, 71 bars in all.
   `L1 Exhibition` places the one exchange (`exchange@8` on the bar-36 episode). Device attestation
   HOLDS (the octave's signature is the trade). E010: the 8-bar subject has never composed, so a fault
   inside an ENTRY (the 8-bar CS seating, the windowed span law) is possible, and is the 8-bar import's,
   not LS-1's. A fault inside bars 36-37 is LS-1's and ends the change.
2. **003's brief** (4-bar, `publish/003...brief`) COMPOSES, with the exchange on its Am area's closing
   link (around bars 20-21). It is not republished: B_003 cannot recompose byte-identical for reasons
   older than this (the 2026-10-02 log).
3. **No composing piece moves.** The invention and duetto seeds 1000-1011 are byte-identical in `.note`
   and `.trace` (E011's screen reads 0 moved by construction). Any moved byte is a HARD STOP: the regime
   predicate leaked.
4. **Refusals that become pieces:** 2-bar invention seeds that refuse today for "too few exchange panels"
   with one affordable device (LS8 item 3 counted 6 of 21 under the cap). Each composes with an
   all-ground development. The sample names them; one goes to Bob as the new gesture class.
5. **Must NOT appear:** an exchange on a home-key link; an exchange on a panel and a link in one plan;
   a second exchange of one interval; a changed trace line on any piece without exchange links.
6. **Hard stops:** any composing piece moved; the attestation fails on the link; a new refusal class; a
   fault Bob names inside the exchange link.

### 4.1 The gate

Targeted tests (written with the build), then: the two briefs above; invention and duetto seeds
1000-1011 before and after, in this checkout (the patch recipe), compared by byte on `.note`. **Bob**
(blind, one critique round) reads scarborough8/1000 (the piece he will hear) and one newly composed
2-bar seed if any exists. **Chaz** attributes. FLAC of scarborough8 to `d:\downloads\serenda\`.

**Inherited, not LS-1's:** the statement-and-link period. His ear approved it on 003 on 2026-09-20
(*"excellent, approved"*; the clock objection was recorded as overruled). If Bob names "a string of
entries" or "a clock", that is the 003 form at twice the scale. It is reported as the open question in S5,
not as a fault of this change.

## 5 . What the goal requires that LS-1 does not address

- **The statement count of a long-subject invention.** The 8-bar piece states the tune 7 times (56 of
  71 bars), 5 of them in D minor (1, 9, 17, 50, 60). Bach's own long-theme inventions (head-to-answer
  distance 3-6 bars: BWV 776, 782, 785, 786, `data/mined/inventions/entry_spacing.yaml`) state their
  subject EXACTLY only 2-3 times and develop the head in between. The two places a long subject pays
  most are the home area's third tonic statement (bars 17-24, after the S/A pair) and the return area's
  statement + peroration pair (50-67). Whether a long subject should state less is a FORM question for
  his ear, answered after he hears this piece. It is not built here.
- **2-bar seeds with two or more affordable devices that still refuse** (LS8 item 3: "a key area
  cannot hold its slice"). Untouched by construction.
- **`--bars 110` not lengthening the areas** (the prompt's observation). Not investigated: LS-1 composes
  at the floor and does not need a longer body.
- **The exposition share.** 16 of 71 bars = 23%. Bach's held opening areas run 6-10 of 22-39 bars in
  the long-theme inventions (BWV 776 10/32, 785 6/39, 786 7/22, `panel_layout.yaml`): 18-31%. In range;
  nothing to design.
- **The answer of a subject ending on A (degree 5).** The octave answer starts on D after a subject
  ending on the fifth. That is a half-close seam the cadence planner already handles at every statement.
  Nothing to design.

## 6 . FOLD of critique round 1 (2026-10-05: build critic, music/gate critic; no FATAL)

**Build (buildable; 2 MAJOR folded).** Every reader past the planner keys on `exchange_at` /
`exchange_interval`, not the device (`episode_renderer.py:128`, `render_repetition.py:190,242`,
`register_events.py:111-120`, `plan_invariants_device.py:37-48`, `device_attest*.py`), and the closing-link
gap start equals `segment.stop - link_bars` with no cadence off-by-one (8-bar: 36; 003: 20-21, exact).
- MAJOR-1 FOLDED: the predicate is `max_devices == 1 and owed > 0`; hosts are the FIRST `owed` closing links,
  `()` otherwise -- so a one-device piece owing nothing (a genre with empty `deploy_exchange`) keeps its trace.
- MAJOR-2 FOLDED into S2.1: `tests/exhibition_ledger_test.py:139-145` (the rename); the docstrings and
  messages at `domain_exhibition.py:21-22`, `development_walk.py:11-16,84-87`, `episode_planner.py:114-115`,
  `episode_planner_build.py:285-296`, `plan_invariants_exhibition.py:65,79-83,96-97`; the docs
  `fingerprints_w1_form.md:569,1277`, `fingerprints_w2_devices.md:89,164`, `duetto_genre.md:957`,
  `fingerprints_w8_weave.md:339`.
- MINORS FOLDED: "too few exchange links" is asserted ONCE before the loop (known from the journey), and is
  exempt from S4.6's "new refusal class" stop by name; a host link asserts `n_reps >= 2` so the trade is
  heard against an unswapped rep; the host is the key AREA's last segment.

**Music/gate (3 MAJOR stand; they are the operator's).**
- M1 -- **the host class is a ruling.** W2 S4.1 names the hosts as a closed list, and the 2026-09-18 device
  split (`duetto_genre.md:953-962`: exchange on panels, compound on links, "a link is never a panel") is
  the ruled shape; `key_plan.md` S9 option B, the same class of change, was put to him and not chosen. LS-1
  is not built without his word.
- M2 -- **a 2-bar link exchange is likely heard as a one-bar octave echo** of the bar before (the class Bob
  refused 2026-10-05 in fortspinnung), squeezed against the bar-38 cadence. Bach's "exchanges return in a
  new key" describes the trade STATEMENTS (28, 39), which already invert subject and countersubject.
- M3/M4 -- **LS-1 does not reach the goal; the form does not.** The 09-20 approval is scoped to a FOUR-bar
  subject at 43 bars; scarborough8 has no pre-change piece, so nothing in it is "inherited" (S4.1's
  exemption is WITHDRAWN). At the floor: bars 1-27 are D minor with three statements (38 % of the piece; Bob
  refused this class on duetto G/1, 2026-09-23); bars 50-71 two D-minor statements back to back; each
  development area one key for 10-11 bars (Bach interior p50 4 / p90 8); the tune 7 times in 71 bars
  against Bach's long-theme inventions' exact 2, 2, 3, 2 (776, 782, 785, 786), with the head developed
  between. The written prediction is now: **blind Bob REFUSES scarborough8 under LS-1 alone, on bars
  1-27 and 50-71.**
- M5 -- 2-bar seeds turned into pieces by LS-1 get the all-ground statement-and-link period W1 deleted; no
  ruling covers them. If built, LS-1 is gated on `entry_bars` as well, or a Bob refusal of such a seed
  ends it.

**STOP (way_of_working: the analysis says the goal is hard because the form, not the fit, is wrong).** A
long-subject invention that sounds like Bach's long-theme ones states the subject at the exposition, the
arrivals and the return only, and DEVELOPS the head between them. In this engine that is an episode panel
that does not depart from its own statement -- #0495 reading (2), refused 2026-09-20 "for this purpose"
(when nothing failed to compose). That is his to reopen. Questions put to him, 2026-10-05:
1. LS-1 (the owed exchange on a link, one-device developments only; cures 003's recompose too): build it?
2. The 8-bar form: design the long-subject form (fewer statements, head-developing episodes; reopens
   #0495 reading 2), or first let Bob read the 7-statement piece LS-1 alone composes?

## 7 . v2 -- HIS RULINGS (2026-10-05) and the design BUILT

Asked the two S6 questions. His answers:
- LS-1 (the exchange on a link): *"exchange is not mandatory if it lengthens the piece a lot"*. LS-1 is
  NOT built (it lengthens nothing, but it widens the 09-18 host split, and he did not take it).
- The 8-bar form: **"Shorter journey instead"** (the option: keep the statement-and-link shape, drop
  one key area).

### 7.1 LONG, stated once

A subject is LONG when its stated `subject_length_bars` exceeds the longest length the genre's own mined
subject population holds (`subject_length_source`, `data/mined/<slice>/subject_length.yaml` `bars:`). For
the invention that population is {1, 2} bars, so 4 and 8 are long, and every subject the invention draws
for itself is not. A genre naming no source (duetto, sinfonia, and trio_continuo until its deletion on 2026-10-07) has no long subject.
One predicate, `brief_resolver_subject_length.is_long_subject(merged=...)`, read by both rules below, so
they cannot disagree. Reading `merged` (genre file + brief) is exact: a brief that pins a length states it
there; a brief that does not carries the genre's declared length (1), and its later draw is 1 or 2.

**Why that line.** The device grammar (spans, panels, links) was mined on the invention's own subjects
(#0495: "fifteen Bach inventions whose subjects are one or two bars"). Past them, the floor's key areas
hold exactly one statement and one episode (S1), so an exchange panel costs a further statement-length
area: at 4 bars `4 + 2 + span` more bars in one area of a 41-bar body, at 8 bars `8 + 2 + span` of 69
-- an extra key area's worth. That is "lengthens the piece a lot".

### 7.2 R1 -- a long subject exhibits no grail device

His third word, mid-build: *"scarborough doesn't need strettos, keep it short"*. So `brief_resolver`
resolves, for a long subject: `deploy_exchange = ()`, `deploy_mirror_stretto = False`, `stretto =
"none"` (`NO_STRETTO`, now one constant in `common/constants_figuration.py`, which the ledger also
reads). Everything downstream reads the brief: the ledger holds no exchange and no stretto
(`exhibition_ledger`), so the far point owes no pile and the reservation pays for none; the draw's
condition 2 asks for 0 panels and the walk `[D.trade]` passes; and publish's device attestation does not
run (`publish.py`: it runs only for `deploy_exchange or deploy_mirror_stretto`), so the vacuous refusal of
an empty verdict list cannot arise. This is #0495's approved all-ground development exactly -- the 003
shape he approved on 2026-09-20 (published with `deploy_exchange: []`). The inversion at the first
arrival, which is not a grail device of the schedule, is untouched.

### 7.3 R2 -- a long subject's development takes one key

`ImitativeModel.journey_labels` draws the route at ONE development key for a long subject
(`draw_route(route_lengths=(1,))`), instead of 3 or 2 (`_ROUTE_LEN`, `_LONG_ROUTE_PROB`). The token is
still the mined dwell draw, still under his 2026-08-21 mode guard. **Consequence, stated before the
build:** for a MINOR home the guard admits only minor tokens -- one middle area is about 65% of the
piece under the slice's station shape (first area 0.137, return at 0.79), over the 0.44 cap for III or
VII -- so the route is `i v i` (dwell 0.238, about 94%) or `i iv i` (0.015, about 6%): **Dm-Am-Dm, not
Dm-F-Dm.** For a major home it is `I V I` (V 0.245 against the minor tokens the guard refuses). The guard
measures the SHAPE placement, while a long subject is placed at the floor's clamp (Am 11 of 60 bars), so
the guard is stricter than the piece needs; that mismatch is pre-existing (every long subject) and not
changed here.

Every non-long draw is unchanged: same enumeration, same `(3, 2)` length prior, same float weights.

### 7.4 Files

| file | change |
|---|---|
| `brief/brief_resolver_subject_length.py` | `is_long_subject(merged)` |
| `brief/brief_resolver.py` | a long subject: `deploy_exchange = ()`, `deploy_mirror_stretto = False`, `stretto = NO_STRETTO` |
| `common/constants_figuration.py`, `common/constants.py`, `planner/exhibition_ledger.py` | `NO_STRETTO`, one constant (was the ledger's private `_NO_STRETTO`) |
| `imitative/imitative_journey.py` | `draw_route(route_lengths=...)`; the length prior per length (`_LENGTH_PRIOR`); `ROUTE_LENGTHS`, `LONG_SUBJECT_ROUTE_LENGTHS` |
| `composition_model/imitative.py` | `journey_labels` passes `(1,)` for a long subject |
| `data/genres/invention.yaml` | the `deploy_exchange` comment: owed only for a subject the genre draws |
| tests | predicate (must-reject a 3-bar stated length as long; must-accept 2, and an unsourced genre); route at `(1,)` minor/major; resolver drops all three only when long, keeps them for every drawn length (`tests/long_subject_form_test.py`) |
| docs | `planner/_readme.md` nothing (planner untouched); `algorithmic_fingerprints.md` 2026-09-29 003 cross-reference: owned and cured here; the `#0495` Resolution untouched (its all-ground ruling is what R1 keeps) |

### 7.5 Prediction (registered before code)

1. **scarborough8 seed 1000** composes. `.brief`: `deploy_exchange: []`, `subject_key_path: [Dm, Dm, Am,
   Dm]` (via iv is the 6% alternative: `[Dm, Dm, Gm, Dm]`). `SeedForm: bars=58 close=2`
   (floor: `27 + 11 + 20`), 60 bars in all. Development areas [10, 10, 10] (bars 17-26, 28-37, 39-48;
   cadence bars 27 and 38), `walk=[D.trade] attempts=1`, one trade cell per area. Entries at 1 (S, solo),
   9 (A + CS), 17 (Dm), 28 (Am, first arrival), 39 (Dm, return), 49 (peroration); 2-bar links at 25, 36,
   47; dominant prep 57-58; final 59-60. Six statements, four in D minor plus the answer. No exchange,
   and (his no-stretto word, added before the compose) no stretto: the peroration is a plain statement.
2. **003's brief** (4-bar) composes: Dm-Am-Dm (or Gm), body at its floor `15 + 7 + 12 = 34` (36 with the close), entries at
   1, 5, 9, 16(Am), 23(Dm), 29(peroration), no exchange. Not republished.
3. **Nothing else moves.** Invention and duetto seeds 1000-1011: `.note` and `.trace` byte-identical (all
   draw 1-2-bar subjects or name no source). Any moved byte is a HARD STOP.
4. **Must not appear:** a long subject with an exchange; a short one without it; a route of 2+
   development keys for a long subject; F major as the 8-bar development key (the guard refuses it).
5. **E010 on scarborough8:** this is the 8-bar subject's FIRST compose, so faults inside its statements
   (the windowed CS, the 8-bar seating) are possible and are the import's, not R1/R2's. Either way the
   piece must be error-clean before Bob (E010).
6. **Bob (blind):** the form is the operator's chosen shape. Predicted remarks: the tune restated with only
   2-bar links between (a "string of entries"), and D minor dominating (bars 1-26 and 39-60). That shape
   is his ruling of 2026-10-05, not a fault this change can cure. A named fault inside an entry or a
   link -- voice-leading, a collision, a dead bar -- is not his ruling and ends the change.
7. **Hard stops:** any non-long piece moved; the 8-bar refuses anywhere; a surprise in the route (not
   Am/Gm).

## 8 . The gate (2026-10-05): built, screened, Bob NOT FIT -- STOPPED

**Screen.** Invention and duetto seeds 1000-1011 (24 pieces): `.note` AND `.trace` byte-identical before/after
(prediction 3 held). Targeted tests: `tests/long_subject_form_test.py`, `journey_mode_balance_test.py`,
`subject_length_draw_test.py`, `exhibition_ledger_test.py` -- 58 passed.

**scarborough8/1000: prediction 1 held bar for bar.** 60 bars, Dm-Dm-Am-Dm, `walk=[D.trade] attempts=1`,
blocks `10@17, 10@28, 10@39`, `L1 Exhibition: []`, 0 errors / 20 warnings. **003's brief** composes (37 bars,
Dm-Am-Dm, 0 errors, the inversion at bar 16); prediction 2 missed by one bar: the length draw gave 35, one
over the 34-bar floor, so the return sits at 24, not 23. Rendered (not delivered):
`output\ls1\render_s8\invention_Dm_1000.flac`.

**Bob (blind): NOT FIT.** "One eight-bar block played six times, two of them note for note, with the same
sour false relation wherever the hands meet." His faults, attributed (Chaz):

| # | Bob's fault | bars | whose |
|---|---|---|---|
| 1 | literal reprise: 39-46 = 17-24 exactly | 17, 39 | **R2's**. One development key leaves the home-area statement (17) and the return (39) both in Dm, and the strictly alternating lead (`LeadSchedule.lead_for`, LS8 item 6) seats both on the right hand at the same seat (D4 over F3). With two development keys the Dm statements fall on different hands (17 RH, 50 LH). |
| 2, 3, 7 | one invariable CS; F/F-sharp and B-flat/B false relations at every meeting; the CS's sixteenths smother the subject | 15, 23, 34, 45, 55, 59 | **the 8-bar import's**: one certified row (`import_scarborough8_00`); the dorian subject carries the raised 6th, the CS the lowered one |
| 4 | a dead full bar every 8 | 16, 24, 35, 46, 56 | **the subject's**: the song phrase ends on a held note |
| 5 | no key journey (D and A only, never F) | -- | **his ruling** (shorter journey) **and his 2026-08-21 mode guard**, which refuses a lone III (S7.3, predicted) |
| 6, 8, 10 | struck major 7th left by leap at the climax; bare octaves on strong beats; repeated low B-flat | 36-38, 25-27, 47 | the episode renderer on 2-bar links (the floor form) |
| 9 | perfunctory coda | 57-60 | the close engine |

No fault is shown as Bach's, so no override. Fault 1 is this change's own and ends it (way_of_working: a
named fault neither Bach's nor inherited). A cure would be a lead-rotation design (the return must not
restate the home-area statement's seat), and that is a second recompose on this change: a hard stop. The
rest would survive any journey: they are the import's countersubject and the floor form's 2-bar episodes.
NOT committed; the operator decides.

## 9 . 6/8 re-barring (his ask 2026-10-05: "halve note lengths and slower tempo") -- WALL at the import

His point: Scarborough is long only in BARS -- 16 notes over 8 bars of 3/4. Halved and barred in 6/8 (each
sung 3/4 bar one dotted crotchet), it is 4 bars of 6/8 (3 whole notes; still past the invention's 2, so S7
still applies), with "-bo-" a semiquaver.

**Refused at the first step.** `dcp_subject_import --metre 6/8 --bars 4 --harmonic-rhythm half_bar` dies in the
countersubject solve: `counterpoint/cs_build_rhythm.py:118`, *"the countersubject figure mine records the
CROTCHET beat on the 16th grid; a (6, 8) frame's beat is not a crotchet, so it has no patterns -- compose
that metre in x/4, or mine its own beat first"*. No x/4 barring keeps the song's grouping at halved values
(3/4 puts each sung bar across a beat; 6/4 at halved values starts every other sung bar mid-crotchet), and
6/4 at full values is today's subject re-barred, not halved. The cure is mining the compound beat's
countersubject figures from Bach (9/8, 12/8, the gigues): a stage of its own. Stopped at the wall
(way_of_working: one attempt); the 6/8 sources were removed.

**Fixed on the way:** `is_long_subject` compared bars of the brief's metre against the mine's 4/4 frame
bars. It now compares WHOLE NOTES (8 bars of 3/4 = 6, 4 of 6/8 = 3, 6 of 3/8 = 2.25 against 2). Nothing
composed moves: the only non-4/4 invention briefs are the Scarborough imports, long either way.
