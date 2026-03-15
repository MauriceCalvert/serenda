# Desk Checking — Manual Trace Simulation

**Technique 8 from `design_validations.md`. Rerun from scratch 2026-03-11
using canonical whole-note convention (definitions.md).**

---

## Purpose

Walk the planner layer on paper with a simple, fully determined input.
The test is not "does the arithmetic close?" but "are the instructions
in the specs sufficient to produce a FormalPlan without any gap where a
second implementer would have to guess?" Every point where guessing was
necessary is recorded as a finding.

---

## Input

| Field | Value |
|---|---|
| genre | invention |
| key | C major |
| metre | [4, 4] → `bar_length = Fraction(1)` |
| voice_count | 2 |
| scoring | 2-voice keyboard |
| affect | Freudigkeit (no tension_modifier) |

**Subject:** degrees [1, 2, 3, 1], durations [1/4, 1/4, 1/4, 1/4] whole-note
units (four crotchets).

    sum(subject_durations) = 4 × Fraction(1, 4) = Fraction(1)
    subject_bars = Fraction(1) / Fraction(1) = 1
    entry_bars = ceil(1) = 1

**CS:** 4 crotchets, degrees arbitrary (not needed for the planner trace).

    sum(cs_durations) = Fraction(1) = entry_window  [valid: <= entry_window]

Steps 1 and 2 (validate_scoring, validate_pair) assumed to pass.

---

## Step 3 — _estimate_total_bars

    genre = "invention"  =>  total_bars = 22  (spec default)

---

## Step 4 — key_planner.plan_key_journey("invention", 22, "C")

Genre sequence: tonic → dominant → relative → tonic.

Bar proportions, computed from total_bars = 22:

| Area | Computation | Result |
|---|---|---|
| Dominant start | round(0.35 × 22) = round(7.70) | bar 8 |
| Relative start | midpoint of [35%, 80%] = 57.5%; round(0.575 × 22) = round(12.65) | bar 13 |
| Tonic return | round(0.80 × 22) = round(17.60) | bar 18 |

    key_journey = [(1, "C"), (8, "G"), (13, "Am"), (18, "C")]

Python rounding note: Python 3 uses banker's rounding (round-half-to-even).
round(16.5) = 16, not 17. 22 × 0.75 = 16.5, so climax_bar will be 16 in
practice. The trace below uses mathematical rounding (climax = 17) for
clarity; tension values shift slightly in the real implementation.

---

## Step 5 — arc_planner.plan_arc("invention", 22, "Freudigkeit", scoring)

Climax bar: round(22 × 0.75) = 17 (mathematical) / 16 (Python).
Trace uses 17.

Piecewise tension curve:

| Segment | Bars | Start | End | Step |
|---|---|---|---|---|
| Rise | 1–17 | 0.10 | 1.00 | 0.9 / 16 = 0.05625 |
| Fall fast | 17–18 | 1.00 | 0.30 | −0.70 |
| Fall slow | 19–22 | 0.30 | 0.05 | −0.0833 |

Tension values needed downstream:

| Bar | Index | Value |
|---|---|---|
| 6 | 5 | 0.100 + 5 × 0.05625 = 0.381 |
| 7 | 6 | 0.100 + 6 × 0.05625 = 0.438 |
| 11 | 10 | 0.100 + 10 × 0.05625 = 0.663 |
| 12 | 11 | 0.100 + 11 × 0.05625 = 0.719 |
| 16 | 15 | 0.100 + 15 × 0.05625 = 0.944 |
| 17 | 16 | 1.000 (climax) |
| 19 | 18 | 0.300 |
| 21 | 20 | 0.300 − 2 × 0.0833 = 0.133 |

---

## Step 6 — cadence_planner.plan_cadences(key_journey, arc, 22, Fraction(1), scoring, …)

**Final cadence** (always PAC, resolution = total_bars − 1):

    bar=21, cadence_type="PAC", local_key="C", bars=2
    covers bars 20–21

**Intermediate cadences** (resolution = next area start − 2):

    C area ends before G at bar 8:   resolution bar = 8 − 2 = 6
    G area ends before Am at bar 13: resolution bar = 13 − 2 = 11
    Am area ends before C at bar 18: resolution bar = 18 − 2 = 16

None equals 21, so no merge with the final cadence.

**local_key** (last key_journey entry whose bar ≤ resolution_bar):

- Bar 6:  last entry ≤ 6 is (1, "C")   → "C"
- Bar 11: last entry ≤ 11 is (8, "G")  → "G"
- Bar 16: last entry ≤ 16 is (13, "Am") → "Am"
- Bar 21: last entry ≤ 21 is (18, "C") → "C"

**structural_weight**: "major" = principal arrival to a major key;
"minor" = arrival to a minor key or secondary/passing arrival.
Am is a principal structural area but a minor key → "minor".

**Metre string note:** The spec derives the metre string for cadence template
lookup as `"{int(bar_length)}/4"`. Under the whole-note convention,
`int(Fraction(1)) = 1`, giving `"1/4"` — wrong for 4/4. The correct formula
is `f"{int(bar_length * 4)}/4"`. This is a known pending fix (conductor.md)
and is not a new finding here.

**Deriving cadence type, suspension, and bars:**

| Resolution bar | local_key | structural_weight | tension | cadence_type | suspension | bars |
|---|---|---|---|---|---|---|
| 6 | "C" | "major" | 0.381 (0.3 ≤ t < 0.6) | IAC | None (< 0.4) | 2 |
| 11 | "G" | "major" | 0.663 (≥ 0.6) | PAC | "7-6" (0.4 ≤ t < 0.7) | 2 |
| 16 | "Am" | "minor" | 0.944 (any) | HC | "4-3" (≥ 0.7) | 1 |
| 21 | "C" | "final" | 0.133 (any) | PAC | None (< 0.4) | 2 |

Bar ranges (cadence_bar_range): 5–6, 10–11, 16, 20–21. No pairwise overlap.
No overlap handling needed.

    cadences = [
        CadenceSpec(bar=6,  cadence_type="IAC", local_key="C",  suspension=None,  bars=2),
        CadenceSpec(bar=11, cadence_type="PAC", local_key="G",  suspension="7-6", bars=2),
        CadenceSpec(bar=16, cadence_type="HC",  local_key="Am", suspension="4-3", bars=1),
        CadenceSpec(bar=21, cadence_type="PAC", local_key="C",  suspension=None,  bars=2),
    ]

---

## Step 7 — entry_planner.plan_entries(…)

entry_bars = ceil(Fraction(1) / Fraction(1)) = 1.

### Exposition

entry_voice_order = None → [0, 1]. Successive entries separated by
ceil(subject_bars) = ceil(1) = 1 bar.

    E1: bar=1, local_key="C", lead_voice=0, treatment="statement", entry_bars=1, delay=None
    E2: bar=2, local_key="C", lead_voice=1, treatment="statement", entry_bars=1, delay=None

### Development

One development entry placed 1 bar after each intermediate cadence
resolution (bars 6, 11, 16) → development bars 7, 12, 17.

Lead voice alternates: even-indexed → voice 0; odd-indexed → voice 1.
Treatment from treatment_for("development", tension, 2, pair).
Stretto unviable (stretto_offsets empty).
At tension ≥ 0.7 with stretto unviable: the next row after the stretto
row is "inversion" — return "inversion" (G4 clarification, fixed).

    D1: bar=7,  local_key="C"  (active from bar 1),  voice=0 (index 0, even),
                tension=0.438 (0.3 ≤ t < 0.5) → treatment="fragmentation", delay=None
    D2: bar=12, local_key="G"  (active from bar 8),  voice=1 (index 1, odd),
                tension=0.719 (≥ 0.7, stretto unviable) → treatment="inversion", delay=None
    D3: bar=17, local_key="Am" (active from bar 13), voice=0 (index 2, even),
                tension=1.000 (≥ 0.7, stretto unviable) → treatment="inversion", delay=None

Cadence overlap check for D1, D2, D3: bars 7, 12, 17 not inside any
cadence range (5–6, 10–11, 16, 20–21). ✓

### Peroration

Final cadence: bars=2, resolution=21.
Pre-dominant bar = resolution_bar − 1 = 20 (for a 2-bar cadence).
Peroration entry: ceil(1) = 1 bar before bar 20 → bar 19.
Peroration lead voice: continues development alternation as index 3
(len(development_entries) = 3); 3 % 2 = 1 → voice 1.
Tension at bar 19 = 0.300; treatment_for("peroration", 0.300, …) < 0.6 → "statement".

    P1: bar=19, local_key="C" (active from bar 18), lead_voice=1,
                treatment="statement", entry_bars=1, delay=None

Cadence overlap check for P1: bar 19 not inside any cadence range. ✓

### Entry list

    entries = [
        EntrySpec(bar=1,  local_key="C",  lead_voice=0, treatment="statement",     entry_bars=1, delay=None),
        EntrySpec(bar=2,  local_key="C",  lead_voice=1, treatment="statement",     entry_bars=1, delay=None),
        EntrySpec(bar=7,  local_key="C",  lead_voice=0, treatment="fragmentation", entry_bars=1, delay=None),
        EntrySpec(bar=12, local_key="G",  lead_voice=1, treatment="inversion",     entry_bars=1, delay=None),
        EntrySpec(bar=17, local_key="Am", lead_voice=0, treatment="inversion",     entry_bars=1, delay=None),
        EntrySpec(bar=19, local_key="C",  lead_voice=1, treatment="statement",     entry_bars=1, delay=None),
    ]

---

## Step 8 — episode_planner.plan_episodes(…)

Bars covered so far (entries + cadences):

     1:E1   2:E2   5:C1   6:C1   7:D1  10:C2  11:C2  12:D2
    16:C3  17:D3  19:P1  20:C4  21:C4

Gaps (bars not covered by any entry or cadence):

| Gap | Bars | Width |
|---|---|---|
| A | 3–4 | 2 |
| B | 8–9 | 2 |
| C | 13–15 | 3 |
| D | 18 | 1 |
| E | 22 | 1 |

Gaps D and E are 1-bar; a warning is logged for each but they are
architecturally valid.

**imitation_offset_for(Fraction(1)):**

The spec states:
- `bar_length >= Fraction(3, 1)` → return `bar_length / 2` (half-bar).
- Otherwise → return `bar_length` (full-bar).

`Fraction(1) < Fraction(3, 1)` → result = `Fraction(1)` (full bar, one
whole bar lag).

However, the threshold `Fraction(3, 1)` is wrong — it is a leftover from
the old beat-unit convention (where 4/4 had `bar_length = Fraction(4)`
and 3/4 had `bar_length = Fraction(3)`). Under the old convention:
`Fraction(4) >= Fraction(3)` → half bar = `Fraction(2)`. Yet the test
`test_imitation_offset_4_4` asserts `imitation_offset_for(Fraction(4))
== Fraction(4)` (a full bar), which contradicts the spec's half-bar
branch. The test for 3/4 asserts `imitation_offset_for(Fraction(3)) ==
Fraction(3, 2)` (half bar), consistent with the spec. Reading the two
tests together, the intended behaviour is: odd beat count → half bar;
even beat count → full bar. The correct condition is
`int(bar_length * 4) % 2 != 0`. Under this condition and the new
convention:
- 4/4: `int(Fraction(1) * 4) % 2 = 4 % 2 = 0` → full bar = `Fraction(1)`.
- 3/4: `int(Fraction(3, 4) * 4) % 2 = 3 % 2 = 1` → half bar = `Fraction(3, 8)`.

The result for this trace (`Fraction(1)`, full bar) is numerically
unchanged, but the spec and its tests need correction. Recorded as G8.

For 1-bar gaps (D, E): spec says set `imitation_offset = bar_length =
Fraction(1)`. Any imitating-voice onset ≥ `start_onset + Fraction(1)`
(the episode's end_offset for a 1-bar episode) is dropped by R016.
Imitating voice is effectively silent. ✓

**transposition_for** each gap: all gaps span a single key area
(from_key == to_key), so d = 0, raw = 0 → return +1 for all.

Lead voice alternates starting at voice 1; fragment source alternates
subject_head / cs_tail starting with subject_head.

    EP1: start_bar=3,  bars=2, from_key="C",  to_key="C",  fragment="subject_head", lead=1, imitation=Fraction(1)
    EP2: start_bar=8,  bars=2, from_key="G",  to_key="G",  fragment="cs_tail",      lead=0, imitation=Fraction(1)
    EP3: start_bar=13, bars=3, from_key="Am", to_key="Am", fragment="subject_head", lead=1, imitation=Fraction(1)
    EP4: start_bar=18, bars=1, from_key="C",  to_key="C",  fragment="cs_tail",      lead=0, imitation=Fraction(1)  (WARNING: 1-bar)
    EP5: start_bar=22, bars=1, from_key="C",  to_key="C",  fragment="subject_head", lead=1, imitation=Fraction(1)  (WARNING: 1-bar)

---

## Step 9 — _validate_coverage

Coverage map, bars 1–22:

     1:E1   2:E2   3:EP1  4:EP1  5:C1   6:C1   7:D1   8:EP2  9:EP2
    10:C2  11:C2  12:D2  13:EP3 14:EP3 15:EP3 16:C3  17:D3  18:EP4
    19:P1  20:C4  21:C4  22:EP5

Every bar covered exactly once. No gaps, no overlaps. Coverage passes. ✓

---

## Step 10 — FormalPlan

    FormalPlan(
        genre="invention", voice_count=2, total_bars=22,
        bar_length=Fraction(1),
        metre=(4, 4),
        entries=[E1, E2, D1, D2, D3, P1],
        episodes=[EP1, EP2, EP3, EP4, EP5],
        cadences=[C1, C2, C3, C4],
        arc=arc,
        coverage_validated=True
    )

---

## Findings

8 gaps total across both runs. G1–G7 found in first run (old convention),
all fixed in specs before first run was written up. G8 found in this rerun;
open.

A gap is defined as: a point where a second implementer, reading only the
spec, would have to make a musical or arbitrary judgement to proceed; or
where the spec contains an instruction that is demonstrably wrong.

| ID | File | Gap | Status |
|---|---|---|---|
| G1 | cadence_planner.md | structural_weight ambiguous for minor-key principal arrivals (Am = principal structural area but minor key) | Fixed |
| G2 | cadence_planner.md | plan_cadences never stated bars = 1 for HC, bars = 2 for PAC/IAC/DC | Fixed |
| G3 | cadence_planner.md | plan_cadences never stated how to derive local_key for each CadenceSpec | Fixed |
| G4 | entry_planner.md | treatment_for fallback at tension ≥ 0.7 without stretto crosses the [0.5, 0.7) boundary, making return value ambiguous | Fixed |
| G5 | entry_planner.md | peroration lead voice assignment unspecified | Fixed |
| G6 | entry_planner.md | "pre-dominant bar" undefined; peroration bar placement impossible without it | Fixed |
| G7 | episode_planner.md | lead_voice parenthetical "(the non-subject voice)" wrong for default voice order | Fixed |
| G8 | episode_planner.md | `imitation_offset_for` threshold `Fraction(3, 1)` wrong. Under old convention: `Fraction(4) >= Fraction(3)` would give half-bar for 4/4, contradicting `test_imitation_offset_4_4` assertion. Under new convention: `Fraction(1) < Fraction(3)` makes the half-bar branch unreachable for all standard metres. Correct condition: `int(bar_length * 4) % 2 != 0` (odd beat count → half bar; even → full bar). Test assertions must use new-convention values: `imitation_offset_for(Fraction(1)) == Fraction(1)` (4/4, full bar) and `imitation_offset_for(Fraction(3, 4)) == Fraction(3, 8)` (3/4, half bar). | **Open** |

**Python rounding (minor).** round(16.5) in Python 3 = 16 (banker's
rounding). The climax bar for a 22-bar invention will be 16 in practice,
not 17. All downstream tension values shift by approximately one step.
Not a logical gap, but worth verifying against test expectations.
