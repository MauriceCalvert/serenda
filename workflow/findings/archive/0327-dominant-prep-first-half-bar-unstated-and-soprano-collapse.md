---
id: 0327
slug: dominant-prep-first-half-bar-unstated-and-soprano-collapse
severity: medium
disposition: superseded
scope: src/episode/render_repetition.py, src/episode/render_certified_arpeggio.py, src/episode/render_repetition_frame.py, src/episode/render_seams.py
rules: [L030]
blocked_by: [0314]
---

# A dominant-prep episode leaves its FIRST half-bar unstated and collapses the soprano into the bass

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --consort organ --home-key C --seed 42 --tempo 100 --subject prize_C_425_20 --out <dir>
```

The compose reports one error:

```
bar 42: [error] chord_not_stated -- both voices: the V/V of C major plans D F# A,
but D never sounds in bar 42 beats 1-2 -- the planned chord is not the chord heard
```

Bars 42-43 are the dominant-prep episode (`L2 Episode bars 42-43`, harmony `V/V D prep`)
feeding a RETRIEVED Bach final at bars 43-45 (`L2 Cadence bar 45 ... [final s5 None ...]`;
`template=None` means the cadence IS a Bach-retrieved gesture, so this is NOT a cadence-retrieval
failure).

## What actually happens

The soprano (v0) over bar 42:

- beats 1-2: `C4 G3 A3 C3` -- dives to **C3**, into the bass's register (v1 sits `A2 D3` there);
  states no V/V, `D` absent.
- beats 3-4: `D4 F#4 A4 F#4 D4 F#4 A4` -- arpeggiates the V/V correctly, up high.

So the arpeggio carrier states and spells the V/V **correctly in the second half-bar** (emission
`spell_lines` raises F->F# fine). The failure is isolated to the **first half-bar (beats 1-2)**,
where NEITHER voice arpeggiates the chord and the leader collapses register.

## Root cause (as far as established)

The first half-bar of the prep is NOT the arpeggio rep -- it reads as the **tail of the bar-41
stretto entry / the entry->episode seam** bleeding into bar 42. The carrier only engages at beat 3
(42.5). So the moving V/V at 42.0 is judged by the piece checker against seam/entry material that
does not state it, and the leader has no soprano floor there, so it sinks to C3 (the operator's ear:
"soprano drops far too low in bar 42").

Two coupled symptoms, one cause: (a) `chord_not_stated` at bar 42 beats 1-2, and (b) the soprano
register collapse in that half-bar.

## Ruled OUT

- **Not** cadence retrieval yielding None -- the final IS retrieved (`template=None`).
- **Not** the S15 local-spelling deferral. A trial fix that lifted it (spell the seat-certification
  slice against the grid, so `certify_slice.seat_faults` / `episode_exchange.rank_seated` judge the
  emitted pitches) was implemented and passed 113 counterpoint/episode tests, but did **not** move
  bar 42: the second half-bar already spells and states V/V, so certification spelling was never the
  blocker for the first half-bar. That change was discarded.

## Where to look next

Trace the prep rep boundary for this seed: why the first half-bar (42.0) of the `bars 42-43`
episode is entry/seam material rather than the arpeggio carrier, and give the prep leader a register
floor so it cannot sink below its own pedal. `render_repetition_frame` (the `is_prep_rep` swap),
`render_seams._span_is_dominant_prep`, and the `_render_repetition` fall-through are the suspects.
Related to the open thin-two-part chord-statement problem (#0314).

## Resolution

**Superseded** on 2026-08-25 (findings-drain pass). This finding was `blocked_by [0314]`, and
its symptom -- an unstated first half-bar and a soprano that collapses into the bass in a
dominant-prep episode -- is one instance of the #0314 thin-two-part chord-statement family. It has
no cause independent of that family: the fix lives in #0314 (and its prelude-path sibling #0329),
not in a separate session. Closed as superseded so the work is tracked in one place.
