---
id: 91
slug: fugue-development-entries-double-book-a-bar
severity: medium
scope: planner/entry_planner
rules: [D008, D010, D015]
blocked_by: []
disposition: implemented
---

# Two development entries double-book a bar, aborting the compose

## Repro

`driver.compose(brief_dict={"genre": "fugue_2", "affect": "Klage",
"home_key": "Am", "tension_curve": "arch", "seed": 42}, total_bars=None, ...)`
raised `AssertionError: entries at bars 28 and 28 overlap` at
`entry_planner.py:739` (the post-condition of `plan_entries`).

## Root cause

For this seed/key the intermediate cadences land at bars 27, 32, 35 (each 2
bars), with `entry_bars == 3`, forming a cadence wall over bars 31–35. The
development scheduler places one entry one bar after each intermediate cadence
and then **shifts it earlier to avoid landing inside a cadence** — but the
shift checked only `cadence_bars`, never the bars already occupied by placed
entries. Cadence 27 → entry at bar 28. Cadence 32 → starts at bar 33 and the
shift walked it all the way back to bar 28 (the only cadence-free window),
double-booking bar 28. The peroration path already tracked a `taken` set; the
development path did not. The hard `assert` post-condition then aborted the
whole compose — a D015 violation (aborting on a musical/planning fault
prevents the full output for diagnosis).

## Resolution

Fixed at source (D008) in `plan_entries`:

- The development loop now seeds a `taken` set from the exposition entries and
  updates it as each development entry is placed. The shift-earlier loop avoids
  `cadence_bars` **or** `taken`, bounded at bar 1; if no clear, non-overlapping
  slot exists (the densely-spaced-cadence degenerate case), the entry is
  skipped with a warning instead of double-booking. For this repro, cadence
  32's entry has no room between the cadence wall and cadence 27's entry, so it
  is skipped — the piece composes as `(1, 4, 28, 36, 40)`.
- The hard `assert` post-condition is replaced by a D010/D015 guard: it detects
  any residual overlap, logs it, and drops the later entry rather than
  aborting, so the full piece is still generated. For valid plans it is a no-op
  (`deduped == entries`), so the change is byte-identical for every input that
  already composed.

Confirmed: the repro brief now composes (`fugue_2_Am_42.note`); byte-identity
guard 6/1 and full suite green (working inputs unchanged — the new branches
only fire on inputs that previously aborted).
