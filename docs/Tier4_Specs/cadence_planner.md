# Spec: cadence_planner.py

**Responsibility:** Place cadences at key arrival points (the budget and
overlap rules below), then select each one through the canonical cadence
policy (finding #0071; `cadence_policy.py`, `data/cadences/policy.yaml`):
the TYPE follows the structural slot, not a raw-tension table, and the
realisation follows the period tells and a seeded variant. All cadences
are rendered as stamps by `cadence_renderer.py`.

**Exception — the RUNNING / CONTINUOUS final (operator ruling 2026-08-21,
extended 2026-08-24; `cadence_redesign.md` §11).** When the final's request carries a
`running_subdivision`, the FINAL is not a stamped clausula: `draw_final_cadence`
(`planner/cadence_final_draw.py`) draws a real Bach final from
`data/cadences/bach_finals.json` (`cadence_retrieval`) appropriate to the piece and
seed-picked among the fit, and `_retrieved_final_spec` attaches it to
`CadenceSpec.retrieved`. The seed is thereby demoted to a tiebreak over an
already-fitting set. No fallback (L030). The MODEL decides the motion
(`CompositionModel.final_running_subdivision`): the shared rule gives it when
`rhythmic_archetype == running` OR the piece is `continuous_flow` (a motion prelude is
`dotted` yet runs an unbroken 16th surface to one authentic close, so a stamped
bare-octave there was a silent fallback the operator ruled out, 2026-08-24, "we use
Bach's actual cadences"); `device_schedule_model` always gives it; the periodic model
and the canon never do. The MODEL also decides whether a two-voice final must be a root-position
V-I in its own two lines (`CompositionModel.final_frame_authentic`, carried as
`FinalCadenceRequest.authentic_frame`): true for the imitative Form alone (operator ruling
2026-09-29), whose landing frame then walks past a pair that dropped its cadence with the inner
voices (`cadence/finals_clausula.py`). Interior cadences and non-running genres are unchanged. The draw is
never asked for a final that does not exist: the brief resolver offers only metres
`cadence.final_coverage.final_drawable` admits for the piece's mode, surface, voice count and frame
(`brief_resolver.md` Step 3b), and the draw's own throw stays as the guard for a caller that
bypasses it.

**The final's own stream (finding #0346, 2026-09-15).** The FINAL draws its variant off
`random.Random(seed + SEED_CADENCE_FINAL_SALT)`, not off `cadence_rng`, so its identity and
span are a function of the piece seed and its `FinalCadenceRequest` alone — never of how many
interior cadences preceded it, nor of the body length. The model builds the request once
(`final_cadence_request`); its spine builds the final from it and the length routes (`--bars`,
the mined total) narrow the piece by `appended_close_bars` of the same draw, and
`formal_planner.plan` asserts the two agree (`assert_final_span_agrees`).

This replaced the old `cadence_type_for` tension type-table and the
tension-only `template_for` (both removed): outside the imitative genres
every cadence used to collapse to PAC, and the dominant type realised as
one of three near-identical fixed formulas. Now the type varies with the
slot (so the dances and prelude reach half / deceptive / phrygian closes)
and the realisation varies with the tells and a per-cadence seeded draw.

**File:** `cadence_planner.py`
**Data:** `data/cadences/templates.yaml` (stamps), `data/cadences/policy.yaml`
(the slot/strength/type/tell tables). Design: `docs/Tier3_Design/cadence_notes.md`.

---

## Functions

### `plan_cadences(key_journey, arc, body_bars, metre, scoring, templates_path, inversion_interval, cadence_rng, final, continuous=False, carried=False, tracer=…) -> list[CadenceSpec]`

Returns one CadenceSpec per surviving key arrival (inside the body) plus the final cadence,
APPENDED past the body by the close engine (`close/close_append.py`, `unified_close.md` Stage 3,
2026-09-01): `body_bars` is the BODY's last bar, the final is planned AT it and re-placed to
resolve at `body_bars + its span`, so the piece is `body_bars + final.bars` long.
`cadence_rng` is the planner's per-piece INTERIOR variant stream
(`random.Random(seed + SEED_CADENCE_VARIANT_SALT)`, built in
`formal_planner`): A005-legal (RNG in the planner, replayed deterministically
in the executor), so a piece's cadence choices are reproducible per seed and
differ across seeds. `final` is the model's `FinalCadenceRequest`
(`CompositionModel.final_cadence_request`); the final is built from
`cadence_final_draw.draw_final_cadence(final)`, off its own stream, and never reads
`cadence_rng` (#0346). `build_cadence_spec(..., final=None)` is an interior; the FINAL slot
requires the request, and a request naming another key, metre or voice count than the spine
places the final in is refused.

Each surviving arrival's structural role is mapped to a slot
(`cadence_policy.assign_slot` by `is_final` / `is_medial` / tension), then
`build_cadence_spec` draws the type, tells and realisation through the policy.
The medial-of-a-binary-form slot (DOUBLE-BAR) is supplied by the periodic
model's spine override, which also calls `build_cadence_spec`.

**The two interior switches** (`base.plan_spine` passes both from the brief; the device schedule's
own `plan_spine` passes `continuous`).
- **`continuous`** (`ResolvedBrief.continuous_flow`, D017) plans NO interior cadence at all. Every
  key arrival becomes a passing modulation: the candidate list stays empty, the budget never runs,
  and only the final closes. The duetto, the sinfonia and the device-schedule preludes set it. Their
  arrivals are confirmed on the harmonic GRID, not by a cadence: the elided seam pivot, graded by
  fingerprints W3 (`interior_cadence_confirmation.md`, `fingerprints_w3_seams.md`).
- **`carried`** (`ResolvedBrief.carry_interior_cadence`, #0490) keeps the arrivals and draws each
  in-budget one as a CARRIED interior cadence, off `cadence_select.draw_interior(carried=True)`:
  - a `CARRIED_FAMILY` member (`comma_corrente`, `comma_cantizans`, `comma_puntata`: PAC, one bar,
    the comma's bass clausula with the soprano running into it), not yet sounded by the piece while
    one is fresh;
  - or `half_cadence` (HC) for a PHRASE-ANTECEDENT slot.

  It resolves at arrival − 1 in the OUTGOING key and owns that bar. `ArrivalPrecededByEpisode`
  accepts it as the joint, and the imitative seam pass traces the seam instead of pivoting it (W3).
  The invention sets it, with `continuous_flow: false`. The FINAL is never carried.

Rules:
- Final cadence: FINAL slot, planned at `body_bars` and APPENDED, so its resolution
  bar is `body_bars + bars` (2 bars, or 3 for the grande / a 3-bar retrieved final);
  it starts on the bar after the body's last. (Before the unified close it was carved
  at `total_bars`; an earlier draft said `total_bars - 1`, which leaves the last bar
  uncovered and contradicts the NoGaps invariant.)
- Intermediate cadences: resolution bar = 1 bar before the next key
  area's start bar (the 2-bar cadence then occupies the two bars
  preceding the arrival). E.g. if the next area starts at bar 12,
  resolution falls at bar 11.
- A computed intermediate cadence whose resolution bar equals
  `total_bars - 1` is merged with the final cadence (no duplicate).
- `build_cadence_spec` determines the type (via the slot policy), the
  tells, the realisation template and the octaves; see below.
- `suspension_for` determines the suspension from tension and
  inversion distance (PR-021: no 4-3 at Jv = -7). It is set only for the
  authentic-resolving types (PAC/IAC/DC); HC/PHRYGIAN end on V and carry
  no suspension.
- Bars consumed: PAC, IAC, and DC cadences consume 2 bars (bars = 2).
  HC and PHRYGIAN (both end open on V) consume 1 bar (bars = 1).
- local_key for each CadenceSpec: the key active at the resolution bar —
  the last entry in key_journey whose bar <= resolution_bar.
- **Octave assignment (`_octaves_for`):** For each CadenceSpec, load
  `templates.yaml`, then place the **soprano first** (the arc-driven outlier,
  free to climb). The soprano sounds on the formation's FIRST part and the bass on
  its FOUNDATION (`first_in_order()`, `foundation()`; the parts core's K6, never a
  register rank; a scoring with no formation is refused). An INTERIOR cadence's formula keeps its own shape (`seat_formula`,
  2026-09-23): it DEPARTS where the register plan's per-note walk (`_walk`:
  `fit_register` + `assign_octaves`, a long descent anchored at the band apex,
  `_DESCENT_TEMPLATES`) puts its first note -- the pitch every stamp and episode aiming
  at the cadence already aims at -- and CONTINUES by its own contour, fixed by its
  degrees (each move the one representative in -3..+3, `join_steps`; every template
  soprano moves by step or third, and a leap is refused at seat time). The walk carried
  on note by note and broke the formula wherever the band edge cut it: 9 of 13 interior
  `comma_cantizans` and 6 of 13 `comma_puntata` folded a step into a sixth or seventh
  over four genres on master `ba4d788e6`, and invention C/1018 sounded `A#4 A5 G5 E5 F5`
  (an unprepared dissonance left by a leap). Seating the whole line by the band instead
  was refused: it moved the departure an octave, and the approaching episodes re-aimed
  and leapt (approach leaps of a ninth or more 9 -> 16; blind Bob, invention C/1011
  bar 15). A FINAL keeps the whole walk: its fold into a high tonic is the approved
  flourish (P2) and its long descent the P3 anchor. The formula stays inside the
  instrument's compass: where its contour from the departure would leave it, it is seated
  from the nearest octave of the departure that keeps it in (`planner.cadence_formula.
  formula_in_compass`, #528: an essercizio PAC rose 1-3-5 from B5 to F#6 over a
  harpsichord's F6). The bass is seated under the result
  (`bass_octaves`). The BASS
  is still seated per note (`assign_octaves`), because the direction of its cadential
  5-1 leap is a register choice (#0417 grounds a final on its root through
  `last_target`). Its stepwise templates (`cadenza_grande` 4-3-2, `cadenza_composta`
  4/4 4-2, `cadenza_trillata` 1-7, `cadenza_doppia`) could fold the same way. None did:
  0 of 36 template cadence basses on the same matrix. Every bass drawn there is
  `[5, 1]` or `[4, 5, 1]`; the stepwise ones are template FINALS, which those genres
  close with retrieved Bach finals instead. A genre that draws them owes the same
  whole-line seat for the steps, with the leap left free. Then
  **floor the bass** against it: lift the bass up only if the arc register
  would breach the spacing ceiling below the soprano apex (#0038). Every interior
  bass formula is seated below the soprano's lowest note, including when no upward
  lift is needed (no crossing, L004). The metre string is
  `f"{metre[0]}/{metre[1]}"`. `plan_cadences` receives `arc: DramaturgicArc`
  and `scoring: Scoring` for this purpose.
- **Final-bass grounding (P1.3, corrected by #0417):**
  `_octaves_for` takes an `is_final` flag (`slot == CADENCE_SLOT_FINAL`). For the
  final only, the bass is grounded ON ITS ROOT: the template's LAST bass degree is
  seated `_FINAL_BASS_DROP` below where the soprano ARRIVES, inside the FITTED ARC
  BAND (from its own bottom up to `sop_min - 1`, the no-crossing cap), and the
  close's register is then floored at that root — so the piece's last bass note is
  the lowest the close sounds. `assign_octaves` is given it as `last_target`;
  `first_target` is None for the final (the approach follows from the register),
  and the INTERIOR path is unchanged (it aims its first note a tenth+ below
  `sop_min` and sets no arrival target). The #0038 spacing ceiling stays a warning
  for the final. Deterministic (A005), no renderer change.
  If the arc floor excludes every complete grounded formula in the instrument compass,
  lower it only to the highest feasible root. Before seating the soprano, the planner
  finds the minimum clearance that can
  hold the entire grounded bass formula. A final whose preferred separation is
  infeasible can use a narrower separation within that calculated minimum.

  The grounded line can extend above the target band. The planner checks the sounded
  outer voices with the suspension in place. If the initial seat masks a resolution,
  it checks whole-octave positions within both parts' compasses, preferring to keep
  the grounded bass root. The clean octaves go on the plan before rendering the piece.

  *Since 2026-10-09 the drop is a BOUND, not a nearest-to aim:* the root is the lowest
  octave at or above `sop_last - _FINAL_BASS_DROP` inside the band, else the band's
  highest (`_root_seat`). Nearest, a soprano closing low on the third found the root
  an octave under the aim nearer, and the close grounded 19 semitones under its own
  approach -- a masked resolution under `final_ninth`'s 9-8 suspension (scarlatti
  Dm/4, Em/3); the band had kept it out only where it was high enough.

  Before #0417 the drop was aimed at the close's FIRST note — the pre-dominant in
  every final clausula — and the register was widened down to
  `bass_inst.sounding_low` to make room for it, so the root landed wherever the
  forward walk left it, above its own approach: the bass plunged into the close and
  climbed out of it (sarabande Am/1000, C4 → D2 → E2 → A2, a 22-semitone drop into
  a close whose root sat 7 semitones above its first note). Two corrections the
  census forced, both load-bearing: the drop reads the soprano's ARRIVAL note, not
  `sop_min` (measured from the minimum, a descent clausula that dips before its
  final leap grounds the bass an octave under its own tonic), and the root is
  seated in the PLANNED band, not the compass (the instrument floor is not a
  musical bound, and against it a low soprano close grounds 19 semitones under its
  own approach).

**Overlap handling:** If two cadences would have overlapping bar ranges
(two key arrivals fewer than 3 bars apart), the earlier arrival is
demoted: it is dropped from the cadence sequence and its key area is
treated as a passing modulation with no cadence. A warning is logged
via the logging module naming the dropped arrival and its bar. This
is not an error; it is a foreseeable consequence of arc proportions
for shorter pieces. Do not raise.

### Type selection — the canonical policy (`cadence_policy.py`, finding #0071)

`build_cadence_spec` runs the three policy axes. The TYPE table is gone;
instead:

1. `assign_slot(is_final, is_medial, tension)` -> slot. FINAL if final;
   DOUBLE-BAR if the binary medial; else by arc tension —
   `>= CADENCE_PEAK_TENSION` (0.75) -> PHRASE-EXTENSION (refuses to close);
   `< CADENCE_OPEN_TENSION` (0.35) -> PHRASE-ANTECEDENT (open); the middle
   band -> SECTION-END (authentic). The peak threshold reuses the historical
   "peak refuses to close" ruling (v1.1/v1.3).
2. `cadence_for_slot(slot, variant, is_minor)` -> (strength, type). The slot's
   permitted types and target strength are `data/cadences/policy.yaml`
   `by_position`; a seeded `variant` indexes the permitted list. PHRYGIAN is
   filtered out in major keys.
3. `cadence_tells(type, strength, is_triple)` -> the period ornaments
   (`policy.yaml` `tells`); `realise(...)` then picks the realisation
   template from the per-type menu (see below).

Placement is `assign_slot` alone. `policy.yaml`'s `slots_by_model` table, once
described here as the placement layer (which slots a form exposes), had no
production reader and was retired 2026-09-15 (#0375); `load_policy` refuses it and
requires `by_position` to define the `final` slot. The final close is always FINAL -> PAC; `validate_cadence_invariants`
still asserts the last cadence is PAC. PHRYGIAN is the minor iv6 -> V half
close (one bar, ends on V); EVADED/ELIDED are realised as the budget's
passing-modulation demotion, not as stamps; PLAGAL/coda and the HEMIOLA tell's
metric reshape are carried but not yet placed/realised
(`docs/Tier3_Design/cadence_notes.md`).

### Cadence budget (v1.3 item 2, OD-2 ruling)

Interior cadences are capped at `cadence_budget(total_bars)` =
`max(1, total_bars // CADENCE_BUDGET_BARS_PER)` (divisor **14**: e.g. 2 for a
30-bar piece, 3 for a 42-bar). Arrivals
beyond the budget become PASSING MODULATIONS — lowest tension demotes
first — with no stamp and no entry after them: the key changes inside
the running episode (key_at_bar still switches at the arrival; the
grid, the renderers and the checker all follow it). Each demotion is
traced (`L2 Cadence bar N ... demoted: passing modulation`). Bach's
inventions modulate more than they close; before v1.3 every arrival
earned a stamp and the middle of every piece was a stamp-entry-stamp
treadmill (third listening, observation 2).

### Realisation menu — `realise(...)` (`cadence_policy.py`)

The realisation varies WITHIN a type, so one PAC is not always the same
gesture. `policy.yaml` `realisation` lists, per type, an ordered menu of
candidate templates with optional gates (a required tell and/or a minimum
strength). `realise` keeps the candidates whose gates pass and whose template
exists for the metre, then picks by the seeded `variant`. The last (ungated,
metre-complete) candidate is the always-available default, so the result is
never empty. The chosen name is stored on `CadenceSpec.template` and the cadence
**span follows that template** (`bars = template.bars`, P3 -- the old type-keyed
`_bars_for_type` is gone), so 1-bar (PHRYGIAN/HC), 2-bar and 3-bar cadences all
flow through one path; the renderer asserts `template.bars == spec.bars`.

**Decoration taper + final landing (catalogue build, `cadence_notes.md`
P1.1/P1.2/P2.1/P3).** The tell gates taper by strength: `suspension-4-3` from
strength 3 (interiors keep the gentle suspension), but `cadential-trill` and
`hemiola` only from strength **5** — so an interior authentic close is *not*
trilled, only the final is. The PAC menu leads with **three** final closes, all
gated `requires_final: true, min_strength: 5` (reachable only at the final slot,
to the exclusion of the interior menu): `cadenza_finale` (the do-ti-do trill-turn,
2 bars, both modes), `cadenza_piana` (the mi-re-do plain scalar descent, 2 bars)
and `cadenza_grande` (the grand 6-5-4-3-2-1 descent, 3 bars). When more than one
is available `realise(..., variant)` picks among them (`variant % N`), so the
final **varies across seeds** (P2.1/P3). All land the tonic on the resolution-bar
**downbeat** for a full bar over a grounded low bass, so the final reads stronger
than — and different from — every interior joint (which draws
`cadenza_composta`/`cadenza_doppia`, 4-3 suspension, no trill). piana and grande
are `requires_major` (their pure descents have no raised leading tone), so a minor
final keeps `cadenza_finale`, whose turn voices the cantizans (#0045); `realise(...)`
takes `is_minor` for this. The grande plans its own 3-bar harmonies in
`_cadence_bar_protos` (IV, ii, V, I, each starting where its bass arrives on it, #0393),
renders without the added suspension
(`_NO_SUSPENSION_TEMPLATES` -- avoids a strong-beat-7th prep), and seats its soprano
anchored at the band apex (`_DESCENT_TEMPLATES`) so the long descent does not fold up an
octave. `hemiola` stays wired-but-inert (tags the final, no metric reshape yet).

### `suspension_for(tension: float, inversion_interval: int) -> str | None`

| tension          | result (default) | result at Jv = -7 |
|---|---|---|
| >= 0.7           | "4-3"            | "7-6" (PR-021)    |
| 0.4 <= t < 0.7   | "7-6"            | "7-6"             |
| < 0.4            | None             | None              |

**Invertibility constraint (PR-021, PR-032):** At Jv = -7 (invertible
counterpoint at the octave, `inversion_interval == 7`), 4-3 suspensions
are forbidden because they invert to a resolution moving toward a more
dissonant interval. When `inversion_interval == 7` and tension >= 0.7,
fall back to "7-6" instead of "4-3". At Jv = -9 and Jv = -11, "4-3" is
permitted.

**Where `inversion_interval` comes from, and why the 4-3 column is dead
(#0479).** It is NOT read from a `SubjectPair` — that sentence was stale.
`formal_planner.plan` passes `brief.inversion_distances[0]` into
`model.plan_spine`, which hands it to `build_cadence_spec`. The four
subject-less Forms — `periodic`, `device_schedule`, `prelude_arch`,
`solo_line` — supply a literal `[7] * (voice_count - 1)` because they have no
subject to invert, and every genre in `data/genres/` that states the knob also
opens it with 7 (`invention`, `duetto` and the plain canons `[7]`, `sinfonia`
`[7, 7]`, the accompanied canons and `canon_engine` `[7, 9]`). So **no genre
in the repo reaches the "4-3" column**: the table collapses to "7-6" above
0.4 everywhere, and the subject-less Forms' literal selects exactly what the
real knob selects. The column stays specified because a genre stating `[9]`
or `[11]` re-opens it.

`suspension_for` is also only consulted when the drawn clausula declares no
figure of its own: `build_cadence_spec` prefers `draw.suspension_figure`
(`final_family.yaml` `figure`) and falls back to this table otherwise.

Note: the 0.4 boundary is not aligned with the treatment boundaries in
`entry_planner` (which are at 0.3, 0.5, 0.7). Consequently, in the
tension range 0.3–0.4, `treatment_for` returns "fragmentation" but
`suspension_for` returns None. This means fragmentation entries near
the lower development boundary are followed by cadences with no
suspension. This is musically acceptable — a fragmentation passage is
a moment of dissolution and a bare cadence fits — but the asymmetry is
deliberate and should not be "fixed" by aligning the boundary, which
would produce a 7-6 suspension in an already sparse texture.

### `cadence_bar_range(spec: CadenceSpec) -> range`

Returns the bars consumed by this cadence.
For a 2-bar cadence with resolution at bar `b`: `range(b - 1, b + 1)`.
For a 1-bar HC/PHRYGIAN: `range(b, b + 1)`.

---

## Design Decisions

**Dominant-cadence type varies with one-bar rounding shifts.** For a
22-bar invention, the dominant key area starts at approximately bar 8.
The tension at bar 8 is roughly 0.55 (IAC region); a one-bar shift tips
it to 0.60 (PAC region). Both outcomes are structurally and musically
valid. The system accepts this: when the arc is doing its job, IAC vs
PAC at the dominant reflects the actual tension level at that bar and
is a correct musical choice, not an error. No fix is required.

---

## Tests

Placement (`plan_cadences`) and the canonical policy (`cadence_policy`) are
tested separately. The final cadence is always PAC; the last-cadence-PAC
invariant lives in `validate_cadence_invariants`.

The cadence-policy decisions and its falsifiable validator (a placed slot
emitting a non-renderable type, a gated default realisation, a model with no
final slot, a realisation requiring an undefined tell — each REJECTED by
`load_policy`) are covered by `tests/cadence_policy_test.py`. The Phrygian
stamp render is covered by `tests/cadence_renderer_test.py`. The minuet
end-to-end (medial = DOUBLE-BAR authentic close, final = PAC, fault-clean) is
covered by `tests/periodic_test.py`.

### `test_suspension_high`
Assert `suspension_for(0.8, 9) == "4-3"` (4-3 permitted at Jv = -9).

### `test_suspension_high_jv7_fallback`
Assert `suspension_for(0.8, 7) == "7-6"` (4-3 forbidden at Jv = -7,
falls back to 7-6 per PR-021).

### `test_suspension_mid`
Assert `suspension_for(0.5, 7) == "7-6"`.

### `test_suspension_low`
Assert `suspension_for(0.3, 7)` is None.
