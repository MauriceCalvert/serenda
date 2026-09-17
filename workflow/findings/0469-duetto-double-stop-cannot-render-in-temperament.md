---
id: 469
slug: duetto-double-stop-cannot-render-in-temperament
severity: high
disposition: implemented
scope: publisher.temperament, publisher.sfz_temper, tools.reaper_render, tools.certify_temperament
rules: [L021, L030]
blocked_by: []
---

# A duetto whose pseudo-third double-stop fires cannot be rendered: one channel cannot bend both notes

## Problem

The duetto's Device D (`episode.pseudo_third`, `pseudo_third_voice: true` in `data/genres/duetto.yaml`,
bicinium_genre.md S3.3a) deliberately puts a **double-stop in one voice**: over the 10th exchange,
the lower line is doubled a diatonic tenth above at the same onset and duration, in the same voice.
The composer, the checker (`theory.voice_line`) and the engraver all treat that as legal.

The render did not. Since #0366 (`732eb5f2`) the temperament was a pitch-wheel event on each voice's
own MIDI channel (`publisher.temperament.temper_track`), and concurrent notes on a channel that need
different bends were refused (L021: never approximated). A tenth almost always joins two pitch classes
with different Werckmeister III offsets. The wheel values were C 480, D 160, E 80, F 240, F# 400, G 0,
A 320, B 160 (C#/D# 80, G#/A# 160). Among the diatonic tenths of G major only B-D share a value. So
every duetto in which Device D emits a double aborted at render.

The render design took the opposite for granted. performance_render_model.md S9 item 3 said "Voices
are monophonic by invariant (`humanisation/performable.py`)" and "each voice channel sounds one note at
a time on every consort". Device D breaks that invariant by design, and nothing reconciled the two:
- the E010 checker passes the piece (the double-stop is legal there);
- the temperament certificate was keyed per voice channel and had no notion of a second note on it.

## Evidence

Operator run, 2026-09-17, master `8f82ade2`:

```
compose --genre duetto --out d:\downloads\serenda\duetto --seed 1 --render
```

- The compose is clean: 47 bars, 0 errors, 7 warnings.
- The render aborts in `temper_track`: "tick 55088, channel 1: note 54 starts while [38] still sound,
  and they need different temperament bends".
- `duetto_G_1.mid` (before humanisation) already carries both notes on track 2 / channel 1 at tick
  55080. So does `duetto_G_1.note`: bar 29 beat 3.75, track 1, F#3 (54) and D2 (38), both 0.125. It is
  the only same-voice simultaneity in the piece.
- D2 + a diatonic tenth = F#3, so the pair is the Device D double: the 3-beat burst, cut down by the
  device's own parallel-perfect and coincidence gates to one sixteenth.
- The trace shows bar 29 inside the episode's exchanged reps: "rep 3 ... realised by certified
  exchange (scheduled interval)".

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --out <dir> --seed 1 --render
```

## Options considered

- (a) **The double on its own channel**, through the same voice's fx_source. A workaround on the bend
  transport, not a cure: a released note's tail was still retuned by the next bend, and a voice carrying
  pitch-wheel data (vibrato) still could not be tempered.
- (b) **Refuse Device D at compose** on a consort that renders in temperament. Changes the music to suit
  the tuning.
- (c) **Bend-compatible doubles only.** Lets tuning choose notes. Listed for completeness.
- (d) **Tune the instrument, not each note** -- chosen by the operator ("is that the canonical solution?"
  -> "yes, measure first, then implement"). A temperament is fixed per key; an SFZ region's own `tune=`
  can carry it for every note, however many sound.

## Resolution (2026-09-17, branch `s/temperament-in-patch`)

**Measured first.** Sforzando's Scala field never reached the audio (#0366), so `tune=` had to be proven
before anything was built. The English harpsichord's patch was tuned key by key and its probe rendered
with NO bends through the tuned copy and through the library's own, read with the certificate's reader:

| keys | slope | fit |
|---|---|---|
| 29-40 | 0.998 +/- 0.001 | 0.025 cents |
| 41-52 | 1.000 | 0.005 cents |
| 53-64 | 1.000 | 0.004 cents |
| 65-76 | 1.000 | 0.003 cents |
| 77-88 / 78-89 | 1.001 | 0.005-0.006 cents |

A4 414.12 Hz both ways (A carries no offset). Fractional cents apply: whole-cent rounding would scatter
~0.3 cents.

**Built.**
- `publisher.sfz_temper.temper_patch` splits every region into one region per key it answers, with
  `tune=` = the region's own sample correction (inherited or its own) plus the key's tempered offset.
  It reads full SFZ scope (global/master/group/region, `key=`, note names, several opcodes a line). It
  refuses `transpose`, `pitch_keytrack`, `note_offset`, `octave_offset`, `pitch`, `#include` and `#define`
  -- none of the 19 loaded patches uses one.
- `publisher.temperament` keeps the A-anchored offsets and labels them (`werck3 on C`). It writes each
  tuned copy beside its library patch as `<patch> (werck3 on C).sfz` (idempotent), and
  `assert_tuned_patch` refuses the library patch, a copy tuned to another temperament, and a stale or
  hand-edited copy. The bend writer (`temper_track`, `temper_midi`), the wheel-span check
  (`assert_patch_bends`), `publisher.bend_delivery` and `reaper.yaml` `tuning.bend_range_cents` are
  deleted; a leftover `bend_range_cents` is refused at load.
- `tools/reaper_render.py` repoints every voice track's Sforzando slot at its tuned copy
  (`rpp_sforzando.repoint_text`), and its gate checks every slot of the written project before the
  certificate. No temperament travels in the MIDI.
- The certificate key hashes the tuned copies and records the 12 offsets instead of wheel values;
  `tools/certify_temperament.py` renders the probe through the tuned and the library patches.
- #0460 updated: every switched layer is now tuned by construction; only the layers' own
  `pitch_random` stays unmeasured.
- **The fill cap is lifted** (operator, 2026-09-17, "lift the fill cap"): `MAX_FILL` is 2.0 again and
  `exordium_perf._connection_fill` (a repeated pitch releases at its re-attack) is restored. The shipped
  fills stay at 1.0; restoring a connection is an ear call. #0382 (archived) records it.

**Certified.** All 16 consorts re-certified through the tuned patches (`harp` stays uncertified by ruling, #0421),
every one CERTIFIED. By consort, the band slopes, their largest fit scatter and A4:
- VCSL, no per-note detune: harpsichord / harpsichord3 / harpsichord4 0.999-1.001 (fit <= 0.01 cents,
  A4 414.1), clavichord 0.998-1.000, organ 0.998-1.003, piano 0.999-1.002, baroque_recorder_duo
  1.000-1.008, recorder_alto_bassoon 0.988-1.008.
- with a VPO voice (`pitch_random`): florence 0.973-1.066, flute_cello 0.955-1.062, flute_harpsichord
  0.996-1.054, oboe_violone 0.983-1.012, sinfonia_trio 0.972-1.037, violin_cello 0.948-1.032, violin_duo
  0.971-1.040, violin_solo 0.940-1.071 (standard errors <= 0.045, fit <= 1.08 cents).
- A4 414.1-416.5 Hz throughout. These match the bend certificates they replace.

**Confirmed.** duetto seed 1 (the repro's own `.human.mid`, unchanged) rendered through the
`harpsichord` consort. The gate reports "2 patch slot(s) tuned to werck3 on C" and REAPER renders it. The
double-stop no longer refuses. `tools/measure_temperament.py` on the FLAC:
- mix 0.83 cents RMS against Werckmeister III versus 3.51 against equal;
- voice 1: 1.19 versus 3.37;
- voice 2: 1.17 versus 3.53;
- all three IN TEMPERAMENT.

The render was made with `--no-reverb`: both reverb buses name their impulse response at the repo's old
location, and every reverb render refuses before REAPER. That is a separate problem, filed as #0470.
