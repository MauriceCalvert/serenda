# Performance Render Model — the canonical (target-agnostic) performance layer

Status: DESIGN (2026-06-25). **§10's P0–P4 are BUILT** (corrected 2026-09-15): P0 @`a54da992`
(2026-06-25); P1 @`71668289`, P2 @`144dfc68`, P3 @`a0a4c84c`, P4 @`92a4aac3` (2026-06-26). P6's REAPER
render is `tools/reaper_render.py` (@`089b2ea1`; its docstring names it P6). P5 is not built: a
target's `vibrato.cc` is loaded (`humanisation/target_loader.py`) but nothing produces a vibrato
curve, and no pedal is emitted. Supersedes the render-target half of
`docs/Tier5_Guides/humanisation.md` §"Addendum (2026-06-21)"; the humanisation
*models* (timing / dynamics / articulation analysis) are unchanged and feed
this layer. Specs: `docs/Tier4_Specs/performance_render.md`.

## 0. Why (the felt problem)

The 2026-06-25 wind audition made the gap concrete. The sinfonia, re-voiced to
a stepped wind trio and rendered through Orchestral Tools' SINE
player, was **inaudible on the inner voices** — not a routing fault (that was
chased and cleared) but because SINE's winds take their loudness from **CC1**,
and serenda emits **no CC at all**. A held wind note sat at the sample's *pp*
floor and never moved. The harpsichord renders convincingly with the same data;
the wind does not. That asymmetry is the whole subject of this document.

The cause is structural, not a missing knob. The performance layer's output is
five scalars per note — `HumanisedNote(pitch, onset, duration, voice, velocity)`
(`humanisation/engine.py`). For a *plucked/struck* note that is complete: the
note is fixed at the attack instant, so onset + velocity + duration say
everything the instrument can express. For a *bowed/blown* note it is not: the
note keeps evolving after the attack, and a scalar-at-onset cannot describe a
swell, a taper, a vibrato that comes and goes, or a change of bow/breath
pressure. That requires a **time-series within the note** — a dimension the
representation does not have.

## 1. The dividing line (the design's organising test)

> **velocity-at-onset is the test.** Does a proposed expressive feature live
> *at or before the onset* (a scalar), or *during the note* (a curve)?

- **Scalar-at-onset** → fits the existing representation with at most a per-note
  delta. Cheap. No emitter change. (Onset micro-timing, attack velocity,
  duration/overlap, chord-roll stagger, top-of-chord voicing.)
- **Curve-during-note** → needs a new dimension on the representation **and** a
  controller-emitting writer. The structural lift. (The CC1 dynamic curve, the
  messa di voce, vibrato depth, a sustain-pedal event stream.)

The keyboard is the **degenerate case** of the general model: a curve sampled at
its onset *is* a velocity. This is the unification the whole design turns on —
one expression model, two realisations — and it is what guarantees the keyboard
loses nothing (§3).

## 2. Central idea — the Performance Score (intent, not MIDI)

Today the layer thinks in MIDI vocabulary: `velocity` is a field. That bakes a
*target dialect* into the representation, which is why keyboard and winds look
like different problems. Velocity, CC1, CC11, keyswitch, CC64, pitch-bend are
all **MIDI dialect**, not musical intent.

Canonically, the layer produces a **Performance Score**: one *target-agnostic*
representation in physical performance intent, from which any engine (Pianoteq,
SINE, Hauptwerk, a plain GM soundfont) is a pure translation. This is **A006
(ports/adapters) applied to the render boundary** — the performance *domain*
(intent) independent of the MIDI *infrastructure* (dialect). The engine already
refuses to import domain types via the `SourceNote` Protocol; this extends the
same discipline outward.

Each performed note carries:

| Intent field | Meaning | Today |
|---|---|---|
| `pitch`, `voice` | as now | ✓ |
| `onset`, `perf_duration` | micro-timed placement + articulated length | ✓ (2 scalars) |
| **`dynamic: Curve`** | abstract intensity ∈ [0,1] **over the note's lifetime** | ✗ collapsed to `velocity` |
| **`articulation: Artic`** | abstract label (legato / non-legato / staccato / tenuto / trill / …) | ✗ implicit in `duration` |
| **`vibrato: Curve \| None`** | intent: none / light / expressive, as a small curve | ✗ |
| **`attack: AttackSpec`** | onset character — accent weight, chord-roll participation | ✗ |

`dynamic` is a **curve**, not a scalar. The other models in `dynamics.py`
(envelope, metric, tension, contour, balance) already compute the shape; today
they collapse it to one number and discard the rest. The curve keeps it.

## 3. The intensity unification (the keystone)

There is **one** abstract dynamic intent per note: `dynamic(t): [0,1]` over the
note. The analysis layer already derives its shape — `analysis.py` computes, per
note, `position_in_phrase`, `distance_to_peak`, `tension`, `is_resolution`,
`is_prepared_dissonance`. Rise into the phrase peak, relax at the cadence, lean
on the prepared dissonance: that is the curve.

The **target adapter** decides the realisation:

- **Plucked/struck target** (Pianoteq harpsichord, GM harpsichord): **sample the
  curve at `t = onset` → one velocity.** A flat curve and a shaped curve collapse
  to the same number — which is precisely why the keyboard loses nothing.
- **Sustained target** (SINE wind/string): **emit the whole curve** as the
  target's dynamic CC (commonly CC1) + an expression trim (CC11). The within-note
  envelope *is* the curve — shipped as a **settle** (hold then taper, never
  swelling above the onset), reversed 2026-07-12 from the original messa-di-voce
  bloom after a bowed VPO string crescendoed on every long note (the "wah-wah"
  failure mode below). See [`../Tier5_Guides/bowed_string_dynamics.md`](../Tier5_Guides/bowed_string_dynamics.md)
  §7.

So `dynamics.apply_dynamics` is generalised, not replaced: the five existing
models still run; instead of summing to one velocity they parameterise a curve,
and `velocity = curve.sample(onset)` reproduces **today's exact velocity**
(byte-identity, §7). DRY (A007): one model, two samplings — never a separate
"keyboard dynamics" and "wind dynamics" path.

**The correctness catch (stated up front).** The phrase is the unit; the note is
a window. Independent per-note swells give a "wah-wah" on every note — the
single worst wind-sample tell. The dynamic model shapes a **phrase** intensity
contour; each note's envelope is a *modulation on top of* that contour, and at a
slur boundary one note's tail level hands off to the next note's head with no
re-attack dip. Curve continuity across a slurred group is the hard part, not the
single-note swell — and it is where the engineering risk concentrates.

## 4. Articulation as a first-class label

`articulation.py` today folds everything into a duration gate. Canonically each
note (or slur-group) carries an **abstract articulation label** chosen by the
interpretation layer from slur / phrase / metric / harmonic context (already
computed), and the adapter realises it per target:

- **Keyboard:** overlap/gap on duration (today's gate factors) + onset roll. The
  realisation is unchanged from today.
- **Sampled library:** emit the **keyswitch** (an out-of-range note a tick before
  onset, on the right channel) *and* set the overlap that triggers the
  legato-transition sample. Overlap and keyswitch must agree.

**Ornaments (trill / mordent / appoggiatura) realise as real notes at render
time** from the abstract label — *not* baked into the engraved `.note`. This is a
clean consequence of the A005 boundary: the score stays byte-reproducible and
ornament-free; the ornament is a *performance* realisation generated past the
engraving line (deterministically, or with the sanctioned performance-RNG for
timing). The fantasia ruling already pushes ornaments here.

## 5. The target descriptor (data, never code — A003)

One `data/humanisation/targets/<target>.yaml` per render engine. The adapter is
generic; the engine's quirks are data:

```yaml
# pianoteq_harpsichord.yaml
dynamic:      {mode: velocity}               # velocity IS the dynamic; no CC
articulation: {mode: duration}               # overlap/gap only, no keyswitches
vibrato:      none
pedal:        none
chord_roll:   {ms_per_note: 12, direction: up}
```
```yaml
# sine_baroque.yaml
dynamic:      {mode: cc, dynamic_cc: 1, expression_cc: 11}   # emit the curve
articulation: {mode: keyswitch}                              # the keys are the patch's (below)
vibrato:      {cc: 21}
pedal:        none
```

`dynamic.mode` (`velocity` vs `cc`) encodes the entire plucked/sustained split.
The adapter reads it and decides whether `dynamic(t)` becomes a sampled velocity
or a CC stream. A fourth descriptor — **`gm_soundfont.yaml`** (a general-MIDI
soundfont, the cheap audition) — uses `{mode: cc, dynamic_cc: 11}` (CC11 = amplitude, the
one piece of the curve a static soundfont honours) so even the MuseScore-General
audition gets a loudness swell, while keyswitches and CC1 dynamic-layer
crossfade are absent (duration articulation).

**As built (2026-09-29, the Philharmonia cello landing, phase B).** A target is NAMED BY THE
PATCH: each instrument mix (`data/humanisation/mix/<stem>.yaml`, 1:1 with the fx_source that
loads its patch) declares the `target:` its patch speaks, and carries the patch's own switch keys
(`keyswitch:`) -- a target carries NO map, because each patch places its keys to clear its own
compass. The writer reads each VOICE's dialect from the consort's mixes (`exordium_dialect`), so
a mixed consort speaks one per voice; the operator's `--target` (one dialect for every voice, with
a target-level fallback map) is retired, and `tools/reaper_render.py`'s render gate
(`publisher.render_dialect`) checks the MIDI and the patch against the declaration. The live
dialects are `vpo_ks`, `philharmonia` and `vcsl`; `pianoteq_harpsichord`, `sine_baroque`,
`berlin_free_orchestra` and `gm_soundfont` are the emitter's test fixtures.

## 6. Determinism (A005), stated canonically

Two strata, strictly separated:

- **Deterministic core** — the dynamic curve, articulation selection, chord
  roll, voicing, vibrato-intent are pure functions of analysis context. Same
  piece → same performance → pinnable / replayable. The lab's intensity-slider
  replay already depends on exactly this.
- **Sanctioned render-time RNG veneer** — drift / touch / micro-roll
  humanisation, opt-in, **seeded-and-logged per take**, so two takes differ like
  two human performances but any take replays from its log. Past the engraving
  boundary; A005 does not reach it (2026-06-22 ruling).

The engraved `.note` and the CP-SAT model are untouched by this layer — every
guard on the composition side is unaffected. Only the rendered `.mid` changes,
and only where a target asks for more than velocity.

## 7. Byte-identity is the safety net (and the proof)

The unification's whole claim — "the keyboard loses nothing" — is a **falsifiable
test**, not an assertion:

- For every keyboard profile, `dynamic_curve.sample(onset)` must reproduce the
  *exact* velocity `dynamics.apply_dynamics` produces today, so the engraved-note
  guard and the CP-SAT snapshot (`serenda-byte-identity-guard`) stay green with
  the curve machinery in place but no target asking for CC. Any divergence gates
  as an intentional musical change, with goldens regenerated and ear-reviewed.
- A held **wind** note must **not** be flat — assert the emitted dynamic CC has
  shape (rejects the measly-recorder regression).
- A **staccato** emits the staccato keyswitch on a keyswitch target; a **legato**
  pair overlaps *and* arms the legato keyswitch.
- A **consort** carries its scored programs (the #0104 fix becomes a permanent
  fixture).

## 8. The render stack (context, not built here)

Split by physics, unavoidable: harpsichord/fortepiano → **Pianoteq** (Ruckers,
coupled 8′, well-temperament, A=415); winds/strings/choir → **SINE / Miroire**;
organ → **Hauptwerk**. Multi-voice host: **Reaper** — scriptable, headless,
plays our MIDI *literally and adds no interpretation* (a notation host would
fight our shaping). The pipeline ultimately emits, per piece, the per-voice MIDI
(with that voice's target CCs/keyswitches) plus a Reaper render manifest. The
cheap GM-soundfont audition stays for fast iteration. None of the
host wiring is built here; this document is the **emitter**, up to the MIDI.

## 9. What the goal requires that this design does not yet solve

Stated up front (CLAUDE.md "Designing"):

1. **Curve resolution & cost.** A CC stream is many events. The emitter needs a
   **breakpoint** representation with linear interpolation the engine fills, plus
   a per-beat event budget — not dense CC spam.
2. **Slur-group curve hand-off** (§3). The phrase-as-unit model is the genuinely
   hard part; naive per-note swell sounds worse than flat. Highest engineering
   risk.
3. **Temperament without native support.** Per-note pitch-bend retuning collides
   with vibrato and with one-bend-per-channel — needs per-note channels (MPE) on
   engines lacking built-in well-temperament. Real constraint, out of scope for
   Phase 1.
   **[2026-09-15, finding #0366] Now the live path, on per-VOICE channels.** Sforzando's
   Scala microtuning proved never to reach the audio, so `reaper_render` plays the
   temperament as a pitch bend before each note (`publisher.temperament`). Both collisions
   named above are REFUSED rather than approximated: a voice already carrying wheel data
   (vibrato), and concurrent notes on one channel needing different bends. Voices are
   monophonic by invariant (`humanisation/performable.py`). The claim first written here, that
   no live consort used a connecting `fill > 1`, was wrong: every sustained consort's duck sat at
   1.02, and the concurrent-bend refusal fired on all of them (#0382). Since 2026-09-15 (operator
   ruling) every instrument-mix and consort fill is refused above 1 at load
   (`mix.mix_fill.assert_fill`, in `mix.instrument_mix` until 2026-09-30), so each voice channel sounds one note at a time on every
   consort. What per-voice channels
   do not cover: a released note's tail still sounding when the next note's bend arrives is
   retuned by the difference (at most ~12 ¢ in Werckmeister III). Per-note channels (MPE)
   remain the complete answer, once Sforzando's per-channel wheel behaviour is verified.
   **[2026-09-16, finding #0409] That per-channel behaviour is now verified, and the open
   constraint is the SAMPLES, not the channels.** The bends reach every voice: a three-voice
   consort's project carries correct wheel events on channels 0, 1 and 2 (220 / 91 / 218 of them
   for 241 / 108 / 228 notes, each value exact — `e0 60 43` is +11.72 ¢, the declared C); three
   cloned harpsichord instances on those channels read 1.21 and 2.39 ¢ from the declared scale
   against 3.18 and 3.04 from equal; and rendering one stem twice — once with Werckmeister, once
   with an equal scale — moves its per-pitch-class readings along the declared offsets
   (harpsichord bass r = 0.73, slope 0.82; VPO flute r = 0.79, slope 0.42). What is **not**
   solved is *verifying* the result on a sampled instrument that carries tuning of its own: a
   real harpsichord's hand-tuned bass strings, and every VPO patch's `pitch_random=12` — a
   ±12 ¢ random detune per note, the size of the entire temperament — leave both hypotheses
   inside the measurement's own noise. Such a voice is refused as UNDECIDED, never passed
   (`publisher.temperament_measure.TemperamentReading.is_decisive`). Certifying it needs either a
   probe denser than a piece or patches that do not detune themselves: an operator ruling (#0412), not a
   code change.
   **[2026-09-16, finding #0412] Verified by probe; the per-piece reading is retired as the gate.**
   The operator ruled for the probe. Each consort plays a chromatic probe once — every key of each
   voice's sounding compass, 40 notes a key — rendered twice through its own tracks, with the
   Werckmeister bends and with none; each note's log-spectral shift against its twin cancels
   whatever the samples carry of their own, and a per-band slope on the declared offsets reads the
   bend's size. The certificate (`data/tuning/certificates/`) is keyed on everything that decides
   the sounding tuning, and a render refused before REAPER ran without a current one, or when a
   note was not sent its bend on its own voice's channel. Measured: every voice of 16 consorts
   follows the bends at full size in every register its patch sounds, the VPO voices that
   randomise their pitch to +/-0.04 and the rest to +/-0.0004, the harpsichord's deep bass
   included (keys 29-40: 0.998). The harp's undamped strings pile up under the probe's repeated
   plucks and defeat it, so `harp` is uncertified (#0421).
   #0409's piece A/B slopes (flute 0.42, bass 0.82) were noise. What the samples add of their own
   is now outside the claim by design: the operator accepted the differential "so the samples'
   own tuning cancels".
   **[2026-09-17, finding #0469] Resolved without MPE: the temperament is tuned into the PATCH.**
   The per-voice-channel bend could not give two notes sounding together their own bends, and the
   duetto's pseudo-third double-stop — one voice, two notes, by design — refused to render. A
   temperament is fixed per key, and an SFZ region's own `tune=` reaches the audio where
   Sforzando's Scala field does not: measured on the English harpsichord's probe, a copy tuned key
   by key sounds the offsets at slope 0.998-1.001 with 0.003-0.025 ¢ scatter. So every voice track
   now loads a copy of its library patch with each key's `tune=` set to the sample's correction
   plus the key's offset (`publisher.sfz_temper`, `publisher.temperament`). Both collisions named
   above are gone, not refused: simultaneous notes, ringing tails and vibrato all keep their
   tuning, because no temperament rides the wheel. The probe now renders through the tuned and
   the library patches; the render gate checks every voice loads its current tuned copy. The
   fill cap above (#0382) is lifted by the operator (2026-09-17): a fill above 1 connects again,
   a repeated pitch still releasing at its re-attack.
4. **Keyswitch / overlap / CC agreement** is target-specific and fiddly — the
   adapter holds the bugs; it must be falsifiably tested per target.
5. **The ceiling is real.** Even canonical, evolving bowed tone is where samples
   betray themselves; the expression *data* matters more than the library.
   **Harpsichord is the achievable Rolls-Royce today; convincing strings stay the
   research frontier.** The design must not pretend otherwise.

## 10. Staged build (each stage committable, falsifiable, byte-identity-gated)

Modelled on the three-voice texture build (T0…Tn). The keystone is P1: it lands
the new representation and emitter **off by default**, so the corpus is
byte-identical and nothing is audible yet — *then* the curve and keyswitches hang
off a representation that can carry them.

The phases below are the HISTORICAL build (`_write_mid(target=...)`, one target for the
piece); since 2026-09-29 the writer takes one dialect per voice from the consort's mixes (§5's
as-built note).

- **P0 — target descriptor layer.** `data/humanisation/targets/*.yaml` + a
  loader (`humanisation/target.py`) with a validated `RenderTarget` dataclass.
  Pure new code, wired to nothing. *Falsifiable:* the loader rejects a descriptor
  with an unknown `dynamic.mode` / a CC outside 0–127 / a keyswitch note outside
  0–127; fixtures ship that it must reject.
- **P1 — the curve channel, end-to-end, off by default (the keystone).** Add a
  breakpoint `ControlCurve` and an optional per-voice curve map to the writer;
  `_write_mid` gains a `target: RenderTarget | None` and a curves argument, emits
  the target's dynamic CC from the curves, and is **byte-identical when no
  target/curves are supplied** (every existing call). *Falsifiable:* keyboard
  MIDI unchanged byte-for-byte; a supplied curve + a `cc`-mode target emits the
  CC events; a `velocity`-mode target emits none.
- **P2 — dynamics as a curve.** Generalise `dynamics.apply_dynamics` to emit a
  per-note `dynamic` curve (phrase-contour + per-note modulation, §3); add
  `velocity = curve.sample(onset)` and assert it equals today's velocity for the
  keyboard profiles (byte-identity). Wire the curve to the writer for `cc`
  targets. *Falsifiable:* held wind note's CC stream is non-flat; keyboard
  velocities unchanged.
- **P3 — articulation labels + keyswitches.** Lift `articulation.py` to choose an
  abstract label; the keyboard realisation is unchanged (duration), the
  keyswitch realisation emits the target's keyswitch. *Falsifiable:* the
  staccato/legato fixtures of §7.
  **Since 2026-09-29** (the Philharmonia cello landing, phase A) the labels travel as
  `NoteArticulation` records — label, the gate's context-only shaping (`articulation.gate_shaping`)
  and whether a written rest follows — so the consort played length keeps the player's metric lift,
  phrase-end breath and leap detachment, and reads a rest from the score, never from the performed gap
  (the ported #0487 / #0488; render_mix.md §5.1).
- **P4 — chord roll + voicing** (cheap scalar items): onset stagger within a
  vertical; top-of-chord velocity lift. Keyboard-audible immediately.
  *Falsifiable:* a block chord's onsets are staggered by the target's
  `chord_roll.ms_per_note`; keyboard byte-identity holds for the non-chordal
  genres.
- **P5 — vibrato + pedal**, then **P6 — Reaper render manifest**. Out of the
  Phase-1 scope; specced in Tier4 for completeness.

This file's contracts (the `RenderTarget`, `ControlCurve`, the emit rules, the
determinism boundary) are pinned in `docs/Tier4_Specs/performance_render.md`.
