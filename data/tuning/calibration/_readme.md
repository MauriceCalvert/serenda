# tuning / calibration

**Every value a GENERATED sample patch carries, as committed data.** A patch our tools build from
single-note recordings sets three things per region -- where it starts (`offset`), how loud it
plays (`volume`) and how it is tuned (`tune`) -- and each is a MEASUREMENT, never a voicing. They
used to live only inside the generated patch on the sample drive, where nobody could review them;
the operator's ruling on the organ's trims (2026-09-25, *"commit the trims as data too"*,
[`../regulation/`](../regulation/_readme.md)) applies to level, tune and start alike.

- `cello_philharmonia.yaml` -- the Philharmonia solo cello, `P:/Philharmonia/Cello/cello-philharmonia.sfz`
  (what `src/publisher/fx_sources/cello.rpp` loads; operator 2026-09-28, *"VERY convincing, land
  it"*): 309 samples in 328 regions, two bows (switch 25 the short bow, 24 the sustained) x keys
  36-76 x four dynamic slots.
  - **Level**, flat to each slot's median -- not a register curve as the harpsichords are
    ([`../regulation/`](../regulation/_readme.md)): pianissimo -41.48, mezzo-piano -37.32, forte
    -31.12, fortissimo -26.86 dB RMS over the first 0.15 s from each region's start. Five takes
    want more than the 12 dB bound and are held at it (76 short-bow pianissimo +17.1, 74 and 47
    short-bow forte +18.8 and +13.6, 40 and 41 short-bow fortissimo -12.1). Until 2026-09-29 the
    builder levelled by SAMPLE, so a take filling two slots sat at the later slot's level in both:
    18 pianissimo-slot regions (short bow keys 40-42, 49 and 51-54; sustained 39-42, 47, 49 and
    51-54) played 4.16 dB high, at mezzo-piano, and the short-bow forte slot of key 51 4.26 dB
    high, at fortissimo. Each region is now levelled to its own slot; that correction is delivered for the
    operator's veto by ear (level is outside Bob).
  - **Pitch**, as the render plays it: every region's `tune` cancels its sample's pitch read
    through the render by `tools/research/probe_patch_intonation.py` (`played`). Tuned instead by the pitch
    prepare reads over each take's body (`cents`, 0.25-2.25 s), the patch read 4.1 cents off at
    the median region, 27 of 328 regions 15 or more cents off and the worst 57 (the short-bow
    fortissimo takes), and the Fm 1006 prelude rendered through it read UNDECIDED against its
    temperament (rms 7.25 cents against a 3.35 separation, E-flat 16 cents sharp of its
    Werckmeister pitch): what the ear gets of a note is the first fraction of a second from its
    region's start, not the body. Probed and corrected (2026-09-29), every region reads within 1
    cent of its declared pitch alone (median 0.22), and the same prelude reads IN TEMPERAMENT (rms
    2.46, A4 415.02).

## The file

Written by `tools/build_philharmonia_cello_patch.py --measure --write` (all but `played`) and
`tools/research/probe_patch_intonation.py --consort cello --write` (`played`); read by
`publisher.patch_calibration_io`; its rules are `publisher.patch_calibration`.

- `patch`, `sample_name` -- the patch the record calibrates, by file name, and its samples' name
  pattern (`{key}`, `{length}`, `{dynamic}`).
- `low`, `high`, `slots` (quietest first), `articulations` (name, switch key, the recorded lengths
  that serve it, best first) -- the grid: one region for every articulation x key x slot.
- `window_s`, `pre_roll_s` -- the measurement: each region starts `pre_roll_s` before its take
  reaches its body, and its level is read over `window_s` from there (`publisher.sample_level`).
  `slot_step_db`, `max_trim_db` -- the level rule: the least a slot stands over the one below, and
  the most a trim may move a take.
- `samples` -- per placed sample its pitch over the take's body (`cents`, from prepare's
  `pitch.yaml`, cents from its key at A4 = 440), its start (`offset`, frames), its level
  (`loudness_db`, full precision: rounding it would move volumes) and its file's `sha256`.
- `played` -- per sample its pitch as the render plays it, cents from its key's DECLARED pitch
  (reaper.yaml's temperament at its reference): the mean over the regions it fills of each one's
  residual less its tune. Every sample or none: a freshly measured record has none, and its patch
  is the loop's starting estimate, tuned by `cents`.
- `slot_levels_db`, and per region its `switch`, `key`, `slot`, `sample`, `volume_db` and
  `tune_cents` -- DERIVED, stored so a reviewer can read them.

**A record is a measurement, not a voicing.** Reading one refuses a region not where the placement
rule puts it over the recorded samples (a slot's own dynamic at the articulation's first recorded
length, else the nearest recorded dynamic, the quieter on a tie), a grid with a region added or
dropped, a sample measured and never placed, and any derived value its rules do not make of the
stored readings. The builder, without `--measure`, measures every sample again and refuses to
write the patch unless every reading agrees (loudness within 0.01 dB, the rest exactly), then
writes it FROM the record; the render probe re-reads `played`.

## Changing it

A changed library, or a changed measurement or level rule, is re-measured deliberately:

```
.venv\Scripts\python.exe tools\build_philharmonia_cello_patch.py --notes P:\Philharmonia\Cello --measure --write
.venv\Scripts\python.exe tools\research\probe_patch_intonation.py --consort cello --write
.venv\Scripts\python.exe tools\build_philharmonia_cello_patch.py --notes P:\Philharmonia\Cello --write
.venv\Scripts\python.exe tools\research\probe_patch_intonation.py --consort cello
```

-- measure, probe the patch that measurement wrote and keep what it played, rebuild from that,
and probe again to confirm (exit 0: the median region within 3 cents of its declared pitch and
none beyond 10 -- thresholds proposed with the probe, not ruled). Then commit the record and
re-certify every consort that loads the patch (`cello`, `flute_cello`, `violin_cello`,
`violin_isolation`: `tools/certify_temperament.py`), since each certificate hashes the patch's tuned
copy. A new machine needs none of that: prepare the samples, then build without `--measure`
(`src/publisher/_readme.md` §9).

## Why not `regulation/`

A regulation record holds per-sample LUFS trims to one target, and its reader
(`publisher.regulation_record`) cannot hold per-region volumes (a take filling two slots carries
two), per-slot targets, tune or start; and `tools/regulate_sfz.py` refuses a patch layered on a
controller, as this one is by design. A patch our tools GENERATE is calibrated per layer by its
own builder, and its record lives here.

## Known, and measured

The shared takes crossfade with THEMSELVES. Where a key recorded no take of a slot's dynamic, the
nearest take fills it, so on 19 regions two neighbouring slots play the same take at two levels,
and the patch's equal-power crossfade (right for two different takes) sums them coherently: across
the handover the level rises to about 1.4 dB over the louder slot's before settling on it (two
takes 4.2 dB apart: the sum of their amplitudes peaks at the root of the sum of their squares).
The pianissimo/mezzo-piano handover of the 18 keys sits at CC1 30-54, which the prelude's CC1
(55-82) never reaches; key 51's short-bow forte/fortissimo handover sits at 76-100, which it
reaches only on an E-flat short-bow note above 76. One crossfade curve per region cannot serve
both of its sides (one coherent, one not), so no per-region fix exists; it is left, measured.

## Outputs

None at render time -- the render loads the generated patch, never this file. It is the input the
builder writes that patch from.
