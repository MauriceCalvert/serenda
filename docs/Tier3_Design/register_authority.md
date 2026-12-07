# Register Authority — one fabric, no repairs

**Status: APPROVED — operator ruling 2026-08-27 ("design and spec approved"), on the doc as
committed @4f9dc2ba + the Tier4 spec @2316cc6d. This is now the live register design; the
campaign runs per `docs/Tier4_Specs/register_authority_specs.md` (S0 unblocked; S0–S3 the
committed prefix, §9.1.1).** (Corrected 2026-09-15: this line read "Nothing is built yet". S0 @f7aad9fe, S1 @bf453a4b, S2 @70ff702f and S5 Phase 1 @ee4fd6a2 landed 2026-08-27. S5 Phase 2 was built and shelved; the final-lands fix landed @2574a34a (§4.5). `attach_register_plan` is called from `src/driver.py:329`. S3–S8 were re-scoped at spec §13.14, and the spec records no build outcome for them.) (Corrected 2026-12-07: the call is now at `src/driver.py:204` (`planner.register_driver_step`). The leap-keyed repairs this document names as live -- `reseat_rep_seams`, `reseat_cadence_seams`, the imitative entry reseat, `seam_octave_shift`, `_bar_opens_on_root` -- were deleted 2026-08-31 with the per-instrument leap ceiling (`c87fa7b3f`); §1 and §5 describe the tree of 2026-08-27, see the status note under §5.)
Committed 2026-08-27 (the §12 pre-S0 action: approval binds a commit hash, not a moving file
in d:\downloads; the downloads copy is now a stale convenience copy). Authored 2026-08-27,
overnight session under operator directive *"the design is fundamentally flawed. redesign
the engine."*, then revised the same day by four review passes (§6 triage, §6.8 N-voice,
§6.9 ensembles, §12 pre-mortem). Companion to `planner_authority.md` (this document
completes its §3 curve-class for the one axis it never reached) and successor to the
2026-08-26 episode_register_seam_analysis (whose §4 sketch it absorbs and extends). Its
rejected routes are registered in `planner_authority_rejected.md` §8 — re-proposing one
needs new evidence, not a new argument.

Grounding: the last three days' session log and commits, the full register/obligation/pipeline
inventory of the tree (every claim below carries a file:line), the corpus measurements already
in `planner_authority_measurements.md`, and a design consult with Bob (musical opinion only,
operator-sanctioned; his verdicts are quoted in §3 and his full answers are in Appendix A).

---

## 0 · Verdict

**The engine has no register authority.** Register — which octave each voice's material sits
in, bar by bar, across the whole piece — is decided today by **six independent local deciders**
that cannot see each other, patched at their boundaries by **a repair layer of ~28 post-hoc
correctors** (octave reseats, seam shifts, side-guards, advisory retargets), of which three are
near-identical whole-octave shift routines. Every fault of the last three days — #0331, #0333
parts 1 and 2, the C/17 parallel, the Bb/22 crossing, the duetto crash and its two 25+ semitone
leaps — is one orphaned boundary between two deciders that share no plan. The repair layer is
the disease: each repair is itself a blind local decider, so every fix creates the next seam.
The tree names this pattern itself, in the one place it was deleted: *"the repair IS the root
cause"* (`src\realizer\spun_bar.py:131-141`, the `_thread_bar_octave` tombstone).

**The redesign:** one register authority that owns the whole piece's register as a single
planned fabric — a drawn per-piece **frame** (per-voice homes, one apex, the close's gather),
a chain of **register events** (entry, sequence-walk, exchange, gather — the only ways Bach's
register ever moves), and a per-bar per-voice **script** solved globally over the span chain
with every seam **proven legal before a note exists**. Renderers realise inside the script;
where no legal placement exists the **plan changes** (co-selection ladder), never the output.
The entire repair layer is then deleted, path by path, each deletion gated on its fault class
being structurally impossible. This is not a new invention: it is the corpus's own measured
model of register (`planner_authority_measurements.md` §1), the live design's own type-class
for it (curve: *"the planner draws the centre and walks the trajectory"*), and the wiring of
three systems that already exist unwired (`DramaturgicArc.register_apex_*`, the whole-piece
`register_targets` carrier, the designed-and-tested-but-uncalled close-engine handover).

The perfection-ceiling ruling (2026-08-26) **stands untouched**: no error tier moves, and this
design does not reopen the zero-error chase. It removes the architecture that manufactures the
mole population — and, as §3 shows, the same missing fabric is why the pieces are audibly flat
(axes.md §4: register is a tension carrier; *"flatness is what they produce uncoordinated"*).
This is a correctness fix and the register half of the musical-life problem, in one structure.

---

## 1 · The evidence — three days, one disease

### 1.1 The mole series (2026-08-24 → 26)

| fault | patch shipped | patch's nature |
|---|---|---|
| #0331 Bb/15 b12 span-seam 25 st leap | `seated_root` state-bar joint cost | new ranking rule in one decider |
| #0333 P1 Bb/15 b9→10 swap-opening lift | whole-span `DEVELOP_HOME_LIFT` suppression | special case in the same decider |
| #0333 P2 swap-seam tears (pop. median 7→3) | `approach_midi` peer ranking term | new term in a second decider |
| C/17 b18 `parallel_perfect` | suspension resolution filtered through D013 | decline-and-fallback in a third |
| Bb/22 b22 `voice_crossing` | `_seat_shadow` per-note side-guard | per-note guard in a fourth |
| `chord_not_stated` residue | RootPin (dead), `want` terms, weave, relief gate, retarget | five advisory nets, two paths |
| duetto seed 1 crash + 27/25 st leaps | none — analysis only | the reseat family colliding with itself |

Every one of these was competently made, corpus-grounded, ear-gated — and each one is another
local rule in another local decider. The operator called the ceiling on 2026-08-26 because the
series was visibly unbounded. It is unbounded **by construction**: with N blind deciders there
are O(N²) boundaries, and every patch adds a decider.

### 1.2 The duetto crash is the whole disease in one bar

`compose --genre duetto --seed 1 --subject prize_C_314_168`: the bar-3 entry leaves voice 0 at
A2; the bar-4 episode opens it at C5 (`EpisodeSpec.opening_octave`, planned from the tension
arc at the episode's first bar, predecessor-blind — `src\episode\episode_planner_build.py:249`).
27 semitones. The #0160 repair (`reseat_rep_seams`) pulls the rep down an octave — into an L004
crossing, because the shift is partner-blind too. The by-construction gate
(`render_finalise._assert_no_episode_crossing`) then correctly refuses to emit. **Three
mechanisms, each locally correct, jointly wrong** — and the bar-44 sibling (episode bass ends
G3, retrieved cadence self-grounds at F#1, 25 st) never even reaches a repair, because
`reseat_cadence_seams` skips retrieved gestures (`src\driver_cadence_reseat.py:102`).

### 1.3 The inventory (verified across the tree this session)

**Six plan/render register deciders, none seeing another's output:**

1. `arc_planner.register_target` — arc band, narrows toward the apex (`src\planner\arc_planner.py:152`).
2. `episode_planner_register._voice_register` — a **parallel reimplementation** that *widens*
   toward the climax; the docstring admits the divergence (`src\episode\episode_planner_register.py:22-28`).
   The episode's whole register is one band sampled at `gap_start` — one number per episode
   (`episode_planner_build.py:233`), which four downstream mechanisms then argue with.
3. `entry_planner_registers/_octaves/_lines` — arc band + greedy nearest-previous octaves;
   plus `_search_anchor_grid`, which **renders every candidate and ranks by `check_piece`
   fault count** (`src\planner\entry_planner_build.py:161-266`) — the way-of-working's
   checker-optimisation loop, mechanised inside the planner.
4. `cadence_planner_octaves` — soprano seated blind from the arc, bass against the soprano;
   no predecessor input (`src\planner\cadence_planner_octaves.py:97`) — which is exactly why
   the #0150 reseat exists.
5. `figure_register_trajectory` — the one real trajectory (whole-piece, per-bar, per-voice
   continuity) — for **the figure voice of two models only**; the periodic path stamps no
   targets at all and gait seats every bar at the constants 67/52
   (`src\composition_model\periodic.py:236-243`, `src\gait\gait_span.py:79-88`).
6. The exordium's own pickers — which **re-read `harpsichord.yaml` from disk** for their
   ceiling, bypassing `Scoring` entirely (`src\exordium\exordium_octave.py:17-39`).
7. The continuo/arioso surface — the one sanctioned 3-voice texture — seats its bass from the
   module constant `_ARIOSO_BASS_TARGET_MIDI` with hard-coded voice indices
   (`src\surface\surface_continuo.py`), outside every decider above (found by the 2026-08-27
   N-voice audit; it joins the frame at S8 with the periodic path it rides).
8. The canon path — a live genre with its own register authority the first draft never named:
   `src\canon\canon_band.py` seats the whole piece in one tonic-anchored band of width = the
   canon interval, and the comes is DERIVED (`comes(t) = dux(t−d) + interval`), so its
   register can never be independently placed (found by the 2026-08-27 pre-mortem). Canon is
   **by-construction register** — the band IS its proof object, crossing impossible by
   geometry, the derived comes admits no event vocabulary — and is **formally exempt** from
   frame/events: its band registers as a degenerate frame row so `validate_register_plan`
   has a defined verdict instead of an undefined path. One canon compose joins the S4 and S7
   gate checklists (canon subclasses the imitative model — inheritance leaks are the risk).

**The repair layer:** ~46 obligation/guard mechanisms tree-wide, ~28 of them genuine post-hoc
correctors, 11 of which can silently decline and leave the fault to the checker. Three are the
same whole-octave shift written three times (`entry_planner_octaves.seam_octave_shift:26`,
`render_rep_reseat._continuity_shift:59`, `spun_parallel._seam_shift:73`). The full table is in
the session's inventory; the design below names each one it deletes.

**Two seam-state contracts, two shapes, no shared authority:** the spun path threads
`SpunCarry` (per-voice realized tails — and it genuinely feeds seats; since `prelude_voices.md` §10 S1.5b R0
the ONE voice-keyed `realizer.seam_carry.SeamCarry` of every spun and pedal span); the episode path threads
`ctx.prev_seam` (one vertical) — which reaches **only** a parallel veto, an exchange veto, and
the post-hoc reseat. **No episode seat reads it** (`src\episode\render_grids_register.py` — the
"register authority" `seat_voice` sees compass only). Register continuity across an episode
boundary is architecturally a repair, never a decision.

**Five compass layers plus six module-local register constants** — and the seat and the checker
disagree about what "in compass" means on a keyboard: the spun seat bounds by the hand
(`sounding_low/high`, 36 st), the checker and every reseat by the body union
(`Scoring.voice_compass()`, 60 st). A 24-semitone disagreement inside the word "compass".

### 1.4 Why three competent days could not stop this

Each session's scope was one fault, and at that scope the minimal correct change *is* a local
rule — every patch above passes way-of-working review in isolation. The shared cause is visible
only at architecture scope, which no single-fault session is allowed to reach. Worse: the
operating method itself (*predict, then one confirming compose*) has become unworkable here,
because predicting a register outcome now requires simulating ~28 interacting correctors. The
last three days' "surprises" were not failures of discipline; they are what the architecture
does to the discipline. **A predictable engine is a precondition of the project's own method**,
and the current register machinery is beyond prediction.

---

## 2 · Root cause

**Register decisions are made without the inputs that determine them, so a correction layer
re-decides them after the fact — and D008 names that layer illegal** (*"generators construct
correct output; nothing downstream repairs it"*; X001 post-realisation pitch adjustment,
X002 iterative fix loops — both merged into D008; also D010, D002, L025, L030).

What determines where a span's music sits, and who can see it today:

| determining input | seen today by |
|---|---|
| the whole piece's register shape (apex, gather) | nobody (arc apex fields exist, largely inert) |
| the voice's own previous line (seam reach, L003) | spun path only (`SpunCarry`; the voice-keyed `SeamCarry` since S1.5b R0); episodes/entries/cadences: repairs only |
| the partner voice's concurrent line (L004) | `spun_seat._support_octave` only — the one joint seat in the tree (`register.support_seat.support_octave` since prelude_voices.md S1.0 C10) |
| the material's own reach and contour | the seat window (`register\seat_window.py`) — this part works |
| the instrument's hand compass (L003 hard bound) | inconsistently (five layers, two doors to `max_leap`) |

Every register fault of the last three days is a row of this table missing at one decision
site. The repair layer exists to reintroduce missing rows after realisation — at which point
D008 forbids the honest fix (change the pitches), so the repairs shift whole octaves, which is
too coarse (the trajectory's own measurement: this vocabulary "either steps within its octave
or jumps a whole one, and has no vocabulary in between",
`src\planner\figure_register_trajectory.py:46-73`), and each shift is blind to the other rows
— the duetto crash is `reseat_rep_seams` fixing L003 by violating L004.

One further root, and it is the deepest: **the corpus's smoothness does not come from octave
choice at all.** The trajectory module measured it — Bach's median per-bar register move in the
WTC preludes is 2.46 st against our 4.04-5.00, *and the median is 5.00 under every leash and
even under the global octave optimum*, because 5 semitones IS the falling-fifths root motion
and our figure is hard-anchored to the chord ROOT. *"The register's real jaggedness is the
figure's ANCHOR, not its octave"* (ibid.). Bach reaches 2.46 by **re-voicing** — the next bar's
figure anchors on the nearest chord member (root, third, fifth), i.e. the bass function is a
planned line, not a root dump. When this was written the spun figure had no such degree of freedom:
its anchor was the root. (Not "in every family": the Device E compound carrier's shapes always
opened on the third or fifth too, and since 2026-09-22 the episode's broken-chord carrier re-voices
its anchor at every rep joint to the member nearest the voice's previous close --
`counterpoint.arpeggio_anchor`, #0414, operator ruling S5.1 item 12 of `algorithmic_fingerprints.md`;
at a joint inside its slot, the nearest member other than the close itself, never a re-strike, 2026-10-02.)
§4.3 makes the anchor a planned decision; that — not more octave logic — is what makes Bach's
numbers reachable at all.

**The spun figure's lever was BUILT and REVERTED on 2026-09-23 (#0415, build at `1714fc477`).** A
per-bar anchor line beside the unchanged octave -- an upper figure opening on the third, the fifth
below or the fifth above its seated root by voice-leading from its previous opening, never the root
-- moved the upper figure's median bar-opening move **5.00 -> 3.00**, exactly as predicted, over 14
`prelude` seeds with 0 errors. It is reverted because the SECOND voice cannot take it: the moving
peer's pinned downbeat ranks imperfect consonance with the figure ABOVE the root, so under a figure
opening on the fifth the root is a perfect fifth and loses -- the peer stated it **0/88** such bars
(133/141 under a third), and the lowest downbeat voice on the planned root fell 0.839 -> 0.567.

**The combined attempt, the same day (#0415, build at `dd6571e7f`, reverted), found the second
condition.** With the peer's pinned root outranking every consonance (only a dissonance above it),
the root came back under a PERFECT fifth in 70 of 71 bars -- and the guard still failed, 0.797
against 0.82, because the anchor line opened 17 DIMINISHED chords on their fifth: a tritone over
the root, so the root is a dissonance there and rightly loses (the 'turkish' b5 of
planner_authority.md S12.6, arriving by the anchor this time).

**The final attempt (`ef404b4a4`, reverted) added that condition and every number landed as
predicted** -- guard 0.836, upper-figure opening median 3.00, 0 errors -- **and blind Bob refused
3 of 3 pieces.** His first fault on one of them is the lever's own: parallel fifths into the
barline, a root a perfect fifth under a fifth-opening figure entered from a fifth (the peer's
downbeat veto does not see the previous bar). The other refusals are replays the anchor did not
remove and cell/peer clashes present at the base. So the sub-octave lever is REAL (5.00 -> 3.00,
the octave untouched) and NOT SHIPPABLE as built: a fifth opening needs the second voice to state
the root under it AND veto the fifths that root makes across the barline. Full record in #0415.

---

## 3 · The musical model (corpus + Bob)

The design must encode a model of what register IS. Three sources agree on one model.

**The corpus** (`planner_authority_measurements.md` §1, 216 movements): register seat is a
**curve, AR(1) per voice about a per-piece centre** — bass centre 54.0 (per-piece sd 3.4),
treble 71.5 (sd 2.7), lag-1 +0.439; the two voices' centres are independent (r = 0.081; *"do
not encode the gap"*); octave jumps are rare events (3.56% of barlines in the lower voice,
1.91% in the upper). Hand changes: the incoming hand continues from **its own** previous bar
(median 3.5 st) never from the outgoing hand's (median 17), per-voice smaller in 95.5% of
hand-changes (#0333 measurement, 2,560 barlines). Prelude bar seams: median 2 st, p95 11,
p99 19 — a two-octave snap is the 0.2% tail and physically illegal.

**Bob** (design consult, 2026-08-26 — full text Appendix A), the parts that bind this design:

1. *Register is a property of the **material** a voice currently carries* — anchored by
   thematic statements, moved by **quantised, motivated events**: a sequence transposing in
   instalments, a new entry asserting a new octave, a cadence dragging the bass to where
   cadences live. Not a drifting tessitura, not a random walk. (The AR(1) numbers are the
   *signature* of this mechanism — long stationary stretches plus rare motivated moves — not
   a generative recipe. Drawing i.i.d.-ish walks would be the "statistics not gestures" error.)
2. A direct large leap between phrases is idiomatic **only as a thematic entry after a breath**
   (rest / cadence / figure-completion): *"the ear files a new entry as a new event, not as
   melodic motion."* Mid-line vaults are faults.
3. A hard register swap is legitimate **only as invertible counterpoint at a formal joint,
   with the material changing hands** (Invention 6's second half). *"When two anonymous
   figures merely trade altitude across a barline, the ear loses both threads at once."*
4. The octave-plus bass drop into a final cadence is *"practically a signature"* — prepared by
   a lead-in walk when craftsmanlike. **The real fault is the unfloored high ending.**
5. The root rule is **functional, not metrical**: *"roots at arrivals, free legal bass tones
   (root or third; fifth as passing 6-4) inside patterns — the sequence itself pays the
   harmonic bill."* This is the corpus's 6-3 chains and 7-6 ladders, and it is the same
   re-voicing freedom §2 found missing.
6. Between systematic drift (small steps, no shape) and occasional large planned entry leaps,
   **drift is far worse**: *"the climax lands wherever the random walk happened to be … damage
   (b) is structural and unrecoverable by any amount of local polishing."*
7. *"One fabric. I hold the registral shape of the whole piece — where the single highest note
   falls (once, late), where the hands open widest, where they gather for the close — and I
   place each phrase inside it. **Phrases that are placed rarely need ferrying.**"* His blind
   prediction for locally-decided register with patched seams is precisely the operator's
   standing complaint: *"it wanders — or sounds fine and he'd rather hear something else."*

**The live design** already mandates this and never received it: register is declared a
curve-class axis (*"a per-piece centre and a process — never a rate"*,
`planner_authority.md` §3); the tension arc names register a carrier and carries
`register_apex` (per voice; axes.md §4, `src\common\domain_cadence.py`); the mined climax
placement laws exist (`src\planner\climax_placement.py`: panel ≤ 6 bars, ends by 0.75 of the
span, terminal liquidation universal in the final 1-3 bars). What is missing is solely the
owner that coordinates them.

---

## 4 · The design

Five objects, one owner. Everything below is planner-side except 4.4 (the render contract) —
A005 holds: all draws in the planner, the renderers deterministic.

### 4.1 The RegisterFrame — the piece's register shape, drawn once

A frozen per-piece object, drawn from corpus distributions (D018: distributions, never fixed
numbers; R4a hierarchical, R4e hull-blended; per-axis RNG stream):

```
RegisterFrame(
    home:        {voice: (centre_midi, half_width)},   # bass ~N(54, 3.4), treble ~N(71.5, 2.7); drawn via ONE
                                                       #   draw_homes(voices) function. Independence of the two
                                                       #   centres is a 2-VOICE MEASUREMENT (r=0.081), gap-protected
                                                       #   by the >4-sigma outer gap — not a frame principle (§6.8)
    apex:        (bar_range, {voice: apex_midi}),      # ONE apex, placed by climax_placement's mined laws,
                                                       #   heights from the arc's existing register_apex fields
    opening:     {voice: disposition},                 # where the piece opens relative to home (mined)
    gather:      (start_bar_from_end, {voice: target}) # the close's register destination (bass floor idiom)
)
```

**`draw_homes` conditions on the carrying instrument (2026-08-27 ensemble audit).** Each
voice's home is drawn truncated inside its `VoiceCapability.planning_band` — which is already
body-grouped (`Scoring.voice_planning_band`, the A006 consort-floor-leak fix): keyboard hands
keep the body-union band, a consort voice gets its own instrument's tessitura -- except a voice
bound to ONE keyboard hand for the whole piece, which plans in that hand's own band
(#0400, 2026-09-16; its compass stays the keyboard's). The mined
centres are the **harpsichord prior**; unconditioned they are provably infeasible on consorts
shipping today (`violin.yaml` floor 55 > bass home 54; `recorder_soprano.yaml` floor 72 >
treble home 71.5, and `recorder_duo` / `oboe_violone` compose via `--consort` now).
Per-instrument-family homes are authored-or-mined at consort adoption (§6.9); the draw
asserts `home ± half_width ⊂ band`.

This replaces, as the single source: the two divergent register-target models (§1.3 items 1-2),
the module-local constants `FIGURATION_UPPER/LOWER_TARGET_MIDI` 64/52, `GAIT_MELODY_TARGET_MIDI`
67, `SUBJECT_MIDI_FLOOR` 53, `_ARIOSO_BASS_TARGET_MIDI` (§1.3 item 7), and the exordium's YAML
re-read. *(As built, 2026-09-29: the frame did not absorb the seat targets. 64/52 and the bass-led lift
12 left the constants at the N-voice parts core's K4 as FORM data, `data/seat_targets/ear_approved_2v.yaml`,
read by part through `register.span_frame.seat_target` -- `nvoice_parts.md` §3.3; the gait's 67/52 followed at
the core's K11, as the gait's own file `data/seat_targets/gait_2v.yaml` (by owner selector, lift 0), read through
`gait.gait_parts`. The home-space note below is why they are not frame homes.)* *(As built (K10,
`nvoice_parts.md` item 120): the frame did not absorb the exordium's either. `SUBJECT_MIDI_FLOOR`, its ceiling
`SUBJECT_MIDI_CEILING` and the exordium's YAML re-read of the harpsichord file left `src/` at the N-voice parts
core's K10: a voice sharing a body is seated in `exordium.exordium_octave.shared_body_frame()`, the planning band
of the DEFAULT binding's first part (`data/formations/_defaults.yaml`, 53-84 today), read through the scoring's
one Instrument builder; keyboard D018 debt, named as the swap test's keyboard exemption is.)* The frame is *where the ear's
standing rulings live*: a bass-led carrier lives IN THE BASS (#0244 — the home centres encode
it); the apex happens once and late (Bob; climax_placement); the close has a floor (Bob Q4).

The frame is NOT a clamp. It is the drawn centre of the curve axis the live design already
declares; the one hard bound that exists today is the hand compass at realisation (L003).
(The physical leap ceiling was excised — operator ruling 2026-08-31; leaps are bounded only
stylistically at generation.) #0244's lesson is honoured structurally: homes
are drawn per voice ROLE, and no mechanism below may lift a floor to dodge a fault.

**Apex supremacy and attainment (frame invariant — added 2026-08-27 triage).** As first
drafted, `frame.apex` was produced and consumed by nothing — no event, no DP cost, no ledger
row — while §4.1 deletes `arc_planner.register_target`, the tree's only current apex-approach
mechanism: the design would have *regressed* on apex attainment. The invariant: the apex is a
**supremum, not a waypoint**. For every voice, a span placed outside `apex.bar_range` must
keep its **seat-window budget** (the converted, cushioned reach of `fig_seat_window` — never
raw diatonic `cell_reach`, whose strong/skip snap can round a realized note ~a third past its
literal position) below `apex_midi[voice]`; and the **event chain** must schedule at least one
event (an entry or a sequence-walk) into `apex.bar_range` whose planned seat/exit attains
`apex_midi` — attainment is an obligation on the EVENTS, never a cost-field drift toward the
apex (register stays stationary between events; steering-without-events is §7.4's rejected
drift-with-walls). Enforced as an `apex_supremacy` row in `validate_register_plan` beside
reach/order/compass, with E007 reject fixtures (a plan seating a non-apex span above the apex;
an apex nothing can attain); infeasibility resolves by the §4.2 ladder (re-place; re-schedule
an event into the range; reject). Two placement facts the frame must absorb, both settled by
M1 **before S1 stamps the first frame**: `climax_block` declines on the majority of pieces and
on every invention (`src\planner\climax_placement.py:119-121`), so the apex's bar is placed
from M1's mined position distributions, with climax_placement's laws where they fire; and the
tree's one EAR-approved carrier drive — #0207's pre-cadence chromatic gather
(`device_schedule_gather`, summit headroom) — puts the treble's true summit PAST
`CLIMAX_LATEST_END`, so whether the apex is strictly singular or admits the late gather crest
is fixed by M1's singleton-ness measurement, not assumed here.

**Supremacy at the SEAT and at the NOTE (as built).** The predicate is `RegisterFrame.breaks_apex`,
read by the validator's `apex_supremacy` row. At the seat, the figuration walk's DPSpan refuses a seat that
breaks it (`prelude_voices.md` S1.0 C29). At the note, since the N-voice parts core's M1w
(`figure_memory.md` S4.2 "M1w"; `output/nvoice_parts/m1w/design_c3.md` S2.2), an UPPER second voice never
sounds above its part's planned apex at any onset: the same predicate filters the solved peer's
candidates (`planner/spun_line_gates.py`), one set for G, the span solve and L. Hard, never priced (L025); a
filter that empties an onset is an L030 refusal. A lower second voice keeps its floor (compass, lane).

**Superseding re-scope (2026-08-27 pre-mortem — the "once, late, singleton" premise is
REFUTED at population level).** Measured on canonical.db (preferred 2-actuator movements,
≥16 bars, ≥100 notes, n=247): the upper voice FIRST touches within 1 st of its piece maximum
at median position **0.24** — 52% in the first quarter, only 13% at ≥0.60; 68% attain the
near-max in ≥3 distinct bars (median 4); only **9% are singleton**; median LAST attainment
0.85. The modal Bach register shape is a **ceiling asserted early, revisited, last touched
late** — a corridor with recurring crests, not one late peak. So M1 mines per-movement
**shape-class tags** (early-assert-corridor / mid-crest / late-singleton / flat: first-attain
fraction, attain-bar count, last-attain fraction), the frame carries the tag, and
`apex_supremacy` as stated above applies only to the **late-singleton class**; for corridor
classes the invariant inverts into a ceiling-corridor (the ceiling may be attained repeatedly;
what is forbidden is exceeding it outside attainment events). Bob's "once, late" survives as
one class among several, drawn at corpus frequency — not the schema.

**Home space, and the clearance constraint (pre-mortem).** The drawn homes are **per-bar
sounding-centre space** (what the 54.0/71.5 measurement measures); the deleted constants
64/52/67 were **root-anchor seat targets** (and stay seat targets: 64/52 Form data since the parts core's K4,
67 at K11 -- see above) — a different space, ~7.5 st apart for the treble,
bridged by the cell's contour reaching up from its root. Each family's home→seat conversion
goes through the existing seat-window/cell-reach machinery (the same conversion the apex check
specifies); an S2 prediction pins it: per-bar sounding centres of unchanged spans are
preserved (a prediction, never a byte comparison — E008). And `draw_homes` carries one joint
constraint: home windows must respect `FIGURATION_SUPPORT_CLEARANCE` (#0264's two-layer
contract — the tree's sustained-collision ear lesson), rejected/redrawn at draw time, with a
spacing/clearance row type in the §4.2 open row set for the concurrent-span discharge.

### 4.2 Register events and the SeamLedger — every register move is motivated

Bach's register moves are a closed vocabulary (§3). The plan annotates the span chain with
exactly these events; **between events, register is stationary at the frame home** (the corpus's
long AR(1) plateaus):

| event | what it is | seam it licenses | mediation it requires |
|---|---|---|---|
| **continuation** | same voice, same material stream | small (walked; corpus median 2-3 st, p99 19) | none — it IS the discipline |
| **entry** | new material statement in a voice | free octave choice within frame; leap ≤ the continuation reach bound | **a breath**: rest / cadence / completed figure before it (Bob Q2) |
| **sequence-walk** | rep-wise transposition | entry→exit displacement = reps × step, known at plan time | none — the instalments are the mediation |
| **exchange** | invertible counterpoint: a **permutation of material carriage over a voice subset** (the 2-voice case: the pair swap) | the permuted voices move wholesale; the ledger row records the `{voice: material_before → material_after}` mapping, not a swap flag | **a formal joint + thematic identity** (Bob Q3); never an anonymous altitude trade |
| **gather** | the close's lead-in | walks each voice to the cadence register | owned by the close engine (§4.5) |

**The SeamLedger** is the plan's proof object: for every span boundary, the seam's type, the
planned exit/entry register of each voice on both sides, and the three checks — reach
(|exit − entry| ≤ the per-type reach bound per voice), order (no unplanned crossing, checked
**per adjacent voice pair** at the boundary vertical), compass (both sides born-in-compass).
The row set is **open data, not a closed enum of three**, and a row's proof is discharged one
of two ways: **by geometry** (disjoint windows make the fault impossible) or **by
solver-obligation + postcondition** (a hard veto in the solve, proven at emit) — §6.5's
pedal-span concurrent-window row is the first instance of the second type, stated here as the
general mechanism, not a special case. **A row's POLICY is keyed by pair CLASS, derived from
the live body topology** (`Scoring.voice_bodies()` — the #0103 shared-body selector, the
solve's `enforce_no_cross = not is_consort`, and the body-scoped emit gate are this row's
existing implementation, which the ledger inherits, not replaces): shared-body pairs carry
the strict order row; **distinct-body pairs carry none** — register inversion between two
instruments is idiomatic counterpoint, the checker already says so
(`piece_checker_crossing.py:120-125`) — and "adjacent" is defined only where an order row
exists, i.e. within a body. *(Since the parts core's K5 the ledger reads the order pairs from the
formation, `Formation.order_pairs()`: adjacent parts in each body's declared order, upper first. The
`principal_runner` rows stay on every pair class, oriented by the planned texture's side, until M4's
shared-only gate (the distinct-body ruled move; a distinct pair's side from the home windows is T1's) --
`nvoice_parts.md` §5.1-§5.2, S10.6 items 52, 58 and 68.)* Exit registers are **plan-derivable**
(seat + the material's known contour delta; a sequence-walk's exit is seat + reps × step), so
the whole ledger is provable **before any note exists** — the same "impossible by construction"
standard `root_pin.md` set, applied to geometry. `plan_invariants` gains
`validate_register_plan`; it ships with reject fixtures (E007): a plan whose seam breaches
reach, or whose exchange has no joint, must be refused at plan time.

**The entry after a PHRASE BREATH (stage BR.1, 2026-10-01)** is the first planned producer of the
**entry** row's breath: a phrase breath lands both parts, holds, and releases them together before the
next unit's downbeat (`common/domain_breath.py`, the BR design's S4, S6). The voice-led figure entry
(`planner.spun_runner_entry`, `praeludium_figure_entry.md`) reads it as this row's licence -- "a resting
hand repositions free" (`planner_authority_rejected.md` §8) -- and prices none of the barlines the breath
frees: every bar whose downbeat lies in the breath's (P, barline] is a free entry (`EntryBar.free`). Its
octave stays the register trajectory's leash-admitted choice; only the barline cost goes. The register
plan reads the runner window's `seat_midi` alone, which the breath does not move.

**Amended 2026-09-28 (the parts ruling, `nvoice_parts.md`): between separate players a planned
crossing is a HOME decision, not an event.** The parts census shows crossing happens only between
parts whose homes share a register. Among Bach's obbligato sonatas, pairs whose homes sit more than
a tenth apart are upside down 0.2% of the time, and pairs within a fifth 31%. And between players the
"stationary at the frame home" principle holds PER PART, with homes free to overlap. So when the
texture wants two distinct-body parts to cross, the frame places them in one band, and the crossings
that follow are **continuation**. They carry no order row (the distinct-body rule above) and no new
event type: `planner_authority_rejected.md` §8 rejects a registral-dialogue event, and this needs
none. Where MATERIAL changes hands at a crossing it is an **exchange**, this table's formal joint,
unchanged. What a distinct-body pair does carry is the perceptual target's two refusals — no
sustained **fusion** and no **collision** (`nvoice_perceptual_target.md` §1.1 as amended) — whose
rows `nvoice_parts.md` specifies. Organ manuals and identical instruments are separate players
(`vocabulary.md` §5).

Where the ledger cannot be satisfied, the **plan changes** — the co-selection ladder
(vocabulary.md §7: fix upstream, never bend notes; the root_pin feasibility pattern):

1. re-place the span (another octave inside the frame);
2. convert the seam to an **entry**, the reach the breath the idiom wants anyway would license
   (`register_ladder._rung_breath`: an `entry` event with carriage `breath`; it writes no rest and
   moves no note -- not the phrase breath of stage BR);
3. re-schedule or drop the exchange (it was not at a joint — it was never musical);
4. shorten / re-step the sequence-walk;
5. reject the cell/subject at the draw (`cell_seats_spans` already exists as the precedent).

The ladder terminates (rung 5 always exists) and every rung is a *musical* move — note that
rung 2 is Bob's own mediation, not an engineering trick.

**Ladder semantics (2026-08-27 pre-mortem — the ladder must not become plan-time
whack-a-mole):** (i) a **rung 0** precedes material rungs — frame feasibility against the
form (an unattainable apex on a short form, a band-edge home) is checked and conditionally
redrawn *before* material draws, else lawful-but-infeasible frames cause rung-5 thrashing;
(ii) every rung is expressed as a **change to the DP's input** (a removed candidate, a
seam relaxed as an entry, a shortened walk, a rejected cell) followed by a **full re-solve of the
chain** — the ladder never edits a placement chain in place (local plan-repair would be the
§1 disease reborn at plan time); (iii) on committed-subject paths (the DCP library:
deterministic, no retry — `subject_source_dcp`) **rung 5 is a named plan-time refusal
(L030)**, never a pool walk: silently re-keying which subject a seed denotes breaks
per-seed reproducibility and the operator's seed-keyed A/B instrument; (iv) every rung firing
and every refusal is **trace-logged** (rung id + the infeasible seam), and §11 carries a
bounded-rate prediction — ladder firings are tail events, reviewed as one number at each
stage gate (survivorship bias otherwise: the distribution test sees only survivors).
**Reach bounds are per row TYPE**: an entry row uses the same reach bound as a continuation
(the breath is relocation time); a **continuation row uses the M4-mined per-type quantile bound**
(p99-class, ~19 st) — so M4's output is
BINDING on the ledger, not merely descriptive. And every ledger row declares its
**exit-proof mode**: a *point-pinned exit* (the solve receives a hard terminal-note
obligation — congruent with S6's arrival pins) or an *interval proof over the window hull*
(reach proven for worst-case extremes) — because episode exits are solver-chosen at render,
"provable before any note" is false there without one of the two.

**Two derivation notes, recorded now so S1/S3 do not invent them locally (2026-08-27 triage):**
the event classifier is a pure plan-side function, specified in S1's own paper design (E001) —
material carriage is **derivable from existing fields** (`EntrySpec.lead_voice`/`treatment`,
`EpisodeSpec.lead_voice`/`exchange_at`, `FigurationSpec.lead_part` → the span's planned runner
(`register.span_frame.texture_of`; `SpanRoles` until the parts core's K5, `lead_role` until its K3); the
dominant-prep leader swap reads the plan-side HarmonicGrid's prep stamps
(`harmonic_planner_dominant.py`), never `EpisodeSpec.harmonic_progression`, which does not
encode prep) — **no new spec fields**. And the **formal-joint set is deliberately NOT defined
here**: today's `exchange_at = n_reps // 2` would make "at a joint" vacuous by construction,
foreclosing exactly the question Bob Q3 poses (Invention 6's swap is a form-level division,
not a mid-sequence rep seam) — the definition is corpus-informed (M4) and lands **post-S0,
pre-S3**, with a Bob consult if the mined boundaries leave it open. Finally, the **gather** is
a register-DESTINATION event, not a monotone descent: it must admit the ear-approved late
treble summit (#0207's pre-cadence chromatic gather) on the ~14% of preludes that deploy one.

### 4.3 The RegisterScript — the fabric itself, solved globally

The output object: **per bar, per voice** (finally both voices — `GaitVariant.bass_targets`
exists and is never produced today; the melody-skeleton bass has been falling back to the
constant 52 forever), the planned register target and its window, whole-piece, absolute-bar —
the existing carrier (`GaitVariant.register_targets` / `register.span_frame.fig_register_target`)
generalised from "figure voice of two models" to the engine. Two shape rules for S1's fresh
object (2026-08-27 audit): it is keyed `{voice: (target, window) | TACET}` — **never** twin
named melody/bass fields (the `register_targets`/`bass_targets` pair is the legacy it
replaces) — and the per-bar value admits **tacet**, with **no forward-fill**: a resting voice
has no register, and forward-filling it would let the ledger prove bogus continuation seams
across rests. This is present-tense correctness, not future-proofing — the device-schedule
`solo` spans rest their non-runner (seated T and not rendered since prelude_voices.md S1.4 B1;
TACET in the script since S1.4 B3), so today's carrier fills exactly such a hole. A tacet stretch is a **state, not an event**; re-entry after it is an **entry event
whose breath is the rest itself**.

**Solved globally, not greedily.** Each span has a small candidate set (the octave seats inside
the frame that its material's reach admits — `octave_seats` already enumerates it). Seam costs
couple consecutive spans (per §4.2's types); frame costs anchor each span (distance from home /
event target). One dynamic-programming pass over the span chain picks the placement chain of
minimum total cost — deterministic, integer, no RNG, and cheap (tens of spans × a handful of
candidates). **The DP's state is the span's placement VECTOR — one seat per sounding voice**;
at two voices with disjoint windows this factorises into per-voice threads joined at exchange
events, which is the form S2 builds — but the vector is the contract, so window-overlap
coupling (§4.2's solver-obligation rows) and more voices widen the state, never the algorithm.

**The cost algebra is committed here, before S1, or it becomes the next knob farm
(pre-mortem):** costs are either **co-equal unit costs in semitones** — the #0331 precedent,
whose joint cost works *because* home is co-equal and unweighted (the module's own table
proves the trade: the global octave optimum halves octave events at a home spread of 7.93 st
vs 4.85 — the span-centred seat #0244's ear refused twice) — or **corpus-quantile costs**
(each move priced as its quantile rank under M4's per-type seam distributions: measured,
never tuned). **No stage may introduce a numeric weight ratio without an operator ruling**
(D016 by name; reaching for a weight is the way-of-working's hard-stop tell). The tie-break
is total and stated: nearer home, then the lower seat, then the earlier candidate — with a
fixture exercising a genuine tie. S1 ships a property test cross-checking the DP against
brute-force enumeration on small instances (≤6 spans × ≤4 candidates, exchange joins and
tacet gaps included), asserting equal cost AND identical chain (E005: a wrong solve is
plausible-but-off *everywhere*, which only A/B listening would catch, and evenings are the
scarce resource). §11's prediction 4 gains a **home-spread bound** (per-voice |seat − home|
sd within the corpus's ~3.4-3.9 band) so seam-smoothness pressure cannot re-enter the #0244
zone; seed-23's rosalia stays a regression fixture (prev-domination lock). **Event-bar
keying:** a bar containing an event boundary is keyed to the event's side — the entry's seat
governs from the event ONSET (entries land mid-bar today: `EntrySpec.delay` is in whole notes -- it read "in beats"
until the parts core's WS, 2026-09-30), the
predecessor's window closes there, and the ledger row anchors at the event onset, not the
barline; the script accessor takes (bar, onset-within-bar) at event bars. This
subsumes the greedy left-to-right `prev_by_voice` walk and removes its one structural blindness
(a locally-best seat cornering the next span — the class #0331 patched at one boundary). The
four hand-written rules of `figure_register_trajectory` fall out as special cases:

| today's rule | in the script |
|---|---|
| state-bar joint cost `|m−home|+|m−prev|` (#0331) | the DP's node cost + edge cost at one boundary |
| marching home-first + leash | a sequence-walk event: entry placed by frame, exit = entry + walk |
| `DEVELOP_HOME_LIFT` ±12 | the walk event's planned entry ("opens high, marches down") |
| swap suppression + per-voice prev (#0333) | an entry event: placed in the incoming voice's own frame neighbourhood |

**The anchor becomes a planned degree of freedom.** This is the load-bearing musical change
(§2, §3.5): the harmonic plan gains a per-slot **bass-function** decision — which chord member
the low voice anchors on (root / third / fifth-as-passing) — planned as a LINE (stepwise where
Bach steps: the 6-3 chain, the 7-6 ladder), with **root mandatory at arrivals** (piece start,
cadences, key arrivals, post-sequence landings — Bob's functional rule, and `unrooted_arrival`'s
own definition). `HarmonicSlot` carries it; the script seats it; the figure families anchor on
it instead of hard-coding the root. This single field is what gives the engine Bach's 2.46 st
re-voicing vocabulary, dissolves the "root dump" jaggedness at source, and is the partimento
model (the planned bass line) rather than an invented recipe — Tier 6 already holds the rule-of-
the-octave references. It is corpus-measurable before building (§8, M3) and ear-gated after.

### 4.4 The render contract — realise inside the script, prove you did

- **Seats read the script.** Every seat (`spun_seat._bar_bases` [`register.support_seat.pair_seats` since
  prelude_voices.md S1.0 C10; `planned_support_seat`, against the line plan's planned runner root, since the parts
  core's M1, `figure_memory.md` S3.4], episode `seat_voice`, entry
  and exordium octave pickers, cadence seating) takes its target from the script — never from
  a module constant, never from a private arc call. `seat_voice` and its kin stop being
  deciders and become an assertion that the planned seat fits.
- **One seam-state object.** `SpunCarry` and `ctx.prev_seam` unify into one realized-tail
  contract (per-voice tails, the SpunCarry shape — it is the one that already feeds seats),
  threaded through **every** boundary including cadence stamps and episodes. Its consumers are
  exact-pitch concerns only (the D013 parallel veto at seams, approach figures) — register
  rescue is no longer among them, because the script already proved the seam. *(Built for the figuration
  spans at `prelude_voices.md` §10 S1.5b R0: the spun and pedal carries are one voice-keyed
  `realizer.seam_carry.SeamCarry`, built from each span's rendered notes. The episode half, `ctx.prev_seam`,
  and the cadence stamps are still owed.)*
- **One compass authority.** `VoiceCapability` becomes the single door: seats, solvers,
  checker and gates all read the compass of **the actuator currently carrying the voice** (at
  two keyboard voices the voice→hand map is constant, which is what makes this "per-voice hand
  compass" today — the phrasing, not the door, is 2-voice) and the same `max_leap` (excised
  2026-08-31, §4.1) (today: five layers, two doors, and a 24-st seat/checker disagreement — §1.3). The
  body-union `voice_compass()` survives only where a *body* fact is genuinely meant.
- **Candidates are generated in-window.** The second-voice families (support / peer / shadow /
  suspension), the weave's envelope, and the episode solvers draw their candidate pitches
  within the script window for their voice — which is how L004/L003 stay impossible **where
  windows are disjoint**; wherever two voices' windows legitimately overlap (pedal spans
  today, the norm above two voices), the guarantee is carried by the ledger's
  solver-obligation row + the solve's hard crossing veto + the emit postcondition (§4.2) —
  never by a per-note side-guard. (**Superseded 2026-10-07** for the episode solve, L004 as
  amended: crossing between one player's hands is a COST, keyboards only -- the solve prices it,
  the emit postcondition became a report, `src/episode/_readme.md`.) The interior freedoms (consonance ranking, line, contrary motion)
  are untouched: the script constrains WHERE, never WHAT.
- **Postconditions throw.** Each span renderer asserts on exit: realized entry/exit within the
  planned window; the seam it just closed matches its ledger row. The pattern exists
  (`_assert_no_episode_crossing` — the tree's one true proof gate, a report since 2026-10-07); it becomes the norm
  (hygiene asserts, L021 idiom — they can only fire on a planner/renderer bug).
- **The entry render-ahead search dies.** `_search_anchor_grid`'s grid-render-and-count-faults
  loop is replaced by placement by construction: the entry's octave comes from the script
  (an entry event), the CS anchor from the pair's own invertibility data, and the seam gates
  from the ledger. A generator that searches `check_piece` output is the checker-as-objective
  disease in planner clothing, and it is the single biggest compose-time cost in Path A.

### 4.5 The close — wire the engine that already exists

> **CORRECTED at S5 Phase 1 build (2026-08-27) — see `register_authority_specs.md` §13.9.** The claim
> below that `close\close_context.py` IS the register handover is WRONG: that module is
> `resolve_bar_context`, the rhythm motion-rate resolver (no realized tail, no gather API); the
> register handover object described here did NOT exist in the tree. Wiring it would have been the
> §9.1 corpse anti-pattern this design condemns. **S5 Phase 1 BUILDS the handover** — a `frame.gather`
> target stamped onto the final retrieved cadence, seated toward that register by
> `cadence_gesture_render._octave_shift` (an octave-seat, not the variant admission sketched below).
> Operator ear ACCEPTED (keep-as-is); the gather lead-in WALK is deferred to Phase 2.
>
> **The lead-in gather WALK (Phase 2) was BUILT & SHELVED (2026-08-28) — see `register_authority_specs.md`
> §13.11: the pre-cadence bass is not a free variable of the register plan, the descent is unrealizable.
> The retrieved final's NON-ARRIVAL (a bare tonic octave held a single sixteenth — the true ending
> defect Bob named) was then fixed at §13.12: the retrieval now draws only finals whose resolving tonic
> BROADENS beyond the running surface (a `_lands` draw filter) — **LANDED @2574a34a (master + maurice,
> 2026-08-28), operator ratified.** Direction B (the pre-cadence texture-thin "gathering") was then
> designed and SHELVED at §13.13 — the body surface has no figure-safe thinning lever (the same S13.7
> wall as Phase 2). The close arc is parked ("cadence work completed for now").**

The discovery of this session's audit: the close engine of `planner_authority.md` §5 — the
handover object with the body's actual tail notes, `assert_body_lands_on_tonic`, the appended
lead-in — is **designed, unit-tested, and called by nothing** (`close\close_context.py`, deleted
2026-09-15 with the refused rhythm plan; `plan_invariants.py:244`; production callers: none). Meanwhile the retrieved final is seated
from compass floors alone, knowing nothing of the body (`cadence_gesture_render._octave_shift:35`),
and the one repair that could have caught the duetto bar-44 seam explicitly skips retrieved
gestures. The design here is simply to **finish the §5 build**:

- The **handover** carries the realized tail (last notes per voice, their registers) + the
  frame's gather target — and, since #0417 (2026-09-21), the body's own FLOOR beside it. The
  gather is a centre-relative marginal and cannot state a floor, so a close could land on its
  target and still sound from below anything the piece had played; `CadenceSpec.body_floor`
  (the script's lowest per-bar window low over the body) is the window the seat is taken inside,
  never a second target. It is the same correction the template close took at `_FINAL_BASS_DROP`:
  seat in the planned band, not in the instrument.
  **A floor alone is half the handover (#0417, 2026-09-21).** The retrieved gesture seats as one
  rigid body by whole octaves, so a window bounded only below can force the treble OUT of the
  body's register to get the bass in: in prelude C/1000 the floor left exactly one legal seat and
  its octave lift took the upper voice's seam from +13 to **+25** (E4 to F6), against a corpus
  whose upper voice enters the close by a median **0**, never drops an octave in 77 movements,
  and exceeds its own body's ceiling in **1 of 77, by +4**. The handover owes a CEILING beside
  the floor, and a rule for which of the two yields when they disagree.
- **A floor the drawn final cannot meet walks the draw on (#0417, 2026-09-23).** The final is drawn
  before the body is planned (#0346: its span sizes the body), so the draw's seatability filter reads
  the instrument's compass and cannot know the floor the register plan later states. Where that
  floor leaves the drawn two-voice frame no whole-octave seat, the close handover REJECTS it and
  re-walks the same seeded draw to the next final of the SAME span seated in both the checker's
  compass and the floored window (`planner.cadence_final_draw.refloor_final`, traced `L2 Close`),
  or refuses naming the floor. It happens at plan time, before any render -- a draw, not a reseat --
  and no final of another span is admitted, since the body is already sized by this one. Found by
  invention C/1006 under the parked W1 LS11 plan (a body floor of 43), where the renderer's guard
  asserted.
- The **gather** (Bob Q4): the lead-in bars walk each voice from the tail's register to the
  cadence's — the lead-in's musical purpose *is* register reconciliation ("the drop is a
  conclusion, not an ambush"). The final bass drop to the low tonic stays — it is the idiom —
  bounded by `max_leap` **by admission**: the retrieved-final *variant* is drawn from the
  candidates whose seat closes the seam legally (a draw-time filter, the `cell_seats_spans`
  pattern), never reseated after.
- `reseat_cadence_seams` is then deleted — including its retrieved-gesture blind spot, which
  stops being a blind spot because there is nothing left to skip.

### 4.6 The harmony obligations — same principle, same seams (secondary)

The obligation stack has the same shape as the register stack and dissolves the same way.
Scope note: **the ceiling ruling stands** — `chord_not_stated` / `unrooted_arrival` remain
warnings; nothing below is a zero-chase. What changes is that obligations move from advisory
nets into the primary constructions, so the warnings become sparse as a byproduct:

- **Arrivals are rooted by construction**: the per-slot bass-function line (§4.3) makes the
  root the planned anchor at every arrival. `plan_root_pins` — still dead code
  (`src\planner\root_pin.py:27`, zero production callers; Stage 2 landed as a hand-written
  sort-key convention that merely *mirrors* the pin) — is wired for **arrival slots**, and the
  realizer honors a pin as a hard term. **Updated 2026-09-21 (#0381):** the Stage-2 sort-key
  convention is no longer hand-written — the planner stamps a per-span `RootPinRule` and the
  four spun families read the pin it resolves to, so the decision has one home. That wire
  carries the families' OWN onset rule and is note-identical; `plan_root_pins`' every-slot
  policy is the part still unwired, and it is what this S6 item would adopt. **Updated
  2026-09-29:** `plan_root_pins` was DELETED at the parts core's K6 (address or delete), so this
  item builds its arrival pins afresh on the `RootPin` type, pinned on the formation's foundation
  (`nvoice_parts.md` S38). Inside patterns, the bass-function line (root/third)
  plus the pattern itself carries identification — Bob's functional rule, which also retires
  the finding-0332 `want`-bias question (superseded, as ruled).
- **The episode solver gets an obligation term.** Today it has none at all — root, third,
  fifth, seventh are indistinguishable to it (`solver_costs_melodic.py:142` is a flat
  non-chord-tone cost; the audit's flattest surprise). Obligation = hard at arrival slots,
  soft elsewhere; `render_knots_complete.complete_understated_slots` (the three-defect
  advisory retarget) is deleted rather than repaired.
- **One D013 dialect.** The episode DP prunes parallels on `%7` degree classes while the
  authority checks realized MIDI (`solver_pair.py:493` vs `piece_checker_parallels.py`) — the
  two-dialect drift L017 forbids; the solve adopts the single detector. The relaxable boundary
  veto (`solver_pair._pick:731-736`, which knowingly emits cross-rep parallels on its last two
  rungs) becomes a ledger-visible decision instead of a silent relaxation.
- The **weave stays** — it is the decoration-tier of the root_pin design, corpus-grounded and
  working on the prelude path; under the script its envelope guard reads the script window.
  The "upside-down figure" (chord-tone skeleton) remains the horizon it was — ear-gated, not
  smuggled in here; the bass-function line is the surgical slice of it that the register
  problem actually needs.

---

## 5 · What gets deleted, and when

Deletion is the point — *"the seat is never allowed to be wrong"* means the repairs must go,
or they will keep being the place the next fix lands. Each deletion is gated on its trigger
class being **provably impossible** (its ledger check live + its postcondition throwing), never
on a green sweep (E008).

| mechanism | file | deleted when |
|---|---|---|
| `reseat_rep_seams` (#0159/#0160) | `episode\render_rep_reseat.py` | S3: episode seats read script + ledger |
| `_reseat_entry_to_predecessor` | `composition_model\imitative.py:74` | S4: entries are events |
| `reseat_cadence_seams` (#0150) | `driver_cadence_reseat.py` | S5: close handover live |
| `_search_anchor_grid` render-ahead scoring | `planner\entry_planner_build.py:161` | S4 |
| `_seam_shift` + `_seat_shadow` side-guard | `realizer\spun_parallel.py:73,104` | S2 — but `_seat_shadow` guards a **per-note within-bar** fault (the locked 6th flips sides where the figure drops mid-bar — the eared Bb/22 fix); per-bar window seating cannot cover it and neither §4.2 proof type applies (the shadow tracks, it does not choose). Deletion gated on a per-bar geometry proof over the figure's within-bar contour ENVELOPE (side + octave chosen so the whole envelope stays one side — plan-derivable from the cell), with Bb/22 b22 as a postcondition fixture |
| `_bar_opens_on_root` back-off | `realizer\spun_gesture.py:53` | S2 — but ONLY once a per-bar opening-reach check covers its class: it guards a **within-span** bar seam (prior bar's figure close vs this bar's root opening), which the boundary-only ledger does not see (§6.2) |
| leash / lift / swap special cases | `planner\figure_register_trajectory.py` | S2: subsumed by frame + events (§4.3 table) |
| `complete_understated_slots` | `episode\render_knots_complete.py` | S6: solver obligation term live |
| divergent register-target models + module register constants + exordium YAML re-read | §1.3 | S2-S4 as each consumer moves to the frame |

(Status 2026-12-07: `reseat_rep_seams`, `_reseat_entry_to_predecessor`, `reseat_cadence_seams` and the
`_bar_opens_on_root` back-off were deleted 2026-08-31 with the per-instrument leap ceiling (`c87fa7b3f`),
ahead of the stage gates above. Still present: `_search_anchor_grid` (`planner/entry_planner_build.py:213`),
`complete_understated_slots` (`episode/render_knots_complete.py`), and the parallel family's seam shift and
shadow seat, now `seam_shift` / `seat_shadow` in `realizer/spun_parallel_seat.py`.)

Kept, deliberately: the seat-window geometry (`register\seat_window.py` — it is correct and
becomes the script's reach input); the weave; `_assert_no_episode_crossing` (promoted from
lone exception to the norm); the R014 relaxation hierarchy (it governs voice-leading *within*
a legal register, which is not this document's subject); D013's single detector and all its
veto consumers.

---

## 6 · What the goal requires that this design does not address — TRIAGED 2026-08-27

(CLAUDE.md § Designing — stated, not hidden. Triaged on operator request by a 7-item
analyse-then-adversarially-verify pass over the tree: each item is now marked **design-now**
(folded into this document in this revision), **follow-up** (with its unblock point and D014
escalation reference), **already-scheduled** (named stage), or **permanent review-gate**.)

1. **Salience — mixed.** *Design-now, folded in:* the apex supremacy + attainment invariant
   (§4.1 — as first drafted, nothing consumed `frame.apex` and the design regressed on apex
   attainment by deleting `arc_planner.register_target`). *Follow-up:* metric prominence of
   the root — unblocked after S6 (the bass-function line must exist first); escalation:
   root_pin.md's honest-ceiling section + a planner_authority roadmap item. Rhetorical apex
   loudness belongs to item 7's carriers campaign. *Permanent review-gate:* whether prominence
   and the climax actually LAND is ear territory, named in the S7 law.
2. **Within-line leaps — mostly covered; residual is follow-up-on-evidence.** Subject/CS lines
   are hard-bounded at generation, certified episode figures at selection, second-voice
   candidates by the kept `_playable` filters, and rep seams inside an episode become ledger
   rows at S3. The one interior with **no hard leap term is the episode JOINT solve**
   (`solver_pair.py`: free-position moves and knot arrivals are soft-priced only —
   `solver_path`'s solo solve already hard-caps transitions at 7 diatonic steps). No live
   repro exists; the class stays a checker-caught `physical_leap` ERROR throughout S0-S8
   (clean attribution to this class begins at S5, when the last seam-class reseat dies).
   Escalation (D014): L003 / `physical_leap`; a repro files a finding; the fix is an additive
   hard move bound in `solver_pair`'s candidate loop — no frame/script/ledger change. Note
   the §5 deletion-table correction this triage forced: `_bar_opens_on_root` guards a
   within-span bar seam and may only be deleted once a per-bar opening-reach check covers it.
3. **Sub-bar register — already-scheduled + follow-up. No design-now.** The read-interface
   question resolves itself: S1 must build a fresh script object anyway (the existing
   bar-indexed tuple cannot carry §4.3's windows) and §4.4 already routes every seat through
   its accessor, so sub-bar resolution later is that object's interior. The half-bar HARMONIC
   dimension is scheduled (M3 → S6). A sub-bar register *window* is follow-up, unblocked after
   S6, triggered only by an eared within-bar fault — and the right answer may be material
   contour inside the bar window, not a finer lookup; do not pre-commit. (Every register fault
   in §1.1's evidence is boundary-class; the corpus instrument itself is per-bar.) S2 build
   note: `melody_skeleton`'s silent constant fallback on an out-of-range bar becomes the
   accessor's assert — fallback is a sin *(done at the N-voice parts core's K11: `build_frame` asserts a
   register and a bass target for every bar, `nvoice_parts.md` §10.6 item 133)*. Escalation: post-S6 roadmap item, trigger = a filed
   finding with an eared repro.
4. **Exchange quality — already-scheduled + follow-up + permanent review-gate. No new spec
   fields.** The event classifier is S1's E001 paper-design obligation (carriage derivable —
   §4.2's derivation note). The **formal-joint definition is deliberately deferred** to
   post-S0/pre-S3, corpus-informed by M4 (deciding it now from today's specs would make
   joint-ness vacuous — §4.2). The judgement — is the exchange *thematically* convincing — is
   a permanent review-gate (E007): no checker can hear identity; exercised at the S3/S6
   ear-gates, anchored as the named review-gate clause of the S7 law.
5. **Duetto's other blockers — already-scheduled (register half) + follow-up (content half),
   and the deferral is REQUIRED, not merely safe.** The crossing hard-fail and the seat-caused
   half of the L030 developability throws are exactly what S3/S5 replace; the surviving
   population is unknowable before S3 (ladder rungs 1 and 4 change the very transpositions the
   content class is defined at), so designing its fix now would be guessing. Follow-up shape:
   re-measure the five duetto seeds at S3's own ear-gate and classify every survivor by owner
   (plan-time ledger rejection / render-time L030 content throw / residual checker error);
   design the draw-time developability gate (the §15(3) subject-selection signal,
   `counterpoint_solver_legal_set.md` §18) **after S6** — S6's hard arrival obligation shrinks
   the solver's legal set, and a gate designed before it embeds a stale certification
   standard. The content class never trips the §4.2 ladder (its ledger is legal), so its
   plan-time trigger is a new developability plan-invariant, part of that session's design.
   Escalation: file the finding at S3 (blocked_by `[]`; the S3 dependency lives in its prose —
   stages are not finding ids). One S3-scoping fact from this triage's adversarial pass:
   **pedal reps can still cross mid-rep post-S3** (the pedal line bypasses the pair solve's
   crossing veto, the ledger checks boundary verticals only, and independently-drawn homes
   guarantee no window separation) — S3's own stage analysis must add the concurrent-window
   separation row for pedal spans, or route the pedal line through the crossing veto; §11's
   prediction 1 is scoped accordingly.
6. **The frame's mining run — already-scheduled (it IS S0), with three design-now sentences
   folded into §8/§9:** M1 extended to mine the frame's `opening` disposition (the one field
   marked "(mined)" that no instrument covered — raw material already exists in the mined
   `features.json` opening-register column); S0 emits **per-movement frame-parameter vectors**
   (the hull blend consumes vectors, not summary tables); and **S1 owns the hull draw** —
   without that owner, §6.6's "sufficient for S1-S2" license meant *no stage ever claimed the
   hull* and §10's compliance row was unsatisfiable as staged. Interim before S0: the
   AR(1)-about-centre model makes "open at home" the measured model's stationary null — a
   lawful interim, not invented debt; the apex's authored 0.8-percentile height is standing
   D018 debt whose named retirement is M1.
7. **Flatness / the other carriers — follow-up campaign; extension point declared here so no
   rework is baked in.** Later carriers join as **parallel frame/script objects reading the
   same `DramaturgicArc`** and the RegisterFrame's plan-recorded apex — no speculative
   CarrierFrame now (every mechanism but the gather measured dead in #0207; designing over
   unmeasured mechanisms is the project's named anti-pattern). The campaign's **first
   question is the multi-peak reconciliation** the corpus already shows: textural crest at or
   before 0.75 (climax_placement), late registral/melodic apex (BWV 846's own apex at ~0.83;
   the ear-approved #0207 gather in the pre-cadence), and the close's gather — the frame must
   not dogmatise a single peak; M1 measures, the campaign reconciles. Named unscheduled gap:
   **harmonic-rhythm acceleration** is neither the rhythm plan (that is per-bar per-actuator
   surface rhythm) nor in measurements §5's blockers, and `measure_tension` deliberately
   excludes it — it needs its own carrier design and instrument. Escalations (D014):
   density/rhythm = planner_authority §8 step 5 (blocked on measurements §5, "blocked on
   evidence, not on design"); dissonance accumulation + crest coordination = reopen finding
   0207 per its Resolution, on explicit operator decision; audibility of any coordinated
   crest = operator ear (E003) — `tension_dtw` is the instrument, never the gate (the 0207
   lesson: the ear overturned a dtw win Bob's note-level read had endorsed). Sensible start:
   after S2 (a real apex exists to coordinate with); fully unblocked after S8 + the
   measurements-§5 mining run.
8. **Three and four voices — assessed 2026-08-27 on operator request** (8-dimension audit +
   completeness critic, grounded in the tree). **Verdict: the architecture scales; the data
   does not; four shape decisions were at stake and are now folded in.** The design is itself
   the enabling move — the disease it removes (N blind deciders, O(N²) unplanned boundaries)
   grows *quadratically* with voice count, and the tree below the register layer is already
   N-voice-shaped (`voice_count ∈ {2,3,4}` validated, per-voice `VoiceCapability` dicts,
   all-pairs checker battery, per-part inner seats, `SpunCarry` per-voice tails — `SeamCarry` since
   `prelude_voices.md` §10 S1.5b R0). The
   event vocabulary is *fugue-native*: entries ARE how a fugue asserts register, every
   re-entry is pre-breathed by its rest, inner voices are the most stationary lines in the
   texture, and chord-statement pressure fades as voices multiply. What was at stake in S1's
   object shapes is now scoped: the DP's placement-vector state (§4.3), the ledger's open row
   set with two proof types and per-adjacent-pair order (§4.2), the script's
   `{voice: … | TACET}` keying with no forward-fill (§4.3), the home-draw independence marked
   as a 2-voice measurement behind one draw function (§4.1), and the exchange event as a
   permutation mapping (§4.2). **Population fact, measured this session** (one query,
   canonical.db, preferred movements): **353 three-actuator and 237 four-actuator movements,
   of which 134 + 101 are strictly one-voice-per-actuator at onsets** (128 + 86 adding a
   <20% `durationDoubt` screen) — far above `HULL_MIN_POPULATION = 16`, so the N-voice frame
   parameters are minable **without touching the voice-separation refusal** (it forbids
   *splitting* interleaved keyboard streams, not *selecting* already-separated ones).
   **Population split (2026-08-27 ensemble audit — this licenses KEYBOARD N-voice mining
   only):** of the strictly-mono movements, 109/134 and 50/101 are keyboard-scored
   (`tWork.scoring`: the sinfonias + WTC + organ works); the ensemble-scored remainder
   (22 + 40) scatters across ~20 scorings. Per-formation ensemble populations are §6.9's
   subject — the short version: obbligato (44 movements) is minable today, duo/trio/consort
   are external data debt. What
   stays permanently unmineable is the WTC-fugue keyboard idiom's inner voice itself, so the
   keyboard *transfer* of consort/trio-mined homes is an authored, ear-gated decision at
   migration. Honest migration inventory, none of it owed now: (i) the **normative layer
   moves first** and is outside this doc's authority — vocabulary.md §4's "strictly 2 voices"
   splits into definition vs current scope, L004/R014 gain per-pair crossing classes (blanket
   strictness would mass-flag idiomatic inner-voice crossing), D011's "its pair" wording;
   (ii) **re-mine** M1'-M5' over the measured population (joint *ordered* home distributions —
   independence inverts arithmetically once adjacent gaps compress to ~1-1.5σ — inner-voice
   AR(1) validity, per-pair seam types); (iii) the **one true rebuild is `solver_pair`**
   (2-voice by name and type; the sane route is the outer-pair DP + layered inner voices —
   the continuo precedent — whose musical quality, a real inner line vs a stacked fill, is
   the genuine open question and is *material* work outside register authority's scope;
   **autopsy warning, 2026-08-27:** this exact layered route was ruled (TV-2, 2026-06-23),
   built through T1b sub-step 3, and **ear-rejected and excised 2026-06-28** — the RETIRED
   record survives only in git history (`c45aacb3:docs/Tier3_Design/three_voice_texture.md`;
   its tombstone was later pruned), so a future N-voice campaign's FIRST act is reading that
   excision record and distinguishing its route from it, and the layering rejection belongs
   in `planner_authority_rejected.md` §4);
   (iv) two genuinely **new planning dimensions**: per-bar voice→hand assignment (a
   register-coupled decision the RegisterScript is exactly the input for — hooks exist:
   `body_can_hold`, `vertical_veto` (K1: deleted, no production caller), the OD-2 `schedule` binding; simultaneous hand-span
   exists nowhere in the tree and must) and voice **presence** (structural rests — the
   script's tacet value is the door). Escalation (D014): this item is the standing readiness
   record; a 3-4-voice campaign starts from it, normative changes first. The campaign
   sequence is operationalized in `nvoice_readiness.md` (operator-ratified 2026-08-28).
9. **Ensembles — duos/trios/quatuors of melody instruments, and keyboard + melody (obbligato)
   — assessed 2026-08-27 on operator request** (4-dimension audit + critic, tree-grounded).
   **Verdict: the design's shapes are body-agnostic and the tree is further along than the
   doc assumed — pair policy has been body-topology data end-to-end since #0103** (checker,
   `enforce_no_cross`, emit gate: distinct-body crossing/unison are idiomatic, auto-relaxed),
   **and all instrument physics flows through the one port the design reads**
   (`VoiceCapability`: compass, body-grouped `planning_band`, winds'
   `requires_rest`/`breath_unit`; 21 instrument YAMLs ship, violin's survived its genre's
   excision). The two load-bearing fixes are folded in this revision: `draw_homes`
   conditioned on the carrying band (§4.1 — the keyboard prior is infeasible unconditioned
   on shipping consorts) and the ledger order row keyed by pair class from
   `voice_bodies()` (§4.2). Per formation: **DUO of two different instruments — live today**
   via `--consort` (violin_cello, flute_cello, oboe_violone, recorder duos ship as data);
   its remaining blockers ARE the register seams S3 fixes, hence the distinct-body
   acceptance seed added to S3. Two SAME instruments (2 violins) conflate to one body
   (`body = name` — violin_duo.yaml is deliberately this, a solo violin on two staves); the
   fix is a per-voice `body:` override in the consort row — data, not design. *(K1 of the
   parts core: the formation states each part's body and `Instrument.body` is that id, never
   the instrument name — two violins are two bodies unless the formation, like violin_duo's
   `one_player_2`, seats both parts on one.)* **TRIO
   (2 upper + continuo):** the sanctioned continuo texture is NOT the trio-sonata skeleton
   (its companion is subordinate by design); the reusable half is the bass layer
   (`root_bass_pulses` = §4.3's bass-function line in degenerate all-root form); the equal
   upper pair = an imitative pair reclassed as order-row-free + the layered-bass variant of
   §6.8(iii)'s solver rebuild. **QUATUOR:** trio + one more pair class; register shapes
   don't move; the solver rebuild and data dominate. **OBBLIGATO (violin + RH + LH, the
   BWV 1014 model): the topology model fits it exactly** — violin-vs-RH crossing free
   (distinct bodies, the idiom), RH-vs-LH strict (shared body), voice:actuator static so
   §6.8(iv)'s hand items vanish — and it is the **cheapest 3-voice entry point**, riding
   S8's continuo frame work; it was **unconstructible at the scoring layer** when audited
   (builders all-keyboard OR all-monophonic; `_monophonic_instrument` asserted
   `len(actuators)==1`; consort YAML had no actuator field; single-profile humanise assert) —
   bounded scoring/loader work, outside this design's authority. **Status 2026-09-15: that
   scoring/loader work is BUILT** (`consort_hand_binding.md`: the consort row's `actuator:`, the
   hand-bound scoring builder, per-voice humanisation; `flute_harpsichord` ships). The register seat
   of the obbligato hands followed on 2026-09-16 (#0400): a statically bound hand PLANS in its own
   hand's band (right [53,84], left [41,65] on the harpsichord) instead of the keyboard's union
   [41,84], which is what the weave's episode seat and dwell read; its compass stays the keyboard's.
   The keyboard pair, whose hands are not bound to voices, keeps the union band. *(K1: one
   builder, `scoring_from_formation`, replaced the all-keyboard / all-monophonic / hand-bound
   builders; a `band: own` part plans in its hand's band, a `band: body` part in the union.)* **The build/mine
   inversion is the decision-shaping fact:** the formations buildable today (pure duos) are
   corpus-starved — telemann holds 6 clean duo movements against `HULL_MIN_POPULATION=16`,
   the legacy DBs are channel-lossy (type-0 collapse, `tTrack.name` NULL everywhere,
   Corelli's "Violin" tracks 46.9% chordal = merged parts), un-segmented (whole sonatas, no
   movement unit), and harmony-free (no tHarmony outside canonical) — while the one minable
   formation, **obbligato (44 preferred movements by `tWork.scoring`, 43 with tHarmony)**,
   is the one no builder can score. So ensemble frame homes are **authored + ear-gated at
   consort adoption, mined only for obbligato** (with a melody-actuator-only mono screen —
   §6.8's all-actuator screen wrongly drops chording keyboard actuators — and a small
   `selection.py` scoring selector, the one tooling hole). Wind consorts additionally need a
   **presence scheduler** — the plan-side owner that writes TACET into the script (the DP
   never invents rests; `apply_breaths` is only a catch-breath shaver) — named here so the
   tacet door of §4.3 has an owner before any wind consort campaign. Escalations (D014):
   distinct-body acceptance = S3's added seed; `body:` override (still open) + mixed scoring
   builder + per-voice humanise (both built 2026-09-15, `consort_hand_binding.md`) = scoring-layer
   roadmap items outside this doc; ensemble corpus =
   external data debt (new part-per-track imports; cross-composer pooling to reach n=16
   collides with the slice-is-the-category discipline and needs an operator ruling);
   normative L004/R014 wording = §6.8(i), unchanged.

---


### 6.x · The ENTRY's register is one decision for the pair, and nothing next to it reads it (#0414, 2026-09-23)

Homed here by #0414's closing Resolution. Measured with one instrument for Bach and ours (canonical.db, exact
entries; `tools/research/mine_entry_register.py` writes the entry floors to `data/mined/{inventions,duetti}/entry_register.yaml`):
at an entry the LOWER voice leads, Bach's partner holds its home register and his bass DROPS for its entry --
median vertical 20 semitones, 1 entry in 33 with the voices ever within a major third, the bass's floor 38
(inventions) / 41 (Duetti). Ours seats the partner by an interval from the lead's OPENING pitch
(`entry_planner_lines.py` with `CS_ANCHOR_CANDIDATES`), calls a third clean (`entry_planner_crossing.py`), and
ranked the left hand's F2 tessitura as a wall (`entry_planner_octaves.py`) -- median vertical 9, 10 of 18 entries
within a third. Bob, blind, names it (*"the two hands tangle into a single band"*).

**OD-C, as read by the delegated drain 2026-09-23:** the harpsichord's `tessitura_low: 41` is a SOFT planning hint
(L003; `playability.md` §5) and the range fault is bound to the full compass, so a lead that VISITS below F2 at an
entry, down to the floor Bach writes there, is within the ruling.

**Two cures were built at the entry and reverted on the joints next to it:**
1. the partner measured from the lead's line and a third counted a collision -- moved the UPPER voice up where Bach
   moves the bass down; do not retry;
2. the pair decision in Bach's yield order (`2fc70b642`, reverted `f71e8df78`) -- matched Bach AT the entries
   (vertical 9 -> 20, thirds 10 -> 2, 0 errors over eight pieces) and put new octave leaps wherever the moved voice
   meets material seated without reading it: an episode opening, a cadence, the next entry.

**Re-entry condition.** The pair decision is right and is blocked by the neighbours: re-run `2fc70b642` only once
episode material, cadences and neighbouring entries READ the entry's planned register (as the carrier already reads
#0518's frame). That one piece-level authority also owns the certified EXCHANGE's seat (`render_certified_exchange`
seats at `spec.opening_octave` blind to the note before it; the arpeggio -> exchange joint is disjoint 21%), the
exposition's bar 2 (`exordium_span_octave.py:40-41` keeps the countersubject at the subject's octave while the answer
drops one), and invention G/1000 bars 16-20 (the arc raises the bass to C4 at the climax).

## 7 · Rejected alternatives (each with its named harm)

> Registered in `planner_authority_rejected.md` §8 (2026-08-27, with the pre-mortem's refused
> mappings) — that file is the standing no-re-proposal registry; this section carries the
> full rationale.

1. **A smarter repair layer** (make the shifts partner-aware, add lookahead). Harm: it is the
   same architecture with better patches — O(N²) boundaries remain, prediction stays
   impossible, and D008 stays violated. Three days just measured this road's slope.
2. **A whole-surface constraint solver** (CP/SAT over all notes). Harm: destroys the
   gesture/mined-material architecture (the music becomes whatever satisfies constraints —
   "statistics not gestures" is a standing refusal), unpredictable at the exact point the
   method needs prediction, and unpayable in M008-sized modules.
3. **A generative AR(1) walk for register.** Harm: encodes the signature instead of the
   mechanism; Bob's Q6 names the damage (drift = the form lands nowhere, unrecoverable by
   polish). The corpus numbers *validate* the script; they must not generate it.
4. **Corridor clamps without events** (band-limit every span, keep local decisions). Harm:
   #0244 measured it twice — bands were "clean" and the ear refused both ("no foundation";
   "height was never the defect, ORDER was"). A clamp without motivated moves is drift with
   walls — and it is the way-of-working's named knob-reflex.
5. **Realized-feedback seating** (renderer reads the predecessor's notes and adapts its seat).
   Harm: re-imports render-time decision-making (R2/A005 breach), and it is `_thread_bar_octave`
   again — the deleted repair whose tombstone names the pattern. The plan must own the octave
   (L025); the renderer proves, never chooses. **The one live breach of this is CLOSED (#0518,
   2026-09-21):** the episode carrier's arrival/departure pitches were read out of `all_notes`
   and now come from `driver_spans.planned_stamp_pitches` — the entries as `entries_sounding`
   states them, each cadence as `render_cadence` stamps it from its own spec. The seating the
   ear approved on 2026-09-02 is reproduced note for note (six pieces byte-identical); only the
   provenance moved.
6. **Letting the cadence adopt the body's register.** Harm: Bob Q4 — the close's floor is the
   idiom; a body-register cadence produces the unfloored ending, "and no listener forgives it."
   The gather walks TO the cadence; the cadence does not come up to meet the body.
7. **Generalising `reseat_cadence_seams`** into a smarter cadence fixer — already condemned in
   `planner_authority_rejected.md` §2 (it can only silence D013 by making the music worse).
   This design deletes it instead.
9. **A flat NEAR rung for the pair** -- seating the two hands at the closest octave pair the
   compasses allow, which blind Bob's own remedy pointed at (*"bar 33 closes the median gap from
   26 to 14, at which point it immediately sounds like two parts"*). BUILT AND MEASURED,
   2026-09-21 (#0520). Harm: an octave lattice moves the gap by twelve and the error being chased
   is three, so it does not reach the target; it reintroduces verbatim bars; and it spawned an
   L030 refusal -- `invention C/1001`, *"the joint pair solve was infeasible even at a full-octave
   follower knot window"* -- because closing the hands crowds the two voices until the episode's
   counterpoint cannot be solved. The coupled space answering.
10. **Placing each hand from its own marginal at all** -- which is what the DP does today. The
   frame mines `gap_q`, the per-bar joint distribution of the two hands, and reads only `home`,
   `apex`, `opening`, `gather`. Two marginals cannot reproduce a joint distribution: measured,
   master's fault-ranked grid lands on Bach's `gap_q` inside half a semitone at p10 and p50 and
   1.8 NARROW at p90, while obeying the marginals moves p10/p50 about 2 semitones wider and p90
   about 1 semitone CLOSER (#0521). So the target is real and falsifiable but does NOT rank the
   two, which is why #0521 is `assignee: operator` for the direction ruling rather than ready
   session work. Not a rejected alternative so much as a rejected DEFAULT -- it is what is in the
   tree, and #0521 is the finding that would replace it. (Corrected 2026-12-07: #0521 closed `wontfix`
   the same day -- operator ruling 2026-09-21 abandoned the direction and dropped the plan-governed entry
   seat from the imitative path, `workflow/findings/archive/0521-*.md`.)

8. **A DP edge term pricing the change in the two voices' SEPARATION** — the literal reading of
   blind Bob's *"Nothing keeps the gap between the hands steady ... I hear no plan in the
   register"* (#0466) as a cost. BUILT AND MEASURED, 2026-09-21, then removed. Harm: the seats
   quantise to root octaves, so an inter-hand gap can only be 12 or 24 semitones, while the
   frame's mined homes are 15.5 apart — in a key whose roots fall either side of them the two
   hands round in opposite directions and the natural gap is 12. Holding it at 24 costs the
   upper voice a whole octave: on invention C/1000 the G area went from `(67, 55)` to
   `(79, 55)`, its bar-16 subject then sounded to 86 against an apex ceiling of 85, and the
   plan became unprovable. **The gap is an outcome of where each hand lives, not an input.** The
   negative result is written into `register_script_solve`'s docstring where the term would
   otherwise be re-proposed. **Its consolation — "the steadiness the ear asks for is the SEAT
   obeying the plan (S4)" — is itself refuted (#0521, same day):** master's fault-ranked grid
   reproduces Bach's `gap_q` p10/p50/p90 to within a semitone and obeying the plan moves every
   quantile 2-3 semitones wider, while Bach's own gap swings ~14 semitones inside one piece.
   There is no steadiness for S4 to deliver, so S4 must be justified on something other than the
   spacing (item 10).

---

## 8 · The measurements this design needs (S0)

Existing and sufficient to start: the register-seat curve (centres, sds, ρ, octave-jump rates
— measurements §1); hand-change continuity (#0333, 2,560 barlines); prelude seam quantiles
(#0331, 96 movements); climax placement laws (`climax_placement.py`); close length/shape
(measurements §2). Missing, each a bounded instrument over the strict-2-voice slice
(`data\mined` first, `canonical.db` as fallback — standing preference):

- **M1 apex + opening + shape**: per movement, per voice: the SHAPE-CLASS tag (§4.1 re-scope:
  first-attain fraction, attain-bar count, last-attain fraction → early-assert-corridor /
  mid-crest / late-singleton / flat — the 2026-08-27 n=247 measurement is the pilot, already
  refuting "once, late" as the sole shape), apex height above the voice's own centre
  **conditioned on log(bar count)** (extreme values grow with length), mined **twice** —
  whole movement AND body-only excluding the §2-mined close window (the delta IS the
  gather-crest measurement; cadence flourishes otherwise pile position fractions near 1.0);
  singleton-ness = the bar-diameter of the within-1-st-of-max set. AND the `opening`
  disposition — a **FRESH canonical.db mine** (per-voice opening seat over a bar-count
  window, same population and voice convention as the centre measurement): the earlier claim
  that `features.json` carries an opening-register column is **FALSE** (verified — its only
  register-adjacent columns are a modal-pitch pedal detector and range widths); a session
  taking the doc at its word would have mined a proxy. Plus the sectional-home column:
  per-movement half-split home delta (measured pilot: |Δ| ≥ 3 st in ~27-33% of voices — real
  section-level tessitura migration a single per-piece home cannot express; if bimodal, the
  frame gains an optional `home_shift` at a formal joint, drawn with the shape class). Plus
  the per-bar inter-voice gap quantiles (spacing has no owner otherwise).
- **M2 entry displacement**: at thematic entries (imitative slice), |first note − same voice's
  previous sounding note|, split by breath-present/absent; the licensed curtain-up sizes.
- **M3 bass-function line**: per half-bar/bar window, the lowest sounding voice's chord member
  (root/third/fifth) by context (sequence-interior vs arrival) — the §4.3 field's priors, and
  the direct test of Bob's functional rule against Bach.
- **M4 seam-by-type**: boundary register moves split by boundary type — **all five events:
  continuation / entry / sequence-walk / exchange / into-cadence** (the first draft omitted
  sequence-walk, one of the vocabulary's own five; its walk-opening displacement column also
  replaces `DEVELOP_HOME_LIFT`'s authored ±12 with a mined distribution — the intra-hand
  case has only the operator's 2026-07-15 ear behind it, the at-swap numbers are its
  falsification check). Today's numbers pool the types; the event model predicts they
  separate. **Circularity guard (pre-mortem):** the corpus carries no boundary-type labels,
  so the classifier must use only **register-FREE observables** (IOI/rest gaps,
  thematic-match onsets, material cross-similarity, cadence from tHarmony) — an
  exchange detected by altitude swap would confirm the taxonomy by definition (the A3
  root-motion-table failure). It carries an explicit **UNCLASSIFIED bin** whose rate and
  dumped examples are first-class output: a residue above a few percent **blocks the S1
  event-enum freeze** and reopens the vocabulary (Bob consulted on the residue's identity —
  the `echo` candidate of §12 enters here or not at all); a shuffle null over type labels is
  the significance control. The labeler is hand-audited on a ~50-boundary gold sample before
  its tables are trusted. Two cheap extra columns: transition statistics of *consecutive*
  boundary deltas within a voice, and the two voices' simultaneous-delta correlation at
  shared barlines (the Knuth-Plass lesson: pairwise-optimal breaks still make bad texture —
  if either shows structure, the DP state widens to carry the incoming edge class, which the
  vector-state contract already admits). Plus the declination column: per inter-event
  stretch, the signed per-bar slope and the reset size at the following event — "stationary
  between events" is asserted, not measured, and falling-fifths interiors DO descend.
- **M5 gather**: over the last 2-6 bars, per-voice register slope into the final cadence; the
  lead-in walk's shape and length.

Each is a falsifiable table with population and confidence, filed in
`planner_authority_measurements.md` — and per the standing rule (§7 of the rejected doc),
measured ONCE, before building, not re-litigated after. **S0 governance (pre-mortem): the
measured-once freeze begins at FILING, never at first output.** Each instrument is
pre-registered (population, unit, cell, test matched to cell — the Wilcoxon lesson) and S0's
filing gate is an **adversarial pass over the instruments AND the tables** (the 2026-08-05
three-adversary pattern): this project's base rate for first-pass measurements is 3-of-6
refuted, and this time the outputs are generative priors stamped into every piece, not
descriptive claims. **Vectors are emitted PER SLICE** (the hull machinery is deliberately
per-slice; pooling genres averages register identity away — sameness ACROSS genres, which no
single-genre ear-gate can see), with the between/within-slice variance decomposition on
record; the under-floor invention slice (15 two-voice movements < `HULL_MIN_POPULATION` 16)
needs a **named operator decision** before S1 — augment with the §6.8 keyboard-mono
population, or an explicit floor exception. M3 additionally reports its withheld/tied-label
rate split by context (the interpreter's root-template ties are systematically ejected
exactly where the bass-function question lives — sequence interiors), classifying the bass
member against upper-voice evidence so the bass does not testify for itself. **Besides the tables, the S0 run
emits the per-movement frame-parameter VECTORS** (home centres, apex height and position
fraction, opening disposition, gather target), corpus-stamped and quote-free-samplable — the
hull blend consumes per-movement vectors, not summary tables (`src\axis_draw\axis_hull.py`),
and the frame cannot claim R4e from the measurements doc alone. The exact artefact shape is
S0 build detail (`quality_draw`'s per-movement profiles are a live second precedent).

---

## 8.9 · The co-run turn (A3b, 2026-10-02)

A co-run turn's walk voice is the CO-RUNNER, whose octave is this plan's (L025). Its per-bar nodes keep the
default seat set but claim WINDOWS of its head's reach (A3b.3: the co-run states its member's shape in the head's
rhythm, solved inside that reach); the turn's seat path is chosen whole (`planner.register_corun`: a directed home,
one diatonic step a bar the event's way; turn prices -- the net sign wrong above all, a second reversal, a repeated
seat) and pinned on the nodes (`planner.register_corun_turns`), so the DP threads it and the ladder never trims it.
The solved surface -- its entry and barlines -- is judged by fill 2's turn veto (A3b.3 retired the seam veto here: a
solved line has no barline notes to judge in advance). A bar with no admissible seat: refused by name.

## 9 · Staging — additive, each stage gated

Per the standing constraints: additive (nothing deleted before its replacement carries its
class), one unit per session, predict → one confirming compose → checker → Bob → operator ear.
M008/M009 govern the new modules (technique-named, ≤ 80 SLOC).

- **S0 — mine** (M1-M5). No engine change.
- **S1 — frame + script + ledger, dark.** Built, drawn, stamped, written to the .trace as a
  per-piece register table; `validate_register_plan` live in report-only mode (including the
  `apex_supremacy` row); **read by no renderer**. Byte-inert by construction. S1 also carries
  two paper-design obligations (E001): the event classifier (§4.2's derivation note), and
  **the hull draw itself, implemented here from S0's vector artefact** — S1 is the hull's
  named owner; without it no later stage upgrades the draw and §10's R4e row is never
  satisfied. Gate: the trace table is *predictable on paper* from the plan — the method's
  precondition restored.
- **S2 — the prelude path reads the script** (it nearly does already). The trajectory module's
  four special cases re-derived as frame + events; `bass_targets` produced at last; shadow and
  opening back-offs retired. Ear-gate: prelude seeds, operator ear (texture should be
  familiar; its four patched behaviours are *predictions* of the script, verified per case).
- **S3 — the episode path.** Episode register planned per-span from the script (not one band
  at `gap_start`); seats read it; ledger proves every rep and boundary seam; delete
  `reseat_rep_seams`. **Its first obligation is DONE, and it changed what the rest of S3 is
  (#0515, 2026-09-21).** The episode span's window is now the width of the band its renderers
  seat into, carried to a chord-root seat — 65% of an episode's notes outside the planned window
  became 35%, and both span kinds state their seat in one space. Building it from the MATERIAL
  was tried first and refuted: the skeleton across its reps gives 5 semitones against a
  9-semitone realised span and 63% outside, because the figuration reaches past the skeleton it
  decorates. **The unit for an episode is the band; for an entry, the line.**
  **And CARRYING that band to a root seat is what the window costs (#0515, 2026-09-22).** Measured
  over five inventions, 74 episode-voices: the band left where it is, 20% of episode notes
  outside it; the SAME width carried to a tonic-root seat, **40%**. The candidates are one per
  tonic octave, 12 apart, and the window is 12 wide, so the seat is quantised at the scale of the
  claim. No home recovers more than half of it -- `frame.home` 40%, a band-centred home 30%, a
  glide-centred home 31%, the BEST candidate **23%**, which is the ceiling on any home and still
  worse than not carrying the band at all.
  **FIXED the same day, and it cost neither of the two things the carry was bought for.** The
  defect was the RE-CENTRING, not the carrying: `band_seats` now octave-shifts the band onto each
  root rather than re-centring it there, so at the anchor octave the window IS the band. The seat
  is still a chord root (the seam still measures a register move, not a change of anchor
  convention) and the window still keeps the band's width -- the only two things
  `episode_band_seats_test.py` ever contracted. It is `entry_line_seats.line_seats`' own
  construction: the window is ASYMMETRIC about its seat because the material is. Episode notes
  outside the plan's window **40% -> 29%**, all five `.note` files byte-identical (the imitative
  plan is dark), and the ladder gains rows -- C/1000 4 -> 5, the set's boundary reach rows 11 -> 14
  -- because the old symmetric window HID real register moves: invention C/1000's bars 4-6 episode
  has band `v0=(62,74)` and was claiming `(54,66)`, eight semitones low, while the renderers seated
  into the band. The residual 9 points are the DP choosing a different octave from
  `_compute_register`; converting the home through the band's centre offset (`line_home_seat`) was
  built, measured a NO-OP (29% and the same 14 rows, because the offset is under 6 semitones and
  the candidates are 12 apart) and reverted. Closing them means pinning the episode to the band's
  octave, which hands the DP's octave choice to the arc interpolation this authority exists to
  replace -- an operator question, not a defect.
  **The 2026-09-21 ruling's cure is refuted for the WINDOW and open for the SEAM.** Stating the
  live glide in the plan was measured, not built: the plan states a glide hull for 74 of 74
  episode-voices, and its centre is the truest of the three (median 1.5 semitones from the
  material, against the band's 2.2 and the DP's 4.2) -- but its median WIDTH is 4 against a median
  realised span of 14, because 28 of 74 glides are 2 semitones wide or less (the two seams agree,
  and an episode whose endpoints agree still roams). Opened by a reach it is indistinguishable
  from the arc band at matched width (18 -> 7%/5%, 20 -> 4%/5%, 24 -> 2%/2%), and as an anchor it
  beats a band-centred home -- a field `_episode_span` already holds -- by ONE point. What the
  ruling's second purpose names, the octave jump at a statement/link seam, is a LEDGER measurement
  and is untouched by any of this; the glide may still own it.
  **The per-rep glide is not statable at plan time and the hull is**: `episode_renderer` advances
  `cumulative_offset += rep_out.advance`, so a rep's position depends on which path realised every
  rep before it (#0499), while the hull survives because the interpolation and the compass hold
  are both monotone.
  **#0518 is DONE (2026-09-21), and it was not what the staging assumed**: the certified
  arpeggio does not follow the band at all — it seated itself between the voice's REALISED arrival
  and departure pitches, which is §7's rejected alternative 5 ("realized-feedback seating"), live
  since 2026-09-02 on its own ear evidence, five days after that rejection was registered. So S3
  was never "place the band better" — a better-placed band moves only the fallback. It was to
  **state the same interpolation in the plan**: the shape the ear approved, with the octave
  authored instead of read back (L025). **Not from the DP chain, which this section used to name
  as the source and which cannot be it** — the register script covers only `register_slice`
  genres, and the duetto (which renders the same carrier) declares none, while the chain holds no
  cadence span at all against 39% of episodes running into one. The source is each adjacent
  span's OWN authority: `entries_sounding` for the entries (exposition and development alike,
  R016-truncated, so a stretto follower states the note it really ends on) and `render_cadence`
  for the cadence, template close and retrieved final alike — the close stating its own opening
  register, which is the half the first build could not state and blind Bob caught missing.
  Both are pure functions of the plan, so an episode's window is statable before a note exists.
  The band's borrowed width is #0515's, not this. S3's stage analysis must also close the
  **pedal-rep mid-rep crossing**
  hole (§6.5): the pedal line is taken *instead of* the pair solve and so bypasses its
  crossing veto, and boundary-vertical ledger rows do not see a mid-rep cross under
  overlapping windows — add the concurrent-window separation row for pedal spans, or route
  the pedal line through the crossing veto. The formal-joint definition (§4.2) must have
  landed (post-M4) before this stage. **Acceptance case: the duetto seed-1 repro** — composes
  clean or rejects at plan time with a named infeasibility; the crash class is gone either
  way. Ear-gate: invention + duetto seeds (and the follow-up re-measure of §6.5 rides it),
  **plus one distinct-body consort render of the same seeds** (e.g. `--consort violin_cello`)
  — without it the S0-S8 plan contains **zero** distinct-body acceptance case: the duetto
  genre is `consort: harpsichord`, one body, two hands (§6.9).
- **S4 — entries as events.** Exposition + development entries placed from the script with
  ledger proofs; delete the entry reseat and the render-ahead grid search. **Its plan side
  landed 2026-09-21 (#0514): the entry span now covers the PAIR and states the material's real
  extent, so there is a plan worth obeying.** The pre-code analysis this stage owes — what
  `_search_anchor_grid` buys BESIDES register — is done and recorded in #0466: the stretto
  DELAY selection and the E010 residual-fault report are kept (the delay dimension is the only
  in-context clang gate on a subject-vs-itself overlap); the `lead_drop` x `cs_anchor` octave
  dimensions, and the `crossing` / `muddy` / `inverted` tiebreakers that priced register
  overlap, are what the plan replaces. Blocked on S3 (#0515). **#0516's apex arithmetic no
  longer blocks it** — settled and closed `wontfix` 2026-09-21: the drawn apex is bounded by the
  compass, the arc's 78 / tessitura 84 / frame 85 are three jobs, and the residual six
  1-semitone breaches are a marginal edge on a mined number whose ceiling-or-target ruling is
  S7's. (This changes CS
  anchor selection too — flagged: it needs its own analysis of what, besides register, the
  grid was buying; that analysis is part of this stage, before code. Pre-mortem widening,
  2026-08-27: the grid ALSO owns **stretto delay selection** — `_stretto_delay_candidates` +
  realized fault count is the only in-context clang gate on a subject-vs-itself overlap,
  which nothing in frame/script/ledger sees — and the **GRAIL device-coupling exemption**
  (stretto/mirror entries place the PAIR jointly, relative octave fixed by certification);
  so the §4.2 entry event gains a **device-coupled variant**, and the S4 analysis covers
  anchor + delay + coupling before any deletion. The exordium migrates here too, per §9.1.6.)
- **S5 — the close.** Wire the handover + gather; retrieved-final admission filter; delete
  `reseat_cadence_seams`. Ear-gate: finals across genres.
- **S6 — obligations.** Bass-function line + arrival pins + solver term; delete
  `complete_understated_slots`; unify the D013 dialect. Ear-gate: invention episodes (this is
  the texture change of the retired `episode_root_statement.md`, now on its musical footing).
- **S7 — law + promotion.** The plan-invariant checker becomes gating (a register plan that
  cannot prove its seams throws at plan time); postconditions throw; a short law is filed
  (D-series): *"Register is planned as one fabric: every span placement carries a plan-time
  seam proof; no mechanism may move realized pitches by octaves"* — the register instance of
  D008/D010, falsifiable via the ledger checker + a lawcheck for the shift-shaped idiom.
- **S8 — the periodic path** joins the frame (it currently has no register plan at all).
  Deliberately last: least at stake, most novel measurement.

### 9.1 · Campaign governance (2026-08-27 pre-mortem — the graveyard rules)

The staging above is where this repo's designs go to die, and the deaths have a measured
shape: **producer-without-consumer** (DramaturgicArc apex fields inert 2.5 months;
`bass_targets` never produced; `close_context` narrated-as-wired by an assert message while
called only by tests; `plan_root_pins` dead the day it landed), **landed-but-bypassed**
(root_pin Stage 2 shipped the *effect* as a sort-key convention while the designed object
stayed dead — REPAIRED 2026-09-21 by #0381, which made the four families read a
planner-stamped `RootPinRule`; `plan_root_pins` itself stayed a corpse until the parts core's K6
deleted it, 2026-09-29), **capstone
abandonment** (root_pin Stage 5 — S7 has the identical shape), and
**worktree drift past mergeability** (the duetto engine, 46 commits, three days). The rules
below exist to break those shapes; they are part of the design, not advice.

1. **Committed prefix and stop-loss.** S0-S3 is the approved unit (duetto crash class dead,
   episode reseat deleted, prelude path scripted, first audible wins); S4-S8 are individually
   re-approved. A halt after S1 **mandates reverting S1** — dark objects plus two narrated
   register authorities is net negative. Deletions are ordered so the highest-value ones land
   inside the surviving prefix. (The operator's direction-ruling cadence makes a mid-campaign
   ruling near-certain; this converts it from corpse-maker into a planned exit.)
2. **Resequencing: S5 runs directly after S2.** Its build is "wire the engine that already
   exists", reads realized tails + the frame, and is order-independent of S3/S4 — and §11.1
   was FALSE as first written ("under S3 alone"): the duetto's bar-44 leap is a **cadence
   seam** (`reseat_cadence_seams` skips retrieved finals; nothing in S3 touches it). With S5
   early, the duetto acceptance case is honest and the first audible win moves two evenings
   earlier. S2's ear-gate gains **finals** (same listening session) — the S2→S5 window
   otherwise runs the whole-octave cadence reseat out-of-distribution against script-seated
   bodies, on the most unforgiving bars in the piece.
3. **Dark code expires.** S1's artifacts are reverted (or the campaign formally re-approved)
   if S2 has not landed within a named horizon; and `validate_register_plan` rows promote to
   throwing **per stage as their coverage goes live**, so S7 is a formality, not an
   abandonable capstone.
4. **Wiring gates.** Every stage names its design objects (frame, script accessor, ledger,
   arrival pins, close handover) and its gate includes a **production-caller check** — a test
   failing on zero non-test callers. (The greps that exposed `close_context` and
   `plan_root_pins` took seconds and would have caught both corpses on day one.)
5. **Repair moratorium + expected-fault register.** While the campaign is in flight, a
   register/seam fault on an unmigrated path is **filed, tagged to its owning stage, and
   waits** — never patched into a module on the §5 deletion table (the alternative was
   measured on 2026-08-26: four patches landed in deletion-scheduled modules in one day,
   which §10 then had to retro-enshrine). Each stage carries an **expected-fault-class
   table** (stage × path × authority × still-expected classes — bar-44 class until S5, entry
   seams until S4, periodic register until S8), and the operator gives one **E010 ruling** on
   auditioning through a stage's named expected classes. The findings queue is empty today;
   without this table, the first mid-migration fault routes the next idle session straight
   into patching a scheduled corpse.
6. **Mixed-authority seams are ADVISORY.** At every stage, script↔legacy seams are
   report-only in the ledger (the far side has no script entry, and legacy repairs still move
   notes after plan time); the legacy side is imported as a realized-tail boundary constant
   via the §4.4 seam-state unification. **Regime fence:** a surviving legacy repair may not
   move notes adjacent to a script-governed span (one-line guard per repair, deleted with
   it); `_search_anchor_grid`'s objective is frozen to entry-local faults for the interim.
   The trace's register table tags each seam row with its governing regime. The **exordium is
   assigned to S4** (it was unassigned — "S2-S4 as each consumer moves" named no owner).
7. **Deletions trail the ear by one stage.** A stage's §5 deletions land as a separate
   trailing commit at the NEXT stage's opening, only after this stage's operator-ear verdict
   is in; in the interim the mechanism is dead-wired behind an assert-unreached tombstone
   (silent resurrection impossible, revert trivial). Bob-approved is not ear-approved — this
   tree has landed checker-clean, Bob-vetted work the operator's ear then rejected wholesale.
8. **Worktree rules** (echoed in git_sop): a stage branch lives ≤ its build+gate session
   pair; S(k+1)'s worktree is cut only after S(k)'s ff lands; a stage outgrowing two sessions
   is split S1-style (land dark, flip the reader in a short follow-up). A stage that fails
   its gate is discarded the same session — worktree pruned, the stage design updated in-repo
   with what the gate said (the tombstone), never parked.
9. **The baseline is archived before it is destroyed.** Before each stage lands, the standard
   seed battery's renders (flac + mid, the audition condition) are captured to
   `d:\downloads\serenda\baseline-S<k>\` — E008 forbids golden-file *acceptance*, not
   reference *listening*; without an archived baseline every ear-gate compares against
   memory. The **owed ears are paid at S0** (one audition batch: the weave + the #0331/#0333
   recontours — currently Bob-approved only, §10 corrected accordingly), so the S2 baseline
   is an *eared* baseline.
10. **Ear-budget honesty.** Full operator evenings at S3, S5, S6 (texture changes); S2/S4/S8
   ride normal audition nights as spot-checks (their gates certify *nothing audibly changed*,
   the weakest ear judgment) — proposed, operator ruling to confirm. Batch-distinctness
   riders at S2/S3: the operator ranks a SET of 3-5 seeds for distinctness (the gesture that
   caught #0330) — frame-level sameness is invisible in single-piece A/B.
11. **The S6 branch point is named now.** The bass-function line is the design's load-bearing
   musical change, validated LAST. An early **ear probe** rides S0/S2: one passage
   hand-revoiced per §4.3, auditioned informally. If S6's gate ultimately refuses the
   revoiced texture, the fallback is: keep S1-S5's seam/placement machinery (correct and
   ear-neutral), drop the anchor-freedom half, and accept that the corpus's 2.46 st/bar is
   not reachable — stated here so the failure is a bounded amputation, not a campaign
   collapse.

Rollback story per stage stands as before (a failed stage reverts to the previous reader
wiring), now with rule 7's trailing-deletion mechanics making it true post-commit as well.

---

## 10 · Standing rulings this design answers to

- **Perfection ceiling (2026-08-26)** — untouched; no tier moves; this is architecture, not a
  zero-chase. The expected effect is fewer moles being *born*, not a new hunt.
- **Additive, never replacing** — every stage builds beside the old wiring and deletes only
  what its proofs cover; the working behaviours (#0331/#0333's results — **Bob-approved,
  operator audition PENDING, paid at S0 per §9.1.9** (the first draft said "ear-approved";
  the session record says ears owed, and this tree has seen the operator's ear reject
  Bob-vetted work wholesale — whatever the S0 listen says becomes the S2 prediction, not the
  reverse) — the weave (same ear status), #0244's bass foundation, the 2026-07-15 sequence-
  walk opening height ("descend opens high"), **and #0207's ear-approved pre-cadence
  chromatic gather** — the one carrier drive the ear HAS blessed, whose bars S2/S5 rewire)
  are named predictions the script must reproduce, not casualties.
- **E008** — no byte-identity acceptance anywhere above; stages verify by prediction + fresh
  ear.
- **A005 / R2 / L025** — draws in the planner only; renderers deterministic; the octave is
  explicit and plan-owned everywhere (this design finishes L025's revolution).
- **D018 / R4 / R5** — every frame parameter is a drawn distribution value inside the hull;
  the module register constants this deletes were standing D018 debt.
- **M009/M010** — new modules are technique-named (`register_frame`, `register_script`,
  `seam_ledger`, `close_handover`); nothing genre-named; no genre hard-coded.
- **`planner_authority_rejected.md`** — nothing here re-proposes a rejected route: no learned
  structure (the frame is authored shape + drawn parameters), no predictive model, no
  generalised cadence reseat (deleted instead), no per-bar modulus anywhere.

---

## 11 · Falsifiable predictions (what "done" makes true)

1. The duetto repro (`--genre duetto --seed 1 --subject prize_C_314_168`) either composes with
   zero `physical_leap`/`voice_crossing` errors or is refused at plan time with a message
   naming the infeasible seam — no crash, no 27 st leap — **under S2+S5+S3** (corrected
   2026-08-27: the bar-44 sibling is a CADENCE seam — `reseat_cadence_seams` skips retrieved
   finals and S3 never touches it; with §9.1.2's resequencing, S5 lands before S3 and the
   prediction is honest; S3 as scoped includes the pedal-rep concurrent-window row —
   boundary rows alone do not cover a mid-rep pedal cross).
2. `physical_leap` and `voice_crossing` at span/entry/cadence boundaries become structurally
   impossible (ledger + postconditions), and their reseat mechanisms are gone from the tree —
   measurable as: the checker can only ever report them from *within-span* material, i.e. the
   draw-gated class of §6.2.
   (Corrected 2026-12-07: the `physical_leap` fault kind named in predictions 1-2 and §6.2 was excised
   2026-08-31 with the per-instrument leap ceiling, `c87fa7b3f`; `voice_crossing` remains.)
3. A session can predict every seam of a seed from the .trace register table before composing
   — the way-of-working's predict-first loop works again on register questions.
4. The per-bar register-move distribution of composed pieces approaches the corpus quantiles
   (median toward 2-3 st, octave events toward the 2-4% rates) via the bass-function
   vocabulary — a distribution test (planner_authority §7), not a mean test — **jointly with
   a home-spread bound**: per-voice |seat − home| sd stays within the corpus's ~3.4-3.9 band
   (seam smoothness may never be bought with the wandering register #0244's ear refused).
5. Bob's blind reads stop naming register tears at seams (the #0333-class complaints), and
   name placed climaxes instead — the frame's apex is audible because every carrier under it
   reads the same script.
6. The whack-a-mole rate itself: the next register fault, if any, is diagnosable to ONE owner
   (frame, ledger, script, or one renderer's postcondition) in one session — the O(N²)
   boundary population is gone.
7. **Ladder firings are tail events** (added 2026-08-27): with frames drawn from corpus hulls
   and materials draw-gated, rung 2 (relax the seam as an entry; no rest written) fires on < ~5% of composes and rung 5
   (refusal) on < ~2% of draws, reviewed as one number at each stage gate — a rising rate is
   a frame/material coupling bug, and the distribution test alone cannot see it
   (survivorship).

---

## 12 · Pre-mortem (E006) — the WCGW register

Added 2026-08-27 after an eight-lens adversarial panel (project-graveyard, measurement
red-team, variety guardian, control engineer, keyboard practitioner, migration engineer,
Chesterton's-fence audit, cross-discipline transfer) — the full-pre-mortem E006 owes a design
of this blast radius. The panel's fix-now findings are folded inline above (§4.1 shape
classes and home spaces, §4.2 ladder/reach/exit-proof semantics, §4.3 cost algebra, §8
instrument governance, §9.1 campaign governance, §10/§11 corrections). What remains here:
the standing risk register, opportunities, and two pre-S0 operator actions.

**Pre-S0 operator actions — BOTH DONE (operator-ordered, 2026-08-27, this commit).** (1)
This document is committed at `docs\Tier3_Design\register_authority.md` with Status:
PROPOSED — approval now binds a commit hash, not the unversioned d:\downloads copy that
mutated four times in one day. (2) §7's rejected alternatives and the pre-mortem's refused
mappings are registered in `planner_authority_rejected.md` §8, and the TV-2/T1b layering
ear-rejection (§6.8's autopsy warning) is recorded in its §4, in the same commit.

**Risk register** (each: risk → cheapest mitigation → where it lands):

| # | WCGW | mitigation | lands |
|---|---|---|---|
| 1 | **Drift-within-window is invisible**: postconditions prove membership, never centring — a ranker sitting at every window's bottom edge silently compresses the frame's drawn variety; the axes.md tension curve died exactly this way ("planned in the trace, never measured back") | the S1 trace table gains REALIZED columns beside planned (per bar per voice: median sounding MIDI + delta) — diagnostics only, explicitly never a seat input (which is what §7.5 rejected) | S1, ~30 SLOC |
| 2 | **Frame draws silently re-roll seeds**: the reserved `SEED_AXIS_REGISTER_SALT` (617) has zero consumers; if frame fields share one stream sequentially, every later field insertion (per-instrument homes, N-voice) re-rolls all seeds' frames; rejection-sampled truncation consumes variable stream length | each frame field × voice draws from its own salted stream (base 617, per-field offsets registered like the FORM family); truncated draws use fixed-consumption inverse-CDF, never rejection | S1 derivation note |
| 3 | **Hull blend contracts variety**: k=3 max-weight-0.5 blending gives sd ≈ 0.61× the corpus per-axis sd — every frame regresses toward the centroid, extremes unreachable (D018's own harm via R4e's mechanism) | S0 reports the per-axis dispersion ratio; contracted axes switch to quantile draw under a one-line operator ruling (scalar register parameters carry no quote risk) | S0 report, S1 ruling |
| 4 | **Chimera pieces**: a second independent frame blend pairs a register profile with density/rhythm profiles no Bach movement pairs — R5's own rationale one level down | the frame blend REUSES the source rows and weights of the piece's existing axis blend (blend_vectors already returns its rows for the trace) — one piece = one hull point | S1, one sentence |
| 5 | **The sounding surface escapes the proofs**: ornament realization is post-.note, .mid-only, unchecked — a trill at a proven ceiling sounds +1..+2 st above it, and a trill near the crest can relocate the audible apex; same class as the chromatic-raise-at-emission crash the tree paid twice (`_CHROMATIC_RAISE_SEMITONES`, `summit_headroom`) | window/compass/apex proofs bind the SOUNDING surface: ornament-bearing slots reserve upper-auxiliary headroom (+2 st) and raised-pc slots reserve the raise at the plan-time ceiling (the two local reservations generalised); E007 fixture: a ceiling seat with a raised pc refuses at plan time; cheap assert in `realise_ornaments` | S1 script object + fixture |
| 6 | **Register vs registration confusion**: on harpsichord "register" also means STOPS; terrace/echo loudness is registration's job, the engine has no registration model, and #0207 already recorded "getting louder into the climax is unavailable" — a future flatness session's only found channel would be note-layer octave doubling, i.e. the shift idiom the S7 law forbids | one boundary sentence: written register = plan (frame/script); sounding registration (stops, terracing) = render-mix past the S001 boundary, currently absent, a candidate §6.7 carrier needing its own design | recorded here |
| 7 | **Bar-currency desync (dormant)**: the `engrave_metre` re-bar flag (zero genres today) would multiply engraved bar numbers while the trace/ledger speak compose bars — every ear report and Bob read silently off-by-×2 | the trace table prints engraved numbering whenever the flag is set, or the combination is refused until needed | S1 trace spec, one line |
| 8 | **Mode confusion in the migration window**: one piece, two authorities — a legacy repair moving notes adjacent to a script-proven seam invalidates the ledger row beside it (the O(N²) disease transiently reintroduced by the migration itself) | §9.1.6's regime fence + advisory mixed seams + per-stage cross-regime boundary enumeration; the trace tags each seam row with its governing regime | every S2-S8 checklist |

**Opportunities (never obligations):** an `echo` event (±12 octave-displaced literal
restatement — terrace dynamics written as notes; BWV 831 "Echo" and the Italian Concerto sit
in the §6.8 population) enters ONLY if M4's UNCLASSIFIED bin attests the device — the open
row set makes it an enum entry, and the M4 gate keeps it gestures-not-statistics. M4's
per-type quantiles doubling as the DP's cost tables (§4.3 option b) makes the whole cost
algebra mined rather than authored. Registration as a §6.7 carrier channel (risk 6) is the
long-game flatness lever the harpsichord actually has.

**What the panel refused** (recorded so it is not re-litigated): hand-travel biomechanics at
2 voices (it IS the continuation discipline; the one real fact — a resting hand repositions
free — is Bob Q2's breath license derived independently, mild extra confidence, no
obligation); registral-dialogue as a new event (scope creep beyond register authority; the
echo core survives above); pooled-genre homes as a separate finding (merged into §8's
per-slice rule).

---

## Appendix A — Bob's design consult (2026-08-26, verbatim verdicts)

*(Musical opinion only; no code or design documents were shown to him. Full seven answers
retained in the session record; the verdicts:)*

1. Register is a property of the material a voice carries — anchored by thematic statements,
   moved by sequences, entries, and cadence pulls; quantised and always motivated.
2. Register is earned mid-phrase (run / sequence / arpeggio) and asserted at phrase starts; a
   direct 10th+ between phrases is idiomatic only as a thematic entry after a breath.
3. Hard register swaps are legitimate only as invertible counterpoint at formal joints with
   the material changing hands; anonymous altitude trades are the tear.
4. The octave-plus bass drop into a final cadence is a signature, best prepared by a lead-in
   walk; the true fault is the unfloored high ending.
5. The half-bar root rule is over-strict: roots at arrivals; inside patterns any legal bass
   tone (root or third, fifth as passing 6-4) — the sequence pays the harmonic bill.
6. Occasional large planned entry leaps beat small-step drift outright; drift's damage is
   structural (climax lands nowhere) and unrecoverable by local polish.
7. One fabric: the whole piece's register shape is held first, phrases placed inside it —
   "phrases that are placed rarely need ferrying." His blind prediction for locally-decided
   register with seam patches is the machine signature: "it wanders — or sounds fine and he'd
   rather hear something else."
