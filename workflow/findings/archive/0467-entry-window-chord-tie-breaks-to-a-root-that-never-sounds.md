---
id: 467
slug: entry-window-chord-tie-breaks-to-a-root-that-never-sounds
severity: medium
disposition: implemented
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

## Operator ruling 2026-09-21

**PREFER THE SOUNDING BASS.** When two chords fit a bar equally well, the tie is broken by the note
the BASS is actually playing.

It is the smallest change that removes a real disagreement between the plan and what is heard, and
it touches only bars that are genuinely tied. The four warned bars of the minor invention go clean.

Weighting the root above thirds and fifths everywhere is REFUSED: it would change bars that are not
tied today, so the blast radius is far wider and more pieces move for no additional gain.

Leaving it as a warning is REFUSED: the chosen label DRIVES the figuration written over it, so a
label that disagrees with the ear is not cosmetic -- it decorates four bars against a chord nobody
hears.

Note for the session: because the label drives figuration, harmony can move wherever an entry sits
on a tie. Measure which bars actually change before committing, and read the result.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Resolution

Implemented as the operator ruled. `planner.harmonic_planner_windows._chosen` now ranks each admitted
candidate by `_fit` = (the sounding duration its chord covers, whether its ROOT is the note the bass is
playing), so cover still decides first and alone and the bass breaks a TIE and nothing else. The bass is
`planner.harmonic_planner_sounding.bass_pc`: the lowest note sounding as the window opens, or the lowest of
its first onset group when the window opens in a rest -- the same rule the corpus interpreter reads Bach's
bass by (`corpus.tools.canonical.interpret_windows.bass_at`); the two layers share the definition, not the
code. His two refusals are honoured: the root is NOT weighted above thirds and fifths anywhere else, and
the label is not left disagreeing with the ear.

**Bach, measured first** (the finding asked for it; `tools`-free read of `corpus/canonical.db`, the 15
two-part inventions BWV 772-786, over THIS chooser's own windows, candidates, warrant and cover). Labels
from `tHarmony` -- the T2 beat-window identifier, which names a root from pitch-class MASS alone and
WITHHOLDS on an exact root tie, so an ambiguous window's root comes from its flanking context and never
from its bass, which is what makes the comparison non-circular:

- of the **102** windows where this chooser's cover ties, **44** carry a label that is one of the tied
  roots (58 are labelled a root outside the tie -- the identifier names sevenths this chooser has no
  candidate for);
- of those 44, that root **SOUNDS in the window in 43/44** -- so the answer to the finding's question is
  *the root that sounds*, and the silent-root reading is 1 in 44;
- the fixed `_ROOT_PREFERENCE` order agrees with Bach in **16/44**;
- a tied candidate is rooted in the bass in **54/102**; that candidate is already the order's pick in 29,
  and MOVES the label in **25**. In those 25, Bach backs the **bass** pick **10**, the **order** pick
  **0**, another tied root 1, and a root outside the tie 14.

**The repro in this finding is STALE and its four bars are already gone.** On master
`invention Dm 1000 --mechanical` reports 0 errors, 9 warnings and ONE `chord_not_stated`, at bar 2 -- not
at 9, 18, 24, 27. The finding was filed on `s/inversion-free-counter` with a different countersubject and
#0463 has since changed it. Bar 2 is not a tie at all: the subject's G# leaves `force_dominant` V the only
candidate the warrant admits, so no tie-break can reach it and its silent root E is the WARRANT path, a
separate question. `invention Dm 1000` is byte-identical under this change.

**Population census, 282 pieces** (invention x 8 keys x seeds 1000-1004; duetto x 8 keys x seeds 1000-1028;
sinfonia, prelude and minuet as controls), every piece composed before and after:

- **51 pieces move**: 39 in the LABEL alone (byte-identical notes -- an entry's notes come from the subject
  pair, not from its chord, so a re-label changes the checker's verdict without changing a note) and 12 in
  the notes;
- `chord_not_stated` **740 -> 709 bars**, total warnings **1371 -> 1324**, error-clean **203 -> 203**, and
  **not one piece worse on any count**. Every control is byte-identical: canons, dances, preludes,
  episodes, cadences and figuration never reach the entry path, and the woven sinfonia plans from the pair.
- Every one of the 12 note-level moves is the same event: a minor duetto's bar 2, where the label goes
  `VI` -> `V/iv` over an A bass and the subject's own composed C# then sounds instead of being flattened
  to C by a label that never held it.

**Bob, blind, on `duetto Am 1021`** (error-clean, one of the 12 whose notes moved), asked what chord bar 2
is and whether it convinces: *"I hear **A major** ... A3 in the lower voice under C#5 above ... that is the
dominant of the subdominant."* That is exactly the label this change writes -- the plan now names the chord
he hears, which is the whole point of the ruling. He refuses the PIECE, and every fault he names is
pre-existing and byte-identical on both sides: the countersubject's raised 6th against the subject's
natural one inside bar 2 (`entry_harmony_reads_lines.md` section 8, the #0462/#0463 spelling thread), the
subject that is seven leaps and no steps and is therefore only ever stamped (#0496), local density
inversions (#0498), parallel octaves at bars 11/25/37, and a close whose bass drops out of the piece's
range (#0417). Fault-scoped, that is a pass for this change and a refusal of those findings' work.

Tests: three new checks in `tests/entry_harmony_windows_test.py` -- the tie takes the bass-rooted chord;
a tie whose roots are both off the bass keeps candidate order; cover outranks the bass. The first FAILS at
master, the other two pass there (they pin what must not change).
`tests/harmonic_planner_test.py::check_entry_slots_follow_the_sounding_line` asserted the old tie-break as
a side effect and is updated in this commit: its interior window ties V (G B D) against vii (B D F) over a
B bass, so it is now vii -- same dominant FUNCTION, and a root the line actually plays.
