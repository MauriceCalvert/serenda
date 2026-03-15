# Decision Tables

Pre-coding analysis of the three threshold-driven functions in the
specification layer. For each function, the table lists all decision
regions, the output, and any musical or structural concerns at
the boundaries.

---

## 1. `cadence_type_for(tension, structural_weight)`  — cadence_planner.py

| structural_weight | tension          | result |
|---|---|---|
| "final"           | any              | PAC    |
| "major"           | >= 0.6           | PAC    |
| "major"           | 0.3 <= t < 0.6   | IAC    |
| "major"           | < 0.3            | HC     |
| "minor"           | any              | HC     |

### Boundary observations

**0.6 (IAC → PAC for major arrivals).** At this point the dominant-key
arrival in a standard invention switches from an imperfect to a perfect
cadence. This is the most important structural boundary in the table.
Musically: a PAC at the dominant arrival locks in the key change firmly;
an IAC keeps it provisional. The 0.6 threshold is arbitrary. If the
tension at the dominant arrival consistently falls near 0.6 (see arc
analysis below), a small arc perturbation will flip the cadence type,
which is a structural discontinuity.

**0.3 (HC → IAC for major arrivals).** Below this, the planner produces
a half cadence at what should be a principal key arrival. A HC at the
dominant is a valid baroque gesture but unusual for a principal
structural arrival. Worth flagging: is tension < 0.3 possible at a
major key arrival? See arc analysis.

**"minor" → HC always.** Minor-weight arrivals always produce a half
cadence regardless of tension. This means a secondary key area visited
during a high-tension passage still gets a HC. Musically appropriate —
secondary arrivals should not be over-confirmed — but it means the
tension curve has no effect on the cadence type at secondary arrivals.

---

## 2. `suspension_for(tension)`  — cadence_planner.py

| tension          | result |
|---|---|
| >= 0.7           | "4-3"  |
| 0.4 <= t < 0.7   | "7-6"  |
| < 0.4            | None   |

### Boundary observations

**0.7 (7-6 → 4-3).** This coincides exactly with the stretto threshold
in `treatment_for`. At tension >= 0.7, the entry gets stretto AND the
cadence following it gets a 4-3 suspension. These reinforce each other
well — the most compressed texture and the most dissonant suspension
coincide. No concern.

**0.4 (None → 7-6).** Below 0.4, no suspension is used. This threshold
is not aligned with any `treatment_for` boundary (which are at 0.3,
0.5, 0.7). The fragmentation region (0.3–0.5) straddles this line:
fragmentation entries at tension 0.41 get a 7-6 suspension at the
following cadence; fragmentation entries at tension 0.39 do not.
Whether this distinction is musically meaningful is unclear — it may
produce an audible discontinuity in the middle of a fragmentation
development section.

---

## 3. `treatment_for(section, tension, voice_count, pair)`  — entry_planner.py

Stretto requires `pair.stretto_offsets` non-empty and
`max(quality) >= 0.6`. When stretto is unviable, the row below applies.

| section       | tension          | voice_count | result           |
|---|---|---|---|
| "exposition"  | any              | any         | "statement"      |
| "development" | >= 0.7           | >= 2        | "stretto"*       |
| "development" | 0.5 <= t < 0.7   | >= 2        | "inversion"      |
| "development" | 0.3 <= t < 0.5   | any         | "fragmentation"  |
| "development" | < 0.3            | any         | "statement"      |
| "peroration"  | >= 0.6           | >= 2        | "stretto"*       |
| "peroration"  | < 0.6            | any         | "statement"      |

### Boundary observations

**0.5 (fragmentation → inversion for development).** Inversion requires
voice_count >= 2. At exactly voice_count=2 and tension in [0.5, 0.7),
the development entry uses inversion. Inversion changes the harmonic
character of the subject noticeably — it often sounds more relaxed or
wistful. Whether that is appropriate at 50% tension depends on the affect.
No architectural problem, but worth noting as a musical assumption baked
in by an arbitrary number.

**0.3 (statement → fragmentation for development).** Below 0.3, the
development falls back to a plain statement. Tension < 0.3 in the
development only occurs after the peroration has begun (see arc
analysis). In practice this row may never be reached.

**Peroration stretto: structurally unreachable for most configurations.**
`treatment_for("peroration", t, ...)` returns "stretto" only when
tension >= 0.6. The peroration entry is placed `ceil(subject_bars)`
bars before the final cadence's pre-dominant bar. For a 22-bar
invention (the default genre length), the peroration falls at bar 18.

Arc analysis for 22 bars:
- Climax bar: `round(22 × 0.75)` = `round(16.5)` = 16
  (Python 3 banker's rounding: round half to even)
- Segment 2: bars 16 → 18 (22−4=18), tension falls from 1.0 to 0.3
- Tension at bar 18 = 0.3

`treatment_for("peroration", 0.3, 2, pair)` → "statement" (tension < 0.6).

The peroration stretto row is unreachable for a 22-bar invention unless
the climax bar falls at or after the peroration bar — which would require
`round(total_bars × 0.75) >= peroration_bar`. For a 22-bar invention
that is impossible by construction.

**Conclusion:** The peroration stretto row exists in the spec but is
structurally dead for the invention genre at the default length. It may
be reachable for longer genres (fugue: 48 bars), where the final four
bars' descent is a smaller fraction of the whole. But for inventions,
the peroration will always be a plain statement. This is not necessarily
wrong musically — a return to plain statement at the peroration is
idiomatic — but it means the spec contains a row that cannot be exercised
by the standard planner configuration.

---

## Cross-table alignment analysis

The three tables interact wherever tension values coincide at the same
bar. The typical path through the tables for a 22-bar invention in C major:

| Bar | Tension (approx) | Entry treatment    | Cadence type (major) | Suspension |
|-----|------------------|--------------------|----------------------|------------|
| 1   | 0.1              | statement (exp.)   | —                    | —          |
| 9   | 0.1→1.0 rising   | statement (exp.)   | IAC (dominant arr.)  | None/7-6   |
| 13  | ~0.75            | stretto/inversion  | IAC (relative arr.)  | 4-3        |
| 16  | 1.0              | (climax)           | —                    | —          |
| 18  | 0.3              | statement (peror.) | —                    | —          |
| 21  | 0.05             | —                  | PAC (final)          | None       |

**Finding:** The final PAC has tension 0.05 → no suspension. A
final perfect authentic cadence with no suspension is idiomatic
(the cadence is its own resolution). No concern.

**Finding:** The dominant arrival cadence tension depends on the bar
at which the dominant key is established. For a 22-bar invention with
the dominant starting at bar 8 (35% of 22 = 7.7, rounded to 8):
tension at bar 8 ≈ 0.1 + (8/16) × 0.9 ≈ 0.55 → IAC. If the
dominant area shifts by even one bar, this could become PAC (0.6)
or remain IAC (0.59). The dominant arrival cadence type is therefore
sensitive to rounding in `plan_key_journey`. This is the most
significant cross-table fragility.
