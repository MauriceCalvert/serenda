# Bowed-string dynamics: velocity, CC1, keyswitches, and the within-note envelope

How Sérenda makes a **sampled bowed string** (the Virtual Playing Orchestra
violin) sound like a bow on a string instead of "a wind with no attack". This is
the render/humanisation side of the problem — the notes are already composed; the
question is how the performance layer drives the sampler so a held note breathes,
a fast note bites, and the dynamics don't swing wildly.

Normative specs: [`../Tier4_Specs/performance_render.md`](../Tier4_Specs/performance_render.md)
(the render-target dialect) and [`../Tier4_Specs/render_mix.md`](../Tier4_Specs/render_mix.md)
(the consort mix / articulation `fill`). This guide is the *how* and *why*, and
the acoustic + industry evidence behind the numbers; those specs are the *what
must hold*. Architectural home: [`humanisation.md`](humanisation.md) (the whole
performance pass). Everything here sits **past the engraving boundary**, so it is
performance data, not composition — the A005 determinism law bounds the engraved
`.note`, not this layer (operator ruling 2026-06-22).

> **Origin.** This guide was written from a 2026-07-12 debugging thread that took
> the VPO violin from "mushy / halfway between an oboe and an alto recorder" to a
> bowed détaché. The section numbers below follow the order we actually learned
> it: the industry method, the acoustics, what the sample library really is, then
> the four levers we built.

---

## 1. The problem, stated precisely

A hand-built diagnostic — `C4 E4 G4 C5` (rest) × 3, played normal / staccato /
legato at **constant** dynamics through the raw `-SOLO-PERF` (sustain) patch —
came out as *"notes at different lengths, but no bounce, no bow: halfway between
an oboe and an alto recorder."* Note-lengths reached the sampler (articulation
worked), but the **timbre** had no attack.

The trap was the word *constant*. A flat-velocity, flat-CC test is exactly the
condition that strips a bowed sample of everything that makes it read as a bow —
because on this library both the attack transient **and** the bright dynamic
layer are driven by controllers we had pinned flat. The rest of this guide is why,
and what to drive instead.

---

## 2. The industry method: three controllers, three jobs

The settled canon for programming sampled orchestral dynamics (see
[§11 References](#11-references)) is that **velocity, CC1 and CC11 do three
different jobs and must never be conflated**:

| Control | Job | Applies to |
|---|---|---|
| **Velocity** | note-on **attack** — *which* short sample fires and how hard the bow bites | **short** articulations: détaché, staccato, spiccato, pizzicato |
| **CC1** ("Dynamics", mod wheel) | crossfades **dynamic layers** — changes **timbre + volume together** (pp = dull/soft, ff = bright/raspy) | **long** articulations: sustain, legato |
| **CC11** (Expression) | *secondary volume only* — no timbre change; fades to true silence; mix balance | everything |

Rules that recur verbatim across the guides:

1. **Split by articulation length.** Short → velocity, long → CC1. Velocity
   cannot decrescendo a note that is *already sounding*, which is why sustains
   need a continuous controller.
2. **Ride, never draw.** A mouse-drawn straight CC1 diagonal reads as synthetic
   — "the ear detects the mathematical perfection". Perform it (hand jitter
   humanises), then clean up.
3. **Shape every long note.** Real bowed notes start under, move, and taper — no
   flat sustains.
4. **Order of operations.** Neutral CC11 (~50 %) → get velocity in the ballpark →
   draw the dynamic arc with CC1.
5. **Timing.** A small **negative track delay** (−10…−40 ms) offsets the sample's
   attack latency; soft-quantise 70–85 %, not 100 %.

### 2.1 The catch that decides everything

That canon assumes a **multi-dynamic-layer library** (Spitfire / VSL / OT) where
CC1 crossfades pp→ff *samples*. A velocity-mapped freeware patch may have **no
CC1 crossfade at all** — then CC1-riding is wasted effort and velocity (or a
CC-driven low-pass `cutoff`) is your only real dynamic axis. **So before writing
any CC1 automation, read the actual `.sfz`** and grep it for `xfin_` / `xfout_`
(velocity/CC crossfades) and `cutoff`. What you find there — not the canon —
tells you which controller is live. For VPO the answer is a surprise; see §4.

---

## 3. The acoustic ground truth: the bowed attack

The measured reference is **Guettler & Askenfelt (1997)**, the acceptance-limit
study for bowed-string attack transients ([§11](#11-references)). A bowed note does
**not** speak instantly: the string first slips chaotically in a **pre-Helmholtz
transient** before the tone locks into stable Helmholtz motion. Their perceptual
acceptance limits (open G string):

- **≤ 50 ms** (≤ 10 periods) — a clean "prolonged-period" attack;
- **up to ~90 ms** (≤ 18 periods) — tolerated for "multiple-flyback" attacks;
- **~200 ms** (≈ 20 periods) — heard as a **fault** (a botched, too-slow attack);
- violin **body rise time ≈ 16–18 ms** when driven at the bridge.

That window is the whole game: **shorter than ~10 ms sounds synthetic / clicky;
longer than ~90 ms is the "wind, no bow" of §1.** Real players live at 10–50 ms.

### 3.1 Envelope by articulation

The amplitude-vs-time shape a real bowed note traces, by articulation:

| Articulation | Attack (to speak) | Peak shape | Body / sustain | Release |
|---|---|---|---|---|
| **Sustain / legato** | 50–100 ms, soft S-curve | swells *after* onset (messa di voce) | 80–90 %, never flat | 300–600 ms |
| **Détaché** (our KS default) | 20–40 ms | clean, slight settle | ~85 %, steady | 150–300 ms |
| **Accent / marcato** | 10–20 ms, **overshoot to 100 %** then drop | the "bite" *is* the overshoot | settles ~70–75 % | 250–400 ms |
| **Spiccato / staccato** | < 10 ms, percussive | spike, no sustain phase | decays straight to 0 | short (bow off string) |

Two mechanisms this table separates, which must not be confused:

1. **The attack transient is baked into a good sample.** For détaché / spiccato,
   leave the amp-envelope attack at ~0 and let the recording's own onset speak.
   Adding `ampeg_attack` *re-softens* the note — that is precisely what turns a
   violin into a flute. Use `ampeg_attack` only to *lengthen* a too-sharp onset
   toward the 50–100 ms sustain figure, never to sharpen.
2. **The swell is a performance gesture, not an amp envelope.** The messa di voce
   arc happens over the *whole* note under player control; the amp envelope can't
   produce it. It has to be a **CC1/CC11 ride (or a volume LFO)** across the
   note's duration — a humanisation-layer job.

The trap to avoid is a flat `ampeg_sustain=100` behind a slow attack — that is a
synth pad. Real strings are **attack-in-the-Guettler-window → settle → shaped
body → ring-off**, every note slightly different.

---

## 4. What VPO actually is (read the `.sfz`, per §2.1)

Grepping `P:/Virtual-Playing-Orchestra3/Strings/1st-violin-SOLO-PERF-KS-C2.sfz`
(and its component patches) on 2026-07-12 gave a picture that **contradicts the
canon's freeware assumption**:

- **`gain_cc1 = 34`** — CC1 adds up to **+34 dB** of gain. It is a pure *volume*
  rider (no layer crossfade), and it is hyper-sensitive: a CC1 span of ~43/127
  (the range our phrase contour used) is **~11 dB of swing**. This is a large
  part of why early renders sounded like the volume "varied wildly".
- **`amp_veltrack = 60`** — velocity still controls ~60 % of amplitude.
- **`xfin_lovel = 63, xfin_hivel = 127`** — VPO **does** have dynamic layers, but
  they are **crossfaded by VELOCITY**, not CC1: a soft layer below velocity 63,
  a brighter layer fading in to 127. So on VPO, **velocity changes timbre + attack**
  (compounded by `ampeg_vel2attack = -2`, i.e. *higher velocity → faster attack*),
  and **CC1 is volume only**.
- Violin compass floor is MIDI **55** (G3), so the keyswitch keys (§5) at MIDI
  36–41 never collide with a played note.

So the job assignment on VPO is a re-map of the canon, not the textbook one:

| note type | dynamic axis on VPO | canon slot |
|---|---|---|
| **short** (staccato KS) | **velocity** — layer + bow-bite + attack sharpness | "short → velocity" ✓ |
| **long** (sustain KS) | **CC1** — shapes the sounding note (volume only) | "long → CC1" ✓ |

The two failure modes we hit both fall out of this table:

- **"Wind, no bow"** = the §1 flat-velocity test sat velocity in the *soft* layer
  with a *slow* attack (`ampeg_vel2attack`), and pinned CC1 flat — every mechanism
  that says "bow" was switched off at once.
- **"Volume varies wildly"** = CC1 (11 dB from `gain_cc1=34`) *and* the note
  velocity (via `amp_veltrack=60`) were **both** carrying the humanised phrase
  dynamic — the loudness was counted twice — on top of an consort-balance duck
  (CC7) that was ducking the violin behind a partner that wasn't in a solo render.

---

## 5. Lever 1 — articulation by keyswitch

VPO's `-SOLO-PERF-KS-C2` patch bundles four articulations behind out-of-range
**keyswitch keys** (`sw_default = c2`, range c2–f2):

| keyswitch | MIDI | articulation |
|---|---|---|
| c2 | 36 | Performance (sustain / legato) — **default** |
| c♯2 | 37 | Performance Tremolo |
| e2 | 40 | Staccato |
| f2 | 41 | Performance Pizzicato |

Pick the **C2** variant over C3: the C2 switches sit ≥ 15 semitones below the
violin floor (G3 = 55), so they can never collide with a played note; we emit the
switch notes programmatically, so keyboard ergonomics (the only reason C3 exists)
are irrelevant.

Sérenda's keyswitch pipeline was **already built** before this thread — the only
gap was target *data*. The chain:

- Abstract labels `{legato, tenuto, staccato, non_legato}` are derived per note
  from the analysis context ([`../../src/humanisation/articulation.py`](../../src/humanisation/articulation.py),
  `articulation_label`), keyed by humanised onset tick by `humanise_with_articulation`
  (one `NoteArticulation` record per note: the label, the gate's shaping, the written rest)
  ([`../../src/humanisation/engine.py`](../../src/humanisation/engine.py)).
- The render target declares `artic_mode: keyswitch`
  ([`../../src/humanisation/target.py`](../../src/humanisation/target.py), `RenderTarget`), and
  the instrument mix that NAMES that target carries the patch's own `label → MIDI note` map (below).
- The emitter arms the switch **a tick before onset, at velocity 1** (`KEYSWITCH_VELOCITY`,
  a velocity no played note may take; readers tell the two apart through
  [`../../src/midi/midi_played.py`](../../src/midi/midi_played.py)), on the
  voice's own channel ([`../../src/exordium/exordium_ccrender.py`](../../src/exordium/exordium_ccrender.py),
  `_append_keyswitch`); the SFZ's `sw_lokey/hikey` layer consumes it, so it selects
  the articulation and never sounds. A keyswitch map names every label (refused at load
  otherwise), so no label plays whichever switch latched last.

The `vpo_ks` target ([`../../data/humanisation/targets/vpo_ks.yaml`](../../data/humanisation/targets/vpo_ks.yaml))
carries the **dialect** of every VPO `-KS` patch (`dynamic.mode: cc` on CC1, `attack_velocity`,
`articulation.mode: keyswitch`); the Philharmonia cello (below) has its own,
[`philharmonia.yaml`](../../data/humanisation/targets/philharmonia.yaml) -- field for field the
same, since its patch also crossfades its dynamics on CC1, but a file of its own so a retune of
one never moves the other (its `amp_veltrack=0` makes `attack_velocity` inert on it). Each
instrument mix NAMES the target its patch speaks (`target:`, 2026-09-29; the operator's
`--target` flag is retired). The switch-note **map is per-instrument**, because each `-KS`
patch places its switch keys at a different octave to clear that instrument's range:

| instrument group | `-KS` patch | sustain | staccato |
|---|---|---|---|
| violin, viola, viol_treble, flute, oboe, trumpet | `…-KS-C2` | c2 = **36** | e2 = **40** |
| viol_tenor, viol_bass (the VPO cello patch as stand-in), bassoon, french-horn | `…-KS-C6` | c6 = **84** | e6 = **88** |
| bass / violone | `…-KS-C5` | c5 = **72** | e5 = **76** |
| cello (NOT VPO since 2026-09-28) | the generated Philharmonia `cello-philharmonia.sfz` | sustained bow **24** | short bow **25** |

The cello left this table's VPO rows when the Philharmonia cello landed (2026-09-28, the
operator on hearing a C3 prelude through it: *"VERY convincing, land it"*); until then it sat
on the `-KS-C6` row at 84/88. Its patch is generated by `tools/prepare_philharmonia_cello.py`
+ `tools/build_philharmonia_cello_patch.py` into `P:\Philharmonia\Cello`: 328 regions, two
RECORDED bows (the short one from the library's 0.25 s takes, else 0.5 s; the sustained from
its 1 s, else 1.5 s), four recorded dynamics crossfaded on CC1, `amp_veltrack=0`, no
`pitch_random`. Its switch keys sit below the cello's compass (C2 = 36), so they never
collide with a played note.

So the map lives in each [`../../data/humanisation/mix/<stem>.yaml`](../../data/humanisation/mix)
`keyswitch:` block ([`InstrumentMix.keyswitch`](../../src/mix/instrument_mix.py)),
never on the target (a target file carrying a map is refused). The emitter arms **the voice's
own instrument map** ([`../../src/exordium/exordium_dialect.py`](../../src/exordium/exordium_dialect.py),
read in `_build_channel_track`) on every route: compose, and `tools/humanise_midi.py --consort`.
Until 2026-09-29 the target also carried a fallback map for the no-mix path, and humanise_midi
armed it -- the violin's 36/40, full-level C2/E2 notes on the Philharmonia cello, and never its
short bow. That fallback is gone, and `tools/reaper_render.py`'s render gate
([`../../src/publisher/render_dialect.py`](../../src/publisher/render_dialect.py)) refuses any
`.human.mid` still armed that way.

> **Mixed KS / non-KS consorts are safe.** A voice whose instrument has an **empty**
> keyswitch map (a VCSL recorder or keyboard, or a plain `-SOLO-PERF` patch not yet
> KS-authored) simply arms **nothing** — the per-voice gate never fires, so no
> switch note sounds on a non-KS patch. This replaced the former piece-global gate,
> which forced every voice under a `vpo_ks` render to be a KS patch.
>
> **The one coupling to respect:** a mix descriptor's `target:` and `keyswitch:` map
> must match the patch its fx_source actually loaded. The maps ship for 12 instruments (11
> VPO, and the Philharmonia cello) and are armed wherever the mix's target is keyswitch-mode.
> The render gate checks the coupling on every render -- the patch's loudness CC against the
> target, its `sw_lokey..sw_hikey` against the map -- so a mismatch refuses instead of
> sounding. The `.rpp` loading the matching switch-keyed patch is the manual REAPER step (§4
> of [`../../src/publisher/_readme.md`](../../src/publisher/_readme.md)); add the map, name the
> target and author the patch together.

---

## 6. Lever 2 — the cc-mode velocity policy (stop the double-count)

On a `cc`-mode target the dynamic rides the CC, so the **note-on velocity is not
the dynamic** — it only sets the sample's attack/layer. But the humaniser writes
the phrase dynamic into *both* the CC1 curve **and** the note velocity; on VPO's
`amp_veltrack=60` that velocity then swings loudness a second time, fighting CC1.

Fix: [`RenderTarget.attack_velocity`](../../src/humanisation/target.py). When set
(cc-mode only — it is forbidden in velocity mode, where velocity *is* the
dynamic), **every played note-on is pinned to that fixed attack weight**; the CC
owns loudness. The keyswitch arming note keeps its own velocity 1, which is why the pin
may not be 1 (`RenderTarget` refuses an `attack_velocity` below `MIN_PLAYED_VELOCITY` = 2). The pin is
applied at emission in [`../../src/exordium/exordium_buildmid.py`](../../src/exordium/exordium_buildmid.py)
(`_build_channel_track`).

`vpo_ks.yaml` sets `attack_velocity: 74` — chosen by ear to sit *just* into VPO's
bright-layer crossfade (`xfin_lovel=63`) for a clean détaché bow-speak, short of
a marcato overshoot (§3.1). Lower = softer / duller layer; higher = a harder
bite. `philharmonia.yaml` sets 74 too, and there it selects nothing: the patch has
`amp_veltrack=0` and no velocity layers, so the pin only keeps the note-on meaningless.

> **Deferred refinement.** A flat velocity discards the per-articulation
> `velocity_boost` in the mix (a staccato's extra bite). The canon says short
> notes *should* take their attack from velocity, so a future policy could be
> `attack_velocity + per-label boost` — a narrow velocity band driven by
> articulation, not by the phrase dynamic. For now the staccato *sample* (via the
> e2 keyswitch) supplies the bite, and flat 74 was ear-approved.

---

## 7. Lever 3 — the within-note envelope: settle, don't bloom

The per-voice dynamic curve ([`../../src/humanisation/curve.py`](../../src/humanisation/curve.py),
`build_dynamic_curves`) is a polyline through the note onsets (each breakpoint =
that note's velocity/127, the phrase contour) **plus a within-note shape** on
long notes.

That within-note shape used to be a **+15 % messa-di-voce bloom** peaking at the
note's middle. On VPO's `gain_cc1=34` that +15 % became an audible ~5 dB
crescendo on *every* long note — the very *"per-note swell on every note (the
wah-wah failure mode)"* the code comment had warned against. The operator's ear
was unambiguous: *"as the note lengthens it gets louder, when it should be the
reverse."*

So the envelope was flipped to a **settle**: hold the attack level, then taper to
~82 % by the note's very end (`_SETTLE_FACTOR = 0.82`, `_SETTLE_POSITION = 19/20`),
**never rising above the onset**. A bowed note loses energy as it sounds. The
onset breakpoint stays at the note's velocity (the byte-identity anchor a
velocity-mode target samples), so only the cc-mode within-note tail changes.

Two subtleties this shape handles:

- **The tail into a louder next note.** A connected note's last sliver ramps to
  the next onset's (higher) level; putting the taper point at 19/20 compresses
  that ramp into the final 5 %, where it reads as *the next note's attack*, not a
  swell of this one.
- **Detachment finishes the job** (§8): once a connected note has a real
  re-attack gap, the tail-ramp falls into silence entirely.

> **Reconciling with §3.1.** The acoustics say sustain/legato *should* swell
> (messa di voce) while détaché *settles*. The current envelope settles
> uniformly — correct for the détaché-dominant line we tuned on, and safe against
> the operator's "no louder" verdict. Making it **articulation-aware** (détaché
> settle vs legato messa-di-voce-then-taper) is the natural next step: the labels
> are already threadable into `build_dynamic_curves` via
> [`../../src/driver_sidecar.py`](../../src/driver_sidecar.py) (`_build_render_curves`,
> which holds both the events and the per-voice labels). It is deferred because a
> legato swell reintroduces a rise the ear must re-approve. See §10.

---

## 8. Lever 4 — detachment (the mix `fill`)

A sustained-library Performance patch in mono/legato mode **glides** between notes
that touch, and re-attacks only across a clear gap. So a near-full note length
smears a connected line into one slur — the operator's *"the legato notes don't
detach"*.

Detachment is the mix **`fill`**: the played length as a fraction of the gap to
the next onset ([`../Tier4_Specs/render_mix.md`](../Tier4_Specs/render_mix.md)
§5.1, [`../../src/mix/instrument_mix.py`](../../src/mix/instrument_mix.py)). It is
applied **at compose time**, baked into the `.human.mid` note-offs (the mechanical
`.mid` has zero gaps; the `.human.mid` has them). Since 2026-09-29 a fill at or below 1 is
the label's length at the note's reference weight -- the mean over its own grid in the bar --
and each note plays `min(1, fill x shaping)`: the humaniser's metric lift, phrase-end breath
and leap detachment, which the fill used to replace (one length per label, the ported #0488),
play under it, and over a bar of one value the fill keeps its mean. The per-label fills for the
violin live in [`../../data/humanisation/mix/violin.yaml`](../../data/humanisation/mix/violin.yaml):

| label | fill | character |
|---|---|---|
| legato | **0.85** | connected bow, but still re-attacks |
| non_legato | 0.80 | the default détaché |
| tenuto | **0.90** | held / sings, a touch longer than legato |
| staccato | 0.38 | spiccato |

The legato/tenuto fills were **lowered** (from 0.95 / 0.98) in this thread: the
old values left only a ~10-tick gap — too small for the Performance patch to
re-attack, so it glided. A bowed détaché re-articulates every note. **The cello's
entry was never followed up** and still held 0.95 / 0.98 until 2026-09-18, when the
same gliding came back as *"mushy"* — it had been nearly inaudible while every fast
note was labelled staccato (§8.1) and those two fills only ever reached a peak or a
cadence. Cutting them to the violin's numbers that evening changed nothing the ear could hear,
and they went back (log 2026-09-18 21:53, round 3). The cello's fills are its own since the Philharmonia cello landed
(2026-09-28): legato 0.95, non_legato 0.90, tenuto 0.98, staccato and default 0.85
([`../../data/humanisation/mix/cello.yaml`](../../data/humanisation/mix/cello.yaml)) — on a
patch whose short notes play a recorded short bow, the label picks the BOW, and the fill only
leaves the gap before the next stroke (§8.1).

### 8.1 Two things a bow does that the table above cannot say

Both were found by the operator's ear on the solo-cello prelude (2026-09-18, the VPO
cello on the since-deleted weave engine:
*"the attacks are ok but it's a bit too staccato, i don't hear the bow changing
strings when playing broken chords. it needs to be more like rostropovitch"*).
Both are physical facts about a bow on a string, so both are data on the
instrument, not a number in the writer.

**On the VPO cello (the cello's sound until 2026-09-28), a fast note detaching by
itself was what saved that patch.** The label chooser calls any note shorter than an
eighth `staccato`, which
is the plucked/struck keyboard's truth (the damper falls, the finger lifts) and on
the face of it wrong for a bow: a 254 ms sixteenth is a détaché stroke, bow on the
string. It was tried both ways on 2026-09-18. Turning the reflex off for the cello
lengthened **726 of 1009 notes** from 0.38 of their time value to 0.82-0.98, and the
verdict was immediate and then repeated: *"mushy ... the other strings are
electronic ... revert"*. The reason was the library: that patch's sustain was a LOOPED
VIBRATO sample. Its recorded attack was the part that sounded like a cello; the body
was a loop with `pitch_random` on top, and every millisecond of held note was more of
it. Short strokes hid it, long ones exposed it — the lowest string tolerated
longest, because its samples carried the most harmonic content.

So on THAT library note length was not the expressive lever, and reaching for it
made the instrument sound less real, not more. What was left was dynamics, timing,
and the ring below; a true détaché needed a sampled détaché — a different library —
not a longer note off that one.

**The different library is what landed: the Philharmonia cello (2026-09-28, the
operator on hearing a C3 prelude through it: *"VERY convincing, land it"*).** The
Philharmonia Orchestra recorded each cello pitch at four bow LENGTHS (0.25, 0.5, 1 and
1.5 s), so the generated patch (`tools/prepare_philharmonia_cello.py` +
`tools/build_philharmonia_cello_patch.py`, 328 regions) holds two recorded bows on switch
keys: **25 the short bow** (the 0.25 s takes, else 0.5 s) and **24 the sustained** (1 s,
else 1.5 s), chosen per note by the same label — `staccato` takes the short bow, every
other label the sustained one. The reflex that calls a fast note staccato now selects a
recorded short stroke instead of cutting a long note short: 204 of the 295 notes of the
F minor seed 1006 he heard play the short bow. Its takes are real bowed notes, with no
loop (`loop_mode=no_loop`) and no `pitch_random`, and a real bowed note needs 100–300 ms
to speak, so the 0.38 fill that hid VPO's loop cut this bow off before it gripped
(2026-09-19, on a 1003-note weave-engine piece: 531 notes played shorter than their
recording's rise; *"the attack is volume only, no bow bite"*). Its fills went up to
0.85–0.98 (§8): a 59 bpm sixteenth sounds ~215 ms of its 254 on average. Since 2026-09-29 the
player's shaping plays under the fill (§8): in the F minor 1006 prelude the short bows range
0.77–0.93 of their gap (weak-sixteenth leaps ~0.80, downbeats ~0.93; mean 0.833 -> 0.820,
median 214 -> 206 ms), and the 13 notes the old pass read as rests in the closing ritardando
are phrased (4 of them ring). Its four recorded
dynamics crossfade on CC1 with `amp_veltrack=0`, so loudness moves timbre and velocity
sets no level — unlike VPO, whose CC1 is a volume rider and whose velocity tracks
amplitude (§4).

**The string the bow leaves goes on ringing — under the line, never over it.** A
broken chord is bowed across the strings, and the string just left vibrates until
the hand takes it again, so its note sounds under the ones above it. That ring is
why one line on a cello reads as two voices; a render that releases every note at
the next onset (0 overlaps in the `.human.mid` delivered on 2026-09-18) cannot produce it.
`string_ring: 1.5` in `data/humanisation/mix/cello.yaml` holds a note the bow
crosses **up** away from half of the next note long; which string a note is stopped
on is read from the cello's own authored string set (C2/G2/D3/A3 —
`mix.mix_string_ring`), never from an interval invented here.

The direction is the whole lesson. The first build (2026-09-18: the VPO cello, on the
deleted weave engine) rang across **every** crossing —
440 of 1002 pairs, 307 of them on the top two strings — and the verdict was
immediate: *"mushy. the bass string is barely acceptable, the other strings sound
like an electronic synthesiser"*. Two sustained upper notes a few cents apart (that
patch added `pitch_random=12`) beat against each other, which is chorus, which is the
synthetic tell; and a ring left above the line covers it instead of supporting it.
Ringing only where the bow crosses UP left **197** rings on that piece, 2.3 a bar, none
above G3 — the bass under the figure, which is the effect the music is after. On the
passage engine's C3 preludes (measured 2026-09-28) it is 3.4–5.1 upward crossings a
bar, every ring starting on the C, G or D string; the F minor seed 1006 he heard and
landed rings 89 of its 295 notes, each of them a short-bow note. On a real
cello the upper string rings too; it is short, the finger lifting damps it, and it
is not what you hear in Rostropovich's 1007.

The mechanism is sound: the Philharmonia patch sets no `off_by` and no polyphony limit
on either bow's group (nor did the VPO sustain group before it), so the two notes
genuinely sound together, and since #0469 put the temperament in the patch there is no
per-channel bend to mistune the held note. The short-bow takes play 0.38–0.93 s from
their start and do not loop, so a ring of one and a half 59 bpm sixteenths (~381 ms)
sounds the take's own recorded stroke and decay — inside every take, only just inside
the shortest.

### 8.2 Open strings: the ring either way, and the strings nobody bows (2026-09-29)

The operator's queue of 2026-09-28 (*"yes, queue it with cello bow"*, amended *"yes, amend it"*;
measured and built 2026-09-29 on his *"yes, measure then render"*): (1) a note played ON an open
string rings whichever way the bow crosses away from it, while a stopped note keeps the
upward-only rule above; (2) the strings nobody is bowing answer the ones that are — sympathetic
resonance, a bank of resonators tuned to the open strings' exact pitches in the render's
temperament. Both are GENERAL, switched on per instrument after he has heard that instrument:
the cello first, the violin later and *"with special care"*; plucked and struck strings never.
Subtle and short, because ringing every crossing was *"mushy... electronic"* (2026-09-18, above).

**Measured first.**

*Where the open strings are, in the two pieces he knows (score, `.note`).* The F minor seed 1006
sounds an open string on 3 of its 295 notes (all G2): 2 cross down away from it, 1 up. The
D minor seed 1006 sounds one on 62 (G2 8, D3 27, A3 27): 15 go on along the same string (the
finger stops it: no ring), 8 cross up (they ring today), **39 cross down**. Every note is a
sixteenth but the last. So rule (1) adds 2 rings to the F minor and 39 to the D minor (A3 20,
D3 15, G2 4) — the D minor's ring rate from 3.9 to 5.5 a bar. At the performance (`.human.mid`)
the two ring 93 and 98 notes today, every one of them upward.

*What an open string does that a stopped one does not* (the Philharmonia takes,
`P:\Philharmonia\Cello`, 741 files; RMS envelope over 10 ms at a 5 ms hop, the bow's end taken as
the last frame within 6 dB of the peak, the decay fitted from the last crossing of peak −10 dB to
that of peak −30 dB). Open strings decay at a median **63 dB/s** (T60 0.95 s; C2 0.93, G2 0.75,
D3 1.67, A3 0.98 s), stopped notes up to D4 at **104 dB/s** (T60 0.58 s): no fingertip damps an
open string, so it rings **1.65 times longer**, in every length the library recorded (0.25 s
bow 67 vs 104 dB/s, 0.5 s 70 vs 118, 1 s 63 vs 104, 1.5 s 31 vs 104). A short-bow open D3
holds −9 to −12 dB of ring for half a second after the bow has left it.

*What the unbowed strings do.* A stopped note whose harmonic lands on an open string's makes that
string ring, and the takes carry it: matched against the SAME harmonic of their stopped
neighbours (±1, ±2 semitones, 4096-point spectra at a 512 hop, 0.05-0.35 s after the bow), the
low-order coincidences decay slower in **6 of 7** cases. The clean ones are a stopped note's 2nd
or 3rd harmonic on an open string's fundamental (D2 → the D and A strings, A2 → the A string):
0.35 s after the bow the coincident partial still sits **16-23 dB under the note's peak**, where
the neighbours' same partial has fallen to 31-37 dB under, and it decays at 20-25 dB/s against
their 46-72. Two consequences. The recordings already hold each note's OWN sympathetic answer —
but only inside that note, and the render cuts every note with a 0.4 s release (`ampeg_release`),
so what no sample can carry is the answer outlasting the note that woke it, under the next ones.
And 16-23 dB under the note is how loud the real instrument's answer is at its strongest: the
ceiling for "subtle", not the target.

**The design.**

(1) *The ring either way.* A note on an open string holds for the instrument's `string_ring`
(1.5, unchanged) when the next note is on ANY other string -- crossing DOWN, 1.25 since 2026-09-30
(`ring_either_way_fill`, §8.4); a stopped note keeps the upward-only rule; a note followed along
its own string keeps its label's fill. No longer fill for an open
string: the ring holds the sample, and the Philharmonia take's own recording carries the open
string's longer tail (above), so the extra length comes from the recording, not a number. Why a
downward ring, vetoed on 2026-09-18, is right here: an open string is the one string no finger
damps (measured, 1.65x), and the chorus that made the veto (two sustained upper notes a few cents
apart, VPO's `pitch_random=12`, a per-channel bend) is gone — the Philharmonia patch tunes no
sample and the temperament is in the patch (#0469). Stopped notes crossing down stay dry, which is
what the veto was about. **Open strings only is the violin family's parameter** (an unfretted
fingerboard: a stopped note is damped by the fingertip); a fretted viol stops at a fret, which
terminates the string as the nut does, so there `every_note` rings either way. The parameter is
authored per instrument mix (`ring_either_way`), today only the cello's.

(2) *The resonator bank.* One comb filter per open string, fed by the instrument's own sound on
its track (after the sampler, before the room): a delay of one period of that string, fed back
through a one-pole lowpass, so it answers every harmonic of the string and lets its high partials
die first — a string, not a metallic comb. Each string is tuned to the pitch the render plays for
that key: `publisher.patch_intonation_reading.declared_hz`, the tempered offset at the host's
reference pitch — C2 62.110, G2 92.849, D3 138.803, A3 207.500 Hz in Werckmeister III at
A4 = 415 — with the loop's lowpass phase delay taken out of the delay line, so the fundamental
is exact (the lowpass leaves the upper harmonics a fraction of a cent sharp, which real strings
are too). It is a JSFX, `src/publisher/fx_sources/jsfx/sympathetic_strings.jsfx`: plain text in the
repo, its parameters written by the render into the voice track's FX chain (REAPER loads a JSFX
only from its own `Effects` folder — an absolute path hangs a headless render on a dialog,
measured 2026-09-29 — so the render installs the committed file at `<REAPER resource>\Effects\
serenda\` and refuses if the copy there differs). Up to six strings (the viols have six).

Three numbers, all per instrument in its mix, and what **subtle and short** means as numbers
(the cello as built 2026-09-29; since 2026-09-30 **0.7 s, 0.175 s at 2 kHz, −30 dB**, §8.4):

| | cello | why |
|---|---|---|
| `decay_s` — T60 at a string's fundamental | **1.0 s** | the open strings' measured free decay (median 0.95 s); the recordings' sympathetic partials ring 2.4-3 s — deliberately shorter: *short* |
| `decay_high_s` at `decay_high_hz` | **0.25 s at 2 kHz** | the upper partials die first, as the stopped notes' do (0.3-0.5 s from D4 up) |
| `level_db` — a steady partial exactly on a string's fundamental is answered this far under itself | **−24 dB** | chosen so the bound below holds with room |

**Subtle, by measurement:** in every half second of the piece the resonance stays at least
**20 dB under the note** (the real answer's strongest, 16-23 dB, is the ceiling), and it dies
60 dB within **1.0 s** of the last note that woke it. On the dry renders of both 1006 pieces,
simulated with the same difference equation before anything was built: D minor RMS −27.9 dB under
the direct, half-second windows median −28.3, 95th percentile −22.6, loudest −20.9; F minor
−28.9 / −31.6 / −23.1 / −20.3. (At −20 dB the loudest windows reach −16.9 and −16.3: not subtle.
A shorter decay at the same level is louder, −25.9 RMS at 0.6 s, because its input coupling must
rise.) The stopped string's own resonator is not silenced while its string is played (the JSFX
sees audio, not which string plays): a note stopped a few semitones above an open string meets
that string's harmonics only at high order, where the answer is tens of dB lower still.

**The switch.** `open_strings.enabled` in `data/humanisation/mix/<instrument>.yaml`, one per
instrument, beside the parameters. It lands **off for every instrument**, the cello included, so
master sounds as it did until the operator has heard it; the render for his ear was made with the
cello's switch on. (The cello's has been ON since 2026-09-30, on his ear, with the numbers of §8.4;
every other instrument's is still off.) The resonator is part of what a certificate measures (it sits after the
sampler), so the temperament certificate keys it when it is on: turning an instrument on stales
the certificate of every consort holding it, and the render refuses naming
`tools\certify_temperament.py --consort <name>` until it is re-measured.

**Predictions, written before the build:**

- P1. Switch off: the F minor 1006 `.human.mid`, its render project and its FLAC are
  byte-identical to master's; the certificates stay current.
- P2. Switch on: the `.note` does not move; the F minor rings 95 notes (93 + the two G2s, bars 2
  and 24), the D minor 137 (98 + 39), and every added ring starts on an open string.
- P3. Switch on, the same `.human.mid` rendered dry with and without the resonator: the
  difference is the resonance alone (REAPER renders this patch bit-identically, measured), and it
  matches the simulation's numbers within 0.5 dB — the JSFX is the simulated filter.
- P4. `cello` re-certified with the resonator in its chain still certifies, every band's
  slope within 0.01 of the resonator-free certificate's.

### 8.3 What the render showed (2026-09-29)

Every prediction held; nothing surprised.

- **P1 held.** Switched off, the F minor 1006 composed from this checkout and from a `git archive`
  of master gave the same `.note`, `.mid` and `.human.mid` byte for byte (and the `.human.mid` is
  the published 009's), the same FLAC bit for bit, and render projects differing only in the
  absolute path of the room's impulse response, which names the checkout that ran it (#0470). No
  effect was installed into REAPER, and every certificate stayed current.
- **P2 held.** Switched on, both `.note` files are unchanged; the F minor rings 95 notes, the
  D minor 137 (+2 and +39, every added ring leaving an open string downward), and the only note
  events that move are those 41 note-offs. The dynamic curve is sampled over every note's sounding
  span (`exordium_ccrender._dynamic_cc_points`), so where a ring now spans a grid point the same
  curve gains a breakpoint there (F minor +2, D minor +9) -- the curve itself is untouched.
- **P3 held exactly.** Rendered dry with and without the bank, the difference IS the simulated
  filter: its residual against the simulation is −85 dB (D minor) and −84 dB (F minor), float
  precision. D minor: RMS −27.95 dB under the note; half-second windows median −28.3, 95th
  percentile −22.6, loudest −20.9. F minor: −28.90 / −31.6 / −23.1 / −20.3. After the last note it
  falls 60 dB in 0.96 s and 0.76 s. Each string answers exactly at its fundamental (0.00 cents,
  −24.0 dB, from the filter's response) and at most +0.66 cents sharp at the 8th harmonic (the A
  string; +0.15 on the C string). The same D minor through the room, loudness-normalised, differs
  from its bank-free render by −30.1 dB.
- **P4 held.** `cello` re-certified with the bank in its chain: CERTIFIED, the four bands'
  slopes 0.9931, 0.9988, 0.9952, 0.9982 against 1.0008, 0.9993, 0.9984, 0.9964 without it — the
  largest move 0.0077, in the band holding the C and G strings. That certificate is not kept:
  master's cello is off, so its certificates are the bank-free ones, and turning the cello on means
  re-certifying (runbook §3) -- done on 2026-09-30 with §8.4's numbers.

The render for his ear, with the cello switched on: the D minor seed 1006, the piece published as
009, same notes, delivered alone to `d:\downloads\serenda\OURS_cello_open_strings_Dm_1006\`. Bob
reads notes, and no note moved: whether the rings and the answer are subtle enough is the
operator's ear, and it stays off on master until he says yes.

### 8.4 More subtle (2026-09-30)

His verdict on that render (in chat, 2026-09-30): *"good but needs to be more subtle"*. The
decision (the supervising session's, named in the log): make BOTH parts quieter and shorter without
touching what he approved before it -- the upward ring's 1.5, the Philharmonia landing's
ear-approved value, stays for every stopped note and every upward crossing.

- **The rings the either-way rule adds** -- an open string the bow leaves for a LOWER string, 39 in
  the D minor 1006, 2 in the F minor -- hold **1.25** of the gap instead of 1.5:
  `open_strings.ring_either_way_fill`, a fill of its own in the block (never an instrument name in
  code, M011), bounded `1 < fill <= string_ring` -- a downward ring sounds OVER the line, the side
  the 2026-09-18 veto was about, so it may never outlast the ring under it. Over a 59 bpm sixteenth
  (254 ms) the open string now sounds ~64 ms into the next note instead of ~127: half the overlap.
- **The bank** answers **6 dB quieter** (`level_db` −24 → **−30**) and dies sooner: T60 at a
  string's fundamental 1.0 → **0.7 s**, and at 2 kHz 0.25 → **0.175 s**, the same quarter of it.
  The shorter decay alone is LOUDER, not softer (§8.2: a string with less time to ring must be fed
  harder to answer a steady partial at the same level), so the −6 dB buys about 4.7 dB of RMS, not 6.

**Predictions, written before the render,** on dry renders of the same two `.human.mid` without
the bank (the 1.25 rings in them), simulated with the JSFX's difference equation as in §8.2
(the same simulation at the old numbers gives §8.3's −22.6 / −20.9 / 0.96 s):

- Q1. Switch off: the F minor 1006 `.note`, `.mid` and `.human.mid` byte-identical to master's
  (a `git archive` baseline run in the same checkout), the render project identical but for the
  room's IR path, and every cello consort's certificate (`cello`, `flute_cello`,
  `violin_cello`) current.
- Q2. Switch on: the `.note` and `.mid` byte-identical to the render he heard; still 137 rings in the
  D minor and 95 in the F minor; every ring leaving an open string downward (39 and 2) held 1.25 of
  its performed gap, and every other ring 1.5 as before, short only where the note's own pitch
  returns first (`_connection_fill`).
- Q3. The bank on the D minor: RMS **−32.1 dB** under the note (was −27.4 on this input); half-second
  windows median **−32.2**, 95th percentile **−27.6**, loudest **−26.0** (−25.97, at 77 s: the
  final D sounding its own string); after the last note it falls 60 dB in **0.62 s**. The F minor:
  −33.5 / −36.1 / −28.1 / −25.8 (at 51.5 s, the C and G strings), 0.66 s. So the halo sits about
  26 dB or more under the cello in every half second -- one window in each piece just short of
  26.0, by 0.03 and 0.21 dB -- and dies within 0.7 s.
- Q4. The rendered bank equals that simulation to float precision, and `cello`, re-certified
  with it in its chain for the render (not kept: master stays off), still certifies.

**What the render showed.** Every number held; one measure of the tail reads shorter, and why.

- **Q1 held.** Switched off, the F minor 1006 composed from this checkout and from a `git archive`
  of master gave the same `.note`, `.mid`, `.human.mid`, `.brief` and `.formation` byte for byte
  (the `.human.mid` is the published 009's), and render projects differing only in the output path
  and the room's IR path; `cello`, `flute_cello`, `violin_cello` are current
  (and the same check refuses `cello` with the switch on: stale, the bank keyed).
- **Q2 held.** Switched on, the D minor `.note` and `.mid` are byte-identical to the render he
  heard. The D minor rings 137 notes: the 39 leaving an open string downward at 1.243-1.250 of their
  performed gap (tick rounding of the humanised onsets), sounding a median **64 ms** into the next
  note (57-74); the 8 open-string upward rings and 90 stopped upward rings at 1.495-1.500, a median
  129 ms (117-150). The F minor rings 95: its 2 downward open rings at 1.244 and 1.246 (61 and 70
  ms), the other 93 at 1.495-1.500.
- **Q3 held.** Rendered dry with and without the bank, the difference is the simulated filter to
  −81 dB (D minor) and −79 dB (F minor). D minor: RMS **−32.05 dB** under the note; half-second
  windows median **−32.2**, 95th percentile **−27.6**, loudest **−25.97** (one window louder than
  −26, the last). F minor: −33.50 / −36.1 / −28.1 / −25.79. Each string's tail peaks within 2
  cents of its pitch.
- **The tail.** In the simulation the answer falls 60 dB in 0.62 s (D minor) and 0.66 s (F minor)
  after the last note. The 24-bit render cannot show the last of that: the bank's output drops
  below the file's least significant bit -- about 115 dB under the loudest note -- 0.60 s and
  0.50 s after it, and the difference of the two renders is exactly zero from there. §8.3's F minor
  0.76 s, read off the render, is most likely the same floor: the old bank simulated on this input
  takes 0.90 s. Either way the answer is gone within 0.7 s.
- **Q4 held.** `cello` re-certified with the bank at the new numbers: CERTIFIED, slopes 0.9975,
  0.9990, 0.9974, 0.9971 against the bank-free 1.0008, 0.9993, 0.9984, 0.9964 -- the largest move
  0.0033, in the band holding the C and G strings (the −24 dB bank moved it 0.0077).

The render for his ear, with the cello switched on: the same D minor seed 1006, delivered alone to
`d:\downloads\serenda\OURS_cello_open_strings_Dm_1006\` in place of the render he heard. No note
moved, so Bob had nothing to read: timbre is the operator's ear.

**His verdict (in chat, 2026-09-30): *"OURS_cello_open_strings_Dm_1006 approved"*. The cello's
switch is ON on master since then** -- the cello only; the violin and every other bowed instrument
stay off (the violin later, *"with special care"*, §10). What that changed:

- Every cello render now plays the downward open-string rings at 1.25 and the bank at 0.7 s /
  0.175 s / −30 dB. The `.note` of every cello piece is byte-identical to what it was -- the ring
  is a played length and the bank is audio -- so only the rendered sound moves, by his ruling: the
  F minor 1006 composed on master before and after has the same `.note` and `.mid`, and its
  `.human.mid` differs in exactly two note-offs -- its 2 downward open rings, the G2s -- and one
  breakpoint of the unchanged dynamic curve, sampled over the longer span (§8.3 P2).
- The bank sits in every cello voice's chain, so the four consorts then holding a cello were
  re-certified with it and their certificates key it: `cello`, `flute_cello`,
  `violin_cello` and the since-retired `violin_isolation` (runbook §3). A change to any number
  in the cello's block stales the certificate of every consort holding a cello -- today `cello`,
  `flute_cello`, `flute_pair_cello` and `violin_cello`.
- The published cello bundles (009 in D minor and in F minor) were rendered with it off. They are
  candidates for a republish, which is his call; nothing was republished with this change.

---

## 9. The isolation rig (auditioning a voice solo)

Auditioning one voice of a contrapuntal piece has two hazards, both handled by the retired violin isolation rig
before the standalone `violin` consort became canonical:

- **Register separation (S10).** Two violins in an invention overlap registers
  and the planner rejects the compose. So the isolation rig pairs the violin with
  a **cello** as an unsounded, register-separating lower voice; render only the
  violin, voice 0 (`reaper_render --voice 0`: `--voice` takes the 0-based consort index).
- **The phantom duck.** The consort-balance **duck** (a CC7 level ride) drops the
  soloed voice under a partner that isn't in the render — audible
  as wild level swings. The rig **neutralises** it: `depth_db: 0.0` against a lead at 0 dB
  (flat CC7 = no ride), `velocity_trim: 0`, and the duck's per-label fills mirror
  the instrument's, so the violin detaches identically whether the balance calls
  it lead or duck.

For a **real consort** the duck is correct and must come back — the rig is only
for isolation.

### 9.1 The diagnostic playbook

The method that found all of the above, reusable for any sampled instrument:

1. **Read the loaded patch.** The fx_source `.rpp` carries the Sforzando VST3
   state as an opaque base64 chunk. Decode the **STATE** chunk (not the whole
   `<VST>` block): base64-decode → find the zlib header `\x78\x9c` (`eJy…`) →
   `zlib.decompress` → grep the bytes for the `.sfz` path. Confirm you loaded the
   patch you think you did.
2. **Then read the `.sfz`** (§2.1 / §4): `xfin_`/`xfout_`, `cutoff`, `gain_ccN`,
   `amp_veltrack`, `ampeg_*`. This tells you which controller is live before you
   automate anything.
3. **Isolate with flat-then-vary tests.** A constant-dynamics articulation test
   isolates note-length from timbre. Then vary **one axis at a time** (strip CC7,
   flatten velocity, change the envelope) via MIDI filters on the `.human.mid` and
   render each — the operator's ear ranks them, which names the culprit.
4. **Solo before consort.** Get one voice right in the isolation rig, then put
   the duck back for the consort.

Renders for audition always go dry, mechanical `.mid` + `.flac` to `D:/Downloads`
(never the `.rpp`); see [`../../src/publisher/_readme.md`](../../src/publisher/_readme.md).

---

## 10. Open problems

- **Articulation-aware envelope** (§7) — détaché settle vs legato messa-di-voce.
  Threadable today; deferred pending an ear pass on the legato swell.
- **Per-voice keyswitch maps** (§5) — **done** (2026-07-12): each instrument's
  switch octave lives in its mix descriptor, gated per-voice, so mixed KS/non-KS
  consorts render safely. What remains is the **manual** step: authoring each VPO
  instrument's `.rpp` to load its `-KS` patch. Per-voice *humanisation* is built
  (2026-09-15, `docs/Tier3_Design/consort_hand_binding.md` §3): each consort voice is
  humanised by its own `profile`. The string duos (`violin_cello`, `flute_cello`) still
  name the treble's profile for both voices -- re-profiling the cello is an ear decision.
- **`attack_velocity` + per-label boost** (§6) — restore a narrow articulation-
  driven velocity band for short notes without the phrase-dynamic double-count.
- **The unused canon levers** — a neutral **CC11** expression trim, a small
  **negative track delay** for attack latency, and **ride-not-draw** jitter (a
  render-time RNG draw is sanctioned here — the A005 exception) are all available
  and untried.
- **The open strings of the other bowed instruments** (§8.2) — the machinery is general, and only
  the cello's block is authored (ON since 2026-09-30, §8.4). The violin is next, *"with special
  care"*: its V1 preludes were released by his ear, so its numbers are measured on its own samples
  (VPO, whose `pitch_random` the §8.1 veto was about) before anything is switched on. Then the
  viola and the viols (`ring_either_way: every_note`, fretted).
- **The quartet** — no string-quartet consort exists yet. Its fx_sources already load
  switch-keyed patches (the viola VPO `-KS-C2`; the cello the Philharmonia patch, switch keys
  24/25, since 2026-09-28), so what a full string consort needs is its consort file and the ear.

---

## 11. References

- **K. Guettler & A. Askenfelt**, "Acceptance limits for the duration of
  pre-Helmholtz transients in bowed string attacks," *Journal of the Acoustical
  Society of America* **101**(5), 1997, pp. 2903–2913. — the measured attack-time
  acceptance window (§3).
- **Sound On Sound**, "The Sampled Orchestra," Parts 1–6 (Part 3 = strings).
  <https://www.soundonsound.com/techniques/sampled-orchestra-part3> — the standard
  DAW-agnostic tutorial (§2).
- **ModWheel**, "Understanding MIDI CCs for Orchestral Programming."
  <https://modwheel.net/guides/understanding-midi-ccs> — the cleanest single-page
  velocity vs CC1 vs CC11 treatment (§2).
- **Evenant**, "Utilizing Dynamics for Realism."
  <https://www.evenant.com/articles/utilizing-dynamics-for-realism> (§2).
- **ProjectSAM**, "Getting Started: Library Basics."
  <https://projectsam.com/getting-started-library-basics/> (§2).
- **VI-Control**, "The difference between Dynamics (CC1) and Expression (CC11)."
  <https://vi-control.net/community/threads/the-difference-between-dynamics-cc-1-and-expression-cc-11.58127/>
  — the community reference the guides echo (§2).
- **Virtual Playing Orchestra 3** SFZ patches (`P:/Virtual-Playing-Orchestra3/`) —
  the primary source read directly for §4 (`gain_cc1`, `amp_veltrack`, `xfin_*`,
  `ampeg_*`, the keyswitch layout).
