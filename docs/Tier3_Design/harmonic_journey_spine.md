# The planned harmonic journey — the prelude's organizing spine

**Status: PARTLY LANDED — the KEY journey is live; the LENGTH and PROGRESSION layers are not.**
Landed: `plan_journey` + `journey_vocabulary` + `as_key_journey` compose the key journey on every
prelude compose through `device_schedule_spine`, always-on since the 2026-08-15 ruling retired the
`use_journey_spine` flag (`0c83e858`), and the planned phase boundaries are forced as block seams. Where the final cadence requires dominant preparation, the phase plan reserves that preparation in the final key, including when the duration budget compresses the journey.
NOT landed: S4 wiring item 3 (the journey's phase spans setting `total_bars` — the spine rescales
onto a piece length decided elsewhere) and the device-tiling/phase ALIGNMENT named at the end of
§4. S4 wiring item 4 is RETIRED, not pending: `plan_phrased_body` supersedes it (see below). Per-item status is
marked inline below. Lead session `bca2544a`
(VM terminology origin / harmonic-journey). This document unifies four parallel sessions'
work under one architecture; it does not restate the sub-designs it cites
(`quality_layering.md`, `peer_rhythm_grammar.md`) — it says how they become layers of one spine.

Every claim carries the file or measurement it is falsifiable against.

---

## 0 · The ruling and the principle

**Operator ruling, 2026-08-14.** The prelude's shape is decided **top-down** by a *planned
harmonic journey*, not bottom-up by the device Markov walk. Verbatim intent: "there has to be a
journey which is decided by the planner and makes musical sense, not just some markovian walk";
"I want to visit I, ii, V, iv (or whatever) — to do this I must assign bars to each phase; in
those bars I must assign qualities to achieve the harmonic goal."

**The measured problem it answers** (seed 1000 prelude, this session): the lead voice is **82%
sixteenths** (384/466 one duration) and the head cell **repeats note-for-note** (bar 1 == bar 2,
sixteen identical pitches). "Development" today is transpose + carrier-swap only; the macro-shape
is a stochastic device walk. The surface is a few templates repeated because nothing *plans* the
material's evolution — a Markov chain has no memory of an arc.

**The principle.** Three layers, top-down, each setting the frame for the next:

1. **Itinerary** — an authored sequence of harmonic goals (I → ii → V → iv → … → I): the piece's
   intent, chosen per piece.
2. **Bar-budget** — each goal gets a bar span; this **sets the piece length**. The device walk no
   longer decides length.
3. **Quality-to-goal** — within a phase's bars, chord qualities/progression are **assigned to
   reach and articulate** that goal, not drawn independently per slot.

The cell's melodic/rhythmic **development rides this spine**, and a phase boundary is where the
**repetition invariant** forces change. The `device_schedule` VM becomes a **servant**: it
realizes the surface inside a phase the planner hands it, and no longer decides key, length, or
where the harmony goes.

**Reconciliation with the standing rules** (`mined-grammar-is-the-only-way`,
`hardcoded-musical-parameters-forbidden`): mine the *alphabet* — the itineraries preludes take,
the bar-proportion spent per station, the transformation vocabulary and its ordering, the
quality-to-goal moves — from Bach; the planner composes **one deterministic journey per seed**
from that alphabet. Mined alphabet, **planned** journey — not sampled. Consistent with
`sequence-not-statistics-for-generation` and `whole-piece-development-framework`.

---

## 1 · The three layers

### 1.1 · Itinerary — the sequence of harmonic goals

A **HarmonicGoal** is a target the music travels to and articulates: a scale-degree station in
the home key's orbit (a dwelt-on V, a pre-dominant ii) and/or a tonicization into a real key
area. **Reading fixed unless the operator corrects it:** the stations are harmonic goals in the
home key's orbit — a prolongational skeleton — some of which tonicize into key areas; this
subsumes the pure-modulation case and matches how preludes actually move.

- **Shape:** `list[HarmonicGoal]`, ordered, opening and closing on I. Each goal names its target
  (degree and/or key), and whether it tonicizes (→ a key area) or is a functional station
  (within the current key).
- **Source (to mine):** the vocabulary of itineraries real preludes take, keyed by mode/affect.
  NEW analysis (§6). Until mined, a small authored seed vocabulary is a scaffold **flagged as
  provisional**, never the grammar.
- **Replaces:** `device_schedule_geometry.key_journey()` (today: step `dominant(cur)` per
  `D.modulate`, a Markov by-product) and the diatonic degree walk
  (`harmonic_grammar.plan_grammar_progression`, a `_next_degree` Markov). Both become *derived
  from* the itinerary, not the source of it.

### 1.2 · Bar-budget — assigning bars to each phase

Each goal owns a **phase** — a contiguous bar span in which the music travels to and articulates
that goal. The planner allocates bars per phase; **Σ phase bars = piece length**.

- **Shape:** `list[Phase]` where `Phase = (goal, start_bar, bars)`.
- **Source (to mine):** the bar-proportion Bach spends per station-type (an opening tonic
  prolongation is long; a passing pre-dominant is short). NEW (§6).
- **Replaces:** `resolve_total_bars` / `Σ device.span_bars` over the walked chain
  (`device_schedule_model.py`). Length is now a *consequence of the plan*, not of which devices
  the walk happened to draw. The self-sizing tour is retired for preludes.

### 1.3 · Quality-to-goal — reaching each goal (MOSTLY EXISTS)

This layer is **already designed** as `quality_layering.md` §3/§5.2 — the spine supplies its
missing intent.

- **The draw is locally-complete only** (`quality_layering.md` §5.1, Phase A **landed**
  @`0c4d6f20`): a neighbour-blind per-slot draw may pick only the diatonic triad/seventh
  (`quality_draw.draw_quality` ∩ `locally_complete_qualities`). It may **not** pick any
  dependency chord.
- **The planner owns the dependency chords** (§5.2): secondary dominants and prepared mixture are
  stamped up front through the non-drawing `secondary_target` branch of
  `_resolve_chord` (`harmonic_planner_resolve.py:167`) and the wired-but-unused
  `lowered_natural_pcs` channel (`domain_harmony.py:41`). Phase B, **not started**.
- **The one open parameter is the trigger policy** — §5.2 flags it: "tonicise the target of a
  root move by descending fifth, at a mined rate … ear-gated." **The spine answers it.** The
  itinerary declares *where the music is going*; quality-to-goal tonicizes **toward the phase's
  declared goal**, not a local descending-fifth guess. Phase B's "which target to tonicize" is no
  longer a heuristic — it is the next phase's goal.
- **Same machinery as the elided pivot** (`elided-harmonic-pivot-landed`): the pivot stamps
  `secondary_target = incoming_key` at a *key-area* phase boundary (a tonicizing goal). Phase B
  stamps `secondary_target = degree` at a *functional* goal. One mechanism, two goal types — both
  are quality-to-goal.

**Net:** layer 3 is ~70% built. The spine's new work here is to drive the `secondary_target`
stamping from the **phase itinerary** rather than from a local root-motion heuristic.

**Mined steering policy (§6 item 4, 96 preludes, 2026-08-14) — tonicize SPARINGLY and ASYMMETRICALLY:**
- **Applied dominants are rare and IV-weighted.** V/IV precedes a IV arrival ~0.15 of the time
  (the tonic borrowed as a dom7); V/V, V/vi, V/ii are all marginal (≤0.06). The default trigger is
  *not* "tonicize every goal" — it is "occasionally tonicize IV, rarely anything else."
- **Most tonicizations are oblique.** Only ~13% of key-area onsets are approached by the incoming
  key's explicit V (~20% within the last two chords); the rest are common-chord / direct.
- **Predominant stations are subdominant-region sevenths**, not bare triads: ii7 is the single
  largest predominant identity, then IVmaj7 / IV / iv; the deg2:deg4 family split is ~0.42:0.55.
- **⚠ This flags the elided pivot as over-aggressive.** `_apply_seam_applied_dominant` stamps
  V/incoming at *every* fifth-up seam — ~5× Bach's explicit-V rate. It should be **gated to fire on
  a drawn minority of seams (~1 in 5)**, most seams pivoting obliquely. Ear-gated (the operator asked
  for an audible pivot at key switches — the tension between "subtle/Bach-sparse" and "audible at every
  switch" is his call), so held; but the corpus says every-seam is too much.
  [2026-09-23: fingerprints W3 does NOT reconcile this. Its `light` floor still pivots every
  imitative seam that no cadence joins, and its `approach` and `dwell` grades weigh more. #0439
  measured Bach ending a seam's approach on V/incoming in 8/57 seams (3/29 settled). The
  contradiction stays open for the ear (`fingerprints_w3_seams.md` §2.1).]

---

## 2 · The repetition invariant

**Rule (operator):** a shape may repeat once **transposed** (B1, then B1+1 = B1 transposed), but
**B1+2 must change both melody and rhythm.** A falsifiable checker; a phase boundary is the
natural forced-change point.

**CALIBRATED against the Bach prelude slice (96 movements, 2026-08-14) — the rule was half right,
and this changes the whole emphasis:**

- **The RHYTHM half is corpus-refuted.** A uniform rhythm under a moving contour is the *defining*
  figuration-prelude technique. BWV 846's lead holds one rhythm for 32 bars; 62% of prelude leads
  (and the *median* prelude) break a rhythm bound. A rhythm-change rule would reject the idiom.
  **Dropped from the live checker** (kept in the pure core for analysis / a deliberate supra-Bach
  choice — operator's call).
- **The MELODY (contour) half is corpus-validated, on the LEAD voice.** 94% of Bach leads satisfy
  max-2 contour; 63/96 change contour *every bar* (run 1). Accompaniment/inner voices legitimately
  repeat a fixed arpeggio (846's lower voices run 32), so only the **lead** is checked.
- **The decisive finding:** with the corrected scoping, **seed 1000 already passes** — its lead
  contour turns over bar-to-bar (via the changing harmony) and its rhythm is idiomatically uniform.
  So the monotony the operator hears is **NOT bar-shape repetition**; it is **harmonic** (Bob, blind,
  independently: "harmonically it barely leaves home until the last four bars"). **This validates the
  spine as the real fix and de-prioritizes lead rhythm/contour transformation (§3).** The checker is a
  guardrail against egregious contour repeats, not the metric that explains the current monotony.

Live as a non-gating `bar_shape_repeat` warning (lead voice, contour axis). Was 4 warnings on seed
1000 with the naive both-axes/all-voice version; **0** after calibration — the naive warnings were the
idiomatic uniform rhythm, correctly now silent.

- **Half-exists:** `planner.develop_schedule` caps a "state" (no-transpose) run at 2 bars — the
  same B1/B1+1/B1+2 cap — but its only alternative is *transposition*, and it never touches
  rhythm. So capping repetition today just yields *transposed* repetition. The cap is right; its
  alphabet is one-dimensional (§3 supplies the missing dimensions).
- **Far-point's literal-repeat handling** (#0207, `s/phase2-arc`) is the seed of the checker —
  it already detects a static-root literal repeat. It becomes a **special case** of this
  invariant (identity is the degenerate transform). Far-point to flag what to generalize vs
  duplicate (pending).
- **Checker:** over consecutive bars of one voice, no run of length > 2 may share a shape under
  transposition-equivalence of *both* pitch-contour and rhythm-profile. Ships with must-reject
  fixtures (a 3-bar transposed-identical run must fail).

### 2.1 · The HARMONIC no-repeat rule — `body_max_root_run` (LANDED 2026-08-16)

The checker above is a *guardrail*; this is the *mechanism* that made the calibrated finding
("the monotony is harmonic") actionable. Bob, blind, heard a fixed seed's bars 1–2 and 10–11 as
"the same sixteen notes." Root cause: the spun figure re-seats to the **chord root** each bar and
resets its rotation per bar, so two adjacent bars on the **same chord** render as a literally
identical bar — and no develop mode can vary it (the develop shapes only *within* a bar; cross-bar
motion is the moving harmony's alone). The offending bars were `state`-develop **and** rosalia
(`ascend`/`descend`) alike, because a rosalia over a *static* chord with a flat register seat also
repeats — the develop schedule's premise "a marching bar never repeats" (`develop_schedule.py`) is
false when the harmony does not move.

**Ruling (operator 2026-08-16): the body progression takes no identical adjacent chord.** The fix is
in the harmony, not the figure — the alternative (re-voicing a held chord in the figure, the WTC
C-major technique) was set aside. Mechanism: `harmonic_grammar_sampler._violates_tail` (the walk's
per-bar filter `harmonic_grammar._blocked` and the lookahead `fixed_roots.legal_after` both read it,
#0527) takes a `max_root_run` cap on the longest run of one root; the shared default is **2**
(Bach's own tail — `same→same` 0.184, prolongation first-class at 0.147 — so every other genre is
byte-identical), and the device-schedule **body** passes **1** (`brief.body_max_root_run`, set in
`prelude.yaml`, threaded through `plan_phrased_body`). The invention keeps the default 2 and is
byte-identical. This **deliberately overrides** Bach's prolongation on the prelude path, accepted
because the engine cannot render a held chord without a literal repeat.

*(#0527, 2026-09-28: the law now binds the roots that SOUND, not the degrees the walk planned. It
reads each bar as its root SET in pitch classes — so a key seam compares what sounds, and a minor 6
or 7 carries the semitone the #0360 quality draw may raise it by (`planner.fixed_roots.root_set`) —
and the bars later passes fix (the final prep's V/V and V, each voiced seam's pivot, the gather's
arc) are stated to the walk as fixed roots before it draws
(`composition_model.device_schedule_sounding_roots`). Only the gather's authored held V7 is exempt.
Single-key walks read exactly as they did in degrees.)*

**Required a companion fix (#0179 seam drift).** Forcing harmonic motion moves more spans across
key-area seams, which exposed a latent bug: the VM holder voice mints its degree in the grid
**slot's** key (`degree_in_key(pitch, slot.local_key)`) but `emit_span` stamped the span **frame**
key, so at a seam the two drifted and the engraver's consistency assert fired. `realize_emit._keyed`
now stamps the holder off the same slot its degree was read from; byte-identical off a seam.

**Known remaining (pre-existing, separate):** `chord_snap_offsets` still asserts on a spun span
whose **frame ≠ slot key** at a seam, where the figure (which snaps in the frame) cannot reach a
chord tone diatonic only in the slot key. Present at *both* caps (not caused by this rule); its fix
is the spine's block/key alignment (a span should not straddle a seam), tracked separately.

---

## 2.2 · Measured baseline — the areas carry their accidentals but are never confirmed (2026-08-24)

The §2.1 calibration concluded "the monotony is harmonic" (Bob, blind: "barely leaves home"). This
session **quantified the mechanism**, and it corrects a natural but wrong hypothesis — that the
minor areas are pitch-identical to home. They are not.

**Measurement** — invention / C / seed 1000 (35 bars, 638 notes), journey `C → G(V) → Dm(ii) → C`,
counting each area's *characteristic* accidental in the emitted `.note`:

| area | bars | notes | characteristic tone(s) | present |
|---|---|---|---|---|
| C (home)   | 1–11  | 192 | — | 0 chromatic |
| G (V)      | 12–20 | 169 | F♯ | **11**, over 7 of 9 bars |
| Dm (ii)    | 21–29 | 162 | B♭ / C♯(lead) | **22 B♭ + 5 C♯** |
| C (return) | 30–35 | 115 | — | 4 F♯ (into the final) |

**The pitch material *does* follow the journey** — the dominant sounds its F♯ across most of its
span; the ii area is coloured by 22 B♭ and 5 C♯. The areas are not bare relabels. **Yet the piece
has exactly one cadence** (`L1 Plan: … 1 cadences`) — the final PAC in C at bar 35; bars 1–34 never
cadence.

**Diagnosis.** The journey is inaudible not for want of chromatic content but for want of
**confirmation**. An area you pass through with the right accidentals but never cadence in reads as
*tonicisation en passant* — chromatic colour over a home-anchored fabric — not as a modulation.
Audible modulation = a departure **confirmed by a cadence**. The confirmation layer is switched off
for continuous genres; root cause and fix are in
[`interior_cadence_confirmation.md`](interior_cadence_confirmation.md).
[Cross-link, 2026-09-23: that fix is the elided seam pivot. Since fingerprints W3
([`fingerprints_w3_seams.md`](../Tier4_Specs/fingerprints_w3_seams.md)) each imitative seam's
pivot draws a GRADE from the genre's mined interior-cadence table: `light`, `approach` or `dwell`.
Since #0490 this invention's own arrivals are mostly confirmed by carried interior cadences, so a
re-run of this measurement reads a different piece.]

---

## 3 · The development vocabulary — the surface that rides the spine

To *make* B1+2 change, the engine needs transformation operations it does not own. Today
`develop ∈ {state, descend, ascend}` = transpose only.

**NEW transformation vocabulary on the cell** (to mine from how Bach develops a prelude germ,
§6): fragmentation, inversion, augmentation/diminution (the rhythm lever — attacks the 82%),
interval expansion/contraction, ornamental elaboration, liquidation. Each is a deterministic
function `GestureCell → GestureCell` that changes melody and/or rhythm.

- **Peer-rhythm layer** (`peer_rhythm_grammar.md`, `s/prelude-rhythm`, Phase A+B green) supplies
  the *second-voice* rhythmic grammar. **Binding contract (lead-specified, this session):** the
  peer's density/onset schedule **re-seeds at every phase boundary** (a new phase is a new rhythmic
  paragraph), and within a phase no voice's rhythm profile may stay constant for more than two bars
  (the max-2 invariant, now enforced-as-warning by `bar_shape_repeat`). The mined per-metre weight
  profile is *how* a bar's onsets are chosen; the phase plan is *when* the profile changes — a means
  to the phase arc, not a free 7-bar oscillator. Peer-rhythm implements to this contract; if its
  mined clock genuinely conflicts it must flag the reason (none received as of this writing).
- **Lead vs peer — two distinct rhythm problems, do not conflate.** The peer-rhythm layer varies the
  *second* voice (and its own design already had to move from a deterministic placement, which gave
  "one rhythm repeated ad nauseam", to a per-bar stochastic draw — the same monotony, caught on the
  accompaniment). But the operator's measured complaint is the **lead** figure at 82% sixteenths, which
  peer-rhythm never touches. The lead's rhythmic variety is the transformation vocabulary above, driven
  by the development journey — the spine's core new work. Peer-rhythm is complementary, not the fix.
- The development journey selects, per phase and per statement, which transformation applies — an
  *authored trajectory* (state the idea → sequence once → fragment/vary → intensify → liquidate
  into the cadence), not a per-bar draw.

---

## 4 · How `device_schedule` subordinates

The device schedule is not deleted — it is demoted from *driver* to *realizer*.

- **Today:** the Markov walk picks devices; each device's `span_bars` sums to the length; each
  device tiles the one cell; keys fall out of `D.modulate`.
- **Under the spine:** the planner hands each **phase** to the realizer with its goal, bar span,
  key, and the transformation for its statements. The realizer spins the surface *inside* the
  phase (the existing figure/spin machinery, unchanged). It no longer chooses key, length, or
  harmonic direction. A device becomes a *texture choice within a phase*, drawn to serve the
  phase, not a step in a chain that decides the form.

**Concrete wiring recipe.** *(Historical framing — written while the spine sat behind a default-off
`use_journey_spine` flag. That flag was RETIRED 2026-08-15 by operator ruling: the spine is now
always-on for the prelude, gated data-driven on the presence of the mined journey artifact
(`device_schedule_spine.has_journey_spine`), off for any schedule_type shipping none. The recipe
below still records the intended full wiring; not all of it is landed — see §status.)*

1. `plan_journey(vocabulary, seed, home_key)` → a validated `HarmonicJourney`. *(built,
   `journey_planner.py`)*
2. `as_key_journey(journey)` → the `list[(bar, key)]` the pipeline already consumes. *(built,
   `journey_plan.py`)* — this REPLACES `device_schedule_geometry.derive_key_journey` (the
   `D.modulate`→dominant walk) as the key source when the flag is on.
3. `device_schedule_model` (the two edits): pass the journey's `as_key_journey` into `plan_cadences`
   (interior stays elided — `continuous_flow`) and `plan_harmonic_grid` (with `pivot_seams` firing at
   the journey's *tonicising* phase boundaries — gated to the mined ~1-in-5 rate, §1.3). The journey's
   phase spans set `total_bars`, retiring `resolve_total_bars`'s device-walk sum.
4. The per-bar root degrees (`body_roots`), each phase walked in its own local key.
   *(LANDED by a different route, and item 4 as written is RETIRED.* `planner.phrase_plan.
   plan_phrased_body` takes the same `key_journey`, cuts the body into phrases that each close in a
   named key, and walks each phrase in that key — additionally carrying `max_root_run` (the §2.1
   no-repeat rule; the prelude passes 1) and the terminal-home contract (#0053), neither of which the
   `journey_progression.py` v1 fill had. That module was a standalone adapter, never called, and was
   DELETED 2026-09-14 rather than wired — wiring it would have regressed both invariants. The
   quality-to-goal shaping of §1.3 still replaces the current fill later. Since #0527 the device
   schedule's body no longer plans a terminal-home (5, 1) that the final prep then overwrote: it
   passes an OPEN terminal close and states the tail that sounds — the prep's V/V and V, or the
   gather's V7 … I arc — as fixed roots, (5, 1) only where neither sounds.)*

**The real remaining piece — device-tiling / phase ALIGNMENT (the substantive subordination).**
Building the adapters surfaced the constraint: the figuration seats per device BLOCK, and a key may
only change at a block boundary (that is why today's `key_journey` is *derived from* the `D.modulate`
blocks). So the journey cannot merely *override* the keys — its **phase boundaries must become the
device-block boundaries**: the device walk must tile the surface *inside each phase* rather than
self-size, so a phase boundary (where a pivot fires and the key changes) is always a block seam. That
alignment is the genuine architectural change §4 names, and it carries the taste decisions (how many
devices per phase, which textures) — the right place to work *with* the operator. Everything upstream
of it (journey, keys, length, progression, pivot) is built and adapter-complete.

So: journey → keys + length + progression + pivot sites are all mechanical and DONE; the device
tiling must be re-pointed to fill phases (the architectural step). (The flag that once gated all of
this is retired — the spine is always-on wherever a journey is mined; §status.)

---

## 5 · Consolidation map — EXISTS vs NEW

> **Note (2026-12-07):** the Status column is the 2026-08-14 snapshot. The journey types, the
> itinerary/bar-budget planner (`src/planner/journey_planner.py`), the mine and the repeat checker
> have since landed on master, as have the elided pivot (`planner/harmonic_planner_seam.py`); the
> header and §8 record what is live.

| Piece | Owner session | Status |
|---|---|---|
| Quality draw = locally-complete | quality-layering | **LANDED** @0c4d6f20 (Phase A) |
| Planner owns dependency chords (`secondary_target`, `lowered_natural_pcs`) | quality-layering | designed (Phase B), **not started** |
| Elided pivot at key-area phase boundaries (`_apply_seam_applied_dominant`) | this session | **built, green, Bob-cleared**, uncommitted `s/elided-pivot` |
| Peer/second-voice rhythm grammar | peer-rhythm | Phase A+B green, uncommitted `s/prelude-rhythm` |
| Literal-repeat detection (#0207/#0298) | far-point | ready, holding ff `s/phase2-arc` |
| `develop_schedule` 2-bar state cap | (in master) | exists; alphabet one-dimensional |
| **Journey data types** (`HarmonicGoal`/`Phase`/`HarmonicJourney` + `validate_journey`) | this session | **BUILT**, `src/planner/journey_plan.py`, 9 tests, uncommitted |
| **max-2 repeat checker** (transpose-equivalent, both axes) | this session + far-point | **BUILT + wired**, `src/checker/repetition_invariant.py` + non-gating `bar_shape_repeat` warning; generalizes #0207 |
| **Itinerary vocabulary + bar-proportions** (mined) | this session | **mining in progress** -> `data/mined/preludes/prelude_journey.yaml` |
| **Itinerary planner** (layer 1) | this session | **NEW** (needs the mine) |
| **Bar-budget planner** (layer 2) | this session | **NEW** (needs the mine) |
| **Quality-to-goal driven by the itinerary** (layer 3 intent) | this session + quality-layering | **NEW** (re-points existing Phase B) |
| **Cell transformation vocabulary** (rhythm incl.) | this session + peer-rhythm | **NEW** (needs the mine) |

---

## 6 · The mining plan (NEW analysis, from the prelude slice of `canonical.db`)

Per `banalyser` house pattern (pure core + thin DB reader + counted exclusions + provenance).

**6.1/6.2 DONE** — `tools/research/mine_prelude_journey.py` → `data/mined/preludes/prelude_journey.yaml`
(96/96 preludes, 0 skipped). The measured alphabet:

- **Bar-proportion per station-type** (fraction of harmonic time; median_low / p10–p90):
  tonic **0.44** (0.35–0.55), predominant **0.26** (0.20–0.35), dominant **0.16** (0.10–0.26),
  other 0.10, tonicisation ~0.
- **Predominant is a first-class, budgeted station — bigger than the dominant**, and it is
  overwhelmingly the **subdominant** (IV 738 / iv 613 / II 478 / ii 399). The operator's "visit I,
  ii, V, **iv**" is the empirical shape: preludes dwell on iv/IV, not just tonic+dominant.
- **Bars-weighted key-area dwell** (the real excursions beyond I/V): i 0.25, I 0.19, V 0.14,
  v 0.10, **III 0.06, iv 0.05, IV 0.04, vi 0.04, VII 0.04, ii 0.03**. Chromatic areas negligible.
- **Size:** median 13 collapsed key-areas per prelude, ~2 bars each; common short backbones
  `I → V → I` (×5) and `I → V → ii → V → IV → V → I` (×2, = BWV 846).

Two findings that **shape layer 1**: (a) tonicization is captured by **`local_key` relabeling in the
key-area stream, not the `function=tonicisation` column** (~0%) — the itinerary must read areas, not
functions. (b) `tKeyArea` is fine-grained bar-by-bar tonicization; the planner's authored itinerary
is a **coarsening** — the mine gives the **alphabet** (which degrees, in what proportion) reliably,
but most long shapes are unique, so the planner **composes** from the alphabet, it does not replay a
mined shape.

**6.4 DONE** — quality-to-goal moves mined (see §1.3 "Mined steering policy"): applied dominants
are rare and IV-weighted, most tonicizations oblique (~13% explicit-V), predominant = subdominant
sevenths. Flags the elided pivot as ~5× over-aggressive.

**6.5 MEASURED 2026-09-21 (#0385) - the per-piece BAR-COUNT population, and why it is not drawn.**
`journey_planner._TOTAL_BARS_MIN/MAX` carried "the mine has size stats but not a per-piece
bar-count population yet (S6)". That blocker is FALSE: the `motion_preludes` slice's own 20
movements, resolved BY CATALOGUE against the rebuilt corpus (the staged `provenance.json` ids are
from a 2026-08-03 generation and no longer address the same music), give

    15 16 18 18 18 19 19 19 20 20 26 27 28 28 29 33 34 35 35 39

median_low **20**, mean **24.8**, p10 **18**, p90 **35**, and `MAX(tKeyArea.bar_hi)` agrees with
`MAX(vNoteStrict.bar)` on **20 of 20**. There is **no spine**: the commonest count is 18 and 19 at
**3/20** each, and 21-25 bars is a hole at **0/20** - the population is two clusters, 15-20 (10/20)
and 26-39 (10/20). The authored window 16-32 puts about 29% of its mass in that hole and never
reaches 33-39, which 5/20 of the slice occupies.

**The NEGATIVE result, and it is the one that matters:** substituting this population for the
window would change nothing about length. `plan_journey` is called from inside
`device_schedule_spine.spine_phase_keys`, which is already holding `total_bars` -
`schedule_key_journey` takes `body_bars` off the device walk and adds the appended close before
the journey exists - and every phase start is mapped `round((b - 1) * piece_total_bars /
journey.total_bars) + 1`. Only the ratios survive; the journey's total is the DENOMINATOR the
mined station proportions are rounded to, a mechanism parameter D018 does not reach. Drawing 39
instead of 32 does not make a prelude 39 bars long, it changes which bar a phase boundary rounds
to. The population is recorded here so the next reader does not re-mine it; it becomes the
LENGTH only when S4 wiring item 3 is built, and that is the item, not the window.

**Still to mine (3) — DE-PRIORITIZED by the §2 calibration:**
3. **Transformation vocabulary + ordering** — how a single germ is transformed across a real
   prelude. The calibration showed the lead's contour already varies (via harmony) and its rhythm is
   idiomatically uniform, so lead-transformation is a *low* priority; the harmonic journey is the fix.
   Mine this only if, after the journey lands, the ear still wants germ development. Feeds §3.

The planner composes one deterministic journey from this alphabet per seed
(`src/planner/journey_vocabulary.py` loader + `journey_planner.py`).

---

## 7 · Open questions, integration order, ownership

**Open (operator/ear):**
- Itinerary as prolongational skeleton (my reading) vs literal key-area sequence — confirm.
- Tonicization density at phase boundaries (ear-gated; `quality_layering.md` §5.2 already flags
  it, now itinerary-driven).

**Integration order (this session sequences):** far-point ff's #0207/#0298 to master first (its
`device_schedule_climax.py` refactor gives M008 headroom) → peer-rhythm rebases `s/prelude-rhythm`
→ this session's `pivot_seams` rebases. Then the spine is built on the settled master. All ear-
gated; no commit without operator approval.

**Ownership:** layer 1/2 + spine assembly = this session; layer 3 = quality-layering (design) +
this session (itinerary drive); rhythm layer = peer-rhythm; repeat-checker = far-point seed →
this session generalizes.

---

## 8 · Build log (autonomous, uncommitted, awaiting operator review)

Foundational, non-ear-gated pieces built ahead of the spine proper. Nothing committed; no
ear-gated texture change merged.

- **The max-2 repetition invariant is live and measuring.** `src/checker/repetition_invariant.py`
  (pure core: `contour_of` = transposition-invariant interval sequence; `repetition_faults` = per-
  voice run bound on both the rhythm profile and the contour). Wired into `check_piece` as a
  **non-gating `bar_shape_repeat` warning** (registered in `PIECE_WARNING_KINDS`, never an error).
  **Measured on seed 1000 (C prelude): output byte-for-byte unchanged — 20 errors, 777 notes, every
  score metric identical — and 4 new `bar_shape_repeat` warnings.** The complaint is now quantified
  on every compose without perturbing a note. 10 tests (8 pure + 2 through `check_piece`).
- **The journey data types are built.** `src/planner/journey_plan.py` — `HarmonicGoal` (degree,
  key, `tonicises`), `Phase` (goal, start_bar, bars), `HarmonicJourney` (home_key, phases), and
  `validate_journey` (non-empty; contiguous gap-free tiling from bar 1; opens and closes on the home
  tonic). 9 tests including the gap/overlap/endpoint rejections.
- **The journey mine landed (96/96, §6).** `tools/research/mine_prelude_journey.py` →
  `data/mined/preludes/prelude_journey.yaml`. Fixed a real emitter bug (sharp romans emitted
  unquoted broke the flow-mapping YAML) and re-mined. Loader `src/planner/journey_vocabulary.py`
  (validated, 6 tests).
- **The roman→goal resolver is built.** `src/planner/journey_goal_resolve.py` — a home-relative
  token + home key → `HarmonicGoal` (tonicising area vs functional station). Pure theory, 8 tests.
- **A v1 itinerary/bar-budget planner composes end-to-end.** `src/planner/journey_planner.py` —
  `plan_journey(vocabulary, seed, home_key)` draws a mode-matched corpus backbone, resolves goals
  (interior non-tonic tonicise), and allocates bars by the mined station proportions; deterministic,
  validated, 5 tests. Standalone — wires into nothing, changes no output. Concrete output, e.g.
  `C → G*(5b) → C`, `C → Am*(6b) → Em*(6b) → C` (`*` = tonicising area = pivot site). **Three taste
  choices are flagged in-file (T1 backbone draw, T2 which goals tonicise, T3 length + allocation) —
  the alphabet is mined, the composition policy is provisional and for the operator to shape.**
- **The repetition invariant was CALIBRATED and corrected (§2).** Rhythm axis dropped (corpus-
  refuted), scoped to lead-voice contour. Seed 1000 warnings 4 → 0 (the 4 were idiomatic uniform
  rhythm). **This proved the monotony is harmonic, not bar-shape — validating this whole spine.**
- **Both pipeline bridges are built (§4).** `as_key_journey(journey)` (`journey_plan.py`) → the
  `list[(bar, key)]` and `journey_to_progression(journey, rng)` (`journey_progression.py`) → the
  per-bar `body_roots`; the bar apportionment is a correct largest-remainder split.
  *(Superseded — the second bridge was never called and `journey_progression.py` was DELETED
  2026-09-14; `plan_phrased_body` derives the progression from the key journey instead, as the
  always-on bullet below already records. The first bridge is live.)*
- **The spine is WIRED end-to-end and ALWAYS-ON for the prelude (flag retired 2026-08-15).** The gate
  is `device_schedule_spine.has_journey_spine` — true iff the schedule_type ships a mined journey
  artifact (`data/mined/<schedule_type>/*_journey.yaml`); the prelude does (today
  `data/mined/motion_preludes/prelude_journey.yaml`). The invention, on the imitative Form, reads its
  own `data/mined/inventions/invention_journey.yaml` through `imitative.imitative_journey`, never
  through this gate (corrected 2026-12-07, as the gate's docstring was on 2026-09-15).
  `device_schedule_model.plan_spine`: it draws a planned journey and, via `spine_key_journey`, places
  the journey's phase keys across the piece by bar (scaled to the actual length), changing key at the
  covering block seam. `plan_phrased_body` then derives the progression from that key journey
  automatically, and the pivot fires at the fifth-up seams. **A schedule_type with no mined journey is
  byte-identical to the old walk** (historically measured flag-OFF, seed 1000: 777 notes / 20 errors,
  every metric unchanged; all tests green). The prelude, spine-on, **visits e.g. A minor at seed 1002**
  (its planned `C→Am→Em→C`), a non-dominant excursion the always-dominant walk never makes. **To hear
  it: compose any prelude — the spine is unconditional now.**
- **The journey now drives the block TILING too — every seed realizes its journey.** `tile` /
  `tiled_blocks` take `required_boundaries`; when the spine is on, the journey's scaled phase-boundary
  bars force a same-device block seam there (derived identically in `plan_spine` and `build_spans`,
  deterministically from the seed, so the two tilings stay in lock-step). **Measured flag-ON: seed
  1002 visits Am *and* Em (full `C→Am→Em→C`); seeds 1000/1005 now reach G — no longer stuck in C.**
  Flag-OFF (`required_boundaries` empty) is byte-identical (777/20), 127 device-schedule + touched
  tests green. So the end-to-end spine is complete behind the flag.
- **Two journey-composition modes, and the spine uses the better one.** `plan_journey(mode=...)`:
  `backbone` replays a mined shape (I->V->I-dominated); `alphabet` composes from the dwell alphabet
  so iv/vi/III visit at their measured rate (the mine's recommendation). The spine uses `alphabet`.
  **Measured harmonic movement (4-seed batch, avg distinct key areas): flag-OFF 1.25 → backbone 2.25
  → alphabet 3.0**, the alphabet run visiting C/Am/Dm/F/Em/G (submediant, supertonic, subdominant,
  mediant, dominant) — the varied harmony the corpus shows, versus the default's stuck-in-C. So the
  spine is quantified as effective at reducing the harmonic monotony *before* any ear.
- **The flag is PROMOTED — RULED always-on 2026-08-15** (retired; the data-driven `has_journey_spine`
  gate replaces it). **What is still the operator's (ear-gated):** whether it SOUNDS better; the
  texture taste inside a phase (how many devices, which); the per-phase progression *fill* quality
  (§1.3 quality-to-goal); the `backbone`-vs-`alphabet` T1 choice; and the pivot rate (§1.3, ~5× too
  aggressive). Held for audition.
- **Quality-to-goal mined (§6.4, §1.3):** applied dominants are rare and IV-weighted; ~87% of
  tonicizations are oblique — so the elided pivot (every seam) is ~5× too aggressive and should be
  gated to the mined ~1-in-5 rate (ear-gated, flagged).

**Next (needs the operator):** confirm the §7 framing and the three v1 taste choices; then wire the
planner into compose behind the device-schedule subordination (§4) — the first ear-gated step — and
mine transformation vocabulary (§3, item 3) and quality-to-goal moves (§6, item 4). All ear-gated;
held for review. Integration of the branch stack also waits for the morning greenlight.

## 9 · The arch prelude joins the spine (2026-11-16)

**The fault, by his ear:** published `011_Prelude_arch_C_Major_Harpsichord` (seed 1002) is "rather childish".
Read from its notes: 727 notes and not one sharp or flat; the right hand states one triad figure twice a
half-bar over plain diatonic triads; the figure trades hands every 3 bars; the only dissonance is the final
4-3.

**Root cause:** the §0 ruling ("there has to be a journey which is decided by the planner") was built for
`prelude`, never for `prelude_arch`. The arch was restored from the WTC 846 phase bank (vm_migration.md
S5.6b) with "Single home key (v1)": `journey_labels` returns the tonic, every span sounds in the home key,
and its harmony is a fixed degree list (HEAD I-ii-V-I, SPIN the circle 4-7-3-6-2 tiled for about 24 bars,
the two pedals). It passes the grid none of the prelude's harmony: no `pivot_seams`, no drawn `quality`, so
every chord is a plain diatonic triad. Bach's preludes (`data/mined/preludes/prelude_journey.yaml`, 95
movements): 92 change key area, median 6 areas of 6 bars; 3 stay on the tonic. 846 itself, the arch's
model, goes to G and touches D minor and A minor before its dominant pedal.

**The design.** The arch keeps its FORM -- HEAD, the descending-fifths SPIN, the dominant and tonic pedals,
the broken-chord fabric, the hand trade -- and takes the prelude's journey and harmony:
1. **The key journey** (`PreludeArchModel.plan_spine`, then `build_spans`): `plan_journey` over the
   `preludes` slice's mined alphabet (mode `alphabet`, the prelude's), drawn at plan time. Its INTERIOR
   (between the opening and the closing tonic) is laid on the SPIN only, scaled onto the spin's owner
   turns: each turn sounds in the key the journey holds at its scaled start. HEAD, GATHER and PEDAL stay
   home. A key that falls between two turn starts is not realised (the prelude's block-alignment limit).
   The cadence plan is the default spine's, unchanged.
2. **The circle in each key**: one circle of 4-7-3-6-2 runs on through the whole spin, each bar's degree
   read in its turn's key. The circle is the arch's own declared device; the journey only transposes it.
3. **The key changes**: each ARRIVAL opens on its own tonic (`phase_bank_journey.spin_progressions`) after
   its own applied dominant, planned on the bar before it (`arrival_dominants` -> the grid's `secondaries`,
   no cadence); the last spin bar before a foreign-key GATHER takes V of home. Measured first with the
   prelude's `pivot_seams` and a tonic-withheld circle in every key: seed 1002's C -> A minor -> C sounded
   12 accidentals in 704 notes and no G#, because `pivot_seams` voices only a fifth-up seam and a circle that
   withholds tonic and dominant states no key (A minor's is C major's white notes).
4. **Chord quality**: `quality=quality_context(seed)`, the mined draw the prelude takes: each diatonic
   slot draws its triad or its diatonic seventh. The draw never alters a chord's root or fifth, so a
   held pedal stays a chord tone.

**What it does not address:** the drawn cell is a three-note triad shape, so over a seventh chord the
figure may not sound the seventh; the hand trade every 3 bars is his ear-tuning (2026-08-19) and stays.

**Prediction** (four seeds, two major and two minor): every piece 0 checker ERRORs; each visits at least
two keys besides home in its spin (traced `L2p Phase SPIN ... in <key>`); each has accidentals; seventh
chords drawn. Measured below.

**Measured** (one compose at a time, `s/prelude-arch-harmony` output `arch_j/`):

| Piece | Journey | ERRORs | Accidentals | Half-bars spelling a seventh |
|---|---|---|---|---|
| C/1002 | C, Am@5, C@32 | 0 | 8 | 21 of 75 (published 011: 10, 0 accidentals) |
| C/1000 | C, G@5, Em@13, C@31 | 0 | 53 | 11 of 73 |
| Am/1001 | Am, Em@5, Am@31 | 0 | 71 | 20 of 55 |
| Dm/1003 | Dm, Am@5, F@8, Gm@17, F@23, Dm@30 | 0 | 74 | 12 of 71 |

The prediction held but for its key count: C/1002 and Am/1001 visit one key besides home, because their
mined journeys draw one area twice (C, Am, Am, C). Bob read C/1002 and Dm/1003 blind.
- **C/1002:** no BLOCKER; still "a schoolroom exercise": its one excursion leaves the harmony circling C.
- **Dm/1003:** "naive, not childish", the harmony now has colour (the G minor digression, the augmented
  chords). One **BLOCKER** (medium confidence): bar 4, beat 1.5, the bass C3 under the planned V/v (E major),
  leapt into from E2 and out to E3; the checker raises nothing. **Root, measured** (the peer solve wrapped at
  bar 4, no source changed): the solve read the figure as WRITTEN -- G4, Bb4, Bb3 -- while it sounds G#4, B4, E5,
  because a slot's raise is applied after the lines are planned and the second voice's per-onset reads
  (`SpunOnset.fig_midi`, `rub_pcs`) took the natural pitches. Against Bb4 the C3 is no semitone, so its `rub` went
  uncharged and C3 was the exact optimum; with C removed the solve took F2. **Fix** (shared with `prelude`): those
  reads take the figure as it sounds (`spun_vertical.sounding_figure`, figure_memory.md S6). Recomposed one at a
  time, 0 ERRORs each: arch Dm/1003 (bar 4 now E2-F2-E2, a neighbour under V of A minor; 2 of 513 notes moved),
  arch C/1002 (unchanged, 0 of 703), prelude Dm/1003 and C/1000 (no before-compose: their movement is not
  measured).
- **Both, the cause of what is left of "naive"** (FLAWs, recurring): the figure is RE-SEATED as a block on every
  chord, so its top note seesaws a fifth to a seventh each half-bar and nothing is voice-led from chord to
  chord; two chords a bar like clockwork; static pedals; a bare two-voice close. These are the figure and
  realizer layers, not the harmony.

