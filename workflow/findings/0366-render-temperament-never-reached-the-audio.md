---
id: 366
slug: render-temperament-never-reached-the-audio
severity: high
disposition: implemented
scope: publisher.temperament
rules: [L021, E007]
blocked_by: []
---

## Problem

Every rendered `.flac` since **2026-07-08** was **equal-tempered at A4 = 415**, while every
document, the runbook, the publish bundle and the audition memory said Werckmeister III. The
temperament was meant to live in each fx_source's Sforzando Scala microtuning
(`scala="…werck3.scl"`), and that setting never reached the audio. Nothing measured the output,
and an equal-tempered render plays perfectly well, so the failure made no sound of its own.

The break is the pipeline change, not a later edit. `fc765ea1` (2026-07-08, *consort suite +
REAPER/sforzando FLAC render pipeline*) replaced the FluidSynth chain of `62017f15`
(2026-07-06), which applied the temperament as a MIDI Tuning Standard key table and **was**
FFT-verified (A4 415.25 Hz, C4 248.50 Hz), and deleted `tools/tuned_render.py` and
`tools/tuning_scl.py`. The Sforzando route that replaced it was assumed, never measured.

## Evidence

Harness: a per-note FFT of the recording against the MIDI it played, scored against both
hypotheses. It was validated before it was trusted: a synthetic signal built at Werckmeister III
reads Werckmeister at 0.03 ¢ RMS and rejects equal temperament at 8.00 ¢.

| render (invention C/1000, harpsichord) | configuration | result |
|---|---|---|
| headless | fx_source as committed — `scala=` path stale since `73fcd79f` | equal, 2.29 ¢ |
| headless | operator re-saved `harpsichord.rpp`: path correct and existing | equal, 2.29 ¢ |
| GUI render | the same project, from REAPER's own Render dialog | equal — byte-identical size |
| GUI render | scale explicitly re-loaded with **SET** on both voice instances | equal — **MD5-identical** to the previous |

Throughout, `globalTuning` — the A4 = 415 reference — **was** applied: every note landed within
±60 ¢ of 415-based pitch. Sforzando reads its Settings, applies the reference pitch, displays the
Scala file as loaded, and does not apply the scale.

Two red herrings, recorded so they are not re-chased:
- The stale absolute `scala=` path (baked before `73fcd79f` moved `publisher/` under `src/`) is
  real, but a correct, existing path changes nothing.
- Re-pointing that path by rewriting the plugin state makes the render **silent** (#0367). It is
  not a repair route.

## Repro

On a tree before this fix:
1. `.venv\Scripts\python.exe tools\reaper_render.py --mid <x.human.mid> --consort harpsichord --allow-flat-dynamics --out <x.flac>`
2. `.venv\Scripts\python.exe tools\measure_temperament.py --flac <x.flac> --mid <x.human.mid>`
   → `VERDICT: EQUAL TEMPERAMENT`, exit 1.

## Resolution

The render now plays the temperament itself, as a **per-note pitch bend** on each voice's own
MIDI channel — the mechanism `performance_render_model.md` §9.3 names for engines without
native well-temperament. The fx_sources keep only the A4 = 415 reference pitch, which Sforzando
demonstrably applies.

- `reaper.yaml` `tuning:` — REQUIRED, no default: `scale` (`data/tuning/werck3.scl`), `tonic`
  (C), `bend_range_cents` (200); parsed into `mix.reaper_host.TuningSpec`.
- `src/publisher/temperament.py` — A-anchored per-pitch-class offsets from the Scala scale (the
  anchoring the FFT-verified MTS chain used, so the reference pitch never moves). `temper_midi`
  puts a pitch-wheel event before each note that needs a different bend than its channel holds,
  on the same tick; note timing is byte-exact.
- `tools/reaper_render.py` — tempers every render, on both the consort and the `--template`
  path (the `--template` path was deleted 2026-09-16 by operator ruling, #0412; every render now
  names a consort). **`pitchwheel` was added to the event serialiser**, which had dropped wheel events
  silently, so no bend could ever have reached REAPER before.
- Refusals, never approximations (L021): a voice already carrying wheel data (the vibrato
  collision); concurrent notes on one channel needing different bends; a patch declaring a wheel
  span other than `bend_range_cents`. All 21 patches declare no span, so the SFZ default 200
  applies — checked statically; the resulting bend size is confirmed by measurement for the
  harpsichord only.
- `src/publisher/temperament_measure.py` + `tools/measure_temperament.py` — the falsifier
  (E007): exit 0 only when a recording is in the declared temperament. It finds the reference
  pitch rather than assuming it, and ships must-reject fixtures: an equal-tempered signal,
  silence, and a truncated recording.

**Verified by one confirming render** (invention C/1000, harpsichord consort):

| render | RMS vs equal | RMS vs Werckmeister | A4 | verdict |
|---|---|---|---|---|
| pre-fix | 1.94 ¢ | 4.28 ¢ | 414.74 Hz | EQUAL, exit 1 |
| with the retune | 4.51 ¢ | 2.09 ¢ | 414.55 Hz | IN TEMPERAMENT, exit 0 |

The residual under the winning hypothesis is the same ~2 ¢ real-audio floor in both readings,
so the bend arrives at the correct size; a wrong span would leave both residuals large.

**What this does not cover** (CLAUDE.md *Designing*):
- A released note's tail still sounding when the next note's bend arrives is retuned by the
  difference (at most ~12 ¢ in Werckmeister III). Per-voice channels cannot avoid that. Per-note
  channels (MPE) can, once Sforzando's per-channel wheel behaviour is verified.
- Chords within one voice that need different bends are refused, not rendered. No live consort
  produces them today — voices are monophonic by invariant (`humanisation/performable.py`), and
  only the unbound `harp` mix uses a connecting `fill > 1` — but a genre that does will refuse
  loudly until MPE lands.
  **[Correction 2026-09-15, finding #0382]** "only the unbound `harp` mix" was wrong. Every
  sustained consort's `balance.duck.default_fill` was 1.02 (`sinfonia_trio`, `violin_cello`,
  `flute_cello`, `oboe_violone`, `recorder_alto_bassoon`, `piano`, `harp`; `florence` 1.15), so
  their ducked notes overlapped the next onset and this refusal fired on every one of them. The
  fills were taken back to 1.0 and the loader now refuses a fill above 1 (operator ruling
  2026-09-15).
- Only the harpsichord consort was rendered and measured. The string and wind consorts take the
  same code path, and each carries its own SFZ pitch LFO (vibrato) that the measurement would
  have to see through.
  **[Correction 2026-09-16, finding #0409]** That caveat was right, and it is now measured. The
  string and wind consorts do take the same code path and their bends do arrive — but their
  audio cannot be READ: every VPO patch sets `pitch_random=12`, a ±12-cent random detune on
  every note, which is the size of the whole temperament, on vibrato sample sets. A real
  harpsichord's hand-tuned bass does the same to its own deep register. Those voices are now
  refused as UNDECIDED rather than handed a verdict.
- **[Correction 2026-09-16, finding #0409]** The confirming render above is a reading of the
  MIX — one per-pitch-class median over both hands at once. An average certifies a render in
  which one voice is untempered and another carries it, so this table could not have detected
  the failure whose absence it was asserting. Re-measured per voice on the same consort and
  genre the claim does hold (voice 1: 2.10 cents from the declared scale against 3.63 from
  equal; voice 2: 2.72 against 3.74), so #0366's verdict stands. Every render now reads voice by
  voice, and a voice the measurement cannot separate is refused.
- **Every ear verdict formed on a FLAC between 2026-07-08 and this fix was formed in equal
  temperament.** Which of them to revisit is the operator's judgement.
