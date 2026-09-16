# `publisher/` — the render & publish edge

This directory is the **infrastructure edge** (A006/A008) where Sérenda's pure,
deterministic composition is turned into something you can *hear* and *hold*: a
FLAC audition render and an engraved PDF, bundled under `publish/`. Nothing here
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
| `publish.py` | `publish_piece()` — compose one seed, render, engrave, bundle it. |
| `render.py` | `render_flac()` — shells out to `tools/reaper_render.py` to voice a `.human.mid` → FLAC through an consort. |
| `score_pdf.py` | engrave the branded LilyPond `.pdf` (+ compressed `.mxl`). |
| `naming.py` | the `NNN_Title_Key_Mode_Consort` bundle-stem + Roman-month date. |
| `flac_tags.py` | write Vorbis comments (title / composer "Sérenda" / date) into the FLAC. |
| `scala.py`, `temperament.py`, `recording_pitch.py`, `temperament_measure.py` | the Werckmeister III temperament: the Scala parser, the per-note pitch-bend retune every render plays it with, where each note of a recording actually sounds (the per-note FFT), and the falsifier that judges those pitches voice by voice — certified, equal, or undecided (see [§5](#5-tuning-werckmeister-iii--a4415)). |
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
- a **FLAC** `<RENDER_CFG>` (the render format the generator inherits),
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

That's it. No panning, channels, MIDI, or reverb — all generated.

### Three things that abort the render if wrong

- **It's a project, not a track template** (FLAC format lives in the project).
- **One clean track, 0 dB, no items / sends** (the donor already is).
- **The Sforzando instance stays VST3i and responds on all channels** — the
  generator puts each voice on its own MIDI channel.

### Which SFZ per instrument

The sample libraries are **VPO3** (`P:/Virtual-Playing-Orchestra3/`, orchestral)
and **VCSL** (`P:/VCSL-1.2.2-RC/`, baroque-specific). The exact patch each
`fx_source` loads is noted inline in [`../../reaper.yaml`](../../reaper.yaml). The VPO
fx_sources load the `-SOLO-PERF-KS-*` patches (flute, oboe, violin, viola, trumpet `-KS-C2`;
violone `-KS-C5`; cello, bassoon, horn `-KS-C6`) — not `-SEC` (section) or `-staccato`. An
earlier note here said "the plain `-SOLO-PERF`, not `-KS`"; the committed projects have loaded
the `-KS` variants all along (listed by `tools/fix_rpp_sample_paths.py --list`, 2026-09-15). With
no switch key sent each plays its `sw_default` layer; a switch is armed only through a
keyswitch-mode target, from each instrument mix's `keyswitch` map. None carries a legato trigger,
so an overlapping note selects no glide (finding #0382).

### Moving a sample library

Sforzando stores the loaded `.sfz` as an **absolute path** inside the saved state, so a
library move silences every render that loads it. Don't re-author the instruments:
repoint them with [`tools/fix_rpp_sample_paths.py`](../../tools/fix_rpp_sample_paths.md)
(`--check`, then a dry run, then `--write`). Its rewrite keeps REAPER's frame — the
header's declared state length included — and is render-proven (finding #0367).

---

## 5. Tuning: Werckmeister III / A4=415

Every render is in **Werckmeister III temperament at A4 = 415 Hz** (the audition
listening condition, operator ruling 2026-07-05). The two halves are applied in two
different places, because only one of them works inside the sampler:

- **The reference pitch, A4 = 415**, is Sforzando's `globalTuning`, set once in each
  `fx_source` (SETTINGS → Tuning: *Baroque 415*) and inherited by every render. It
  reaches the audio — measured.
- **The temperament** is played by the render itself, as a per-note pitch bend on each
  voice's own MIDI channel ([`temperament.py`](temperament.py), wired into
  `tools/reaper_render.py`), from `reaper.yaml` `tuning:` — the scale
  (`data/tuning/werck3.scl`, parsed by [`scala.py`](scala.py)), its tonic, and the
  patches' pitch-wheel span. It is anchored on A, so it never moves the reference pitch.

**Sforzando's own Scala File field does not reach the audio (finding #0366).** From
2026-07-08, when this REAPER pipeline replaced the FluidSynth chain, until the fix, every
render was equal-tempered at A4 = 415 while every document said Werckmeister: measured by
FFT on headless and GUI renders alike, including one with the scale freshly SET. Nothing
had ever measured the output. Leave that field as it is and do not rely on it.

**The render verifies its own tuning, voice by voice.** Tuning is the one failure that makes
no sound of its own, so `tools/reaper_render.py` measures every FLAC it writes against the
notes each voice played ([`temperament_measure.py`](temperament_measure.py)) and **refuses the
render unless every voice is certified in the declared temperament**. A synthetic
equal-tempered signal and the pre-fix render both read EQUAL. A `--voice` render is measured
against that voice alone, and names that voice in its refusal; a render too thin to carry a
verdict (six pitch classes of eight measurable notes each) is refused as unverifiable, not
passed.

Two ways this gate used to certify what it had not shown, both closed by #0409:

- **It read the MIX.** A per-pitch-class median over every voice at once is an average, and a
  consort passed at 2.22 cents while voices inside it read equal-tempered — the well-behaved
  voice carried the others through. `measure_voices` now reads the same recording once per
  voice, against only that voice's notes.
- **It decided on a bare comparison.** "Whichever hypothesis fits better" is not a verdict when
  the audio sits further from the winner than the two hypotheses sit from each other.
  `is_decisive` demands that separation; without it a 0.49-cent difference between two
  five-cent residuals was reported as EQUAL for a voice that demonstrably does follow the
  bends. A voice that cannot be read is now **UNDECIDED**, and refused rather than passed.

```
.venv\Scripts\python.exe tools\measure_temperament.py --flac <x.flac> --mid <x.human.mid>
```

It prints the mix for context and then every voice, and exits 0 only when every voice is in
the declared temperament; `--voice N` reads a single stem. The render also refuses, rather
than mistunes, the two things one pitch wheel cannot serve: concurrent notes on one voice
needing different bends, and a patch whose wheel spans other than the declared range.

**What a sampled instrument's own tuning does to this** (#0412, open for an operator ruling).
The bends reach every voice — proved by rendering a stem twice, once with the temperament and
once with an equal scale, and correlating the per-pitch-class difference with the declared
offsets (harpsichord bass r = 0.73; VPO flute r = 0.79). But some patches carry tuning the
measurement cannot see past, so their voices read UNDECIDED and the render refuses:

| patch family | what it adds | effect |
|---|---|---|
| VCSL harpsichord, treble and middle | nothing | certifies at 1.2–2.7 cents |
| VCSL harpsichord, deep bass | a real instrument's hand-tuned bass strings, sampled | UNDECIDED |
| every VPO patch | `pitch_random=12` — a ±12-cent random detune per note — plus per-region `tune=` of ±5–7 cents, on vibrato sample sets | UNDECIDED |

---

## 6. The reverb room

Every voice renders **dry**, then feeds **one shared convolution reverb** — a
recording of a real church (St Margaret's, NCEM York) — so the whole consort
sounds as if playing together in one space. Each voice's `send` (in its consort
descriptor, `[0,1]`) sets its **apparent distance**: more send = further back.

There is exactly **one** room ([`fx_sources/reverb_bus.rpp`](fx_sources) +
`fx_sources/ir/`), configured once by hand; the generator clones it and routes one
`AUXRECV` per voice. Full concept, IR sourcing, and the one-time bus build:
[`../../docs/Tier5_Guides/reverb_setup.md`](../../docs/Tier5_Guides/reverb_setup.md).
Reverb is **on by default**; render `--no-reverb` for a dry mix.

---

## 7. How to render & publish

### Compose + publish a bundle (the usual path)

```
python tools/compose.py --genre bwv1054 --home-key G --seed 1000 --publish
```

Publishes to `publish/NNN_Title_Key_Mode_Consort/` a full bundle: the `.note`,
`.mid`, `.human.mid`, `.trace`, the resolved `.brief`, the **Werckmeister-III /
A4=415 `.flac`** (rendered at 0.4 humanisation through the genre's consort), the
engraved `.mxl`, and a branded LilyPond `.pdf`. `--no-pdf` skips the PDF (the
`.mxl` still ships); `--no-reverb` publishes a dry render; `--index N` targets an
exact slot. The genre **must** bind an consort.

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
python tools/reaper_render.py --genre invention --consort baroque_recorder_duo \
    --key C --seed 42 --out mix.flac
```

Useful `reaper_render.py` flags: `--no-render` (write the `.rpp` only — inspect
the routing before rendering), `--voice N` (render a single 1-based voice),
`--no-reverb`, `--no-normalize`, `--reaper-config <path>`.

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
| render refuses: a voice is "EQUAL TEMPERAMENT" | the tempering bends did not reach that voice's audio — the failure that went unheard for ten weeks (#0366) | `tools/measure_temperament.py --flac <x.flac> --mid <x.human.mid>` prints the per-pitch-class reading for every voice; `--voice N` for one stem |
| render refuses: a voice is "UNDECIDED" | that voice's audio cannot answer the question — its patch carries tuning of its own (a hand-tuned harpsichord bass, VPO's `pitch_random`) that is as large as the temperament (#0409) | not a render fault: the bends are there. Awaiting an operator ruling (#0412); render through the two-hand `harpsichord` consort meanwhile |
| render refuses: "only N pitch classes carry 8+ measurable notes" | the render is too short (or too thin) to measure its temperament | render the whole piece; a fragment cannot be verified ([§5](#5-tuning-werckmeister-iii--a4415)) |
| discrete slap on attacks | ReaVerb's dry leaked in the bus | see reverb_setup.md §7 (ReaVerb Dry = −inf) |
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
