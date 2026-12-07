# Consort hand binding and per-voice humanisation (flute + harpsichord)

**Status:** built 2026-09-15 on the operator's ruling of that day (branch `s/consort-flute-harpsichord`).
**Ruling:** the three-voice sinfonia through `wind_trio` (flute, bass recorder, bassoon) is mushy -- three
winds blend. Build "a consort with varied tonality": harpsichord and flute, with per-voice humanisation (the
flute phrased as a flute, the harpsichord as a harpsichord). The sinfonia genre's default consort is NOT
changed; the ear decides that.

## 1. The formation

Bach's flute sonatas with obbligato harpsichord (BWV 1030, 1032): the flute on top, the harpsichord's right hand
a second upper or inner line, its left hand the bass. `register_authority.md` §6 (the 2026-08-27 ensemble audit)
already found the body-topology model fits this "exactly": flute-vs-right-hand crossing is free (distinct
bodies), right-hand-vs-left-hand is strict (one body), and the voice:actuator binding is static. It was
unconstructible at the scoring layer only: the builders were all-keyboard or all-monophonic, the consort row
had no actuator field, and humanisation asserted one profile. *(K1 of the parts core, `nvoice_parts.md`: the
consort names the formation `obbligato_1` -- the flute its own body `player_1`, both hands `band: own` parts
on the body `keyboard` -- and ONE builder, `scoring_from_formation`, scores it like every other consort.)*

## 2. Hand binding (compose side)

- **Data.** Every consort names its `formation:` and every row its `part:`; a row on a multi-actuator
  instrument names its `actuator:` -- one hand (`{index: 1, part: rh, instrument: harpsichord, actuator:
  right_hand, ...}`); a HAND-FREE part (KB3.1, a `band: body` part only) names two or more as `actuators:
  [right_hand, left_hand]` and rides their union. `ConsortVoice.actuators` carries it and the `FormationBinding`
  (`PartBinding.actuators`,
  `common.domain_formation_binding`) hands it to the planner. It is compose data (which hand = which compass), so the
  A005 split still holds: the binding carries no render field.
- **Refused at load** (`mix.consort_actuators.validate_consort_actuators`), each naming the fix: an actuator
  the instrument does not declare; a single-actuator instrument given an `actuator`; a multi-actuator
  instrument given none (the old one-keyboard form, a keyboard consort naming no hand, is RETIRED: the
  keyboard consorts seat the foundation part on `left_hand` and every other part on `right_hand`); one hand
  held by two `band: own` parts (a hand held for the whole piece plays one line). `band: body` parts -- a
  keyboard's wandering hands -- share their seating hand. An explicit `actuator: null` is refused too: omit
  the key. A hand LIST (KB3.1) is refused with both keys set, with fewer than two names, null or empty, with a
  repeated or undeclared name, on a single-actuator instrument, on a `band: own` part (a held hand is one hand), and
  where its hands' capability fields differ (`driver_capability._union_block`).
- **Scoring** (`driver_scoring.scoring_from_formation`, the one builder since K1). Each part is
  `driver_capability.part_instrument(stem, actuators, body, planning_body)`: the actuator its row names (name
  `<stem>_rh`/`_lh`, or the stem for a single-actuator instrument), `body` = the formation's body id
  (`keyboard`, `player_1`), and `planning_body` = `<body>/<actuator>` for a `band: own` part on a multi-part
  body (§9), else empty. (The rank preferences it once took from `voice_layout.dense` were deleted, with the
  module and `Scoring.preferences`, at the parts core's K12: no reader.)
- **One keyboard keeps its checks.** Every one-keyboard check keys on `Instrument.body`, and the two hands
  share it: the compass union (#0074), the planning-band union (#0079), the shared-body crossing and unison
  scope (#0103), `body_can_hold`'s reach model, and the engraving policy decided by the body set. None of
  those mechanisms changes.
- **The subject draw's register gate** (`subject_source_register_admits`) scores the consort's own formation
  binding through `scoring_from_formation`. It once re-derived the scoring from `brief.instrumentation` stems,
  which cannot score a hand; for every stem-only consort the two agree, so the draw is unchanged.

## 3. Per-voice humanisation

- **The effective spec** (`driver_scoring._effective_humanise_profile`): the consort's per-voice `profile`
  is the humanise INSTRUMENT, the caller's `--humanise` supplies only the STYLE (ruling 2026-08-24, unchanged).
  When every voice shares one profile the result is the one `instrument/style` string, exactly as before; when
  voices differ it is a voice-indexed tuple. A tuple always holds two or more distinct specs (the normal form),
  so the single-profile case can only travel the historic string path.
- **The sidecar** keeps `"profile": "<instrument>/<style>"` for a single profile and writes a per-voice list
  otherwise; the replay loads one profile per voice.
- **The engine** (`humanisation.voice_profiles`) takes one profile or a voice -> profile mapping. Voices are
  grouped by equal profile. The analysis contexts are built once over the whole ensemble (they read no
  profile). Timing and articulation run over the whole ensemble once per group and each note takes its own
  group's result -- a note's timing and gate depend only on its own context, its own voice and its profile.
  The dynamics window is fitted per group: the window is the instrument's, and the existing single mapping
  over all voices preserved the balance between voices of ONE instrument, which a group still does. Balance
  across different instruments belongs to the consort's `level_db` seats and duck depth (render_mix.md §4.4).
- **One ensemble, one tempo.** The rubato arch and the final ritardando are tempo terms: cumulative, keyed to
  phrase position and to the piece's end, independent of the voice. Two voices on two tempo arches would
  drift apart at every cadence, so a consort's profiles must agree on every `rubato_*` field and on whether
  timing is enabled; a disagreement throws naming the profiles and fields. The player terms -- agogic lean,
  melodic lead, motor, notes inegales -- stay per voice. Measured: `flute_concert` and `harpsichord` agree under
  both shipped styles (baroque: accel 1.10, decel 0.74, peak 0.4, cadence 0.85, final 0.75 over 4.0;
  cantabile: 1.10, 0.80, 0.4, 0.84, 0.75 over 4.0).
- **No RNG exists in the pass.** The drift and touch models are unbuilt (`humanisation/__init__.py`), so there
  is no random stream to preserve. A single-profile consort is one group holding every voice: the stages run
  with the same arguments in the same order as before, so its `.human.mid` is byte-identical.

## 4. The consort

`data/consorts/flute_harpsichord.yaml`: voice 0 `flute_concert`, voice 1 the harpsichord's right hand, voice 2
its left hand; each voice's profile and mix its own instrument's; `balance.duck.default_fill: 1.0`.

## 5. What the goal needs that this does not build

1. **The register seat of a statically bound hand -- BUILT 2026-09-16 on the operator's ruling; see §9.** As
   first written: the weave's episode and stretto seats and its dwell tone read
   `Scoring.voice_planning_band`, which the shared body unioned to [41, 84], centre 62, for BOTH hands.
   Whether a statically bound hand plans in its own tessitura was a register-authority decision (§6.8), not a
   scoring one; see the prediction in §6 and the result in §9.
2. **Engraving.** Two bodies select one staff per voice: flute, right hand and left hand on three unbraced
   staves, not a flute staff over a braced harpsichord. *(Built 2026-09-20, #0401: the writers brace each
   run of voices on one body (`output.staff_layout.body_runs`), so the harpsichord's two staves are braced
   under the flute's.)*
3. **Canon.** `canon_compass` reads the binding's `single_line_stems` (`FormationBinding.single_line_stems`,
   since the parts core's K12, nvoice_parts.md S10.6 item 158) through `voice_compasses`, which refuses a
   keyboard stem, so a canon through a hand-bound consort refuses loudly. Canon code was out of scope.
   *(Since 2026-11-23, commit b63d36b1f: `canon_compass.notional_compass` scores the consort's own binding
   through `driver_scoring.scoring_from_formation`, so a hand-bound consort gates in its scored per-hand
   compass, and `voice_compasses` no longer sits on the canon path.)*
4. **A `body:` override** for two copies of one instrument (register_authority.md §6.8) is not built.
   *(K1: the formation states every part's body, so two copies of one instrument are two bodies, `player_1`
   and `player_2`; `Instrument.body` is the formation's body id, never the instrument stem.)*

## 6. Predictions (written before the one confirming compose)

- **P1, byte identity.** `invention`, C, seed 1000, through its default `harpsichord` consort: `.note`, `.mid`
  and `.human.mid` identical to master.
- **P2, scoring.** Voice 0 `flute_concert` [60, 91], its own body, planning band [60, 91], apex 85. Voice 1
  `harpsichord_rh` [53, 89] and voice 2 `harpsichord_lh` [29, 65], body `harpsichord`; both voices'
  compass (29, 89) and planning band (41, 84), centre 62; apexes 78 and 60. The imitative compass-overlap gate
  (7 semitones) passes: flute/right hand 29, right hand/left hand 12.
- **P3, the sinfonia** (`--subject prize_C_1010_13 --consort flute_harpsichord`, seed 1000, C). The weave
  assembles: its gate reads counterpoint and compass, never bodies, and the union compass admits every seat
  the trio's did. The CHECKER is predicted to report `voice_crossing` errors on the harpsichord pair (1, 2)
  inside the episode and stretto spans. The deployed episode weaves voices (0, 2) over a voice-1 dwell
  (`weaver_episode`); the bass cells seat nearest the union centre 62, and `dwell_candidates`, with no
  previous dwell, takes the LOWEST consonant tone of the right hand's union band -- about G2 in C -- so the right
  hand holds under the left, and a shared-body crossing is an error (L004, #0103). Entry spans are
  crossing-exempt and stay clean. If this holds, E010 stops the audition: no render and no delivery.
- **P4, humanisation** (observable only if P3 is wrong). Voice 0 velocities spread inside the flute window
  [44, 108]; voices 1 and 2 stay inside the harpsichord window [62, 74]; co-onset attacks share one rubato arch.

## 7. Outcomes (the one confirming compose each, 2026-09-15)

- **P1 held.** `invention` C/1000 through `harpsichord`: `.note`, `.mid` and `.human.mid` byte-identical
  to the main checkout. The scoring of every shipped consort that binds no hand equals the pre-change
  dispatch (`tests/consort_hand_binding_test.py`).
- **P2 held** (compass and planning band asserted by the same test; the compass-overlap gate passed).
- **P3: the mechanism held; the severity did not.** The weave assembled with no refusal. The checker
  reported exactly the predicted defect -- six `voice_crossing` and one `voice_unison` on the harpsichord
  pair, in the episode spans (bars 5-6, 8-9, 11-13, 20-23, 25-27): the right hand holds F2/G2/A2 dwells
  under left-hand cells at E4-G4. They are **warnings, not errors**: `voice_crossing` and `voice_unison`
  were demoted to `PIECE_WARNING_KINDS` by the operator ruling of 2026-08-28 (Bach crosses hands). The
  prediction read `piece_checker_crossing`'s module docstring, which still said ERROR; that docstring
  is corrected. So E010 passes (0 errors) and the defect is carried as warnings and as a finding (#0400).
- **P4 held.** In the `.human.mid` the flute's velocities span 59-101; the two hands 56-79 (their group
  window [62, 74] widened only by the mix's duck trim and staccato boost); co-onset attacks agree to a
  few ticks on average (the melodic lead puts the flute slightly early), one tempo arch.
- **Engraving** as §5 said: two bodies, one staff per voice.

## 8. Audition, checkpoint and balance (2026-09-15)

**Operator verdict** on the first render: "the flute is drowned out by the harpsichord". Rulings the same
day: "flute can't duck here" -- build a per-voice duck exemption, for this consort only; and "-5dB seems like a
lot in any case, maybe -3dB is enough?" -- this consort's duck became -3.0, replacing the -5.0 first guess
(render_mix_model.md, "first-guess and await an operator audition") that every consort copied and nobody
auditioned.

**Superseded 2026-09-18**, on the same complaint heard in the harpsichord renders ("the follow hand ducks
too much"). The depth is now a HOUSE value for every consort (`data/humanisation/balance.yaml`) and no
consort authors it; and the duck is a depth below the LEADING voice rather than an absolute level the
voice's seat is added to (render_mix.md §4.3). For THIS consort that means the hands no longer take the
duck on top of their accompaniment seat: already twice the house depth behind the flute, they
sit at their seat and their ride goes flat. The extra -3.0 they used to stack, landing them at -9.0 /
-12.0, was the over-ducking the ruling removes.

**Second change, 2026-09-18, NOT re-auditioned.** The global left-hand seat went to unity the same day
(the duck follows the carrier now and carries the hand balance itself), so this consort's hands derive
as **-6.0 / -6.0** rather than -6.0 / -9.0: the left hand comes up 3 dB against the flute. The -6/-9 pair
was ear-approved as a whole on 2026-09-16, so this needs his ear before it is trusted. The lever if it
is wrong is a per-voice `duck_depth_db`, not the global seat.

**Bob (isolated; fed only the `.note` and the rubric).** *Verdict: not fit.* In his order: (1) it goes nowhere --
one cadence in 28 bars and not one accidental; the self-returning subject is stated seven times on G (bars 1-4,
7, 23, 24), elsewhere only on D and A; seven two-bar episodes are the same falling-third staircase (bars 5-6
and 20-21 note for note in the top line). (2) Voices merge: upper-voice unisons in bars 2, 7, 15, 16, 24, 25,
26 (the counter-line's octave drop lands inside the subject's register); lower-voice merges in bars 8, 13,
22, 23; no bass for half a bar in bars 5 and 17-18. (3) Nobody listens: all three voices run semiquavers
together in the subject bars and the episode's middle line copies the top's rhythm; only bar 19 is a real
exchange. He also found each track jumping two or three octaves between blocks (track 1 F2 to B4 into bar 23),
so no track sings as one line -- he judged by sounding register, not by track -- a top-voice climax (F6, bar 10)
reached by a 27-semitone leap, a 32nd-note E4 in bar 12, and a final tonic smeared under the flute's trill.
He names the tonal treadmill the binding fault: fixing only the merged voices leaves a clean, aimless loop.
(The author's own inline read, written before this arrived, found the same register faults and is superseded.)

**Chaz.**
- Treadmill (no accidentals, subject on G seven times, identical episodes). Not this change: at the time of this
  read the woven surface transported the certified triple by a diatonic level inside the home scale, so the
  planned journey C-G-Dm-C sounded without a raised degree; the entry levels and the episode sequence models
  come from `weave.weaver` / `weaver_episode`. The approved trio anchor has the same subject levels, the same
  episode shape and no accidentals. **Since 2026-09-21 (#0411) each block is realised in its STATION KEY** --
  a real transposition to the key the plan's grid sounds at that onset (`weave.weave_station_key`,
  `weaver_algorithm.md` sec 2.5) -- so a non-home station now sounds its own scale. The episode SHAPE and the
  literal recapitulation are untouched by that change.
- Upper-voice unisons in bars 7, 16, 24 and the bar-2 unison: weave material, identical in the trio anchor.
  The 32nd E4 (bar 12): the wind breath pass (`playability.breath`) on the flute, also in the trio (bar 26).
- Lower-voice merges, the middle track jumping octaves, no bass under bars 5 and 17-18: consort-induced -- see
  the next item.
- Middle line under the bass and over the flute; bass in the alto. Cause: both hands plan in the keyboard's
  union band [41, 84], centre 62 (`Scoring.voice_planning_band`, grouped by body). `weave_episode._seat` seats
  the bass cells at centre 62; `weave_dwell.dwell_candidates` takes the lowest consonant tone of the band with
  no previous dwell, then the nearest to the last, anywhere in [41, 84]; `weave_stretto.stretto_notes` seats its
  lead at centre 62. Consort-induced: the trio anchor (same subject and seed) keeps the dwell at B3-D4 and the
  bass at B2-G3 in those bars. Finding #0400.
- Top line under the middle in bar 3. Cause: the right hand's entry seats to its apex 78 (`seat_to_apex`), an
  octave above the trio's bass recorder (apex 71), so the flute's descending counter-subject falls under it.
  Consort-induced (#0400).
- The tangle in bars 7 and 24, the low grind in bar 23 and the flute's leaps into bars 10 and 16 are in the
  approved trio anchor too (identical pitches in bars 7, 23, 24; leaps of 18 and 13 semitones there): weave
  material, the leaps widened here by the lower seat of the flute's preceding episode cells.

**Fitness:** not fit for audition -- Bob's register faults, the operator's balance verdict, and the temperament
reading below. The first render was delivered labelled as a timbre reference only.

**Balance, measured.** Per-voice stems rendered from the same `.human.mid` through `flute_harpsichord` (reverb
on, as the full render; not normalised):

| stem | peak dBFS | LUFS-I | RMS over sounding blocks | crest |
|---|---|---|---|---|
| flute | -24.9 | -37.3 | -40.3 | 15.4 |
| harpsichord right hand | -14.3 | -29.7 | -35.1 | 20.8 |
| harpsichord left hand (seat -3 dB) | -17.2 | -30.5 | -35.1 | 17.9 |

- **Normalisation is not the cause.** `reaper_render._normalize_flac` applies ONE integrated-loudness (LUFS-I,
  BS.1770-4) gain to the finished stereo file -- after every track's plugin, VOLPAN seat and volume envelope and
  the reverb bus -- clamped to a -0.5 dBFS peak: +4.2 dB on this piece. No track is normalised (the generated
  project has VOLPAN 1.0 / 1.0 / 0.708 and no render-normalise token). It measures the right quantity at the
  right point for its purpose, one level for the whole render that keeps the seats. Per-track peak matching
  would have lifted the flute 10.6 dB against the right hand (ending about 3 dB above it); per-track loudness
  matching would have made all three equal and erased the seats.
- **Cause 1, uncalibrated sources.** The flute is 7.6 dB under the right hand, 6.8 dB under the left, about
  10 dB under the two summed. `level_db` 0 is each sampler's raw output, and the VPO flute is a CC1 sampler
  left at its default CC1 64 (`gain_cc1=29`: half its CC1 gain) because a target-less compose writes no dynamic
  stream -- the render needed `--allow-flat-dynamics`, which `reaper_render` reserves for velocity instruments.
- **Cause 2, two keyboards.** Each hand renders as a full 8'+4' harpsichord track: two instruments' worth of
  sound against one flute.
- **Cause 3, the duck turns only the flute down.** The flute is ducked 64% of its time (lead 26%, the rest
  rest-followed notes). With no target the CC7 ride is never written (`exordium_buildmid`, gated on
  `target is not None`), so the -5 dB never reached this render; but a ducked flute note loses its lead
  velocity boost and takes the -6 trim (mean velocity 69 against 87) and is 1.6 dB quieter than in lead spans,
  while the velocity-deaf harpsichord stems do not change (-35.8 / -35.0 dBFS in the flute's lead / ducked
  spans).
- **Built:** the per-voice exemption (`duck: false`, render_mix.md §4.1) and, in this consort, the flute
  exempt and the hands' duck at -3.0. **[2026-09-16]** No longer authored: the global balance rule
  (render_mix.md §5.3) derives the exemption for every solo instrument a keyboard accompanies, and with
  it the lute registration and the hands' 6 dB step the A/B chose; the loader refuses an authored `duck`
  or `pan`.
- **Candidates not rendered**, for two reasons. (a) The exemption and the duck magnitude live in the
  performance render -- note lengths and velocities written into the `.human.mid`, the CC7 ride only with a
  target -- so re-rendering the existing `.human.mid` through the new consort sounds the same; candidate A
  needs a new performance render (the same seed composed again, `.note` and `.mid` unchanged), which was ruled
  out. (b) The stems' temperament: the flute and left-hand stems measure equal temperament (#0409) --
  corrected 2026-09-16: they are tempered but cannot be certified; see **Temperament** below.
- **Level values computed, not rendered.** After the exemption the flute is predicted near -36.3 LUFS (+1.6 dB
  over its ducked 64%). Candidate B, flute +3 dB over the louder hand: right hand `level_db` -9.6, left -12.6;
  flute +6 dB: -12.6 / -15.6 (flute kept at 0, the left hand 3 dB under the right). Those cuts would paper over
  causes 1 and 2; the canonical fixes are a dynamics target for the flute and a per-instrument loudness
  calibration, each an operator decision.
- **[2026-09-29] The flute's dynamics target is built** (the Philharmonia cello landing, phase B): each
  mix names the target its patch speaks, so this consort's flute rides its own CC1 (`vpo_ks`, its switch
  keys 36/40, a pinned 74 attack) while the two hands stay velocity (`vcsl`) -- with no flag, and no music
  render passes `--allow-flat-dynamics` any more. Cause 1's flat CC1 64 is therefore gone from any new
  compose; the seats above were measured on it, and the flute's median CC1 sits near 66, so its level
  should barely move -- unmeasured, and for the ear.

**Temperament.** The full mix passed (2.22 against 2.98 cents), but per stem only the right hand is in
Werckmeister III (2.45 / 4.55). The flute (4.02 / 3.21; C measured -2.0 against +11.7 declared) and the left
hand (3.56 / 3.25) read equal-tempered. The mix check passes with two of three voices untempered: #0409.
**[Correction 2026-09-16, #0409]** The flute and left hand are NOT untempered — the bends reach both (a
stem rendered with and without the temperament moves along the declared offsets: flute r = 0.79, harpsichord
bass r = 0.73). Their readings were coin flips: the two hypotheses sit only ~4 cents apart, and these residuals
are as large. The VPO flute detunes its own notes (`pitch_random=12`) and a harpsichord's deep bass is
hand-tuned in its samples. The gate now reads every voice and refuses one it cannot certify (#0409); whether
such voices can ever be certified is #0412.
**[2026-09-16, #0412]** They can, and are: `flute_harpsichord` is certified by probe (rendered with and
without the bends, so the samples' own tuning cancels). The flute follows the bends at full size (bands
1.00 / 1.00 / 0.98 +/- 0.037), and both hands on channels 1 and 2 do too in every register their patch sounds,
deep bass included (29-40: 0.998). The patch has no samples above key 84, so the right hand's keys 85-89 are
silent in every render (#0420).

## 9. A bound hand plans in its own hand's band (#0400, built 2026-09-16)

**The ruling:** a consort voice bound to ONE keyboard hand plans in THAT hand's range, not the keyboard's
shared band -- option (a) of #0400's fix sketch.

**As built.** `Instrument.planning_body` names the group `Scoring.voice_planning_band` unions over. It is
empty for the keyboard pair's hands, which are not bound to voices (an inner voice rides the right hand), so
every all-keyboard consort keeps the union band; a hand a voice holds for the whole piece names itself, so it
plans in its own actuator's band. `driver_capability.hand_instrument(plans_alone=True)` sets it and only
`driver_scoring._bound_voice_instrument` asks for it. The COMPASS still groups by physical body: the reach is
unchanged, only the register frame narrows. From the harpsichord file's own actuators: right hand [53, 84]
(range [53, 89], tessitura_high 84), left hand [41, 65] (range [29, 65], tessitura_low 41), against the union
[41, 84] both had before. *(K1: `hand_instrument(plans_alone=...)` and `_bound_voice_instrument` are gone.
`driver_scoring.scoring_from_formation` sets `planning_body` = `<body>/<actuator>` for every `band: own` part
on a body of two or more parts -- the formation, not the builder, says which hand is held -- and passes it to
`driver_capability.part_instrument`. `band: body` parts, a keyboard's wandering hands, keep the union.)*

**Byte identity.** `invention` C/1000 through `harpsichord`: `.note`, `.mid` and `.human.mid` identical to the
main checkout. `keyboard_scoring` (K1: the keyboard formations, `band: body`) keeps the union band at 2, 3 and 4 voices, and every shipped consort's
scoring still equals the pre-change oracle (`tests/hand_planning_band_test.py`,
`tests/consort_hand_binding_test.py`). A 3-voice keyboard COMPOSE could not be compared: `sinfonia` through
`harpsichord3` refuses identically on branch and master ("S10: registers overlap at bar 2") at seeds
1000-1003, and every other 3-voice genre is a canon.

**The sinfonia anchor recomposed** (same subject and seed, no render):

| | before | after |
|---|---|---|
| checker | 0 errors, 7 warnings | 0 errors, 0 warnings |
| right hand below the left | 7.625 whole-notes, 11 bars | 0.562, bar 19 only |
| left hand range / median | [40, 71] / 55 | [40, 59] / 48 |
| right hand range / median | [41, 79] / 65 | [50, 84] / 65 |
| flute range / largest leap | [62, 89] / 27 st | [62, 84] / 19 st |
| flute below the right hand | 4.56 whole-notes | 6.25 |

The low-voice merges and the inner line's roaming are gone: the right hand no longer descends to F2-A2 dwells
under the left hand's cells, and the left hand stays a bass (median 48). The one residue is bar 19, the
stretto, where the left hand takes the subject up for half a bar. The flute now sits under the right hand
MORE often (6.25 whole-notes against 4.56) because the right hand plans higher; those two are distinct bodies,
so the checker treats the crossing as idiomatic -- whether the ear does is Bob's call below.

**Bob (isolated, on the recomposed anchor).** *Verdict: still not fit*, and his binding fault is the one he
named before, untouched by this change: no accidentals in 584 notes, no modulation, no prepared dissonance and
nothing tied across a barline, five two-bar descending-third sequences, a recapitulation (bars 23-26) that
repeats bars 1-6 rather than returning, a cadence resolved on the weakest beat of bar 27, and 22 of 28
downbeats attacked by all three voices at once. On the register questions this change was aimed at, his
account MOVED: he no longer reports the lower voices merging through bars 8-23, nor the inner line in the
cellar. What he reports there now is the MIRROR -- in bars 17-22 the inner voice sits above the lead, reaching
C6 at bar 17 beat 3 (the highest pitch in the piece) and holding B5/A5 above the flute, with leaps of 22, 28
and 26 semitones between dwells: "harmonic filler assigned to a track, not a line". He also hears fusion at
bar 2 beat 1 (a literal unison), bar 3 beat 1.5 (bare octaves), bar 4's second half (the two hands interlocked
inside one octave) and bar 19 (the bass above the middle part), and the top line's octave drops on beat 2.5
(bars 3, 5, 6, 7, 16, 25, 26). He passes role stability and the lead's direction, and credits the exposition
and the displaced entry at bar 19.

**Chaz.**
- Inner voice above the lead, 22-28 semitone jumps between dwells: `weave_dwell.dwell_candidates` reads the
  voice's PLANNING band and orders by nearest-previous, while entries seat through `seat_to_apex` against
  `planned_apex`. The right hand's band ceiling is 84 and its arc apex 78, so a dwell may sit six semitones
  above the arc and above the flute. This is the other end of the band #0400 narrowed: the dwell no longer
  sinks under the bass, so it floats to the ceiling. Filed as #0410 -- the same law's other failure mode, not
  a regression of #0400, whose own defect is measurably gone.
- Fusion at bars 2, 3 and 4, the beat-2.5 octave drops, the missing accidentals and suspensions, the downbeat
  attacks, the two-bar sequences and the literal recapitulation: weave material, all present in the approved
  trio anchor and untouched by the planning band.
- Bar 19's bass above the middle part is the stretto residue measured above (0.562 whole-notes).

**Fitness:** not fit. #0400's defect is closed; the piece's binding fault is the weaver's tonal plan, filed
as #0411 (it subsumes the "tonal treadmill" the operator ruled on 2026-09-15 should be filed), with #0410 the
separate register-dwell defect. No render and no delivery.

## 10. The dwell stays between the flute and the left hand (#0410, built 2026-09-16, ear-gated)

The dwell law now places the right hand's held tone in a LANE (`weave_dwell.dwell_lane`): from the left
hand's attack up to the flute's, never above the right hand's planned apex (78), and within an octave of the
previous dwell; a copy with no lawful dwell refuses its march or stretto instead of playing without it
(`docs/Tier3_Design/weaver_design/weaver_algorithm.md` §2.4, grounded in `tools/research/mine_sinfonia_dwell.py`).
Measured on the repro (`--consort flute_harpsichord`, C, seed 1000, `prize_C_1010_13`), before -> after, same
checkout, 1/16 grid:

| | before | after |
|---|---|---|
| checker | 0 errors, 0 warnings | 0 errors, 0 warnings |
| dwells above the apex 78 | 6 (17.3 C6 ... 21.3 G5) | 0 |
| dwells above the flute at their attack | 8 (bars 5, 6, 17, 18, 20, 21) | 0 |
| dwells under the left hand at their attack | 1 (the bar-22 stretto's F3) | 0 (it holds F4) |
| largest step between consecutive dwells | 26 semitones | 9 |
| flute sounding under the right hand | 6.94 whole-notes | 3.88 |

Pitches change in bars 4-6, 11-12 and 17-22 only; every other bar is identical in pitch. The bar-4 statement
is the home order (S, CS1, CS2) instead of (S, CS2, CS1): its first candidate had been refused before only
because no bars 5-6 march followed it cleanly, and one does now.

**Bob (isolated, on the recomposed repro).** *Not fit.* He no longer reports the middle voice above the lead
in bars 17-22, nor the 22-28 semitone leaps between held notes, and he now hears the middle voice "stay in the
background in the episodes". His binding faults: the top voice dropping into the middle voice's octave
(bars 2, 7, 13, 16, 21, 26), no modulation, the three-bar downhill loop with outer-voice octaves
(bars 8-9, 17-18), and a middle voice with "no line of its own": held notes within F3-G4 broken by leaps of up
to two octaves to its next quotation (bars 9->10, 15->16, 18->19, 29->30), which takes over the cadence at
bar 30.

**Chaz.**
- Middle voice without a line: `weave_dwell.dwell_candidates` orders a device's FIRST dwell lowest-first
  (`episode_notes` starts each march with no previous dwell), so the held line hugs the bottom of its lane,
  next to the left hand, while the right hand's entries seat under its apex (`weave_place.seat_to_apex`, 78).
  The seams into bars 10 (+24) and 16 (+17) are byte-identical to the pre-#0410 piece; the floaters hid the
  pattern in bars 17-22. The approach from an entry into an episode now reaches -15 (17.1) and -14 (20.1),
  past Bach's octave. Filed as #0430 -- it re-draws every anchor's dwells, the approved trio's included.
- Top voice in the middle voice's octave (bars 2, 7, 13, 16, 26): entry material, unchanged by this work.
  Bar 21: the flute's cell dips onto and under the held E4 mid-copy; the lane bounds the attack only (Bach's
  treble dips under a held inner tone in 5-7% of holds).
- No modulation, the loop, the outer-voice octaves in the sequence cells, the bass's tritone copy seams:
  the weaver's plan and cell material, #0411.
- The beat-3 tritones of the strettos (bars 22, 27): `weave_stretto.stretto_notes` judges the dwell against
  the two subjects' FIRST notes only, and the follower's second attack (B5 at bar 22) sits a tritone from the
  held F; the pre-#0410 piece held F3 there too, and bar 27 is unchanged.
- Bar 30: the appended close, unchanged.

**Fitness:** not fit, for reasons outside this change. #0410's defect is gone from the score; the change moves
two of the three trio anchors, so it waits on the operator's blind harpsichord A/B
(`d:\downloads\serenda\f0410_dwell_ab`).
