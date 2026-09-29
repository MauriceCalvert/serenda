# humanisation

The **humanisation data root**: everything the performance pass (`src/humanisation/`) reads to
turn the deterministic engraved score into a played performance -- metric accent, expressive
timing and dynamics, articulation, and the render-engine dialect. The engraved music is
deterministic (A005); this whole tree governs only the sanctioned performance pass on top of it
(2026-06-22 ruling).

This folder holds TWO files directly -- `metric_weights.yaml` and `balance.yaml` -- plus four
subfolders. Read the subfolder's own `_readme.md` for its schema.

## balance.yaml

**The house render-mix balance numbers** -- the dB values the global rules of `render_mix.md`
section 5.3 apply to EVERY consort, kept as data rather than as constants in the rules' code
(operator ruling 2026-09-18: *"ducking must be data in a yaml, adjustable for each instrument and
voice, not hard-coded"*). Three keys, all required:

- `duck_depth_db` -- how far below the LEADING voice a following voice sits (positive; 2.0 since the
  operator's ear of 2026-09-18). The default a consort, an instrument mix or a single voice may override,
  most specific first (`mix/balance_house.py`).
- `keyboard_bass_seat_db` -- the global left-hand seat: how far the last part of a keyboard body's order
  (its foundation, K9b) sits under its other parts (0.0 since 2026-09-18; it was -3.0).
- `accompanying_keyboard_db` -- the step a keyboard takes under the soloists it accompanies (-6.0).

Loaded by `src/mix/balance_house.py`, its only reader. A missing file, a missing key or an unknown
key throws naming the file: there is no default to fall back to, because the seats and the depth
are the rules themselves.

## metric_weights.yaml

**The per-metre metric hierarchy** (Lerdahl & Jackendoff well-formedness): how strong each
position in the bar is, so the performance pass can lean on strong beats and lift weak ones.
Loaded once by `src/humanisation/analysis_metric.py` (`_load_metric_weights`). A missing or
empty file is **refused** (#0477): without it no metre has a hierarchy and every piece would be
performed flat, which is a degrading fallback (L021) in the one sanctioned non-deterministic pass.

Top level is a mapping keyed by metre STRING (`"4/4"`, `"3/4"`, `"3/2"`, `"2/4"`, `"6/8"`,
`"3/8"`, `"12/8"`, `"9/8"`, `"2/2"`). **A metre absent from the table is refused**, naming the
row to author (#0477, 2026-09-20): it used to give every note the default weight -- flat,
downbeats included -- silently, which is what a hornpipe's 3/2 got until its row was authored
that day (9/8 had got one on 2026-09-17 with the 9/8 prelude). `tests/humanisation_metric_row_test.py`
holds the roster check: every metre a shipped genre can DRAW, read out of the same palette sources
`brief_resolver_metre` uses, must have a row -- so the next metre the roster gains fails a test
instead of rendering flat. Each metre value is a mapping:

- `bar_duration` -- the bar length in whole-note units (`1.0` for 4/4, `0.75` for 3/4, `1.5` for
  3/2). **Read since #0477**: `_metre_row` cross-checks it against the bar length the caller was
  handed (`bar_whole`), so a row authored for the wrong bar -- whose beat positions would then all
  miss their grid and read as the default weight -- is refused instead of absorbed.
- `beats` -- **the load-bearing map.** `{position: weight}`, where `position` is the onset offset
  from the bar line in whole-note units (`0.0` = downbeat, `0.25` = the second quarter of a 4/4
  bar, `0.5` = the mid-bar) and `weight` is `0.0`..`1.0` (`1.0` = strongest, `0.0` = weakest). A
  note whose bar position matches a key (within `HUMANISATION_GRID_EPSILON`) takes that weight.
- `subdivisions` -- `{grid: weight}`: the fallback weight for notes that land on a finer grid than
  any named beat (`0.125` = eighth, `0.0625` = sixteenth, `0.03125` = thirty-second). A note not
  on a named beat but ON a subdivision grid takes that grid's weight; off every grid -> the
  default.

## Subfolders

- `instruments/` -- **per-instrument humanisation PHYSICAL profile.** One file per instrument
  (same stems as `data/instruments/`), giving that instrument's expressive timing offsets and
  dynamic window (velocity range, contour, phrase envelope) and which humanisation models it
  enables. This is the performance FEEL of the player, distinct from `data/instruments/` (its
  physical playability compass) and from `mix/` (its render sound).
- `mix/` -- **per-instrument RENDER-mix settings.** One file per instrument: how a note is
  actually voiced at render time -- played-length fill (legato/staccato), attack velocity boosts,
  the keyswitch layout. The articulation character, as opposed to the timing/dynamics of
  `instruments/`.
- `styles/` -- **shared humanisation STYLE profiles** (`baroque`, `cantabile`): the manners a
  whole performance takes on (rubato shape, notes inegales, metric articulation), merged OVER the
  instrument profile (style wins on a shared key). A style also names the part that sings (`melody:`, an
  owner selector; required, the style's alone; the parts core's K9b).
- `targets/` -- **per render-engine MIDI dialect** (`vpo_ks`, `philharmonia`, `vcsl`, and the
  test fixtures `gm_soundfont`, `sine_baroque`, ...): how the abstract performance curve is emitted
  as MIDI for one engine -- velocity vs CC dynamics, keyswitch vs duration articulation,
  vibrato/pedal CC, chord roll. Named by each `mix/` file's `target:`, never on a command line.

`instruments/` + `styles/` are merged into one `HumanisationProfile` by
`src/humanisation/profile.py` (`load_profile(instrument, style)`); `mix/` is loaded by
`src/mix/instrument_mix.py`; `targets/` by `src/humanisation/target_loader.py`.
