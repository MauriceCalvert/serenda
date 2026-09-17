---
id: 467
slug: entry-window-chord-tie-breaks-to-a-root-that-never-sounds
severity: medium
disposition: open
scope: planner.harmonic_planner_windows._chosen
rules: [E010]
blocked_by: []
---

# An entry window's chord ties on coverage and breaks the tie to a root that never sounds

## Problem

`compose --genre invention --home-key Dm --seed 1000` (branch `s/inversion-free-counter`, 2026-09-17) warns
`bar 9: chord_not_stated -- the iv of D minor plans D G A#, but G never sounds in bar 9 beats 1-2`. The same warning
recurs at bars 18, 24 and 27 of Am/Dm/Gm 1000. The same bars warned on master's composes before #0463, with a
different countersubject.

Bar 9 beats 1-2 sound D5 C5 B♭4 A4 over B♭3, D3, A2. The entry-window chooser (`_chosen`, #0462) scores each
candidate by `cover`, the sounding time its chord tones take in the window:
- iv (G B♭ D) covers B♭3 1/4, D5 1/8, B♭4 1/8, D3 1/8 = 5/8.
- VI (B♭ D F) covers the same 5/8.

The tie keeps the first in `_ROOT_PREFERENCE` (1, 5, 4, 6, ...), so iv wins. Its root G never sounds, while VI's
root B♭ is the bass. The checker then reports the chord the plan chose as not the chord heard.

## Analysis (summary, not traced beyond `_chosen`)

`cover` counts chord tones but not WHICH tone. A third and fifth weigh the same as a root, so two triads a third
apart tie whenever the window sounds only their two shared tones. The fixed preference order then decides, blind to
the bass.

Questions for the session:
- **Bach.** In the imitative corpus, when a half-bar's pitch content fits two triads a third apart, which does the
  labelled harmony take? Is it the one whose root is in the bass, or the one whose root sounds at all? Read
  `data/mined` first.
- **The rule.** Does the tie break on the sounding root (or bass), or does `cover` weight the root?
- **Reach.** Every block-rendered entry window in every genre planned through `entry_protos`. Moving a label moves
  the episodes and figures planned against it, so the fix goes to the ear.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Dm --seed 1000 --out output\f0467 --no-pdf --mechanical
```

`.trace`: `L2h Harmony bar 9 Dm iv PD`. Fault list: `chord_not_stated` at bars 9, 18, 24 and 27.

## Why its own session

It is the harmonic planner's chord choice for every entry window, independent of the counter-line that exposed it
here. The rule needs a corpus measurement, and the change reaches every imitative genre's harmony.
