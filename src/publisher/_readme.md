# `publisher/` — the render & publish edge

This directory is the **infrastructure edge** (A006/A008) where Sérenda's pure,
deterministic composition is turned into something you can *hear* and *hold*: a
FLAC audition render and an engraved PDF (and, opt-in, a score video), bundled under `publish/`. Nothing here
composes music — it voices, records, and packages what the engine already wrote.

It is also where the **one irreducibly manual step** of the whole project lives:
authoring each instrument's sampler state in REAPER (`fx_sources/`). A plugin's
binary state cannot be authored as data, so it stays a human step — everything
else is generated from it. Read [§4](#4-the-one-manual-step-authoring-an-fx_source-rpp)
for that; it's the part you actually *do*.

Normative spec: [`../../docs/Tier4_Specs/render_mix.md`](../../docs/Tier4_Specs/render_mix.md).
Design: [`../../docs/Tier3_Design/render_mix_model.md`](../../docs/Tier3_Design/render_mix_model.md).
Reverb: [`../../docs/Tier5_Guides/reverb_setup.md`](../../docs/Tier5_Guides/reverb_setup.md).
This file is the *operational* overview and how-to; those are the *what-must-hold*.

---

## 1. The pipeline in one picture

```
 compose (the engine, pure)          render (this edge)              publish (this edge)
 ───────────────────────────         ─────────────────────          ────────────────────
 brief ─▶ .note  (engraved score)
         .mid   (mechanical)
         .human.mid (performance) ─▶  REAPER + Sforzando ─▶ .flac ─▶  bundle under publish/
                                      (per-voice fx_sources)          + branded .pdf / .mxl
```

- **Compose** is the engine's job (`src/`, driven by
  [`../../tools/compose.py`](../../tools/compose.py)). It is deterministic and
  timbre-agnostic — it emits notes, not sounds.
- **Render** voices a performance `.human.mid` through an **consort** of
  per-voice Sforzando instruments and records it to FLAC, headless, in REAPER.
- **Publish** runs compose → render → engrave and collects every artifact into
  one dated, branded folder.

Two hard rules the render edge enforces (it throws, never degrades — *fallback is
a sin*):

1. **Renders are always on the `.human.mid`**, never the mechanical `.mid`.
2. **A piece must bind an consort to be rendered.** The
   default-instrument render was retired (2026-07-08); there is no generic
   fallback voice. No consort → loud failure.

---

## 2. The layered model — five pieces per instrument

An instrument is described in **four** places, plus the consort that binds it.
Since 2026-07-12 every piece shares **one stem name** (`violin`, `recorder_alto`,
`harpsichord`, …) so an consort binds `instrument: X` / `mix: X` uniformly:

| Layer | Where | What it holds | Side |
|---|---|---|---|
| **Playability** | [`../../data/instruments/<stem>.yaml`](../../data/instruments) | compass + reach (the octave/compass clamp) | compose |
| **Timbre** | [`fx_sources/<stem>.rpp`](fx_sources) | the opaque Sforzando state: SFZ + tuning + FLAC cfg | render |
| **Articulation** | [`../../data/humanisation/mix/<stem>.yaml`](../../data/humanisation/mix) | played-length `fill` + attack per articulation label | render |
| **Host map** | [`../../reaper.yaml`](../../reaper.yaml) `fx_sources` | stem → the `.rpp` path | render |
| **Binding** | [`../../data/consorts/<name>.yaml`](../../data/consorts) | one voice → {instrument, mix, pan, send, level_db} | render |

The split is deliberate: **playability** feeds the planner (an instrument can be
*composed for* without a sample); **timbre + articulation** are pure render
concerns that never touch a note. See the tessitura reference for the full
instrument compass chart:
[`../../docs/Tier6_Reference/baroque_tessiture.md`](../../docs/Tier6_Reference/baroque_tessiture.md)
(regenerate it with [`../../tools/tessiture_chart.py`](../../tools/tessiture_chart.py)).

---

## 3. What's in this directory

| Path | Role |
|---|---|
| [`fx_sources/`](fx_sources) | **the saved Sforzando projects** — one `.rpp` per instrument (the manual step), plus `reverb_bus.rpp` and the IR under `fx_sources/ir/`. |
| `publish.py` | `publish_piece()` — compose one seed, render, engrave, bundle it. `humanise_profile` shapes the bundled performance only (#0488); each voice's MIDI dialect is its consort mix's (`target:`), so a sustained consort's `.flac` carries its dynamic with no flag (2026-09-29). |
| `publish_work.py` | `publish_work()` -- a MULTI-MOVEMENT work (a capriccio with its fugue inside, `tools/capriccio_fugue.py --publish`): the tool composes, joins and checks it, then this renders and tags the FLAC, engraves ONE PDF book of the movements under their headings and one MusicXML a movement (`.m1.mxl` ..., `output/engrave_book.py`), and bundles it by `publish.py`'s own allow-list and slot allocation. |
| `render.py` | `render_flac()` — shells out to `tools/reaper_render.py` to voice a `.human.mid` → FLAC through an consort. It never passes `--allow-flat-dynamics`: the render gate judges each voice by its own dialect. |
| `render_dialect.py` | the render gate `tools/reaper_render.py` runs on every voice before it builds the project: the MIDI speaks the voice's mix dialect (no switch arm outside its map; a moving dynamic CC and armed switches on a cc / keyswitch voice) and the patch speaks what the mix declares (its loudness CC, its switch range). Replaced `assert_dynamics_present` 2026-09-29. |
| `score_pdf.py` | engrave the branded LilyPond `.pdf` (+ compressed `.mxl`); `engrave_ly` is the one statement of the publish engraving, shared with the score video. |
| `score_video.py`, `video_beatmap.py`, `video_letterbox.py` | the opt-in score video (`--video`, `<stem>.mp4`): the PDF's score engraved with a `\midi` block, scrolled under a cursor by the vendored ly2video ([`../vendor/ly2video/`](../vendor/ly2video/_readme.md), GPL-3, run as a SEPARATE PROCESS and never imported), synced to the bundle's `.flac` by a beatmap built from its `.mid` and `.human.mid` (one tempo per score quarter, notes paired by channel, pitch and order), letterboxed to the band the staves use and muxed over the FLAC with the `imageio-ffmpeg` binary. Every mismatch refuses the publish. |
| `naming.py` | the `NNN_Title_Key_Mode_Consort` bundle-stem + Roman-month date. |
| `flac_tags.py` | write Vorbis comments (title / composer "Sérenda" / date) into the FLAC. |
| `scala.py`, `temperament.py`, `sfz_temper.py`, `recording_pitch.py`, `temperament_measure.py` | the Werckmeister III temperament: the Scala parser, the tuned patch copy every render loads it through (with `sfz_temper.py`, the key-by-key SFZ tuner, #0469), where each note of a recording actually sounds (the per-note FFT), and the per-piece diagnostic reading of those pitches voice by voice (see [§5](#5-tuning-werckmeister-iii--a4415)). |
| `temperament_probe.py`, `probe_shift.py`, `probe_reading.py`, `sfz_keys.py`, `certificate_key.py`, `certificate_io.py`, `temperament_certificate.py` | certifying renders in temperament (#0412): the chromatic probe a consort plays once, the paired spectral shift of each probe note between its two renders, the per-band fit and reference pitch read back from them, which keys a patch can sound, what a certificate is keyed by, certificates as repo data (`data/tuning/certificates/`), and the rule and the render gate. |
| `patch_intonation.py`, `patch_intonation_reading.py` | the intonation probe of a GENERATED patch (`tools/probe_patch_intonation.py`): every region sounded ALONE through a probe copy of the patch (its crossfade replaced by a window of the one CC value it is probed at), then read against its key's declared pitch -- what the temperament certificate cannot see, since its twins cancel each region's own `tune=`. `--write` keeps each sample's pitch as played in the calibration record, which the builder then cancels: the closed intonation loop. |
| `sfz_regions.py`, `sfz_blocks.py`, `sfz_extend.py`, `sfz_regulate.py`, `regulation_record.py` | reading and rewriting SFZ patches: every region with the opcodes it inherits (the one full-scope tokenizer, which `sfz_temper.py` tunes with), the one-opcode-a-line form the rewriters edit, a compass extended by transposing its outermost sample (`tools/extend_sfz_compass.py`), and a rank REGULATED so it sounds even from key to key -- flat to its median (the organ) or onto its register curve (the harpsichords) -- with its trims committed as data (`tools/regulate_sfz.py`, [`../../data/tuning/regulation/`](../../data/tuning/regulation/_readme.md)). |
| `key_evenness.py` | how evenly an instrument sounds from key to key, read from one loudness per key (`tools/measure_key_evenness.py` renders and reads them): its spread, its neighbour JUMPS net of the register trend (a recording artefact at a sample boundary) and the TREND itself in dB per octave (maybe the instrument's character) -- see [§5.1](#51-key-to-key-evenness). |
| `rpp_sforzando.py`, `rpp_sforzando_cegp.py`, `reaper_hidden_desktop.py` | the fx_sources' Sforzando state: repointing the SFZ path baked into an `.rpp` (`tools/fix_rpp_sample_paths.py`), the byte codec of that plugin state, and running REAPER on a desktop no one sees. |
| `sympathetic_strings.py` | the sympathetic resonator bank of a bowed voice whose instrument has its open strings switched on (2026-09-29, render_mix.md §5.7): the sliders the render writes into the JSFX `fx_sources/jsfx/sympathetic_strings.jsfx` (each open string at the pitch the render plays that key, then the mix's decay and level), installing that JSFX where REAPER loads it (its own `Effects/serenda/`), and the bank's certificate key. |
| `reverb_ir.py`, `wet_ir.py` | the reverb buses' rooms: the impulse response a bus convolves with, pointed at the repo's copy for each render (#0240, #0470), and the wet-only copy of an IR with its direct sound removed (`tools/derive_wet_ir.py`). |
| `sample_note_name.py`, `sample_pitch.py`, `sample_level.py`, `patch_calibration.py`, `patch_calibration_io.py`, `sfz_build.py` | building an instrument from single-note recordings: the MIDI key a sample file's name gives it, how far each sample sounds from that key over its body (a harmonic fit; `prepare_philharmonia_cello.py` drops a sample it reads as a semitone off its name and records every other one's offset), where each take starts to speak and how loud it plays from there, the RULES that place every region and derive its level (flat to its own dynamic slot's median) and tune (cancelling its sample's pitch as the render plays it) from the measurements, the committed calibration record those measurements live in ([`../../data/tuning/calibration/`](../../data/tuning/calibration/_readme.md): a hand-edited value is refused, and the builder refuses a record the samples no longer answer), and writing the SFZ -- one region per key per dynamic band per articulation, every value from the record, the dynamics crossfaded on the dynamic CC and the articulations on switch keys. Drives two tools: `prepare_philharmonia_cello.py` + `build_philharmonia_cello_patch.py` (the cello every cello-bearing consort plays since it landed 2026-09-28 -- built 2026-09-19; master played the VPO `cello-SOLO-PERF-KS-C6` until then -- from the only free source that recorded each pitch at several LENGTHS, so a short note plays a short bow). |
| `werck3.scl` | a copy of `data/tuning/werck3.scl` that only the fx_sources' inert Sforzando Scala field names; the render reads the `data/` copy (see [§5](#5-tuning-werckmeister-iii--a4415)). |
| `_paths.py` | path bootstrap. The resolved `.brief` in the bundle is compose's own output (`src/brief/brief_dump.py`, written by the driver at the subject draw). |

The actual render engine — the REAPER project generator + headless
`-renderproject` — is **not** here; it's [`../../tools/reaper_render.py`](../../tools/reaper_render.py)
(a tool, invoked as a subprocess so the domain never imports the infrastructure
adapter, A009).

---

## 4. The one manual step: authoring an `fx_source` `.rpp`

**Why it's manual.** A voice's timbre is a Sforzando (Plogue) instance with an
SFZ patch loaded and a microtuning applied. That state is an **opaque base64
chunk** inside a saved REAPER project. Data can never author it — so you build one
track once, by hand, and the generator *clones* that chunk verbatim across every
voice of every piece. This is the permanent human step (design §8.2).

Each `fx_source` `.rpp` must be a saved **REAPER project** (not a track template)
carrying:

- **one track** with a **Sforzando VST3i** instance,
- the instrument's **SFZ** loaded in it,
- the **A4 = 415** reference pitch (Sforzando SETTINGS → Tuning: *Baroque 415*) — the temperament is not set here (see [§5](#5-tuning-werckmeister-iii--a4415)),
- a **FLAC** `<RENDER_CFG>` (any bit depth: the generator rewrites it at `reaper.yaml` `render_format`, 24-bit),
- **no** media items, sends, or receives (the generator writes pan / level /
  reverb sends itself and strips items),
- the fader at **0 dB**.

### The fast, reliable route — clone and swap

Don't build from scratch; the tuning and the FLAC render config are the fiddly
parts, and an existing `.rpp` already has them. Do this once per instrument:

1. **Open a donor** project in REAPER — e.g. [`fx_sources/viol_bass.rpp`](fx_sources).
   It opens with one Sforzando track already at A4=415 with a FLAC render config.
2. **Open the Sforzando GUI** (double-click the track FX → the sforzando instance).
3. **Swap the patch only** — load the new instrument's `.sfz`. The reference pitch is an
   instance-level setting, so it survives the swap; glance at Sforzando's Tuning readout
   to confirm it still shows *Baroque 415*. Leave the **Scala File** field alone: it does
   not reach the audio (finding #0366), and the render supplies the temperament itself.
4. **Save Project As** → `publisher/fx_sources/<stem>.rpp`. Use **Save Project**,
   not "save track template" — the FLAC `<RENDER_CFG>` only lives in a project,
   and the generator rejects a bare template.

That's it. No panning, channels, MIDI, or reverb — all generated. Then re-certify every consort
that uses the instrument ([§5](#5-tuning-werckmeister-iii--a4415)): a temperament certificate
hashes the fx_source it was measured through, so a re-saved `.rpp` refuses to render until it is.

### Three things that abort the render if wrong

- **It's a project, not a track template** (FLAC format lives in the project).
- **One clean track, 0 dB, no items / sends** (the donor already is).
- **The Sforzando instance stays VST3i and responds on all channels** — the
  generator puts each voice on its own MIDI channel.

### Which SFZ per instrument

The sample libraries are **VPO3** (`P:/Virtual-Playing-Orchestra3/`, orchestral),
**VCSL** (`P:/VCSL-1.2.2-RC/`, baroque-specific) and, for the cello alone, the
**Philharmonia Orchestra** samples (`P:/Philharmonia/`). The exact patch each
`fx_source` loads is noted inline in [`../../reaper.yaml`](../../reaper.yaml). The VPO
fx_sources load the `-SOLO-PERF-KS-*` patches (flute, oboe, violin, viola, trumpet `-KS-C2`;
violone `-KS-C5`; bassoon, horn, and the VPO cello patch that `viol_tenor` and `viol_bass` load as
stand-ins `-KS-C6`) — not `-SEC` (section) or `-staccato`. An
earlier note here said "the plain `-SOLO-PERF`, not `-KS`"; the committed projects have loaded
the `-KS` variants all along (listed by `tools/fix_rpp_sample_paths.py --list`, 2026-09-15).
**The cello is not VPO since 2026-09-28** (the operator's ruling on hearing it: *"VERY convincing, land
it"*; until then `cello.rpp` loaded VPO `cello-SOLO-PERF-KS-C6`, switches c6-f6). `cello.rpp`
loads `P:/Philharmonia/Cello/cello-philharmonia.sfz`, GENERATED from the library's MP3s by
`tools/prepare_philharmonia_cello.py` + `tools/build_philharmonia_cello_patch.py`: 328 regions,
two bows on switch keys (25 the short bow, 24 the sustained, `sw_default=24`) chosen per note by
the articulation label, four recorded dynamics crossfaded on CC1, `amp_veltrack=0` (velocity
sets no level), no `pitch_random`, every region levelled to its own dynamic slot and tuned to
cancel its sample's pitch as the render plays it, every value from its committed calibration record
([`../../data/tuning/calibration/cello_philharmonia.yaml`](../../data/tuning/calibration/_readme.md)). With
no switch key sent each patch plays its `sw_default` layer; a switch is armed for a voice whose
mix's `target` is keyswitch-mode, from that mix's own `keyswitch` map, on every route (compose, and
`tools/humanise_midi.py --consort`), and the render gate (`render_dialect.py`) refuses a MIDI that
arms any other key -- an old `.human.mid` armed at the violin's 36/40 would sound full-level notes on
the Philharmonia patch. None carries a legato trigger, so an overlapping note selects no glide
(finding #0382).

### Moving a sample library

Sforzando stores the loaded `.sfz` as an **absolute path** inside the saved state, so a
library move silences every render that loads it. Don't re-author the instruments:
repoint them with [`tools/fix_rpp_sample_paths.py`](../../tools/fix_rpp_sample_paths.md)
(`--check`, then a dry run, then `--write`). Its rewrite keeps REAPER's frame — the
header's declared state length included — and is render-proven (finding #0367). A repoint
changes the `.rpp` and the patch path every temperament certificate using it was keyed on, so
re-certify those consorts afterwards ([§5](#5-tuning-werckmeister-iii--a4415)).

A repoint rewrites ONLY the slot's SFZ path. Every other saved Sforzando slot state crosses over
unchanged: the reference pitch (`globalTuning`), the polyphony (`poly`), the effect slot and the
switch memory (`sw_last`). So repointing ACROSS patches, not only across drives, is sanctioned
practice: `harpsichord_lute.rpp` was repointed from `harpsichord.rpp` (2026-09-16) and `organ.rpp`
from one organ patch to another (2026-09-21). `cello.rpp` was made the same way from the VPO
cello's slot, so it still carries that slot's saved `sw_last=84`. That is inert: 84 lies outside
the Philharmonia patch's `sw_lokey`/`sw_hikey` 23-26, and the 2026-09-19 certificate probe
sounded 480 pairs a band through exactly this state with no switch sent (the sustained group's
`sw_default=24` answering) — and a render through the consort mix arms 24 or 25 before every
note anyway.

---

## 5. Tuning: Werckmeister III / A4=415

Every render is in **Werckmeister III temperament at A4 = 415 Hz** (the audition
listening condition, operator ruling 2026-07-05). The two halves are applied in two
different places, because only one of them works inside the sampler:

- **The reference pitch, A4 = 415**, is Sforzando's `globalTuning`, set once in each
  `fx_source` (SETTINGS → Tuning: *Baroque 415*) and inherited by every render. It
  reaches the audio — measured.
- **The temperament** is tuned into each voice's PATCH by the render (finding #0469,
  [`temperament.py`](temperament.py), wired into `tools/reaper_render.py`), from `reaper.yaml`
  `tuning:` — the scale (`data/tuning/werck3.scl`, parsed by [`scala.py`](scala.py)) and its
  tonic. Every voice track loads a copy of its library patch, written beside it as
  `<patch> (werck3 on C).sfz`, whose every key's `tune=` is the sample's own correction plus
  the key's tempered offset ([`sfz_temper.py`](sfz_temper.py)). It is anchored on A, so it never
  moves the reference pitch. Measured 2026-09-17 on the English harpsichord's probe: slope
  0.998-1.001, 0.003-0.025 ¢ scatter, fractional cents applied. From #0366 to #0469 it was a
  per-note pitch bend instead, which one channel could not give two simultaneous notes (the
  duetto's double-stop), and which a ringing tail took from the next note.

**Sforzando's own Scala File field does not reach the audio (finding #0366).** From
2026-07-08, when this REAPER pipeline replaced the FluidSynth chain, until the fix, every
render was equal-tempered at A4 = 415 while every document said Werckmeister: measured by
FFT on headless and GUI renders alike, including one with the scale freshly SET. Nothing
had ever measured the output. Leave that field as it is and do not rely on it.

**Every render is certified in temperament before REAPER runs** (finding #0412). Tuning is the
one failure that makes no sound of its own — every FLAC from 2026-07-08 to 2026-09-15 went out
equal-tempered while the documents said Werckmeister III — so `tools/reaper_render.py` refuses
to invoke REAPER until two separate questions are answered, each by one authority:

1. **Does every voice load its patch tuned to the declared temperament?** The Sforzando slots
   written into the project must each name a tuned copy holding exactly its library patch tuned
   (`temperament.assert_tuned_patch`): not the library patch, not a copy tuned to another
   temperament, not a stale or hand-edited copy. Structural and exact.
2. **Does each tuned patch sound its offsets, at full size, in every register, at A4 = 415?**
   The consort's **temperament certificate**, `data/tuning/certificates/<consort>.yaml`
   ([its readme](../../data/tuning/certificates/_readme.md)), measured once per consort and
   current for exactly its voices, patches and tuning
   ([`temperament_certificate.py`](temperament_certificate.py)).

**Why a probe, not the piece.** A sampled instrument can carry tuning of its own the size of the
temperament: every VPO string patch and the flute set `pitch_random=12` (a fresh 0..+12-cent
detune per note in Sforzando), and the VCSL harpsichord's deep bass is hand-tuned in its samples
— its fundamentals there sit at 0.5–4 % of the spectrum, below what a fundamental-peak reading
accepts. No reading of one piece can separate Werckmeister from equal on such a voice (#0409), and
the per-piece reading did worse than abstain: it read the VPO flute decisively EQUAL on a render
whose tuning reached it at full size. So each consort plays a **probe** once
([`temperament_probe.py`](temperament_probe.py)): every key of each voice's sounding compass (its
instrument's compass cut to the keys its patch has samples for, [`sfz_keys.py`](sfz_keys.py)), in
octave bands, 40 notes a key, rendered twice through the consort's own tracks — once through
the tuned patches, once through the library's own. Each note is compared with its twin by cross-correlating their
log-frequency spectra ([`probe_shift.py`](probe_shift.py)), which reads the whole harmonic
spectrum at once and lets everything the samples do on their own cancel. Per band, the slope of
those shifts on the declared offsets is 1 for a tuning sounding at full size, 0 for one that
never reaches the audio ([`probe_reading.py`](probe_reading.py)).

**The rule.** A band certifies when its slope is within 0.25 of 1 by three standard errors and
its keys sit on that line to within a quarter of the offsets' RMS; a voice certifies when every
band does and its declared render sounds A4 within half a semitone of `reaper.yaml`
`tuning.reference_hz` — the reference check nothing made before. Sized from VPO's noise, a band's
slope comes out good to ±0.037-0.042 on the patches that randomise (the VPO flute, violin and
bass, and the VPO cello it was sized on -- the Philharmonia cello that replaced it 2026-09-28 sets
no `pitch_random`);
those that do not (VCSL; the VPO bassoon and oboe, whose default layers have `pitch_random`
removed) read to ±0.0004. Every consort but `harp` is certified: its undamped strings pile up under
the probe's repeated plucks, and by operator ruling it stays uncertified -- so it does not render --
until a genre binds it (#0421).

```
.venv\Scripts\python.exe tools\certify_temperament.py --consort <consort>
```

makes or renews a certificate (a minute to a few; renders in `output\temperament_probe\`). A
missing or stale one refuses the render naming that command; one that does not certify is a
render defect, which re-certifying cannot cure. Stale means: a consort voice's index, mix or
compass changed, an fx_source was re-saved or repointed, a library patch's `.sfz` (and so its
tuned copy) changed, or `tuning:` changed. The REAPER and Sforzando binaries and the sample WAVs are not keyed — **re-certify by
hand after updating REAPER, Sforzando or a sample library** (operator ruling 2026-09-16). Every
render names a consort; one with none is refused, naming `--consort`.

The tuned copy refuses, rather than mistunes, a patch that moves pitch in a way it does not
model: `transpose`, `pitch_keytrack`, `note_offset`, `octave_offset`, `pitch`, `#include` or
`#define` (none of the loaded patches uses one).

```
.venv\Scripts\python.exe tools\measure_temperament.py --flac <x.flac> --mid <x.human.mid>
```

remains as a **diagnostic**: a per-voice reading of one piece's audio (the mix for context, then
every voice; `--voice N` for a stem). A keyswitch arm is not read as a note: the writer reserves
its velocity (`midi.midi_played`), so an arm on another voice's pitch cannot put that voice's
fundamental into this one's reading. It is not the gate, and on a voice whose samples tune
themselves its verdict is not evidence. The Philharmonia cello sets no `pitch_random`, so on the
cello its reading IS evidence: the Fm 1006 prelude read UNDECIDED through the patch as first
landed (rms 7.25 cents against a 3.35 separation, E-flat 16 cents sharp) and IN TEMPERAMENT (rms
2.46, A4 415.02) once every region was tuned to the pitch the render plays
(`tools/probe_patch_intonation.py`, 2026-09-29).

### 5.1 Key-to-key evenness

Every instrument is a sample set recorded note by note, each at whatever level its session gave
it, so a key can pop or a line sink (the organ's top octave sat 5 dB under its tenor until it was
regulated, 2026-09-25). One command reads every measured voice of a consort key by key:

```
.venv\Scripts\python.exe tools\measure_key_evenness.py --consort <consort>
```

Each key of the voice's certified compass is played alone, 8 times, at one fixed dynamic (the
middle of its humanisation velocity window, and a flat CC1 for a VPO patch), through the
consort's own tuned and certified tracks but CENTRED, dry and unnormalised; each note is read as
BS.1770 loudness over 0.2-0.95 s (sustained) or 0-0.5 s (plucked or struck, where the attack is
the loudness). It prints, per voice, the spread, the register trend in dB per octave, every
neighbour jump over 2 dB NET of that trend with the two samples it falls between, the samples'
own stereo balance range (what a panned seat turns into loudness), and a verdict:
`artefact jumps` / `register trend` / `even` (`key_evenness.py`). Readings land in
`output\key_evenness\<consort>.yaml`; the probe render is deleted. A reading is a measurement,
not a fix: a jump is almost always a recording artefact, a trend may be the instrument's
character, and changing either is the operator's call by ear.

---

## 6. The reverb room

Every voice renders **dry**, then feeds **one shared convolution reverb** — a
recording of a real church (St Margaret's, NCEM York) — so the whole consort
sounds as if playing together in one space. Each voice's `send` (in its consort
descriptor, `[0,1]`) sets its **apparent distance**: more send = further back.

A render sounds in exactly **one** room, configured once by hand: the chamber
([`fx_sources/reverb_bus.rpp`](fx_sources), St Margaret's), or the one its consort names with
`reverb_room:` from `reaper.yaml` `reverb_rooms` (the organ plays in the Lady Chapel, St Albans,
`fx_sources/reverb_bus_organ.rpp`); the IRs live in `fx_sources/ir/`. The generator clones the
room's bus and routes one `AUXRECV` per voice. Full concept, IR sourcing, and the one-time bus build:
[`../../docs/Tier5_Guides/reverb_setup.md`](../../docs/Tier5_Guides/reverb_setup.md).
Reverb is **on by default**; render `--no-reverb` for a dry mix.

---

## 7. How to render & publish

### Compose + publish a bundle (the usual path)

```
python tools/compose.py --genre bwv1054 --home-key G --seed 1000 --publish
```

Publishes to `publish/NNN_Title_Key_Mode_Consort/` a full bundle: the `.note`, its
`.formation` (the FORMATION line `tools/bob_sheet.py` gives Bob beside a multi-part
piece), the `.mid`, `.human.mid`, `.trace`, the resolved `.brief`, the **Werckmeister-III /
A4=415 `.flac`** (rendered at 0.4 humanisation through the genre's consort), the
engraved `.mxl`, and a branded LilyPond `.pdf`. `--no-pdf` skips the PDF (the
`.mxl` still ships); `--no-reverb` publishes a dry render; `--index N` targets an
exact slot; `--video` (off by default) adds `<stem>.mp4`, the score scrolling under a
cursor synced to the `.flac` -- when asked for, a video failure refuses the publish. The
genre **must** bind an consort.

> "Publish" always means this procedure into `publish/` — never a hand-copied file
> in Downloads.

### Compose, then render beside it (no publish)

```
python tools/compose.py --genre <genre> --home-key C --seed 1000 --out <dir> --render
```

The plain compose outputs plus `<stem>.flac`, rendered from the `.human.mid` through the
piece's consort by the same `render_flac()` edge publish uses; the `.rpp` is removed. One
seed at a time, after the batch. Refused beside `--publish`, `--mechanical`, and for a
suite/partita.

### Render an existing `.human.mid` (audition an consort, no recompose)

```
python tools/reaper_render.py --mid output/.../piece.human.mid \
    --consort florence --out mix.flac
```

### Compose then render in one shot (skip publish)

```
python tools/reaper_render.py --genre invention --consort recorder_duo \
    --key C --seed 42 --out mix.flac
```

Useful `reaper_render.py` flags: `--no-render` (write the `.rpp` only — inspect
the routing before rendering; no certificate is needed for that), `--voice N` (render a single
1-based voice), `--no-reverb`, `--no-normalize`, `--reaper-config <path>`.

**Levelling.** A **LUFS-I loudness normalise** (ITU-R BS.1770-4 integrated
loudness) to **−23 LUFS** (EBU R128) is applied at the render edge — a single
uniform gain, clamped a hair under full-scale. Deliberately **not** a
peak-normalise, which would re-pin the loudest note and undo the per-voice
`level_db` seats; a LUFS-I normalise moves only the absolute level, so it
preserves the seats while giving every render the same perceived loudness.

**Deliverable convention.** Deliver the rendered `.flac` (and the mechanical
`.mid`), never the `.rpp` — the project is scaffolding.

---

## 8. Adding a new instrument (end-to-end checklist)

To make a new instrument fully renderable, all five layers of [§2](#2-the-layered-model--five-pieces-per-instrument)
must exist under **one stem name**:

1. **Playability** — `data/instruments/<stem>.yaml` (compass + reach). This alone
   makes it *composable*.
2. **Timbre** — `publisher/fx_sources/<stem>.rpp` — the manual REAPER step
   ([§4](#4-the-one-manual-step-authoring-an-fx_source-rpp)).
3. **Articulation** — `data/humanisation/mix/<stem>.yaml` (model it on a
   same-family sibling: bowed strings sustain, winds are tongued, plucked rings).
4. **Host map** — add `<stem>: "publisher/fx_sources/<stem>.rpp"` to
   [`../../reaper.yaml`](../../reaper.yaml) `fx_sources`.
5. **Binding** — reference it from an consort in `data/consorts/` (`instrument`
   and `mix` both = `<stem>`), with its `pan` / `send` / `level_db`.
6. **Certificate** — `tools\certify_temperament.py --consort <consort>` for every consort that
   binds it: no consort renders without a current temperament certificate
   ([§5](#5-tuning-werckmeister-iii--a4415)).

The inventory guard [`../../tests/instrumentation_playability_test.py`](../../tests/instrumentation_playability_test.py)
checks the playability library is complete and correctly shaped; keep it and the
tessitura docs in sync when the instrument set changes.

---

## 9. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `no such .rpp` / render aborts naming a stem | `reaper.yaml` points at a missing file | build the `fx_source` ([§4](#4-the-one-manual-step-authoring-an-fx_source-rpp)) or fix the path |
| "a bare track template… save a project" | the `.rpp` has no `<REAPER_PROJECT>` / FLAC `<RENDER_CFG>` | re-save it as a **project**, not a track template |
| `genre … binds no consort` | publishing a piece with no consort | bind an consort (no default-instrument fallback) |
| render is digital silence | the SFZ didn't load, or the MIDI has no notes | reopen the `.rpp`, confirm Sforzando shows the patch |
| pitch sounds a semitone-ish flat / "wrong" | expected — Werckmeister III at A4=415, not equal-tempered 440 |
| render refuses: consort "has no temperament certificate" | nothing has measured this consort's patches (#0412) | run the command the refusal names: `tools\certify_temperament.py --consort <consort>` ([§5](#5-tuning-werckmeister-iii--a4415)) |
| render refuses: certificate "is stale -- key...: certified …, now …" | something the certificate was measured under changed: an fx_source re-saved or repointed, a patch's `.sfz`, a voice's index / mix / compass, or `reaper.yaml` `tuning:` | re-certify that consort (the refusal names the command) |
| render refuses: certificate "does NOT certify it" | a voice's tuned patch does not sound its offsets at full size (a slope decisively off 1), or sounds another pitch standard | a render defect: report it with the certificate's numbers; re-certifying cannot cure it |
| render refuses: "channel's pitch wheel holds …" / "must sound on channel N" | this piece's bends are not reaching its notes, or a voice plays on another channel than its index | the bend transport is broken (`publisher.temperament.temper_track`, `reaper_render._event_line`); fix it at source |
| render refuses: "… names no consort" | a `--mid` given no `--consort`, or a genre whose YAML binds no `consort:` (invention, hornpipe, prelude_arch, sarabande) | pass `--consort <name>` -- on `reaper_render.py`, or on `compose.py --render` / `--publish`, which then also composes for that consort |
| an organ note above key 89 is silent, or the render refuses the organ's patch as missing | the generated `(up to key 96) (regulated)` copy of the VCSL Renaissance Organ patch (samples stop at key 89) is not written -- typically a new machine | write it with `tools\extend_sfz_compass.py --source <the library's .sfz> --highest-key 96 --write`, then `tools\regulate_sfz.py --source <that copy> --record data\tuning\regulation\renaissance_organ.yaml --write` (the committed trims) |
| a harpsichord note at F1-A1 (keys 29-33) is silent, or the render refuses a harpsichord or clavichord patch as missing | the generated `(down to key 29) (regulated)` copies of the VCSL English patches (samples start at A#1), or the Italian harpsichord's `(regulated)` copy, are not written -- typically a new machine | write each with `tools\extend_sfz_compass.py --source <the library's .sfz> --lowest-key 29 --write` (Normal and Lute), then `tools\regulate_sfz.py --source <that copy, or the Italian library patch> --record data\tuning\regulation\<its record>.yaml --write` (the committed trims) |
| the cello is silent, or the render refuses `P:/Philharmonia/Cello/cello-philharmonia.sfz` as missing | the generated Philharmonia cello patch is not on this disk -- typically a new machine (it is built from the library, never committed) | from the Philharmonia Orchestra's `Strings.zip` at `P:\Philharmonia\`: `tools\prepare_philharmonia_cello.py --archive P:\Philharmonia\Strings.zip --out P:\Philharmonia\Cello` (decodes and measures the samples, writes `pitch.yaml`), then `tools\build_philharmonia_cello_patch.py --notes P:\Philharmonia\Cello --write` (measures the samples again, refuses unless they answer the committed record `data\tuning\calibration\cello_philharmonia.yaml`, and writes `cello-philharmonia.sfz` there FROM it -- the patch the certificates were measured on); if the render then calls a cello consort's certificate stale, re-certify it as the refusal names |
| render refuses: "passes ReaVerb's DRY signal" (a discrete slap on attacks) | ReaVerb's dry leaks into the bus (the chamber bus did until 2026-09-25) | `publisher.reverb_ir.with_reaverb_gains(..., dry=0.0)` on the bus, or ReaVerb Dry = −inf in REAPER; reverb_setup.md §3.5, §7 |
| `.mid` voices ≠ consort voices | the consort binds a different voice count than the piece has | match the consort to the piece's voice count |

---

## 10. References

- Spec: [`../../docs/Tier4_Specs/render_mix.md`](../../docs/Tier4_Specs/render_mix.md)
  (§1 articulation, §3 host, §5.4 reverb bus, §5.5 per-voice tracks).
- Design: [`../../docs/Tier3_Design/render_mix_model.md`](../../docs/Tier3_Design/render_mix_model.md).
- Reverb how-to: [`../../docs/Tier5_Guides/reverb_setup.md`](../../docs/Tier5_Guides/reverb_setup.md).
- Render engine: [`../../tools/reaper_render.py`](../../tools/reaper_render.py) ·
  host adapter [`../../src/mix/reaper_host.py`](../../src/mix/reaper_host.py) ·
  articulation [`../../src/mix/instrument_mix.py`](../../src/mix/instrument_mix.py).
- Instrument compass chart: [`../../docs/Tier6_Reference/baroque_tessiture.md`](../../docs/Tier6_Reference/baroque_tessiture.md).
