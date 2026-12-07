# Two-voice dialogue texture: grounding targets (spun_dialogue)

Grounding target for the genuine two-voice dialogue texture (the `spun_dialogue` figure family,
`src/realizer/spun_dialogue.py`, live in the device-schedule spin policy and the prelude arch; the
old BaroqueGrammar figure engine that first motivated it has been excised). Originally the
"figures → real music" rework (operator directive 2026-07-13).
Every number below is measured from real Bach — the 2-part inventions BWV 772–786 in
`corpus/bach.db`, via `analysis/corpus_reader.py` (now `src/analysis/io/corpus_reader.py`) — by a 9-agent analysis
(`workflows/scripts/ground-grammar-rework-*.js`). These are the falsifiable targets the
rework is judged against; **do not invent or drift from them** (operator: no fabricated
benchmarks). Where the corpus disagrees with an earlier assumption, the corpus wins.

The engine's defect (Bob): every material figure (STATE/SPIN/SWAP/RESTATE/TRANSIT) renders as
ONE texture — a ~16-note/bar figure over a ~2-note/bar held-chord-tone support (ratio ~8:1),
a soloist over an inert drone; SWAP only flips which hand runs. Real two-voice Bach is a
**dialogue of near-equal peers**. The fix is grounded below and is judged by the operator's ear.

## 1. The measured targets (real Bach, 2-part inventions)

Analysable set: the 7–8 inventions stored as two separate MIDI tracks (4 minor: D/E/F/A minor,
+ majors C/D/G/B♭). B♭/B-minor priority piece merged to one track → excluded from per-voice work.

**Density / drone (the single most corrective fact).**
- Two voices near-EQUAL onset density: per-voice ratio **1.06–1.09**, never > 1.15. The engine's
  ~8:1 is the defect. Target support:lead note-density ratio **1.0** (floor 0.85).
- Each voice ~**9–14 onsets/bar** in a 4/4 bar (composite ~18–27), each filling **0.68–0.92** of
  the 16th grid. A-minor No.13: 12.0 vs 10.5 notes/bar.
- Note-value mix PER VOICE: ~**60% 16th, ~25% 8th, ~5–8% quarter**, whole/half essentially only
  at the final chord. Each voice is a real melodic line — NOT solid 16ths, NOT a held chord-tone.
  Drop 32nds (1/16 grid ruling); redistribute into 16ths/8ths.

**Interlock (how the two voices share the grid).**
- Composite coverage ≥ **95%** (minor 97–100%): when one voice holds longer than a 16th, the
  other MUST attack the intervening 16ths. The composite is near-continuous though neither voice
  runs solid 16ths.
- Interlock rate **45–55%** (corpus 48%): ~half of composite attacks are single-voice fills, half
  simultaneous. Not pure alternation (100%), not homorhythm (0%).
- Default building block = the **carrier-swap cell**: one voice holds an 8th across two 16ths
  while the other attacks the off-16th. 76% of single-voice fills are exactly this one-16th swap.
- Hold cap: no voice sustains-while-the-other-moves for more than ~**4 sixteenths (one beat)**
  mid-piece. The ONLY sanctioned whole-note hold is the FINAL cadential tonic.

**Peer-ness / imitation (both voices carry the subject).**
- Follower/leader subject-head recurrence **0.64–0.82** — the second voice states the subject
  repeatedly, it is NOT an accompanist. Floor: over the piece the peer must contain the
  subject-head contour EXACTLY (octave-transposed) ≥ 2–3× AND its melodic shape ≥ 8× (K=6). Never 0.
- Opening, two corpus-grounded patterns: (a) **CANONIC** — 2-bar solo subject in voice 1, then
  voice 2 enters with the SAME subject an **octave below (−12 st)** [or −17 st = answer on the
  dominant]. Matches C/D minor + both majors; the clearest "peer" signal. (b) **CLOSE/INVERTIBLE**
  — both voices from bar 1, the 2nd entering within one 16th, register-inverted. This is the
  A-minor invention (No.13) itself. For the A-minor target the canonic 2-bar/octave opening is
  the safest, clearest choice; the close opening is the authentic alternative.

**Register / crossing.**
- Seat the peer ~**18 st (octave + 3rd/4th)** below the lead; running gap p25–p75 = **14–24 st**.
- Voices **seldom cross** (~0.13% of samples, only ever within a 3rd). Register order (who's on
  top) is STABLE; what alternates is **who is busier** (the carrier) ~every 3 bars (0.31 swaps/bar).
  → carrier-swap = leadership of MOTION alternates; the register layout does not invert moment-to-moment.
- Harmony hugs (3rds/6ths/5ths/8ves = ~⅔ of attacks) but the SPACING spreads (≈1.5 octaves): do
  not voice the peer in close 3rds/6ths under the lead.

**Currency shape → the cadence figures.**
- Prevailing currency = the **16th** throughout; do NOT globally accelerate approaching the close.
- **LIQUIDATE (final cadence) = a two-stage COLLAPSE, not diminution.** Penultimate bar: keep ONE
  voice running 16ths (80–100%) while the OTHER thins to longer notes (0–50% 16ths) — a ~40-point
  density split so drive holds to the last downbeat. Final bar: BOTH crash onto a sustained tonic
  (whole note; 16th% falls to ~20%, notes/bar roughly halve). A-minor model = No.13: pure 16ths,
  maximal 100/0 split at the penult, whole-note tonic, NO 32nds.
- **INTENSIFY** ≠ global acceleration. A 32nd cadential flourish is idiomatic but RARE (~1 in 6–7),
  applied to ONE voice for the last ~2 bars (model No.9 Fm). Keep mid-piece at the 16th.

**Harmony (replaces the 2-template thinness).**
- ~**7 distinct chord roots per 8-bar window** (floor 5, ceiling 10); ~10 across a piece. Any 8-bar
  span reusing only 3–4 roots (an I-ii-V-I template, or one descending-fifths cycle) is below floor.
- Harmonic rhythm ~**1.5–1.8 chords/bar** (the half-bar is the unit); adaptive — slower at phrase
  openings, up to ~3/bar in sequences and at cadences. A constant harmonic rhythm is itself a tell.
- Root-motion mix: **descending-5th only ~22%** of moves; thirds ~31% + steps ~19% together
  OUTWEIGH fifths. Bound descending-fifth chains to **2–4 links** (median is a single V–I); a global
  descending-fifths skeleton is the single biggest divergence from real Bach — remove it.
- Minor palette by frequency: i 18%, V 15%, iv 13%, ii 12%, III 11%, VII 9%, VI 8% + applied
  dominants (~2–3 chromatic roots/piece); the **diminished/leading-tone family is ~1 chord in 5**
  in minor. The current engine emits none — a concrete missing-vocabulary item.

## 2. Architecture (each goal reuses existing machinery — map-confirmed)

> **Note (2026-12-07):** this section records the 2026-07-13 plan against the excised figure engine;
> `figuration_spun_support.spin_bar_support`/`_support_pos`, `_line_roles`, `resolve_key`, `size_phases`,
> `CADENCE_RESERVE_BARS`, `progression_cycle` and `RoundedBinaryMinor` left with it. Current: the peer
> line is `src/realizer/spun_dialogue.py` (its rhythm grammar `src/common/peer_grammar.py`), driven by
> the device-schedule Form (`src/composition_model/device_schedule_model.py`).

- **G2 dialogue (the core).** The drone lives in `figuration_spun_support.spin_bar_support`/`_support_pos`
  (one held chord tone per strong beat). Replace with a moving PEER line derived from the same
  `GestureCell`: complementary interlock (fill the 16ths the lead leaves; carrier-swap cell) hitting
  density ratio ~1.0, coverage ≥95%, interlock ~48%, hold-cap 4×16th; + imitation (canonic entry at
  a bar lag / octave) for STATE/RESTATE. Reuse `_line_roles` (register frame, keeps order stable),
  `voice_base_pos`, `spell_and_emit`, `_nearest_chord_tone`, `strong_beat_onsets_in_range`. New
  risk to guard: a MOVING peer can make parallel perfects / crossings the held drone structurally
  avoided (D013/L004) — add a voice-leading guard; `assert_in_range` is a hard net (reserve reach).
  Determinism (A005): all shape is a pure function of cell+grid; no render-time RNG.
- **G1 distinct texture per figure.** Data-driven, not an if/figure chain (A001): thread a `texture`
  phase-param (like `stations`/`lead_role`) so STATE/RESTATE = imitative statement, SPIN =
  fortspinnung run, SWAP = carrier-swap, TRANSIT = directed drive; INTENSIFY / LIQUIDATE = new
  bodies (currency transforms, not new figure sources). Every unimplemented figure already throws
  loudly (done: located guard + falsifiable test).
- **G3 harmony.** Modulation axis (`resolve_key`, home→away→home) stays untouched; enrich the
  per-bar DEGREE progression inside a span. Replace `_tiled` (naive modulo) with
  `progression_planner.plan_figuration_progression(bars, cycle)` + a per-figure cycle from the
  existing `GAIT_PROGRESSION_CYCLES` (5 vetted cycles), threaded as a `progression_cycle` param.
  Applied dominants / 7ths already build in `_resolve_chord` (secondary_target) — feed them from
  span interiors. NOTE: `plan_figuration_progression` forces final=1/penult=5 — need a
  dominant-ending variant for the away strain (→ HC) and the retransition.
- **G4 real cadences.** The render layer already stamps a full cadence in ANY key
  (`_cadence_bar_protos`, `render_cadence`, `_render_cadences`). `PeriodicModel.plan_spine` is the
  TESTED precedent: mint `build_cadence_spec(bar=medial, slot=DOUBLE_BAR, local_key=away_pole)` +
  final PAC, with an invariant `medial.local_key==away`. Un-elide the medial (give it real bars,
  `CADENCE_RESERVE_BARS`), subtract ALL reserved cadence bars from `body_end`, scope
  `continuous_flow:false` to the rounded genre only. Retransition dominant STAND = enable
  `_apply_seam_tonicisation(tonicise_key_seams=True)` (re-keys the last away bar to home's V,
  raising the leading tone = the E-major dominant in Am — a home HC grid seam, NOT a key change).
  [2026-09-15: that pass was deleted with no caller left — re-keying `local_key` threw a spelling
  clash; a rebuild would take the clash-free `pivot_seams` / `_apply_seam_applied_dominant` route.]
  Add a falsifiable invariant (mirror `validate_periodic_invariants`).
- **G5 proportion (4/18/8).** Root cause: all three absorbers (spin/swap/spinB) live in away1;
  HOME is 100% fixed (12 bars constant), away swallows 100% of growth. Fix via the UNUSED
  `Phase.weight` field → a weighted split in `size_phases` (principled), and/or keep the opening
  spin in home. Keep the sizer pure (A005).

## 3. Build order (each stage ends auditable; operator ear per stage)

1. **Dialogue texture** — the peer voice (complementary interlock + hold-cap + density parity),
   wired into RoundedBinaryMinor with the CURRENT sentence/harmony/sizing. First audition: isolates
   Bob's core critique (drone → dialogue) before enrichment. [THE big change]
2. **Imitation opening + peer subject-floor** — canonic STATE entry; both voices state the subject
   (recurrence floor). Per-figure texture params (STATE/SPIN/SWAP/RESTATE/TRANSIT distinct).
3. **INTENSIFY + LIQUIDATE** — the two-stage cadential collapse (LIQUIDATE) and the rare one-voice
   32nd flourish (INTENSIFY), wired into the sentence.
4. **Harmony** — per-figure progression cycles + applied dominants + diminished vocabulary; bound
   descending-fifths; ~7 roots / 8 bars.
5. **Real cadences** — medial authentic in the away key; retransition dominant stand; invariants.
6. **Proportion** — weighted sizer; rebalance home/away.
7. **Tests green + pipeline + Bob→Chaz + audition** (Am, seed ≥1000). No commit without approval.
