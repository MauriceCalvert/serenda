---
id: 387
slug: minor-picardy-third-raised-twice
severity: high
disposition: implemented
scope: cadence.cadence_voice_geometry
rules: [L017, L025, L026]
blocked_by: []
---

# The minor Picardy third is raised twice on the driver path

Surfaced 2026-09-15 as the HARD STOP inside #0346's A/B (sarabande Am/1000 on the #0346 branch:
Bob heard the close as broken). It **blocks #0346's A/B** and is pre-existing on master, independent
of #0346.

## Problem

A minor-key final drawn as a Picardy tenth (`voicing: tenth`, `third_quality: major` -- the
`final_neighbour` or `final_ninth` land_3 close) ends its soprano a semitone ABOVE the major third:
on the tonic's perfect FOURTH (an eleventh over the bass), not the raised third. The last sonority
hangs unresolved. The checker reports 0 errors on it (see Outstanding).

## Repro

Master `ff98a95f`, main checkout: `tools/compose.py --genre sarabande --home-key Am --seed 1022
--no-pdf`. Trace: `L2 Cadence bar 24 Am IAC [final s5 final_neighbour tells=hemiola]`. Bars 23-24:
soprano A4 G4 | **D5** over bass D2 E2 | A2 (24 bars, 0 errors, 0 warnings).

The seed was found from the draw, not by composing: the periodic model draws its FINAL first, so its
variant is `random.Random(seed + SEED_CADENCE_VARIANT_SALT).randint(0, 1_000_000)` fed to
`cadence_select.draw_final`. (Seed 1012 draws the same close, but its mined length draw -- 13 bars
less a 7-bar close -- fails MIN_BODY_BARS before any cadence renders; replaying
`genre_length.draw_debt_body_bars` showed 1022 has a 22-bar body.)

Exposure over seeds 1000-1999 (pure draw, minor, `authentic`, identical for 3/4, 4/4, 3/2):
`final_neighbour` Picardy tenth **98**, `final_ninth` Picardy tenth **115** -- about **21%** of
minor template finals (every periodic genre: sarabande, minuet, bourree, hornpipe; and
`prelude_arch`, which inherits the default spine). The #0346 note counted only the first (~10%).
Retrieved finals (running / continuous-flow genres) never draw a `third_quality` and are unaffected.

## Root

Two authorities applied the one Picardy decision (L017). The decision itself has one home -- the
draw (`cadence_select.draw_final` -> `CadenceSpec.third_quality`). Its SPELLING had two:

1. `harmonic_planner_cadence._cadence_bar_protos` gives the resolution bar `picardy_third` protos,
   which `harmonic_planner_resolve` builds as a MAJOR tonic slot (A C# E) -- so on the driver path
   `cadence_render_pipeline._select_pitches -> spell_lines` already spells the soprano's C as C#.
2. `cadence_voice_geometry._apply_picardy` then raised the final soprano pitch one more semitone,
   "applied AFTER spelling, so it holds on both the grid and the pre-grid path" -- D.

The 2026-08-20 build added (1) as a grid WARRANT for (2), without noticing that a warranted slot IS
a raise. Only the pre-grid path (`harmonic_grid=None`: the entry-seam gate's context render, and
isolated test stamps) needed (2); every production grid over a template final comes from
`plan_harmonic_grid`, where the cadence owns its bars and builds (1).

The other observation from the #0346 read -- the approach G4 is natural -- is a SEPARATE root (the
cadence grid's fixed half-bar harmonic rhythm against the template's beat-2 dominant in triple
metres) and is filed as #0393.

## Resolution

Fixed on `s/fix-picardy-double-raise` (commit pending operator approval). One raise per render path:

- `cadence_voice_geometry._apply_picardy` DELETED. On the grid path the grid is the one spelling
  authority -- the `picardy_third` slot spells the raised third and the renderer adds nothing.
- The pre-grid rule `_cadential_raise` (already the no-grid stand-in for the grid's leading tone)
  now also carries the Picardy third, as cadence_redesign.md sec 7.4 originally designed it: a minor
  close with `third_quality == major` raises its final degree-3 note. It never runs on a grid.
- NEW postcondition `_assert_drawn_third`, on both paths: a close carrying a `third_quality` lands
  its soprano on degree 3, four semitones above the tonic for `major`, three for `minor` -- a doubled
  or missing raise throws at render instead of reaching the score.

Blast radius (predicted, then confirmed): only driver-path minor template finals with
`third_quality: major` change, and only in their last soprano note (tonic+5 -> tonic+4). Everything
else is byte-identical, the entry-seam pre-grid render included (the raise moved, same pitch).

Verified once (branch vs master, `--no-pdf`): sarabande Am/1022 differs in exactly one `.note`
line -- bar 24 soprano D5 -> **C#5** (and that one note's two `.mid` bytes), 0 errors on both;
sarabande Am/1003 (minor-third tenth) and sarabande C/1000 (major) are byte-identical in `.note`
and `.mid`.

Grid builders verified, from the code, to route any Picardy final's resolution bar through the
`picardy_third` proto:
- `periodic`, `prelude_arch` and `imitative` call `plan_harmonic_grid`, where the cadence owns its
  bars and `_cadence_bar_protos` builds them. The dominant-prep, sequence and seam passes rewrite only
  episode- or figuration-owned bars.
- `canon_engine` builds either `plan_harmonic_grid` or `infer_grid`, whose close bars also come from
  `_cadence_bar_protos`.
- `device_schedule` always draws a retrieved final, which carries no `third_quality`; its gather
  override touches only pre-cadence bars.
- `canon` plans no cadence.
- The one grid-less render, `entry_planner_seam`, takes the pre-grid rule.

Confirmed by composing prelude_arch Am/1052 (2/2, `final_neighbour` Picardy, found from the draw):
33 bars, 0 errors, 0 warnings, ending A4-G#4 | C#5 over D2-E2 | A2.

Re-confirmed by a second session on the same code: the builder list above was re-derived. Only `periodic` (sarabande Am/1022) and `prelude_arch` (Am/1052) draw template finals: every shipped imitative, device_schedule and canon_engine genre is running or continuous, so it draws a retrieved final, and `register_driver_step._stamp_close_handover` touches only retrieved finals. Am/1052, predicted from its replayed draw (IAC `final_neighbour`, tenth, `third_quality: major`) and recomposed into `output/picardy_confirm`, is byte-identical in `.note` and `.mid`, 0 errors, and ends C#5 over A2.

Tests (`tests/cadence_family_test.py`, `tests/cadence_renderer_test.py`,
`tests/cadence_ninth_close_test.py`, `tests/notation_ornament_test.py`: 61 passed): the grid-path
regression renders both Picardy closes (`final_neighbour`, `final_ninth` 9-8) in 4/4 and 3/4 against
the planner's own slots and requires C# over A; the grid and pre-grid paths must agree; the
postcondition must REJECT a doubled raise (D over A), a missing raise, a raised minor third, and a
`third_quality` on a non-degree-3 landing, and HOLD a correct Picardy and a correct minor third.
Lawcheck `--new-only` clean; M008 measured directly: `cadence_voice_geometry.py` 54 -> 60 statements
(largest function 24), `cadence_render_pipeline.py` 79 -> 79 (grandfathered).

Docs reconciled in the same change: `docs/Tier4_Specs/cadence_renderer.md` (Minor mode),
`docs/Tier3_Design/cadence_redesign.md` (build note, sec 7.4, the module table, sec 7.8),
`data/cadences/_readme.md`, `data/cadences/final_family.yaml`, and the `harmonic_planner_proto` /
`harmonic_planner_cadence` comments.

## Bob -> Chaz checkpoint (sarabande Am/1022, branch vs master)

**Bob was isolated.** He was fed only `workflow/bob.md` and the two `.note` files under neutral
names (X = branch, Y = master), with no goal, diff or context. (The first activity-log entry for this
finding said otherwise because it was written before his verdict arrived; a follow-up entry corrects
it.)

**Bob (perceptual, blind).**
- X and Y are identical except bar 24's upper voice: X C#5, Y D5.
- **Y: not fit, clearly worse.** It ends on a bare fourth over the bass. It is a suspension that
  never resolves, so the piece stops rather than ends.
- **X: not fit.** The last note does close, on a wide major tenth, but the ending is abrupt and
  reached by a tritone leap. This is all that separates it from Y. **He chooses X.**
- **Faults on both, identical:**
  - One rhythm cell (quaver-quaver-crotchet-crotchet) in 18 of 24 bars.
  - A bass that strikes the same pitch twice in every bar, in 20 bars.
  - Bar 7: the bass crowds up to a minor third under the treble.
  - Bar 12: a major-seventh jump E4-D#5 to a bare-octave half-close.
  - Bars 15-16: contrary-motion fifths.
  - Bars 22-23: the bass drops almost two octaves.
  - Bar 23: no leading tone (a minor v), the approach is a tritone, and the G natural sits against
    the final C#.
- Density check passes: upper voice 86 notes, bass 47.

**Chaz (architectural).**
- **Bar 24, X closes and Y does not.**
  - Cause: `cadence_voice_geometry._apply_picardy` added a second semitone after `spell_lines` had
    spelled from the grid's `picardy_third` slot.
  - Location: `cadence_render_pipeline.render_cadence`.
  - Fix: this change; `.note` line 133 is the only difference.
- **Bar 23, no leading tone and the tritone approach.**
  - Cause: `harmonic_planner_cadence._cadence_bar_protos` splits the 3/4 approach bar at bl/2 = 3/8.
    `final_neighbour`'s soprano degree 7 starts at 1/4, so `spell_line` reads the PD slot.
  - Fix: #0393. The tritone is that natural 7 meeting the now-correct C#; this change does not
    create the natural.
- **Bars 22-23, the two-octave bass drop.**
  - Cause: the final stamp's bass octave comes from the planner's `_octaves_for` `is_final`
    grounding (cadence_renderer.md), which does not read the preceding gait span's seat.
  - Byte-identical on both sides; not traced further here.
- **The other shared observations** (bar 12, bars 15-16, bar 7, the repeated bass pitch, the single
  rhythm cell).
  - Cause: the periodic model's gait-span output (`render_gait`) and the medial `comma` stamp's
    soprano seat.
  - Byte-identical on master and branch; outside this change.

## Outstanding (not fixed here)

- **Checker gap.** The piece checker reports 0 errors and 0 warnings on master's sarabande Am/1022,
  which ends its soprano a perfect fourth (eleventh) above the bass tonic: no check judges the
  final sonority's consonance. The new render postcondition catches this one surface only; the
  checker itself is untouched, per the brief. The operator decides whether it earns a finding.
- **#0393**: the natural approach 7 in triple-metre `final_neighbour` closes (see Root and Chaz).
- **Seen, not traced (pre-existing, byte-identical on both sides):** Bob's shared gait and seam
  faults above. Also, sarabande Am/1012 on master fails to compose at all (mined length 13 bars less
  a 7-bar close < MIN_BODY_BARS), which sits in #0346's territory (length under the appended close).
