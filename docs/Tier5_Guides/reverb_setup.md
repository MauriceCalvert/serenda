# Reverb: the shared convolution room

How Sérenda puts its synthetic consort into one real acoustic space, and how to
set the room up from scratch. Reverb is **on**: [`reaper.yaml`](../../reaper.yaml)
names the chamber room as `reverb_bus` and the organ room under `reverb_rooms`, and
`--no-reverb` renders dry. This guide is the one place that documents the whole
chain: the concept, the impulse response, the one-time REAPER build, the wiring,
and how the render assembles it.

Normative spec: [`docs/Tier4_Specs/render_mix.md`](../Tier4_Specs/render_mix.md)
§5.4 (the shared reverb bus). This guide is the *how* and *why*; the spec is the
*what must hold*.

---

## 1. What it is, in one paragraph

The samplers (Sforzando / VCSL) render each voice **dry** — a close mic, no room.
On its own that sounds like instruments in a vacuum. The reverb stage feeds every
dry voice into **one shared convolution reverb** whose impulse response is a
recording of a **real church**, so the whole consort ends up sounding as if it
were playing together in that church. There is exactly **one** room (a single aux
bus), and each voice's **send level** into it sets that voice's apparent
**distance** — more send, further back. That single-room-fed-by-sends shape is
the entire trick; everything below is detail.

---

## 2. The concepts

### 2.1 Convolution reverb and impulse responses

An **impulse response** (IR) is what a room does to a single, infinitely short
click: the direct sound, then every early reflection off every surface, then the
diffuse reverberant tail as thousands of reflections pile up and decay. That one
recording captures the room's *entire* linear acoustic behaviour — its size, its
surfaces, its frequency-dependent absorption, its decay time.

**Convolution** is the operation `y = x * h`: it replaces every sample of a dry
signal `x` with a scaled, delayed copy of the whole IR `h`, summed together
(equivalently, a multiply in the frequency domain). Convolving a dry recorder
line with a church IR is acoustically **equivalent to having played that line in
that church**. This is why convolution beats an algorithmic reverb for
naturalistic work: an algorithm *approximates* a plausible room with delay
networks; convolution *replays a real one*.

### 2.2 The send-bus architecture (depth comes from send, not from the reverb)

- Each voice is a **dry** track (its `fx_sources` sampler — §5.5 of the spec).
- **One** aux track holds the reverb (the IR). It is a pure **return**: 100% wet,
  no dry of its own — and that includes the IR itself: the IR must carry **no
  direct sound**. The dry track *is* the direct sound; an IR measured near its
  source holds that source's direct pulse, and on the bus it plays every note a
  second time, a pre-delay later (§3.5, the organ room).
- Each voice **sends** a copy of itself to that aux. The send amount is the
  voice's apparent distance: a soloist up front sends little (mostly dry); an
  inner voice further back sends more (more room relative to its dry). The
  psychoacoustic cue for distance *is* the dry/wet ratio, and the send is what
  sets it — the reverb itself does not move anything.
- The bus output (wet) sums with the dry voices at the master.

### 2.3 Why exactly one bus

Coherence is the whole point. If each instrument had its *own* reverb, they would
sit in several different, incompatible rooms and the consort would not cohere —
it sounds wrong. One shared IR means one space that everyone plays in together.
The generator **enforces** this: it asserts exactly one reverb aux and rejects any
configuration that would produce a per-track reverb (§5.4; the assertion is in
[`tools/reaper_render.py`](../../tools/reaper_render.py) `build_project`).

### 2.4 Two refinements

- **Pre-delay** — a short gap (~20–40 ms) between the dry attack and the onset of
  the reverb. It keeps transients clear so the sound does not turn to mush, and is
  itself a subtle size/distance cue. On a wet-only bus, a plain delay placed
  *before* the reverb is exactly pre-delay (it delays the reverb relative to the
  dry, which lives on the voice tracks).
- **Return EQ** — a high-pass around 150–250 Hz stops low rumble accumulating in
  the tail; a gentle roll-off of the extreme top makes the tail sit *behind* the
  instruments instead of smearing over them.

The cinematic "two reverbs" stack (a short early-reflection engine for positioning
plus a long tail) is overkill here. One good church IR with sensible pre-delay is
the canonical baroque choice — the music was written for exactly these rooms.

---

## 3. The impulse response

### 3.1 Where an IR comes from

You cannot make a real click loud enough to measure a large room cleanly, so an
IR is measured with a **swept sine**: a speaker plays a slow logarithmic sweep,
a microphone records the room's response, and the sweep is mathematically divided
back out (deconvolved) to recover the impulse response at high signal-to-noise.

### 3.2 The current room — St Margaret's Church (NCEM), York

Sérenda's committed IR is from **St Margaret's Church, York — the National Centre
for Early Music (NCEM)**: a medieval church that is now a working early-music
venue, i.e. a room built and used for exactly this repertoire.

- Source: **OpenAIR** (the Open Acoustic Impulse Response Library), University of
  York. Measured with a Genelec S30D playing a 15-second log sweep, captured on a
  SoundField SPS422B microphone.
- Configuration used: **1st configuration** — "musical/opera performances", drapes
  plus 75% of the absorber panels open (the venue's music setting; the 2nd
  configuration is the dry lecture/speech setup, the 3rd is the most reverberant
  recital setup).
- Position: receiver **r17**, 7.7 m from the source — a natural mid-hall seat.
- Measured decay: **RT60 ≈ 1.49 s** (Schroeder T30) — squarely in the ideal
  1.2–1.8 s window for a baroque consort.

**B-format and the W channel.** The SoundField mic captures four channels
(first-order ambisonics): **W** = omnidirectional pressure, **X/Y/Z** = the three
figure-of-eight velocity axes. The full set encodes 3-D directionality; the **W**
channel alone is a mono, omnidirectional IR that carries the room's timbre and
decay without steering. The committed file is that W channel, so it loads straight
into a convolution plugin as a mono IR. (A stereo IR could later be decoded from
`W ± Y`; mono-fed reverb is entirely natural for a gentle room and is the starting
point.)

Committed at:

```
src/publisher/fx_sources/ir/st_margarets_ncem_r17_w.wav   (96 kHz mono, RT60 ~1.49 s)
src/publisher/fx_sources/ir/ATTRIBUTION.txt               (the CC BY 4.0 credit)
```

### 3.3 Sourcing and licensing another IR

OpenAIR (`openair.hosted.york.ac.uk`) is the canonical free library — real halls,
churches, and chambers under Creative Commons. **The licence is binding**: St
Margaret's is **CC BY 4.0**, which *requires* attribution. Any committed IR ships
with an `ATTRIBUTION.txt` beside it naming the source, the specific measurement,
the licence, and the required credit line. Do not commit an IR without it.

### 3.4 Choosing an IR

Three knobs, in order of importance:

1. **Decay time (RT60).** A small-to-mid church or chamber, **~1.2–1.8 s**, suits
   a baroque consort. A cathedral (3 s+) smears; a dry studio kills the point.
   *A solo organ is the exception* — the room is part of the instrument, so a
   larger church (**~2–3.5 s**) is idiomatic; keep it legible with a detached
   touch and a return high-pass rather than a shorter room (section 3.5).
2. **Distance (receiver position).** Closer = drier and more present; further =
   more diffuse. A mid-hall seat (here ~6–8 m) is the natural default; the send
   level does the fine distance control per voice, so this is not critical.
3. **Configuration** (if the set offers several absorber setups). Prefer the
   venue's *music* setting.

Measure RT60 before trusting a filename — the file length is the sweep tail, not
the decay. Schroeder backward-integration on the W (or first) channel: integrate
the squared IR from the end back to each time, convert to dB, and take twice the
time to fall from −5 dB to −35 dB (T30). For a consort ~1.5 s is right and 3 s+ is
too wet; for a solo organ aim higher, ~2–3.5 s (section 3.5).

### 3.5 The organ room — Lady Chapel, St Albans Cathedral

The consort RT window (section 3.4) is wrong for a **solo organ**: a pipe organ is
written for and lives in a resonant church, and the ~1.5 s chamber room boxes it
in. Sérenda's organ room is the **Lady Chapel of St Albans Cathedral** — a chapel
inside a cathedral, so cathedral timbre at a fraction of the nave's volume.

- Source: **OpenAIR**, source–receiver position A (the drier of two), W-channel
  mono — the same drop-in form as St Margaret's.
- Measured decay: **T30 ≈ 1.98 s broadband** (the octave-band average is the
  ~2.3 s often quoted; the low bands ring longest and inflate it). About
  0.5 s more bloom than the chamber room, still short enough to keep two-part
  counterpoint legible.
- The source is committed at `src/publisher/fx_sources/ir/lady_chapel_stalbans_a_w.wav`
  (CC BY 4.0; see `ATTRIBUTION.txt`). The bus convolves with its **wet-only copy**,
  `lady_chapel_stalbans_a_w_wet.wav` — see below.

**The direct sound is removed (2026-09-25).** Position A sits close to the source:
its IR holds **66% of its energy in a 4.5 ms direct pulse** (C50 +8.7 dB, against
St Margaret's −0.7 dB at 7.7 m). Loaded as it was measured, the bus replayed every
organ note **42 ms late and 1.6 dB louder than the note itself**, with the room's
tail at −6.7 dB against the dry: at send 0.25 the bus returned **+2.4 dB more
energy than the organ**, where the chamber bus returned −10 dB. That doubled attack
under a loud tail is the mush the operator heard on the B-minor prelude's 16ths
(measured on one organ note rendered with the room, without it, and through the
chamber bus).

`tools/derive_wet_ir.py` (`publisher.wet_ir`) writes the wet-only copy: it zeroes
the IR up to the quiet gap **3.7 ms after the direct peak** (just before the first
reflection, at +4 ms), keeps every reflection at its own sample, and applies the
room's **calibration gain, −7.4 dB**. The recorded command is in `ir/_readme.md`.

**Calibration: the depth per unit send of the chamber room.** The gain puts the
organ room's late reverberation, per unit `send`, at the chamber bus's level, so a
`send` means about the same depth whichever room a consort names; the organ room
differs in being larger (its tail lasts longer). Measured after the change, one organ
16th at send 0.25 (Pipe Organ patch): wet −10.0 dB against the dry (chamber −10.0),
the late tail −14.5 dB (chamber −14.1), and the strongest remaining copy of the note
the floor reflection, 42.5 ms late at −13.6 dB.

That chamber reference still held the chamber bus's own dry leak (below), whose copy
of each note's release reaches into the late window. With the leak removed the same
day, re-measured on the Renaissance Organ: chamber wet −13.9 dB, tail −15.3 dB, its
strongest copy of the note the IR's own faint direct sound, 58 ms late at −22.6 dB;
organ room wet −10.5 dB, tail −14.1 dB, strongest copy −16.4 dB. The organ room
therefore sits **1.2 dB wetter in the tail** than the chamber per unit send. It was
kept there: the operator approved the organ room at that level by ear ("the
renaissance organ is much better now").

**What the bus holds.** `reverb_bus_organ.rpp` is the chamber bus's chain with the IR
swapped: the same **30 ms pre-delay** and the same ReaEQ (**high-pass 180 Hz**, high
shelf 9 kHz −4 dB). The ReaVerb gains differ: the organ bus is **Wet 0 dB, Dry −inf**;
the chamber bus is **Wet −12 dB, Dry −inf**. (Until 2026-09-25 this section said the
organ bus had a 150 Hz high-pass and a 45 ms pre-delay. Its bytes never did; both are
the chamber bus's values.)

**The chamber bus leaked its dry signal until 2026-09-25.** It was saved on 2026-07-09
with ReaVerb **Dry at 0 dB**, so every chamber render carried a copy of each voice one
pre-delay (31 ms) late at the send's own level (−12.4 dB at send 0.25) — the slap §7
describes, in every non-organ render since reverb was switched on. Operator,
2026-09-25: *"fix"*. Its Dry is now −inf (`publisher.reverb_ir.with_reaverb_gains`,
Wet kept at −12 dB), and `render_bus_text` refuses any bus whose Dry is not −inf, so
it cannot come back.

The organ **touch** is the other lever, and it lives in the performance, not the
bus: in a live room the organ plays **detached** (non-legato), so
`data/humanisation/mix/organ.yaml` shortens the played length (`default_fill`
0.65, legato 0.8) to leave air between notes. A legato 1.0 fill smears into the
tail. That touch was ear-tuned on 2026-08-23 against the bus before its direct sound
was removed.

**Selecting it.** A consort names its room with `reverb_room:` (finding 0323);
`data/consorts/organ.yaml` names `organ`, which `reaper.yaml` `reverb_rooms` maps to
`reverb_bus_organ.rpp`. Every consort that names no room renders through the chamber
bus.

---

## 4. Building the reverb-bus `.rpp` (the one-time human step)

The reverb bus is a **saved REAPER project** because a convolution plugin's state
(which IR is loaded, its wet/dry, the pre-delay, the EQ) is an **opaque binary
chunk** that data cannot author — the same permanent human step as the instrument
`fx_sources` (design §8.2, "referenced, never authored"). You build one track once
and save it; the generator clones it into every render.

### 4.1 Path baking — do this first

A convolution plugin stores the IR's **absolute path** inside the saved `.rpp`
(just as the `fx_sources` bake absolute sample-library paths). Put the IR at
`src/publisher/fx_sources/ir/<name>.wav` and load it **from there** in REAPER. The
render does not trust the baked path (it went stale on 2026-08-01 and again on
2026-09-17 when the checkout moved, #0240, #0470): it reads only the IR's **file name**
from the chunk, finds that file in `ir/` beside the bus, and writes its path on this
machine into the rendered project (`publisher.reverb_ir.render_bus_text`). So the IR
must be committed in `ir/` under the same name, and the bus `.rpp` never needs
re-saving after a move.

### 4.2 The track

One empty track, fader at **0 dB**, **no** sends, receives, or media items (the
generator writes the receives itself and strips items). FX chain, in order:

1. **Pre-delay** — `JS: Time Adjustment Delay` (`delay/time_adjustment`):
   - `Delay Amount (ms) = 30`
   - `Wet Mix (dB) = 0`
   - `Dry Mix (dB) = -120`  ← this mutes the undelayed copy, so the plugin passes
     **only** the 30 ms-delayed signal. (A serialized `30 0 -120 0` is correct,
     not a mute of the bus.)
2. **ReaVerb** — *Add → File* → the IR at its permanent path. Set **Dry = −inf**;
   Wet sets the room's level (the chamber bus −12 dB; the organ bus 0 dB, its IR
   calibrated instead, §3.5). The bus must be wet-only; if ReaVerb's own dry leaks,
   the bus adds a 30 ms-delayed dry copy of every voice — an audible slap — and the
   render refuses it (`publisher.reverb_ir`; the chamber bus leaked until
   2026-09-25, §3.5). The IR must be
   wet-only too: if it holds its source's direct pulse, load the copy
   `tools/derive_wet_ir.py` writes, never the measured file (§2.2, §3.5).
3. **ReaEQ** — band 1 = **High Pass ~180 Hz**; last band = **High Shelf ~9 kHz,
   −4 dB**.

Save as a **project** to `src/publisher/fx_sources/reverb_bus.rpp`. Its own
render/FLAC settings are irrelevant — the render inherits those from the first
instrument `fx_source`, never from the reverb bus.

### 4.3 What the render does with it

The generator only takes the **first `<TRACK>`** of this project (its FX chain),
clones it, strips its identity, and renames it "Reverb Bus". So the file needs
just that one configured track; everything else in the project is ignored.

---

## 5. Wiring it in

### 5.1 Enable the room

In [`reaper.yaml`](../../reaper.yaml), point `reverb_bus` at the saved project:

```yaml
reverb_bus: "src/publisher/fx_sources/reverb_bus.rpp"
```

`null` disables reverb entirely (no aux is built; per-voice `send` is ignored) —
a valid, explicit configuration, not an error. A repo-relative path is resolved
against the repo root, so a committed bus travels with the repo; an absolute path
overrides per machine. The path is checked **at render time**, not load time.

### 5.2 Set per-voice depth

Each voice's send lives on the consort descriptor
([`data/consorts/*.yaml`](../../data/consorts)); the field is `send`, a number
in **`[0, 1]`** (out of range throws). It is the receive level into the shared bus
= apparent depth. `send` defaults to `0.0`, so **enabling the bus alone does
nothing** until the consorts carry sends — that is the one easy-to-miss step.

Gentle-room starting point (tune by ear — these are soft targets, not settings):

| Voice role            | `send` | Why                                   |
|-----------------------|:------:|---------------------------------------|
| Lead / soprano        | ~0.15  | drier, most present, up front         |
| Inner voice           | ~0.18  | a touch back                          |
| Bass / continuo floor | ~0.22  | furthest back, anchors the room       |

For a "just a touch of realism" mix, keep them all modest — a little shared room
is far more convincing than a lot.

---

## 6. How the render assembles the room

The render is a **single in-project pass**, not a two-pass stem bounce: the dry
voice tracks and the one wet aux live in the same generated project and render
together, headless, so the whole thing is reproducible from the `.rpp` without
re-triggering the samplers.

Entry point: [`tools/reaper_render.py`](../../tools/reaper_render.py) (invoked by
[`src/publisher/render.py`](../../src/publisher/render.py) `render_flac`). Given a
performance `.human.mid` and an consort:

1. Each voice becomes a track cloned from its `fx_sources` prototype, with the
   static pan and the mix-level `<VOLENV>` (§5.2/§5.5).
2. If `reverb_bus` is set, `_reverb_aux_node` clones the saved reverb track,
   strips its identity, and emits **one `AUXRECV` per voice** — receive volume =
   that voice's `send` (linear). Dry stays on the voice track; wet lives only on
   the bus.
3. `build_project` asserts **exactly one** aux with sends (the single-bus
   invariant, §5.4) and rejects a per-track reverb.
4. REAPER renders the project to FLAC via `-renderproject`.

The data path: `ConsortVoice.send` →
[`ConsortMix.sends`](../../src/mix/consort_descriptor.py) → `VoiceTrackSpec.send`
→ `AUXRECV`. The planner never sees `send` (it is a render field, kept off
the planner's `FormationBinding`), so reverb cannot perturb the engraved music.

**Determinism.** Convolution is deterministic — no RNG — so the reverb stage is
consistent with A005/A008. It sits past the engraving boundary (like the
humanisation pass), operating on rendered audio; it never touches a note.

Render a piece through its consort:

```
python tools/reaper_render.py --mid <piece>.human.mid --consort recorder_duo --out mix.flac
```

Pass `--no-render` to write only the `.rpp` and inspect the routing before
rendering.

---

## 7. Verifying and tuning

- **Audition, then adjust the sends.** Depth is judged by ear; render, listen,
  nudge the per-voice `send` values, re-render. Start subtle.
- **Slap test (the one thing the `.rpp` can hide).** If ReaVerb's dry was not
  muted, the wet bus carries a pre-delay-length (30 ms) delayed dry copy of each
  voice. The render now refuses such a bus (it reads ReaVerb's Dry out of the chunk);
  the IR's own direct sound is the other source of a copy, and only a render shows
  it: cross-correlate a wet render against a dry one (the level check below).
- **Tail check.** The reverb tail should decay in about the IR's RT60 (~1.5 s for
  St Margaret's). A much longer tail means too-wet an IR or too much send.
- **Level check (the measurement for a new room).** Render one short note through the
  consort with the room and with `--no-reverb`, both `--no-normalize`, and subtract:
  the difference is the bus's return. At the consort's send, its late tail should sit
  near the chamber bus's (−15 dB against the dry at send 0.25, one organ 16th; the
  organ room −14 dB) and it should hold no copy of the dry louder than about −15 dB
  (cross-correlate it with the dry: the chamber's strongest is −23 dB, the organ
  room's floor reflection −14 to −16 dB). A new room more than a few dB above that
  is uncalibrated, whatever its RT60.

### Troubleshooting

| Symptom                         | Cause                                   | Fix                                            |
|---------------------------------|-----------------------------------------|------------------------------------------------|
| No reverb at all                | `reverb_bus: null`, or all `send` = 0   | set the path; add sends to the consort        |
| Render refuses: "passes ReaVerb's DRY signal" (a discrete 30 ms slap on attacks) | ReaVerb Dry not muted | `publisher.reverb_ir.with_reaverb_gains(..., dry=0.0)`, or ReaVerb Dry = −inf and re-save the bus |
| Muddy / boomy low end           | HPF too low, or too much send           | raise the return HPF; lower sends              |
| Smeared, washed-out             | IR too reverberant (RT60 too long)      | pick a drier IR / config; lower sends          |
| Every note doubled ~40 ms late, room louder than the instrument | the IR holds its source's direct pulse (a near position), and the bus is uncalibrated | derive a wet-only, calibrated copy (`tools/derive_wet_ir.py`, §3.5) |
| Render aborts naming `reverb_bus` | path set but file missing at render   | the `.rpp` must exist at the configured path   |
| Render aborts: "convolves with 'x.wav', which is not in ...ir" | the bus names an IR not committed in `ir/` beside it | commit the IR there under that name (with attribution, §3.3), or `--no-reverb` |
| "one shared reverb bus" assert  | more than one aux with sends            | never build a per-track reverb (§5.4)          |

---

## 8. References

- Spec: [`docs/Tier4_Specs/render_mix.md`](../Tier4_Specs/render_mix.md) §2 (the
  A005-boundary split), §3 (`reaper.yaml`), §5.4 (the shared reverb bus), §5.5
  (per-voice base tracks).
- Code: [`tools/reaper_render.py`](../../tools/reaper_render.py) (`_reverb_aux_node`,
  `build_project`), [`src/mix/reaper_host.py`](../../src/mix/reaper_host.py)
  (`ReaperHost.reverb_bus`), [`src/mix/consort_descriptor.py`](../../src/mix/consort_descriptor.py)
  (`ConsortVoice.send`, `ConsortMix.sends`).
- Tests: [`tests/reaper_render_test.py`](../../tests/reaper_render_test.py)
  (`check_reverb_is_one_bus_with_a_send_per_voice`, `check_no_reverb_means_no_aux`).
- Config: [`reaper.yaml`](../../reaper.yaml) (`reverb_bus`), the consorts under
  [`data/consorts/`](../../data/consorts).
- IR library: OpenAIR, `https://www.openair.hosted.york.ac.uk/`.
