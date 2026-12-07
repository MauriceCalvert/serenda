# The parts-based N-voice core

**Status: designed 2026-09-28 (Phase B); BUILT 2026-09-29 to 2026-10-07 (status corrected 2026-12-07).** The
restatement K0-K12 landed 2026-09-29/30 (K12b, `cdb9fcb5a`, deleted `common/voice_layout.py`; its successors include
`common/close_order.py`, `common/domain_owner_schedule.py` and `checker/pair_scope.py`), with W, WS and WS2; the
ruled note-moves M1-S, M1h, M2, BR, M1w, M1c, A3b and M4 landed 2026-10-01/02; T1's stages (T1a to T1d.2j), T2, O
and R4 landed dark; T3 stopped at Bob 2026-10-03, and after the plan-fidelity work his ear approved the woven trio
sonata C/13, organ trio C/5 and fugue4 C/6 on 2026-10-07 (`a175b7f4a`,
`docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md`); M1p and M3 closed 2026-10-06; KB3 and KB4 were ruled WONTFIX 2026-10-06 and KB3's dark
code deleted 2026-10-07. Each stage's outcome is its §10.2 row and its card in `nvoice_parts_build.md`. In the
body, "today" means master at `eb1b9396a` (2026-09-28) unless an "as built" note says otherwise. Two later moves
postdate the body: the praeludium genre was deleted 2026-11-25 (`d762c8905`), and since 2026-11-22 (`220d8dae1`)
the keyboard consorts are layouts of one file each -- `harpsichord3`, `harpsichord4` and `harpsichord4_hands` are
`data/consorts/harpsichord.yaml`'s `three_fixed`, `four_fixed` and `four_hands`, and the organ trio's consort is
`organ.yaml`'s `trio` (`--consort harpsichord --consort-layout three_fixed`). Critiqued twice by five independent critics (Chaz,
lessons, preservation, Bach, Bob's rubric). Every fatal and major finding of both rounds is fixed in this text;
the fixes are listed in the "Critique record" sections at the end (the older "Panel record" is history, and
where it disagrees with the body, the body wins). The staged build plan is `nvoice_parts_build.md`.

**Authority.** This document supersedes, for direction:
- `nvoice_readiness.md` R1.4 (the single entry texture). Formations as data, on one path, replace it.
- `prelude_voices.md` as the model of N-voice writing. That document becomes the KEYBOARD-PRELUDE FORMATION on
  this core. §6.2 says what changes in it. Its S0-S1.6 record and its 2026-09-28 rulings (its §9) stand.

It answers to:
- `nvoice_perceptual_target.md` (PT) §1 and §2, as amended 2026-09-28;
- `workflow/bob.md` (the FORMATION line);
- `vocabulary.md` §4-§5; `laws.md` L004 and M011;
- `register_authority.md` (RA) §4.2, as amended.

---

## Rulings (binding; operator; quoted from the design brief)

**The parts ruling, 2026-09-28:** *"n-voice is not just keyboards. in a 4-recorder consort, each recorder gets a
crack of the whip as the piece evolves and voice-crossing is not only permitted but often desirable."*
1. The N-voice core is PARTS-BASED. A voice is a PART bound to an actuator (one instrument, or one hand of a
   keyboard), with its own compass and home from its instrument and formation. A voice is never its register rank.
2. Roles rotate over EVERY part: lead/runner, companion, hold, tacet.
3. Register relations are per pair, by body topology (L004). A shared-body pair keeps its order. A distinct-body
   pair crosses freely as texture, often on purpose. This includes IDENTICAL instruments, which are separate
   players.
4. The keyboard is ONE formation with extra constraints: two hands, span, staves.
5. PT §1.1 is amended (done).

**Answers to the Phase A report, 2026-09-28:**
- A3b (the swell's second running voice, `prelude_break_plan.md` §5.3 "A3 REVISED") stays paused until the core
  exists. It is a named stage of the core build: the first time two parts run at once.
- Other composers' ensemble data is EVIDENCE ONLY, never pooled into a mined value.
- *"organ manual = separate player"*: two manuals are two bodies.
- The first formation built on the core is the TRIO SONATA: two identical trebles and a bass, three players.
- The recorder "no soprano" ban is lifted permanently.
- R1.4's single entry texture is superseded by formations as data.
- FIGURE MEMORY is built INSIDE the new core. It is its own note-moving stage after the note-identical N=2
  restatement. Its cure is span-level planning of the second voice, which is also the metric-parallels cure
  (`metric_parallels.md`, "C2 status").
- The S2 fates are agreed (`prelude_voices.md` §9, "Ruled 2026-09-28", item 8).

**His ear on corpus renders:** BWV 1039/2, two identical flutes crossing: *"2 flutes, clearly"*. BWV 525/1, two
lines on one organ sound: *"2 lines, clearly"*. Telemann, four identical violins: *"clearly 4 violins"*.

**The same day's rulings that bind this lane** (`prelude_voices.md` §9, "Ruled 2026-09-28"):
- A played note never chooses a seat: the plan decides.
- At a planned pedal's parallels, nothing gives way.
- Toccata migration is FORBIDDEN (the toccata contract wins). The moved pieces are measured and Bob gates them.
- The invention, subject and episode seats also price the metric-parallels class. This design names the owner.
  E011 does not bind it (his ruling, `metric_parallels.md:547-551`, §5 item 5).
- M011, "no code names an instrument", is law text in `laws.md`.

**Standing rulings this design leans on:** D018 (draw, never fix); M010, M011; D011; L004; E008 (no comparison
with past output); E011 (the 2% screen, which does not bind a listener-named fault); the 2026-07-03 commit ruling;
BOB IS THE GATE (2026-09-21).

---

## How to read the citations

- `file:line` with no marker: code read in worktree `serenda-wt\nvoice-parts`, at master `eb1b9396a`. Paths are
  under `src/` unless given. Master has moved since (§10.1 P1): line numbers are re-read at the rebase.
- `[Snn]`: site nn (1-based, file order) of `output/nvoice_parts/scout_sites.json`, key `sites`. Its file:line
  is the scout's, spot-checked by `output/nvoice_parts/scout_critic.md`.
- `[Ann]`: item nn of `scout_critic.md` §A (the 37 sites the first pass missed).
- **Census**: `data/mined/nvoice/parts_census/census.yaml`, printed by `output/nvoice_parts/summarise_census.py`.
  Definitions: `docs/Tier4_Specs/nvoice_parts_census.md` (NPC). "Bach" means Bach-only rows.
- **The MINED Bach scope is stricter than the census's.** The census class keeps, as a diagnostic, Bach's
  arrangements of other composers' music and works of doubtful attribution (their reasons are `canonical.db`'s
  `tWork` titles and catalogue sections). Every value this design MINES excludes them, under the 2026-09-28 ruling
  that other composers' data is evidence only: obbligato drops BWV 1025 (after Weiss), 1020 and 1031 (doubtful)
  -- 49 to **39** movements; two_manual drops BWV 585 (after Fasch), 586 (an arrangement) and 584 (dubious) --
  27 to **22**. Both still clear the floor of 16. Figures quoted below are the strict scope unless marked
  "census" (re-aggregated with the census tool's own measure, 2026-09-28). The exclusion list becomes data in the
  promote tool built at the first mining stage.
- **The keyboard populations follow the same rule where this design mines them.** trusted4 drops the 15
  movements of doubtful or arranged works it holds (BWV 553, 555, 557, 567, 571.2-3, 577, 580, 591, 945, 990 --
  catalogue section "fragment" -- and 965.4-.7, "after Reinken"): 94 to **79**, still over the floor. fig13 is
  the population the operator RULED at Q4 (2026-09-17, "the 13 without 846"); it holds 821.1 (a fragment) and
  966.1 (after Reinken) and is kept under that ruling, the conflict stated (§10.6 item 16). The census class
  `keyboard_baseline` (fig3 + trusted4, 107 movements since the 2026-10-08 rebuild; 108 before, BWV 812/3 out) is quoted only as "census".
- **Inferred** marks a claim not measured or read.

---

## 1. Verdict

1. **The keyboard path on master is already a parts core with one formation written into the code.** This
   design moves that formation into data, one small stage at a time. Each restatement stage is proved
   note-identical before it lands.
2. **A FORMATION file is the one statement of who plays what.** It names the parts, the body (player) of each
   part, each part's function and home source, which players share a home, and each body's own constraints
   (order, hand span, staves). It names no instrument, no render setting and no Form fact.
3. **Every other decision is read off it.** Register, roles, crossing, the checker, the render, the engraving and
   Bob's FORMATION line are functions of the formation and of one pair relation: same body or not. Nothing reads
   a voice index as a register rank.
4. **The owner schedule is the one lead schedule over parts,** where a Form plans one (the spun Forms today; the
   imitative and woven Forms emit it from their existing lead choices). A change of lead happens only at an event
   the Form already makes, and a lead turn lasts a span (two bars or more, drawn from Bach's TENURE spread), never
   a bar. The part that takes it is the eligible part that has waited longest. On every new formation, every
   hand-off carries a mark the plan guarantees, and every part holds a real turn.
5. **A planned crossing is a home decision.** Two players who should cross share a home, and their lines pass
   through each other as continuation. Nothing new is placed; the only new rules are two vetoes, no sustained
   fusion and no collision, enforced where one line is placed against the other's notes. A material EXCHANGE
   stays the existing event, only where the Form's own material permutes.
6. **A runner's principal never shares the runner's window.** Secondaries may. So the ear-tuned, side-keyed
   companion families run unchanged, and the texture stays layered: a lead, a receding support, and a peer that
   may cross it.
7. **Order of work:** the whole approved N=2 set is restated note-identical first, the imitative and woven paths
   included (the shelved dances by their machinery tests). Every rank-bound site is converted inside that
   restatement. Each ruled note-move is then its own stage. The trio sonata comes after.

---

## 2. The data model

### 2.1 The nouns, as data

| Noun | What it is | Where it lives | Code type |
|---|---|---|---|
| Actuator | one producer of sound: a hand, a manual, a pedalboard, a breath, a bow | `data/instruments/<stem>.yaml` `actuators:` (exists) | `Instrument` (exists) |
| Part | one line bound to one actuator; the engine's voice. Its index is its TRACK, never its rank | `data/formations/<name>.yaml` `parts:` (new) | `PartSpec` (new) |
| Body | the performer. Parts on one body are played by one player | the same formation file, `bodies:` | `BodySpec` (new) |
| Formation | the parts read as players: keyboard, trio sonata, consort | `data/formations/<name>.yaml` (new) | `Formation` (new) |
| Consort (exists) | binds each part to an instrument stem, an actuator and a sound | `data/consorts/<name>.yaml` gains `formation:`, and `part:` and `actuator(s):` per row | `FormationBinding` + `ConsortMix` |

Why two files:
- The formation is the ENSEMBLE CLASS: "two equal trebles sharing a home, and a bass". It does not say "flute".
- The consort says which instruments play it, on which actuators, and how they sound.
- "Two violins and a cello" is then one new consort file on the existing `trio_sonata` formation. A string
  quartet is one formation file plus one consort file. No code in either case.
- **The body is stated ONCE, in the formation** (A007). A consort row names its `part:`; it never restates the
  body. `Scoring.voice_bodies()` stops reading `inst.body or inst.name` (`common/domain_scoring.py:24-26`) and
  reads `PartSpec.body`.
- **Actuator names live only in the consort rows** (data). The formation class stays free of any instrument's
  vocabulary.
- **No render field lives in the formation.** Pans are the mix's (§8.1).
- **No Form fact lives in the formation.** Seat targets, tenure laws, owner selectors, mark palettes and the
  role-to-producer table are the Form's data: the texture preset or the gait data (§3.3, §4).
- M011 holds: the formation names no instrument; the consort names instruments as data only. M010 holds: a genre
  names its consort (the existing `consort:` key); code names neither.

The A005 split is kept. The loader returns the planner-facing `FormationBinding` (the formation plus each part's
instrument and actuator) and, separately, the render-facing `ConsortMix`. No render field reaches the planner.

**The four genres with no consort** (hornpipe, invention, prelude_arch, sarabande) fall today to
`keyboard_scoring(KEYBOARD_DEFAULT_INSTRUMENT, ...)` in the `else` branch of `_resolve_scoring`
(`driver_pipeline.py:86-87`), an M011 site. That branch carries no mix and keeps the caller's humanise profile
verbatim (`driver_pipeline.py:77-87`). Giving these genres `consort: harpsichord` would change their `.brief`
and header, and turn on the render mix (`driver_outputs.py:226-227` runs `resolve_mix_plan` only when
`consort_mix is not None`). So they gain nothing. Instead the `else` branch reads a DEFAULT BINDING from data:
- `data/formations/_defaults.yaml`: `no_consort: {instrument: harpsichord, formation: keyboard_2, rows: [{part:
  upper, actuator: right_hand}, {part: lower, actuator: left_hand}]}` -- a complete binding, actuator rows
  included, so the FORMATION line (§8.3) and every body query read it exactly as they read a consort. All four
  consort-less genres FIX their count at 2, which is what makes this default lawful under the 2026-09-28
  voice-count ruling (§2.5): the count is present, not absent-and-defaulted. The loader asserts the genre's
  fixed count equals the binding's part count, and refuses a consort-less genre that declares a LIST of counts
  (a list takes N from the chosen consort, so it needs one).
- It builds the planner binding only. `ConsortMix` stays `None`. The humanise profile stays the caller's.
  *(Built at K9b (§9.3, §10.6 item 22): each row also states `profile: harpsichord`, the humanise instrument,
  read apart as the binding's render half (`common.formation_binding.load_default_profiles`); `ConsortMix` still
  stays `None`. An explicit "instrument/style" stays the caller's, VERBATIM; only a bare style -- the Python
  callers' default since K9b, `HUMANISATION_DEFAULT_STYLE` -- takes the rows' instrument, as a consort's rows
  give theirs. The tools' `--humanise` default is built from the rows, still `harpsichord/baroque`. Nothing moves.)*
- No `.brief`, header or render changes. The canon's compass read of the same default
  (`canon/canon_compass.py:82`) reads this datum too; canons stay closed.

### 2.2 The types (new module `common/domain_formation.py`, frozen, A009; the binding types moved to `common/domain_formation_binding.py` at K3, M008)

```python
@dataclass(frozen=True)
class HomeSource:
    kind: str                       # "artefact_row" | "mined" | "bound" | "band_centre"
    row: str = ""                   # artefact_row: the PART-named row in the genre's register_slice artefact
                                    # (the FULL frame: home, half-width, shape, apex, opening, gather)
    artefact: str = ""              # mined: the promoted per-part home artefact (§3.1), "<class>/<part>"
    position: tuple[float, float] | None = None   # bound: authored compass-position range in [0, 1]
    # band_centre: the midpoint of the part's planning band -- today's weave rule, restated
    half_width: int | None = None   # mined / bound / band_centre: the home WINDOW's half-width, semitones
                                    # (authored, D018 audit list); artefact_row reads the artefact's own

@dataclass(frozen=True)
class PartSpec:
    name: str        # formation-local id: "upper", "treble_1", "manual_2"
    body: str        # the performer id; equal ids = one player (L004)
    function: str    # "line" | "foundation" (the part that carries the harmonic bass when it sounds)
    band: str        # "body" (plans in the body's union band: a wandering keyboard hand) |
                     # "own"  (plans in its own actuator band: a fixed hand, #0400; every single-line player)
    home: HomeSource # every part has its OWN home source; a home group only couples the draws (§3.1)
    label: str       # display text for trace, fault text and engraving; never read as a rank

@dataclass(frozen=True)
class BodySpec:
    name: str
    order: tuple[str, ...]          # its parts TOP TO BOTTOM. Declared, not measured. Order rows exist only here
    hand_span: int | None           # the ruled simultaneous reach per hand (R8), keyboards with >= 3 parts only
    staves: str                     # "grand" | "one"
    staff_of: Mapping[str, int]     # part -> its HOME staff (R18's {S, A} / {T, B}); empty = by register (S10.6 item 90)

@dataclass(frozen=True)
class GapSource:
    kind: str                       # "mined" | "bound"
    artefact: str = ""              # mined: the class's per-movement adjacent home gaps, "<class>/<pair>";
                                    # G = their p90
    semitones: int | None = None    # bound: G, the authored largest |gap|, semitones

@dataclass(frozen=True)
class HomeGroup:
    members: tuple[str, ...]        # >= 2 parts, each on a DISTINCT body. Consecutive members share a band
    max_gap: GapSource              # couples the draws: each next member's home is drawn from its OWN source
                                    # truncated to within G of the previous member's (§3.1). Which member sits
                                    # higher is never declared: it falls out of the draws

@dataclass(frozen=True)
class PresenceSpec:
    tacet_causes: tuple[str, ...]              # owner causes that may seat T
    silent_bar_share: tuple[float, float] | None   # authored bound on a part's silent-bar share

@dataclass(frozen=True)
class Formation:
    name: str
    parts: tuple[PartSpec, ...]     # index i = track i = engine voice i
    bodies: Mapping[str, BodySpec]
    home_groups: tuple[HomeGroup, ...]
    eligible: tuple[str, ...]       # parts that may lead. The ruling: every part. The loader refuses fewer
                                    # unless a ruling is named beside the list (§4.2)
    presence: PresenceSpec
    fusion_max_bars: int            # veto bound: the longest fused run the plan admits (§5.3); 1 on every
                                    # formation, so a SUSTAINED fusion (>= 2 bars) is always vetoed; the checker's
                                    # `part_fusion` reads it (K9d, §5.4)
    collision_max_beats: int        # veto bound: the longest unison the plan admits (§5.3); `part_collision` reads it
    close_one_body: bool = False    # optional key, stated only as `true`: separate players on ONE keyboard, so a
                                    # 3-4-line retrieved close keeps Bach's spacing as one body (`keyboard_voices`
                                    # row, shared seat; toccata_implement.md S4h.3) -- keyboard_4_woven alone
```

Queries on `Formation` (each a few statements, M008):
- `pair_class(a, b) -> "shared" | "distinct"`: same body or not. **The one body test in the tree.**
- `order_pairs()`: adjacent (upper, lower) pairs inside each body, from `BodySpec.order`. The only source of any
  order row, clearance or within-body crossing check.
- `shared_home_pairs()`: consecutive members of each home group. With the co-run pairs, the only source of the
  fusion and collision vetoes between players (§5.3).
- `foundation()`: the one part with `function: foundation`.
- `principal_of(homes, runner)`, `partner_side(runner, partner)` (§4.5, §5.2): here, in `common/`, so the executor
  layer can call them (A009).
- `body_of(v)`, `label(v)`, `staff(v)`, `home_group_of(v)`.

The loader `common/formation_load.py` sits in `common/`, next to `common/artefact_gates.py`, so the planner, the
checker and the mix can all read it (A009 forbids the checker and the renderers importing `planner/`). It is
exact-key (the `artefact_gates` pattern). It refuses, naming the fix:
- a body whose `order` does not list exactly its parts;
- a body whose parts are not contiguous in part order. A brace spans a run of staves. Today this is asserted
  twice, in `mix/consort_stereo.py:48-53` and `output/staff_layout.py:52-59`. It moves to load time, once;
- a home group with two members on one body (a body keeps order; sharing is for players);
- a consort row that binds an actuator its instrument does not declare (exists today in `mix.consort_actuators`);
- an `eligible` list that omits a part without a named ruling; a `hand_span` on a body with fewer than three parts;
- a formation whose part count is not the genre's fixed count, nor in its declared list of counts (§2.5);
- a part in two home groups; a formation with no `function: foundation` part or with more than one (the root pin,
  the close floor and the final floor read exactly one; a single-part formation's part is its foundation, as
  `voice_layout` makes voice 0 both top and bass today);
- a `staff_of` key that is not a part of its body; a non-empty `staff_of` that omits one of its parts, names a staff
  other than 1 or 2, climbs back up a staff down the body's `order`, seats more than two parts on one staff, or sits
  on a body that is not `staves: grand` or not its formation's only body (a grand staff engraves one body; S10.6
  item 90);
- a `mined`, `bound` or `band_centre` home with no `half_width`;
- a genre lead policy of `report` bound to a formation OUTSIDE its provenance's formation list (§4.2): a new
  formation reached by `--consort` on a pre-core genre is refused, naming the fix (compose it on its own genre).

Each refusal ships a must-reject fixture (E007).

### 2.3 How the planner sees a formation

- Genre -> `consort:` -> binding -> `formation:`. Or, with no consort, the default binding (§2.1).
- `scoring_from_formation(binding) -> Scoring` (in `driver_scoring.py`) replaces `keyboard_scoring`
  (`driver_scoring.py:53-87`), `scoring_from_instrumentation`, `_hand_bound_scoring` (`:188-203`) and the
  dispatcher `scoring_from_consort` (`:157-185`).
- **`band` is load-bearing.** Today a keyboard consort names no actuator and scores through `keyboard_scoring`,
  whose hands plan in the union band. Naming an actuator routes through `_hand_bound_scoring` (`:178-179`), which
  sets `plans_alone=True` (`:212`) and would move notes. So a keyboard row names its actuator AND its part says
  `band: body`. The keyboard formations reproduce `keyboard_scoring`'s seating exactly: the foundation part on the
  left hand, every other part on the right (`driver_scoring.py:85`). **The keyboard rows' `actuator:` keys land at
  K1, in the same commit that replaces `scoring_from_consort`**: the live parser reads `actuator` from every row
  (`mix/consort_descriptor.build_consort`), so an actuator key written while `scoring_from_consort` still routes
  any actuator to `_hand_bound_scoring` would move every harpsichord and organ piece. K0 writes only the keys the
  live code ignores (`formation:`, `part:`).
- `Scoring` gains `formation: Formation` at the first stage that reads it (K1 as built: deferred, §10.6 item 18).
  `Instrument.body` and `planning_body` (`common/domain_instrument.py:58-66`)
  are SET from the formation: `body` from `PartSpec.body`; `planning_body` is body-scoped, `<body>/<actuator>`
  for a `band: own` part on a body of two or more parts (a hand bound for the piece, #0400), and EMPTY otherwise,
  so the key falls back to the body (a single-part body, or a `band: body` hand). The compass union
  (`domain_scoring.py:49-72`) groups by `Instrument.body` and follows the formation with no edit. The planning band
  groups by `inst.planning_body or inst.body or inst.name` (`:44-46`), which is NOT body-scoped: every wind
  actuator is named `breath` and every string one `bow`, so an actuator-name key would union a wind trio's bands.
  The body-scoped key keeps every partition today's: `harpsichord_rh` becomes `keyboard/right_hand`, and a
  single-line player's group is its own body.
- **A hand-free keyboard part** (KB3 on) binds an actuator LIST: the binding types it `actuators: tuple[str,
  ...]`. Its `Instrument` is the union of those actuators' ranges, with per-window capability read through
  `hand_of` (§6.1). Until KB3 every keyboard part binds exactly one actuator. (Built at KB3.1, 2026-10-02, dark:
  `ConsortVoice.actuators`, YAML `actuators: [..]` beside the one-hand `actuator:`, a `band: body` part only;
  `driver_capability.part_instrument` rides the union (`harpsichord_rh_lh`); consort `harpsichord3_free`, bound by no
  genre until KB3.4. Stages: `output/nvoice_parts/kb3/design.md`.)
- **The one-line-per-hand refusal** (`mix.consort_actuators.validate_consort_actuators`) is scoped to `band: own` parts (a hand held
  for the whole piece). `band: body` parts may share a seating actuator, as `keyboard_scoring` seats every
  non-foundation part on the right hand today; otherwise K1 could not load `harpsichord3`, which the canons bind.
- The planner never builds a `VoiceLayout`. It asks the formation. `common/voice_layout.py` loses readers stage by
  stage and is deleted when its last reader converts (K12, §10).

### 2.4 Worked examples, as data

**(1) Keyboard two-voice prelude, N=2**, `data/formations/keyboard_2.yaml`

```yaml
schema: formation
name: keyboard_2
why: one player, two hands; the hands keep their order (L004; Bach rh~lh inverted 0.0%, census obbligato)
parts:
  - {name: upper, body: keyboard, function: line,       band: body, label: soprano,
     home: {kind: artefact_row, row: upper}}
  - {name: lower, body: keyboard, function: foundation, band: body, label: bass,
     home: {kind: artefact_row, row: lower}}
bodies:
  keyboard: {order: [upper, lower], hand_span: null, staves: grand, staff_of: {}}
home_groups: []
eligible: [upper, lower]
presence: {tacet_causes: [solo], silent_bar_share: null}
fusion_max_bars: 1          # authored veto bound (D018 audit list): a sustained fused run is vetoed. Read by A3b's
                            # co-run pair and, since K9d, the checker's part_fusion on a distinct-body pair (none at
                            # the keyboard); one-body evidence: keyboard_baseline longest fused span 6 (census)
collision_max_beats: 1
```
- `harpsichord.yaml` gains `formation: keyboard_2` and `part: upper` / `part: lower` on its two rows at K0, and
  `actuator: right_hand` / `actuator: left_hand` at K1 (§2.3). `organ`, `clavichord` and `piano` the same.
- `hand_span: null`. R8 is read by no composed piece (as written this said "only where a preset declares
  `inner_seat`", but no preset ever declared it; since K8 only the census tools read it, through
  `body_reach`: S10.6 item 80). Putting 12 on N=2 would switch on a hand-span check for approved pieces.
- The labels `soprano` / `bass` are display text, chosen so no emitted text changes.
- `row: upper` / `row: lower`: the `preludes` and `inventions` artefacts' rows are re-keyed by hand from rank
  names to part names at K7, values unchanged (the C9 precedent).
- `violin_duo` (one violin, two voices, on purpose) and `harp` (its instrument declares ONE actuator, `data/consorts/harp.yaml:5-13`) become formation `one_player_2`: two parts on one body, each row naming no actuator, as scored today. `violin_duo` is bound by no
  genre. No shipped consort has two identical single-line instruments on separate players, so making
  identical instruments separate bodies moves nothing on master (consort list read).

**(2) Keyboard three-voice prelude, N=3**, `keyboard_3.yaml` (new at KB3): parts `upper` (line), `middle`
(line), `lower` (foundation) on body `keyboard`, `order: [upper, middle, lower]`, `hand_span: 12` (R8, ruled),
`staves: grand`.
- The middle part draws its OWN home, never phi times the outer gap: an `artefact_row` source, the promoted
  `preludes_3v` frame's middle row re-keyed to part names (fig13, 13 movements, under the RULED Q4
  `floor_exception`), so it has a whole frame (home, shape, apex, opening, gather). Its place below `upper` and
  above `lower` is an order row of the body (§5.2), not a property of the draw.
- The middle part is HAND-FREE: its consort row names `actuators: [right_hand, left_hand]`, and the hand is chosen
  per chord window under the span (`hand_of`, §6.1). keyboard_3 binds a NEW consort (`harpsichord3_free`), never
  `harpsichord3`, which the closed canons bind.
- `eligible` lists all three. The middle part leads (PT §1.2: "the middle of three is no filler"). keyboard_3 is a
  NEW formation, so its every-part guarantee is hard (§4.2).
- **`harpsichord3` itself restates today at K1** as formation `keyboard_3_rh`: the same three parts, the middle
  seated on the right hand for the whole piece exactly as `keyboard_scoring` does (`driver_scoring.py:85`), no
  `hand_span`, `eligible` all three. The canons that bind it plan no rotation and read no `every_part` policy
  (§4.2, "Not applicable"). `harpsichord4` likewise restates as `keyboard_4_rh` (no genre binds it today).

**(3) Keyboard four-voice prelude, N=4**, `keyboard_4.yaml` (new at KB4, on a new consort `harpsichord4_free`):
parts `upper, inner_high, inner_low, lower` on body `keyboard`, `hand_span: 12`, `staff_of: {upper: 1,
inner_high: 1, inner_low: 2, lower: 2}` (R18). Both inner parts are hand-free. **Their homes are mined, as `artefact_row` sources:** four-part keyboard evidence CLEARS the floor (trusted4,
94 movements, PV §3.3), and on a keyboard the parts are identified by order (inverted 0.5%, census
keyboard_baseline), so the per-movement frame of the k-th line by order IS the k-th part's. KB4 promotes a
part-named `keyboard_4v` frame artefact from trusted4's strict 79 (§ How to read). The S0 rank tools mine N in
{2, 3} only (`tools/research/mine_register_frame_ranks.py`: `--voices` over `constants_rank.RANK_NAMES`, which has 2 and 3;
`DESIGN_POPULATION` and `TOPIC_BY_VOICES` likewise; `census_nvoice_seats.py` fixes `VOICES = 3`), so KB4 first
extends them: a 4-voice rank vocabulary, the trusted4 population pin, its preregistration and topic.
PV §6's "tenor 53/59/64" is a BAR-median quantile pooled over 2702 bars, wider than a per-movement spread: it is
evidence, not the source.

**(4) Trio sonata: two identical flutes and a bass**, `trio_sonata.yaml`

```yaml
name: trio_sonata
why: >-
  Two equal trebles and a bass, three players (the continuo realisation is harmony, not a part: NPC). Bach has
  8 movements (BWV 1039, 1079): below the n=16 floor, so every value is an AUTHORED bound from Bach's own spread,
  ear-judged. The five other composers are evidence only (ruled 2026-09-28).
parts:
  - {name: treble_1, body: player_1, function: line,       band: own, label: "treble I",
     home: {kind: bound, position: [0.355, 0.516]}}   # Bach FLUTE treble positions, per movement, .355-.516
  - {name: treble_2, body: player_2, function: line,       band: own, label: "treble II",
     home: {kind: bound, position: [0.355, 0.516]}}   # the same bound: the trebles are equals
  - {name: bass,     body: player_3, function: foundation, band: own, label: bass,
     home: {kind: bound, position: [0.29, 0.37]}}     # Bach bass pos p10-p90 .289-.368 (n=8: min and max); home p50 50
# every home above also carries `half_width: 5` (authored: a fourth each side), the window principal_of reads
bodies:
  player_1: {order: [treble_1], hand_span: null, staves: one, staff_of: {}}
  player_2: {order: [treble_2], hand_span: null, staves: one, staff_of: {}}
  player_3: {order: [bass],     hand_span: null, staves: one, staff_of: {}}
home_groups:
  - members: [treble_1, treble_2]
    max_gap: {kind: bound, semitones: 5}              # Bach per-movement treble home |gap| 0-5 (2, 0, 4, 2, 3, 4, 5, 2)
eligible: [treble_1, treble_2, bass]
presence: {tacet_causes: [solo, entry, breath], silent_bar_share: [0.0, 0.09]}   # Bach silent p90 .048-.083 (n=8:
                                                      # the maxima; the .083 is 1079.1's violin)
fusion_max_bars: 1                                    # sustained fusion (>= 2 bars) vetoed; Bach's longest fused
                                                      # treble run, 3 bars, is evidence, never an allowance
collision_max_beats: 1
```

**Reversed for one formation (operator 2026-10-03, "2. yes"):** `trio_continuo` (`docs/Tier3_Design/trio_continuo.md`)
WRITES the continuo realisation as a part -- the continuo's right hand (`accompany: support`) over a walking bass
(`accompany: walk`), both outside `eligible`, under two thematic leads. The exclusion above stands for `trio_sonata`
and every other formation.

- The treble bound is the FLUTE movements' own spread (1039, and 1079's flute part). 1079's violin treble
  (position .341 on the violin) is evidence only: compass positions are instrument-specific (a gamba plays a
  treble line high on its compass; a flute does not).
- The trebles' draw: `treble_1` from its bound; `treble_2` from the same bound truncated to within 5 semitones of
  `treble_1`'s home (§3.1). On `flute_concert` [60, 91] both land in about 71-76, inside Bach's observed treble
  homes 69-76, and which sits higher is the draw's.
Consort `flute_pair_cello.yaml`: `formation: trio_sonata`; rows `{part: treble_1, instrument: flute_concert}`,
`{part: treble_2, instrument: flute_concert}`, `{part: bass, instrument: cello}`, plus mix keys. It needs a
temperament certificate and his approval to write. Two violins and a cello is one more consort file on the same
formation, no code.

**(5) Four-recorder consort (soprano ban lifted)**, `consort_4.yaml`
- Parts `line_1` .. `line_4` on bodies `player_1` .. `player_4`; `line_4` is the foundation. Labels are neutral
  ("voice 1" .. "voice 4"): a recorder part is not "the soprano" once it crosses.
- Each part's home is `{kind: bound, position: [0.30, 0.50]}` on its OWN recorder's compass. One home group,
  `members: [line_1, line_2, line_3, line_4]`, `max_gap: {kind: bound, semitones: G}` with G authored at R4 (the
  arithmetic below): every CONSECUTIVE pair's homes lie within G, so every recorder can cross its neighbour, as his
  example asks; non-consecutive members are not coupled.
- **Arithmetic** (on the stepped compasses soprano [72,95], alto [65,91], tenor [60,83], bass [53,76]): the
  untruncated positions put the homes in 79-84, 73-78, 67-72 and 60-65. The one-pass truncation to within G of
  the previous member's home is NOT a tail cut: simulated over 200,000 draws at G = 7 (round-2 critique), it cuts
  on average 29% of the alto's own bound, 50% of the tenor's and 75% of the bass's, and pins the bass home near
  the top of its bound (p10/p50/p90 63.0/64.2/64.5). So G is NOT fixed here: R4 authors it by simulating this
  draw, with the criterion that no member loses more than a third of its own bound; a G wider than the compass
  step (a sixth, 9) is the first candidate. G goes on D018's audit list with its provenance.
- `presence: {tacet_causes: [solo, entry, breath], silent_bar_share: [0.0, 0.20]}`. `breath` reads the
  instruments' `requires_rest` / `breath_unit` facts.
- Bach's only four-part ensemble evidence, `strings_4`, is four movements of BWV 1070, a suite of doubtful
  attribution: evidence only, and weak (homes violin_1 72, violin_2 69, viola 62, bass 50: its bottom step is an
  octave). Every value here is authored and ear-judged. Telemann's four violins are evidence only.
- Consort `recorder_quartet.yaml` binds soprano, alto, tenor and bass recorder. Owed before it composes (§10.6):
  the four-body pan, the bass floor, and a genre that carries four parts off the keyboard.
- *(Built at R4, 2026-10-02 night, under the operator's delegation.)* The bass is a GREAT BASS recorder in C
  ([48, 71], the tenor an octave down; §10.6 item 6), so the quartet is soprano / alto / tenor / great bass, its
  bottom step an octave (as BWV 1070's). The genre is lane D2's woven `fugue4`, which reads `band_centre` homes and
  no home group, so `consort_4` states centre homes (`trio_3`'s shape) plus `entry` presence, the trio's hand-off
  marks and tenure [2, 6]. The bound homes and the one home group above are NOT built; for the record, on the
  built compasses the draw's exact enumeration puts the first G meeting the stated criterion (no member losing more
  than a third of its bound on average) at **13**: G = 12 cuts the great bass's bound by 0.42 on average (the tenor
  home 72 leaves it 60 alone), G = 13 by 0.28; the upper pairs are never cut at G >= 11. A mixed four-part consort, `quadro` (soprano recorder / oboe / viola / cello on a drawn-home formation, `consort_4_drawn`), was built 2026-10-02/03 and DELETED 2026-10-03 on the operator's ear ("still cacophony, it's the consort, delete it"; its measurement: the viola sat 12 dB under, pitch in tune -- log 2026-10-03). Key evenness of the great bass (`tools/measure_key_evenness.py`, 2026-10-02 night): the extended keys 48-52 sit on the register trend (+8.4 dB/octave, the recorder's weak low notes), no neighbour jump; its two jumps over 2 dB net of the trend (D#4-E4 +2.7, F4-F#4 +3.9) are the bass recorder's own samples, which `recorder_trio` and `recorder_duo` play today -- not regulated (regulation is the operator's ruling).

**(6) Organ trio: two manuals and pedal, three players**, `organ_trio.yaml`
- Parts `manual_1`, `manual_2` (lines), `pedal` (foundation). Each is its own body. The manuals are ruled. The
  pedal as its own body was **decided under his delegation** (§10.6): the ruling that made the manuals separate
  players rests on the ear hearing separate LINES, which the pedal is too, and Bach's manual~pedal pairs are
  inverted 0.0% and 1.5%, so nothing audible depends on it.
- One home group `[manual_1, manual_2]`, `max_gap` `mined` from the per-movement manual home gap (strict scope:
  3-14, median 5, nearest-rank p90 10, 22 movements: clears the floor). Each manual's home is `mined` from its own per-movement position
  spread. Bach home medians (strict scope, 22 movements): manual_1 73, manual_2 67, pedal 50.
- **The pedal's home was to be `bound` until a pedal actuator existed.** The census held no pedal position
  (`organ.yaml` declares no pedal actuator, so no compass to read against). *(As built at O.0, 2026-10-02, decided
  under the delegation: O authored the actuator -- `data/instruments/organ_two_manual.yaml`, pedal C..d' [36, 62],
  monophonic -- the census re-read the pedal's position (.500/.538/.615, census scope), and the class clears the
  floor, so the pedal is `mined` like the manuals, by this section's own rule. Bach's pedal homes 48-52, median 50,
  strict scope.)*
- **The pedal is eligible to lead.** Bach's pedal leads 4.5% of bars (strict scope; census .041). Rare is
  not never, and the ruling is "every part". Its eligibility at an event is the usual test (§4.2): can it carry
  the event's material in its own compass.
- It needs an instrument file with actuators `manual_1`, `manual_2`, `pedal`. Today `organ.yaml` declares only
  `right_hand` and `left_hand`. The census read manual_2's compass position against `organ:left_hand` (census
  two_manual: pos p50 1.032, "outside" p50 .517), so every position spread is re-read against the new actuators
  before it is promoted. *(As built at O.0: `organ_two_manual` declares `manual_1` and `manual_2` as Bach's manual,
  C..c''' [36, 84] with the whole compass live to the top and a planning floor of 48 -- his trios reach 84 in 20 of
  22 strict movements and never pass it, and no manual line but 660's due-bassi second bass goes below 48 -- and the
  pedal above. Re-read (census scope): manual_1 position p10/p50/p90 .750/.792/.792, manual_2 .583/.667/.750, pedal
  .500/.538/.615, outside-compass share 0.0 everywhere. The pedal's ACTUATOR is named `pedalboard` since `50aea4f51`
  (2026-10-02; M011 reads `pedal` as the pedal point), the part keeps the name `pedal`. The strict scope is data, `data/selection/mined_scope.yaml`;
  `tools/research/promote_part_homes.py` writes `data/mined/nvoice/part_homes/two_manual.yaml` (22 movements: per movement
  each part's home and position, every pair's gap, the tenure turns, the hand-offs and the palette marks' incidence),
  read by `planner/part_homes_load.py` for `part_home_draw`'s `mined` branch. Formation `organ_trio.yaml` lands
  dark, loaded by name only. Design and measurements: `output/nvoice_parts/o/design.md`.)*

**(7) Obbligato.** `flute_harpsichord` RESTATES as formation `obbligato_1`: part `solo` on `player_1`; `rh`, `lh`
on body `keyboard`, `band: own` (#0400), `order: [rh, lh]`; every home `band_centre` with an authored `half_width`,
and NO home group -- so no stage before a ruled one changes what it composes (the woven path would otherwise read
its drawn homes and shared-home vetoes from T1). The designed FLUTE OBBLIGATO is a separate NEW formation,
`obbligato_flute` (a new consort beside `flute_harpsichord`, as `trio_sonata` stands beside `trio_3`), built when
a genre needs it (no stage of this build): one home group `[solo, rh]`, homes as follows. The obbligato class clears
the floor (39 movements, strict scope; solo~rh inverted 21.6%; rh~lh inverted 0.0%), but its homes are NOT
instrument-neutral: the gamba solos of 1027-1029 sit at .59-.77 of their compass and 11-18 semitones under the
right hand; the flute solos at .45-.58 and above it; and the right hand's register follows the solo instrument
(in the flute sonatas it sits at MIDI 66-74, median 69, 4-11 under the flute; pooled, its p50 is 73). So for a
FLUTE obbligato every home is `bound`, authored from the flute movements (1030, 1032; 5 movements, below the
floor) as evidence -- the solo, `rh` and `lh` alike -- and `max_gap` is `bound` at 11 (the flute movements'
|solo - rh| gaps: 4, 7, 8, 9, 11). The pooled class is evidence for a violin or gamba formation only.
`consort_hand_binding.md`'s rule (flute against the right hand crosses freely; the two hands strict) is exactly
the body data of both formations.

**(8) The shipped consorts and their formations**, restating today's bodies exactly (checked against
`data/consorts/`; `wind_trio` is master's name for `sinfonia_trio`). K0 writes one formation file per class
*(the consort list as of 2026-09-28; `data/formations/_readme.md` holds today's table, and since 2026-11-22 the
keyboard consorts are layouts, see the status line)*:

| Formation | Bodies | Consorts |
|---|---|---|
| `keyboard_2` | 1 (two hands, `band: body`) | harpsichord, organ, clavichord, piano |
| `keyboard_3_rh` | 1 (three parts; the middle on the right hand) | harpsichord3 (the canons) |
| `keyboard_4_rh` | 1 (four parts; the inner parts on the right hand) | harpsichord4 |
| `one_player_2` | 1 (two parts, no actuator named) | violin_duo, harp |
| `obbligato_1` | 2 (a solo; two hands of one keyboard) | flute_harpsichord |
| `duo_2` | 2 (two single-line players, no home group) | flute_cello, oboe_violone, recorder_alto_bassoon, recorder_duo, violin_cello, violin_isolation |
| `trio_3` | 3 (three single-line players, no home group) | recorder_trio, wind_trio |
| `solo_1` | 1 (one single-line part) | cello, violin |

- `trio_3` is not `trio_sonata`: it has no home group, so it restates today's three separate instruments with no
  planned crossing; its parts' homes are `band_centre` (§3.1), today's weave rule. (`duo_2`'s were too, until K7 re-declared them `artefact_row`, restating the draw SD makes: S10.6 item 69.)
- **A placeholder row** (`violin_isolation`'s cello, `placeholder: true`) stays a CONSORT-row fact: the part exists in
  the formation (`duo_2`), and the render skips it as `consort_bodies` does today (`consort_stereo.py:41-43`).
- The keyboard formations of (2) and (3), hand-free, are NEW at KB3 / KB4 on new consorts; the `_rh` formations
  restate `harpsichord3` / `harpsichord4` exactly and are never edited by KB3 or KB4.

### 2.5 The voice count: fixed or declared, N from the consort (ruled 2026-09-28)

The operator's voice-count ruling (session b960cfd2; not yet in any doc before this design): a genre either
FIXES one count where the count is its identity (duetto 2, invention 2, sinfonia 3) or DECLARES the counts it
admits as an explicit list, `voice_counts: [2, 3, 4]`, never absent (absent is a fallback default or a draw, both
refused). N comes from the chosen CONSORT's part count, validated against the genre's count or list; there is NO
`--voices N` flag (a second source that could contradict the consort). N is never drawn, so this is not the
refused "voice_count as an axis".
- **The loader** (§2.2) refuses a formation whose part count is not the genre's fixed count, nor in its list.
- **The keyboard prelude** declares a list at KB3 (`voice_counts: [2, 3]`, then `[2, 3, 4]` at KB4), and its
  N=3 and N=4 pieces bind `harpsichord3_free` / `harpsichord4_free`: there are no `prelude3` / `prelude4` genre
  files. Its texture preset is chosen per formation (`texture: {keyboard_2: runner_companions_2v, keyboard_3:
  runner_companions_3v}`), the preset naming the formation it is written for (§3.3).
- **Every other genre keeps its fixed count** until a stage says otherwise; praeludium and prelude_arch stay
  fixed at 2 (no ruling widens them).
- **As built at KB3.4** (2026-10-02 night): `brief/brief_voice_count.py` (exactly one of the keys in a genre FILE; N
  the consort's part count, a brief's `voice_count` checked, never obeyed; a fixed count never overridden) and
  `brief/brief_formation_keys.py` (the per-formation keys `texture`, `register_slice`, `metre_exclude`, projected on
  the consort's formation; a declared genre writes each as a map). `prelude.yaml`: `voice_counts: [2, 3]`, its maps
  covering keyboard_2, duo_2 and one_player_2 (the 2v rows) and keyboard_3 (`runner_companions_3v`, `preludes_3v`,
  R10's 4/4 as the six other pool metres excluded). `resolve_texture` asserts the preset names the formation.
- **Tier-1 text:** `axes.md` §6/§8 ("each genre fixes its own count") and `vocabulary.md` §4 are amended at KB3,
  the first stage where one genre admits two counts. Owed by the ruling itself (§12 item 17): subject library
  frames per N, and a possible merge of invention and sinfonia into one imitative genre admitting [2, 3].

---

## 3. Homes

### 3.1 Where a part's home comes from

*(As built at T1c, 2026-10-02: the CENTRE-ONLY draw is its own module, `planner/part_home_draw.py:
draw_part_homes(*, scoring, seed) -> PartHomes` (`common/domain_part_homes.py`), not a branch of
`register_frame_draw.py`, whose `artefact_row` frame draw is unchanged. It draws `bound` homes (whole semitones, the
position bound's ends rounded on the part's own compass, truncated to the planning band and, inside a home group, to
within G of the previous member, one pass, no retry), refuses `mined` until its artefact is promoted, and draws
nothing for `artefact_row` / `band_centre`; each part on salt `SEED_PART_HOME_SALT` (769) + 2 * part. Compose does not
call it yet: its reader, the weave window, lands at T1d; the trio census draws it from `plan_read`'s scoring and
seed, the inputs compose will hand it (after the scoring, before the pair draw). Trio census: `output/nvoice_parts/t1/census.md`.)*

One function, `draw_part_homes(*, formation, artefacts, scoring, seed) -> dict[int, HomeBand]`, in
`planner/register_frame_draw.py`, replaces the rank loop `_draw` -> `_rank_voices` -> `_home_centre`
(`register_frame_draw.py:51-78, 81-92, 102-111` at `59549d1fe`, before K7; as built at K7 the loop stays in
`_draw` over `_part_rows` and `_home_centre`, `:56-84, 95-115, 125-134`).

| kind | when | how the value is drawn | today |
|---|---|---|---|
| `artefact_row` | the genre's `register_slice` artefact has a row for the part (keyboard: `preludes`, `inventions`) | band-conditioned quantile of the row's home marginal in `draw_home_centre`. The window reserves the drawn apex excursion and the same-body home gap. The draw uses a native observation where possible and otherwise admits the nearest fitting octave image of the empirical mode. | identical; the row is named by DATA, not by "rank i on seat i" (`_part_rows`, `:95-115`) |
| `mined` | the formation class clears n=16 on Bach's strict scope (two_manual 22) and the part's instrument family matches the class's movements | D018 inverse-CDF over the class's per-movement compass-POSITION values, converted to MIDI on the part's own compass | built at O.0 (`planner/part_home_draw.py` over `planner/part_homes_load.py`; each converted value rounded to the semitone, the sample truncated first, an empty truncation refused; G of a mined gap = the pair's nearest-rank p90) |
| `bound` | below the floor (trio sonata 8, strings_4 4, a flute obbligato solo, any consort with no corpus) | uniform draw inside the authored position bound, converted to MIDI on the part's own compass | new; the bound is the decision, and the ear judges it |
| `band_centre` | a formation that restates today's weave (`trio_3`; the duos until K7, item 69) | the midpoint of the part's planning band (`weave/weave_register.py:28-30`) | identical |

- **Only `artefact_row` carries a whole frame** (home, half-width, shape, apex, opening, gather:
  `register_frame_draw.py:56-84`). So a part on a Form that reads a RegisterFrame (the spun and imitative paths)
  takes an `artefact_row` source. Keyboard N=3's middle reads the promoted `preludes_3v` rows (fig13, 13
  movements, under the RULED Q4 `floor_exception`, PV §9 "Ruled on revision 4"), and keyboard N=4's inner parts a
  `keyboard_4v` artefact promoted from trusted4's strict 79 movements at KB4. `mined`, `bound` and
  `band_centre` give a home CENTRE only, which is all the woven path reads (§3.4). A spun-path formation with no
  register_slice artefact (the organ trio, if carried by a spun Form) first gets one promoted at its stage.
- **The home WINDOW** (centre plus half-width) is what `principal_of`'s disjointness test, `partner_side`'s
  geometry case and the shadow's disjoint-window rule read (§4.5). For `artefact_row` it is today's `HomeBand`
  (half-width from the artefact's `home_sd` column); for `mined`, `bound` and `band_centre` it is the drawn centre
  plus the source's authored `half_width` (on D018's audit list).
- **Which compass a position converts on:** the part's own actuator's compass for a `band: own` part; the body's
  UNION compass for a `band: body` part (a hand-free keyboard part).

- **The composer never reads the census file**, and the promote tool does not either. `census.yaml` stores only
  p10/p50/p90 per class, which cannot drive an inverse-CDF. A promote tool re-runs the census MEASURE per
  movement on the corpus (`nvoice_parts_census._measure`, the census's own function, over the strict scope) and
  writes a schema-gated artefact, `data/mined/nvoice/part_homes/<class>.yaml`, holding per-movement values: each
  part's home and compass position, each adjacent pair's home gap, each turn's length, and each movement's mark
  COUNTS (§4.3). The census stays a diagnostic.
- **Positions move with the instrument.** `mined` and `bound` homes are compass positions. So the M011 swap test
  (compose on an instrument a fifth lower) moves them.
- **Keyboard `artefact_row` homes stay MIDI marginals** (ear-approved). The keyboard formations are therefore on
  the swap test's allow-list, with that reason (§3.3).
- **Truncation.** Every draw is truncated inside the part's planning band (`Instrument.planning_low/high`, as
  today, `:129-134`), so a band-edge home is refused at the draw (RA §4.1 "rung 0").
- **Home groups are drawn in one pass, with no retry loop.** Every member draws from its OWN source, on its own
  part-index salt. The first member's draw is untruncated (beyond its planning band). Each next member's draw is
  truncated to [home(previous) - G, home(previous) + G], G from the group's `max_gap`, intersected with its own
  planning band. So each home stays inside its own measured spread, adjacent members stay within G of each other,
  and which of two members sits higher is whatever the draws give: no sign is drawn and no order declared. An
  empty interval throws, naming the group, the pair and the bands.
- **`draw_frame`'s rung-0 redraw loop is kept unchanged** (`register_frame_draw.py:40-53`: up to
  `_FRAME_REDRAW_LIMIT` = 8 redraws on `seed + attempt * _REDRAW_STRIDE`, then the assert), because a keyboard
  piece whose first draw fails feasibility composes from a sub-seed today; K7's byte identity depends on it. The
  home-group draw above is a NEW draw for new formations and adds no retry.
- **Salts.** Today a home's salt is `SEED_REG_HOME_SALT + REG_VOICE_SALT_STRIDE * index` (`:110`), where `index`
  enumerates `_rank_voices` (`:58`), which returns (top, bass) (`:81-92`; all three at `59549d1fe`, before K7). It
  becomes the PART index (as built, `:133` over `_part_rows`, `:95-115`). At keyboard
  N=2 the upper part is index 0 and the lower index 1, the same as rank order, so the draw is byte-identical. New
  salts (the mark mix, the mark draw, the rotation tie permutation, the turn-length draw) are new primes
  registered in `AXIS_SALTS`. None is drawn for keyboard_2, so no existing stream moves.
- **Apex, opening, gather** stay per part, drawn from the same source. Before K7 only `RANK_TOP` got the quantile
  draw (`:66`, `:70` at `59549d1fe`). That rule becomes a schema rule of the artefact (S10.6 item 71): its FIRST
  row carries the apex span and the quantile-drawn fields (`apex_h`, `opening`), stated in the file and enforced
  by the loader (`RegisterArtefact.apex_row`), and the draw applies them to the part whose home row it is
  (`:70`, `:74`), so N=2 is unchanged and no code names a rank.
- **Feasibility.** Today it demands `home[voices[0]] - home[voices[-1]] >= FIGURATION_SUPPORT_CLEARANCE`
  (`:144-147` at `59549d1fe`; as built, `:169-171`; the clearance is 8, `common/constants_figuration.py:291`). It
  becomes: for every `order_pairs()` pair, the upper home clears the lower by the clearance. Distinct-body pairs get
  no clearance: they may share a band. **As built at KB3.5** (`planner/register_frame_floors.pair_clearance`): the
  pair's clearance is 8, or Bach's tightest home gap for that pair of rows where it is tighter -- the 3-row
  preludes put the middle home 6.27 under the upper at the tightest (median 7.0, 9 of 13 under 8), so 8 would
  refuse most Bach-like frames; both 2-row artefacts' tightest gaps clear 8 (9.0, 15.4), so N=2 is unchanged.

### 3.2 What replaces phi

Nothing: **phi retires.** Phi placed the middle line as a fraction of the gap between the outer pair, the "filler
between soprano and bass" he ruled wrong (`prelude_voices.md` §9, ruled item 5). Here:
- a keyboard middle part draws its own home (§2.4 ex. 2);
- its place below `upper` and above `lower` is an order row of the body (§5.2);
- an ensemble middle part has its own `bound` or `mined` home.

### 3.3 What replaces the fixed 64/52 (and 67, and the lift)

These are root-anchor SEAT targets, a different space from the sounding-centre homes (RA §4.1 "Home space").
Today:
- `FIGURATION_UPPER/LOWER_TARGET_MIDI = 64/52` (`common/constants_figuration.py:265-266`), read by RANK through
  `FIGURATION_RANK_TARGET_MIDI` (`:353-356`) into `SpanRoles.fig_target/walk_target` (`register/span_frame.py:57-75`);
- `BASS_LED_SUPPORT_LIFT = 12` (`constants_figuration.py:275`), added when the walk is the upper voice;
- `GAIT_MELODY_TARGET_MIDI = 67` for the dance melody, and 52 for the dance bass (`gait/gait_span.py:80-89`).

**They move to the FORM's data, keyed by the formation's part names.** They never go into the formation: a seat
target is a Form fact (the prelude's 64/52 and the dance's 67 are different Forms on one formation). **As built at
K4:** keyed by owner SELECTOR, not part name, so one preset serves keyboard_2 and duo_2 (S10.6 item 45); the
numbers stated once in `data/seat_targets/ear_approved_2v.yaml`, which the presets and the chromatic probe name
(item 47); the lift by part order until `partner_side` (item 46); the gait's values stay K11's (item 51).
- The spun path's texture preset gains `seat_targets: {upper: 64, lower: 52}` and `principal_lift: 12`, and names
  the formation it is written for (`formation: keyboard_2`). The loader refuses a part name the formation lacks.
- The periodic Form's gait data gains `seat_targets: {melody: {upper: 67}, bass: {lower: 52}}` (restated at K11:
  keyed by owner SELECTOR, not part name (item 45's reason: part-name keys would refuse a dance on a duo_2
  consort), in `data/seat_targets/gait_2v.yaml` (`first_in_order: 67`, `foundation: 52`, `principal_lift: 0`),
  named by `gait.gait_parts.SEAT_TARGETS` (a module constant of the gait's part resolver, its one reader), never a
  genre or brief key; S10.6 items 134-135).

`seat_target(part, role, frame)` in `register/span_frame.py` returns the Form's value when one is given (plus
`principal_lift` when the part is principal ABOVE a runner in its body). Otherwise it derives the target from the
drawn home through the existing home-to-seat conversion (RA §4.1: the seat-window and cell-reach machinery).

So the keyboard carries 64/52/67/12 as DATA, with provenance "ear-approved; D018 debt at N=2" (the same status as
the N=2 owner clock, `planner/device_schedule_owner.py:16-19`). The constants and the rank map are deleted. New
formations derive their seats from drawn homes. The branch is keyed on data.

**The keyboard and the M011 swap test.** A MIDI seat target does not move on an instrument a fifth lower, so the
swap test cannot pass on the keyboard formations as they stand. They sit on the swap test's allow-list, with the
reason "ear-approved MIDI homes and seat targets". Converting them to compass positions would reproduce 64/52 on
the harpsichord but not on the organ, piano or clavichord (**inferred**: the organ right hand is [53, 96], so the
same position lands higher). That would move approved and published pieces (006 is an organ prelude). It is **not
a stage of this build** (decided under the delegation, §10.6 item 3).

### 3.4 The shared home is the planned crossing

*(Since his R16, 2026-10-06, `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S27: the homes are drawn once in
`formal_planner._finalize_plan` and stored on the plan, `FormalPlan.part_homes`, which every stage reads. As built at
T1d.1, 2026-10-02: the woven homes are drawn once per piece in `driver_weave._weave_body_substituting`,
on `brief.seed` before the substitution loop -- the one compose site holding both the scoring and the seed on the
woven path; a substitute re-draws the material, never the homes -- traced as `L2w Home` lines, and threaded through
`weave_realise.realise_notes` -> `complex_from_scoring` -> `register_dicts` -> `weave_register.window`, whose centre
is the drawn home for a `bound` / `mined` part (a drawn-kind part with no homes is refused, never the midpoint) and
the planning-band midpoint otherwise. Not drawn before the subject draw: the subject register gate is seed-blind and
memoised per binding, so it reads the TWO ENDS of each drawn part's bound (`part_home_draw.bound_end_homes`) and
admits a row only where both admit it; the arch check reads no centre yet, so both ends answer alike (pinned by a
test). Every shipped formation draws no home: no shipped piece moves. Design: `output/nvoice_parts/t1/design.md`
S17.)*

- RA §4.2 as amended: between players a planned crossing is a HOME decision, not an event.
- The census says why. Obbligato distinct pairs with homes within a fifth are inverted 31% of the time; a sixth
  to a tenth apart, 4.7%; further, 0.2% (census obbligato "gap" rows). Bach's trio trebles: homes 2 semitones apart
  (medians 74, 72), inverted 31.9%, 4.4 crossings per 10 bars.
- So a formation that wants two players to cross puts them in one home group. Each part stays "stationary at its
  home" (RA §4.2). Their lines pass through each other as **continuation**. No row, price or placement plans a
  particular continuation crossing.
- **Who consumes the home, per path** (the critique's finding: `draw_part_homes` had no consumer off the keyboard):
  - **spun path** (device_schedule, prelude_arch): the register frame, as today; a part's frame fields (home,
    shape, apex, opening, gather, half-width) come from a `register_slice` artefact row (§3.1 `artefact_row`);
  - **woven path** (the sinfonia, the trio sonata): the weave has NO register plan (`run_register_plan` returns
    None for a genre with no `register_slice`, `register_driver_step.py:143-148`); its register is
    `weave_register.window`, centred today on the midpoint of each voice's planning band
    (`weave/weave_register.py:19-31`). The core adds ONE data flow: the window's centre becomes the part's drawn
    home (§3.1 `bound`/`mined`), where the formation gives one; the `band_centre` source (§3.1) restates today's
    midpoint exactly for the formations that restate today's consorts (`trio_3`). This is a new consumer of the
    home, not the register DP. **Where and when the woven homes are drawn:** once per piece, in the plan prefix
    BEFORE the subject draw, on the piece seed with the home salt (`draw_part_homes`), because the subject draw
    reads the register too;
  - **the woven path's SECOND register reader, the subject arch gate** (`subject_source_register_admits._register_frame`,
    `:56-71`): it rebuilt (compass, bands, centres) itself with midpoint centres until W, and now reads `weave_register.register_dicts` (item 145), memoised per binding, and filters
    the DCP subject pool before the seed index; its docstring promises it and the deployed warning "can never
    disagree". It is routed through `weave_register.register_dicts` (one definition, identical today; planned for K1, built at W, S10.6 item 145). From T1, for
    a formation with drawn homes, it evaluates the arch at BOTH ends of each part's bound: conservative (sufficient
    for every draw, not necessary: it may refuse a subject some draws would admit), still memoised per binding,
    and the deployed warning reads the drawn home. Today the arch check reads no centre
    (`weave/weave_register_check.py:35-53`), so the two-end rule binds only once it does;
  - **imitative path** (invention, duetto): the frame and the imitative DP, as today (keyboard formations only).
- **Where MATERIAL changes hands at a crossing, it is an exchange** (RA §4.2 table): a permutation of material
  carriage over the pair, with a formal joint and thematic identity. The existing `RegisterEvent` kind `exchange`
  carries it (`common/domain_register.py:21`, the carriage mapping at `:100-112`), and today only the imitative
  path emits one, at a certified DCP voice exchange (`register_events.py:115-126`). The core does NOT make a lead
  hand-off an exchange: RA §4.2's formal-joint set is deliberately undefined, and declaring every Form event a
  joint would make "at a joint" vacuous. No new event type.
- **A `cross` MARK at a hand-off** (the incoming lead entering on the far side of the outgoing one, census NPC §5)
  has NO mechanism on either trio carrier today: the weave places an entry by its seatability test, and the spun
  DP seats only the walk (`register_script_costs.py:176`). It is therefore out of every palette until its
  mechanism is designed (§4.3, §12 item 16). Crossing still HAPPENS, as continuation in a shared home: Bach's
  trio trebles cross 4.4 times per 10 bars, and only 16% of those crossings are exchanges (census trio
  "homes within a fifth" `exchange_share` .161).
- A distinct-body pair NOT in a group may still cross when its homes happen to lie within a tenth. No row forbids
  it: it has no order row.

---

## 4. Roles over parts

### 4.1 One lead schedule: the owner schedule over N parts

`OwnerSchedule` (`common/domain_span_texture.py:172-194`) stays the ONE statement of who leads each body bar, and
why. Changes to `OwnerTurn` (`:163-169`):
- `owner` becomes a PART INDEX. Today it is asserted to be a member of `FIGURATION_LEAD_ROLES` = {soprano, bass}
  (`:185-186`; `common/constants_figuration.py:357`). (Built at K2; the role set was deleted at K3, when each
  span came to name its owner as `FigurationSpec.lead_part`.)
- `co_owner: int | None`: the second running part of a co-run turn (§4.6).
- `mark: frozenset[str]`: the marks of the hand-off INTO this turn. It is non-empty only where the owner differs
  from the previous turn's owner. A turn that changes only its CAUSE is no hand-off. Turns are maximal by (owner,
  cause) (`:193-194`), so a cause change under one owner carries no mark and is never refused for lacking one.
- `lead_by_bar() -> tuple[int, ...]`: the one accessor read by the checker, the mix carrier, the no-entry mix
  default and the trace (§8). (Through K10 it has no production reader: the mix and the trace read `.turns`; its
  readers are T1's, §10.6 item 117.)

**Tenure laws** (a data string selecting one of a closed set; which law a genre runs is GENRE DATA, never a
test on N or on the consort):

| law | where | what it does |
|---|---|---|
| `period_pair` | keyboard N=2 device_schedule (exists, `device_schedule_owner.py:118-136`) | unchanged arithmetic; the alternation reads the preset's rotation of selectors `[first_in_order, foundation]` (K2 as built, §10.6 item 28) instead of the soprano/bass literals. Byte-identical |
| `even_split` | keyboard N=2 prelude_arch (exists, `:190-209`) | the same, over the same rotation. Byte-identical |
| `entry_rotation` | the imitative and woven Forms as they are (invention, duetto, the sinfonia) | the existing `LeadSchedule` (`plan_lead_schedule`, `planner/entry_planner_sequence.py:36-62`, `round_robin` / `woven`) and the weave's station leads stay the choosers and become the INPUT from which owner turns over parts are EMITTED (T1; moved from K10 and W, §10.6 items 117, 140). Their choices are unchanged, so the inventions and the sinfonia stay byte-identical |
| `rotation` | the NEW formations' genres (keyboard N=3/N=4 preludes, the trio sonata, the organ trio, the consort), each naming it in its data | new, §4.2. One law, so keyboard_3, keyboard_4, the trio and the consort need no other. *(On the spun device walk, KB3.2, 2026-10-02, dark: `planner.spun_rotation_owner`; the Form runs {`period_pair`, `rotation`} and its preset chooses; the migration run is FIXED to the foundation (the figure still sinks into the bass), the foundation never leads a pedal, and the preset's per-cause selectors and the per-piece solo part are validated but unread under it -- the lead is the rotation's at every bar, a D.solo the lead alone. `output/nvoice_parts/kb3/design.md`.)* |

**Where the lead policy lives, per Form** (the law, `turns.every_part`, `handoffs.marks`, the mark palette,
`co_run_causes`, the role-to-producer table, the owner selectors):

| Form | data home | lead source; what `lead_by_bar()` returns |
|---|---|---|
| device_schedule, prelude_arch (spun) | the texture preset (exists) | the `OwnerSchedule` (exists) |
| imitative, woven | a `lead:` block in the genre file, exact-key, read by the brief resolver (new at K10). It ABSORBS the existing `lead_strategy` key (`brief_resolver_genre.py:195-199`; one statement, A007); a `.brief` carrying `lead_strategy` keeps loading, mapped into the block (every published `.brief` has `lead_strategy: round_robin`) | owner turns emitted from the `LeadSchedule` / station leads: a bar's owner is the part stating the subject or answer at the latest entry at or before it (overlapping exposition entries hand the lead to the newest); an episode bar's owner is the episode's sequence leader. Their causes (new at K10 in `OWNER_CAUSES`): `entry`, `episode`. These turns feed the checker (the `.trace` does not print them, so K10 declares no trace change); the MIX keeps today's `lead_timeline` (below) (K10 as built: the block holds `strategy` only and is OPTIONAL on every genre, item 119; the emission, its causes and the turns' consumers moved to T1, item 117) |
| periodic (the dances, shelved) | the gait data | no owner schedule; `lead_by_bar()` is the figurations' lead part (today's `carrier_timeline`, `mix/resolve.py:118-122`). No rotation is designed (the dances are shelved) |
| canon, canon_engine (closed) | none | the dux; no rotation (canons are closed, 2026-09-14) |
| solo_line (cello, violin) | none | the one part; the guarantee is vacuous at N=1 |

**The mix's lead source is unchanged per Form** (§8.1): the spun Forms read `lead_by_bar()` (their owner
schedule IS today's `fig_voice`); the imitative and woven Forms keep `lead_timeline` (`mix/mix_resolve_timeline.py:34-64`,
phrase-granular: the leader is fixed per PHRASE from the latest entry at or before its start, with no episode
rule), whose entries K10 and W do not change; the periodic Form keeps `carrier_timeline`. So the performed
pass cannot move at K10 or W. The imitative path's existing every-voice invariant, `assert_voice_coverage` ("voice v never leads an
entry", `planner/plan_invariants_checks.py:75-90`), is the imitative Form's statement of the guarantee today. It
stays a HARD plan invariant until T1, whose `entry_rotation` emitter states it as its post-condition, so the rule is
stated once (A007); a fold into the `report`-mode `every_part_turn` would weaken it (§10.6 item 118).

The owner literals move to the texture preset as SELECTORS over formation data, never part names: `pedal_owner:
first_in_order`, `develop_owner: first_in_order`, `spin_owner: first_in_order`, `migration_owner: foundation`.
Today they are literals (`device_schedule_owner.py:173-187` [S06]; the device ISA [S09, S10]; `prelude_arch.py`
[S11]; the solo literal [S25]). `first_in_order` is the first part of the FORMATION's part order (`upper` at a
keyboard) -- defined on the formation, never on the runner it selects, so it is well-defined on a multi-body
formation. The solo owner keeps its per-piece choice (`solo_lead_role`,
`composition_model/device_schedule_model.py:278`), mapped to a part through the formation (built at K2 as
`device_schedule_solo.solo_lead_part`).

### 4.2 WHEN, WHO, HOW LONG: the `rotation` law and the every-part guarantee

*(As built at T1b.2, 2026-10-02, imitative Forms: the law is `planner/rotation_law.py` behind
`plan_lead_schedule`'s `rotation` strategy (`planner/lead_rotation_plan.py`, called in `plan_entries`): its events are
the development plan's caused bars and the recap, fixed before any lead is chosen; the tie permutation and the tenure
draws run on the Form's own seeded lead stream (`SEED_FORM_LEAD_SALT`); the tenure bound is the FORMATION's
`tenure: [lo, hi]` (trio_sonata [2, 6]), so no `.brief` moves; the guarantee (`planner/lead_guarantee.py`) refuses a
starved part at the owner-turn emitter -- rung 3 only, rungs 1-2 and the marked-entry clause land with their inputs
(T1c/T1d); every part is seatable at every event until the seat probe lands. Under `rotation` the owner-turn emitter
(`planner/entry_rotation_turns.py`) emits the LAW's turns, not one per entry: an exposition entry closer than two bars
to its predecessor is an answer inside the turn, and an episode keeps the current owner (a one-bar exchange is an
answer; the woven Form's episodes are labels). Census, 24 trio seeds (T1, `census.md`): 0 refused, every part a 2+
bar turn in 24/24, 1.5 lead changes per 10 bars, an exact A-B-C cycle in every seed (O7). On the WOVEN path a stretto event's lead is FIXED at source to the foundation (T1d.2a: the weave seats one stretto geometry; `planner/entry_event_treatments.py` states each event's treatment before the leads, `rotation_order(fixed=)` rotates around it), so the planned and sounded stretto leads agree; O1 (published 010) stays his. Design: `output/nvoice_parts/t1/
design.md` S15.)*
*(KB3.2b, 2026-10-02 night, the spun keyboard trio: the law's TENURE wait, and whether a completed turn fed its part, count the turn's longest SINGLE-OWNER run -- a co-run (swell) panel's bars count for no part and break a run, as `spun_rotation_owner._assert_turns` counts them; the two-bar floor stays a turn's duration; a turn the panel ate keeps its part's place in the longest-waiting order (`rotation_order(co_run=)`, KB3.2 MINOR 3; imitative callers pass none, so nothing moves there). Rung 2 also serves a STARVED part: where the events left are no more than the parts no turn has fed and some remaining event could still seat, the longest-waiting such part takes the event once the current turn has its 2 bars and its owner is fed; and a part the NEXT event, under 2 bars away, could not seat is never chosen. Each move changes only a case the law would otherwise lose a part in (or a one-bar turn S4.2 forbids); both run INSIDE the law rather than as S4.2's re-planning ladder (the KB3.2 forced hand-over's precedent) and write no trace line. Census, keyboard trio seeds 1-24: plan refusals 4 -> 1 (seed 12: the foundation cannot lead its pedal and the Form's three events leave it no turn -- rung 3, named).)*
*(O7 ANSWERED 2026-10-02 for the organ trio: "manuals lead, pedal guaranteed a turn", not an equal cycle. Built dark as the lead strategy `lines_lead` (`planner/lead_lines_plan.py`, stage O): the same rotation law over the formation's eligible parts, the foundation seatable only at an event fixed to it -- the woven stretto's, else ONE development event drawn first on the lead stream when the law left it no two-bar turn (never the recap) -- and REFUSED (L030) where no event can give it one. The trio sonata keeps `rotation` until he widens the ruling. Both strategies are `ROTATION_LEAD_STRATEGIES`: the emitter emits the law's turns under either.)*
*(The organ PEDAL's pace, O.1b 2026-10-02: a formation part may state `pace` (its shortest inter-onset); the weave sounds every line in that part on the pace grid -- line-local, the first note kept, off-grid notes absorbed -- except a full subject statement, plain or inverted (`common.domain_realisation.is_full_subject`, 2026-10-05: the inversion device's statement had been paced into a skeleton), which keeps its rhythm (Bach's pedal walks in quavers, 16th share .10 vs the manuals' .53, and states his subject as written). `organ_trio`'s pedal states `[1, 8]`. `output/nvoice_parts/o/design.md` S11.)*

**When: only at an event the Form already makes.** `planner/lead_events.py: lead_events(plan)` lists the bars at
which the Form already changes something a listener hears, with the material each offers:

| Form | events it already has |
|---|---|
| device_schedule | device block boundaries, the migration run, D.solo, develop, pedal, the swell (`device_schedule_owner.py:147-187`) |
| prelude_arch | phase boundaries (`even_split`) |
| imitative (invention, duetto) | exposition and development entries (`plan_entries`); episode starts [S59]; a certified DCP voice exchange (RA §4.2) |
| woven (sinfonia, trio sonata) | stations: entries, episode marches, strettos (`weave/`, [A16]-[A20]) |

A hand-off never lands on a randomly drawn bar (the brief's must-not list). **Swap turns are not a `rotation`
event:** they are arithmetic on a per-piece drawn period (`device_schedule_owner.py:118-136`), the pattern
`planner_authority_rejected.md` §3 refuses ("a modulus on the bar index"), lawful at N=2 only on PV's ruled
clock precedent (PV §7(D)). So they feed `period_pair` at keyboard N=2 and nothing else.

**Who: the longest-waiting eligible part.** `next_lead(event, turns_so_far, formation, homes)`:
1. Candidates: the formation's `eligible` parts.
2. Eligible HERE: the part can carry the event's material in its own compass and idiom at the event's key. For
   an entry, the weave's seatability test. For a figure, the part's home band.
3. Choose the candidate whose last turn ended longest ago. A part that never led has waited longest.
4. Ties: one per-piece permutation draw on its own salted stream (D018), never a per-bar coin.

This is turn-taking (PT §1.4), not a lottery.

**How long: drawn from TENURE, never from the one-bar proxy turns.** The census "turn" is every maximal run with
one onset-density lead; "tenure" is the subset of turns of 2 bars or more (NPC §5). The full turn population has
a MEDIAN of 1 bar (trio, obbligato and two_manual p10/p50 = 1/1), and the ratified target forbids exactly that: a
lead tenure lasts "a span ... not a bar or a single phrase", and the lead must not flicker (PT §1.2). Most of
those one-bar proxy turns are answers inside a call-and-response, which the onset proxy reads as a lead change.
So:
- the law draws each turn's wanted length from the TENURE spread, per formation: `mined` where its class clears
  the floor (the organ trio from two_manual, strict 2/3/7 bars, p10/p50/p90; keyboard N=3 and N=4 from the
  keyboard class, strict fig3 + trusted4, census 2/3/6), an authored bound from Bach's own tenure spread where it
  does not (the trio [2, 6], Bach tenure p10/p90 2/6, his longest trio turns reaching 10-16 bars; the recorder
  consort authored with the trio and strings_4, 2/3/10, as evidence);
- the law SKIPS a Form event (the lead stays) while the current turn is shorter than its drawn length;
- **a planned owner turn is never one bar long**, except the last turn before the close where the Form's events
  leave no room, which the plan traces by name. A one-bar exchange of material is an ANSWER inside a turn
  (call-and-response: the `echo` material, PT §1.4), never an owner change;
- the one-bar proxy turns stay a diagnostic of the census ruler, never a target.

**The guarantee, `every_part_turn`** (`planner/lead_guarantee.py`, a plan invariant with must-reject fixtures).
Every eligible part holds at least one turn that:
- has a single owner (a co-run turn does not count: PT §1.2 wants "the line");
- lasts at least 2 bars (tenure, NPC §5);
- is entered by a marked hand-off (§4.3).

When the law's own choices leave a part out, the plan changes by a ladder of musical moves. Each rung changes the
law's INPUT and re-plans the chain whole (RA §4.2 ladder semantics):
1. **Make it eligible by octave:** at the latest event before the last quarter of the body where the part was
   ineligible, re-place the event's octave inside the part's compass. **Never its key level:** a texture wish may
   not rewrite the tonal plan (the ontology is top-down, and the key plan is Bob's "binding fault" on the
   sinfonia).
2. **Accept a shorter rival:** skip the tenure wait of the turn before, so the event reaches the part -- but
   never below 2 bars: if the turn before would fall under 2 bars, go to rung 3.
3. **Refuse** (L030), naming the part and every event it was ineligible for, and why.

**Bach, for scale** (census `movements_where_every_part_holds_a_tenure`, onset proxy): trio 5 of 8, obbligato
24 of 39 (strict scope), two_manual 8 of 22, keyboard_baseline 54 of 108, strings_4 2 of 4. The guarantee is the
RULING ("every part gets a crack of the whip"), not Bach's rate: the proxy is blind to a long-note subject, so
Bach's shortfall is partly the ruler's. It bears on the refusal-rate stops (§11): the organ trio's and the
keyboard's guarantee will bind harder than the proxy says Bach does.

**Its strength is data, `turns.every_part: hard | report`** (in the Form's lead-policy home, §4.1). `hard` is the
default. The loader refuses a `report` with no provenance. The provenances:
- **The pre-core genres** (prelude, praeludium, prelude_arch, invention, duetto, the sinfonia): `report`,
  provenance "N2 approved set and published pieces byte-identical; decided under the operator's delegation
  2026-09-28 (§10.6 item 1)". Why it cannot be hard there: the N=2 swap period is one point, 2 bars
  (`data/grammars/device_schedule/base_recipes.yaml:93`), and `bass_led_bars(period=2, ...)` returns 1
  (`device_schedule_owner.py:99-115`; its docstring says "a swap of 2 gives a bass turn of 1"). So a prelude with
  no migration run gives the lower part only 1-bar turns. A hard guarantee would refuse or move approved pieces
  in a stage no ruling ordered.
- **The toccata** is one of those pre-core genres. After the migration ban (M2) its lower part runs the figure
  only in a foundation D.solo, a single unaccompanied line (praeludium seeds 75 and 86 of 1-90; §10.6 item 201,
  not extended): its contract, a fixed leaping bass, is its identity, and the migration ruling's own principle is
  that the contract wins. So it stays `report` (decided under the delegation, §10.6 item 2).
- **Not applicable:** the closed canons (no rotation) and the solo_line genres (one part).
- **A `report` names the formations it covers** (`turns.every_part: {mode: report, formations: [...],
  provenance: ...}`): the pre-core genres' own formations (`keyboard_2`, `keyboard_3_rh`, `keyboard_4_rh`,
  `trio_3`, `duo_2`, `one_player_2`, `obbligato_1`, `solo_1`), so every consort a genre composes on today stays
  composable (e.g. `sinfonia --consort harpsichord --consort-layout three_fixed`, which `sinfonia.yaml` keeps available). The loader refuses a `report` policy bound to any other formation (§2.2), so `sinfonia
  --consort flute_pair_cello` (the trio sonata's formation) or `--consort harpsichord3_free` (keyboard_3) is
  refused by name rather than composing a new formation under the old law.

`report` means the invariant is RUN BY A TOOL over the plans (`tools/research/nvoice_parts_ours.py` through the plan mirror,
K2), and its result goes to Chaz and the operator; nothing is written into the `.trace` (so no trace byte moves:
this concerns the REPORT tool's result; a PLANNED mark, such as M1's `echo`, is a plan decision that D003 prints
on its turn line, `figure_memory.md` S5)
and Bob never sees it (he judges only the notes, `bob.md` Isolation). It changes nothing. **Every new formation is
`hard`**, keyboard_3 and keyboard_4 included.

### 4.3 Marked hand-offs

A hand-off is an owner change. Its marks are the census's (NPC §5), made plan facts that the plan can GUARANTEE:

| mark | what the plan does | who realises it | pairs |
|---|---|---|---|
| `entry` | the incoming part rests for >= 1 beat before its first onset | a planned `PresenceRest(part, start, end, cause=entry)` window, BELOW span level (§4.7): the incoming part's span seat stays what it is; the producer leaves the window silent; the register plan's `entry` event is the re-entry (RA §4.2: a breath) | every pair |
| `yield` | the outgoing part is H or T in the incoming's first bar (<= 1 onset) | the texture plan: the outgoing seat's role in the incoming turn's first span | every pair |
| `echo` | the incoming turn's first cell restates the outgoing's last cell's interval run | spun Forms: a PLAN mark by cell identity, stamped after M1's runner plan (`figure_memory.md` S5; reported, never forced). Imitative and woven: the entry plan states in the incoming part the material the outgoing just stated | spun from M1; imitative and woven from T1 |

- **`cross` is in NO palette.** A hand-off whose incoming lead enters on the far side of the outgoing one (the
  census `cross` mark) has no mechanism on either trio carrier (§3.4): the weave places an entry by its
  seatability test, and the spun DP seats only the walk. Designing one (the weave's station search placing the
  incoming statement across the outgoing line) is §12 item 16, owned by T1's design. Crossings still happen, as
  continuation in a shared home.
- **On every new formation, every planned hand-off carries at least one mark** (`handoffs.marks: hard`). `none`
  is never drawn. Bach's onset proxy leaves many hand-offs unmarked -- trio 39%, obbligato 48% (strict scope),
  organ trio 30%, keyboard 65%, strings 53% -- but the proxy cannot see a change of material (NPC §5). The target
  is a hand-off the listener hears (PT §1.2), and published 007 has 10 of 11 unmarked (brief §3). A planned
  unmarked hand-off is the fault, not a style. The keyboard formations depart furthest from the proxy, with the
  palette {entry, yield, echo}.
  **RELAXED at KB3.3 (his ruling (a), 2026-10-02 night, by the summary session's delegation, his veto standing;
  consistent with his trio-marks ruling the same day -- Bach's own mix, not a mark on every hand-off):** every
  hand-off the texture can HOLD is marked. On keyboard_3 only `yield` is guaranteeable today: the outgoing part is
  held through the incoming turn's first bar wherever it sits as the secondary, or as a principal whose family can
  hold one note (a dialogue peer, a held or suspension principal, a drone pedal); a hand-over onto a walk pedal, a
  shadow, a leaping bass or a co-run is planned UNMARKED and counted (`planner.texture_yield.held_handoffs`), and
  KB3.4's census measures that share. The policy is PER MARK (`handoffs.marks.modes`: yield `hard`, echo `report`).
- **THE TRIO SONATA IS RULED OTHERWISE** (his ruling (B), 2026-10-02, `output/nvoice_parts/t2/QUESTION_trio_marks.md`;
  built at T1d.2e, `output/nvoice_parts/t2/design_t1d2e.md`): its marks are drawn from Bach's own trio shares
  (`trio_sonata.yaml` `handoff_marks: {entry: 0.05, yield: 0.14, echo: 0.15}`, the parts census's; 14 of Bach's 16
  entry marks are mid-piece rests), otherwise SEAMLESS -- the hard rule above and the authored .15/.42/.43 do not
  bind it. On the woven trio only `entry` is drawn (`planner/handoff_mark_draw.py`: one draw per hand-off on its own
  stream); `echo` is structural there (every rotation turn opens with the subject the outgoing turn stated) and is
  reported, never stamped, and `yield` cannot be realised at an entry turn (the outgoing part carries a
  countersubject through the incoming turn's first bar; KB3.3's held yield is the spun keyboard's).
- **Which mark** is drawn (D018), per formation from ITS OWN class where that class clears the floor, from
  per-movement evidence the promote tool writes (§3.1), never from the census's pooled shares. The census's marks
  are MULTI-LABEL incidence (a hand-off counts toward every mark it carries: about a third of Bach's marked trio
  hand-offs carry two or more), so a piece's mix is built as follows: per movement, the share of each PALETTE mark
  among that movement's palette-mark incidences (movements with no palette-marked hand-off are excluded, so a
  movement marked only by `cross` contributes nothing); per piece, one quantile draw per palette mark from those
  per-movement shares, renormalised over the palette (per-axis draws, never one movement's whole vector,
  `planner_authority_rejected.md` §3). If every draw is 0 the mix cannot be renormalised and the plan REFUSES by
  name (L030), never a default mix. Each hand-off then draws ONE mark kind from that mix, on its own stream,
  restricted to the pair's palette; other marks the producers realise too are incidental and reported. Only the
  KIND is drawn; the bar is the Form's event.
- **The classes, per formation:** the organ trio mines two_manual (strict, 22 movements; pooled palette shares
  renormalised entry .13, yield .33, echo .55); keyboard N=3 and N=4 mine the keyboard class (strict fig3 +
  trusted4; census pooled .23 / .41 / .36). The trio sonata and the four-recorder consort are below the floor: their
  mix is AUTHORED (on D018's audit list), with the trio (pooled .15 / .42 / .43) and obbligato (strict pooled .16 /
  .40 / .43) as evidence.
- **The palette is data** (the Form's lead-policy home, §4.1). The loader refuses a mark the Form's producers
  cannot realise (a spun preset listing `echo` before M1).
- **When a drawn mark cannot be realised**, a ladder rung (RA §4.2 semantics: a change of the plan's input,
  trace-logged with its rung id): the hand-off takes the next mark in the palette's DATA order that its producers
  can realise; if none can, the plan refuses (L030), naming the hand-off. Never a silent substitute.
- **At the pre-core genres, marks are `report`**, with the same provenance as §4.2: measured by the K2 tool on
  the surface and reported to Chaz and the operator, never required. Note that `span_frame.handover_bars`
  (`register/span_frame.py:79-93`) is a register lean of the peer's last bar into the next entry, NOT an echo.
  The N=2 marks are not assumed; they are measured.

### 4.4 Each role is a distinct material producer (#0113)

The role-to-producer table is data in each Form's lead-policy home (§4.1). On the spun path it extends
`PRINCIPAL_BY_FAMILY` (`common/constants_texture.py:106-113`), which maps a family to (role, material, strike
rule). The PRODUCERS, by path:

| role | spun Form | imitative Form | woven Form |
|---|---|---|---|
| R runner / lead | the figure (`realizer/spun_cell.py`), in the part's own compass and idiom | the subject or answer at an entry (`entry/entry_renderer.py`); the episode's sequence leader (`episode/render_repetition.py`, the certified sequence) | the complex's SUBJECT line at a station's entry (`weave/weave_entry.py`); the leader of an episode march (`weave/weave_march.py`) |
| co-runner (§4.6) | A3b's derived cell (`planner/cell_derivations.py` feeding a new family module at A3b) | -- | the stretto follower (`weave/weave_stretto.py`) |
| C companion | peer (`realizer/spun_dialogue.py`), shadow (`spun_parallel.py`), leap (`spun_leapbass.py`) | the counter voice (`entry/entry_renderer_treatments.py`); the episode follower (`episode/render_follower.py`) | the complex's COUNTERSUBJECT lines, placed with the entry (`weave/weave_entry.py`) |
| H hold | held (`spun_gesture.py`), suspension (`spun_suspension.py`), pedal holder | -- | the dwell (`weave/weave_dwell.py`) |
| T tacet | a span T seat (solo) or a `PresenceRest` (§4.7) | a `PresenceRest` | a `PresenceRest` |

- **A producer is a (module, material) pair.** The weave's entry block places every line of the DCP complex in one
  call; its subject line and its countersubject lines are distinct materials (composed, certified two-line
  counterpoint, R10), so R and C there are distinct producers though one module places them.
- **The stretto follower is the one named exemption:** it states the subject, the R material, BY DESIGN (that is
  what a stretto is), and only under its listed co-run cause. The load check names it and exempts nothing else.
- **The weave's rest pass is NOT the T role.** `weave/weave_rest_pass.py` clips breaths off continuous cells toward
  the tessitura-role targets (`_TARGET_BEATS = {"treble": 6.75, "inner": 5.75, "bass": 2.75}`), each part taking
  its role's by its place in `parts.order` (converted at W from a dict keyed by register position, item 142): a
  post-surface grading, never a planned rest.

Two checks make #0113 structural: the load check on EVERY Form, the plan check on the spun and woven Forms:
- at load: every role maps to at least one producer, and no producer serves two roles (the stretto exemption
  named);
- at plan: on the spun path in `SpanTexture.__post_init__` (`domain_span_texture.py:79-111`); on the woven path in
  the per-station role plan that T1 adds for the genres that run the `rotation` law (a seat of every part, by
  role, at each station): within one span or station, no two sounding roles select the same producer with the
  same strike rule. The non-woven imitative Form (invention, duetto) is a pre-core two-part Form whose two lines
  are the certified DCP complex's subject and counter lines, distinct producers by construction (R10); its
  per-entry role plan and check are built when a new formation first rides it, not before (nothing rides it
  under the `rotation` law in this build).
- **Built on the woven trio (T1d.2f, `output/nvoice_parts/t2/design_t1d2f.md`), and the role plan as built:** no
  separate `StationRoles` type -- a station's roles ARE plan facts already: R the owner (`FormalPlan.owner_schedule`;
  on a rotation-law plan also `FormalPlan.rotation_owners`, bar -> part) or the entry's lead (`EntrySpec.lead_voice`),
  C the countersubjects at an entry and the other weaving part in a march, T a `PresenceRest` (§4.7), H the march
  support the weave picks. The weave's march reads the owner: in each copy the owner NEVER supports and carries the
  RUNNING cell (`weave_march.copy_cells`), instead of the cells exchanging by copy parity -- the exchange moved the
  figure every half bar whoever supported (Bob's "ping-pong", five reads; the half-bar lead changed in 0.59-0.83 of
  half-bars against Bach's trio 0.34, now 0.11-0.42). The #0113 check holds by construction there (subject,
  countersubject and dwell are distinct producers; the stretto follower the named exemption). Each copy's (lead,
  companion, hold) is recorded on `WovenBody` when its first reader lands (the checker kinds, T1d.2g).

### 4.5 Principal and secondaries

Today the principal is "the register bass unless it runs, otherwise the top" (`prelude_voices.md` §2). Here,
`principal_of(formation, homes, runner)` chooses among the parts whose home WINDOW is disjoint from the runner's
(so the pair's side is proven by geometry, RA §4.2's first proof mode), or which share the runner's body:
1. the `foundation` part, if it is not the runner and is a candidate;
2. otherwise the part at the OTHER end of the runner's body order, if the runner's body has two or more parts (at
   a keyboard, the top when the bass runs: today's rule);
3. otherwise the FIRST candidate in the formation's part order (data order, never a pitch read);
4. otherwise the plan refuses (L030), naming the formation, the homes and the windows.

No solver order is imposed between two players. In the four-recorder consort, when the foundation runs, the
first line whose window is disjoint from it is the principal; non-adjacent members of one home group are not
coupled, so such a line exists unless the homes crowd. §11 carries the refusal-rate stop.

**Why: the principal never shares the runner's window; secondaries may.**
- Every principal family (peer, held, suspension, shadow, leap, pedal holder; `constants_texture.py:106-113`) is
  SIDE-keyed. It seats "below a soprano-led figure or above a bass-led one" [S28-S33].
- By construction the principal's side is always known: body order within a body, disjoint windows between
  bodies. So the families run UNCHANGED at every formation.
- A SECONDARY's side, `partner_side(runner, partner)`: same body -> from the body order; distinct bodies with
  disjoint windows -> from the geometry; distinct bodies with overlapping windows -> `free`. `free` is the only
  new path in the families, and it is never taken at a keyboard.
- **The runner-locked shadow never serves a `free` secondary.** The shadow (`spun_parallel`, strike
  `locked_to_runner`, `constants_texture.py:104`) shares every onset with the figure; in the runner's own band it
  is a copied-rhythm line glued to the lead -- the refused reactive middle (TV-2) and the copied middle Bob
  refused on the woven sinfonia. It serves only across disjoint windows, as at the keyboard today.
- It keeps the texture layered (PT §1.3): a lead, a receding support at a distance, and a peer that may cross
  the lead. That answers the "all three busy at once" fault by structure, not by thinning (#0107).

At keyboard_2 `principal_of` returns exactly today's walk voice: the other hand. Secondaries are every other
sounding part, in PART order. The root pin, the close floor and the final floor read `formation.foundation()`
[S38, S39, S50]. Nothing reads "the lowest home" or "the farthest home": that would bring rank back under
another name. `principal_of`, `partner_side` and `pair_class` live on `Formation` in `common/domain_formation.py`,
so the executor layer (the episode solver, the knot renderer) can call them (A009).

### 4.6 Two parts running at once

- Bach: bars with no single onset-density lead are 12.6% of trio bars, 14.7% obbligato, 12.7% two_manual (strict
  scope). That is neither a count nor a bound of co-running: a tie in onset count (homophony, two held parts) is
  not two runners, and two runners at different note values have a single lead (NPC §5). A diagnostic only.
- Model: an owner turn with `co_owner` set, under a cause the Form lists in `co_run_causes`.
- `SpanTexture`'s "exactly one runner and one principal" (`domain_span_texture.py:88-89`) becomes: exactly one
  runner; at most one co-runner, only under a listed cause; exactly one principal unless the span is a solo.
- **The co-run's ear contract** (the Bob question at A3b and T3, in `bob.md`'s words, §8): the runner stays
  recognizably foremost through it, and the co-run is ENTERED AND LEFT as an event -- it starts with its cause
  (the swell, the stretto) and ends with it. Two parts running together with no start or end, or with no line
  leading through it, is the refused noodling.
- **A3b is the first build of this case** (ruled). It is the keyboard swell's second running voice. Its spec
  (`prelude_break_plan.md` §5.3, "The swell's density event, next -- A3b"): a derived cell of its own at the
  figure's note value, tiled per chord, its bar centre travelling 3-8 semitones, 3rds and 6ths with the figure on
  the beat at 0.59-0.79 of co-onsets, mixed contrary and parallel motion, a perfect parallel vetoed at the seat.
- **A3b BUILT (2026-10-02).** The swell's turn holds its owner (cause `swell`, co-owner the formation's principal,
  `planner.device_schedule_owner`); the co-run spans carry `FIGURE_FAMILY_CORUN` and a `CoRunMaterial` (member, pace,
  direction, the member's second SHAPE: `planner.texture_corun`). Per bar the pace is B (both run, every onset shared),
  F (the figure runs, the co-runner walks) or C (the co-runner runs, the figure walks), at most two B bars running and
  no two C bars but at a turn's end where the member ends so: every F or C bar shares half the union's onsets at most.
  Its octave is the register plan's (`planner.register_corun_turns`: the head's reach, a directed home, turn prices);
  its line is fill 2's, solved once over the turn (`planner.spun_corun_fill`), whose turn judgement reads the solved
  surface, its entry and barlines included (since 2026-10-07 only its ORDER, his ruling 3, is hard; D013, unison and
  fusion are traced costs, `spun_corun_tiers.judge`) (A3b.3 retired the register's seam veto: a solved line has no barline
  notes to judge in advance).
  A C bar's figure walk is known from the break plan before the grid, so the half-bar clock holds it on one chord
  (Bach's breath slows the harmony with it; `plan_harmonic_grid(walked=)`, design revision 3.6). **A3b.2 (revision
  4.2):** the co-runner's PITCHES are solved against the runner by M1w's exact solve -- the derivation keeps its
  rhythm and becomes a `contour` preference; the bar's root at the seat is pinned; `rub`, `tritone` (every move),
  `attack` (a struck dissonance), `sits`, `class` and `hidden` make it counterpoint -- because A3b.1's literal
  derivation was refused by Bob on the vertical (`output/nvoice_parts/a3b/STOP.md`). **A3b.3 (revision 5):** Bach's
  four co-run seconds are never a mirror (similar motion over contrary in all four), so the co-run states its
  MEMBER'S SHAPE, mined (`second_shape`): a stepwise `line` (821, 863, 868) or a chord `outline` (860), in the
  head's rhythm, no contour drawn. `attack` reaches EVERY common attack (A3b.2 charged beat onsets only), sparing a
  runner passing or neighbour note, a co-run non-chord tone (`sits`' to treat) and, in an outline, the chord's own
  dissonance. The family's TURN rule: the line pays `persist` only for a reversal by leap, the outline never.
- The second co-run cause, `stretto` on the woven Form, is admitted only after A3b lands (T1).
- **Fusion is read on EVERY co-run pair**, within one body or between players (§5.3) -- a traced COST since
  2026-10-07 (a checker WARNING kind: out of the rut), no longer a veto. Within one body the co-run keeps its order
  row HARD (his ruling 3); the unison (`voice_unison`, #0325) is a cost like fusion. A3b's own co-onset band
  (0.59-0.79) sits below the fused-bar threshold of 0.80 (NPC §4); the judgement reports a turn past it.

### 4.7 Where TACET fits

- Tacet is planned before the register solve, at two grains:
  - a **span T seat**: today's `solo` rule (a D.solo span seats its non-runners T, `prelude_voices.md` §4.4). The
    T-principal invariant (`domain_span_texture.py:97-107`: a T principal only under `solo`, every non-runner
    tacet) is unchanged;
  - a **`PresenceRest(part, start, end, cause)`**, a planned rest window BELOW span level, read by the producer,
    which leaves the window silent. Its causes: `entry` (the mark's beat of silence before an incoming lead) and
    `breath` (a wind or voice part's planned breath, from the `requires_rest` / `breath_unit` actuator facts:
    RA §6.9's missing "presence scheduler"). It never changes the span's seat, so it never meets the
    T-principal invariant.
- Rests are placed at hand-offs and at breaths, never as density thinning (#0107).
- **The weave's own entry breaths** (`weave/weaver_key.py:40-45`, `entry_breaths`: a head-rest or tail-rest on the
  accompaniment voices, tried by the gate's first-fit repair) stay the gate's LOCAL repair, never a T role:
  `PresenceRest` is the plan's input, and the breaths remain a feasibility move inside the station search.
- **Built (T1d.2e):** `common/domain_presence.py` (`PresenceRest`, causes `{entry}`), planned by the trio's mark draw
  on `FormalPlan.presence_rests` and produced by the weave (`weave/weave_presence.py`, read in `weaver_search._try`
  after a block is sounded and before it is gated: a note starting in the window dropped, one sounding into it cut,
  a full subject statement never touched). The formation rule refuses an `entry` share without `entry` in
  `presence.tacet_causes`.
- `PresenceSpec` bounds it per formation:
  - keyboard N=2: span T only under `solo` (today's rule); no `PresenceRest` is planned (the pre-core genres
    report marks, §4.3);
  - trio sonata: silent bars [0, 0.09] (Bach p90 .048-.083, n=8, the maxima);
  - consorts add `breath`.
- **The closed owner-cause set grows** (`constants_texture.OWNER_CAUSES`, today {swap_turn, migration, solo,
  develop, spin, pedal, phase}, asserted in `SeatRole` and `OwnerTurn`): `entry` and `episode` with the
  imitative and woven turns (§4.1), at T1 (moved from K10, where nothing reads them: §10.6 item 117); `swell` at A3b; `stretto` at T1. The
  PresenceRest causes `entry` and `breath` are a separate closed set, added at T1.
- **`PresenceRest` is unchanged by stage BR** (item 216, the BR design's S6): its `breath` cause stays an
  INSTRUMENT's breath, one part's planned silence. The PHRASE BREATH is a separate plan event,
  `common/domain_breath.py`'s `PhraseBreath` (with fill 1's resolution `BreathTouch` on the line-plan windows it
  touches) -- a JOINT two-part gesture whose silence is its last quarter (`vocabulary.md`, "phrase breath").
- The withdrawn S4.4 rule "a T seat is never the next runner" (`prelude_voices.md` §4.4, Presence) is NOT
  restated: the `entry` rest silences the next runner on purpose, just before its turn.
- A tacet part keeps its home and re-enters at it (the RA §4.2 entry event).

---

## 5. Crossing, fusion, collision

### 5.1 The pair relation is data

For every pair (a, b) the formation answers one question, `pair_class(a, b)`:
- **shared** (same body): an order row applies between adjacent parts of `BodySpec.order`. A crossing is a fault
  unless a `crossing_exempt` span names the pair (L004, #0356).
- **distinct** (different bodies): no order row, ever. Crossing is texture. The fusion and collision vetoes bind
  per path (§5.3, as built at M4, item 222): on the imitative path EVERY distinct pair -- since the operator's ruling
  of 2026-10-07 as a COST there, never a veto (the episode pair solve prices a collision, the certified carriers rank
  part faults, the emit gate reports them: `src/episode/_readme.md`); on the woven path the pairs
  in `shared_home_pairs()` (and, from T1d, the planned co-run pair); every co-run pair in its own family (A3b).

This replaces three rank readings of "order":
- `_pair_rows` takes `upper` as the lower index inside a body (`planner/register_ledger_build.py:97-99`). It reads
  `order_pairs()`.
- `_principal_runner_rows` emits an order row for every spun walk bar with NO body test
  (`register_ledger_build.py:109-131`, the pair ordered by `fig_is_upper` at `:128`) [S35]. Between players that
  contradicts L004. It gains the body test: only `shared` pairs get the solver row. A distinct-body principal's
  side is the geometry proof of §4.5. (Stale since K2 added the SD set, which runs the spun genres on duo_2's two
  bodies: gating the row there would move SD's notes before any geometry exists. **As built at K5 the gate is
  DEFERRED to K7**, where the home windows prove a distinct principal's side: S10.6 item 52.)
- `_check_voice_crossing` reads "the lower-index voice sounding below" (`checker/piece_checker_crossing.py:120-143`),
  scoped by `_shared_body_pair_selector` (`:179-203`). It reads the order from `BodySpec.order` (built at K9a: the
  checker's required `pairs` input, `checker/pair_scope`; the selector is gone, S10.6 items 85-86).

### 5.2 Order within one body

- Only `order_pairs()` produce order rows, clearance rows (`FIGURATION_SUPPORT_CLEARANCE`, #0264) and the side
  contract of every spun family [S16, S28-S33, A14].
- The side is DERIVED: `partner_side(runner, partner) -> "above" | "below" | "free"` (on `Formation`, §4.5):
  - same body: from `BodySpec.order`;
  - distinct bodies with disjoint home windows (the principal, or any secondary so placed): from the geometry;
  - distinct bodies with overlapping windows (a secondary only): `free`.
- It replaces `SecondVoiceRequest.fig_is_upper` [S17] and `figure_is_bass` [S13, S18].
- `figure_is_bass` has a second meaning: "the figure opens on the root if it is the bass figure" [S13]. That is a
  FUNCTION question: `runner in formation.foundation()`. At the keyboard it equals today's value.
- **As built at K5** (S10.6 items 52-60): `partner_side` on `Formation` returns `above` / `below` from the body order
  within a body and from the part order across bodies (the interim until K7's geometry; `free` waits for T1); the
  planner stamps the principal's side on the texture (`SpanTexture.runner_above`); the families keep their one
  bool, derived from that stamp, until T1; `figure_is_bass` is split into the opening's `runner_is_foundation` and
  the weave's `figure_below`; the order rows come from `order_pairs()`; `SpanRoles` is retired.

### 5.3 Fusion and collision: vetoes where both lines' notes are seen

The definitions are NPC §4's, so the plan, the checker and the census ruler speak one language.

**Fusion** (a pair, a bar): both parts sound >= 75% of the bar; >= 80% of their onsets are common; |d| <= 12
throughout; common moves go the same way >= 80%. **Sustained fusion:** >= 2 fused bars running -- what the ear
refuses ("two lines collapsing into one sound for bars on end", PT §1.1) and what `bob.md` and `part_fusion`
flag. Bach's trio trebles: fused 4.5% of bars, 1.25 sustained spans per 100 bars, longest 3 bars (census):
evidence, never an allowance.

**Collision** (operational, this design's): a unison of more than `collision_max_beats`, or >= 2 consecutive
common onsets in unison, outside a cadence arrival. A single passing unison inside a crossing is not a collision.
Bach's trio trebles sound the same note 6% of both-sounding time (PT §1.1). Ours on `recorder_trio`: 19.5% (brief
§3).

**Where the vetoes live.** Fusion and collision are ONSET and contour properties: the register ledger, which is
built from seat windows and has no notes, cannot host them (its `SeamRow` kinds are reach, order, compass and
apex, and a pair row there is an oriented shared-body `order` row, `common/domain_register_ledger.py:20-40`). So
the veto sits, per path, in the component that places one line against the other's notes:

| path | host of the veto | pairs |
|---|---|---|
| spun | the co-runner's family (A3b), which renders against the frozen runner (OD-1: a frozen voice is legitimate context); a `free` secondary's family (T1) likewise | co-run pairs; a `free` secondary against the runner |
| imitative | the episode pair solve and the entry's counter voice (M4 replaces the soft crossing cost there, §9.2 A2) | distinct-body pairs |
| woven | the weave's seat search at each station and dwell | shared-home pairs and the stretto pair |

- **Fusion:** a run of fused bars longer than `fusion_max_bars` = 1 is vetoed: a single fused bar passes, a
  SUSTAINED fusion never does. Geometry discharges it only by COMPUTATION: where both lines' onset grids are fully
  planned and independent and their computed common-onset share is below 0.80 in every bar, never by rule
  identity (two strike-rule ids do not prove different onsets; the shadow shares every onset with the figure).
- **Collision:** at a common onset, equal pitch is vetoed unless it is a cadence arrival or a single passing
  slice; a held unison is vetoed past `collision_max_beats` = 1 beat.
- **The woven path's two further hits** (`weave/weave_veto.py`, Bob-named on the trio sonata, record
  `output/nvoice_parts/t2/T2.md`): a STRONG-BEAT STRIKE on a shared-home pair -- one part attacking, on the bar or
  the half bar, the pitch the other sounds (T1d.2b; Bach's trio trebles 0-2.1 per 10 bars, ours 1.8-8.8) -- and an
  OCTAVE SHADOW on ANY pair wherever the veto runs -- two consecutive links of the checker's W4 beat-octave class,
  one part doubling another through three beats while moving (T1d.2c; Bach's 789 trio bars never chain two). The
  flutes' HUDDLE (a unison or a second at three consecutive subdivisions; Bach 0.13 per 10 bars) was built as a hit
  and WITHDRAWN: it refused whole subjects mid-search, because the rub is in the MATERIAL -- the rows the trio
  plays have lines that rub seated round one home (358 of the 3v frame's 513 rows do not; T1d.2d,
  `output/nvoice_parts/t2/design_t1d2d.md`). An admission refusing such rows before the weave was built and STOPPED
  at Bob (it drew subjects carrying false relations, and a dovetailed entry still rubbed); the cure is a
  close-position selection of the library's rows, designed with M3c.3's stored alterations, never a veto.
- **Where they are recorded:** the host writes each veto to the `.trace` (a render-side report), never into the
  register ledger, which is a pre-render plan object built from seat windows (and absent on the woven path).
- **The cadence-arrival exemption, operationally** (it must hold on scoring-free and corpus input too): a common
  onset at which the bass moves 5 -> 1 of the local key into a downbeat, or a slice inside a span the plan marks
  as a cadence.
- **They are hard vetoes, never weighted costs** (`planner_authority_rejected.md` §8 refuses tuned cost ratios
  without a ruling). Where a path ranks candidates, a vetoed candidate is removed, not penalised.

**Crossing is told apart from fusion by the notes, not by register.** A crossing is inverted slices between two
parts running DIFFERENT rhythms (Bach: at 69% of the trio trebles' crossings, at least half the nearby onsets are
not common). Fusion is the same rhythm, the same direction, in one octave, for bars. A planned crossing is
continuation in a shared home WITH the fusion veto holding. That is the whole distinction.

**The two limits are veto bounds, not decisions.** `fusion_max_bars` (1) and `collision_max_beats` (1) cap a
fault; they choose nothing musical. D018 names such a feasibility bound as outside its reach. They are authored,
so they are recorded on D018's audit list (`planner_authority_specs.md` §16.2), and the review-gate sees them.
**`max_gap` and `half_width` are NOT mere fault caps:** a home group's `max_gap` sets how close two players'
homes lie, and so how often they cross (§3.4), and `half_width` decides the principal. Every authored or
single-point value of either is recorded on the same audit list with its provenance.

### 5.4 Checker kinds

New module `checker/piece_checker_parts.py`. Pairs are selected by `pair_class == "distinct"` (the mirror of
`_shared_body_pair_selector`):
- `part_fusion`: a sustained fused span between a distinct-body pair;
- `part_collision`: the collision definition above.

Two plan-versus-surface kinds read `lead_by_bar()` against the notes. A planned mark or turn must be REALISED, not
only labelled (the #0113 loop closed on the surface):
- `unmarked_handoff`: a planned hand-off whose planned mark is not found on the surface by the NPC §5 mark tests;
- `part_never_leads`: an eligible part with no tenure on the surface by the onset proxy.

*(Built at T1d.2g, 2026-10-03: `checker/piece_checker_handoffs.py`, reading the plan's `presence_rests` (the planned
`entry` marks; a hand-off planned seamless owes none, his ruling (B)) and `rotation_owners` (a rotation-law plan, whose
every-part turn is hard). Calibration (the census, onset proxy): every part holds a tenure in 5 of 8 Bach trio-sonata
movements and 8 of 27 organ-trio movements -- the organ pedal often never leads by the proxy, so both stay warnings;
on our trio seeds 1-6 every part is tenured, on organ seeds 1 and 2 the pedal is not. §10.6 item 102.)*

Tiers and fixtures:
- All four are WARNINGS at first (the W4 `beat_octaves` precedent, `metric_parallels.md`). `unmarked_handoff` and
  `part_never_leads` stay warnings for good: the proxy is blind to long-note subjects (NPC §5).
- **Calibration on Bach, before any tier is set** (`checker_bach_calibration.md` method), with its own input: a
  Bach movement has no plan and the corpus path (`analysis/proof/corpus_check.py`) assigns voices BY REGISTER with
  no scoring, so `pair_class` is undefined there. The calibration therefore builds a formation from the census
  part map (`data/selection/part_map.yaml`: voices by PART, bodies by the class's topology), reads compasses from
  the corpus (a corpus compass path, not the scoring), and stands the onset proxy (NPC §5) in for `lead_by_bar()`.
  `corpus_check.py`'s register assignment is a site (§9.5).
- Promoting `part_fusion` or `part_collision` to an error is decided by Bob's read of the trio (T3): if he names
  fusion or collision where the warning fired, it is promoted (§10.6 item 11).
- Must-reject fixtures: two lines in lockstep 3rds for 4 bars; two lines parked on one repeated note; a planned
  `echo` with no restatement. Must-pass fixtures: a crossing in contrary motion; BWV 1039/2 bars 6-15, 1-based
  from the census bar clock (which starts at whole-note 0.75: the movement's anacrusis), the reference render he
  heard as "2 flutes, clearly"; its one two-slice unison (both trebles on D5 at whole-note 10.4375 and 10.5) lands
  on a V-I arrival and is passed by the cadence-arrival exemption.
- `voice_crossing` and `voice_unison` (#0325) stay shared-body only, as now.

*(Built at K9d: `part_fusion` and `part_collision`, WARNINGS (`common/constants_piece.py`, D012), in
`checker/piece_checker_parts.py` (the wrapper `check_piece` calls with its raw notes, metre, `pairs` and spans) over the
ruler core `checker/part_slices.py`, `checker/part_fusion_ruler.py`, `checker/part_collision_attacks.py` and
`checker/part_collision_ruler.py`, which takes the bar lines and a beat per bar and returns structured hits. The
definition thresholds moved out of the census's `formations.yaml` into `data/formations/_pair_relations.yaml`
(`common/pair_relations_load.py`), values unchanged, which the census reads too.*
- ***The time base*** *is the census's slice table (NPC S2): slices cut at the attacks of EVERY voice plus the bar
  lines; a note sounds from its onset to min(onset + length, its voice's next attack); a voice's pitch in a slice is
  the highest still-sounding note of its latest attack at the slice start; coverage, both-sounding time, the doubled
  share and a held unison's length are sums of slice weights. It is not the pair walk of `for_simultaneous_pairs`,
  which cuts at the pair's own attacks: a third voice's attack cuts a slice here, as in the census.*
- ***The top-line reading.*** *The kinds read the notes, chords intact, each voice by its TOP (the census's reading),
  never `by_voice`'s head (`theory.voice_line` keeps a chord's LOWEST member). On a distinct-body duetto carrying
  Device D the double therefore counts as that part's line for these two kinds (`episode/pseudo_third.py`).*
- ***Pairing.*** *Fusion's synchrony and semblant motion pair onsets the census's way, verbatim: each onset of the
  lower-index part matched to the EARLIEST onset of the other within `coincidence_tolerance`, inclusive, many-to-one,
  union |A| + |B| - common; a move is the top attacked minus the top at the part's OWN previous attack. Collision pairs
  the two parts' onsets ONE-TO-ONE into JOINT attacks (both attack; never D013's common offset): exact coincidences
  first, then the nearest remaining partner within the tolerance, ties to the earlier. The census's pairing, reused
  there, turns a 32nd hand-off into a false unison (BWV 1039/2 bars 17, 42, 107).*
- ***Collision*** *is a run of `collision_run_onsets` (2, a definition number in the pair relations file) consecutive
  unison joint attacks (any other joint attack, a slice in which either part is silent between two of its attacks,
  or an exempt attack ends it, and an exempt attack does not count), or a held unison (consecutive slices both
  sounding one pitch; a re-attack does not break it, a silent slice does) whose NON-exempt time exceeds
  `collision_max_beats` beats of the bars it lies in. One hit per maximal collision stretch per pair. The host
  sentence's "a single passing slice" (S5.3) is read the same way: a unison attack with no unison attack beside it,
  held no longer than `collision_max_beats`; T1's hosts implement the same test.*
- ***The cadence-arrival exemption*** *is per attack. Rule 1: inside a span named as a cadence
  (`PIECE_CADENCE_SPAN_PREFIX`; the pair in its `exempt_pairs` when it names any; a `crossing_exempt` span exempts
  nothing, the vetoes holding inside a crossing). Rule 2: on a bar line, where the voice sounding the LOWEST note
  (every chord member of every voice, a pair member included, so a duo's bass counts) attacks, and its lowest pitch
  lies +5 mod 12 above the lowest pitch of that voice's own previous ATTACK (attacks, never gate ends: BWV 1039/2's
  bass A2 gates off at 10.4974, before the bar line at 10.5). Rule 2 is a key-free SUPERSET of "the bass moves 5 -> 1
  of the local key": I -> IV and every link of a descending-fifths sequence pass, and so does a unison pair that is
  itself the lowest line while the bass rests; a bass reaching 1 by step does not. Its over-exemption is read from
  the calibration's list before any tier (`data/mined/nvoice/part_kinds_calibration/calibration.yaml`,
  `rule2_exempted`). A held unison's exempt time is every slice inside a cadence span plus the time from a rule-2
  arrival (a joint attack) until either part's next attack.*
- ***The bounds*** *are the FORMATION's (`fusion_max_bars`: a run of fused bars LONGER than it is one `part_fusion`
  hit, at its first bar; `collision_max_beats`), carried only by `formation_scope`; `PAIR_DEFAULT` has no distinct
  pair, and the episode gates' `episode_scope` never reaches `check_piece`, whose part kinds refuse a distinct pair
  with no bounds (`bodies_scope` was deleted at K10, item 126). `formation_scope` asserts the census's
  `sustained_fusion_bars` = `fusion_max_bars` + 1. The beat is `theory.metre.beat_length`; the census's `beat_of` reads
  6/4-type metres as compound and was NOT rewired (NPC S0 unchanged): the disagreement is the operator's ruling in
  the style of #0476, and the calibration records BWV 1014/1, 1030/2 and 1066/4 under both beats.*
- ***Calibrated on Bach*** *on the census clock (the ruler core, not `check_piece`: 34 part-map movements change
  metre); the counts and the deviation are `checker_bach_calibration.md`'s K9d head note. The checker's fused bars
  agree with the census's classification bar for bar on every legacy pair and on 1312 of the 1351 Bach pairs; the
  107 Bach bars that differ are all INPUT differences (the census's 1e-6 slack against six-decimal onsets, on
  triplet-grid sources), so the census's classifier was not rewired onto the ruler.)*

### 5.5 The identity cues

What keeps a part identifiable when timbre cannot (PT §1.1 amended):
- **Material:** role -> producer (§4.4). At a crossing the two parts are never the same producer.
- **Rhythm:** the fusion veto caps any lockstep run. At a hand-off the two parts hold different roles, so their
  onsets differ (Bach: at 69% of the trio trebles' crossings, at least half the nearby onsets are not common).
- **Motion:** where a path first plans distinct-body lines against each other (T1's woven trio, M4's imitative
  pair), contrary motion into a crossing is a co-equal unit cost, never a tuned weight. Bach: of the trio
  crossings whose approach is determinable, about half are entered contrary (.505). It is not priced at M1: the
  spun keyboard path is one body, where a crossing is a fault.
- **Home:** crossings happen only where homes lie close (a home group, or homes within a tenth).
- **Layer:** the principal never shares the runner's window (§4.5).
- **Articulation:** named by the ruling; partly readable in the notes' durations (detached against legato), so Bob
  can read it; NOT planned by this design (§12 item 6).
- **Pan** (render only): distinct bodies get distinct positions, identical instruments included (§8.1).

---

## 6. The keyboard formation

### 6.1 Its constraints, as data

| Constraint | Today (code) | Data | Read by |
|---|---|---|---|
| two hands | `keyboard_scoring` puts `layout.bass` on the left hand, all else on the right (`driver_scoring.py:82-87`) | each consort row's actuator(s) (from K1); each part's `band` | `scoring_from_formation`; the union compass for `band: body` (`Scoring.voice_compass`); the own band for `band: own` (#0400) |
| one player | `hand_instrument(... body=instrument)` (`driver_capability.py`) | `BodySpec` | `pair_class` |
| order | "index 0 = highest" (`common/voice_layout.py:56-61`) | `BodySpec.order` | every order row, side contract and crossing check (§5.1-§5.2) |
| span | `R8_HAND_SPAN = 12` (`constants_texture.py:121`) | `BodySpec.hand_span` (R8, ruled) | `body_reach` in `playability/playability_body_reach.py`, which keeps the reach machinery of `playability_inner_seat` and drops its "inner seat" framing (S2 fates) [S46] -- as built at K8 `body_reach(*, instrument, hand_span)`, the caller stating the span (the kept census tools pass `R8_HAND_SPAN`); reading it off the formation's body, `BodySpec.hand_span`, is KB3's (§10.6 item 80); and `hand_of(window, seats, body)`, which assigns a hand-free part to a hand per chord window and refuses an unplayable vertical |
| staves | grand staff, <= 2 natives per staff (`output/staff_home_planned.py`, R18) | `BodySpec.staves: grand`, `staff_of` | `output/staff_layout.config_for` (`output/staff_layout.py:27-35`) reads bodies from the formation; staff homes read `staff_of` [S90] |
| clearance 8 | `FIGURATION_SUPPORT_CLEARANCE` (`constants_figuration.py:302`) | unchanged constant, read only for `order_pairs()` | the order rows; the frame's HOME clearance per pair is `min(8, Bach's tightest home gap of the pair)` (KB3.5, §3.1 Feasibility) |
| root pin on the left hand | `root_pin.py:84` reads `layout.bass` | `function: foundation` | `formation.foundation()` (built at K6: `root_pin._foundation`) |

The instrument's general hand span (`span: 10` per hand in the instrument file) stays the instrument's. `hand_span`
on a body is the formation's RULED span for three or more parts, read only where declared. *(2026-10-09: the operator
ruled the harpsichord's general hand span 12 -- G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S5.2 -- so
`harpsichord.yaml` now states 12 per hand and agrees with the ruled `hand_span`; the organ and the clavichord keep 10.)*

Every part leads on a keyboard too (PT §1.2 binds every formation): at keyboard N=3 and N=4 the guarantee is hard;
at the pre-core N=2 genres it is reported (§4.2). The keyboard's hand-offs use `entry`, `yield` and `echo`; one
body keeps order, and no palette carries `cross` (§4.3).

**The render's keyboard test stays on the INSTRUMENT.** `is_keyboard` (`mix/consort_stereo.py:57-59`, "two or more
actuators") keeps reading the body's instrument: a body whose instrument declares two or more actuators and which
carries two or more parts. Keying it on "a body with two or more parts" alone would turn `violin_duo` and `harp`
(`one_player_2`) into keyboards: `_spread_one_body` would pan them ±0.35 instead of centring them, and the
left-hand seat rule would refuse `harp`'s authored `level_db: -3.0` (`consort_keyboard_seat.py:23-41`).

### 6.2 `prelude_voices.md` becomes the keyboard-prelude formation: the concrete changes

**Written now (Revision 12, 2026-09-28):** `prelude_voices.md` §0 carries the Revision 12 entry, §0.1 maps every
superseded passage to the stage that makes it true, and each superseded section carries a one-line marker. The
passages themselves are rewritten by the stage that makes them true ("doc drift is a defect"):

1. **§0 and title.** Done (Revision 12). S2-S5 of §10 are superseded by this core's stages (KB3 keyboard N=3, KB4
   keyboard N=4). S1's record stays as it is.
2. **§2.** "The texture is a plan object over SEATS" becomes "over the PARTS of the keyboard body". R/C/H/T roles
   and classes are kept. "Principal: the register bass unless it runs, otherwise the top" becomes "`principal_of`
   (`nvoice_parts.md` §4.5): the foundation part unless it runs, otherwise the other end of the body order". Same
   parts at N=2.
3. **§4.1.** `prelude3` / `prelude4` are no longer genre files or rank slices: the prelude genre declares
   `voice_counts` (§2.5), and its N=3 / N=4 pieces bind consorts `harpsichord3_free` / `harpsichord4_free` on
   formations `keyboard_3` / `keyboard_4`. `register_slice: preludes_3v` names a PART-row artefact.
4. **§4.2 table rows.**
   - "rank-keyed runner binding; RootPin keyed on the register bass" -> part-keyed; RootPin on `foundation`.
   - "`draw_frame` (rank rows)" -> `draw_part_homes` over the formation's home sources.
   - "home(rank, runner state)" and "+ inner companion by phi(runner state)" -> DELETED (§3.2).
   - "inner seat Instrument: keyboard union seat (R14)" -> `keyboard_3`'s hand-free middle part and `hand_of`.
   - "admissible rows ... companion_runner at R7(b)'s all-sounding floors" -> order rows from `order_pairs()`; the
     floors re-derived per within-body adjacent part pair (§6.3).
   - "staff home: planned rank home" -> `BodySpec.staff_of`.
5. **§4.3 plan objects.**
   - TexturePreset: `inner_seat` DELETED (the formation carries it). It gains `formation:`, `seat_targets`,
     `principal_lift`, `turns.every_part`, `handoffs.marks`, `co_run_causes`, the mark palette, the producer
     table and the owner selectors.
   - OwnerSchedule: "the runner seat rank, spelled soprano/bass until S5 adds inner ranks" -> "the owner part";
     `mark`, `co_owner`, `lead_by_bar()`.
   - RegisterFrame: `inner: Mapping[int, InnerRank]` and `InnerRank(phi, ...)` DELETED.
   - FigurationSpec: "`lead_role` is rank-keyed" -> `lead_part`, the span's owner part.
6. **§4.4.** `period_pair` and `even_split` restated over the rotation list. The N=3 clock becomes the `rotation`
   law over `[upper, middle, lower]`, its turn lengths from tenure (§4.2). fig13's `trading_rates_outer` stays
   keyboard evidence (it presumed the middle never runs, which the parts ruling reverses). The `_migrate` bullet:
   migration is **forbidden under `fixed_leaping_bass`** (ruled item 4). "Principal and secondaries" per item 2.
7. **§4.5.** R6's inner-runner homes -> each part's own home. R7(b)'s floors -> per within-body pair. A1 and the
   `principal_runner` rows carry the body test.
8. **§4.10.** `keyboard_scoring` -> `scoring_from_formation` plus the keyboard formations: the table of §6.1 here.
   Names come from `PartSpec.label`, not the rank-count table in `vocab.voice_full`.
9. **§6 (four voices).** Rewritten as the keyboard_4 formation. The six binary top/bass spots are closed by the
   core, each named: owner schedule (K2), runner binding (K3), figure opening (K3, `partner_side` and
   foundation), `SecondVoiceRequest.fig_is_upper` (K3), runner home and principal home (K4, K7).
10. **§7 (distinction from rejected routes).** Restated WITHOUT phi: its item 3 ("Register. Docked by runner state
    inside phi") becomes "each part's own home and the body's order rows"; its item 7 (the middle does not rest)
    meets the `entry` rest of §4.7. The whole restatement is §6.4 here.
11. **§9.** R8's home moves to `BodySpec.hand_span`. R14 and R18 restated as formation data. R5 (the middle-voice
    reach) marked answered by the home model. R1.4 recorded superseded. The S2 fates (item 8) marked EXECUTED in
    K8.
12. **§11-§13.** Risks, blast radius and the doc-drift list re-pointed at this document.
13. **Vocabulary.** "rank" stays only where it means ORDER INSIDE THE KEYBOARD BODY (legitimate, L004). "Seat" in
    the sense of a register rank becomes "part".

### 6.3 What the keyboard formation still needs measured

R7(b)'s floors were read off the 3-rank frame (`prelude_voices.md` §9). They are re-derived per within-body
adjacent part pair at KB3 by the S0 rank tools (`tools/research/mine_register_frame_ranks.py`, `census_nvoice_seats.py`):
over fig13 at N=3 (the population the Q4 `floor_exception` rules; fig3 is the 14-piece sensitivity population),
and at KB4 over trusted4's strict 79 at N=4, once the tools are extended to N=4 (§2.4 ex. 3). The census's `keyboard_baseline` class cannot supply them: it stores no per-pair or per-part block
(a `bind_all` class keeps no by-name data) and pools three- and four-line pieces. **Inferred** that the numbers
survive: keyboard parts are identified by order (0.5% inversion, census), so part pairs and rank pairs coincide.

### 6.4 Distinction from the rejected routes (the excision record's first act)

`planner_authority_rejected.md` §4 makes it every campaign's FIRST act to read the TV-2/T1b excision record
(`register_authority.md` §6.8(iii); `nvoice_readiness.md` R1.1/R1.3; c45aacb3 `three_voice_texture.md`) and state
what distinguishes its inner-part material from the stacked fill the ear refused. The refused middle attacked on
the union of both outer grids, always sounded, was solved against a frozen outer pair planned as a duet, and
priced strong-beat dissonance instead of vetoing it. A part of this core -- keyboard_3/4's middle, a home-group
secondary, a trio treble -- differs on each axis:

| Axis | The refused TV-2/T1b middle | A part of the parts core |
|---|---|---|
| Role | a permanent filler, never the lead | a PART with its own turns as runner (every part leads, §4.2); between turns a C, H or T role with its own producer (§4.4) |
| Onsets | the union of both outer grids | its producer's strike rule, planned before any note (the texture plan; §4.4) |
| Register | a band between the outers | its own home (§3.1); inside one body, the body's order rows; between players, a shared home only by declaration |
| Presence | always sounding | span T under `solo`; planned `PresenceRest`s at hand-offs and breaths (§4.7), never thinning (#0107) |
| Solve | seats and notes against a frozen duet | SEATS solved jointly (the principal and secondaries in one DP state at the keyboard, the harvested S2.12 joint node, KB3; the weave's station search off the keyboard); NOTES layered against the frozen runner, as TV-2's were, which `planner_authority_rejected.md` §4 permits ("layering itself is not banned"): the distinction rests on the other rows |
| Dissonance | priced | vetoed at the seat, as the prelude path does today |
| Material | reactive connective tissue | the Form's own producers: the prelude's families, the imitative complex's lines (R10), the weave's dwell |
| Direction | none ("no direction", PT §3) | NOT yet distinguished: no plan object gives a part an arc (§12 item 1) |

Gate R1b's ruled material (a subject-bearing imitative line) covers the sinfonia. For a keyboard prelude's middle
part, its material is the prelude's own families plus its own runner turns, not re-measured (§12 item 12): KB3's
Bob read is the check ("does every part take a real turn?").

---

## 7. One path for N=2, N=3, N=4 and a consort

The same functions, different data. No function branches on N, except the justified list below.

| function (file) | keyboard_2 | keyboard_3 | keyboard_4 | trio_sonata | consort_4 |
|---|---|---|---|---|---|
| `load_formation` (`common/formation_load.py`) | 2 parts, 1 body | 3 parts, 1 body, span 12 | 4 parts, 1 body, span 12, staff_of | 3 parts, 3 bodies | 4 parts, 4 bodies |
| `scoring_from_formation` (`driver_scoring.py`) | hands `band: body` | + hand-free middle | + two hand-free inner | each part its own instrument, `band: own` | same |
| home source (§3.1) | `artefact_row` `upper`, `lower` | + middle `artefact_row` (`preludes_3v`) | + inner `artefact_row` (`keyboard_4v`) | `bound`, one home group (the woven window reads the centre) | `bound`, one home group of four |
| tenure law (lead-policy data, §4.1) | `period_pair` / `even_split` | `rotation` | `rotation` | `rotation` | `rotation` |
| `lead_events` (`planner/lead_events.py`) | not needed by the N=2 laws | device events | device events | weave stations | the carrying Form's events |
| `every_part_turn`, marks | `report` (pre-core genres) | hard | hard | hard | hard |
| `principal_of` (`Formation`) | the other hand | foundation, or the top | foundation, or the top | the bass, or the first treble in part order whose window is disjoint | the foundation, or the first disjoint line in part order |
| `order_pairs` | (upper, lower) | 2 pairs | 3 pairs | none | none |
| fusion / collision vetoes (§5.3) | none (no home group, no co-run until A3b) | co-run pairs only | co-run pairs only | the treble pair, in the weave search | 3 adjacent pairs, in the carrying Form's host |
| `body_reach` / `hand_of` | inert (no `hand_span`) | live | live | inert | inert |
| checker crossing / parts kinds | crossing on 1 pair | crossing on 2 | crossing on 3 | fusion + collision on distinct pairs | same |
| `derive_pans` (`mix/consort_stereo.py`) | 1 body: spread | spread | spread | 3 bodies: rule S3 | 4 bodies: -0.6, +0.6, -0.2, +0.2 (§8.1) |
| `formation_line` (§8.3; from K1) | `formation: tracks 0-1 harpsichord (one player: right hand, left hand)` | `formation: tracks 0-2 harpsichord (one player: right hand, either hand, left hand)` | `formation: tracks 0-3 harpsichord (one player: right hand, either hand, either hand, left hand)` | `formation: track 0 flute (player 1) · track 1 flute (player 2) · track 2 cello (player 3)` | `formation: track 0 soprano recorder (player 1) · track 1 alto recorder (player 2) · track 2 tenor recorder (player 3) · track 3 bass recorder (player 4)` |

**Branches keyed on something other than formation data, each justified or converted:**
1. **The Form** (spun / imitative / woven / periodic). It picks the material and the events. It is genre data
   (`form:`); no code names a genre. Stays.
2. **The tenure law name.** A data string selecting one of a closed set. A new KIND of law is code; a new
   formation is not. The N=2 laws keep their own arithmetic so the approved set stays byte-identical.
3. **`is_woven`** tests `brief.voice_count == WOVEN_VOICE_COUNT` (`composition_model/woven.py:22-30`, the test at
   `:29`): a branch on N. Converted at K10 to the subject complex's own line count (the DCP library's frame is
   data). Its sibling, `subject_source_dcp_select.py:202` (`brief.voice_count >= _WEAVE_VOICE_FLOOR`), converts
   with it. (Built at K10: `pair.line_count == WEAVE_LINE_COUNT`; the sibling reads the frame manifest's own
   `voice_count`; §10.6 item 124.)
4. **`plan_entries` asserts `voice_count in (2, 3)`** (`planner/entry_planner_sequence.py:115-117`) [A13].
   Converted at K10 to "the complex has a line for every rotating part". N=4 imitative (2026-10-02 night, lane D2,
   the woven `fugue4`): a three-line complex over four parts, the one part a statement leaves without a line the
   FREE part (`weave_complex.FREE`), supported by `weave.weave_free`. No 4-line library: four octave-invertible
   lines can sound only two pitch classes on a strong beat (every pair a third, sixth or octave), so a fourth line
   could only double; the free part completes the chord instead. The library frame is `min(N, WEAVE_LINE_COUNT)`.
   (Built: two or more parts in `imitative_parts.lead_cycle`, and `pair.line_count` at least its length; item 124.)
5. **The woven sinfonia's 3-part assert** (`weave/weaver_episode.py:67-70`) [A21]: the woven Form is a 3-part Form
   by design. Kept; its message names the formation's part count.
6. **The canon's degenerate frame:** canons are closed (operator, 2026-09-14). Untouched.
7. **The two-line cadence template** [S52, A12]: a template is a two-line formula (data). The assert stays; the
   mapping of its two lines to parts is formation-driven [S51].
8. **`side` in the families:** `above` / `below` / `free`, keyed on `pair_class` and the home windows, both
   formation data. At a keyboard it is never `free`, so the ear-tuned paths are not touched.
9. **The episode progression's two-voice harmony** (`planner/progression_planner.py:240`, extended by master
   `46703295d`: at `voice_count == 2`, `plan_episode_progression` withholds the diminished degrees and, in minor,
   the natural VII). A harmonic decision that depends on how many lines SOUND: T1 re-keys it on the episode's
   planned sounding-part count, which equals `voice_count` on every pre-core imitative genre (their episodes
   plan no rest), so the restatement is identical.
10. **The DCP objective's two-line case** (`counterpoint/objective_realised.py:62`, `len(voices) != 2`): the DCP
    library's subjects and exchanges are composed two-line counterpoint and FROZEN (R10, A31). Stays.
11. **The certified carrier's two-line test** (`episode/episode_planner_schedule.py` `carrier_texture`,
    `len(assignments) == 2`) and **the distinct-body centre pull's two-part gate**
    (`episode/episode_planner_register.py`): a certified two-line formula and a device of two players. Stay (found
    at K10, §10.6 item 125); T1 re-keys the first on the episode's planned sounding-part count with branch 9.

### 7.1 The trio sonata: carrier, consort, Bach data

- **Formation:** `trio_sonata` (§2.4 ex. 4). **Consort:** `flute_pair_cello` (two `flute_concert`, one `cello`).
- **Carrier: the imitative Form on the woven path**, the three-part imitative genre on master (the sinfonia,
  `data/genres/sinfonia.yaml`, `form: imitative`, `voice_count: 3`). Half of Bach's trio-sonata movements -- the
  four fast ones, 619 of 793 bars (78%) -- are fugal (**inferred** from the movement list: 1039 and 1079); the four
  slow movements are imitative trio textures the imitative Form may not carry (§12 item 4). It is composed as a new
  genre data file `trio_sonata.yaml` (form: imitative, fixed count 3, consort `flute_pair_cello`), so the sinfonia
  genre and its published pieces stay on `wind_trio` (decided under the operator's delegation, §10.6 item 9). The
  reason is the lead policy: the trio needs the `rotation` law and a hard guarantee, which are genre data, while
  the sinfonia's policy is `report` on its own formation (§4.2); a sinfonia with a per-formation `lead:` block
  could carry it instead, which the voice-count ruling's owed invention + sinfonia merge (§12 item 17) will weigh.
- **What the core adds to that path:** the `rotation` law over the weave's stations (T1); homes from the
  formation, the trebles in one home group, read by the weave window (§3.4); a mark on every hand-off from
  {entry, yield, echo} (§4.3); the fusion and collision vetoes in the weave's seat search (§5.3); `stretto` as a
  co-run cause.
- **The named ear risk.** Bob refused the woven sinfonia on `flute_harpsichord` for material and tonal plan, not
  bodies: *"nobody listens: all three voices run semiquavers together"*, a middle line that copies the top's
  rhythm, and the tonal treadmill as "the binding fault" (`consort_hand_binding.md:149-160`). That is PT §1.4's
  noodling fault. The core helps only in part:
  - one lead per station except a listed co-run cause, and C/H/T producers for the others;
  - the fusion veto, which bites on a copied rhythm within an octave and in the same direction.
  It does not touch the tonal plan. So T3 has a HARD STOP on that refusal (§10.2). The answer then is a fix at
  source -- an owner and a design for the woven MATERIAL (§12 item 4) -- never a different carrier held in
  reserve. If the operator's taste then wants a figural trio as well, it is composed as a NEW candidate beside
  a new woven one, each judged alone, never as a fallback or an A/B.
- **Bach data** (census trio_sonata, Bach only, 8 movements, below the floor, so every value is an authored bound):
  trebles inverted 31.9%, within an octave 90.8%, fused 4.5% (longest 3 bars), 4.4 crossings per 10 bars, at 69%
  of crossings at least half the nearby onsets not common, about half of the determinable crossings entered
  contrary (.505); treble~bass inverted 0.0%; lead changes 4.0 per 10 bars; every part holds a 2+ bar turn in 5 of
  8 movements; bars with no single onset-density lead 12.6%; homes treble_1 72/74/76, treble_2 69/72/74, bass
  47/50/50 (p10/p50/p90); tenure 2/3/6. His ear on BWV 1039/2: *"2 flutes, clearly"*.

---

## 8. Render, checker and Bob

### 8.1 The render

- **Bodies from the formation, never the name.** `consort_bodies` groups by `consort.voices[seat].instrument`
  (`mix/consort_stereo.py:44`). It groups by `PartSpec.body`. Two flutes are two bodies and two pans. `violin_duo`
  stays one body, centred (the keyboard test stays on the instrument, §6.1). *(Built at K9b:
  `consort_bodies(consort, formation)` / `derive_pans(consort, formation)` read the bodies in formation order,
  each body's parts in `BodySpec.order`, placeholders skipped; every shipped consort's bodies and pans are
  unchanged.)*
- **Adjacency.** The "a body's voices must be adjacent in register" assert (`:48-53`) becomes the formation
  loader's contiguity check (§2.2). Contiguity is in PART order, so two crossing flutes never trip it. *(Built at
  K9b: the stereo rule's assert deleted; `common.formation_rules` holds it.)*
- **Positions, by body count, in FORMATION order** (never from drawn homes, so the render never depends on a
  per-piece plan draw):
  - 1 body: the keyboard spread by `BodySpec.order` (today by register seat, `:81-88`): the same values; a
    non-keyboard single body (`one_player_2`, `solo_1`) centred, as today.
  - 2 bodies: the first left, the second right (today's S2, `_BODY_POSITIONS`, `:31-34`).
  - 3 bodies: the two non-foundation bodies left and right in formation order, the foundation's body centre.
    Identical for every shipped three-body consort, whose last voice is the foundation (today's S3). *(Built at
    K9b as the third body in formation order centre: the loader makes the foundation the last part, so its body
    is always the third.)*
  - **4 or more bodies:** alternate sides in formation order, outside in: -0.6, +0.6, -0.2, +0.2, so in the
    recorder quartet every adjacent (crossing) pair sits on opposite sides. Pan is a render measurement Bob cannot
    take, so it is decided under the operator's delegation (§10.6 item 5) and delivered at R4 for his asynchronous
    veto. `derive_pans`' refusal ("Ask the operator", `:70-75`) is replaced at R4. *(Built at R4,
    2026-10-02 night: exactly four bodies take the four positions; five or more stay refused, since the ruling
    names four.)*
- **Placeholder parts** (`violin_isolation`'s cello) are skipped by the render, as `consort_bodies` skips them today
  (`:41-43`).
- **The keyboard's left-hand seat** (`mix/consort_keyboard_seat.py:21-33`) is "the body's last seat". It becomes
  the last part of `BodySpec.order`: the same voice at every keyboard. *(Built at K9b: the last SOUNDING part of
  the body's order, as `consort_bodies` hands it.)*
- **The mix's lead/duck timeline keeps each Form's source** (`mix/resolve.py:118-122`): the spun Forms read
  `lead_by_bar()` (their owner IS the old `fig_voice`, so the render is unchanged) [S80], not a rank layout
  (`mix/mix_resolve_carrier.py:36-45`); the imitative and woven Forms keep `lead_timeline`
  (`mix/mix_resolve_timeline.py:34-64`, phrase-granular), whose entries K10 and W do not change; the periodic
  dances keep `carrier_timeline` (they publish figurations and no entries, `composition_model/periodic.py:298-314`,
  and plan no owner schedule). With no entries and an owner schedule, the default is the first owner turn's part,
  not "voice 0" (`mix/mix_resolve_timeline.py:49-52`) [A26].
- **The humaniser's melody** is voice 0 today (`humanisation/analysis_melodic_voice.py:68`, `is_melody = n.voice
  == 0`) [S81]. It becomes a selector in data, `melody: first_in_order`: the same voice, so `.human.mid` is
  unchanged. Making it follow the lead would move `.human.mid` on approved pieces with no ruling. It is not built
  here; the humaniser's work is on his todo list. *(Built at K9b: `melody: first_in_order` is a required key of
  each STYLE file (`data/humanisation/styles/baroque.yaml`, `cantabile.yaml`), refused if missing, if not an owner
  selector, or if stated in an instrument file; the caller resolves it on the piece's formation
  (`Formation.select`) -- the sidecar replay, the chromatic panels, and `tools/humanise_midi.py` on the default
  binding's formation -- and passes the part index to `humanise`.)*
- **Engraving.** `staff_layout.config_for` (`output/staff_layout.py:27-35`) and `body_runs` (`:37-59`) read the
  formation's bodies. Two flutes engrave on two staves with their own labels [S89]. **The engraved instrument
  line and the brace-group name read the INSTRUMENT, never the body id**, from K1: today `instrument_label()`
  (`output/score_types.py:119-128`) title-cases the single body's id, which is the instrument stem ("Harpsichord",
  "Organ", "Cello"; engraved at `output/ly_score_frame.py:90` and `output/mx_front_matter.py:57`), and the brace
  group is named by the body (`output/musicxml_parts.py:23-32`). K1 makes the body a formation id ("keyboard",
  "player_1"), so the same commit re-points both to the body's instrument STEM (`Instrument.stem`, §10.6 item 19), the
  instrument line title-cased and the group-name raw, each as today: bytes
  identical. Moving them to the K1 `label:` ("Flute" for `flute_concert`) is a declared change, not taken here.
  `score_source._register_stable_inner` (relabels inner voices by pitch; latent at 4 voices) [A27] is deleted: a
  part keeps its staff by `staff_of`.

### 8.2 The checker

- Every pair-scoped kind takes `pair_class` from the formation. `voice_crossing` and `voice_unison` on shared pairs
  (order from `BodySpec.order`). The four new kinds of §5.4 on distinct pairs and on the schedule.
- Fault text names parts by `PartSpec.label` [S82-S84]. At the keyboard the labels reproduce today's words, so
  `.trace` and fault text stay byte-identical; the device trace's legend line ("led = which voice carries the
  running figure (soprano = high, bass = low; a swap hands it over)") is generated from the labels and so keeps
  its bytes at keyboard_2.
- **The scoring-free callers keep an explicit pair mode.** `check_piece` is called with no `voice_bodies` by the
  DCP pair certification (`counterpoint/certify.py:131,181,281`), the episode seat gate
  (`counterpoint/certify_slice.py:59,100`), the exchange lift (`counterpoint/episode_exchange.py:212`), the corpus
  path (`analysis/proof/corpus_check.py:218`), and five in-compose gates: the entry planner
  (`planner/entry_planner_build.py:196,308`), the weave gate (`weave/weave_gate.py:29`, whose docstring relies on
  the default range for voices without a compass entry) and the subject statement gate
  (`subject_generator/subject_dcp_statement_gate.py:128,150`). Their verdicts decide which episodes and exchanges seat, so
  changing their scope would move I, R, X and the imitative published pieces. They take a named default,
  `pair_default` (one body, every pair checked, the range (29, 89); since K12a (item 159): the default binding's body compass, read from data; since K12c (item 159 restated): no range at all, each caller bounding its own voices), stated once and read only by them:
  semantically what `voice_bodies=None` and `PIECE_DEFAULT_RANGE` give them today (§9.5). Every COMPOSED piece
  reads its formation from K1; the fallback retires for them only. *(Built at K9a as a MODULE CONSTANT, not data:
  `checker/pair_scope.PAIR_DEFAULT`, beside the final gate's `formation_scope`, passed to `check_piece` as its
  REQUIRED keyword `pairs`; `PIECE_DEFAULT_RANGE` deleted into it; §10.6 items 85, 93.)*

### 8.3 The generator of Bob's FORMATION line

- `formation_line(binding: FormationBinding) -> str` in `annotation/formation_line.py` (new, M008-small). The
  input is the piece's FORMATION BINDING: its consort's, or the default binding of a genre with none (§2.1).
- **The string, exactly:** the prefix `formation: `, then one group per body in formation order, joined by
  ` · ` (space, U+00B7 middle dot, space; built from its code point in code, never the literal glyph: CLAUDE.md,
  L026).
  - **A formation with ONE body** prints one group: `tracks i-j <instrument label> (one player: <actuator
    labels in body order>)`, or for a single part `track i <instrument label>`.
  - **A formation with two or more bodies** numbers every body, k = its 1-based ordinal in formation order: a
    single-part body prints `track i <label> (player k)`; a multi-part body prints `tracks i-j <label> (player k:
    <actuator labels in body order>)`.
  - **The actuator label of a part:** its actuator's name with the underscore spaced (`right hand`); a part
    binding an actuator LIST (hand-free, KB3 on) prints `either hand`; a repeated seating actuator prints each
    part in body order (`keyboard_3_rh`: `right hand, right hand, left hand`); a body whose parts bind no actuator
    (`one_player_2`) prints the part count in words instead: `(one player: two parts)` in a one-body formation,
    `(player k: two parts)` otherwise.
  - **A placeholder part** (`violin_isolation`'s cello) is printed like any part, marked `(placeholder)` after its
    group, so Bob knows the track may be silent.
  - **A single-part body on an instrument with two or more actuators** adds its actuator's label after the
    instrument's: `track 2 organ pedal (player 3)`, so a pedal lead is read as a pedal lead.
  - **The instrument label** is a REQUIRED `label:` in every `data/instruments/*.yaml` ("flute" for
    `flute_concert`, "bass recorder" for `recorder_bass`), added at K1 with its one reader, the FORMATION line tool
    (the instrument schema refuses a key nothing reads, #0380, so it cannot land dark at K0); the loader refuses a file without one (a
    silent fallback to the stem is forbidden, L021).
- **Literal lines** (the §7 table gives the keyboard, trio and consort ones): obbligato `formation: track 0 flute
  (player 1) · tracks 1-2 harpsichord (player 2: right hand, left hand)`; organ trio `formation: track 0 organ
  manual 1 (player 1) · track 1 organ manual 2 (player 2) · track 2 organ pedal (player 3)`; `violin_duo`
  `formation: tracks 0-1 violin (one player: two parts)`; a cello prelude `formation: track 0 cello`. These match
  `bob.md`'s examples character for character.
- **When it exists:** a TOOL, `tools/print_formation_line.py <piece.brief>`, lands at **K1**, with the keyboard rows'
  actuator keys (before K1 a keyboard consort's rows name no actuator, so the tool could not print bob.md's
  keyboard line). It resolves the brief's consort, or the default binding, and prints the line; its test reads the
  literal lines of this section from a DATA fixture (never by scraping this document) and runs the tool on every
  shipped consort. The DRIVER writes the line as a sidecar `<stem>.formation` beside the `.note` from K9. Not
  inside the `.note` (a header line would change every `.note`); not inside the `.brief` (a republishing input).
  *(Built at K9c: `annotation.formation_line.formation_line_of_binding` builds the line from a resolved binding,
  for the tool and the driver alike; `driver_outputs._write_formation` writes it beside every composed `.note`,
  one-part pieces included, from the binding and placeholders `driver_resolve._resolve_scoring` resolved, never on
  the early `.brief` write; the published bundle carries it (`publish._BUNDLE_SUFFIXES`); `tools/bob_sheet.py`
  reads it, refusing a piece without one or of one part.)*
- **The interim, P0 to K1:** `bob.md` makes a read of a piece in which more than one player sounds "not a read"
  without the line, and the line may not be hand-written. Checked at P0 (2026-09-28): no active lane reads such a
  piece before K1 (the sinfonia on `wind_trio`, the canons on `violin_cello` and the wind trio: the canons are
  closed and no sinfonia work is in flight). A lane that must read one before K1 waits for K1.
- **How it reaches Bob: a NEW multi-part read protocol, at K1.** Today the only written blind-read protocol is
  the SOLO one (`workflow/runbook.md`, fenced off as "NOT bob.md, so no other genre's reads change", with a verbatim
  "unaccompanied <instrument>" prompt; `cello_prelude_passage.md` the same), and for multi-part pieces the runbook
  says only "then run Bob (on the .note)". K1 writes the multi-part protocol into the runbook: the `.note` copied
  to a neutral name (never the `<genre>_<key>_<seed>` stem), the formation line copied beside it, and the verbatim
  prompt sentence that carries the line (the one exception to "open no other file"). **The solo protocols are
  NOT touched**: they are the cello and violin lanes' pre-registered gate instruments, and for one part the line
  adds nothing to "unaccompanied cello". A committed `tools/bob_sheet.py` (K9) assembles the neutral copy and the
  line. The probe-grade `output/nvoice_parts/review_sheet.py` is a CENSUS part-map review aid, not a Bob feed.
- **Stage questions are the rubric's standing questions.** At a gate, Bob is asked `bob.md`'s questions in the
  same words of EVERY piece read, moved or not, never naming bars, a cause (a swell, a stretto) or the change
  (Isolation). The "Bob question" of a stage (A3b's co-run contract, T3's, KB3's) is which of the rubric's
  standing questions its prediction turns on, not a special prompt.
- **The same-prompt control** (the S1 method, `prelude_voices.md` §5.5): at a note-moving stage Bob reads each
  moved piece and its pre-stage piece under the same prompt; a fault present in both is INHERITED -- reported,
  and it does not end the stage. Only a fault the stage introduced refuses it.
- The census ruler on our output (`output/nvoice_parts/measure_ours.py`, probe-grade) becomes the committed
  `tools/research/nvoice_parts_ours.py` (K2). It reads the formation for parts and bodies instead of guessing.
- The literal lines above hold one per source line here for readability; the test's data fixture holds each as
  one string.

---

## 9. The rank-bound site conversion

Stages are §10's. "Keyboard identical" means the conversion reproduces today's value at every keyboard formation,
so N=2 is byte-identical. Every site of `scout_sites.json` (95) and `scout_critic.md` §A (37) appears below, plus
the M011 list and the site master added after `eb1b9396a`.

### 9.1 The 95 sites of `scout_sites.json`

| Sites | Stage | Converts to |
|---|---|---|
| S01 `voice_layout` (index = seat; top, bass, inner, `other_outer`, preferences) | K1 starts, K12 deletes | `Formation` queries; preferences kept computed, identical (engraving tie-break only). Deleted when its last reader converts (K12: every reader converted at K12a, item 155; the module deleted at K12b, `PairScope.names` keeping its rank WORDS through `voice_full(voice, present)`; `preferences` deleted, item 157) |
| S02 `body_compasses` top to bottom; A37 `composition_model/base.py:257` | K6 | compasses in the close's order: body order within a body, foundation last (keyboard identical) (built at K6: `common/close_order.py`, read by the draw and the render; S10.6 item 61) |
| S03 `SpanRoles` rank binding; S78 register events and lanes; S79 realizer consumers | K3 (readers), K5 (retired) | the planner and render read `SpanTexture.runner / principal` and `lead_by_bar()` (the harvested S2.14); `SpanRoles` retires at K5, after its last readers (S19-S21 at K4, S35 at K5) |
| S04 `swap_roles`; S05 `even_split`; S07 ratio 2.27; S08 docstring; S12 `OwnerTurn.owner` | K2 | alternation over the rotation list; owner = part index; the ratio stays the keyboard_2 clock value, referenced from its home (RQ2). The kept S0/S2 tools that read owner STRINGS (`tools/research/nvoice_plan_blocks.py`, `texture_grammar_clock.py`, `texture_grammar_line.py`, `nvoice_s2_clock_test.py`) map the part index back to its label in the same commit, and their tests run at K2's gate |
| S06, S09, S10, S11, S25 owner literals (pedal, develop, spin, migration, solo) | K2 | preset selectors over formation data (§4.1) |
| S13, S14, S15, S17, S18 figure side, `figure_is_bass`, `fig_is_upper` | K3 | `partner_side()`; "bass figure" = the runner is the foundation |
| S16, S28-S33 side clearance in the spun families | K5 (restated), T1 (`free` for secondaries in a home group) | side contract from `partner_side` |
| S19 figure trajectory `fig_target`; S20 64/52, lift, rank map; S21 walk home keyed on `fig_is_upper` | K4 | `seat_target(part, role, frame)` from the Form's `seat_targets` (§3.3); constants and rank map deleted (built at K4 as `seat_target(seats, part, runner)` over the named seat-target file; the targets carried on the texture's seats; S10.6 items 45-51) |
| S22 the scoring builders; S23 `body or name`; S24 monophonic `body=name` (`driver_scoring.py:128`); S93 `RIGHT_HAND`/`LEFT_HAND` gate | K1 | `scoring_from_formation`; body from `PartSpec.body`; hand names only in data |
| S26 texture plan two seats; S27 `SpanTexture` one runner + one principal | K3 (keyed by part), A3b (co-runner live), T1 (secondaries live) | seats over all parts (built at K3b: keyed by part, the principal by `Formation.principal_of`; S10.6 items 41, 43) |
| S34 A1 principal clearance; S36 `_pair_rows` index order; S37 order row a<b | K5 | `order_pairs()` only |
| S35 `principal_runner` rows with no body test | K5 | gated on `pair_class == shared`; a distinct principal is proven by geometry (§4.5) (NOT built at M4, item 222: lifting the rows and the A1 hook alone left fill's support-seat rule clearing every pair by 8 -- measured, SD prelude C/1's refusal moved to that rule's assert, a half-built invariant; the gate needs T1's home windows, item 52's geometry, so it moves to T1 with this record) |
| S38 root pin = register bass; S39 close floor; S50 final floor on the last compass | K6 | `formation.foundation()` (built at K6; S50 floors the last compass of the close order, the foundation's: item 63) |
| S40, S41 frame draw rank i on seat i, top-rank quantiles, clearance on voices[0]/[-1]; S45 axes top/bass | K7 | `draw_part_homes`; row names from the formation; clearance over `order_pairs()` (built at K7: the draw loops the parts by their declared `artefact_row`; the artefact's FIRST row carries the apex span and quantile fields; S10.6 items 69-71) |
| S42 `constants_rank` | K7 (the engine stops reading it) | **the module STAYS**: the S2.0/S2.1 tools import it (`tools/research/mine_register_frame_ranks.py`, `mine_register_frame.py`, `nvoice_rank.py`, `census_nvoice_seats.py`, `nvoice_finals_census.py`), and ruled item 8 keeps those tools. Re-documented as the corpus-rank vocabulary of those tools. K7 re-keys the WRITER of the `preludes` / `inventions` artefacts (`tools/research/mine_register_frame.py`) to emit part-named rows from a formation, so the hand-re-keyed artefact stays reproducible |
| S43 `register_rank_rows`; S44 rank floors | K7 (re-keyed to part rows), K8 (inner fields and floors deleted) | part-named artefact rows. The kept `tools/research/census_nvoice_seats.py` imports `register_frame_load` (`FLOOR_BAR_SETS`, `RankFloors`), `register_rank_rows.RegisterMovement` (its `phi`) and `inner_seat_reach` (`:96-100`): at K8 those reads move to a tools-side reader of the STAGED S2.0 phi and floor fields (as the retired `tools/research/register_frame_ranks_load.py` did), and the tool's tests run at K8's gate (built at K8: `register_rows_inner.py`, every 3-row inner field, the `outer` gap, the reserved state names, `RankFloors` and `FLOOR_BAR_SETS` deleted from the engine; the 3-row artefact split mechanically, values unchanged, the removed fields staged in `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml` and read by the reinstated tools-side `tools/research/register_frame_ranks_load.py`, which both census tools and the miner's read-back use; the per-row seam bounds kept for KB3; S10.6 items 77-79) |
| S46 `playability_inner_seat`; S47 `R8_HAND_SPAN` (moved into `keyboard_3.yaml` at KB3.0, 2026-10-02) | K8 | `body_reach` over `BodySpec.hand_span` (the reach machinery kept, the "inner seat" framing removed); `inner_seat_reach` re-pointed to `body_reach`; the value STAYS in `constants_texture` until KB3 moves it to `keyboard_3.yaml` (and KB4 to `keyboard_4.yaml`) with the R8 ruling as provenance, when the S0 census tools start reading it from the formation (built at K8: `playability_inner_seat.py` deleted; its reach machinery is `playability_body_reach.body_reach(*, instrument, hand_span)`, both census tools passing `R8_HAND_SPAN`; `body_reach` over `BodySpec.hand_span` is KB3's, every formation's `hand_span` being null until then; S10.6 items 80, 82) |
| S48 retrieved final line k -> seat k | K6 (keyboard identical), W (distinct bodies) | lines to parts by the planned gather seats (as built at K6: by the CLOSE ORDER, item 61; the gather-seat rule is W's, where the drawn homes carry gathers) (restated at W: no woven formation draws homes or carries a gather before T1, so the gather-seat rule is T1's with the weave window's drawn homes; S10.6 item 144) |
| S49 Bach's 4-5 part closes reduced by register | stays | a corpus read of a source close: its lines ARE pitch-ordered sources. The mapping to parts is S48 |
| S51 template soprano = top octave; S53 close soprano/bass = layout top/bass | K6 | the template's two lines map to the first part of the runner body's order and to the foundation (as built at K6: the formation's FIRST part and its foundation, item 64) |
| S52 template holds two named lines | stays | template data (§7 branch 7) |
| S54 periodic drone on `layout.bass` at 52; S55-S57 gait melody at 67, bass 52 | K11 | foundation part; `seat_targets` in the gait data (keyboard identical). The dances are SHELVED: no compose; the gate is the five periodic machinery tests with the witness inside them (restated at K11: the parts from `gait/gait_parts.gait_parts`, the melody the formation's first part and the bass its foundation, their seats from `data/seat_targets/gait_2v.yaml` by owner selector, not part name; the drone reads the bass part's instrument and seat through the same call; the gate adds one Q1 read with the plan mirror and the chromatic probe, since K11 edits modules every compose imports; S10.6 items 134, 135, 139) |
| S58 `FigurationSpec.lead_voice` pinned 0; its role word `lead_role` | K3 (`lead_role`), K9 (`lead_voice`) | `lead_part`, the span's owner part, replaced `lead_role` at K3 (None on a Form with no owner schedule, §10.6 item 35); `lead_voice`, the annotation's thematic seat, waits for K9 (S85) (built at K9a: the annotation's thematic lead reads the first span's `lead_part`, None -> the formation's first part; the `lead_voice` field and its literals go at K11 with the gait, their last reader; S10.6 item 88) (restated at K11: the gait stops reading `lead_voice` at K11, but it is not the field's last reader: `register/melody_skeleton.build_frame` reads it too, so the FIELD and its literals go at K12 with the surface package, under K12's Q1 (a CN move a hard stop) and the chromatic probe; S10.6 item 132) (K12b: the FIELD deleted with its literals, item 156) |
| S59-S63 episode lead/follower on the outer pair (S60's pseudo-third burst included), index-0 pull | K10 | the entry/episode plan names its parts from the owner schedule; pulls and proximity only on `order_pairs()` (built at K10: `common/imitative_parts` -- the episode lead `episode_lead`, its follower `companion`, planned once as `EpisodeSpec.follower_voice`; the register coupling and floor over `vertical_order` ACROSS bodies and the centre pull oriented by `partner_side`, NOT `order_pairs()`, which is empty between players; the episode lead is the owner turns' INPUT, never read back from them: §10.6 items 121-122) |
| S64 `is_consort` / `enforce_no_cross` (body by name; scoring-wide, not per pair) | K1 (body), M4 (enforcement per PAIR) | `pair_class` |
| S65-S68 entry planner by index | K10 | the planned parts; order only within a body (built at K10: the companion from `imitative_parts.companion`, the entry registers over `vertical_order`, the CS side and the crossing roles from `partner_side`, ACROSS bodies; restricting them to one body is M4's: §10.6 item 121; built at M4, item 222: S65's S10/S11 within one body, S66's side and S68's three terms kept across bodies until T1) |
| S69 exordium order from `seats.index` within a body | K10 | `BodySpec.order` (identical) (built at K10: `dodge_octave`'s sides from `partner_side`) |
| S70 exordium re-derives `body or name`; S71 `SUBJECT_MIDI_FLOOR/CEILING` from the harpsichord file | K1 (body), K10 (frame) | body from the formation; the subject frame = the part's own actuator band (identical at the keyboard) (built at K10: the shared-body frame is the DEFAULT binding's first row's planning band, `exordium_octave.shared_body_frame` (53-84); the part's own band would move the organ, piano and clavichord pieces: §10.6 item 120; `body_of` deleted) |
| S72 seam vertical on voices[0]/voices[-1] | K10 | the seam's planned lead and companion parts (built at K10: anchored on `EpisodeSpec.lead_voice` / `follower_voice`) |
| S73 default keyboard scoring; compass overlap on index-adjacent voices | K1 (default from data), K10 (overlap) | the default binding (§2.1); overlap checked on home-group and order pairs (built at K10: consecutive parts of `vertical_order` across bodies; home-group and order pairs are empty between players and would stop two refusals: §10.6 item 121) |
| S74 weave keyed by position (treble, inner, bass); S75 `stack_seat` | W | the weave's roles by part and home group; stretto lead, follow and dwell read the owner schedule (restated at W: the roles by part through ONE resolver, `weave/weave_parts.py`, carried on `WeaveComplex.parts` -- the stretto's lead and follower by function (the foundation, the first part), every side and tessitura read by the parts' vertical order; the owner schedule does not exist on the woven plan before T1, and reading the planned stretto lead moves published 010, so it is T1's; the home group is T1's (none is shipped); S75: the weave's one `stack_seat` use, the test-only `place_stack`, deleted; S10.6 items 140-144) |
| S76 pedal-span render `is_upper = holder < fig_voice`; dead `lead_is_upper` | K3 | order from the body; the dead field deleted |
| S77 `realize_roles` / `realize_dialogue` (test-only) | K3 | deleted with their test-only callers (address or delete, 2026-09-28) |
| S80 mix carrier timeline | K3 | `lead_by_bar()` for the spun Forms (their owner schedule); `lead_timeline` kept for the imitative and woven Forms, `carrier_timeline` for the periodic Form (§8.1) (render identical) |
| S81 humanised melody = voice 0 | K9 | `melody: first_in_order` selector (identical) (built at K9b: the STYLE files' required `melody:`, resolved on the piece's formation by the caller; §8.1, S10.6 item 99) |
| S82-S86 crossing order and names by rank; vocab; fault/header/trace names; thematic lead 0 and inner fill; false-relation "upper" = lower index | K9 | order from the body; text from labels; the thematic lead = the first span's owner part; the false relation names the sounding upper part at the event (built at K9a: `check_piece`'s REQUIRED pair input, `checker/pair_scope.py` -- the final gate's `formation_scope` visits every same-body pair oriented by `BodySpec.order` and names parts by `Formation.label_of`, while the scoring-free callers' `PAIR_DEFAULT` keeps index order and the rank words; the console and `.trace` faults, the header gloss and the D.solo leaf read the labels; the trace legend is generated from the labels and part count; the thematic lead reads `lead_part`; the inner fill kept byte-identical, named as the parts after the first two; the false relation (S86) keeps index order, since a library pair is certified scoring-free on `PAIR_DEFAULT`, line 0 over line 1 (A31); S10.6 items 85-89, 94) |
| S87 `consort_stereo`; S88 keyboard last seat, accompaniment classes | K9 | §8.1 (built at K9b: bodies by `PartSpec.body` in formation order, each in `BodySpec.order`; the seat is the body order's last sounding part; the accompaniment rule reads the same bodies; pans, seats and balance unchanged; S10.6 items 97, 98) |
| S89 staff layout by body-by-name; S90 staff home from rank preferences | K9 | formation bodies; `staff_of` (built at K9a: the layout reads the formation's bodies through `Scoring.voice_bodies()` (the body is `PartSpec.body` since K1), `BodySpec.staves` UNREAD, and the duplicate adjacency check left `body_runs` for the loader's; a median or planned centre exactly on the split, and a rest-only voice, take the staff the body seats the part on, `output/part_staff.py` -- its first part upper, every other part lower while `staff_of` is empty; a non-empty `staff_of` is KB4's and refused; S10.6 item 90. **Read since 2026-10-07** (KB4 being WONTFIX): a body that declares `staff_of` HOMES each part on its declared staff, ahead of the realised median and a texture preset's planned home, excursions still judged by register -- `keyboard_4_hands` declares R18's {S, A} / {T, B}; S10.6 item 90) |
| S91 `playability_vertical_veto` (no production caller except `voice_compasses`) | K1 | the veto deleted; `voice_compasses` kept (the canon imports it) and `body_can_hold` kept (the kept census tools import it: `census_nvoice_seats.py:102`, `nvoice_finals_census.py:156`), both moved beside `inner_seat_reach` until K8's `body_reach` absorbs them |
| S92 `brief_resolver_canon` keyboard body id | stays | canons are closed. `_canon_voice_bodies` does NOT read `voice_bodies()`: it returns `{v: 'keyboard'}` with no instrumentation, else the body by instrument NAME (`brief/brief_resolver_canon.py:22-33`). That is a second body convention (an L004/A007 residual) kept under the canon closure, correct today only because no canon consort repeats an instrument. Recorded; not converted while canons are closed (K12a, item 158: the "no instrumentation" test now reads `InstrumentResolution.line_stems`, the binding's `FormationBinding.single_line_stems`; the name convention is unchanged) |
| S94 `surface_frame` fixed indices (dormant) | K12 | DELETED with the dormant surface package (A30) and the brief's `surface` field, decided under the operator's 2026-09-28 "address or delete" ruling (§10.6 item 10): no genre declares `surface:`. K12 DECLARES the `.brief` diff: every `.brief` loses its `surface: null` line (`brief/brief_dump.py:47-72` dumps every field) (SUPERSEDED by item 154, his ruling: the surface package is KEPT; `melody_skeleton` converted at K12a) |
| S95 `_GATHER_SLICES` slice names in code (M010) | K2 | preset field `pre_cadence_gather: held_foundation` |

### 9.2 The 37 extra sites of `scout_critic.md` §A

| Sites | Stage | Converts to |
|---|---|---|
| A1 `solver_pair` vertical oriented by `is_above` even where crossing is allowed | K10 (shared pairs, identical), M4 (distinct pairs: by sounding pitch) | `partner_side` (built at K10: `_EpisodeContext.is_above` from `partner_side`; the kernel unedited) |
| A2 soft crossing cost on the consort path | M4 | removed for distinct pairs (L004: not a fault); fusion and collision VETOES in its place (built at M4, item 222: hard, never weighted -- §5.3) |
| A3 `solver_path` frozen neighbour `is_above` | K11 (gait: body order), K10 (episode), stays (canon, closed) | as A1 (K10: nothing -- no episode call passes a frozen neighbour, and `solver_path` is canon-shared: §10.6 item 127) (restated at K11: the gait half is discharged by deletion -- the gait's only frozen neighbour was the dead development span's, deleted at K11; `solver_path` and `canon_bass` untouched, canon-shared: §10.6 item 137) |
| A4 `render_knots_decouple` follower side; A5 `render_knots_build` uncrossed knots | M4 | gated on `pair_class == shared` (built at M4, item 222: A5 per pair; A4 KEPT on every pair -- `_decouple_locked_knots` is the anti-faux-bourdon device, a fusion guard between the two lines; a recorded deviation, his veto stands) |
| A6 `_couple_adjacent_registers`, `_separate_overlapping_registers` by index | K10 | over `order_pairs()` (built at K10: over `vertical_order` ACROSS bodies, not `order_pairs()`: §10.6 item 121) |
| A7 `voice_exchange_viable` register[0] upper | K10 | the exchange's two parts, from the plan (built at K10: the planned pair ordered by `partner_side`; the declared N=3 plan-only difference did not occur in Q1: §10.6 item 123) |
| A8 plan follower (`planner/register_events.py:113`, the lowest non-lead index) vs render follower (`other_outer`): a latent disagreement at N=3 | K10 | one statement: the entry plan's named follower, read by both (built at K10: `EpisodeSpec.follower_voice`: §10.6 item 122) |
| A9 spun render emits exactly two voice keys | K3 (type), A3b / T1 (live) | a key per seated part (built at K3b) |
| A10 `entry_renderer` one counter voice | K10 | the entry's planned companion parts; the one-counter assert becomes "the parts the entry plan seats" (built at K10: the `octaves` keys besides the lead) |
| A11 attest and recover follower = lowest non-lead | K10 | the planned follower (built at K10: the entry's seated companion, its `octaves` keys; the episode's `follower_voice`) |
| A12 template cadences assert two lines | stays | §7 branch 7 |
| A13 `plan_entries` voice-order default `range(N)` and its N in {2, 3} assert; `imitative.py:253` behind `SEED_FORM_VARIES_VOICE_ORDER=False` | K10 | entry order = the rotation's first pass; the assert on the complex's lines (§7 branch 4); the dormant switch and its constant deleted (address or delete) (built at K10: the exposition order is `imitative_parts.lead_cycle`; the switch and its salt deleted: §10.6 item 124) |
| A14 `realize_parallel_filter` own side | K5 | `partner_side` |
| A15 `realize_carrier` seam lead = max pitch | K3 | the owner part, never `max` |
| A16-A20 weave station, stretto probe, march, dwell, episode: fixed indices | W | by part and role; stretto lead, follow and dwell from the owner schedule (restated at W: A16/A17 become one rule, `weave_stretto.stretto_parts` -- the foundation leads, the first part follows, the part between them dwells; A18-A20 read the parts' vertical order, the support rotation's tessitura roles mapped onto it; the owner schedule is T1's; S10.6 items 140-142) |
| A21 `weaver_episode` asserts n == 3 | **N=4 fold (2026-10-03)** | the part count reads the grammar: three parts hold one support (the sinfonias' roles), four hold a PAIR (`TESSITURA_ROLES_4`, the pairs mined from `trusted4` by `tools/research/mine_weave_support_4v.py`, drawn by `weave_dwell.dwell_pair`); the complex's lines stay three at four parts; the rest pass grades four parts on the stated tessitura map (`weave_rest_pass._MINED_ROLE_OF`); any other count is still refused (§7 branch 5) |
| A22 `RegisterFrame` outer pair by min/max index | K7 -> **K8** (item 74) | the frame keyed by part; "outer" is not a frame concept (built at K8: the guard deleted with `RegisterFrame.inner` and `InnerRank`; S10.6 item 77) |
| A23 `register_ladder` breath on `voices[0]` | K7 | the breath on the entering part (identical: a figuration walk span has one voice) |
| A24 the "two-voice hands contract" in every preset | K3 | the contract binds (runner, principal) at any N; `TWO_VOICE_CONTRACTS_BUILT` renamed `CONTRACTS_BUILT` |
| A25 `gait_bass` refuses a bass at or above the melody (body-blind) | K11 | only for a shared pair (dances are one keyboard body: identical) (restated at K11: the refusal stays UNCONDITIONAL -- every interval of the bass search is `(melody - bass) % 12`, right only when the bass sounds below, and the `>=` also refuses the unison, so gated off for a distinct pair it would admit a bass above the melody and read a fifth above as a fourth below (L021); its docstring states it as the gait's interval frame, and the witness proves `pair_class == shared` on every gate compose; the distinct-body gait is the work of whichever stage first seats a periodic Form on distinct bodies: §10.6 item 136) |
| A26 mix timeline "voice 0 leads" | K3 | the first owner turn's part (identical at N=2); as built, `lead_timeline` with no entries is refused, since no Form reaches it (§10.6 item 39) |
| A27 `score_source._register_stable_inner` | K9 | deleted (built at K9a; S10.6 item 91) |
| A28 `mx_measure` upper = voice_number in (1, 3) | K9 | by `staff_of` position (identical at the keyboard) (closed at K9a as NOT a rank read: `voice_number` is `staff_assign`'s native order by register on the note's staff; the comment restated; S10.6 item 91) |
| A29 `consort_descriptor` doc "index top to bottom" | K0 | "index = track = part order" |
| A30 `surface/arioso_pulse_accompaniment` | K12 | deleted with the surface package (S94) (SUPERSEDED by item 154: kept) |
| A31 counterpoint objective/exchange/law/frame: line 0 over line 1 | stays; K10 converts the mapping | the DCP library's subjects and exchanges are composed two-line counterpoint and FROZEN (R10). Line 0/1 is the pair's own identity; the mapping to parts is at `render_certified_exchange.py:145` [S61] (built at K10: the certified exchange's seam check reads the rep's planned pair) |
| A32 `SpinFrame` (no caller) | K3 | deleted |
| A33 `derivation_pool`, `material_ledger` (test-only) | K3 | deleted with their tests |
| A34 `gait_walk_line` walk window flip (only `_walk_parallel` live) | K11 | dead branches deleted; the live one by body order (restated at K11: the dead branches deleted with their orphaned constants; the live `_walk_parallel` is SYMMETRIC (`is_parallel_perfect_pair` compares `abs(a - b) % 12` and a same-direction test), so "by body order" is naming only: its docstring names the upper and lower lines; §10.6 item 137) |
| A35 `lead_voice=0` literals (`prelude_arch`, `chromatic/panel_render`, `canon_engine_model`; `material_ledger` deleted at K3, A33) | K9, with S58's `lead_voice` (canon stays, closed) | the owner part (restated at K11: the literals are deleted at K12 with the `lead_voice` field, the closed canons' writers included, proved by K12's all-sets Q1 (a CN move a hard stop) and the chromatic probe; §10.6 item 132) (K12b: deleted with the field, item 156) |
| A36 `entry_planner_crossing.py:82-101` lower index = upper | K10 | as S68 (built at K10: `_upper_lower` from `partner_side`) |
| A37 `base.py:257` | K6 | with S02 |

### 9.3 The M011 sites (`instrument_names_in_src`, 15)

- `KEYBOARD_DEFAULT_INSTRUMENT` (`common/constants_cadence.py:29`; read at `driver_pipeline.py:87` and by
  `canon/canon_compass.py:82`): K1. The default binding in data (§2.1); the canon reads the same datum.
- `HUMANISATION_DEFAULT_PROFILE`, `PANEL_HUMANISE_PROFILE`: K9 (moved from K1, §10.6 item 22). The profile comes from the instrument or consort
  row; the no-consort path keeps the caller's profile verbatim, as today. *(Built at K9b: the constants became
  `HUMANISATION_DEFAULT_STYLE = "baroque"` and `PANEL_HUMANISE_STYLE`, the bare style; the instrument is the
  binding row's `profile:`, a consort's or `data/formations/_defaults.yaml`'s, whose rows now state it. With no
  consort an explicit "instrument/style" is still the caller's, verbatim, and only a bare style takes the default
  rows' instrument; the tools' `--humanise` default and the chromatic probe's profile are built from the rows
  (`common.formation_binding.default_humanise_profile()`, still `harpsichord/baroque`). Nothing moves. §10.6
  item 100.)*
- `MIDI_PROGRAM_HARPSICHORD` as the default GM program: K1. `gm_program` becomes REQUIRED in every instrument file
  and its four default sites are deleted (`driver_capability.py:66`, `driver_scoring.py:124`,
  `domain_instrument.py:51`, `exordium_buildmid.py:49`). The twelve files that declare none (clavichord, harp,
  harpsichord, horn_natural, oboe, organ, piano, trumpet, viol_tenor, viol_treble, viola, violone) are
  given `gm_program: 6` VERBATIM (K1's gate asserts every instrument file carries it), the value they render with today, so every `.mid` stays byte-identical (published 006,
  an organ piece, carries the harpsichord program today). The value is flagged as data debt in each file; a true GM
  program is a separate, declared render change.
- `PIECE_DEFAULT_RANGE` (29, 89): K9. Every composed piece's checker reads the scoring's compasses; the value
  itself moves to the `pair_default` data read only by the scoring-free callers (§8.2). *(Built at K9a:
  `PIECE_DEFAULT_RANGE` deleted; the value is the default range of `checker/pair_scope.PAIR_DEFAULT`, a module
  constant rather than data -- since K12a (item 159): the default binding's body compass, read from data; since K12c
  (item 159 restated) the checker holds no range: every caller bounds its voices, a tool or a test through
  `driver_capability.default_voice_ranges`; S10.6 items 85, 93.)*
- `exordium_octave` floor/ceiling and its `actuators["right_hand"]`: K10. The part's actuator band. *(Built at K10 as the
  DEFAULT binding's first row's planning band, not the part's own: §10.6 item 120. With `build_header`'s consort-less
  instrument read from `formation_binding.default_instrument()`, the allow-list is EMPTY: item 128.)*
- `HARPSICHORD_RH_LOW/HIGH` (`sg_constants_tables.py:22-23`, no consumer): K1, deleted.
- `build_header` "keyboard"/"harpsichord", `musicxml_writer` "keyboard": K9. From the binding's instrument (its stem,
  keeping the bytes), never from the formation, which names no instrument.
- `driver_capability` `RIGHT_HAND`/`LEFT_HAND`: K1. Only in data.
- `surface_frame` "harpsichord4": K12 with S94 (dormant until then; no genre declares `surface:`). (Superseded by item 154: kept.)
- `_CANON_KEYBOARD_BODY`: stays (canons closed); the canon's second body convention (S92).
- Test builders under `src/common/testing`: K9. Built from a test formation file.
- `_GATHER_SLICES` (M010): K2 (S95).

**Enforcement** (`laws.md` M011, "Enforcement, owed"):
- **The lint's scope is `src/`** (engine code). 57 files under `tests/` and 16 under `tools/` name an instrument
  stem or actuator, and legitimately: a test builds a concrete instrument fixture, and a tool reads corpus
  instruments (a different namespace). The proposed M011 text is amended to say so (it read "governs test code as
  M010 does"; M010's reason, a CURATED genre roster that churns, does not hold for the instrument library, which
  is stable data). This is part of M011's wording, put to the operator for ratification (§10.6 item 13).
- The lint lands at K0 with must-reject fixtures and an ALLOW-LIST of exactly the known `src/` sites. The list
  shrinks at each stage and is EMPTY at K12.
- The swap test lands at K12 (moved to T1 by item 162), with its must-reject fixture (a literal apex). Its SCOPE is the formations whose
  homes are compass positions (the trio onward). The keyboard formations are exempt BY NAME, with the reason
  (ear-approved MIDI homes and seat targets, D018 debt; converting them would move approved organ, piano and
  clavichord pieces, published 006 among them: §3.3, §10.6 item 3). M011's proposed text states this scope and the
  exemption, so the law and the build agree; the narrowing is put to him with the wording (§10.6 item 13).

### 9.4 Sites master added after `eb1b9396a`

Read at P1 (§10.1); the rescan may find more.
- `planner/root_pin.stamp_episode_root_pins` (master `46703295d`) reads `voice_layout.from_scoring(...).bass`:
  K6, `formation.foundation()`.
- Master `46703295d` edits `realizer/spun_request.py` (S17's `fig_is_upper` site) and `realizer/spun_gesture.py`;
  `8bbf3dcc1` edits `composition_model/imitative.py` (A13's `:253`) and `checker/device_attest.py` (A11's
  neighbour). Their stages are unchanged; their line numbers are re-read.
- `937cd3646` renames the consort `sinfonia_trio` to `wind_trio`, and seats its levels (bass recorder +3 dB,
  bassoon -3 dB): the `.human.mid` mix of every `wind_trio` piece moves on master (X's sinfonia, CN's
  `canon_contrary_accompanied`, 010). P1's performed baseline absorbs it; P1's report names it as a MIX move
  (`published` compares only `.note`). Every mention of `sinfonia_trio` in this design means `wind_trio` after P1. Published 007's `.brief` still names `sinfonia_trio`, which master no longer has: 007
  REFUSES on master (it is un-recomposable until the operator republishes it on `wind_trio`); 010 is the
  `wind_trio` control at W and M4.
- `46703295d` also extends `planner/progression_planner.py:240`'s two-voice branch (§7 branch 9), stamps
  `RootPinRule(bass, ROOT_PIN_WINDOW_TONIC)` on every imitative episode, and drops `duetto.yaml`'s `tempo: 100`:
  it plausibly moves published 004 and 005 and the approved invention C/1000 ON MASTER. That is master's move,
  not this lane's: P1 measures it and reports it to the operator (republishing is his call).
- `a1b663ff1` (an inverted episode gap refused where it is born: `episode/episode_planner_build.py`,
  `counterpoint/stretto_tail.py`, `common/domain_plan.py`) touches no site; its commit states no note moves.

### 9.5 Sites the critique found (round 1)

| Site | Stage | Converts to |
|---|---|---|
| The scoring-free `check_piece` callers: `counterpoint/certify.py:131,181,281`, `certify_slice.py:59,100`, `episode_exchange.py:212`, `analysis/proof/corpus_check.py:218` | K9 | the `pair_default` data (§8.2), semantically unchanged; named in K9's witness (built at K9a: each passes `pairs=PAIR_DEFAULT`, `checker/pair_scope.py`, a module constant rather than data; S10.6 items 85, 93) |
| `analysis/proof/corpus_check.py`'s voice assignment BY REGISTER (the checker's Bach calibration path) | K9 | the calibration input of §5.4: a formation from the census part map |
| `weave/weave_rest_pass.py` `_TARGET_BEATS` keyed by register position (`:77-78`) | W | by part, identical for `trio_3`; not the T role (§4.4) (restated at W: keyed by the tessitura roles, each part's target by its place in the parts' vertical order, the bottom part graded first; a three-part assert; S10.6 item 142) |
| `planner/progression_planner.py:240` (`voice_count == 2`) | T1 | the episode's planned sounding-part count (§7 branch 9) |
| `subject_source_dcp_select.py:202` (`voice_count >= _WEAVE_VOICE_FLOOR`) | K10 | with `is_woven` (§7 branch 3) (built at K10: the frame manifest's own line count: §10.6 item 124) |
| `counterpoint/objective_realised.py:62` (`len(voices) != 2`) | stays | §7 branch 10 |
| `planner/plan_invariants_checks.py:75-90` `assert_voice_coverage` | T1 (moved from K10, §10.6 item 118) | the `entry_rotation` emitter's post-condition, HARD (never the `report`-mode `every_part_turn`) |
| `planner/entry_planner_sequence.py` `LeadSchedule` | T1 (moved from K10, §10.6 item 117) | the input from which owner turns are emitted (§4.1); at K10 its cycle became `imitative_parts.lead_cycle` |
| `output/score_types.py:119-128` `instrument_label()` (the single body's id, title-cased, engraved at `ly_score_frame.py:90`, `mx_front_matter.py:57`) and the brace-group name (`musicxml_parts.py:23-32`) | K1 | the body's instrument STEM, title-cased as today (identical); in K1's witness (§8.1) |
| The in-compose `check_piece` callers with no `voice_bodies`: `planner/entry_planner_build.py:196,308`, `weave/weave_gate.py:29`, `subject_generator/subject_dcp_statement_gate.py:128,150` | K9 | `pair_default` (§8.2), semantically unchanged; in K9's witness (built at K9a: each passes `pairs=PAIR_DEFAULT`, as do the tools `check_piece_cli`, `bach_finals_gates`, `nvoice_checker_calibration` and `weave_demo`; S10.6 item 85) |
| The other callers of the scoring builders K1 replaces: `canon/canon_compass.py:83` (`_binding` since K12a), `subject_source_dcp_select._draw_binding` (`:92-102`; folded into `_consort_pool` at K12a, item 158), `subject_source_register_admits._register_frame` (`:56-71`) | K1 (the builder), T1 (the arch gate's centre, §3.4) | `scoring_from_formation`; the arch gate through `weave_register.window` |
| The `instrumentation:` genre / brief / suite key path (`driver_pipeline.py:84-85`, `assembly/suite_composer.py:198-199`, `brief/brief_keys.py:40`; no file in `data/` uses it) | K1 (refused), K12 (deleted) | K1's `scoring_from_formation` REFUSES a non-null `instrumentation` by name (no data uses it; no byte moves: the field stays and is dumped `null`); K12 DELETES the key path and the field under the 2026-09-28 "address or delete" ruling (§10.6 item 10), declaring the `.brief` diff (the consort-less genres' `.brief`s lose `instrumentation: null`). An old `.brief` carrying `instrumentation:` stays recomposable through `publish_folder`'s key projection (`tools/publish_folder.py:41-44`), which never passes it (K12b: deleted; a retired knob refused even null, item 158) |
| The kept S0/S2 tools' imports of what the core deletes: `keyboard_scoring` and `body_can_hold` (`tools/research/census_nvoice_seats.py:94,102`, `nvoice_finals_census.py:145,156`), `BASS_LED_SUPPORT_LIFT` (`census_nvoice_seats.py:87`, `plan_census_arch.py:45`), `voice_layout`'s rank API (`census_nvoice_seats.py:91`, `nvoice_finals_census.py:144`, the `nvoice_s1_*` plan tools) | K1, K4, K12 | re-pointed in the deleting stage's commit (the scoring from the formation, the lift from the preset, a tools-side rank vocabulary on `constants_rank`); their tests at those gates (Since K12a: the kept census tools read `constants_rank`; `tools/research/plan_census_candidates` was the only tool reader of the rank API, converted, item 155) |

---

## 10. The staged build order (design level; the stage cards are `nvoice_parts_build.md`)

### 10.0 Rules for every stage

(`way_of_working.md`, CLAUDE.md.)
- A written prediction first, then ONE confirming compose. A failed prediction or a surprise is a hard stop.
- **The gate composes Q1's sets** (`tools/q1.py`, the sets as data in `data/selection/q1_sets.yaml`; since 2026-09-29 the items
  run concurrently, `tools/q1_compose.py`, 32 compose workers at once, the operator's hardwired count: about 90 s
  instead of about 40 min, proved byte-identical to a serial run of the same tree; since 2026-09-30 guarded,
  `tools/q1_guard.py`: a hung item killed with every process it started, a run with a hung, crashed or starved item
  INVALID and never diffed) in a checkout
  of the tree before the stage and in the tree after it (two `--tree`s, one set of inputs), and compares every
  file. The prediction names every file expected to differ, and why (a new `.formation` sidecar). Any undeclared
  difference is a stop; so is a declared one that does not appear.
- **What Q1 is.** It verifies a restatement's FACTUAL claim, "no note moved", which the lane's preservation ruling
  demands (`continue_nvoice_parts.md` §4: "byte-identical, except the ruled note-moves"; "every stage's gate
  re-composes Q1's reference"). It is not musical acceptance: E008 forbids accepting or rejecting a change by
  comparing its output with a previous version's, and nothing here does -- a moved note in a restatement stage
  means the conversion was unfaithful (the design was wrong), and a ruled note-move is accepted by Bob, never by a
  diff. Nothing in `tests/` asserts new equals old, and no golden file is added.
- **"Note-identical"** means `.note`, `.mid` and `.human.mid` byte-identical; the `.human.mid` embeds the mix plan
  (pans, rides, the lead/duck timeline, `driver_outputs.py:226-247`), so the mix is compared too. Audio (a REAPER
  `--render`) is NOT compared: the render's inputs are, and REAPER's output is not a byte product.
- **The performed pass is the gate's one pass:** every set is composed WITHOUT `--mechanical` (`tools/q1.py
  --performed`; the compose's default humanise), which writes `.note`, `.mid` and `.human.mid` -- a strict
  superset of the mechanical outputs (`driver_outputs._write_outputs`). Published pieces compose from their own
  `.brief` (set B). A sustained consort's `--target` is not recorded in a `.brief` (#0488) and no set names one, so
  the cc-target path is NOT exercised by Q1; a stage that touches it says so in its prediction.
- **Set B is a CHECK, not a freeze.** The eb1b9396a reading: 004, 005, 006, 008 and 009 identical; 007 moved; 003
  refused. On master since: 007 REFUSES (its brief names the renamed `sinfonia_trio`), 010 (a `wind_trio`
  sinfonia) is new, and `46703295d` plausibly moved 004 and 005 (§9.4). P1 re-takes it. A stage that moves a
  published piece reports it in its prediction and its log; republishing is his call.
- **"All sets"** = N2, B, P, A, AA, I, X, CN (new: one seed of every canon genre, the distinct-body canons
  included, since a canon has no owner to re-audition a moved one: a CN move is a hard stop at EVERY stage), CS
  (new: one compose per shipped consort no genre binds, through an existing genre with `consort:` set, so K1's
  restatement of those consorts is measured), SD (added at K2, the K2 critic's coverage gap: the spun Forms off the
  keyboard -- prelude, praeludium and prelude_arch on `duo_2` consorts), C, V, S, P13, R, L, T, T5 and K, and, since
  M3.0, SQ (the subject-quality library's 70 imitative composes) and DA (the approved duetto D/37 by its own recipe,
  `--subject prize_C_42_09 --affect stolz`, the key drawn: the taste baseline since 2026-09-30). **C and V are
  composed at EVERY stage** (cello C4 was shelved, `cello_prelude_passage.md` §13.3; this lane never moves either). **The dances are
  never composed**: they are SHELVED (operator 2026-09-21: not a sweep, a census, "nor a single confirming
  compose", `constants_taxonomy.SHELVED_PRESETS`); the periodic Form's five machinery tests are their gate.

**Witnesses, for the restatement stages (K1-K12, W).**
- Before a stage switches a call site, the new part-based function runs BESIDE the old rank-based one, on every
  call, and asserts they agree. It runs over the plan-only mirror of `driver.compose`'s prefix that S0 built (82
  plans: prelude 1-24, toccata 1-8, prelude_arch and invention 1000-1024; PV revision 9), over the stage's Q1
  composes, and (K11) inside the periodic machinery tests.
- **The witness is transient scaffolding.** It is written, run, and removed before the stage's commit. It never
  reaches a commit, `tests/` or master. So no new-versus-old assertion survives (E008), and M008 applies only to
  the single implementation that is committed.
- At K1 the witness compares, over EVERY file in `data/consorts/` (plan-level: a scoring needs no genre): the body
  partition, AND each voice's compass union (`domain_scoring.py:49-72`) and planning band (`:74-102`), with the
  body-scoped planning key (§2.3), and the engraved instrument label (§8.1). `harpsichord4`, which no compose
  covers (no genre has four voices), is witness-only, named in K1's prediction; set CS composes the rest. The
  distinct-body consorts with same-named actuators (`wind_trio`, `recorder_trio`, `recorder_duo`,
  `recorder_alto_bassoon`: `breath`; `violin_cello`: `bow`) are named in its prediction.
- A witness firing on any keyboard formation is a hard stop (§11).

### 10.1 Preconditions

| | What | Why |
|---|---|---|
| **P0** | Stage 0 committed (the census tools, `q1.py` and its sets, the spec, the normative text, this design, the build plan, the harvested S2 plan as a record, the `publish_folder` fix, `workflow/todo.md`). Q1's sets gain CN and CS; `tools/q1.py` gains the performed pass (`--performed`) and a compose item's optional `consort` | without a performed pass, no claim that the mix or `.human.mid` is unchanged has an instrument; without CS, 13 consorts have none |
| **P1** | Rebase onto master. Re-run the site scan (§9.4). Re-take every set's baseline there; re-read set B against the bundles and N2 against the approved referent, and REPORT to the operator which master commit moved what (not this lane's moves). #0527 must have landed or be dropped before K2 (§10.5) | master moved past `eb1b9396a` and keeps moving |

### 10.2 The stages

| Stage | What it changes | Keeps note-identical | Declared diffs; how its effect is heard or measured |
|---|---|---|---|
| **K0** Formation data, dark | `data/formations/` (every formation of §2.4 (8)) + `_readme.md` + `_defaults.yaml`; `common/domain_formation.py`; `common/formation_rules.py`, `common/formation_load.py`, `common/formation_binding.py`; each consort gains `formation:` and each row `part:` ONLY (no `actuator:`, §2.3); the M011 lint (scope `src/`) with its known-sites list `data/lawcheck/m011_known_sites.yaml`; doc fix A29. The instrument `label:` moved to K1 with its reader (§8.3; #0380) | all sets | none; loader reject fixtures |
| **K1** Bodies and scoring from the formation | `scoring_from_formation`; `voice_bodies` from `PartSpec.body`; the body-scoped planning key; the keyboard rows' `actuator:` keys; the one-line-per-hand refusal scoped to `band: own`; the default binding for the four consort-less genres; `gm_program: 6` written where absent; every instrument file's required `label:`; the engraved instrument label and brace group by the body's instrument; `tools/print_formation_line.py` and the multi-part Bob read protocol (§8.3); the scoring builders' other callers; M011 literals (§9.3); body-by-name sites; a non-null `instrumentation:` refused (§9.5); the kept tools re-pointed | all sets | none; witness over every consort file on bodies, compasses, bands and the engraved label |
| **K2** Owners are parts | the S2.4 M008 splits first; owner = part; `mark`, `co_owner`, `lead_by_bar()`; laws over the rotation list; selectors; `lead_part`; the kept tools' owner labels mapped | all sets, performed pass | none. The every-part and mark REPORT over N2 comes from `tools/research/nvoice_parts_ours.py` (the plan mirror), to Chaz and the operator; nothing enters the `.trace` |
| **K3** Roles from the texture plan | `SpanTexture` over parts; `partner_side`; render, mix, events and lanes read `SpanTexture` and `lead_by_bar()` (the mix only where an owner schedule exists); dead code (A32, A33, S77) | all sets, performed pass | none |
| **K4** Seat targets by part | `seat_target(part, role, frame)`; `seat_targets` in Form data; constants and rank map deleted | all sets | none |
| **K5** Pair policy by class | order rows from `order_pairs()`; the `principal_runner` body test; the side contract from `partner_side`; `SpanRoles` retired | all sets | none |
| **K6** Foundation and closes by part | root pin (both sites, §9.4 included), close floor, finals, template closes | all sets | none |
| **K7** Frame homes by part | `draw_part_homes` (= `_home_centre` on the part index, `draw_frame`'s redraw loop kept); `preludes` and `inventions` artefacts and their writer re-keyed, values unchanged; the engine stops reading `constants_rank` | all sets | artefact values proved equal |
| **K8** THE S2 REMOVAL COMMIT (ruled item 8) | deletes phi and the rank floors of the 3-rank frame data, `InnerRank` / `RegisterFrame.inner`, and the "inner seat" framing of `playability_inner_seat`; `R8_HAND_SPAN` STAYS in `constants_texture` (its one home) until KB3 writes `keyboard_3.yaml`, whose `hand_span` then becomes its home (no formation carries it before KB3). KEEPS what item 8 keeps, and keeps the kept tools running (§9.1 S43) | all sets | none; nothing in production reads what goes (`register_frame_draw.py:112-114` refuses a 3-row artefact); the kept tools' tests green |
| **K9** Output by part | names, header, checker names from labels (the trace legend keeps its bytes at keyboard_2); crossing order by body; the four §5.4 kinds (warnings, calibrated first; `unmarked_handoff` and `part_never_leads` moved to T1, §10.6 item 102); `pair_default` for the scoring-free callers; stereo, keyboard seat and staff layout by body; humaniser `melody: first_in_order`; the `.formation` sidecar; `tools/bob_sheet.py`; M011 output literals | all sets, performed pass | a `.formation` sidecar per piece; the new warnings over all sets (keyboards: none expected; X's sinfonia and 010 may warn: reported) |
| **K10** Imitative path by part, restated | `entry_rotation` emits owner turns from the `LeadSchedule`; the `lead:` genre block; entry, episode, exordium, seam and solver ORDER by part; follower one statement (A8); `is_woven`, its sibling and `plan_entries` off `voice_count`; `assert_voice_coverage` folded | all sets (I, X, R, CN, N2's invention) | none. A move on any set is a stop: the conversion was not faithful (As built: the emission and the `assert_voice_coverage` fold moved to T1, items 117-118; the `lead:` block optional, item 119; five rows restated, item 121; one Q1 read, 1622 files identical: the build plan's K10 note) |
| **K11** The periodic Form by part, restated | the gait's parts and seats from the formation (`gait/gait_parts.gait_parts`: the first part and the foundation) and `data/seat_targets/gait_2v.yaml` by owner selector (named by `gait.gait_parts.SEAT_TARGETS`), the drone through the same call; `GAIT_MELODY_TARGET_MIDI` / `FIGURATION_LOWER_TARGET_MIDI` deleted, `melody_skeleton`'s per-bar defaults replaced by the ruled ASSERT (every bar carries a register and a bass target; `planner_authority_specs.md` S17 item 5); A25 restated (the refusal unconditional); the dead gait code deleted (A34's branches, the development frame and span, `_seam_bass_position`; A3's gait half discharged); the `FigurationSpec.lead_voice` field moved to K12 (the gait is not its last reader); `tools/allgenres.py` skips the shelved presets (§10.6 items 132-139) | all sets (one Q1 read, predicted identical); the dances: no compose (shelved) | none; the five machinery tests, the witness inside them (three execute K11 code; the witnesses sit in `render_model_body` after its one `gait_parts` call, in `render_gait` and in the bass search, none in `gait_parts`), the surface tests running the skeleton's new assert and its must-reject, `gait_parts`' own tests (a duo_2 consort; a formation built past the loader with `tests/formed_scoring.with_foundation`), PLUS one Q1 read (all sets, performed pass) with the plan mirror and the chromatic probe (item 139) (As built 2026-09-30: witness 0 firings; Q1 identical on master `de4eef35e`, mirror and chromatic probe identical; the build plan's K11 note) |
| **W** Weave by part, restated | weave positions -> parts; the rest pass's position targets by part; station leads emit owner turns; stretto lead, follow and dwell read the schedule (restated at W: the parts from ONE resolver, `weave/weave_parts.py`, on `WeaveComplex.parts`; the stretto's parts by function, one rule for the station and the probe; every side, the episode table's seats, the support rotation and the rest pass by the parts' vertical order; the owner-turn emission and the schedule reads MOVE TO T1 (reading the planned stretto lead moves published 010); the test-only `place_stack` deleted; the arch gate through `register_dicts`; the episode memo keyed on what it reads; S10.6 items 140-147) | all sets (one Q1 read, performed pass; X's sinfonia, 010 and the CS sinfonias are the woven pieces), the plan mirror and the chromatic probe | none; the weave tests with the witnesses in (As built 2026-09-30: as decided, items 140-149; 12 witness lines at 10 sites, 0 firings over 18 weave test files and the Q1 compose; Q1 1633 identical + 3 files differing only by the checkout path inside 007's pre-existing refusal, exit lines identical, witnessed and after the strip and after the review's fixes; the plan mirror and the chromatic probe identical; the build plan's W note) |
| **WS** The stretto's sounding parts in the mix (ruled 2026-09-30: "Fix mix after W"; a mix move, no note) | the woven plan's stretto entries carry the parts the weave realised, read by the mix's lead timeline and its subject-statement exemption (designed at WS's start; §10.6 item 148) | every `.note` and `.mid`; every non-woven piece; CS `flute_harpsichord`'s mix (its flute never ducks) | published 010's `.human.mid` mix and its stretto `.trace` line (declared); the render to him (Bob cannot read a mix) (As built 2026-09-30: items 150-153; Q1 moved EXACTLY the declared files -- the `.human.mid` of 010, X's sinfonia and CS `recorder_trio`, the four woven `.trace` files by one `L2w Stretto` line each -- every `.note` and `.mid` identical; the plan mirror and the chromatic probe identical; the render of 010 delivered and APPROVED by his ear (2026-09-30: "WS_010_stretto_mix approved"); the build plan's WS note) |
| **K12** Close-out (restated by items 154-162) | `VoiceLayout`'s rank API deleted, every reader converted to part reads first (items 138, 155: the template close by `spec.octaves`' insertion order, the mix carrier by the threaded formation's first part, `build_header`'s score lines, the plain part reads, `a_textured`, `plan_census_candidates`; `PairScope.names` KEEPS its rank words through `voice_full(voice, present)`); `melody_skeleton` CONVERTED, the surface package KEPT (item 154, his ruling); the `instrumentation:` key path deleted, its readers first converted to `FormationBinding.single_line_stems` (item 158); `FigurationSpec.lead_voice` and `Scoring.preferences` deleted with their literals (items 156-157, the closed canons' writers licensed by name); `_DEFAULT_RANGE` from the default binding (item 159); the swap test and the muddy-bass floor MOVED TO T1 (item 162). Cut in two (item 161): K12a the conversions, witnessed; K12b the deletions | all sets (a CN move a hard stop); the plan mirror; the chromatic probe | K12a: none, every Q1 byte identical, `.brief` included. K12b: the 83 consort-less `.brief`s lose `instrumentation: null` (declared; no `surface: null` line moves); a grep finds no `VoiceLayout` API left (As built K12a 2026-09-30: 36 tagged lines (20 witnesses, their imports and `_DEFAULT_RANGE`), 0 firings over 203 test files, the plan mirror, the chromatic probe and Q1; Q1 1633 identical + 007's 3 path-only logs, witnessed and after the strip; the build plan's K12a note. As built K12b 2026-09-30: `lead_voice`, the `instrumentation:` key path, `preferences` and the `voice_layout` module deleted, the AST scans at 0 sites; Q1 against K12a: 1550 identical, exactly the 83 declared `.brief` files each lose only `instrumentation: null` (A 4, AA 25, I 3, K 21, N2 5, R 25), 007's 3 path-only logs; the plan mirror and the chromatic probe identical; the build plan's K12b note) |
| **WS2** The imitative stretto's sounding parts in the mix (ruled 2026-09-30, item 163; a mix move, no note) | the block path's planned strettos (`stretto`, `mirror_stretto`) name their lead and companion as `EntrySpec.sounding_parts`, written where the body is realised (`entry_renderer.rendered_strettos`, beside WS's `sounded_strettos`), from the one seating rule `common.imitative_parts.entry_parts`; the subject-statement exemption spans each entry's SOUNDING window (`common/entry_window.entry_window`, read by the renderer, the checker's span grid and the mix), on both paths (items 164-168) | every `.note`, `.mid`, `.ly`, `.mxl`, `.trace`, `.brief`, `.formation`; every consort-less piece (no mix); CS `flute_harpsichord` (its answering flute never ducks) | the `.human.mid` of the 13 consort pieces of item 166 -- the answering part's ride, velocity and played length inside its entry's window: published 004, 005 and 010, X's duetto and sinfonia, the CS `clavichord`, `florence`, `flute_cello`, `organ`, `piano`, `recorder_duo` and `violin_isolation` duetti and CS `recorder_trio`; the renders to him (Bob cannot read a mix) (As built 2026-09-30: as decided, items 164-168; the spec review `wf_69e7ad4e-89c` corrected the moves from 11 files in CC7 alone to 13 in the role (ride, velocity, played length) and moved the seating rule to `common.imitative_parts.entry_parts`, read by the two attests too; Q1 (his, `D:\q1\ws2` against `D:\q1\k12b`): exactly the 13 declared `.human.mid` differ, 1623 files identical, every differing event on its declared channel inside its declared window; the published `.note`s identical; the plan mirror and the chromatic probe identical; the renders of the CS flute_cello duetto and of 010 delivered; the build plan's WS2 note) |
| **M1** FIGURE MEMORY's planning architecture, LANDED AS **M1-S** (ruled note-move; designed in `figure_memory.md`, critiqued twice, items 169-196; Bob refused attempt 1's carried statement and he answered "Land without the carry", item 197) | the line plan: ONE plan object keyed by part (`GaitVariant.line_plan`) and its door; fill 1, the runner, in TODAY's mode -- the rotation on the 2026-08-05 member, or on `leaping_bass_2v` the ear-approved voice-led entry, now planned inside fill 1 (`planner/spun_runner_entry.py` over `planner/figure_entry_plan.py`) and recorded on the window's `RunnerPlan`, the notes built by today's `realizer/spun_bar.py`; fill 2, the principal second voice planned at plan time: G, today's greedy line with three declared changes (A1 on the planned seat, the natural seam, the seeded veto), and L, an exact Viterbi that departs from G only to cure `metric_parallels` members on the sounding surface and never adds a fault instance G lacks (decision 5 at span scale; item 190 'parallels only'); pedal notes out of view, nothing given way at a planned pedal (ruled 2026-09-28); the render EMITS the plan (no spun renderer reads a realised note; no render-twice judge); the plan trace; `echo` a reported plan mark; the plan mirror (`lines` stage); the reporter. Deleted: today's spun render path, the companion thread, S1.5a/S1.5b's tools and data, `composition_model/device_schedule_entry.py`, `GaitVariant.figure_entries`. NOT built: the carried statement (LINE / CHORALE, `figure_carry`, `opening_members`) -- stage M1c below. M1.0 committed the Bach numbers (`a5e871daa`, `24de3ac8b`) | I, R, X, CN, CS, C, V, N2's invention, B's non-spun bundles, every `.brief` and `.formation`, the chromatic probe; every spun `.note` but the eight below | 8 of the 55 spun `.note` move against the base: D_7 (A1's planned seat), F_1007, Bb_1010, F_1014, F_1015, Eb_1016, C_1018 and Bb_1021 (L's cures), with their `.mid`, `.human.mid`, `.ly`, `.mxl`; every spun `.trace` gains the plan's lines; the plan mirror gains its `lines` stage line. Proof: the M1-S tree composes the spun set byte-identical (`.note`, `.mid`) to the reporter's side layer a3l (`m1/m1_1/r33b_a3l`), `.trace` identical after the deleted `LINE` word, the non-spun composes identical to the base (`output/nvoice_parts/m1/m1s/`). Bob: the 8 moved pieces beside their BEFORE, blind, same prompt (16 reads); Chaz; Q1 run by the session under his /goal delegation (item 199); 006's republish is his call. E011 does not bind. `every_part_turn` stays `report` (As built: `figure_memory.md` header, S6 "As built", S8) |
| **M1h** The held support's quality want (ruled item 188, 'Right after M1') | the held support's ranker (`spun_support.support_ordered`, its per-onset order under the line kernel since M1; `spun_gesture._strong_beat_support` before it, deleted at M1) takes the window's owed quality tones, which S1.1b says every spun Form applies and which M1 restates inert (an empty want) so each moved note keeps one cause. Designed at its start (its prediction from the plan mirror) | every non-spun set; every spun piece with no held-support window whose want is non-empty | the held-support windows' notes, named at its start; its own Q1 read (BEFORE = M1's AFTER); Bob beside M1's pieces; his re-audition (As built 2026-10-01: the held support wants the window's quality tones its planned figure does not sound, shrinking as it states them -- the peer's and the suspension's rule, read from their one home `spun_request.unstated_quality`; the held support's own state `spun_support.SupportState`, `HeldState` now the leaping bass's and the suspension's; the leaping bass's full set, L and the held prefix unchanged. LANDED BYTE-INERT, a unification (S1.1b's precedent): predicted from the plan mirror, no Q1 held-support window has a non-empty want (30 held windows of 1,615, the figure sounding every quality tone there), and beyond Q1 1,095 plans give 2 non-empty wants and 0 moved notes; nothing moved, so nothing for Bob to hear; Q1 and the gate as run: `figure_memory.md` S8.6) |
| **M2** TOCCATA MIGRATION BAN (ruled note-move; the praeludium's since the 2026-09-29 rename; ruled FORBID again 2026-10-01, "Forbid (09-28 stands)", item 198) | a contract that forbids migration drops `migration` from the break plan's KEPT events at the draw and keeps it on the plan's `dropped` with why; the member choice is unchanged. *(As built 2026-10-01, design `output/nvoice_parts/m2/design.md`: the predicate `device_schedule_contract.admits_migration` (the migration only -- the carrier swap stays `swap_period`'s, a foundation D.solo is not governed); the keep step in `planner/break_plan.draw_break_plan`, whose pool and member draw are untouched, so the MEMBER stream is unchanged; `BreakPlan.dropped`; the owner schedule refuses a run under such a contract. NOT "no other stream moves": six plan paths read the owner turns a migration set, measured (the design's S3.4): the voice-led entry programme across the closed gap, fill 2's principal around the moved runner, the register trajectory, the organ cell draw's seatability, the close's floor, the span ordinal a pedal span reads. The D003 repair rides with it: every dropped kind is traced with its reason through one formatter, `dropped_clause`, on the BREAK node and the `L2b` line, and the D.trade header no longer claims a hand-over under a contract that swaps no carrier.)* | every set but the migrating praeludia; the swap dialogue and the arch byte-identical in notes by construction | the prediction (`output/nvoice_parts/m2/prediction.json`, re-taken identical at M2's start on `be684e121`): Q1 G_4, D_7, G_8 move (N2, T5, K, L, T); D/23 organ; 32 of praeludium 1-90 organ in four classes; `.trace`-only on every praeludium (the D.trade header) and every piece whose member draws an unbuilt kind (prelude F_10). Gate (RAN 2026-10-01): gate_m2 PASS on Q1 and both 1-90 sweeps; E010 0 errors on every read piece; Bob on 8 pieces, 17 reads, each beside its M2-start BEFORE -- one introduced class (same-chord bar replays, C/14, C/43), ruled Bach's by him (item 204); Chaz by the six paths; AFTER renders of G_4, D_7, G_8 and D/23 for his asynchronous veto (the mix moves). E011 does not bind (his ruling: moved pieces measured, Bob gates). #0527's toccata errors named as they stand after #0527 lands (G/1, G/20 before it; F/10 after) |
| **BR** Breath pauses for the spun genres (NEW 2026-10-01: his note "All of them lack breath pauses, like inventions", ranked first, item 205; his rulings R-1..R-8, items 206-213) | the PHRASE BREATH, a plan event placed before fill 1: the phrase ends the plan states, walked in TIME at the brief's tempo (30 s of motion, then the first suitable phrase end, a comma within 10 s preferred), in three tiers (comma, thinning comma, plain); fill 1 builds the runner's approach, landing and release at source and fill 2 lands with it (designed in `output/nvoice_parts/br/design.md`, critiqued twice). Two commits: **BR.0** the placement, planned and traced only (`L2br`), no note moves; **BR.1** the notes. L028 gains its second sanctioned crossing (item 214); D017's sentence is BR.1's | BR.0: every `.note`, `.mid` and non-spun file; BR.1: every non-spun set, the inventions | BR.0: the spun `.trace` files gain the `L2br` lines (the arch's flat, the device walk's tree nodes), the placement re-taken exactly against the registered `prediction.json`. BR.1: the breath zones the prediction names; E010; Bob (14 reads, the arch separable: a refusal leaves the arch unbreathed and goes to him); Chaz; renders. E011 does not bind (listener-named). (As built BR.0 2026-10-01: item 216; BR.1's D017 sentence and gesture assert: items 217-218; BR.1b, the comma on one seat, the arch one arc and the review fixes: items 219-221) |
| **M1w** The second voice's weak-beat choices (NEW 2026-10-01: his option (a), item 197; beyond 2026-09-30's 'Parallels only', item 190) | the principal's weak-beat choices REDESIGNED on the planned line (fill 2), past L's parallels-only cure -- the faults Bob named in attempt 1 that the class cure does not reach. Design-first (E001): designed and critiqued at its start, from Bob's refusal of attempt 1 and `figure_memory.md` S12's analysis (L's weak row, A.0 R37, among it). It touches neither the runner nor fill 1 | every non-spun set; the runner of every spun piece | the spun pieces whose principal weak-beat notes move, named at its start; its own Q1 read (BEFORE = M2's AFTER, re-based to BR.1's AFTER); Bob spot-checks (`design_c3.md` S14); his re-audition (Built 2026-10-01 on `s/m1w`, design of record `output/nvoice_parts/m1w/design_c3.md` over `design_c.md`: LIVE: fill 2's dialogue peer (the arches, the preludes, B_006) SOLVED once per span -- exact, lexicographic over a skeleton (pinned / change / strong onsets) and its fill (R1-R4), chains of known successors last-first, the class at every grid point, the apex cap, BR's veto hard, no second-voice onset over a breath's approach finer than the approach; G walks the solved note, L protects relative to it (`figure_memory.md` S4.2 "M1w", S4.3); item 205's rhythm notes: the peer's thresholds keyed by the figure currency (`peer_rhythm_grammar.md` S6). BUILT, NOT ENABLED: the praeludium's drawn bass (a hull of 3 Bach keyboard-prelude bass models per piece) -- Bob refused both blind preview reads (D_7, G_4: a bar-by-bar patchwork of three models' rhythms, contours re-fitted into see-saws), so under `design_c3.md` S14's separability rule EVERY praeludium kept BWV 850's every-beat bass, the machinery tested, unstamped, for its own redesign. LIVE since 2026-10-02 as design C (`output/nvoice_parts/bass/design_c.md`): one hull model per run of leaping-bass bars (his ruling: acceptable against the quote gate, its units out of Bach's order), its slower units, the previous bar's rhythm restated at the model's own rate (stream 757), and the bass solve's `seesaw` tier (`spun_line_rock.rock_step`), stamped by `device_schedule_stamps` after the peer grammar on every 2/4, 3/4 and 4/4 praeludium (6/8 keeps 850's: under the floor). Q1 moved only C_2, F_5, G_4, D_1's bass tracks, 0 errors; Bob, blind, preferred it to 850's strike on D_7, G_4, D_1 by a wide/clear margin) |
| **M1c** FIGURE MEMORY, the carried statement (NEW 2026-10-01: his option (a), item 197). **LANDED 2026-10-02 as LINE only** (`figure_memory.md` S3.0): LINE on the prelude and the praeludium, a0 deleted, the breath pins read b0; CHORALE built with his widened licence and REFUSED by Bob on the arch (A.0 R41, R42), the arch on `rotation`; `figure_entry` stays (it selects the voice-led row) | the runner carries its statement from bar to bar ON TOP OF M1w's second voice: LINE on the praeludium and the prelude, generalising the ear-approved entry programme; CHORALE on the arch (item 169); the preset keys `figure_carry` and `opening_members` replace `figure_entry`; `figure_memory.md` S3.1-S3.3 and A.0 R13-R19, R31, R32 are its design record. Restarts from the preserved attempt, `refs/snapshots/m1-carry-attempt1` (`7ce224cc`), and S12's analysis of Bob's refusal (attempt 2 CLOSED, not built); re-designed and critiqued at its start before any build | I, R, X, CN, CS, C, V, N2's invention, every non-spun set | every spun compose may move (its prediction from the reporter's carry layers, re-run on M1w's AFTER); its own Q1 read (BEFORE = M1w's AFTER); Bob on the moved pieces beside the BEFORE; his re-audition (ruling item 3) |
| **M1p** The one-statement preludes read as a shape (his D1, 2026-09-30, 'Stage it as M1p'; item 191; after M1c, whose CHORALE it needs, item 197). **CLOSED 2026-10-06 at its design stop, nothing built (his ruling "Stop M1p"; `figure_memory.md` S3.6):** his arch answer (i) kept the arch on `rotation`; his route, LINE + a perfect fifth, was critiqued before any build -- the literal cell opened on its fifth outlines the chord a fifth higher (the dominant over the tonic: the upper part drops the third in an estimated 32 of 49 fifth bars; on record at `praeludium_figure_entry.md` S6 and #0415's C/18), and CHORALE has no freedom on a one-statement window. CHORALE, unused, is DELETED | the prelude's one-statement pieces (all eight N2 preludes, 006, 20 of Q1's 22 prelude pieces) take CHORALE and may open on the third or a PERFECT fifth under #0415's owed conditions: the pinned peer's root-first key at a fifth opening (built here, never inert in M1), the seeded barline veto (M1's), no fifth after a fifth, never a diminished or augmented fifth. Revises item 169 for those pieces and bends 07-13 there. Designed at its start (`figure_memory.md` S3.6 holds its scope, conditions and open issues; D2 and the praeludium's `perfect_fifth` are asked there) | the arches, the praeludia, F_14 and Bb_22, every non-spun set | the one-statement preludes and 006; its own Q1 read (BEFORE = M1c's AFTER); Bob beside M1c's pieces (he will have heard the arch's chorale in M1c); his re-audition |
| **M3** Imitative seats price metric parallels (ruled; the owner the ruling asked for) | the invention, subject and episode seats price the class THROUGH SPAN-LEVEL PLANNING, as M1 does -- never the seat-local safety-prefix trade Bob refused (`metric_parallels.md` C2 attempt 1); never moving a planned pedal. Designed at M3's start (`output/nvoice_parts/m3/design.md`, critiqued twice), cut in five: **M3.0** Bach by region, the Q1 set DA and the metric class as a public record (`metric_members`), no note moves (landed `1870f06cc`); **M3a** the episodes realised at PLAN time, unchanged (`planner.episode_cascades`, the door `FormalPlan.episode_lines`, the emitter and its tripwire), byte-identical on Q1; **the census**, a permissive screen of one-note carrier cures on M3a's substrate; **M3b** the episode seat's pricing, its unit decided at its own design stop on the census -- STOPPED there 2026-10-02 (overnight): the carrier's per-note unit is refuted under `prefix` and `root`, and the slot-shape unit (any certified shape x rotation per carrier slot, support fixed) was built and cured 1 class member of 70 on C/1000 plus one piece per genre and key, neither of Bob's named C/1000 sites (bar 5 cures only by a lurch into the next downbeat; bar 20 beat 3's slots are root-pinned). Cause upstream: both lines state the slot root at the head. Not landed (branch `s/m3b-shape` deleted 2026-10-05); his answer on the head rule was YES, and it became **M3b'** (the head rule, his YES) built to its protections and STOPPED 2026-10-02 (0 cures of 67; `output/nvoice_parts/m3/m3b_prime/STOP.md`); **Q4** (his YES 2026-10-02: the certified carriers' candidates chosen JOINTLY over the episode, reading the class, on M3b's judge -- lane D from 2026-10-02 night) built on `s/q4` and STOPPED at Bob the same night: lane C's handful composes error-clean, 10 of 63 members cured, notes moved 1.1%, C/1000 bar 5 cured and preferred by Bob, but G preferred in D/37 (a 6/4 and a three-times-struck pitch in reps after the re-chosen one, which the judge did not read -- a build defect) and Dm/1004 (a consonant dead beat: G's own ranking guards flow, nothing in the judge does); his ruling (A) ONCE -- every moved rep judged, a choice admitted only where `rank_seated`'s realised objective is no lower -- cured 0 (every alternative scores lower than G's own first, so all 9 pieces came back byte-identical and bar 5's cure went with them): **Q4 WITHDRAWN for good 2026-10-02 night; the class stays a priced warning (W4)**; branches `s/q4` and `s/m3b-prime` deleted; record `output/nvoice_parts/m3/q4/` (STOP.md, design.md); **M3c** the subject library and the entry-internal members (his YES): **M3c.1** (2026-10-02 overnight) the library's countersubject choice re-priced for the class -- among the countersubjects of the same unit, rung, prize status and distances, no less lively, the fewest-arrival one is kept (`subject_dcp_result_rank._repriced`, `subject_dcp_class`); re-swept and promoted on the 1-bar and 2-bar line frames and the 1-bar invertible frame against a tier-off control that reproduced them exactly; subject order unchanged; class-carrying rows 67 to 38, 128 to 64, 99 to 89; only pieces drawing a re-priced row move (`output/nvoice_parts/m3/m3c/`); **M3c.2** (landed `1f97f0e11`) the CP-SAT countersubject fill prices the class lexicographically (`counterpoint/law_metric_class.py`, `counterpoint/solve_class.py`), the 1-bar invertible frame re-swept, the duetti re-drawn (the 2-bar invertible frame stays -- it is the closed canons' frame); **M3c.3** (his (A), landed `bce7b0e43`) in-mode development entries restate the row's stored alterations, the leading-note gate widened, the 1-bar invertible frame re-swept; the treatment lines were not built (wontfix, his ruling 2026-10-06). **M3 CLOSED 2026-10-06 (his (a)):** the entry seat and the subject library price the class; the EPISODE seat does not -- the wall is G's own ranking, which outranks every class-cured alternative (Q4 (A)), and the head rule upstream of it cured none (M3b'), so per the structural-wall rule no further design is made; episode members stay a reported, unpriced `metric_parallels` warning. The M3b, M3b', Q4 and M3c records (`serenda-wt\m3`) went in the 2026-10-05 purge; this row and the 2026-10-02 log entries are the record | N2's preludes, toccatas and arches; C, V; CN (a canon move is a hard stop: canons are closed, and their only link to the episode solver, `canon/canon_bass.py` against a `FrozenNeighbour`, is the kept `solver_path`) | I, R, X, CS and the duetto may move (the stage's prediction names which); B: 003, 004, 005, 010 (007 if republished) may move (his call); N2's approved invention C/1000 moves: Bob (same-prompt control), then the render to him (asynchronous). E011 does not bind (his ruling, `metric_parallels.md:547-551`) |
| **A3b** Two parts running at once (ruled note-move) | `co_owner` live, cause `swell`; the derived-cell co-runner family; its `PRINCIPAL_BY_FAMILY` row, root-pin and dispatch entries; the fusion veto in the co-runner's family; the `archive/swell-lift` carry-over harvested, then the tag, `serenda-wt\_archive\swell-lift` and the empty `serenda-wt\swell-a3b` worktree and branch deleted | every piece without a swell | swell pieces move (published 006 among them, his call). Bob SPOT-CHECKS (006, C_9, Eb_7, Eb_23, Bb_1; process weight 2026-10-01), asked the co-run's ear contract (§4.6); census "shared bars" on our output as a diagnostic, never a target |
| **M4** Distinct-body policy on the imitative and woven paths (the parts ruling item 3: distinct bodies cross freely; L004) | the soft crossing cost removed and the knots ungated for distinct pairs (A1, A2, A4, A5, S64); the fusion and collision VETOES in their place (hard, never weighted) | N2, P, A, AA, S, C, V, CN (canon callers keep today's behaviour, as S92 and A3 do; a CN move is a hard stop), every keyboard set | X's sinfonia, 010, and the CS pieces on `flute_harpsichord`, `recorder_trio` or a duo consort may move (the prediction names which): reported with Bob's read of each. E011 does not bind (§10.6 item 17). Before 010 is moved in `publish/`, he is told (his call) (From K10, item 121: restricting S65-S68/A36, A6, S63 and S73 to one body) |
| **T1** New-formation capabilities, dark | the `rotation` law over `lead_events`; `next_lead`; tenure-drawn turns; `every_part_turn` and marks hard for new formations; `principal_of` / `partner_side` over windows; secondaries by part; the per-station role plan and its #0113 check; the weave window reading drawn homes; the fusion and collision vetoes in the weave search; `PresenceRest`; the new owner causes; `stretto` as a co-run cause; S2.3's backed-off table type re-keyed; the progression planner's sounding-part key | all sets (no existing plan has a home group or a PresenceRest) | plan-only census over trio seeds 1-24: every part seated, the guarantee holds or refuses by name. Revert if any existing piece moves (From K10, items 117-118: the `entry_rotation` emission and its causes `entry` / `episode`, item 39's mix precedence, `assert_voice_coverage` as the emitter's hard post-condition, the report tool's imitative proof) (From K12, item 162: the swap test as a full COMPOSE twin, M011's method, with the muddy-bass floor made an instrument range -- a ruled note-move -- and the shared-body exordium frame decided with the twin) (From W, items 140 and 144: the station leads' owner turns; a stretto's lead, follower and dwell from the per-station role plan -- a planned stretto whose lead is not the foundation is then realised on its planned parts, which MOVES any piece where that happens (published 010's bar 20 at W's reading): a ruled move, the one named exception to this row's revert clause, Bob then him; S48's gather seats and S74's home group with the drawn homes; the weave's home order, item 142) |
| **T2** Trio sonata, dark | `trio_sonata.yaml` (formation and genre); `flute_pair_cello.yaml` + its temperament certificate; the woven trio composed | all sets | the census ruler on 6 seeds beside Bach 1039/1079 (inversion, unison, fused bars, turns per part, marks, rests): a diagnostic, never a target. Nothing is auditioned *(As built 2026-10-02, data only: genre `trio_sonata` (rotation law), consort `flute_pair_cello` CERTIFIED, ruler `tools/t2_trio_ruler.py`; seeds 1-6 compose, 0 errors, no fusion/collision under M4 veto; trebles inverted 14-40% (Bach 31.9%), crossings 5.9-11.7/10 bars (Bach 4.4); the woven stretto still ignores the planned lead (F2/O1) and treble II takes the inner-voice episode share -- T1d.2 stays owed. Record `output/nvoice_parts/t2/T2.md`.)* |
| **T3** Trio sonata, audible | the woven trio's pieces, error-clean, rendered to `d:\downloads\serenda\` | — | Bob with `formation: track 0 flute (player 1) · track 1 flute (player 2) · track 2 cello (player 3)`, asked the rubric's questions (every part a real turn; each line out of each crossing still itself; nothing noodling). Then the render to him for timbre (two same-family flutes), an asynchronous veto. **HARD STOP** if Bob refuses on noodling or material (§7.1) *(2026-10-03: HARD STOP at Bob -- seeds 1-6 error-clean, one per key refused on MATERIAL (the flutes collide on the subject/countersubject pairing) and NOODLING, no interior cadence in any; nothing delivered. His ruling 2026-10-06: the next listen comes after his countersubject re-sweep is promoted AND the noodling / Fortspinnung work lands on the woven genres -- Bob first, then him.)* |
| **KB3** Keyboard N=3. **DARK CODE DELETED 2026-10-07** (his answer 8, survey S4: the owner rotation, the yield and secondary seats, the joint secondary nodes and companion ledger rows, the 3v preset, `harpsichord3_free` and the prelude's keyboard_3 entries; kept as live paths: `register_rank_bounds`, `register_frame_floors`, `register_companion_floors` and the 3-row frame loader, `rotation_law`'s starved and look-ahead rungs, which trio_sonata and organ_trio run). **WONTFIX 2026-10-06 (his ruling):** KB3.8a.4 failed twice at one wall (2026-10-02 the leash, 2026-10-03 the per-span home: 1 plan of 23 passes the register DP even unleashed) -- the runner's compass seats its figure at one octave on most bars, so no octave choice frees the rows the bound needs. Its dark stages (KB3.1-KB3.8b, `f4519f536`..`37f8bda2f`) are on master; KB3.4 admits three voices from the consort, but no shipped piece binds `harpsichord3_free` | `keyboard_3.yaml` + consort `harpsichord3_free`; the prelude genre's `voice_counts: [2, 3]` and per-formation texture; `axes.md` §6/§8 and `vocabulary.md` §4 amended (§2.5); hand-free middle; `hand_of` and `body_reach` live; R7(b) floors re-derived (§6.3); the S2.10 / S2.12-node harvest and the S2.8/S2.9/S2.11/S2.13 re-keyings | all sets (the canons on `harpsichord3` untouched) | dark plan check on seeds 1-24 (turns per part, marks), then Bob ("does every part take a real turn?") |
| **O** Organ trio | `organ_trio.yaml`; an instrument with `manual_1`, `manual_2`, `pedal` (a pedal compass authored); two_manual frames promoted after the position re-read (As built, O.0 dark 2026-10-02: the instrument `organ_two_manual` -- manuals C..c''' [36, 84], planning floor 48; pedal C..d' [36, 62], monophonic -- the census re-read, the strict scope as data, the promote tool and `part_homes/two_manual.yaml`, the `mined` branch of `part_home_draw` (homes and gap), `organ_trio.yaml` loaded by name only; Q1 byte-identical. O.1, the audible trio, waits on T2: `output/nvoice_parts/o/design.md`) | all sets | the ruler beside two_manual; Bob; the render to him (three pans on one organ), an asynchronous veto |
| **R4** Four-recorder consort | `consort_4.yaml`, `recorder_quartet.yaml` + certificate; the four-body pan; a genre that carries four parts off the keyboard | all sets | **BUILT 2026-10-02 night** (under the delegation): the four-body pan (S4, `mix.consort_stereo`), `consort_4` (centre homes, for lane D2's woven `fugue4`), `recorder_quartet` over a great bass in C (§10.6 item 6) and its certificate (CERTIFIED, the great bass's extended keys 48-59 included). Composes with `--consort recorder_quartet` once `fugue4` lands; then Bob, and the render to him |
| **KB4** Keyboard N=4. **WONTFIX 2026-10-06 (his ruling, with KB3):** four voices on the keyboard are the woven `fugue4`'s (one or two harpsichords) | `keyboard_4.yaml` + `harpsichord4_free`; the `keyboard_4v` frame promoted from trusted4; PV §6's N=4 code | all sets | as KB3 |

### 10.3 Why this order

- K0-K12 and W are note-identical, so the WHOLE approved N=2 set is restated before anything moves: the spun
  preludes, the arches, the invention and the weave (the dances by their machinery tests). That is the ruling's
  letter: figure memory comes "after the note-identical N=2 restatement".
- Every rank-bound site is converted inside K0-W (§9), and the rank API is deleted at K12, before the first new
  formation. There is no later "S5".
- The restatement is cut into small stages so a byte break is localised to a handful of sites, and each stage's
  witness proves it before its one compose.
- Each ruled note-move (M1, M1h, M2, M1w, M1c, M1p, M3, A3b, M4) is its own stage. A moved note is always
  attributed to one cause.
- After Bob refused M1's carried statement, he answered "Land without the carry" (2026-10-01, item 197): M1 lands
  as M1-S (the planning architecture and L's parallels cure on today's figure); then M1h (his item 188, unchanged),
  M2 (item 198), M1w (the second voice's weak-beat choices) and M1c (the carry, on top of M1w); M1p follows M1c
  because it needs CHORALE. The lane order: M1 -> M1h -> M2 -> M1w -> M1c -> M1p -> M3 -> A3b -> M4 -> T1.
  (2026-10-06: M1p and M3 closed, CHORALE deleted.)
- A3b precedes T1, so A3b is the first time two parts run at once (ruled). `stretto` co-runs come after it.
- M4 precedes T1: the trio needs distinct-body crossing free on the imitative and woven paths.
- The trio (T1-T3) comes before keyboard N=3: the first new formation is the trio sonata (ruled).
- **Justified size.** About 25 stages is heavy. The weight is the preservation rule: an approved piece may move
  only in a ruled stage, and a large restatement stage cannot localise a break.

### 10.4 Owners of the loose ends

| Loose end | Owner |
|---|---|
| #0415 (a returning root replays its bar; closed `wontfix`, kept as his call) | M1, then M1p. Figure memory is the carry #0415 lacked; its reopen condition's substance (a second voice planned against the runner, vetoing the barline fifths) is M1's, and M1p is the re-run it names (item 191). Each reports the replay count with `tools/research/probe_bar_repeats.py` (extended to the arch) before and after. Reopening the finding is his call |
| The invention, subject and episode seats pricing metric parallels (ruled, no owner) | M3, CLOSED 2026-10-06: the entry seat prices the class (`entry_planner_build.py`) and M3c the subject library (M3c.1-M3c.3, landed); the episode seat does NOT -- M3b, M3b' (the head rule) and Q4 each stopped and Q4 was withdrawn for good 2026-10-02, so episode members stay a reported, unpriced warning (S10.2's M3 row) |
| The ENTRY-INTERNAL class members (SQ's 102 of 757: 45 the frozen rows' own, 39 from development entries sounding bare degrees the grid spells (#0462), 9 on compose-time treatment lines, 9 unread) | M3c, CLOSED (2026-10-06): the rows' own members by M3c.1's re-priced choice where an equal draw exists and M3c.2's lexicographic CP-SAT fill (both landed); the spelling split (39) by M3c.3 (his (A), landed `bce7b0e43`). The 9 on compose-time treatment lines and the 9 unread: **wontfix** (his ruling 2026-10-06, "drop the treatment lines and unread nine") -- they stay reported warnings |
| Bar 20's root-on-root heads in invention C/1000 (Bob's "an octave on every beat": three of his four are held pairs outside the class, the BWV 779 device run at a half-bar harmony) | his OQ3; by default "parallels only" (item 190's reading, M3 D19): no owner, none fixed |
| The WOVEN sinfonias' episode seats (126 of SQ's 757 members; the weaver is first-fit, with no cost function, so there is no G to depart from) | his OQ4; by default a stage after T1 that builds the weave search's vetoes, designed at its start (M3 design S9 item 2, D7) |
| The beat-parallels simulator (`serenda-wt\_archive\beat-parallels\`) | M1: its measuring half harvested into the M1 reporter (`figure_memory.md` S7.2), its Bach weak-attack numbers re-measured into M1.0's `weak_attacks.yaml`; the archive deleted when M1 lands, only after that artefact reproduces its report |
| `archive/swell-lift` tag, `serenda-wt\_archive\swell-lift`, and the empty `serenda-wt\swell-a3b` worktree / `s/swell-a3b` | A3b; deleted when A3b lands (the worktree holds no commit past `6c5aea948`) |
| S2.3's uncommitted work in `serenda-wt\nvoice-s1` | its generic type (`domain_texture_grammar.py`, its two loaders and their tests, and its `artefact_gates` / `constants_texture` edits as a diff) was COPIED on 2026-09-28 into this lane's worktree, `output/nvoice_parts/harvest/s2_3/` (gitignored: this worktree is kept until T1 harvests it); its rank-keyed tables and other edits are dropped. The `nvoice-s1` worktree and its branch are pruned when the operator closes the paused "Continue S2" session |
| The fates of every S2 item | `nvoice_parts_build.md` §5 |
| `s2_plan.md` (the paused session's S2 build plan, the only specification of the harvested S2.4 and S2.8-S2.14 items) | HARVESTED: committed at P0 as the record `docs/Tier3_Design/prelude_voices_s2_plan.md`, so no stage depends on a gitignored copy |
| `_archive\cello-c2` | DELETED 2026-10-05, when cello C4 was shelved (`cello_prelude_passage.md` §13.3) |
| The humaniser rubato fault and the worktree edit guard | `workflow/todo.md`, as ruled ("todos for later"). Not taken here |
| The every-part REPORT on the pre-core genres | K2 reports (a tool) |
| The organ pedal actuator | O (authored at O.0: `data/instruments/organ_two_manual.yaml`) |
| Keyboard N=3 homes under the floor | KB3 (the Q4 floor exception, ruled) |
| The voice-count ruling's owed items (subject library frames per N; an invention + sinfonia merge admitting [2, 3]) | KB3 writes the ruling into Tier-1; the two items are design work named in §12 item 17, owner: the first stage that needs a second count on an imitative genre |
| The `cross` mark's mechanism | T1's design (§12 item 16) |
| Published 007's `.brief` naming the renamed `sinfonia_trio` | the operator's `publish/`; reported at P1 |

### 10.5 Coordination with other active work

- **The D/37 lane** (`serenda-wt\_prompts\continue_duetto_d37.md`) works on the same episode carrier band M3b prices. Q1's set DA composes D/37 at every M3 gate (M3.0 and M3a move it by no note); whichever of the two lands second re-takes its BEFORE on the other's tip. May M3b move D/37 at all is his OQ2 (M3 design S3.10, D20). [2026-10-06: moot -- the episode seat's pricing was withdrawn (S10.2's M3 row), so M3 moves no D/37 episode.]
- **#0527** (tail roots): committed on its branch as `0a03bbd4e` (47 files) plus uncommitted edits; awaiting his
  commit approval. Its files overlap this core's stages: K2 (`composition_model/device_schedule_model.py`, its owner
  call moved under `plan_body_roots`; `device_schedule_break.py`; `device_schedule_device_isa.py`), K3
  (`realizer/spun_request.py`, `spun_gesture.py`, `spun_support.py`, `seam_carry.py`), K5
  (`realizer/spun_leapbass.py`), T1 (`planner/progression_planner.py`, §7 branch 9), the witnesses and kept tools
  (`tools/research/nvoice_plan_blocks.py`), and this lane's docs (`prelude_voices.md`). It moves approved N=2 preludes and
  toccatas and published 006. **#0527 lands (or is dropped) before K2**; P1's baselines and set B are then re-taken.
- **Cello C4 was SHELVED 2026-10-05** (`cello_prelude_passage.md` §13.3), so no cello change is pending. Set C's
  baseline is re-taken only if a later cello stage lands. This lane never moves C or V.
- **The cello-bow lane** (Philharmonia, worktree `cello-philharmonia`) edits `data/consorts/flute_cello.yaml`,
  `violin_cello.yaml` and `data/consorts/_readme.md` (K0's consort edits overlap them), `docs/Tier4_Specs/render_mix.md`
  (K3 edits its §4.1) and `docs/Tier3_Design/cello_prelude_passage.md` (this core leaves its read protocol alone,
  §8.3), plus `data/genres/cello_prelude.yaml`, `exordium/exordium_perf.py`,
  `playability/playability_string_geometry.py` and `mix/instrument_mix.py` (not edited here). Before K0 and K9: land after it where the files overlap; re-run C and V
  after the rebase.
- A content conflict in the same function with any of these is a stop: coordinate, never force.

### 10.6 Decisions and owed rulings

The operator delegated this lane's decisions on 2026-09-28 ("make sensible decisions yourself; if you need musical
opinion, ask Bob"). Each item below is either DECIDED under that delegation, with its reason (he may overrule any),
or left for him because only his ear or his ruling can settle it.

| # | Question | Disposition |
|---|---|---|
| 1 | Harden `every_part_turn` and the marks on the pre-core N=2 genres? | **Decided: no, report.** Hardening moves approved pieces he passed by ear with the lower hand's short turns. One rule, stated in `bob.md` too: on a two-part piece on ONE player, Bob's "a part never leads" IS a listener naming it; it releases the piece (no refusal), and Chaz carries it to the operator as an owed ear question in the stage log (harden the guarantee there?), not a fix item. A pre-core genre composed on a two-PLAYER consort (e.g. `--consort recorder_duo`) is outside that exemption: there the check refuses |
| 2 | Does the guarantee bind the toccata after M2? | **Decided: no, report.** Its contract (a fixed leaping bass) is its identity; the migration ruling's own principle is that the contract wins. After M2 its lower part takes the figure only in a foundation D.solo (seeds 75 and 86 of 1-90; item 201) |
| 3 | Convert the keyboard homes and seat targets to compass positions (the M011 swap test on keyboards)? | **Decided: no.** It moves organ, piano and clavichord pieces, published 006 among them, with no ruling and no fault named; the keyboards stay on the swap test's allow-list, with the reason (§3.3) |
| 4 | The dances: rotate their lead? | **Moot:** the dances are shelved |
| 5 | The four-body pan | **Decided:** -0.6, +0.6, -0.2, +0.2 in formation order (§8.1), delivered at R4 for his asynchronous veto (pan is outside Bob) *(Built at R4, 2026-10-02 night: `mix.consort_stereo`, S4)* |
| 6 | The recorder bass floor (Bob wants about MIDI 43-50; `recorder_bass` bottoms at 53) | **Decided at R4 (2026-10-02 night, under the operator's delegation, relayed by the summary session):** a great bass recorder in C, bottom C3 = 48, compass [48, 71] (`data/instruments/recorder_great_bass.yaml`), sounding from VCSL's bass recorder extended down to key 48 (the harpsichord/organ route); Bob reads the first quartet |
| 7 | The organ pedal as its own body | **Decided: yes** (§2.4 ex. 6): the manuals were ruled separate players because the ear hears separate lines, which the pedal is too; nothing audible depends on it (manual~pedal inverted 0.0% / 1.5%) |
| 8 | If Bob refuses the woven trio on noodling or material | **Stop at T3** and design the woven material (§12 item 4); no carrier held in reserve |
| 9 | A new genre file `trio_sonata.yaml` in the curated roster | **Decided: yes** (T2): the trio needs the `rotation` law and a hard guarantee, which are genre data, and the sinfonia's policy is `report` on its own formation (the loader refuses `sinfonia --consort flute_pair_cello`, §4.2). A per-formation `lead:` block on the sinfonia could replace it; the owed invention + sinfonia merge (§12 item 17) weighs that |
| 10 | Delete the dormant surface package (S94, A30) and the unused `instrumentation:` key path | **Decided: yes**, at K12 (with the declared `.brief` diffs), under his "address or delete" ruling of 2026-09-28 (Restated by items 154 and 158: the surface package is KEPT; only the `instrumentation:` key path is deleted, at K12b) |
| 11 | Promote `part_fusion` / `part_collision` to errors | **Decided by Bob's read at T3:** promoted if he names the fault where the warning fired |
| 12 | Commit stage 0 | **Granted** by his 2026-09-28 words: *"continue unattended as far as possible. you have unlimited permissions, including to commit, merge, ff, prune"* -- an explicit commit permission, which the 2026-07-03 rule requires and the ear delegation of 2026-09-21 did not give |
| 13 | M011's wording (the violin lane's ruling, this lane's text), including the lint's `src/` scope and the swap test's scope with the keyboards exempted by name (§9.3) | **Adopted under the delegation; RATIFIED by him 2026-09-29**: he ruled M011 "yes" (with the lint and the swap test); the words, and those two narrowings, are this lane's, and he ratified them as worded |
| 14 | The perceptual target's 2026-09-28 readings ([proposed 2026-09-28]) and `bob.md`'s multi-voice rewrite (the gate's text) | **In effect under the delegation; RATIFIED by him 2026-09-29** (both the readings and the FORMATION line with the multi-voice rewrite), as the 2026-08-28 readings were ratified at a gate |
| 15 | The mined Bach scope excludes arrangements of other composers and doubtful works (§ How to read) | **Decided**, under his "other composers are evidence only" ruling; he may rule that an arrangement counts as Bach |
| 16 | fig13, the ruled Q4 population of keyboard N=3, holds 821.1 (a fragment) and 966.1 (after Reinken) | **Kept under the Q4 ruling**, the conflict with item 15 stated; he may re-rule the population at KB3 |
| 17 | Does E011's 2% screen bind M4? | **Decided: no.** M4 removes an L004 violation (a penalty on a lawful distinct-body crossing, which the parts ruling item 3 says crosses freely) and is T1's prerequisite: a conformance, not an improvement to be screened |
| 18 | `Scoring.formation` at K1 (§2.3) | **Deferred** to the first stage that reads it (K2 on). K1 sets each part's body and planning key ON its `Instrument` from the formation (`Instrument.body` = `PartSpec.body`, the `body or name` fallback deleted), so `voice_bodies()` reads the formation's performer with no new field; a `Scoring.formation` nothing reads is #0380's refused dead key. Decided at K1 under the delegation |
| 19 | Where the engraved instrument line and brace group-name get the instrument (§8.1) | **`Instrument.stem`** (new, required): the file stem a part's actuator was read from. `instrument_label` decides one player on body ids and prints the stem title-cased; the MusicXML group-name prints the stem RAW (`harpsichord`), as today -- §8.1's "title-cased" was wrong for the group-name. Bytes unchanged (witness + Q1 CS) |
| 20 | The hand suffix of an Instrument name (`harpsichord_rh`) once `HAND_LABELS` leaves code (M011) | **Derived**: the initial of each word of the actuator name (`right_hand` -> `rh`), identical today and general for `manual_1`/`pedal`. `RIGHT_HAND`/`LEFT_HAND`/`HAND_LABELS` deleted; the hands are named only in data (consort rows, `_defaults.yaml`) |
| 21 | Where a non-null `instrumentation:` is refused (§9.5) | **At brief resolution** (`brief_resolver_instrument._refuse_instrumentation`), on the authored KEY: `scoring_from_formation` never sees the brief, and `ResolvedBrief.instrumentation` is filled from every non-keyboard consort's stems (a refusal of the field would refuse 008, 009, 010 and the canons). The field and its consort-filled readers stay until K12 (K12b: the field deleted; the key is a retired knob in `_RETIRED_KNOBS`, refused even null, item 158) |
| 22 | `HUMANISATION_DEFAULT_PROFILE` / `PANEL_HUMANISE_PROFILE` (§9.3 said K1) | **Moved to K9.** The `instrument/style` shape is parsed in about nine places (`_effective_humanise_profile`, `driver_sidecar._spec_names`, `--humanise`, `driver.compose`, `publish.py`, `suite_composer`, `publish_folder`, ...); a style-only constant breaks every performed compose unless all are re-parsed together, which is K9's output-by-part work. The M011 lint cannot see a compound literal, so nothing forces it at K1 |
| 23 | The fourth `MIDI_PROGRAM_HARPSICHORD` default site (`exordium_buildmid`) | **Deleted at K1**: the MIDI writer requires a program for every channel. Its callers pass real programs: the chromatic panel its scoring's; `tools/humanise_midi.py` the input's program_change, and for a channel the input does not program, the `gm_program` of the instrument its `--profile` names; `driver_sidecar.programs_from_sidecar` refuses a sidecar that predates the field (the lab's only use). The constant stays for `weave_render_midi` (a tool path) |
| 24 | S91's `playability_vertical_veto` | **Done at K1**: the module is `playability_body_reach.py`; `vertical_veto`, `reach_for_bodies` (its "body = file stem" contract broke at K1) and `tightest_voice_compass` (no caller) deleted; `body_can_hold` and `voice_compasses` kept there until K8's `body_reach` |
| 25 | A keyboard consort that names no hand (the "one-keyboard form") | **Retired**: every row on a multi-actuator instrument names its actuator (refused otherwise); the one-line-per-hand refusal applies to `band: own` parts only, keyed on (body, actuator) |
| 26 | A consort-less canon of three voices (`canon_compass`'s default branch) | **Refused**, naming the fix: the default binding is two parts (`load_default_binding(voice_count=...)` asserts the count, the voice-count ruling). Every shipped three-voice canon names `harpsichord3`; the compass tests that drove the dead branch at three voices read `harpsichord3` |
| 27 | K1's witness scope (the round-2 critique's gap: unions cannot see which hand a part rides) | **Widened**: per voice, the whole `Instrument` with `body`/`planning_body`/`stem` masked (name, program, range, tessitura, capability, open strings), the preferences, the body and planning partitions, compass, band, capabilities and the engraved label, over all 20 consorts and the default binding. Result: 0 of 21 differ (harpsichord4 witness-only) |
| 28 | Is the rotation written as part names (`[upper, lower]`, S4.1) or as selectors? | **Selectors** (`[first_in_order, foundation]`): one preset then serves every formation (duo_2's parts are `line_1`/`line_2`); a part-name rotation would refuse a spun Form off the keyboard. Measured by the new Q1 set SD (prelude, toccata and arch on duo_2 consorts) |
| 29 | S58/A35: `lead_voice` pinned 0 -> `lead_part` | **Moved to K3**, where the spans become parts (built there: item 35; `lead_voice` itself waits for K9). At K2 `FigurationSpec.lead_role` stays the role string: the owner schedule holds parts and `domain_owner_schedule.lead_role_of` maps a part to its role (first part -> soprano, foundation -> bass; any other part refused). `annotation/build_running.py` reads `lead_voice` at 79/80 M008 statements and its value is engraved, so it waits for K9 (S85) |
| 30 | Where the formation reaches the spun Forms | **`Scoring.formation`** (`Formation | None`, set by `scoring_from_formation`): the one carrier that needs no change to the Form ABC. None only for a hand-built test scoring; the spun Forms, `plan_texture` and `owner_parts` refuse it by name. No `.brief` field is added (every `.brief` would move) |
| 31 | The device ISA's S09/S10 role literals | **The develop assert removed** (the preset's `develop` selector decides). **The pedal guard kept**, reworded: a pedal holds its degree in the bass, so the part running above it is soprano-led; the pedal spec now emits the owner it is handed, never a literal. The ISA takes lead-role strings until K3 |
| 32 | arch_2v's unread owner and gather keys | **Kept, validated and unread** (definitions.md § Texture Presets states which keys each Form reads): the preset precedent for validated-but-unread keys (population, devices, holders), not #0380's instrument rule |
| 33 | K2's REPORT tool: which plan does it measure? | The plan mirror's, **proved to be the composed plan**: its owner turns must equal the `.trace`'s turn lines (start, end, runner, cause), or the piece is refused. Marks are measured on the composed notes at the PLANNED hand-offs with the census's own ruler (`nvoice_parts_lead.handoff_marks`) |
| 34 | How K3 is cut | **Two halves, one Q1 read each.** K3a: the dead code (A32, A33, S77, A15's carrier token, RealizeRoles' and LineRoles' dead fields), A24's rename, `lead_part` (S58) and the mix (S80, A26). K3b: `SpanTexture` over parts and the render, events and lanes reading it (S03, S78, S79; the harvested S2.14). **`partner_side` (S13-S18, S76) moved to K5/K7**: no distinct-body side geometry exists before K7's homes, and on keyboard_2 the body order reproduces today's sides, so building it at K3 would state a rule nothing can yet test. |
| 35 | What `lead_part` holds on a Form with no owner schedule (periodic, canon, solo line, chromatic panels) | **None**: its figure rides the layout's top seat, as it always has. A default part 0 would state an owner nobody planned. (Since K12a: the formation's first part, `Formation.first_in_order()`, threaded to the mix's carrier, item 155) |
| 36 | How `span_roles` reads a part until SpanRoles retires (K5) | By the SEAT the part occupies (a part index is its voice): the layout's top seat -> the figure on TOP, its bass seat -> BASS; `fig_is_upper` derived as before; an inner part is refused. Identical at every shipped formation. |
| 37 | What the trace prints for a part | The formation's `label:` (`Formation.label_of`), and its initial on the op line's swap runs: the same bytes at every two-part formation. `TreeInputs`, `emit_plan_tree`, `block_node` and `op_line` carry the formation; the L2s line reads `Scoring.formation`. |
| 38 | The pedal guard over parts (item 31's) | One owner, never the FOUNDATION (the part that holds the pedal): `realise_device` is handed the formation's foundation. At N=2 the same refusal as soprano-led. |
| 39 | The mix's lead record (S80, A26) | **The owner schedule for the spun Forms** (`mix_resolve_carrier.owner_timeline`); entries for the imitative Forms; the spans' carriers for the figuration Forms with no owner schedule. A plan with entries AND an owner schedule was refused until a Form planned both; **since T1a (2026-10-02) the imitative Forms emit their owner schedule FROM their entries (`planner.entry_rotation_turns`) and the ENTRIES lead the mix** (`mix/resolve._timeline`: entries, then owners, then carriers), so the imitative mix is unchanged (moved from K10, item 117). `lead_timeline` with no entries is refused: no Form reaches it, and its voice-0 default was A26's. Identical on every shipped piece. |
| 40 | `FigurationSpec.anchor_bar` | **Deleted** with A33's derivation chain, its only writer; `spun_bar` keys the relief on the bar. |
| 41 | The principal before the home windows (S4.5 at K3b) | **`Formation.principal_of(runner)`**: the foundation if it is not the runner; else the other end of the runner's body order (two or more parts); else the first other part in part order. Every other part is a candidate until K7 resolves the windows, whose disjointness test (and its refusal) tightens candidacy then. A foundation running from the middle of its body order is refused (no one other end). Identical to the rank walk on every shipped formation. |
| 42 | How the render and the post-texture planner read the texture (S03, S78, S79; S2.14) | **`span_frame.texture_roles(spec)`**: the SpanRoles binding built from `texture.runner` / `principal` (the runner on the TOP rank iff it has the lower part index, L004), so the K4 targets and K5 side readers keep their fields. Read by the register events, lanes, later windows, seam ledger and script costs, the companion seed, and the pedal, spun and dialogue renders. The four readers that run before `plan_texture` (the hand-over bars, the figure register trajectory, the cell seats, the arch's phase trace) keep `span_roles` on `lead_part`, the same part. |
| 43 | The texture's words (S27) | **Keyed by part**: `SeatRole.part`, `SpanTexture.tacet_parts`, `seated_texture(runner=, principal=)`; `sounding_secondaries` names the seats the render guard refuses (S2.14: secondaries are planned from T1 and rendered from S3a). The spun render keys its lines by every seated part (A9), runner and principal first. |
| 44 | `domain_formation.py` at its M008 cap | **Split**: `PartBinding` / `FormationBinding` moved to `common/domain_formation_binding.py` (no re-export), so the formation's pair queries (`principal_of` now, `partner_side` at K5/K7) stay on `Formation` as S4.5 places them. |
| 45 | Seat targets keyed by part NAME (S3.3) or by selector? | **By owner selector** (`first_in_order`, `foundation`), item 28's reason: the SD set runs the same presets on duo_2 (`line_1`/`line_2`), where part-name keys would refuse or fall through and move its notes. A selector-keyed file resolves on any formation (`SeatTargetTable.on`); two selectors naming one part (a one-part formation) must agree or it is refused. |
| 46 | S3.3's lift "when the part is principal ABOVE a runner in its body" | **Above the runner by part order (L004), any body, until `partner_side`** (K5/K7): today's rule, and the one `texture_roles` reads. "In its body" would drop the lift on duo_2's bass-led spans (76 -> 64) and move SD; a distinct-body principal's side comes from geometry when the home windows land. |
| 47 | One home for 64/52/12 | **`data/seat_targets/ear_approved_2v.yaml`**, named by the three spun presets (`seat_targets:`) and the chromatic probe's authored plan: stated once (L017), the presets naming, never restating (RQ2). New family `data/seat_targets/` with its readme and loader (`common/seat_targets_load.py`, `common/domain_seat_targets.py`). |
| 48 | How a Form's targets reach readers that hold only a span | **On the planned texture's seats** (`SeatRole.target`: `runner_target`, `principal_target`, stamped by `plan_texture` and the authored plan) for the post-texture readers (the DP's walk home, the pedal render's runner and holder); **handed explicitly** to the figure trajectory, which runs before the texture (`stamp_figure_register(seat_targets=)`). `SpanRoles` drops `fig_target` / `walk_target`. |
| 49 | S3.3's "otherwise derive from the drawn home" | **Refused until the home windows land (K7/T1)**: a part no selector names (an inner part) has no target, and `seat_target` refuses it by name. No silent derive branch with no caller to test it (L021; `partner_side`'s precedent, item 34). |
| 50 | Two readers of the fixed targets with no compose reach | `fig_register_target`'s fallback to the fixed figure target (never reached: every spun span carries its trajectory) **becomes a refusal**; `_bar_base_positions`' walk position (its one caller discarded it) **is dropped**. |
| 51 | The gait's 67/52 and the rest | **K11, per rows S54-S57**: `FIGURATION_LOWER_TARGET_MIDI` and `GAIT_MELODY_TARGET_MIDI` stay for the dances until then; the gait's dead development frame and span (no caller) go at K11 with them; the melody-skeleton defaults (unreachable) go with the surface package at K12. `DEVELOP_HOME_LIFT` stays a planner rule, not a seat target. Deleted at K4: `FIGURATION_UPPER_TARGET_MIDI`, `FIGURATION_RANK_TARGET_MIDI`, `FIGURATION_RANK_TOP/BASS` (their strings now `constants_rank`'s) and `BASS_LED_SUPPORT_LIFT`. (Restated at K11: the two constants are deleted at K11, not kept; their only other reader, the melody skeleton's per-bar defaults, is REPLACED BY AN ASSERT (every bar carries a register and a bass target), the operator's ruling in `planner_authority_specs.md` S17 item 5; the melody-skeleton module itself still goes with the surface package at K12: item 133.) |
| 52 | S35's gate (`principal_runner` rows and the A1 hook only for a `shared` pair) | **Deferred to K7.** On duo_2 (SD) the gate would drop the A1 clearance before any geometry proves the distinct principal's side: SD_prelude's refusal names the A1 row (so its message moves) and SD_toccata's walk could reseat. The rows and the hook stay on the runner/principal pair of every class, oriented by the stamped side; K7's home windows decide a distinct pair (and whether #0264's 8-semitone clearance, measured on a plucked keyboard, binds between players at all). |
| 53 | `partner_side` before the home windows | **Body order within a body; part order across bodies** (item 46's interim), on `Formation`; `free` returned by nothing until T1. Every shipped formation lists each body's order in part order, so it reproduces today's side everywhere. |
| 54 | Where the side lives | **Stamped on the texture** (`SpanTexture.runner_above`, by `plan_texture`, the chromatic probe's authored plan and the test builder), as K4 stamped the targets (item 48): the render and the post-texture planner read the texture (`span_frame.texture_of`), never the formation again. `seat_target`'s lift reads the side (`above_runner`). |
| 55 | `SecondVoiceRequest.fig_is_upper` [S17] | **Kept as the families' one bool**, set from the stamped side: a bool cannot say `free`, so its replacement by a side value lands with `free` itself at T1. (Since M1 the bool is `SpunWindow.runner_above`, `SecondVoiceRequest` deleted: `figure_memory.md` S6.) |
| 56 | `figure_is_bass` [S13, S18] | **Split**: the opening's `runner_is_foundation` (the runner is the formation's foundation: a FUNCTION test) and the weave envelope's `figure_below` (a SIDE). Equal at every N=2 formation; they differ at N=3. |
| 57 | `SpanRoles` retired (S03) | Post-texture readers read the texture; pre-texture readers (the hand-over bars, the figure trajectory, the cell seats) read `lead_part`; the owner-less figuration Forms (the mix's carrier timeline, the chromatic probe) take the top seat (item 35) and the formation's principal. |
| 58 | S36/S37 order rows | **From `order_pairs()`** (adjacent parts in a body's order). Byte-inert on every set (no three-part scoring draws a register frame). Owed at KB3: a TACET middle part leaves the outer pair unordered under adjacency; whether to order the adjacent SOUNDING parts per bar is KB3's question. The validator judges each row by its own orientation and is unchanged. |
| 59 | The S2.4 split of `register_script_costs` | **Not needed at K5** (the conversion is count-neutral, 79/80); it stays owed as headroom before K7/T1 grow the module. `domain_formation.py` is at 78/80 after `partner_side`: a split is owed before K7's window test lands there. |
| 60 | The checker's crossing order (`_check_voice_crossing`, §5.1) | No S9.1 row assigns it; **carried to K9** with the checker's other part reads (it must read `BodySpec.order`, identical today). |
| 61 | One close order (S02/A37, S48) | **`common/close_order.py`**: each body's order, the bodies by their first part (the interim across bodies until T1, item 144), the foundation last. The draw's compasses (`close_compasses`) and the render's line-to-part pairing (`close_parts`) read the ONE order, which were two statements before (L017). S48's "planned gather seats" rule cannot apply before T1 (item 144): only `artefact_row` homes carry a gather, and the SD, CS, X and CN sets already put distinct bodies through the close at K6 (the design's "W (distinct bodies)" premise has been stale since K2's SD set). |
| 62 | The foundation's place | **The loader refuses a foundation that is not the formation's LAST part, or not the last of its body's order** (`common/formation_rules.py`): every shipped formation lists it last, so every read of "the last part" is a read of the foundation by construction, and a future formation that breaks it is refused by name, not silently read as a rank. |
| 63 | S50's `compasses[-1]` and S51's renderer min/max | **Kept, justified by item 62**: the final floor floors the last compass of the close order (the foundation's); the template renderer's soprano/bass are the min/max of the planner's two keys (the first part and the foundation). Neither module has the formation in scope, and the renderer sits at its 80-statement cap. (Restated by item 155: the template renderer reads `spec.octaves` in the planner's insertion order since K12a) |
| 64 | S51's "first part of the runner body's order" | **The formation's first part** (`first_in_order()`): a template close has no runner (the imitative, periodic, canon and woven Forms plan no owner schedule, and the spun final is appended past the body), and on duo_2 a foundation runner's own body would give the foundation twice. |
| 65 | `plan_root_pins` (the every-slot root planner, #0381) | **Deleted** (address or delete, 2026-09-28): no production caller since it landed; adopting it would be a separate, note-moving decision. The `RootPin` type stays. |
| 66 | Formation-less test scorings | The K6 readers refuse a scoring with no formation (item 30), so the tests that reach them are given the matching real formation; the test-builder rebuild stays K9's (S9.3). |
| 67 | Falsifiability at K6 | Q1 and the witness cannot tell a foundation read from a rank read (item 62 makes them equal), so the tests build formations past the loader (a foundation at another index) to prove each reader reads the FOUNDATION, and the loader's new refusal has its must-reject fixture. |
| 68 | Which stage owns the window work (a correction) | Items 34, 41, 44, 46, 49, 52 and 59 name K7 for work that needs the home WINDOWS: `principal_of`'s window candidacy, `partner_side`'s geometry and `free`, a secondary's seat target from its home, the `domain_formation.py` split those need. **They are T1's** (S10.2's T1 row, "`principal_of` / `partner_side` over windows"): on every shipped formation the windows can only confirm today's answer or refuse, so no choice changes before T1 builds the formations that need them. S35's shared-only gate (item 52) is **M4's**, the distinct-body ruled move, with the SD set added to its scope (it moves SD). K7 draws the homes by part. |
| 69 | SD's home source | duo_2 (and one_player_2) re-declare their parts' homes as **`artefact_row` naming the keyboard corpus rows** (line_1 upper, line_2 lower): exactly the draw SD has made since K2 (the frame-drawing genres read the `preludes` rows whatever the formation). The declared `band_centre` could not have been drawn at all: it carries no shape, apex, opening or gather, so no `RegisterFrame` can be built from it. D018 debt: a duo's own mined rows are owed. The design's premise that the duos "restate today's weave" is stale since K2's SD set (the weave runs at N=3; the duetto draws no frame). |
| 70 | How the register artefacts are keyed | **By ROW NAME** (`rows: [upper, lower]`; the 3-row file `[upper, middle, lower]`), values unchanged, in all three files (the 3-row file too, so one schema serves the engine and the kept tools); each formation's part names its row (`home.row`). Not by selector (items 28/45): a formation's `row:` already names the row, and selectors cannot name a middle part. |
| 71 | Where the apex span and the quantile-drawn fields live | **The artefact's FIRST row** carries them (today's "top rank" rule, now a schema rule stated in the file and enforced by the loader); the draw applies them to the part whose home row it is. |
| 72 | The feasibility clearance between homes (#0264 at home level) | **Over `order_pairs()`**: keyboard_2 checks (0, 1) as today; duo_2 has no order pair, so no home clearance is required between its two players -- measured byte-safe on SD (0 clearance-only failures over 300 seeds on 4 scorings; no Q1 piece redraws at all). |
| 73 | The value-equality proof (E008) | A transient check at the gate parses the old and the new artefacts and asserts every value equal under the name map; the Q1 compose and the plan mirror prove the draws equal. The committed tests assert schema facts and must-rejects, never a golden compare. |
| 74 | A22 (`RegisterFrame`'s outer pair by min/max index) | **Moved to K8**: it guards `RegisterFrame.inner` only, always empty in production and deleted at K8. |
| 75 | The engine and `constants_rank` | The engine stops reading it at K7 (the rows are the artefact's own ordered names); **the module STAYS** for the kept S0/S2 tools (S42). |
| 76 | A mismatch between a genre's artefact and a formation's rows | **Refused at the draw by name** (a part whose declared row the artefact lacks, or a home kind other than `artefact_row` on a frame-drawing genre). keyboard_3_rh's `middle` and keyboard_4_rh's inner rows name rows no 2-row artefact has; no composed piece reaches them before KB3. |
| 77 | What "the inner fields" are at K8 *(two of them -- each row's reach and the ruled floors -- RE-PROMOTED by item 224)* | **The whole S2.2 rank set leaves the engine**: each movement's metre, runner-state bars and homes and `phi`; each row's bar-median home and reach; the `outer` gap; the reserved state names; the rank floors; `RegisterFrame.inner` and its outer-pair guard (A22). The runner-state homes are `phi`'s inputs and a rank concept, so the S2 fate's "phi and the floors" is read as the set S43 names ("inner fields and floors"). The per-row seam bounds STAY (KB3 reads them). |
| 78 | Where the removed fields live *(item 224 supersedes it for two fields; its "a re-run would change them, #0484" is stale -- the artefact is keyed by catalogue triple and the KB3.8a.1 re-mine reproduced every value)* | **A staged file beside the census tools** (`data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml`, read by the tools-side `tools/research/register_frame_ranks_load.py`, S43): the 3-row artefact is SPLIT mechanically, values unchanged (a re-run of the miner would change them, #0484), the production file keeping only what the row schema accepts. A transient check proved every old value equal to the union of the two files. The miner writes both. |
| 79 | The kept census tools | Read the rank fields through the staged reader and the rows, gather, imputed flag and corpus through production; their output keys and words unchanged. Their staged outputs (`seat_census_3v`, `finals_census`) stay as records: their provenance strings name the function and sha that ran. |
| 80 | S46's `body_reach` signature | **`body_reach(*, instrument, hand_span)`**, the caller passing `R8_HAND_SPAN` (which stays in `constants_texture` until KB3). S6.1's `body_reach(formation, body)` over `BodySpec.hand_span` is KB3's: every formation's `hand_span` is null until then, and mapping null to 12 would be a fallback. |
| 81 | The draw's 3-row refusal | **Kept as KB3's guard**, reworded (no `RegisterFrame.inner`). |
| 82 | The "R8 moves at K8" line (`prelude_voices.md` S0.1) | Wrong against the build plan and this design: `R8_HAND_SPAN` moves at KB3 (into `keyboard_3.yaml`'s `hand_span`). Corrected there. |
| 83 | The S2 lane | **Executed as ruled 2026-09-28 (item 8)**: the S2.2 rank machinery removed from the engine; the tool ports, renames, slice check and imputed flag kept; no S2 session was live at K8. `prelude_voices.md` S9 item 8 is marked EXECUTED. |
| 84 | How K9 is cut | **Three parts, one Q1 read each.** K9a (names, order and engraving: `pair_default`, the crossing order, names and the legend from labels, the thematic lead, staff layout and homes, A27/A28) and K9b (performance: stereo, the keyboard seat, the humaniser's melody selector and profiles, the test-builder rebuild) move no byte. K9c (the four S5.4 kinds, calibrated on Bach first; the `.formation` sidecar; `bob_sheet`) adds declared bytes. |
| 85 | `pair_default` (S8.2) | **A named, REQUIRED pair input** for `check_piece` (no silent `voice_bodies=None`): the scoring's formation pairs on the final gate, `PAIR_DEFAULT` for every scoring-free caller -- one body, every pair, index orientation, today's rank naming, range (29, 89) for an uncovered voice (`PIECE_DEFAULT_RANGE` deleted into it; since K12a (item 159): the default binding's body compass, read from data; since K12c, item 159 restated, the caller's own ranges). The entry planner subtracts its baseline by (kind, onset, voices, detail), so the default keeps today's naming and orientation exactly. |
| 86 | The checker's crossing order (item 60) | **Every same-body pair, oriented by `BodySpec.order`** -- not `order_pairs()`, which is adjacent-only and would drop (0, 2) at keyboard_3_rh. The episode crossing gates are K10's modules and convert there. |
| 87 | Names, the legend and the header | From the parts' labels (`Formation.label_of`) where a formation is in scope; `PAIR_DEFAULT` keeps the rank naming. The trace legend has TWO rank-worded lines, both generated from the labels (the same bytes at keyboard_2 and duo_2, both labelled soprano / bass). |
| 88 | S58 / A35 at K9 | **The annotation's thematic lead** reads the first span's `lead_part` (None -> the formation's first part). The `lead_voice` field and its literals are deleted at K11 with the gait, their last reader; the closed canons' writers go with them. (Restated at K11: the field and its literals go at K12, not K11: the gait was not their last reader, `register/melody_skeleton.build_frame` reads the field too: item 132.) (K12b: the field deleted, item 156) |
| 89 | S85's inner fill | **Kept byte-identical and named for what it is**: the parts after the first two in part order (the foundation at N=3). The design gives no part rule, and any other rule moves the canons' engraving; the part rule is KB3's. |
| 90 | `BodySpec.staves` and `staff_of` | `staves` stays UNREAD (reading it would put obbligato_1's keyboard on one grand staff and move CS flute_harpsichord's engraving). With `staff_of` empty, a body's first part takes staff 1 and every other part staff 2 where the register cannot say. **Restated 2026-10-07 (R18 built without KB4, which is WONTFIX):** a body that DECLARES `staff_of` seats each part on its declared staff as the part's HOME on the grand staff (`output/part_staff.declared_staff`, read first by `staff_assign._grand_staff` and `staff_home_planned`, ahead of the realised median and the planned centre); committed excursions still move a run to the other staff where it is free, and the register still numbers a staff's natives. Cause: one player's four parts homed by realised median put three natives on one staff whenever the alto's median fell below middle C (toccata D/1004 on `harpsichord4_hands`), which `_numbering` refuses (rung 4). `keyboard_4_hands` declares `{soprano: 1, alto: 1, tenor: 2, bass: 2}`; `keyboard_4_rh` declares the same 2+2 engraving homes in its own part names. Its physical actuator assignments are independent of these staff homes. The loader refuses a non-empty `staff_of` that is partial, names a staff other than 1 or 2, climbs back up a staff down the body's order, puts more than `NOTATION_MAX_NATIVES` parts on one staff, or sits on a body that is not `grand` or not the formation's only body (`common.formation_rules`). |
| 91 | A27, A28 | A27 (`score_source._register_stable_inner`) **deleted** (it needs four sounding voices; no piece has more than three tracks). A28 (`mx_measure`'s voice number) is **not a rank read** (the native order by pitch): closed, its comment restated. |
| 92 | The K9 row's declared warnings | **Stale**: measured on the K8 Q1, `part_collision` fires on three CS pieces (duetto flute_cello and violin_isolation at bar 4, flute_harpsichord at bars 23 and 28), not on X or 010; `part_fusion` fires nowhere. `unmarked_handoff` and `part_never_leads` have no planned marks or `every_part` key before T1: built with fixtures at K9c, wired only for `hard` formations (dark until T1); `part_never_leads` live would fire on every toccata and contradict S4.2's `report`. |
| 93 | Where `pair_default` lives (S8.2 said "in data") | **A module constant**, `checker/pair_scope.PAIR_DEFAULT`, beside the formation's scope (`formation_scope`) and the episode gates' `bodies_scope`: it names the checker's own pairing for a scoring with no formation, not a Form fact, and the `_defaults.yaml` binding loader is exact-key. (Its RANGE is read from that binding since K12a, item 159; the pairing stays the module constant.) |
| 94 | The trace legend's part line | Generated from the part COUNT and order (`v0 / v1 = upper / lower voice` at two parts; the middle parts of three or more read "mid" / "inner", reached by no shipped formation) -- the labels alone cannot restate its bytes. The legend travels with the trace tree (`trace_tree(root, legend)`). |
| 95 | S86's false relation ("upper" = the lower index) | **Kept in index order on the `PAIR_DEFAULT` path**: its readers are the scoring-free certify library (line 0 over line 1, A31) and the offline statement gate, so the S9.1 row's "the sounding upper part at the event" is not built; no composed piece reaches it. It is restated when a Form certifies with a formation. |
| 96 | `Scoring.preferences` after K9a | **No production reader is left** (the staff home reads the body order, item 90); only the test builders set it. It is deleted with the rank vocabulary at K12 (S01). (K12b: deleted, item 157) |
| 97 | S87 stereo | **By `PartSpec.body` in formation order** (each body's parts in `BodySpec.order`, placeholders skipped), not by instrument stem: two players of one instrument are two bodies. Pans unchanged on every shipped consort. |
| 98 | S88 the keyboard's seat | **The last sounding part of the body's order** (the foundation, item 62). |
| 99 | S81 the humaniser's melody | **A selector in the STYLE files** (`melody: first_in_order`, `data/humanisation/styles/`), refused if missing or not an owner selector, resolved on the formation (the sidecar replay, the chromatic panels; `tools/humanise_midi.py` on the default formation). The same voice at every formation: `.human.mid` unchanged. |
| 100 | The default humanise profile (item 22) | **From data**: `_defaults.yaml`'s rows state `profile:` as a consort's rows do; the constants became style defaults (`HUMANISATION_DEFAULT_STYLE`, `PANEL_HUMANISE_STYLE`) and the CLI default is built from the rows. With NO consort, an explicit "instrument/style" stays the caller's VERBATIM (S2.1, S9.3) -- the builder's first cut read only its style, which would have humanised `--humanise organ/x` as harpsichord; restored before the gate, with a must-pass. |
| 101 | The test builders (S9.3) | **Name no instrument literally** (`a_instrument`'s stem read from `_defaults.yaml`, a neutral body); the M011 allow-list is down to `annotation/build_header.py` and `exordium/exordium_octave.py` (K10). `a_scoring()` keeps no formation (item 66's per-test `formed(...)`). |
| 102 | K9c re-cut; the plan-versus-surface kinds | **K9c** (the `.formation` sidecar, `tools/bob_sheet.py`: new files only) and **K9d** (`part_fusion`, `part_collision`, calibrated on Bach first: declared warnings), one Q1 read each. **`unmarked_handoff` and `part_never_leads` move to T1** (revising item 92's "built with fixtures at K9c"): they check a PLANNED mark and a `turns.every_part: hard` policy, and neither exists before T1 (S4.3: marks are "planned from T1"; every composing formation is `report`, S4.2). Built now, they would invent the plan-mark type ahead of the design that plans it and run on no piece; T1 builds them with their inputs. |
| 103 | One builder of the FORMATION line (S8.3) | **`annotation.formation_line.formation_line_of_binding(binding, placeholders)`**: each instrument's `label:` and actuator count read from its file, then the pure `formation_line`. The driver's sidecar and `tools/print_formation_line.py` both call it, so a sidecar and a brief's printed line cannot drift. |
| 104 | The `.formation` sidecar | **Written beside every composed `.note`**, solo pieces included (`formation: track 0 cello`), one line plus a newline, written as the `.trace` is; never on the early `.brief` write, so a refused piece has none. The binding and its placeholder parts come from `driver_resolve._resolve_scoring`; the placeholders are read by the consort's name (`consort_placeholders`), not added to `ConsortMix`: a placeholder is a fact Bob reads, not a render field. |
| 105 | The published bundle | **Carries `.formation`** (`publish._BUNDLE_SUFFIXES`): a published multi-part piece is read by Bob with its line, from the bundle. |
| 106 | `tools/bob_sheet.py` | **Reads the sidecar only**: a piece with none is refused (compose it again), never rebuilt from its `.brief`, since the line Bob is told is the one the piece was composed with. A one-part piece is refused, naming the solo protocols (runbook S1), which S8.3 leaves untouched. The neutral name may not carry the piece's stem or a path separator; nothing is overwritten. It writes `<name>.note` and `<name>.prompt.txt` (the runbook's prompt, one constant, filled in). `print_formation_line.py` stays, to print a brief's line. |
| 107 | K9d's spec, reviewed before building | An adversarial review (four lenses, each material finding put to a refuter: 25 stood, 2 refuted, 12 minor) found the first spec undefined on the time base, wrong about where the veto bounds live, and silent on the chord reading, the beat and the onset pairing. All of it was fixed in the spec before any code (items 108-114). |
| 108 | The time base of the part kinds | **The census's slice table** (census S2): slices cut at every voice's attacks plus the bar lines; a voice's pitch in a slice is the highest still-sounding note of its latest attack; every duration is a sum of slice weights. Not `for_simultaneous_pairs`, which cuts at the pair's own attacks. Read any other way, the BWV 1039/2 cadence exemption fails and coverage drifts from the census. |
| 109 | Which line the part kinds read | **Each part's TOP** (the census's convention), from the raw notes, never `by_voice`'s chord head: a deliberate second line reading, named and justified in `checker/part_slices.py`. The pseudo-third double counts as its part's line for these two kinds (`pseudo_third.py` and `voice_line.py` say so). |
| 110 | Where the veto bounds live | **The FORMATION** (`fusion_max_bars`, `collision_max_beats`, already on every formation file), read through the pair scope, which is None for `PAIR_DEFAULT`. The definition thresholds moved from the census block to `data/formations/_pair_relations.yaml` (one home, read by the checker and the census; the census's echo proved byte-equal), with `sustained_fusion_bars == fusion_max_bars + 1` asserted so the census's "sustained" and the veto cannot drift. The two bounds join D018's audit list (`planner_authority_specs.md` S16.2) now that a stage reads them. |
| 111 | Onset pairing | **Fusion pairs onsets as the census does** (first match, many-to-one, inclusive 1/32), so it measures what the census measures. **Collision pairs JOINT ATTACKS one-to-one** (exact first, then the nearest within 1/32), because the census's first match turns a 32nd hand-off into a false unison (BWV 1039/2 bars 17, 42, 107, absent under the one-to-one pairing). |
| 112 | The collision's parts | A run of consecutive unison joint attacks (a silent slice or an exempt attack ends it; at least `collision_run_onsets`, 2), and a held unison counted in slices (re-attacks do not break it), charged only for its NON-exempt time against `collision_max_beats`. S5.3's "single passing slice" is read as a lone unison attack held no longer than the bound, so T1's hosts implement the same test. |
| 113 | The cadence-arrival exemption without a key | **Rule 2 is key-free**: an attack on a bar line where the lowest voice attacks a pitch class a fourth above its own previous attack. It is a SUPERSET of "5 -> 1 of the local key" (every root motion by fifth into a bar line passes), read on attacks, never gates. The calibration lists every exemption it grants (Bach: 11 in the trio sonatas, 101 in the obbligato sonatas), so the over-exemption is visible before any tier. |
| 114 | The beat of `collision_max_beats` | **`theory.metre.beat_length`** (the engine's one beat authority, #0476), in the checker and in the calibration; the census's own `beat_of` is not rewired. They disagree on 6/4-type metres only: BWV 1014.1 (4 collisions against 1), 1030.2 (7 against 2), 1066.4 (0 against 0). The checker keeps its authority. |
| 115 | The calibration's result (S5.4) | **Bach trips both, about once per hundred bars, in the classes our formations calibrate against**: trio sonatas 1.01 fused runs and 1.14 collisions per 100 bars (8 movements, 793 bars), obbligato sonatas 0.93 and 1.31 (49 movements, 4738 bars). The ensemble classes run far higher (concerto collisions 46.7, orchestral suite 71.2), mostly colla-parte doubling, which fusion exempts as a doubled bar and collision, by S5.3, does not. So both stay WARNINGS (S5.4), and promotion is Bob's read of the trio (T3). The BWV 1039/2 hard check (census bars 6-15) passes: its run at 10.4375-10.5 is broken by rule 2 at the V-I bar line. The record (`data/mined/nvoice/part_kinds_calibration/calibration.yaml`) lists every hit and exemption for the two calibrating classes (`--listed`) and counts for the rest, which a re-run reproduces. |
| 116 | One fusion language, two implementations | **The census keeps its own float ruler**; the checker's exact ruler is not wired into it. On every pair of the part map the two agree bar for bar except 107 Bach bars in 39 pairs (BWV 1030.1, 1050.1, 1050.3, 1067.7, 1068.1, 1068.4, 1068.5; none a trio or obbligato sonata), all diagnosed as INPUT differences: a gate end 1.7e-7 to 6.7e-7 past an onset rounded to six decimals (triplet grids), which the census's EPS reads as silent, and five coverage values within 1e-6 of 0.75. Rewiring would move the committed census on re-run for no definitional reason, so the spec's condition for it (exact agreement) was not met. The calibration's same-language check stays a runnable standing comparison of the two. |
| 117 | Does anything consume imitative owner turns before T1? (K10's first decision) | **No: the `entry_rotation` emission moves to T1**, with `every_part_turn`, the causes `entry` / `episode`, item 39's mix precedence and the report tool's imitative proof. Measured by the K10 site map (workflow `wf_9ae7d8ad-e67`): attached to `FormalPlan.owner_schedule`, the turns trip item 39's refusal on every imitative piece with a consort (`mix/resolve.py:104`), make `tools/research/nvoice_parts_ours.py` refuse every imitative piece (it proves turns against the `.trace`'s turn lines, and the `.trace` prints none for an imitative plan; the episode lead is not in the `.trace` at all), and change the plan mirror on 25 inventions. No checker kind reads turns before T1 (item 102), and only the device-schedule tree and the arch print turn lines. A separate plan field would be dark code with an invented contract: which owner and cause an interior cadence bar takes (`OwnerSchedule` tiles every body bar and has no cadence cause), whether an exchange episode hands ownership at `exchange_at`, and the woven path's station leads (W's) are T1's design questions. The K9 precedent (item 102). Corrections recorded with it: `lead_by_bar()` has no production reader (the mix and the trace read `.turns`; §4.1's four readers are T1's), and "the turns feed the checker" (§4.1) is T1's **Landed at T1a (2026-10-02):** the emission and its post-condition (today's predicate asserted as written, plus every voice owning an `entry` turn) in `planner/entry_rotation_turns.py`, called where the check ran; causes `entry`/`episode`; the report tool proves entry turns against `L2 Entry` and reports episode turns as labels; Q1 (N2, I, X, DA, CN, B, CS, SD + performed) byte-identical. |
| 118 | `assert_voice_coverage` folded at K10? | **No. It stays a HARD plan invariant, unchanged**, until the emission lands (T1). `every_part_turn` does not exist, is `report` at the imitative genres, and states a different predicate (a single-owner turn of two bars entered by a marked hand-off). The faithful fold is the emitter's own POST-CONDITION -- every eligible part owns an `entry` turn, every owner is a part of the formation -- which subsumes all four checks and keeps them raising; a `report` fold would weaken a hard check. It never fires on a real plan (the exposition seats every part) **Landed at T1a (2026-10-02):** the emission and its post-condition (today's predicate asserted as written, plus every voice owning an `entry` turn) in `planner/entry_rotation_turns.py`, called where the check ran; causes `entry`/`episode`; the report tool proves entry turns against `L2 Entry` and reports episode turns as labels; Q1 (N2, I, X, DA, CN, B, CS, SD + performed) byte-identical. |
| 119 | The `lead:` block at K10 | **Built with only what K10 reads: `lead: {strategy: round_robin \| woven}`**, exact-keyed, OPTIONAL and validated on every genre (the `duetto:` block's precedent; its reader `brief/brief_resolver_lead.py`), absent = today's `round_robin`. Neither required on the imitative Form nor refused on the others (the first cut, reversed by the K10 spec review `wf_0c2f531e-fe4`): the legality matrix composes a preset on another Form (`invention` on `device_schedule`, `canon` on `imitative`), so either rule would break a legal route. The three imitative genre files state `strategy: round_robin`, the value every piece composes with today. It resolves onto the unchanged `ResolvedBrief.lead_strategy` (same name, position and value): no `.brief` moves (a new field would move every `.brief`, CN included). `lead_strategy` LEAVES the genre-file keys and stays a BRIEF key: a brief may still command `woven` (the composition guide's knob), overriding the block; it is validated and recorded on every Form as today, and a genre FILE carrying it is refused by name before the key allowlist, naming `lead: {strategy: ...}` as the fix (every written `.brief` carries it). The law name (`entry_rotation`), `turns.every_part`, the marks and the rest of §4.1's policy join the block at T1 with their readers (#0380). `entry_rotation` never enters `TENURE_LAWS` or a Form's `tenure_law` (either would make the imitative and canon Forms demand a texture preset) |
| 120 | The exordium's subject frame (S71, §9.3) | **The planning band of the DEFAULT binding's first row** (`data/formations/_defaults.yaml`: the upper part on the harpsichord's right hand, 53-84), for every voice that shares a body; an own-body voice keeps its instrument's band (unchanged). §9.3's "the part's own actuator band (identical at the keyboard)" is identical only at the harpsichord's upper part: the organ (53-96), piano (48-96) and clavichord (48-84) CS duetti compose on 53-84 today, and voice 0's band ranks the exposition's octaves and prices the countersubject's dodge, so a per-part band moves them. The frame stays keyboard D018 debt, stated by name as the swap test's keyboard exemption is (item 3). The harpsichord path literal, `right_hand`, the literal 53, `SUBJECT_MIDI_FLOOR` / `SUBJECT_MIDI_CEILING` and `_load_tessitura_ceiling` leave `src/`; `_find_safe_octave`'s test-only default band becomes a required argument (a default band is a fallback) |
| 121 | "Order only within a body" (S65-S68, A36), "over `order_pairs()`" (S59-S63, A6), "home-group and order pairs" (S73) | **Not at K10: consecutive parts in the formation's PART ORDER across bodies, oriented by `partner_side`** (its interim, item 53; `common/imitative_parts.vertical_order`, which refuses a formation whose body order contradicts its part order, naming T1). `order_pairs()` is empty on duo_2 and trio_3 and drops (0, 1) on obbligato_1, and `home_groups` is empty on every shipped formation, so the rows as written drop the episode register coupling and its non-overlap floor (it fires on every flute_cello episode: flute 66-74 -> 67-74, cello 56-66 -> 56-63), moving every duo_2 CS duetto and the `.trace` band lines of the sinfonia X, published 010 and the CS trio pieces; delete the distinct-body centre pull (it runs only where bodies differ); drop S10/S11 and the three crossing terms between players; and stop oboe_violone and recorder_alto_bassoon refusing at the compass-overlap assert. Restricting any of them to one body is the distinct-body policy: **M4's ruled move**, its row gains them |
| 122 | One companion, one episode lead, one follower (A8, A10, A11, S59-S62, S67) | **The imitative Form's own part rules, `common/imitative_parts.py`** (infra, not `planner/`: the episode planner is executor-layer and the entry attest a checker, and A009 forbids both importing the planner): an entry's COMPANION is the THEMATIC foundation (the foundation where it is eligible, else the last eligible part: trio_continuo's walking bass never leads, 2026-10-03) when the lead is the formation's first part, else the first part (the first exposition entry has none); an episode's LEAD is the thematic foundation unless the previous entry was led by it, then the first part; an accompanying part (outside `eligible`) is refused as a lead; an episode's FOLLOWER is its lead's companion, planned once as `EpisodeSpec.follower_voice` and read by the register events, the episode render (its context, finalise, the pseudo-third, the certified exchange, the free tail) and the recover. NOT `Formation.principal_of` (trio_3 lead 1 and obbligato_1 foundation-led give another part), and not a second partner query on `Formation` beside it (two "who is beside the runner" rules in the topology module, A007). Identical on every shipped formation (the loader puts the foundation last, item 62). The plan's old lowest-non-lead follower (`register_events`) differed from the render's at N=3 lead 0, which no genre reaches (only the invention draws a register frame). The episode lead is an INPUT to T1's owner turns, never read back from them (§9.1 S59's "names its parts from the owner schedule" is circular). An entry's seated parts stay its `octaves` keys in (lead, companion) insertion order, which the `.trace` prints |
| 123 | A7 `voice_exchange_viable` | **The episode's planned pair, ordered by `partner_side`** (the KM must fit the lower band, the CS the upper): identical at N=2. At N=3 it read `register[1]`, a part outside the episode's outer pair (a latent defect), so the sinfonia's plan-only `EpisodeSpec.exchange_at` may change: no woven render, trace line, engraving, invariant or ledger reads it (the owed-interval path sets it independently). Declared in K10's prediction and witnessed. Lead-aware (the KM to the lead's companion) moves bass-led N=2 episodes: not taken |
| 124 | `is_woven`, its sibling (§7 branch 3), `plan_entries` (branch 4), A13 | `is_woven` keys on the pair carrying a THREE-LINE complex (its CS2 triple; the Form clause kept), `WOVEN_VOICE_COUNT` deleted; `_select_row`'s arch gate keys on the frame manifest's own line count, its Form clause kept verbatim (it is what keeps `canon.yaml` out); the dead duplicates `_WEAVE_VOICE_FLOOR` / `_RICH_DISTANCES` in `subject_source_dcp.py` deleted. `plan_entries` asserts two or more rotating parts and a complex line for each (`2 + CS2`); the rotation is the formation's `eligible` parts in part order, and the exposition takes its first pass (also under `woven`, which permutes only the rotation, as today). The exposition-length readers (`1 + voice_count * entry_bars`: `dev_start`, the reservation, the draw, the sounding split) STAY on `brief.voice_count`: the reservation is inherited by both canon Forms (`minimum_body_bars`, `journey_bounds`), so re-keying one reader splits the statement from its canon twin; `build_spans` asserts the first pass has `brief.voice_count` parts. `SEED_FORM_VARIES_VOICE_ORDER` and its now-dead `SEED_FORM_TIER2_SALT` deleted with their docs (address or delete) |
| 125 | N-branches the site map found outside §7's list | `carrier_texture` (`len(assignments) == 2`: the certified carrier is a two-line formula) and the centre pull's `voice_count == 2` (a device of two players): **added to §7's justified list**; both stay (the sinfonia's engraved fragmentation depends on `carrier_texture`), and T1 re-keys the first on the episode's planned sounding-part count with branch 9. `ImitativeModel.resolve_knobs`' `len(inversion_distances) == voice_count - 1` runs for every canon genre too (inherited): untouched |
| 126 | The episode crossing gates (item 86) | **Formation-scoped, built once per episode** (`pair_scope.episode_scope(formation)`: every same-body pair in the body's declared order, rank-named as the gates' refusals read today, no veto bounds -- the gates visit no distinct pair), for `clears_crossing`, `clears_unison`, `_assert_no_episode_crossing` and the unlisted third gate (`_pedal_clears_leader` / `line_clears_constant`, now oriented by `partner_side`, its body test unchanged). Not `formation_scope`, which re-reads `_pair_relations.yaml` on every call; these run once per candidate. `bodies_scope` and the `_check_voice_*` wrappers are deleted with their last callers (their tests re-pointed) |
| 127 | A1, A3, A31, S60, S72 | A1: the pair solve's `is_above` inputs and `follower_is_above` from `partner_side` (the `solver_pair` kernel unedited; distinct pairs by sounding pitch are M4's). A3: **nothing at K10** -- no episode call passes a frozen neighbour, and `solver_path` is canon-shared through `canon_bass` (a CN hard stop). A31: the certified exchange's seam check reads the rep's planned pair (the predicate is symmetric; the frozen DCP untouched). S60: the pseudo-third burst on the rep's planned follower. S72: the seam vertical anchored on the episode's planned lead and follower |
| 128 | M011's last two sites; the lint's gap | `build_header`'s consort-less instrument = the default binding's instrument (`formation_binding.default_instrument()`); its opening-register rank read (no stage owned it) = the first sounding part in part order. **The allow-list is EMPTY after K10** (`sites: {}`: a bare `sites:` parses as None and the lint asserts), as the build plan's K9b line said; K12 keeps it empty and lands the swap test. The lint matches only a literal EQUAL to a stem, so `"harpsichord.yaml"` passed it; the literal leaves `src/` with its site, so none is left. Widening the lint to a `<stem>.yaml` literal rewords M011's ratified enforcement sentence, so it was put to the operator: he ruled YES (2026-09-29), and the lint and the sentence were widened right after K10 landed |
| 129 | `voice_layout` at K10 | `other_outer` deleted with its last reader (the episode path); the exordium's and the episode's rank layouts replaced by formation reads; `skeleton_for`'s unread layout parameter and the dead `voice_count` parameters of `plan_lead_schedule` and `_build_entry` deleted (address or delete). The module waits for K12 |
| 130 | Master's `praeludium` rename (`963bc5c93`) left `data/mined/nvoice/plan_census_2v/plan_population.yaml` naming `toccata_prelude` | The plan mirror and the five kept census tools that load it refused on master. The authored INPUT is corrected at K10; the staged OUTPUT records keep the genre name they ran under (records, never rewritten) |
| 131 | How K10 is cut and witnessed | **One build, one Q1 read**, a transient `# K10-WITNESS` at every converted site (new == old on every call; at A7 only where the episode's pair is (0, 1), the N=3 difference being item 123's declared plan-only one). The owner-turn half moved to T1, so what is left is restatement only; the witness localises a break to its site, as K3b's did. The spec was reviewed adversarially before any code (the K9d precedent) |
| 132 | Item 88 at K11: `FigurationSpec.lead_voice` "with the gait, their last reader" (K11's first decision; site map `wf_396dcec7-065`, 4 mappers + a critic) | **The gait stops reading it; the FIELD and its literals go at K12.** The gait is not its last reader: `register/melody_skeleton.build_frame` (the dormant surface package, deleted at K12) reads it too, and the two surface tests reach it with a scoring that carries NO formation (`tests/surface_fixtures.py` `harpsichord4_scoring`), so it cannot be moved onto the formation without converting code K12 deletes. The deletion also edits every writer -- `figuration_span_plan`, `prelude_arch`, `device_schedule_device_isa`, `solo_line_walk_grid` (C, V), `chromatic/panel_render`, the closed canons' `canon_spans` / `canon_engine_model`, `dto_builders` and about 38 test literals in 22 files -- which K12's all-sets Q1 (a CN move a hard stop) and the chromatic probe prove. By analysis it is byte-inert (41 constructions, every one by keyword; never repr'd, dumped, hashed or traced; not in the `ResolvedBrief`). At K11 the field's comment is restated ("read only by `register.melody_skeleton`; deleted with it at K12") (K12b: done, item 156; `melody_skeleton` converted, not deleted, item 154) |
| 133 | Item 51 at K11: the gait constants, and `melody_skeleton`'s substitution | **`GAIT_MELODY_TARGET_MIDI` and `FIGURATION_LOWER_TARGET_MIDI` are deleted at K11**, every gait reader moved to the gait's seat-target file (item 134). Their only other reader is `register/melody_skeleton.build_frame`'s per-bar DEFAULT (a span whose `register_targets` / `bass_targets` fall short took 67 / 52): the silent substitution the operator ruled out ("absolutely strict and canonical, no exceptions": `planner_authority_specs.md` S17 item 5, deferred only because "output can move"). That premise does not hold (the K11 spec review, `wf_0e131042-813`): no genre declares `surface:`, so no compose reaches `build_frame`, and every test that does stamps a target for every bar (`tests/surface_fixtures.melody_led_spec`). So the substitution becomes the ruled ASSERT at K11 -- the span carries a register and a bass target for every bar, as `span_frame.fig_register_target` has asserted since K4 -- with a must-reject fixture; byte-inert. `build_frame`'s rank reads (`spec.lead_voice`, the layout's bass) stay until K12 deletes the module (item 132). Deleted with the constants, found by the map: `GAIT_MELODY_CORE_COUNT_RANGE` (no reader since D3 deleted the melody core) |
| 134 | S3.3 / S55-S57: the gait's seat targets as data, and how the Form names them | **`data/seat_targets/gait_2v.yaml`, keyed by owner SELECTOR (`first_in_order: 67`, `foundation: 52`), `principal_lift: 0`**, named by `gait.gait_parts.SEAT_TARGETS`, a module constant of the gait's part resolver, its one reader (the tests read the file through it). Item 45's reason binds: S3.3's shape keyed by part NAME (`{melody: {upper: 67}, bass: {lower: 52}}`) would refuse a dance given a duo_2 or one_player_2 consort (`line_1` / `line_2`) where it composes today. The lift is 0 because the gait seats no principal above a runner (`seat_target` is always called with `above_runner=False`); 0 is a legal value, so the shared loader is unchanged. The name is never a genre or brief key: `brief_dump` writes every `ResolvedBrief` field into every `.brief`, and `annotation/provenance.brief_hash` hashes the whole brief into every engraved header, so a new field would move every Q1 set; and the periodic Form has no texture preset (`requires_texture` is False) to carry it as the spun Forms do. The file name names no dance (M010) |
| 135 | S54-S57: the gait's parts, and the drone's coverage | **One resolver, `gait/gait_parts.py`**: `GaitPart(part, instrument, seat_midi)` (frozen) and `gait_parts(scoring) -> (melody, bass)` -- the melody is the formation's first part (the periodic Form plans no owner: items 35, 64), the bass its foundation (item 62), each part's instrument its `Scoring.assignments` row and its seat target `seat_target(seats, part, above_runner=False)` on `gait_2v` resolved on the formation; it refuses a scoring without a formation and a formation whose first part is its foundation. `render_model_body` calls it once per piece and hands the two parts to `render_gait` in place of the scoring (item 48, "handed explicitly"); `_drone_pitch` (S54) reads the bass part's instrument and seat through the SAME call, so the drone's part and target reads are the statements every gate compose executes, although no preset sets `bass_drone`. The parts travel as bundles because the gait sits at its limits: `gait_span.py` 79/80 statements, `_bass_beats` at M001's 10-parameter cap, `_emit_gait_bars` at 16 (pre-existing); with the bundles `_emit_gait_bars` falls to 14, `_bass_beats` stays at 10, and the foundation's seat reaches the bass search as `GaitBassBeat.target_midi`. The `.trace`'s `L2g Gait` line keeps printing the part indices (`v0` / `v1`) |
| 136 | A25: `gait_bass` refuses a bass at or above the melody, "body-blind" -> "only for a shared pair" | **Restated: the refusal stays unconditional.** It is not only L004's order rule within one player: every interval of the bass search is `(melody - bass) % 12` (the consonance test, the seam's imperfect-consonant test, the perfect-class rank), which is right only when the bass sounds BELOW, and the `>=` also refuses the unison. Gated off for a distinct pair as written, a dance on a duo_2 consort would admit a bass above the melody and read a fifth above as a fourth below: a wrong branch no caller wants (L021). Identical on keyboard_2 either way. The rule's docstring states it as the gait's interval frame, and the witness proves `pair_class == shared` on every gate compose. The distinct-body gait (its intervals oriented by `partner_side`) has no stage while the dances are shelved (M4's scope is the imitative and woven paths): it is the work of whichever stage first seats a periodic Form on distinct bodies |
| 137 | A34, A3, and the gait's dead code | **Deleted:** `gait_walk_line`'s dead branches (`_bass_line_pos`, `_first_legal_bass`, `figure_at`, `figure_before`, `_walk_bass_pitches`; no production caller) with their now-orphaned constants `FIGURATION_BASS_INVERSION_OFFSETS` / `FIGURATION_BASS_ROOT_BIAS` and the one test check that called `_first_legal_bass`; the dead development frame and span (`gait_dev_frame.py`, `gait_dev_span.py`, item 51; no caller since D3) with their facade re-exports and `render_gait_development`; and `_seam_bass_position`, whose only callers were the development span (its two `gait_test` checks go with it). The live `_walk_parallel` is SYMMETRIC (`is_parallel_perfect_pair` compares `abs(a - b) % 12` and a same-direction test), so A34's "by body order" is naming only: its docstring names the upper and lower lines. **A3's gait half is discharged by the deletion**: the gait's only frozen neighbour was the development span's; `solver_path` and `canon_bass` are untouched (canon-shared) |
| 138 | The rank reads K11 leaves on the periodic path | **Three, all shared with other Forms, all K12's** (the rank-API deletion converts them): `cadence/cadence_render_pipeline.py`'s template-close layout (the dances' medial and final stamps), `annotation/build_header.py`'s score lines, `checker/pair_scope.PairScope.names` on the scoring-free path; plus `melody_skeleton.build_frame`'s (item 132). K11 therefore does NOT claim "no rank reader left on the periodic path"; K12's grep does (K12a: converted -- four reads, not three, and nine more importers, item 155) |
| 139 | How K11 is cut and gated | **One build; a transient `# K11-WITNESS` at every converted site**: in `render_model_body`, right after its one `gait_parts` call (only dance composes reach it), the bass part == the layout's bass, the two seats == 67 / 52, and `pair_class == shared`; in `render_gait`, the melody part == `spec.lead_voice` on every span; in the bass search, the first-beat target == 52. `gait_parts` itself carries none, so its own tests (a duo_2 consort; the past-the-loader formation) run beside the witnesses without tripping them. Only three of the five periodic machinery tests execute K11 code (`gait`, `periodic`, `render_outputs`: 24 minuet composes on keyboard_2, key C); `tempo_term` and `assembly` run none, and hornpipe and sarabande resolve the default binding to the same keyboard_2 formation. The drone's reads are `gait_parts`', the same pure call on the same scoring, so the `render_model_body` witnesses cover them. The surface tests run the skeleton's new assert, its accept path and its must-reject. **Plus ONE Q1 read** (all sets, performed pass, and the plan mirror and chromatic probe beside it): no dance is composed, but K11 edits `common/constants_figuration` and the `common.constants` facade, `melody_skeleton` (imported by every compose) and a docstring in the closed `canon/canon_bass.py`; predicted identical. **Falsifiability (item 67's method):** no witness can fire on a loadable formation (item 62: the foundation is last), so `gait_parts` is tested on a formation built past the loader with `tests/formed_scoring.with_foundation` (keyboard_3_rh, the foundation moved to part 1, where a rank read gives part 2) to prove it reads the FOUNDATION, with must-reject fixtures (no formation; the first part the foundation). Found on the way and fixed, not filed: `tools/allgenres.py` composed every genre file, the four shelved dances included (the operator's 2026-09-21 ruling forbids a sweep); its roster now skips the shelved presets and reports them, and `--only` refuses one by name |
| 140 | W's owner-turn half: "station leads emit owner turns" and "stretto lead, follow and dwell read the schedule" (the W row, S74, A16-A20; item 117 decided the same question for the entries; W's site map was read inline, no agent) | **Both move to T1.** The woven path is the imitative Form on a three-line complex (item 124): its plan carries no owner schedule until T1 emits one (item 117), so there is nothing to read, and an emission now would trip item 39's refusal on every consort sinfonia (`mix/resolve.py`). "Read the schedule" is not faithful as written either. Measured on W's baseline: published 010's bar-20 stretto is PLANNED with the subject in part 1 (`L2 Entry bar 20 Dm stretto voice=1`, which the mix's `lead_timeline` follows), while the weave has always led a stretto from the foundation, the first part answering a half-bar later and part 1 holding the dwell (010 bar 20: part 2 D3 F3 G3 A3 ..., part 0 the same subject two octaves up, part 1 one held F3). X's sinfonia and the two CS sinfonias plan the foundation at their bar-27 strettos, so they agree. Reading the planned lead moves 010, and a middle-part lead has no dwell "between" its pair, so the device itself changes: that is T1's per-station role plan with `stretto` as a co-run cause (§4.6), a ruled move (010: his call). At W the stretto's parts are restated by FUNCTION (item 142). The 010 disagreement (its trace and its mix name part 1; its notes put part 1 on the dwell) is reported to the operator, T1 its owner |
| 141 | Where the weave's parts come from | **One resolver, `weave/weave_parts.py`**: `WeaveParts(order, first, foundation)` (frozen) and `weave_parts(scoring)` -- the scoring's seated parts top to bottom by `common.imitative_parts.vertical_order` (part order until T1's windows; a formation whose body order contradicts it is refused there, naming T1), the formation's `first_in_order()` and its `foundation()`. It travels as a REQUIRED field, `WeaveComplex.parts`: the complex already carries each part's register plan (compass, band, centre, apex), and the search cannot take a new argument (`weaver_search._try` is at M001's 10-parameter cap). `complex_from_scoring` resolves it, and so does the arch gate's complex (item 145); the Example A, B and C complexes state theirs as data (each its own register plan, top to bottom); there is no default (a fallback). The WHO reads (the stretto's lead and follower) take the FUNCTIONS, as K10's `episode_lead` does; the WHERE reads (above, below, between, the tessitura roles) take the ORDER. Identical on every shipped formation: the loader keeps the foundation last (item 62), and part order is the vertical order |
| 142 | The converted sites (S74, A16-A20, §9.5's rest pass) | **A16** `weaver_station.stretto_candidates` `(n - 1, 0, n - 2)` and **A17** `weave_stretto.stretto_entries` `(2, 0, 1)`, two statements of one rule, become ONE, `weave_stretto.stretto_parts(parts)`: the foundation leads, the first part follows, the one part between them in `parts.order` dwells. `stretto_notes`: which subject sounds upper, and the dwell-between assert, by `parts.order` (was the index comparison). **A20** `weave_episode.sequence_models`: the top cell seated and placed on `parts.order[0]`, the bottom cell on `parts.order[-1]` (was 0 and 2). **A19** `weave_dwell.support_side`: by `parts.order` (a new `parts` argument). **A18** `weave_march.march_notes`: the weaving pair in `parts.order` (was `range(n)`); `weaver_episode.march_candidates` maps `weave_support.support_order`'s ROLE indices onto `parts.order`, the roles being the grammar's `treble, inner, bass`, top to bottom (`weave_support._ROLE_BY_POSITION` becomes `weave_parts.TESSITURA_ROLES`, the one statement the rest pass reads too). **§9.5** `weave_rest_pass._TARGET_BEATS` keyed by those roles, each part's target by its place in `parts.order`, graded bottom part first (was voice 2, 1, 0), with an assert that the complex has three parts (the targets name three roles; every caller weaves three, §7 branch 5, like A21's march assert; for another count the old dict silently graded some voices and not others). The docstrings that define a voice index as a register position (`WeaveComplex`, `weave_register`, `weave_dwell`, `weave_support`) restated: the index is a PART; `parts.order` places it. Kept: `weave_plan.compose_example_a`'s literal roles (Example A's authored itinerary on its own register plan, demonstration data), `weave_measure_roles` (measures per index, names no role), and the HOME ORDER (part i holds line i: `weave_entry._home` and `_stmt_clean`, `weave_displace.displacements`' home, `weaver_station.statement_candidates`' home fallback), a REGISTER read (S over CS1 over CS2 top to bottom, the orientation the level, repair and displacement tables certify), identical while `parts.order` is part order; T1 converts it, re-keying those three table memos, when `parts.order` may differ |
| 143 | S75 `stack_seat` | **The weave has no production read of it.** (Its deletion also left `weave_line.transposed` with no caller: deleted with its two test uses, address or delete; no canon module calls it, and Q1's CN set proves the canons unmoved.) Its one weave use, `weave_place.place_stack`, has no caller but one calibration check (`weave_realizer_test.check_orbit_is_fully_clean_under_the_certified_seating`): deleted (address or delete), the check re-pointed to `theory.stack_seat.seat_triple`, the certifier's own geometry, which stays with the frozen DCP library (A31, R10). `weave_place` falls from M008's cap (80) |
| 144 | S48's W half (the final's lines to parts by the planned gather seats) and S74's "home group" | **T1.** No woven formation carries drawn homes or a home group before T1: `trio_3` and `obbligato_1` homes are `band_centre`; `keyboard_3_rh` (the sinfonia on `harpsichord3`) declares `artefact_row` homes, the only kind that carries a gather (item 61), but no weave reads them (the window is the band midpoint on every woven formation, `weave_register.window`) and its close order is its one body's order; and `home_groups` is empty on every shipped formation (item 121). So there is no gather seat and no group to read. The window's centre stays the band midpoint (`weave_register.window`), which T1 replaces with the drawn home (§3.4); K6's close order stays the final's line-to-part rule |
| 145 | The arch gate's register (§3.4: "At K1 it is routed through `weave_register.window`") | **Not built at K1** (§9.5 gave the gate's CENTRE to T1): `subject_source_register_admits._register_frame` restates the midpoint rule itself, a second statement of the weave's register (A007). **Routed at W through `weave_register.register_dicts`** (one definition, identical), its complex given `weave_parts(scoring)`. §3.4's sentence corrected. T1 still owns the drawn-home centre and the two-end rule |
| 146 | The episode-model memo (found by W's site map) | `weaver_episode._models` keys on the material, key and metre only, while `sequence_models` seats its cells in the top and bottom parts' bands and centres (the orbit, displacement and repair tables read `certify_complex`'s cleared bands and key on `certified_seating`, #0379): two scorings in one process would share one table. W makes the table read `cx.parts`, so its key gains the parts' order and every part's band and centre (a superset of the two outer parts' seats it reads). Byte-identical for every compose (one scoring per process). Fixed, not filed |
| 147 | How W is cut and gated | **One build; a transient `# W-WITNESS` at every converted site**, each CONDITIONAL on the old read's premise (the dense parts: `order == range(n)`, first 0, foundation `n - 1`), so the new tests that build a past-the-resolver `WeaveParts` run beside them; none in `weave_parts` (K11's lesson). The witnessed smoke: the weave tests (`tests/weave_*_test.py`, `tests/weaver_search_test.py`, `tests/driver_weave_test.py`), set X and the CS and B composes. Then ONE Q1 read (all sets, performed pass) with the plan mirror and the chromatic probe, predicted identical: the mirror plans no weave, the probe composes none, and the canons import only `weave_gate` / `weave_line` / `weave_note`, which W does not edit. Falsifiability: `weave_parts` on a formation whose foundation is moved (`tests/formed_scoring.with_foundation`), with must-reject fixtures (no formation; the bodies reversed, `with_bodies_reversed`, refused naming T1; a complex whose parts are not its voices); the pure site rules (`stretto_parts`, `support_side`, the rest pass's targets, the march's pair) on a `WeaveParts` whose order runs bottom part first, each proven to read it |
| 148 | His ruling on 010's stretto (2026-09-30, answering item 140) | **"Fix mix after W": a small separate stage, WS, right after W and before K12.** At 010's bar 20 the bassoon states the subject and the flute answers it a half-bar later over the bass recorder's one held note, but the plan names the bass recorder as the entry's lead, so the mix (`mix_resolve_timeline.lead_timeline` and the subject-statement exemption `entry_lead_intervals`, both read from `EntrySpec.lead_voice`) keeps the recorder forward and ducks the two parts that state the subject -- against the exemption's own rule ("the stretto is the point, so both subject voices stay un-ducked"). WS makes the mix follow what sounds: notes unchanged; 010's `.human.mid` mix and its stretto `.trace` line are its DECLARED moves (and any other woven piece whose planned stretto lead is not the one the weave realises); Bob cannot read a mix, so the render goes to him (the audition folder, asynchronous veto). Designed at WS's start (the weave decides at placement whether a planned stretto deploys or substitutes a statement, so the plan alone cannot name the sounding parts). T1 still owns making a stretto honour its planned lead (item 140) |
| 149 | His ruling on agents in this lane (2026-09-30) | With ultracode on, asked whether W should keep the few-agents rule, he chose **"Use more agents here"**: reviewers and writers fan out where they add something (parallel writers on disjoint files, a built-diff reviewer); processes still run at 32 workers |
| 150 | WS: how the mix learns what a woven stretto SOUNDED (his ruling, item 148) | **The weave's search records every stretto it deploys, and the mix reads that record.** Only the search knows whether a planned stretto deployed (on `weave_stretto.stretto_parts`: the foundation leads, the first part answers) or was substituted by a statement on the planned lead (`weaver_station.entry_candidates`); the notes carry no role (`weave_note.to_notes`). So `weave_itinerary` / `weave` return a `WovenBody(surface, strettos)` (`weave/weave_deployed.py`: `DeployedStretto(bar, lead, follower, delay)`, one per deployed stretto station, recorded in `weaver_search._try` where the station's candidate is accepted, from the parts the candidate's coordinate carries); `weave_realise.realise_notes` passes them on with the notes; `driver_weave._weave_body_substituting` returns them with the pair that played and traces one `L2w Stretto` line each; `driver._render_body_stages` writes them onto the plan: the planned stretto entry at that bar gains `EntrySpec.sounding_parts = (lead, follower)`, a new field defaulting to None (every other entry and Form). Read ONLY by the mix: `lead_timeline` takes an entry's first sounding part as the phrase leader, `entry_lead_intervals` exempts every sounding part over the entry's span (the stretto ruling the exemption already states: both subject voices stay un-ducked). NOT by rewriting `lead_voice`: the weave reads it to seat a substituted statement, the annotation labels it (a rewrite would move 010's `.ly` and `.mxl`), the attests read it, and the trace printed it before the body was realised. `EntrySpec` takes the field and nothing else (`common/domain_plan.py` is at M008's cap): its shape is asserted where it is read (`mix_resolve_timeline._subject_parts`) and guaranteed where it is written (the `DeployedStretto` it comes from asserts two distinct parts) |
| 151 | WS's declared moves | Every woven piece whose planned stretto DEPLOYS: its `.human.mid` (the mix) and its `.trace` (one `L2w Stretto` line per deployed stretto). On Q1, the four woven pieces all deploy theirs, so each `.trace` gains one line; the `.human.mid` moves in THREE: published 010 (from bar 20, its last entry, to the end: the phrase leader moves from the bass recorder, holding one note at bar 20, to the bassoon; in bar 20 the bassoon and the answering flute are both exempt from the duck), X's sinfonia and CS `recorder_trio` (bar 27: the planned lead is already the foundation; the answering part becomes exempt). NOT CS `flute_harpsichord`'s: its flute never ducks (the accompaniment rule gives ducks (False, True, True)) and its leader is already the foundation, so no voice's spans change. The scope is wider than his words named (010): every deployed woven stretto ducked its answering part, against the exemption's own stretto rule that his ruling cites, so the fix covers them all. Every `.note`, `.mid`, `.ly`, `.mxl`, `.brief` and `.formation` unchanged; every non-woven piece identical. Measured on the way, NOT changed: the duetto's and invention's strettos (the entry renderer) exempt only the planned lead, so on a consort their answering part is ducked the same way (the plan names it only as an `octaves` key); nobody ruled that mix, so it is put to him (the report; he ruled it 2026-09-30, item 163, built at WS2, items 164-168, which also widened the exemption to the whole answer on both paths) |
| 152 | Who judges WS | Not Bob: a mix is outside the notes he reads. The render of 010 goes to him (the audition folder, with a README naming bar 20), an asynchronous veto; republishing 010 is his call |
| 153 | How WS is cut and gated | One build, no witness (a declared move, not a restatement). `weaver_search` is at 79 of M008's 80: `_next_chunk` and `_end` move first to `weave/weaver_search_steps.py` (byte-inert). Gate: the new field's and the record's tests (a deployed stretto recorded, a substituted one not; the mix's leader and exemptions from `sounding_parts`; the plan amendment refuses a stretto recorded at a bar with no planned stretto); the weave, mix and driver-weave tests (`_try` records a stretto only on the successful path); ONE Q1 read (all sets, performed pass) in which exactly the four woven items' `.trace` (one `L2w` line each) and three of their `.human.mid` (010, X, CS `recorder_trio`) differ; the plan mirror and the chromatic probe identical. 010's engraved analysis still names part 1 at bar 20 (the annotation reads `lead_voice`): T1's, with item 140 |
| 154 | The dormant SURFACE package at K12 (item 10, S94, A30; K12's site map `wf_6fdbcdee-757` found that item 10 overrides two rulings it never cites: #0372's Resolution, 2026-09-21, 'deleting the dormant code was refused', and `workflow/todo.md`'s 2026-09-14 TRIGGER, 'unshelving the dances must resuscitate the surface algebra') | **His ruling, asked in chat 2026-09-30: "Keep it, convert".** The package, its brief field (`surface:`), `domain_surface`, `domain_arioso`, `GaitVariant`'s head fields, `theory/gestures*` and `gait_renderer`'s re-exports STAY; #0372 and the todo trigger stand. K12 converts `register/melody_skeleton.build_frame`'s two rank reads instead: the melody part `spec.lead_voice` becomes `scoring.formation.first_in_order()` (the gait's melody rule, item 135) and the layout's bass becomes `scoring.formation.foundation()`; the surface fixtures' `harpsichord4_scoring` is formed on `keyboard_4_rh`. So item 10 now deletes only the `instrumentation:` key path, and no `.brief` loses a `surface: null` line |
| 155 | The rank API's readers (S01, item 138, restated: there are FOUR shared reads on the periodic path and nine more importers the rows never named) | **Converted, each identical on every shipped formation, the module deleted LAST:** the template close reads `spec.octaves` in INSERTION order (the planner writes `first_in_order()` then `foundation()`, as `entry_renderer` reads `EntrySpec.octaves`; item 63's 'min/max' was a rank read by another name, and the renderer cannot read the formation: the imitative seam gate calls it with `scoring=None`); the mix's `carrier_timeline` takes the formation's first part, threaded `driver_outputs` -> `resolve_mix_plan` -> `_timeline` -> `carrier_timeline` (item 35 restated: no layout, no literal 0, A26); `build_header`'s score lines over the sorted sounding parts; `staff_home_planned`, `register_driver_step`, `texture_plan`, `spun_gesture` over `scoring.assignments`; `realize_authored` and `dto_builders.a_textured` over the formation's first part and `principal_of`; `tools/research/plan_census_candidates.carrier` over `first_in_order()` (the only tool reader left: the kept census tools already read `constants_rank`, so 9.5's kept-tools row is stale). **`PairScope.names` KEEPS its RANK words** through `voice_full` over the present tuple (`PAIR_DEFAULT` and `episode_scope` name by rank by design, items 85, 126): converting it to `Formation.label_of` would move gate details and logs. So the K12 row's 'a grep finds no rank reader left' is restated: no `VoiceLayout` API is left; the report's rank WORDS stay |
| 156 | `FigurationSpec.lead_voice` (items 88, 132) | **Deleted** with its 12 src writers (the closed canons' `canon_spans` / `canon_engine_model` licensed by name) and 32 test literals in 21 files; the proof is an AST scan (no `FigurationSpec(` / `a_figuration_spec(` call carries it), not a word grep (`lead_voice` lives on `EntrySpec`, `EpisodeSpec` and the weave too). Its last reader, `melody_skeleton`, converts first (item 154) |
| 157 | `Scoring.preferences` (items 96, S01) | **Deleted**: no reader anywhere; its writer `driver_scoring`, `a_scoring`'s parameter, about 30 test literals, and the Tier-1 `Scoring` BNF (`grammar.md`, which also gains the `formation` it omits) |
| 158 | The `instrumentation:` key path (items 10, 21; 9.5 called it 'unused') | **Its live readers convert first, then the path goes atomically.** `ResolvedBrief.instrumentation` has consort-filled readers (`canon/canon_compass` x2, the DCP draw's consort and arch gates and `_draw_binding`, `brief_resolver_canon`'s voice bodies, `build_header`, `driver_resolve`'s assert); each converts to the EXACT one-actuator-row test, a new `FormationBinding.single_line_stems` (a body or `pair_class` test would move the CS duetti on harp and violin_duo; 'consort is not None' would switch the gates on for the keyboard consorts). The canon files are licensed by name (a CN move a hard stop). Then the field, its allowlist entry and its resolver go in ONE step (the brief round-trip and key tests force it). DECLARED: the `.brief` diffs the spec measures, and the INPUT consequence -- a pre-K12 `.brief` given to compose directly is refused on the retired key (the #0440 pattern); publish_folder's projection keeps every published piece recomposable (runbook qualified) |
| 159 | M011's pitch-literal half (found by the critic) | `checker/pair_scope._DEFAULT_RANGE = (29, 89)`, the harpsichord's sounding compass as a literal in a file K12 edits, becomes the default binding's body compass (identical); items 85/93 and S8.2 reconciled. **RESTATED at K12c (2026-09-30, his answer "Checker has no default"):** K12a read that compass in the checker through `driver_capability.part_instrument`, which put an instrument builder in the DCP subject sweep's import closure (the sweep imports `checker.pair_scope`) and turned `tests/sweep_no_instrument_test.py` red on master (the guard of `counterpoint_solver_legal_set.md` sec 20, which predates K12a; K12's targeted selection missed it). The sweep never READ the range -- every sweep check passes explicit unbounded ranges -- so no subject was ever sized by an instrument. So the checker holds NO range: `PairScope.default_range` is deleted and `range_of` refuses a voice its caller leaves unbounded; the compass moves to `driver_capability.default_voice_ranges(notes)`, read by the callers that relied on it (the corpus proof, four tools, and the tests through `tests/scoring_free_faults.py`), while the exchange lift, which reads only the crossing verdict, bounds its voices by `FULL_MIDI_RANGE`; every other engine caller already bounded every voice (the entry planner by its scoring's compass, the weave and canon gates by a full compass, the certifications and the statement gate unbounded). Byte-identical by construction: each caller that read the default now states the same value |
| 160 | The swap test (9.3, item 13) | (SUPERSEDED by item 162: moved to T1.) **Lands at K12, `tests/formation_swap_test.py`, as the ratified wording scopes it** (formations whose homes are compass positions), with its must-reject fixture (a literal apex). `duo_2` and `one_player_2` fall out of scope by HOME KIND (keyboard `artefact_row` homes) though they are non-keyboard duos: named in the test's census with the reason, and reported to him as D018 debt (not a rewording of M011) |
| 161 | How K12 is cut and gated | **Two commits.** (The strip runs after K12a's witnessed Q1 and BEFORE K12a's commit, so no commit carries a witness; K12a then gets a post-strip Q1.) **K12a** -- every conversion (items 154, 155, 158's readers, 159) with a transient `# K12-WITNESS` beside each, the fields and the module still live: Q1 all sets identical in EVERY file, `.brief` included, the plan mirror and the chromatic probe identical, 0 firings. **K12b** -- strip, then delete in dependency order (the `lead_voice` field, the `instrumentation:` group, `Scoring.preferences`, the `voice_layout` module LAST), then the docs (the swap test moved to T1, item 162): Q1 identical but the declared `.brief` lines; the deleted-name grep with `--untracked` (exempting the historical string in `nvoice_finals_census.py:278`, `tools/composition_guide/digests.json`, `tools/lab`), the AST scan, pyflakes, targeted tests, lawcheck, M008 |
| 162 | His rulings on the swap test (2026-09-30, asked in chat after K12's spec review) | **"Move it to T1"**: K12 lands NO swap test and M011 stays 'owed'. The ratified method is a COMPOSE-level twin ("compose on a test instrument a fifth lower, and every register decision must move with it"); a decision-level test would narrow it, and a full twin fails today on two fixed numbers -- the weave's muddy-bass floor (`weave/weaver.py` `_MUDDY_FLOOR_MIDI = 40`) and the shared-body exordium frame the flute+harpsichord hands use (`exordium_octave.shared_body_frame`, item 120). T1 builds the full twin with the first new formation in hand. **And: the muddy floor is an INSTRUMENT range, not an acoustic fact** ("Instrument: should move"): it comes from the instrument's data and moves with it -- a note-move (a woven piece on another bass instrument may lift differently), owned by T1 with the twin. Item 160 is superseded by this item |
| 163 | His answers after K12 paused (2026-09-30) | **Do not republish 010** (the approved WS mix stays on master). **Fix the duetto/invention stretto duck the same way as WS**: a non-woven stretto entry names both sounding parts (the lead and its companion, `EntrySpec.sounding_parts`, read only by the mix), as a small ruled mix stage WS2 after K12 lands; declared moves = the `.human.mid` of the consort duettos/inventions with a stretto; a render to him (Bob cannot read a mix) |
| 164 | WS2: where a block-path stretto names its sounding parts (his ruling, item 163; his answer 2026-09-30, asked at WS2's start: "Yes, both strettos") | **Where the body is realised, as WS does -- not in the planner.** The entry planner knows both parts (`_best_candidate_for_treatment`: the lead and `companion()`), but it plans woven and block pieces alike, and on the woven path the WEAVE decides which parts sound a planned stretto (item 150): a plan-time value would be false there, and `sounded_strettos` refuses a field already set. The block path's entry renderer realises a planned stretto EXACTLY on its lead and the one companion the plan seats (`spec.octaves`' keys in insertion order, item 122). So `driver._render_body_stages` returns the block plan through `entry_renderer.rendered_strettos`: each `stretto` and `mirror_stretto` entry's `sounding_parts` becomes `(lead, companion)`, read through `common.imitative_parts.entry_parts(spec)`, the seating rule the renderer sounds the entry on (extracted from `entry_raw`, and read by the checker's attests too), so the record and the sound cannot disagree. Both treatments (his answer): the mirror stretto's follower states the subject's inversion, and the exemption already counts an inversion entry's lead as stating the subject. Every other treatment's companion plays cs1, the inversion's counter-line or cs1's head (`entry_renderer_treatments`), never the subject, so it stays `None`. Refused where written: a stretto seating no companion, and a stretto already carrying sounding parts. No trace line: `L2d Entry` already prints the treatment, the delay and the two parts in order (`octaves={lead: .., companion: ..}`), so every `.trace` is unchanged |
| 165 | WS2: how long a stated subject stays un-ducked (his answer 2026-09-30, asked at WS2's start: "Whole answer, all paths") | **The exemption spans the entry's SOUNDING window, on both paths.** Measured at `cdb9fcb5a`: every Q1 stretto's answer runs past its entry's claimed bars (delay 1/4-1/2, `overhang` 1/4-1/2; in the Q1 duetti HALF the answer), while `entry_lead_intervals` exempted only `[(bar-1)*bl, (bar-1+entry_bars)*bl)`, a window older than #0500's overhang and #0526's slide. So WS's own woven answers already stepped down mid-statement (published 010's flute: its last 3 answer notes at CC7 71 against 127, about -5 dB, in the render he approved), and WS2 on that window would have stepped every duetto answer down about 2 dB for its last half-bar. The window is now `[claimed + start_offset, claimed + entry_bars * bl + overhang)`, stated ONCE in `common/entry_window.entry_window` and read by the entry renderer (`entry_raw` and `render_entry` each restated it), the checker's span grid (`driver_spans.plan_spans`, a third restatement) and the mix. The lead timeline is unchanged (the phrase leader by the entry's claimed start). On the woven path the window is the PLANNED one: exact where the weave deploys at the planned delay (010: 1/2), over-covering by the difference where it deploys earlier (X's sinfonia and CS `recorder_trio`: 1/4 against a planned 1/2, so the answering part stays forward a quarter-bar past its subject); T1 makes the woven stretto honour its plan (item 140), which makes it exact |
| 166 | WS2's declared moves (measured on his Q1 at `cdb9fcb5a`, `D:\q1\k12b`; CORRECTED by the spec review `wf_69e7ad4e-89c`, which reproduced every Q1 consort item byte for byte and simulated WS2 in the mix) | **The `.human.mid` of 13 pieces, on the answering part's channel, inside its entry's window.** The mix's ROLE (lead or duck) sets three things there, not one: the CC7 ride, each note's velocity (the duck's `velocity_trim`) and its played length (the duck's cushioning fill against the lead's own; `exordium_played_length._performed_note`, render_mix S5.1); where a consort samples its dynamic curve at note boundaries, CC1 points move with the lengths. So a consort whose ride is flat still moves (the first draft declared CC7 alone and 11 files). The continuation prompt's "keyboard pieces do not duck" was WRONG for keyboard CONSORTS: harpsichord, clavichord, organ and piano carry the ride (CC7 101/113/127, the following hand 1-2 dB down; #0482 put it in the MIDI on 2026-09-18) and the role's velocity and length. Only the consort-less pieces (the default binding: the R, I and N2 inventions) carry no mix. Moves: (a) block strettos -- published **004** (harpsichord; bar 17 mirror, part 1 over [16, 35/2); bar 43 stretto, part 0 over [42, 87/2)), published **005** (bar 15 mirror, part 0 over [14, 61/4)), X's duetto and the CS `clavichord`, `florence`, `flute_cello`, `organ` and `piano` duetti (bar 23 mirror and bar 44 stretto, part 1 over [22, 47/2) and [43, 89/2)), and the CS `recorder_duo` and `violin_isolation` duetti over the same windows, their ride unchanged (`recorder_duo` seats part 1 at -7 dB, below any duck; `violin_isolation` has no duck depth) but their answering part's velocity and length moved; (b) woven strettos, the answering part now also over the overhang -- published **010** (part 0 over [20, 41/2); part 1 stays ducked but its ride there rises from -8 to -5 dB, its level beside two leaders, because the follow reference is the loudest leader's seat, render_mix S4.3, and the flute is seated 3 dB above the bassoon), X's sinfonia (the same, over [27, 55/2)), CS `recorder_trio` (part 0 over [27, 55/2), CC7 alone; its seats are equal, so part 1 does not move). NOT: CS `flute_harpsichord` (the flute never ducks; the leaders over the overhang are unchanged), the refused CS items (harp and violin_duo: the S10 overlap; oboe_violone and recorder_alto_bassoon: the compass), every consort-less piece. Every `.note`, `.mid`, `.ly`, `.mxl`, `.trace`, `.brief`, `.formation`, `.artefacts` and log identical. Published 004, 005 and 010 move: republishing is his call (010 stays unpublished, item 163) |
| 167 | Measured on the way, NOT changed | `driver_sidecar._thematic_spans` gives the HUMANISER's voice balance the same claimed-bar window (every note in an entry's claimed bars is 'thematic'), so a stretto's overhang notes miss that boost. A different subsystem from the mix (the ruling named the duck), a gap nobody has heard, and under 2% of notes (two strettos' overhangs per duetto): E011, not changed. `annotation/build_running._entry_spans` labels the engraved analysis by claimed bars: notation, not sound, unchanged |
| 168 | How WS2 is cut and gated | One build, no witness (a declared move, not a restatement). The code: `common/entry_window.py` (new); `common/imitative_parts.entry_parts` (the seating rule, which the entry renderer, `checker.entry_attest._follower_voice` and `checker.device_attest_recover` each restated; now read by all three, byte-identical); `entry/entry_renderer.py` (`rendered_strettos`, the window read); `driver.py` (the block branch returns `rendered_strettos(plan)`); `driver_spans.py` (the entry span from `entry_window`, still 79 statements: M008 does not count imports); `mix/mix_resolve_timeline.py` (the window). `common/domain_plan.py` gains comments only (it is at the cap). `checker.entry_attest.span_shortfalls` keeps its GRANT (`entry_bars * bar_length + overhang`, the window's end measured from the claimed bar, the quantity its report prints), named in `entry_window`'s docstring. Gate: the new functions' tests with their must-rejects (an empty window; two companions; a stretto seating no companion; a second write), the agreement tests (a rendered stretto sounds exactly its recorded parts, the companion `delay` after the lead; the checker's entry span is the window), the mix's window tests (overhang and slide, and a consort's answering part at the lead level over the overhang); the mix, entry-renderer, attest, driver, driver-weave and consort-duck tests; ONE Q1 read (all sets, performed pass, run by him) in which exactly the 13 `.human.mid` of item 166 differ, every differing event on its answering part's channel (010 and X: also part 1's ride) and inside its window, a note by its onset (its note-off may land past the window); the plan mirror and the chromatic probe identical. Bob cannot read a mix (item 152): the renders of CS `flute_cello`'s duetto (the ruling's one consort duetto) and of 010 go to him, B alone, each with a README naming its stretto bars; one built-diff reviewer |
| 169 | M1: what the runner carries bar to bar (his ruling 2026-09-30, asked at the design stop: "Both, by texture") | **His ruling.** The arch carries the SHAPE over a voice-led chorale (CHORALE); the prelude and the praeludium carry the LINE (planned statements, the cell's intervals literal, so 2026-07-13 binds there). `figure_memory.md` S3; revised for the one-statement preludes by item 191 *(Not built at M1-S: M1c's design, item 197. M1c 2026-10-02: LINE built on the prelude and the praeludium; CHORALE built and refused by Bob on the arch, A.0 R42.)* |
| 170 | M1: how LINE plans (the round-2 FATAL: a kept-rung envelope dropped 16 of 32 approved develop-bar fifth openings) | **Decided: LINE generalises the ear-approved entry programme** (`planner/figure_entry_plan.py`): a window's first statement among exactly its candidates (each member of its row at each leash-admitted shift, the render's own builder, develop bars included), later statements of a state window among today's kept rungs, by the approved integer cost `1000 * SEAM + 10 * member + 1 * shift` over every statement seam of the part, gaps included; the approved praeludium rows reproduced bar for bar (layer b0). `figure_memory.md` S3.1-S3.2, A.0 R13-R15 *(Not built at M1-S: M1c's design, item 197. BUILT at M1c, 2026-10-02; b0 replaced the programme, which was deleted.)* |
| 171 | M1: how CHORALE plans the arch | **Decided:** the cell read once as a SHAPE (strands on chord tones, ornaments not; rhythm and rank order), a voicing per STATEMENT voice-led at plan time; a voicing keeps every note's class (refusing the 1-5-8 bass readings and the vii bass tritone); the 08-05 opening; the freedom per cell and role stated in S3.3; only the window kinds the Q1 arches present are built. `figure_memory.md` S3.3, A.0 R16-R17 *(Not built at M1-S: M1c's design, item 197. BUILT at M1c with R34 and R41, REFUSED by Bob on the arch, unwired: A.0 R42.)* |
| 172 | `stamp_figure_entries`, `planner/figure_entry_plan.py`, `FigureEntry`, `GaitVariant.figure_entries` | **Subsumed by fill 1 and deleted at M1.2.** `figure_memory.md` S3.1, S6 *(As built at M1-S, item 197: only `stamp_figure_entries`, with `composition_model/device_schedule_entry.py`, and `GaitVariant.figure_entries` are deleted; the programme `planner/figure_entry_plan.py` and `FigureEntry` stay, planned inside fill 1 by `planner/spun_runner_entry.py` and recorded on the window's `RunnerPlan`.)* |
| 173 | M1's plan object | **Decided:** frozen types in `common/domain_line_plan.py` (`PlannedWindow` with class and role, `RunnerPlan`, `LinePlan`; `RawNote`'s one home), keyed part -> (bar, w), carried as the door `GaitVariant.line_plan` (replacing `figure_entries`; `FigurationSpec` refused at 23 fields); fill 1 the runner, fill 2 the principal, each asserting completeness. KB3's secondaries and A3b's co-runner join it without a new key. `figure_memory.md` S3.5 |
| 174 | The octave shift's unit, and who reads the figure seat | **Decided: per BAR** (the leash and `BarSeat` are per bar); every reader of the figure seat reads the door (one source). `figure_memory.md` S3.1, S3.4, A.0 R14 |
| 175 | The shadow (parallel) family's root opening under LINE | **Decided: planned in LINE on its row `shadow: [root]`** (#0329), exempt from the no-root rule; excluding it would cut the carry at every shadow span. `figure_memory.md` S3.2 *(At M1-S the shadow opens on the root by today's rule, the span frame's `opens_on_root`; the row is M1c's, item 197.)* |
| 176 | What A1 clearance reads | **Decided: the planned SEAT root, shift included** (today it reads the unshifted seat, so the praeludium's shifted bars were never proven clear); never the figure's extreme, which would move lanes on today's figure for another cause. `figure_memory.md` S3.4, A.0 R1 |
| 177 | The carry and opening rules as data | **Decided:** `figure_carry` (ONE value per preset in M1) and `opening_members` (rows upper / foundation / shadow) replace `figure_entry`, no default (L031), with must-reject fixtures; the code constants go. M1p adds the regime split and `perfect_fifth`. `figure_memory.md` S3.1, A.0 R19 *(Not built at M1-S, item 197: `figure_entry` stays and the opening constants stay in code; `handoffs` is built, parsed by `planner/texture_preset_handoffs.py`.)* |
| 178 | The shadow's octave joint | **Decided:** reads the plan's previous note of the SAME PART (natural pitches), never a rendered note; at a carrier swap that is its own last runner note. `figure_memory.md` S4.2, A.0 R22 |
| 179 | The inert companion thread and the S1.5a/S1.5b tools and data | **Deleted at M1.2** ("address or delete", 2026-09-28): `companion_state`, `thread_companions`, their tools and tests, `data/mined/nvoice/s1_5a_companion` and `s1_5b_seam`; the records keep the numbers and pins; the pedal-seam count becomes a reporter column. `figure_memory.md` S6 |
| 180 | The ruling's "approach" to a planned pedal (ruling item 2) | **Decided:** the spun windows into a pedal are planned by the same rules as any other; pedal notes are out of the line plan's view both ways, so nothing bends toward a pedal and nothing at a pedal gives way; the stricter freeze of the spun close is refused. `figure_memory.md` S4.4 |
| 181 | `echo` on the spun Forms | **Decided:** a REPORTED plan mark by cell identity (the incoming turn's first full statement is the outgoing turn's last drawn cell and rhythm), stamped after the runner plan and printed on the turn line; `handoffs` a required preset key with its realisability table. `figure_memory.md` S5, A.0 R27 |
| 182 | G's declared changes (the plan-time restatement of today's second voice) | **Decided: three**, one reporter layer each: A1 on the planned seat; the seam context from the plan in natural pitches (the span seam and the shadow joint); every family's D013 veto seeded at every spun seam. The hand-over approach retarget is DROPPED (it moved today's line on today's figure, against item 190); the root-first key at a fifth opening is M1p's. `figure_memory.md` S4.2, A.0 R20, R4 |
| 183 | M1's named sites | **Re-anchored** on `D:\q1\k12c`: prelude Bb_3 b2, Eb_23 b8, arch C_1004 b8 and b21, F_1007 b8 and b21, Bb_1021's 10 members; F_2 b9-10 and Eb_23 b6 beside them. `figure_memory.md` S8.3 |
| 184 | Bob's gate for M1 (his answer 2026-09-30 "A subset", REVISED at the fold: "13 pieces, 28 reads") | **His answer.** The four N2 arches, preludes Bb_1, Bb_3, Eb_23, praeludia C_2 and G_4, 006, AA F_1024, F_1019, Bb_1010, each beside its pre-stage control (26 reads), plus two isolated reads of unchanged F_1007 to size his variance. `figure_memory.md` S8.5 *(M1-S's gate as run: the 8 moved pieces beside their BEFORE, 16 reads, `figure_memory.md` S8.7.)* |
| 185 | L, the planned second voice | *(L DELETED 2026-10-07: one departure in the whole Q1; survey S4, his answer 8.)* **Decided:** an exact Viterbi per segment over G's shared onsets; the state is exactly what the edge tests read, stored as departures from G; protections relative to G, key by key; objective CLASS, then CHANGES, then the rankers' own order; the final assert with the checker's predicates; L030 refusals; a smaller exact domain if the forward pass does not fit (a design stop). `figure_memory.md` S4.3 |
| 186 | The layering contract at every N, and the line kernel | **Decided:** layers planned in order (runner, principal, KB3's secondaries), each fixed once planned; an exhausted layer refuses, never re-requests (`prelude_voices.md` S4.7's re-request is REPLACED at KB3); the kernel imports no spun module, so M3 reuses it. `figure_memory.md` S4.1, S4.5 |
| 187 | The families under the line plan (L017) | **Decided:** each factored into per-onset functions behind one context object (`SpunOnset` over `SpunWindow`); G is the kernel's greedy walk over them; the window loops go; `spun_peer` splits (M008). `figure_memory.md` S6 |
| 188 | The held support's inert quality want (his answer 2026-09-30: "Right after M1") | **His answer.** Its own stage M1h, right after M1, with its own Q1 read; its prediction is made at its start. `figure_memory.md` S9 item 7, S8.6 *(Landed at M1h, 2026-10-01, byte-inert: the held support takes the peer's and the suspension's want, from the one home `spun_request.unstated_quality`; no Q1 held-support window wants a tone its figure does not sound. `figure_memory.md` S8.6, S9 item 7 closed.)* |
| 189 | How M1's moved notes are attributed | **Decided:** the dark reporter's chain (a), (a0), (a'1)-(a'3), (b0), (b), (b'), (c), plus the side layer (a''); one declared change per layer; Chaz attributes each moved note to the first layer that moves it; M1.1 is never committed. `figure_memory.md` S7 |
| 190 | What the planned second voice cures (his answer 2026-09-30: "Parallels only") | **His answer.** L cures the metric class and keeps today's ranker line elsewhere; rocking, stuck notes and fourths are inherited for a follow-on. `figure_memory.md` S4, S9 item 1 |
| 191 | D1: the one-statement preludes, where LINE only picks an octave (his answer 2026-09-30, asked at the fold: "Stage it as M1p") | **His answer.** M1 ships them with the octave choice and the parallels cure; right after M1 and M1h, M1p reads them as CHORALE, opening on the third or a PERFECT fifth under #0415's owed conditions. Asked with the synthesis's "7 of 8"; measured, Bb_3 is one-statement too (he is told). `figure_memory.md` S3.6, S10 *(At M1-S, item 197: they ship with today's figure and the parallels cure, no octave choice; M1p follows M1c, whose CHORALE it needs.)* *(2026-10-06: M1p CLOSED at its design stop, his ruling; the preludes keep LINE on the third, CHORALE deleted, `figure_memory.md` S3.6.)* |
| 192 | M1.0, the Bach measurement | **Decided:** its own commit before any M1.1 code: `tools/research/mine_figure_memory.py` and `data/mined/nvoice/figure_memory/` (items F1-F8, pre-registered); the pilot reproduced on `m1_pilot`, the archive's weak attacks reproduced before the archive dies. `figure_memory.md` S2.1, A.0 R29 |
| 193 | M1's trace (D003) | *(The departure and residual lines went with L, 2026-10-07.)* **Decided:** per window the planned statements (anchors or voicings, member, shift), per departure the member it cures, per uncured member its blocking protection, all from the plan object, one formatter, both trace modes; the bar leaves unchanged. `figure_memory.md` S7.5, A.0 R24 |
| 194 | M1's declared moves and gate | **Decided:** every spun compose moves (55), each moved `.note` predicted equal to layer (c); everything else identical; the mirror's `lines` line; his Q1 run; E010; Bob; Chaz; his re-audition. `figure_memory.md` S8 *(As run at M1-S, item 197: 8 of 55 spun `.note` move, each equal to the side layer a3l; Bob on those 8; Q1 run by the session under item 199: `figure_memory.md` S8.7.)* |
| 195 | RUB, HOME and the registered stops | **Decided:** RUB and HOME are not costs in M1 (no Bach rate; they flipped approved ties; M1.0 measures Bach's RUB as context); the stops registered before (b): D013 residuals on every spun seam, altered-fifth openings beyond (a0)'s, barline perfects, the downbeat-root rate, any pooled rise in held-unresolved weak attacks or replays. `figure_memory.md` S3.2, S7.4, A.0 R13, R28 |
| 196 | His delegation for the rest of the lane (2026-09-30) | **His instruction:** after M1, "continue with m2, m3, a3b, etc., all the nvoice parts work"; asked, "Build, commit and ff each stage"; then /goal: "continue unattended as far as possible ... unlimited permissions, including to commit, merge, ff, prune. If you need musical opinion, ask Bob. Make sensible decisions yourself." He still runs Q1 (the session hands him the command); rulings only he can make still stop a stage. `nvoice_parts_build.md` S1.4 step 8 |
| 197 | M1's fork, after Bob refused attempt 1's carried statement (his answer 2026-10-01, session 127f4ebd: "Land without the carry (Recommended)") | **His answer, option (a).** M1 lands as **M1-S**: the planning architecture (the line plan object and its door; fill 1, the runner in today's mode -- the rotation, or `voice_led`, the approved entry programme now planned inside fill 1; fill 2, G with its three declared changes and L's parallels cure; the render emitting the plan; the trace; the echo marks; the mirror; the reporter) and NOT the carried statement (LINE / CHORALE). Then a stage that redesigns the second voice's weak-beat choices beyond item 190 (**M1w**, design-first), then figure memory's carry on top of it (**M1c**, restarting from `refs/snapshots/m1-carry-attempt1` = `7ce224cc` and `figure_memory.md` S12's analysis; attempt 2 is CLOSED, not built). M1p moves after M1c: it needs CHORALE. `figure_memory.md` S0, S10, S12 |
| 198 | M2, the praeludium migration ban (his answer 2026-10-01: "Forbid (09-28 stands)") | **His answer.** The 2026-09-28 ruling item 4 STANDS (`prelude_voices.md` S9): migration is forbidden. The "Keep migration" answer given at the leaping-bass session's start (2026-09-29) is superseded, scoped to that session. M2 is built as its S10.2 row states, right after M1h |
| 199 | /goal, 2026-10-01 | **His instruction:** "continue unattended as far as possible ... unlimited permissions, including to commit, merge, ff, prune. if you need musical opinion, ask Bob. Make sensible decisions yourself." Under it the session runs Q1 itself and reads it (item 196's "he runs Q1" yields while the delegation holds); Bob gates every note-move (the Bach-precedent override stands) |
| 200 | M2, Q2: a substitute form event for the members the ban leaves flat? | **Decided: none** (under item 199). A re-draw would move the member stream of every praeludium. Recorded: of the 32 migrating praeludia of 1-90, 13 become flat (BWV 861, 901, 925), 13 keep a swell, 6 a seam; flat praeludia 36 -> 49 of 90 (Bach's motion slice: 6 of 20 flat). `output/nvoice_parts/m2/design.md` D-M2-6 |
| 201 | M2, Q3: does the ban reach a D.solo drawn onto the foundation? | **Decided: no, not extended** (under item 199). A D.solo is a single unaccompanied line, not a hand-over; the predicate is named for the one fact it decides, `admits_migration`; seeds 75 (b22-23) and 86 (b23-24) of praeludium 1-90 keep the figure in the bass alone on both consorts, and every document that said the praeludium's bass never takes the figure names them. Design D-M2-7 |
| 202 | M2's D003 repair | **Decided:** the break plan records every drawn event it does not keep, with why (`BreakPlan.dropped`: a kind not built, or a migration the contract forbids), and one formatter (`break_plan.dropped_clause`) appends it to the tree's BREAK node and the `L2b` line; the D.trade block header reads "a plain run: this contract swaps no carrier" under a contract whose `swap_period` is None (it claimed "the figure hands between the voices" on every praeludium). `.trace`-only moves, declared and predicted. Design D-M2-8, S4 |
| 203 | M2's gate | **Decided:** the prediction re-taken at M2's start (identical on `be684e121`); Q1 BEFORE = `D:\q1\m1h` (its compose tree's `src/` code and `data/` are `be684e121`'s); the praeludium 1-90 sweeps on organ and harpsichord, BEFORE and AFTER; E010; Bob on 8 pieces, 17 reads (G_4, D_7, G_8, D/23, A/83 per fault class with a second BEFORE read, C/14, C/89, C/43); Chaz by the six coupling paths; AFTER renders of G_4, D_7, G_8 and D/23 to `d:\downloads\serenda\M2_*` for his asynchronous veto (the lead/duck ride follows the owner turns). Design S9 |
| 204 | M2's Bob gate: the new same-chord bar replays (2026-10-01) | **His answer: "Accept as Bach's".** Bob (17 reads) + Chaz (`output/nvoice_parts/m2/bob/chaz.md`): no introduced fault in G_4, D_7, G_8, D/23, A/83 or C/89; ONE introduced class in C/14 (b12 = b2 = b17 = b19, both hands, Em7) and C/43 (b9-11) -- a former migration bar now a runner-above row of the voice-led entry programme, which has no term against restating an earlier bar over a returning chord; by proxy about 15 of the 32 movers on each consort. He ruled it Bach's (BWV 846 replays bars over a returning chord: 5 of 161 pairs), so M2 lands with the class counted as precedent. It bears on FM A.0 R36 (no new same-chord replay), attempt 2's rule written against 846's precedent: M1c re-decides R36 under this ruling. He also heard the renders: D/23 and G_8 "good" (G_8 "a bit too rushed", D/23's soprano "wanders a bit too high", both inherited from the BEFORE) |
| 205 | His listening notes, 2026-10-01 (renders `M1S_planned_second_voice`, `M2_*`) | **His answer: "Breath pauses first".** The notes, each LISTENER-NAMED (E011 never binds): "All of them lack breath pauses, like inventions" (the running voice measured 0 rests in every spun piece checked); "all the preludes are cut from exactly the same cloth, boring" (the arches); "prelude_arch_Eb_1016 ghastly parallel rhythms" (88% of the bass's onsets strike with the figure, both in quavers); "praeludium_D_7 follow is all crotchets, bland" (the leaping bass: a quaver and a rest on every beat); D/23's soprano too high; G_8 too rushed (132 bpm). Order: breath pauses (a new stage, BR, before M1w's build); the follow voice's RHYTHM joins M1w (its line is at a design stop, `output/nvoice_parts/m1w/design.md`); arch variety a stage after; D/23's register and G_8's tempo as their own fixes. (M1w, as built: Eb_1016's peer draws its slot rates from the figure currency's profile, `peer_rhythm_grammar.md` S6, curing the lockstep and the doubling but not the shared-onset share, `design_c3.md` S7; D_7's note stayed OPEN at M1w: the drawn bass built for it (a hull of three Bach keyboard-prelude bass models, each bar one model bar with its contour, `figure_memory.md` S4.2 "M1w") was not enabled -- Bob refused it on D_7 and G_4 (a patchwork of models' rhythms; contours re-fitted into see-saws) -- so every praeludium kept BWV 850's bass until a redesign. ANSWERED 2026-10-02 by that redesign, design C (`output/nvoice_parts/bass/design_c.md`: one model per run, its own restatement rate, the `seesaw` tier), LIVE on every 2/4, 3/4, 4/4 praeludium: the drawn bass replaces 850's quaver-and-rest every beat, and Bob, blind, preferred it on D_7, G_4 and D_1 (his residue: some x-y-x returns and bar-head pivots, a one-off dotted "hiccup", D_7 still largely crotchets); the peer's per-bar Bach rhythm is his Q2, `design_c3.md` S15) |
| 206 | BR, R-1 (his rulings on the BR brief, 2026-10-01, via the coordinator; the design `output/nvoice_parts/br/design.md` S1) | **His words:** "look at invention_C_1008 ... it breathes at bar ends 17 and 26". The gesture IS the comma, the joint silence included: the brief's D1 ("never a both-voice silence") is withdrawn |
| 207 | BR, R-2 | **His words:** "if the plan doesn't have one, breathe elsewhere?" -- yes. No harmony is ever stamped or re-planned to make a V -> I (D3: BR is texture and rhythm) |
| 208 | BR, R-3 | **His words:** "preludes probably don't have V-I, but they have natural points where a breath is appropriate". The PLAIN tier: the landing and release on the phrase end's own chord |
| 209 | BR, R-4 | **His words:** "phrase ends sound like good points". Breath points are phrase ends (`planner/phrase_breath_ends.py`) |
| 210 | BR, R-5 | **His words:** "after 30 seconds of continuous motion, start looking for a place to place a breath". Placement in TIME at the brief's tempo (`BREATH_AFTER_SECONDS`, the one clock `theory/tempo_seconds.py`) |
| 211 | BR, R-6 | **His words:** "Prefer the comma". A comma-capable phrase end landing within `COMMA_PREFERENCE_SECONDS` (10 s) after the first eligible plain one breathes instead |
| 212 | BR, R-7 | **His words:** "Yes, count them". Owner-turn hand-overs are the device walk's phrase ends (kind `turn`) |
| 213 | BR, R-8 | **His words:** "No, keep 30 s rule" (on critique 1's look-ahead with a 40 s cap). The walk of the design's S3.2 is kept; its overruns past 30 s stand and are traced |
| 214 | BR, L028's second sanctioned crossing (the design's S12 Q1) | **Decided by the session under item 199 (adopted by the session 2026-10-01 under his /goal; his veto stands):** S12 Q1's wording verbatim -- the sanctioned crossings are two, R2's note count and his breath clock, `theory.tempo_seconds.seconds_of`, for the phrase-breath plan and the breath report alone (`laws.md` L028) |
| 215 | BR, the breath report's one-arc declaration for the solo cello and violin preludes (the design's S12 Q3) | **NOT decided** -- the report is BR.1's; until he rules, the report labels no genre one arc |
| 216 | BR.0, as built (2026-10-01) | **Decided by the session:** BR.0 lands the placement planned, asserted and traced only (every `.note` byte-identical). The breath plan rides the plan (`PlanSpans.breath_plan` -> `FormalPlan.breath_plan`, `common/domain_breath_plan.py`): the device walk's trace tree REPLACES the flat decision lines, so `stamp_spans`' `L2br` line alone would never reach its `.trace`; the tree prints the plan line as a root child and each breath as a BREATH node under its block, the text the arch's flat lines' own (`planner/phrase_breath_trace.py`). `PhraseBreath` extends `BreathSite` (a suitable phrase end, what the walk chooses among); the approach and continuation rhythms join with fill 1 at BR.1, their reader. A phrase end the geometry cannot serve at the piece's tempo (the bar's second half over the 2.58 s cap -- never a span shrunk past the half bar -- or no heard release in the span) is UNSUITABLE and the walk moves on -- never sized off the rule, never a refused piece (none in Q1). The device tree's close node moved out for M008. Proof: the placement re-taken from the built tree's plan mirror on all 58 jobs, 56 exact and the 2 predicted refusals refused at their stage (`output/nvoice_parts/br/build0/`) |
| 217 | BR, D017's phrase-breath sentence (the design's S12 Q2) | **Decided by the session under item 199 (adopted by the session 2026-10-01 under his /goal; his veto stands):** S12 Q2's wording verbatim -- the phrase breath is no interior cadence and stamps no harmony; the comma, the thinning comma and the plain landing as its three gestures (`laws.md` D017). Its falsifiable half was `planner.phrase_breath_assert.assert_breathed`; *deleted 2026-10-07 (survey S4, his answer 8): the breath report's MISSED line is its report now (`laws.md` D017)* |
| 218 | BR.1, the gesture's assert, as built (2026-10-01) | *(The assert and its two modules were DELETED 2026-10-07, survey S4 / his answer 8: they restated the source filters; the record below is history.)* **Decided by the session:** `assert_breathed(*, door, breaths, figurations, harmonic_grid, scoring, metre)` judges each breath on the notes as they SOUND (each span's joint spelling, A.0 R33: an applied dominant's raised third is the upper landing's third) and recomputes the planned seats from the figurations, never from `BreathTouch`; three modules where S9 named two (`planner/phrase_breath_{assert,assert_seat,parts}.py`: the breath's two parts read once, 70 + 55 + 36 statements). The upper plain landing is W's third or root as it sounds -- `PhraseBreath.upper_landing_pc` is the PRINCIPAL's (its root under the leading-tone exclusion), and a runner lands on its raised third (7 of the 80 Q1 breaths). Two of S7.2's comma must-rejects are refused by the earlier rules, not a clause of their own: the last vertical an octave against the hold (no step into the tonic) and a D013 parallel into the landing (the leading tone over the dominant root is never perfect), so the D013 clause the sim lacked is not built; a held family's landing struck before W cannot exist (its window ends on it, `PlannedWindow`). The residual's runner attack at P is admitted only inside W and under a principal that can carry. Proof: the built tree's plan mirror over all 58 jobs, 80 breaths asserted, 0 refused (`output/nvoice_parts/br/build1/wc_probe_run3.log`); 32 single-rule mutants all killed by the tests (`build1/wc_mutants.log`) |
| 219 | BR.1b, the comma's approach on ONE seat (Bob/Chaz ended BR.1 on `prelude_drawn_7` b10) | **Decided overnight 2026-10-01 on the session's recommendation, his veto stands: FIX FORWARD, not revert.** BR.1's `upper_into` walked the approach on V's seat and wrote the leading tone at W's, so the plan's V -> W seat change landed between them: Ab5 -> F4 (-15) one quaver before the leading tone (Bach 0 of 2796 interior arrivals). **First cure, built and REFUSED by its gate:** W's seat restated in V's coordinates, the change moved to P -- `prelude_drawn_7` b10 Eb5 \| D4 Ab4 F4 D4 -> Eb4; Bob (blind): "the figure trips and falls", a minor ninth inside one harmony; Chaz: INTRODUCED, no genuine precedent (of 15 skyline hits of a drop of 12+ four notes before the leading tone, the 6 genuine ones are exact octaves, 4 of 5 passages at a chord change; `br/br1b/chaz/chaz.md`). **Built (Chaz's cure (C), decided by the session):** the plan admits an upper runner's comma only where the comma walk's opening at V's planned seat (the first non-root anchor of the rotation onto V's third) IS the leading tone at W's planned seat (`planner/phrase_breath_one_seat.py`, read by `phrase_breath_suit.assess` through `plan_breaths`, asserted by fill 1's `upper_into`); else the phrase end breathes PLAIN and the plan line prints "(no comma: ...)" (`PhraseEndVerdict.comma_why`). On the voice-led texture (`leaping_bass_2v`) fill 1 plans each bar's octave after the breath plan, so an upper runner's V -> I there is never a comma (0 in Q1). `assert_seated` refuses an upper runner's approach that leaps an octave or more where its cell never does (a cell writing octaves, `prelude_drawn_24`'s (7, 1, -7), is its own idiom). Measured: `prelude_drawn_7` b11 becomes plain (bar 10 returns to its pre-BR notes, bar 11 G4 Ab4 -> G4 over Eb3 -> Eb2); every other compose identical to BR.1; commas 5 -> 4. **REVERSED 2026-10-07 by his answer 6** (`workflow/survey_2026-10-07_constraints.md` S5, *"prefer the comma"*): `phrase_breath_one_seat` deleted, the 9 commas it refused breathe again and the walk ends on W's leading tone wherever V is seated |
| 220 | BR.1b, the arch: one arc | **Decided overnight 2026-10-01 on the session's recommendation, his veto stands.** Bob heard 1022 \| 1016 as the SAME breath and every arch breath landed on ii mid vi -> ii -> V (the spin carries no planned arrival; R-2 forbids stamping one). The arch states NO phrase end (`arch_phrase_ends` and the kinds `head` / `seam` / `spin_end` deleted; `prelude_arch` passes none to `plan_breaths`, whose empty plan is still traced) until the variety stage varies the arch plan and plans it an arrival; every arch `.note` returns byte-identical to its pre-BR.1 form (`D:\q1\br1_before`). **REVERSED 2026-10-07 by his answer 6** (survey S5: all 44 plans over the 65 s ceiling were arches): `arch_phrase_ends` and the kinds restored, the arch breathes at its head's end, the circle's seams and the spin's end |
| 223 | A3b, the swell's co-run, as landed (A3b.1-A3b.3; `output/nvoice_parts/a3b/design_r5.md`, `bob3/bob_reads.md`) | **Decided by the session under his /goal delegation, his veto stands.** A3b.1 and A3b.2 stopped at Bob (vertical clashes; a refit mirror heard as noodling). A3b.3 measured Bach's four co-runs: the second is NEVER a mirror (similar motion over contrary in all four), so the co-run states its MEMBER'S mined shape -- a stepwise `line` (821, 863, 868) or a chord `outline` (860) -- in the head's rhythm, solved by M1w's exact solve; `attack` reaches every common attack (a runner passing or neighbour note, a co-run non-chord tone and an outline's chordal dissonance spared; a dissonant co-run non-chord tone pays `diss`); the line pays `persist` only for a leap reversal, the outline never; the register reads the head's reach and no seam veto. Landed on Bob's reads: Eb_7 and C_9 FIT; 006, Eb_23 and Bb_1 NOT FIT on INHERITED faults (stuck middles, the stamped cell), every co-run-bar fault Bach's own shown from the corpus (way_of_working item 4). 006 is not republished (his bars 28-30 ruling) |
| 222 | M4, the distinct-body policy, as built (`output/nvoice_parts/m4/design.md` revision 2) | **Decided by the session under his /goal delegation, his veto stands; the ruled text implemented as written.** On the imitative path a distinct pair crosses freely: the pair solve orients each vertical by its own sounding pitches (A1) and charges no crossing price (A2, `voice_crossing_cost` no longer called; `spacing_cost` unchanged, so a crossing between players stays priced by spacing and rare); `is_consort` is the PAIR's body test (S64, A5). The vetoes, hard: COLLISION steered inside the pair DP (`episode/solver_pair_distinct`: a joint unison after a joint unison, or a unison held past `collision_max_beats`; no cadence exemption, a subset of the checker's) and at the dominant-pedal rep; FUSION and COLLISION asserted at the episode emit gate with the checker's `part_faults` (L030); the entry grid ranks a candidate's `part_fusion` / `part_collision` first and refuses a best one that still carries either (`planner/entry_planner_veto`; recorded limit: exposition entries skip the grid); on the woven path the host and predicate (`weave/weave_veto`, read by `weaver_search._clean_with` and `weave_realise`; selector `shared_home_pairs()`, empty on every shipped formation, T1d widens it). Item 121 literally: A6's floor AND coupling, S63's pull (it ran only across bodies, so it is removed), S65's S10 and S11 and S73's compass guard run WITHIN one body (`oboe_violone` and `recorder_alto_bassoon` compose); S66's side across bodies stays `partner_side`'s part order until T1's `free`, and with it S68/A36's three crossing terms (a recorded DEVIATION from item 121's list, his veto stands: they rank the entry grid's equally clean seats by `partner_side` -- S66's side -- below every fault term and never refuse a crossing; restricted to one body, the grid took its first clean seat and Bob refused flute_cello and florence G/1000 at bars 40-43, the cello's countersubject seated two octaves up, a third under the flute, and the episode tangled in its octave with six unison touches; restored, both seats are back and violin_isolation reads FIT); S67's companion (a choice of part) stays. Item 68's S35 gate is NOT built: alone it leaves fill's support-seat rule (`register.support_seat.planned_support_seat`, the A1 invariant) clearing every pair, and SD prelude C/1's refusal moved to that rule's assert in the gate's Q1 -- the gate needs T1's home-window geometry (item 52), so it moves to T1 with this record. A4 kept (S9 row). §5.5's contrary-motion cost NOT built (a tuned ratio, D016: his ruling first). Prediction and measurement: `output/nvoice_parts/m4/` |
| 221 | BR.1b, the BR.1 review's six latent fixes, as built | **Decided by the session.** (1) the trace states the approach facts (D003): `BreathTouch.slowed` / `.opening`, the runner's `breath:<mode> rhythm: open: carrier:` and `breath:land <tier> on:` marks, a principal's `breath:carry`; (2) the parallel shadow lands at its own seat in the seat's own octave only -- a landing that would re-strike the pitch it just played is refused (L025, L030), never dodged an octave; (3) the thinning comma's settle lands on W's third (fill 1's clausula, fill 2's filter); (4) a held upper family steps into its own last strike at source (`Segment.step_in` on the strike landing, read by the filter and G's veto; the suspension threads the pitch just played, else its seed); (5) `spun_lines_test` reads the roster, never a named genre (M010); (6) at a comma's last carried onset `admitting` lifts the leading tone's raised-natural exclusion so the family's own ranker ranks it, never appended after its order |
| 224 | KB3.8a.1, the rank fields KB3 reads, re-promoted (supersedes items 77-78 for TWO fields; `output/nvoice_parts/kb3/design_kb38a_rev.md` S1) | **Decided by the session under item 199, his veto stands.** K8 moved every rank field out of the production artefact because production read none (item 77); S2.12's secondary rows read two, and S6.3 rules R7(b) re-derived per within-body adjacent PART pair at KB3. So the miner writes them back into `data/mined/preludes_3v/register_frame.yaml`, renamed for what they now are: each row's `member_band` (the bar-median p05/p95, re-expressed about the row's M1 `home` -- the frame re-centres it on the drawn home) and `companion_floors` (the RULED `all_sounding_bars` reading only: R7(b) runner row -> adjacent companion row, A2 per lone outer runner row). The staged file keeps everything, both floor readings, as the census record; K8's must-reject of `floors` and row `reach` in the production file stands (other names, other schemas). Re-mined from the same corpus build: every existing value reproduced (item 78's "a re-run would change them, #0484" is stale since the artefact is keyed by catalogue triple). `RegisterFrame.pair_floors` / `companion_floor` / `member_band` carry them by part (`planner.register_companion_floors`), empty on every 2-row frame. *(item 225 supersedes its band source)* |
| 225 | KB3.8a.3, the member band's source (`output/nvoice_parts/kb3/design_kb38a3.md`; supersedes item 224's band source) | **Decided by the session under item 199, his veto stands.** Each part's member band is the POPULATION's: per row the lowest low and the highest high any of the 13 movements states (`planner.register_companion_floors.population_bands`), re-centred on the drawn home -- not the dominant movement's, whose p05/p95 was a hard row stricter than Bach's own edge (KB3.5's `pair_clearance` precedent). Called what it is: each EDGE is one movement's extreme, the band as a whole is wider than any one movement (widths, upper / middle / lower: median single movement 13.0 / 13.05 / 15.4, widest 19.0 / 20.55 / 25.2, union 20.0 / 21.4 / 27.6 st), so it now trims only the extremes; `shape` still comes from the dominant movement. Measured: one N=3 plan passes the register DP (it stops at `reach_bounds`, KB3.8b), the others move later in their pieces. Withdrawn in the same stage: R6(a)'s inner-runner home extended to N=3 (no develop lift for keyboard_3's middle) -- built and REFUTED as the cure (the four top-over-middle refusals stayed, the runner lane is what the rows judge), so R6(a) stays as written (N=4) |

---

## 11. Risks, with the hard-stop signal for each

| Risk | Hard-stop signal |
|---|---|
| A rank read carried a meaning nobody wrote down, so the part answer differs from the rank answer | a witness fires on any keyboard formation. Stop; do not switch; diagnose the site |
| A hidden reader still treats an index as a rank, and a restatement stage moves a note | any undeclared Q1 difference in K0-W. Stop, find the reader. Never adjust formation data to match |
| The formation vocabulary turns into code in disguise | the trio (T2) or the consort (R4) needs a new selector, source kind or code branch. Stop and redesign the vocabulary |
| Rotation flickers (PT §1.2's main risk at N >= 3) | Bob names flicker on 2 of 6 seeds: the ONLY hard stop. Diagnostic beside it: the planned owner turns (`lead_by_bar()`) against the drawn lengths; the onset ruler is never compared to a turn floor (it reads one-bar turns on Bach himself) |
| Token turns: the guarantee gives a part a turn nobody hears as a lead | Bob names a part (by track) that "only fills", "never really leads", "leads in name only" |
| Marks turn mechanical | Bob: "the same trick at every change". The mark draw or its producers are the diagnosis |
| The trio is heard as noodling: all three busy at once, a copied middle rhythm (the refused weave) | Bob names simultaneous equal activity or a copied rhythm on the woven trio. Stop T3; §10.6 item 8. Never add a thinning rule (#0107) |
| Shared homes make collisions instead of crossings (`recorder_trio`: 19.5% unison) | `part_collision` fires, or Bob names two tracks "parked on the same notes". Fix the collision veto's host; never widen `max_gap` to hide it |
| The fusion veto makes the trebles stiff: two lines that never meet | Bob: "the two never converse". Read the crossing count against Bach's (a diagnostic) |
| `principal_of` finds no separated principal (a formation too narrow) | it refuses on more than 1 seed in 24 of a formation. Stop and redesign the formation's homes |
| The every-part guarantee cannot be met on real walks | trio plan refusals on more than 2 of seeds 1-24; organ trio or keyboard N=3 refusals on more than 4 of 24 (Bach himself meets the guarantee's proxy in only 8 of 22 organ trios and 54 of 108 keyboard movements, §4.2). The Form offers too few events for the parts: a Form design question |
| The weave cannot seat shared bands | weave search refusals on more than 1 of 6 T2 seeds: the band model is wrong for the weave |
| The `free`-side family path breaks an ear-tuned keyboard path | any keyboard piece moves at T1. Revert T1 |
| M1's span-level planner blows the module or runtime budgets | any module over 80 statements or function over 30 on the M1.2 tree (measured directly), or any spun compose above twice its own recorded baseline (`figure_memory.md` S11, R23). Restructure (a smaller EXACT domain, a design stop) before continuing |
| A module the core grows is at its M008 cap (measured at eb1b9396a: `domain_span_texture.py` 80, `register_script_costs.py` 80, `driver_pipeline.py` 76, `register_ledger_build.py` 69) | the lawcheck statement count over 80. Split first: `domain_span_texture` by the harvested S2.4 splits at K2; `register_script_costs` (S2.4's `DPSpan` and imitative-span moves) before K5; `driver_pipeline` before K1's default-binding branch; `register_ledger_build` before K5; `weave/weave_place.py` (80) and `weave/weaver_search.py` (79) before T1 grows the weave's seat search |
| The onset proxy misleads (blind to long-note subjects) | `part_never_leads` contradicts Bob on a piece: it stays a warning, never a gate |
| Trio values, authored below the floor, are wrong for the ear | his ear at T3: "that's not a trio". Revise the bounds with him; never pool other composers (ruled) |
| Same-family timbre: two flutes cannot be followed through a crossing | his ear only. Pan and rhythm were not enough; a timbral-contrast consort is his call |
| A `report`, a pin or a shrunk `eligible` list spreads to dodge the guarantee | any of them without provenance is refused at load |
| A merge race with #0527 or the cello-bow lane | a content conflict in the same function. Stop and coordinate |

---

## 12. What the goal requires that this design does not address

1. **Direction (PT §2, make-or-break).** Rotation gives each part a turn, not a line that goes somewhere. The design
   keeps each part's apex, opening and gather from its home source, and M1's figure memory is the nearest work.
   But no plan object here gives a line an arc. New formations have no mined per-part apex or shape (below the
   floor), so theirs are authored.
2. **Call-and-response among three or more (PT §1.4).** Turn-taking at events, plus marks (echo above all), orders
   the leads. WHO answers whom among the non-leads, and when, is left to the producers.
3. **Prominence (PT §1.3).** `principal_of` keeps a layered texture (a lead, a receding support at a distance, a
   peer). There is no prominence plan beyond that; supports recede by behaving as support.
4. **The trio sonata's material.** The core fixes who plays and when they lead. Bob refused the woven sinfonia for
   material and tonal plan, not bodies (`consort_hand_binding.md:149-160`). The core does not cure that, and the
   four slow movements of Bach's trio sonatas are imitative trio textures the imitative Form may not carry at all.
   T3's hard stop is the answer here; a cure of the woven material is a design with its own owner, started at
   that stop.
5. **Same-family followability is timbre.** Only his ear can pass two flutes or four recorders through a crossing;
   the timbral-contrast lesson (his ear on our `violin_cello` and three-wind renders, "inherent to the pairing")
   still bears on `flute_pair_cello` and the recorder quartet.
6. **Articulation as an identity cue.** Named by the ruling and partly readable in the notes (Bob); nothing here
   plans per-part articulation.
7. **The continuo realisation.** A trio sonata has a keyboard realising the bass. The census excludes it as
   harmony; this design composes three parts and no realisation. **Except `trio_continuo`** (operator 2026-10-03,
   "2. yes"): there the realisation is a part, composed by the accompany stage (`src/accompany/`) as a single line of
   chord tones at the beat over a walking bass -- `trio_continuo.md` S3.
8. **The keyboard's homes and seat targets stay authored MIDI** (64/52/67/12; D018 debt; on the swap test's
   allow-list). Drawing them would move approved notes, and no ruling orders it (§10.6 item 3).
9. **The home CENTRE on the woven path** replaces a planning-band midpoint (§3.4); nothing here measures what else
   the weave's window needs (half-width, apex) off the keyboard. T2 is its first use.
10. **A genre that carries four parts off the keyboard.** The imitative path waits for a four-line DCP library;
    the spun path's figure is keyboard idiom. His own example, four recorders, is therefore late (R4), and its
    genre is an open design. Two answers since: `fugue4` (a three-line complex over four parts, the free part
    completing the harmony) and, after he refused it on florence ("4 voices all working off the subject is just too
    complicated for the ear"), `trio_continuo`: FOUR parts of which only TWO are thematic -- the brief's
    `thematic_voices` (the formation's `eligible`) is what the imitative Form plans, its `voice_count` what the
    scoring, the close, the checker and the render carry (`trio_continuo.md` S3).
11. **Tenure, mark and limit values below the floor** (trio, strings_4) are authored bounds. Whether they sound
    right is the ear's.
12. **The inner part's material at keyboard N=3** (R1.3) rests on the R3.5 keyboard-sinfonia measurement; it is not
    re-measured for a prelude's middle part.
13. **The onset-density lead proxy** cannot see a long-note subject. Our runner always has the most onsets, so the
    ruler reads our owner schedule as the lead by construction. "Every part leads" is measured on our output only
    as a warning; Bob judges it from the notes.
14. **The humaniser** keeps its melody on the first part. Following the lead, and the rubato fault, are on his
    todo list.
15. **Orchestral formations** (concerto, suite: tutti, doubling, ripieno) are out of scope.
16. **The `cross` mark's mechanism.** A hand-off whose incoming lead enters on the far side of the outgoing one
    (about half of ALL of Bach's trio hand-offs, 164 of 321, and 84% of the marked ones, carry it, by the proxy) has
    no mechanism on either carrier (§3.4, §4.3): the weave places an entry by its seatability, and the spun DP seats
    only the walk. Owner: T1's design, under three constraints: the placement derives from PLANNED homes and seats,
    never from placed notes (`planner_authority_rejected.md` §8 refuses realised-feedback seating); it brings new
    evidence against §8's registral-dialogue event type; and it reconciles with RA §4.2 as amended (a planned
    crossing is a home decision, not an event) and §3.4 here (no placement plans a particular continuation
    crossing). Failing any, it stays out of every palette. Until then crossings happen as continuation only.
17. **The voice-count ruling's owed items** (§2.5): the DCP subject library's frames per N, and whether invention
    and sinfonia merge into one imitative genre admitting [2, 3]. Design work; owner: the first stage that needs a
    second count on an imitative genre.
18. **The performed pass does not render audio.** A REAPER render is not a byte product; the `.human.mid` and its
    embedded mix plan are compared instead (§10.0). A render-only regression (a patch, a reverb) is caught only by
    the operator's asynchronous listen.

---

## Panel record

**HISTORY.** This is the record of the panel that produced the first synthesis. Several of its resolutions were
reversed by the critique (the Critique record sections below): the figural trio as a "fallback carrier" (now none:
§7.1); turn lengths "from the full turn population" (now tenure: §4.2); "`cross` IS the exchange through
`edge_admissible`" (now in no palette: §4.3); "`is_keyboard` as a body with two or more parts" (now the instrument:
§6.1); a home group as "one centre plus bounded steps" (now per-member sources and `max_gap`: §3.1); marks "from
obbligato's 49" (now per formation's class: §4.3); owed rulings 2 and 3 (now decided: §10.6). Where this record
and the body disagree, the body wins.

The panel had three designers and three judges. Each judge scored all three designs under one lens.

**Design A, data-model-first** (`output/nvoice_parts/panel/design_A_data-model-first.md`). It starts from the
data: one formation file states the parts, bodies, homes and body constraints, and every decision is a pure
function of it. Its test: a new formation is a data file and no code. Its strongest idea: three formation queries
(`pair_class`, `order_pairs`, the shared-home pairs) are the only pair topology in the tree.

**Design B, role-rotation-first** (`output/nvoice_parts/panel/design_B_role-rotation-first.md`). It starts from
"each part gets a crack of the whip" and derives what the rotation needs. Its strongest idea: a hand-off happens
only at an event the Form already makes, the longest-waiting eligible part takes it, every planned hand-off
carries a mark, and two checker kinds verify on the SURFACE that the marks and turns were realised.

**Design C, keyboard-as-the-degenerate-case-first**
(`output/nvoice_parts/panel/design_C_keyboard-as-degenerate-case-first.md`). It starts from the keyboard path on
master and moves its one formation into data, one witnessed site at a time. Its strongest idea: a runner's
principal never shares its band while secondaries may, so the ear-tuned side-keyed families run unchanged at every
formation.

**The judges' scores (out of 10):**

| Lens | A | B | C | Winner |
|---|---|---|---|---|
| Ear-target fidelity | 6 | 7.5 | 6 | B |
| Preservation and build risk | 6 | 4 | 8 | C |
| Architecture | 8 | 6 | 7 | A |
| **Total** | **20** | **17.5** | **21** | |

**Base: Design C** (highest total, 21 of 30; the winner on preservation, the lens that guards the approved music;
second on architecture). Its spine is kept: the keyboard restated as one formation in small witnessed stages; the
whole N=2 restatement (imitative, dances and weave included) before the first ruled note-move; set D; the
coordination section; the S2 fates in full; principal separation; `cross` as an exchange through
`edge_admissible`. **Its data model is replaced by A's**, as the architecture judge prescribed, and **its rotation
by B's**, as the ear judge prescribed.

**Grafts from A:** the two-file split (formation class vs consort) with the body stated once; `PartSpec` /
`BodySpec` / `function: foundation`; the single-source queries; the home draw that keeps `_home_centre` and its
salt by part index; a home group drawn as one centre plus bounded steps (no retry loop); phi retired; the hard
collision veto; the #0113 assert on producer and strike rule in `SpanTexture`; owner literals as preset selectors;
the FORMATION line in a sidecar, as `bob.md` prints it; the loader's contiguity check replacing two duplicated
asserts; the "code in disguise" hard stop.

**Grafts from B:** `lead_events` per Form (which gives the woven and imitative paths an owner schedule); the
`rotation` law with the longest-waiting eligible part and a per-piece tie permutation; every planned hand-off
marked on new formations; the guarantee's single-owner, tenure and marked-entry conditions; the ladder (octave
only); `band` as a part field; `unmarked_handoff` and `part_never_leads` as warning kinds, calibrated on Bach, with
BWV 1039/2 as a must-pass fixture; the M011 lint in the first stage with a shrinking allow-list; `is_woven` and
`plan_entries` taken off `voice_count`; homes as compass positions for non-keyboard formations; co-runs only at
events that are two running parts.

**Grafts from C (beyond the base):** the no-consort default binding read from data in the `else` branch (no
`.brief`, header or render change); the humaniser's melody kept on the first part; `is_keyboard` as a body with
two or more parts; the figural trio as the dark fallback carrier; the principal-separation risk row; the M008 split
of `domain_span_texture.py` first.

**New in this synthesis:** seat targets in the Form's data; the mark tied to an owner change, not a turn; turn
lengths from the full turn population; the fusion row's geometry proof by computation only; the witnesses made
transient (never committed); the rendered Q1 pass; the P1 rebase and rescan; the trio as a new genre file so the
sinfonia's published pieces stay on `wind_trio`; the owed-rulings list.

**Every judge-named FATAL and MAJOR flaw, and its resolution:**

| Judge | Design | Flaw | Resolution |
|---|---|---|---|
| Pres. | A | FATAL: F8b says E011 binds the invention-seat pricing, against `metric_parallels.md:547-551` | M3: E011 does not bind (§10.2) |
| Pres. | B | FATAL: F7b says E011 binds the same pricing | as above |
| Ear | A | marks drawn with `none` at .436: ~40% of lead changes planned unmarked | every hand-off on a new formation takes >= 1 mark; `none` never drawn (§4.3) |
| Ear | A | the trio rides the weave Bob refused for noodling | named in §7.1; T3 hard stop; figural fallback composed dark (T2) |
| Ear | A | call-and-response, prominence and direction have no plan object; direction not named | §12 items 1-3 |
| Ear | A | the toccata exemption presented as ruled | toccata `report` on the pre-core provenance; whether the guarantee binds it is owed ruling 2 (§4.2) |
| Ear | B | the trio rides the refused weave, unnamed | as A above |
| Ear | B | N=2 hand-offs refused for an empty mark; Q1 claimed identical | marks `report` on the pre-core genres, measured on the surface (§4.3) |
| Ear | B | the fusion row is a proxy (family, rhythm source, contour) | NPC §4 definition; solver veto; geometry by computed onsets only (§5.3) |
| Ear, Arch. | B | eligibility rung 1 may move the key level | octave only; never the key level (§4.2) |
| Ear | B | formation line "(one player: upper, lower)" | actuator labels: "right hand, left hand" (§8.3) |
| Ear | C | keyboard_3's guarantee is `report` on a new formation; its middle can be filler | every new formation is `hard`; the middle is eligible (§2.4 ex. 2, §4.2) |
| Ear, Arch. | C | the organ pedal is not runner-eligible | eligible (census .041 of bars); only pedal-as-body is owed (§2.4 ex. 6) |
| Ear, Arch. | C | the first trio on the figural path may be heard as another genre | the woven imitative trio is primary; figural is the fallback (§7.1) |
| Ear | C | collision against the runner is only a ranking | a hard collision row on every home-group pair, the runner's included (§5.3) |
| Ear | C | shared leads not planned beyond A3b; even pan spacing puts crossing pairs on one side | `stretto` co-runs after A3b (§4.6); the 4-body proposal alternates sides (§8.1) |
| Ear | C | direction and prominence not named | §12 items 1 and 3 |
| Pres. | C | witness commits near E008's byte-unchanged guards; M008 budget | witnesses are transient, never committed; nothing new-vs-old in `tests/` (§10.0) |
| Pres. | C | K1's witness covers only the body partition | it also covers each voice's compass union and planning band (§10.0) |
| Pres. | C | K4b is an unruled note-move | dropped; owed ruling 3 (§3.3) |
| Pres. | C | the weave converted after the trio; C10, C13, C28 left unconverted | W before K12 and T1; A10 and A13 converted, A28 converted by `staff_of` (§9.2) |
| Pres. | C | M2 "measured both ways" is two composes | decided by analysis: the cut at the break-plan draw (§10.2 M2) |
| Pres. | A | an unruled hard guarantee inside the figure-memory stage | stays `report` through M1; owed ruling 1 |
| Pres. | A, B | figure memory before the imitative restatement | all restatement (K10, K11, W) before M1 (§10.3) |
| Pres. | A, B | `consort: harpsichord` on the four genres changes `.brief` and header | the default binding from data, in the `else` branch (§2.1) |
| Pres. | A, B | the humaniser follows the lead: `.human.mid` moves, unruled and unmeasured | melody stays on the first part (§8.1); rendered Q1 pass added (P0) |
| Pres. | A, B | keep-lists drop C and V; no #0527 or cello-bow coordination; S2.3 fate unstated | C and V at every stage; §10.5; S2.3 at T1 |
| Pres., Arch. | A | the toccata `every_part: false` cites the wrong ruling | as the ear row above |
| Pres., Arch. | B | seat targets conflated with frame homes; new draw and salt | `_home_centre` on the part index; seat targets in Form data (§3.1, §3.3) |
| Pres. | B | `every_part_leads` "holds today" is false (`bass_led_bars(2)` = 1) | `report` on the pre-core genres, with the code reason (§4.2) |
| Pres. | B | the FORMATION line written into every `.brief` | a sidecar (§8.3) |
| Pres., Arch. | B | pans ordered by drawn homes | pans in formation order (§8.1) |
| Pres. | B | the weave requires X identical while 007 already moves; a woven co-lead before A3b | W compares against the P1 baseline in the same checkout; `stretto` co-runs only after A3b |
| Arch. | A | the swap test cannot pass on keyboard_2's MIDI seat targets | keyboards on the swap test's allow-list with the reason; conversion is owed ruling 3 (§3.3) |
| Arch. | A | no owner schedule on the woven path | `entry_rotation` and `lead_events` (T1; items 117, 140) (§4.1-§4.2) |
| Arch. | A | the `census` home kind reads the census file | a promoted, schema-gated artefact (§3.1) |
| Arch. | A, C | fusion 3 and collision 1 are single authored values | veto bounds, D018's feasibility case; recorded on the §16.2 audit list (§5.3) |
| Arch. | A | ~40 sites in one stage | small witnessed stages (§10.2) |
| Arch. | A | `is_keyboard` keyed on actuator count | a body with two or more parts (§6.1) |
| Arch. | B | body declared in two files | the formation only (§2.1) |
| Arch. | B | a new `cross` register row duplicates the exchange | `cross` IS the exchange, through `edge_admissible` (§4.3) |
| Arch. | B | `band` on the consort row | a formation field (§2.2) |
| Arch. | B | keyboard_2 homes named by rank | artefact rows re-keyed to part names at K7 (§2.4 ex. 1) |
| Arch. | B | shared homes redrawn by rejection sampling | one centre plus bounded steps, one pass (§3.1) |
| Arch. | B | many new modules duplicating existing machinery | the exchange and `edge_admissible` reused; no `register_cross_rows` |
| Arch. | C | the formation class carries render fields and actuator names | actuators in consort rows; pans in the mix (§2.1) |
| Arch. | C | Form-specific fields in the formation (`trade_pairs`, `migration_part`, `lead_default`, `melody_part`) | preset selectors (§4.1, §8.1) |
| Arch. | C | the loader in `planner/` breaks A009 for the mix and checker | `common/formation_load.py` (§2.2) |
| Arch. | C | single-point "bounds" (`principal_separation_st [12,12]`); marks from 8 movements | separation made structural (disjoint home windows, §4.5); marks from obbligato's 49 (§4.3) |
| Arch. | C | the M011 lint lands last | K0, with a shrinking allow-list (§9.3) |
| Arch. | C | ~23 stages, doubled by witness commits | kept small for localisation; witnesses no longer committed (§10.3) |
| All | all | master moved past `eb1b9396a` (the `wind_trio` rename, a new rank-bound site, one more published piece) | P1 rebase and rescan; §9.4 |
| All | all | Q1 composes `--mechanical`, so render identity had no instrument | the rendered Q1 pass (P0) |

One judge note is corrected, not adopted: the preservation judge read published 008 as gone. The main checkout's
`publish/` still holds `008_Pour Albane_D_Major` beside the new `010_Sinfonia_D_Minor_Wind_trio` (listed
2026-09-28).


## Critique record, round 1 (2026-09-28)

Five independent critics (workflow `wf_f7d3e758-d1f`), each on its own brief, each finding with a severity, a
location and verified evidence. Totals: Chaz (architecture) 1 fatal / 15 major / 11 minor; lessons 1 / 8 / 6;
preservation 1 / 10 / 8; Bach 0 / 8 / 10; Bob's rubric 0 / 12 / 3. Every fatal and major was checked against the
code or data by the author before it was fixed (Bach's re-aggregation re-run and reproduced exactly). Findings
and fixes (minors folded where they touched the same text):

| Finding | Severity | Fix (section) |
|---|---|---|
| Turn lengths drawn from the one-bar proxy turns (median 1 bar) break PT §1.2 (LE-1; BR-10) | FATAL | turns from TENURE; a planned owner turn is never 1 bar; one-bar exchanges are answers inside a turn (§4.2); §11 flicker row aligned |
| K0 writes `actuator:` into keyboard consort rows, which the live parser routes to hand-bound scoring (PR-1) | FATAL | K0 writes only `formation:` / `part:`; the actuators land at K1 with `scoring_from_formation` (§2.3, §10.2) |
| The `cross` mark and the planned crossing have no mechanism on either trio carrier (CH-1) | FATAL | per-path consumers of the home (the weave window reads the drawn centre); `cross` out of every palette until T1 designs it; crossing as continuation; exchange only where material permutes (§3.4, §4.3, §12 item 16) |
| Planning band keyed on actuator names unions a wind trio (CH-2) | major | body-scoped `planning_body` (§2.3); K1 witness names the consorts |
| Formations missing for the duos, trios, solos, placeholder; KB3 would move the canons on `harpsichord3` (CH-3) | major | §2.4 (8): every shipped consort's formation; `keyboard_3_rh` restates `harpsichord3`; KB3/KB4 on new consorts |
| One-line-per-hand refusal would refuse `harpsichord3` at K1 (CH-4) | major | the refusal scoped to `band: own` (§2.3) |
| `is_keyboard` by part count would pan and refuse `violin_duo` / `harp` (CH-5) | major | the keyboard test stays on the instrument (§6.1, §8.1) |
| The home types cannot express their examples (frames, per-member homes, hand-free actuators) (CH-6, CH-16) | major | `artefact_row` carries the whole frame; every part its own source; a home group couples draws by `max_gap`; `actuators` tuple and the union Instrument (§2.2, §2.3, §3.1) |
| `principal_of` refuses on the four-recorder consort; `partner_side` misses a case (CH-7) | major | principal by disjoint windows and formation order; the missing side case (§4.5, §5.2) |
| The lead-policy fields have no data home off the spun path; law scope keyed on N (CH-8) | major | a per-Form table of data homes; law by genre data only (§4.1) |
| `lead_by_bar()` undefined off the owner-schedule Forms; `LeadSchedule` unnamed (CH-9; PR-3) | major | lead source per Form; the mix keeps `carrier_timeline` where no owner schedule exists (§4.1, §8.1) |
| The #0113 check and the T role exist only on the spun path; the weave's rest pass is rank-keyed grading (CH-10; LE-4) | major | producers named per path with files; a per-station role plan and check at T1; the rest pass named a rank site (§4.4, §9.5) |
| The `entry` mark's rest is sub-span; the owner-cause set is closed (CH-11) | major | `PresenceRest` below span level; the cause additions and their stages (§4.7) |
| Fusion and collision rows in a ledger that cannot see onsets (CH-12) | major | vetoes hosted per path where the notes are seen; the ledger records them (§5.3) |
| Unlisted N-branches (`progression_planner`, `subject_source_dcp_select`, `objective_realised`) (CH-13) | major | §7 branches 9-10; §9.5 |
| The M011 lint's test and tool scope unaccounted for (CH-14) | major | lint scope `src/`; M011's text amended, for ratification (§9.3, §10.6 item 13) |
| The checker's Bach calibration cannot read a plan or a formation (CH-15) | major | a formation from the census part map and the onset proxy (§5.4, §9.5) |
| M3 names the seat-local price Bob refused (LE-2) | major | M3 prices through span-level planning (§10.2) |
| `cross` as an exchange at a drawn "formal joint" (LE-3) | major | as CH-1 |
| A 3-bar fusion allowance and the runner-locked shadow as a free secondary (LE-5) | major | `fusion_max_bars` = 1 (sustained fusion vetoed); the shadow never serves a `free` secondary (§4.5, §5.3) |
| No distinction from the TV-2/T1b excision record; PV §7 not restated (LE-6) | major | §6.4; §6.2 item 10 |
| The voice-count ruling not honoured (LE-7) | major | §2.5; KB3 amends Tier-1; no `prelude3`/`prelude4` genres |
| The pedal-parallels and "the plan decides" rulings not bound to M1/M3 (LE-8) | major | M1/M3 rows: plan objects, no realised reads, pedals frozen (§10.2) |
| The TV-3 lesson misattributed to collisions (LE-9) | major | `nvoice_readiness.md` amendment corrected; §12 item 5 |
| Rendered pass renders nothing, covers two sets (PR-2) | major | the performed pass on every set at every stage; audio not compared, stated (§10.0; `tools/q1.py --performed`) |
| Scoring-free `check_piece` callers lose their default (PR-4) | major | `pair_default` data (§8.2, §9.5) |
| Set B and master's moves stale (PR-5) | major | §9.4, §10.0, P1: 007 refuses; 004/005/C1000 plausibly moved on master; reported |
| M1 and M3 miss published moves (PR-6) | major | declared per stage (§10.2) |
| #0527 overlap named wrongly (PR-7) | major | files by stage; #0527 before K2 (§10.5) |
| K2/K8 break the kept S0/S2 tools (PR-8) | major | the tools' label map and tools-side reader; their tests at the gate (§9.1) |
| S2 fates incomplete (PR-9) | major | every item in `nvoice_parts_build.md` §5 |
| S2.3's harvest source unprotected (PR-10) | major | copied into this worktree's harvest folder (§10.4) |
| The canons not in any Q1 set (PR-11) | major | set CN (§10.0; `q1_sets.yaml`) |
| Every Bach scope pools arrangements and doubtful works (BA-1) | major | the strict mined scope (39 / 22 movements) (§ How to read) |
| `mined` cannot be drawn from what the census stores (BA-2) | major | the promote tool re-runs the census measure per movement (§3.1) |
| The obbligato solo home pooled over three instruments (BA-3) | major | the flute solo `bound`; which parts are mined stated (§2.4 ex. 7) |
| The organ pedal has no position; grouped manuals' mined homes unread (BA-4) | major | pedal `bound` until an actuator exists (it exists since O.0, so the pedal is `mined`); per-member mined homes; `max_gap` mined (§2.4 ex. 6) |
| The trio bounds exceed Bach's spread (BA-5) | major | flute-only bound; `max_gap` 5 from per-movement gaps (§2.4 ex. 4) |
| The recorder arithmetic contradicts the draw (BA-6) | major | recomputed under the per-member draw (§2.4 ex. 5) |
| Keyboard N=4 inner homes called below the floor (BA-7) | major | mined from trusted4 (94) (§2.4 ex. 3, §3.1) |
| R7(b) floors from a class that stores none (BA-8) | major | the S0 rank tools (§6.3) |
| The rubric's scope exempts two parts on one player (BR-1) | major | `bob.md` scope and the N=2 observation rule (decided, §10.6 item 1) |
| Plan reports sent to Bob (BR-2) | major | reports go to Chaz and the operator (§4.2) |
| The Bob sheet named is a census tool (BR-3) | major | the read protocol (§8.3) |
| No interim between the rubric and the generator (BR-4) | major | `bob.md` scoped to pieces with more than one player; the line tool at K0 (§8.3) |
| The generator under-specified (BR-5, BR-6, BR-7) | major | the full string, every case, literal lines (§8.3) |
| A note budget left in the rubric (BR-8) | major | `bob.md`: a symptom, never a count |
| Co-runs with no ear contract (BR-9) | major | §4.6; `bob.md`; PT §1.4 |
| "Register-subordinate" contradicts the rotation (BR-11) | major | `bob.md` and PT §1.3: order within one player, may lie above a lower lead |
| The gate's text in effect but unratified (BR-12) | major | PT's markers; §10.6 item 14 |


## Critique record, round 2 (2026-09-28)

The same five lenses re-read the revised design and build plan (workflow `wf_46729b82-643`), each checking its own
round-1 findings and hunting for new ones. Round 1: 42 of the 56 fatal/major findings resolved outright, 14
partial, none unresolved; no fatal. New: 17 major, 34 minor. Every partial and every new major was checked against
the code or data and fixed (the Bach figures reproduced exactly), with the minors folded in where they touched the
same text. Under the operator's delegation of 2026-09-28 the lane continues on this fix rather than stopping; the
fixes of this round are verified by a focused read, not a third full critique.

| Finding | Kind | Fix (section) |
|---|---|---|
| The home WINDOW that `principal_of` and `partner_side` read has no half-width off the keyboard (CH-7) | partial | `HomeSource.half_width` for `mined` / `bound` / `band_centre`, authored, on D018's audit list; the loader refuses one missing (§2.2, §3.1, §2.4 ex. 4) |
| The #0113 check claimed on every Form, staged only for the woven one (CH-10) | partial | scoped: spun and woven; the non-woven imitative Form's per-entry plan is built when a new formation first rides it (§4.4) |
| Five in-compose `check_piece` callers with no `voice_bodies` (PR-4) | partial | on the `pair_default` list and in K9's witness (§8.2, §9.5) |
| Published 003 missing from M3 (PR-6) | partial | declared (§10.2 M3) |
| The kept tools break at K1, K4, K12; `R8_HAND_SPAN` has no home from K8 to KB3 (PR-8) | partial | each re-pointed in the deleting stage, tests at those gates; R8 stays in `constants_texture` until KB3 (§9.5, §10.2 K8) |
| Guarantee ladder rung 2 could plan a one-bar turn (LE-1) | partial | rung 2 never below 2 bars (§4.2) |
| The flute obbligato's `max_gap` and right-hand home pooled over gamba and violin (BA-3) | partial | every flute-obbligato home and `max_gap` bound from the flute movements (§2.4 ex. 7) |
| The recorder truncation "cuts only the tails" (BA-6) | partial | the simulated cut stated; G authored at R4 by simulation under a stated criterion (§2.4 ex. 5) |
| The S0 rank tools cannot mine N=4; Q4 rules fig13, not fig3 (BA-7, BA-8) | partial | KB4 extends them first; §6.3 corrected |
| The multi-part pieces have no blind-read protocol (BR-3) | partial | a NEW multi-part protocol at K1; the solo protocols untouched (§8.3) |
| The flicker stop compares the onset ruler to a turn floor (BR-10) | partial | Bob's naming is the only hard stop (§11) |
| PT §1.1 still puts the lead on top within one body (BR-11) | partial | by body order, whichever leads (PT §1.1) |
| PT's markers and footer stale (BR-12) | partial | the marker list, the footer and the new lines named (PT) |
| K1 changes the engraved instrument line and brace group (CH2-1, PR2-1) | major | both read the body's instrument stem from K1 (identical) (§8.1, §9.5) |
| The imitative/woven mix is `lead_timeline`, not the emitted owner turns (CH2-2) | major | the mix keeps each Form's source; emitted turns feed the checker and trace only (§4.1, §8.1) |
| The subject arch gate is a second consumer of the woven centre (CH2-3) | major | routed through `weave_register.window` at K1; the woven homes drawn before the subject draw; the gate evaluates both ends of the bound from T1 (§3.4, §9.5) |
| The K1 witness scoped to consorts a genre binds (CH2-4) | major | over every consort file (§10.0) |
| M011's swap test contradicts the keyboards' exemption (CH2-5, LE2-7) | major | the law text states the scope and exempts the keyboards by name, for ratification (`laws.md`, §9.3, §10.6 item 13) |
| The Panel record still states reversed resolutions (LE2-1, CH2-12) | major | marked HISTORY, the reversals named (Panel record) |
| A new formation reachable under a pre-core genre's `report` (LE2-2) | major | a `report` names its formations; the loader refuses any other (§2.2, §4.2); §10.6 item 9's reason restated |
| The keyboard populations not held to the strict scope (BA2-1) | major | trusted4 strict 79; fig13 kept under Q4 with the conflict stated (§ How to read, §10.6 item 16) |
| One class's marks for every formation (BA2-2) | major | per formation from its own class; authored where below the floor (§4.3) |
| The Bob observation rule on N=2 undefined at the gate (BR2-1) | major | one rule in `bob.md` and §10.6 item 1: the observation releases the piece and goes to the operator |
| The line tool at K0 cannot print the keyboard line (BR2-2) | major | the tool lands at K1 with the actuators; the P0-K1 interim stated and checked (§8.3) |
| K0 rewrote the solo lanes' pre-registered prompt (BR2-3) | major | the solo protocols are not touched (§8.3) |
| M3 and M4 declared the closed canons may move (PR2-2) | major | CN in their keep columns; a CN move is a hard stop (§10.0, §10.2) |
| `s2_plan.md`, the only spec of the harvested S2 items, lived in a gitignored copy (PR2-3) | major | committed as the record `prelude_voices_s2_plan.md` (§10.4) |
| The ruled moves dropped the same-prompt Bob control (PR2-4) | major | restored: inherited faults reported, never ending a stage (§8.3; build §1.4) |
| No Q1 set composes the 13 consorts no genre binds (PR2-5) | major | set CS, through a compose item's `consort` (`q1_sets.yaml`, `tools/q1.py`) |

**The focused verification of round 2's fixes** (one reader over the ~31 items) found 28 fixed and 6 problems:
three partial fixes (the recorder `max_gap` bullet still fixed at 7; "#0113 on EVERY Form"; the R8 hand-span rows
and `body_can_hold`'s destination) and three new majors: T1 would move set CS's sinfonia on `flute_harpsichord`
(its formation carried a home group) -- `obbligato_1` is now a pure restatement and the flute obbligato a separate
new formation (§2.4 ex. 7); K1 deleted the surface package and the `instrumentation:` key, changing `.brief` bytes
it did not declare -- both deletions moved to K12 with the `.brief` diffs declared, K1 only refusing a non-null
`instrumentation` (§9.5, §10.2); M3 and M4 did not declare the CS pieces they may move -- declared. All six are
fixed, with the minors it named (the arch gate is sufficient, not necessary; the K10 turns are not printed in the
trace; `entry` / `episode` join the owner causes at K10; the `report` list covers every formation a genre composes
on today).
