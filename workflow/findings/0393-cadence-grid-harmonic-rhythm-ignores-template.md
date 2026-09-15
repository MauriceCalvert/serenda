---
id: 393
slug: cadence-grid-harmonic-rhythm-ignores-template
severity: medium
disposition: implemented
scope: planner.harmonic_planner_cadence
rules: [L017, L010]
blocked_by: []
---

# The cadence grid's harmonic rhythm ignores the stamped template's own

Surfaced 2026-09-15 while fixing #0387 (the minor Picardy double raise), as the second observation
the #0346 A/B left untraced: "the approach G4 falls in the planned iv half, so no leading tone is
spelled". It is NOT the same defect as #0387 and is filed separately so that fix stays one change.

## Problem

`harmonic_planner_cadence._cadence_bar_protos` builds every 2-bar full cadence (PAC/IAC/DC) with ONE
fixed harmonic rhythm: the approach bar split at the HALF bar (`PD | D`), and the resolution bar
split at the half bar as the composta-style held dominant (`D | T`). The cadence renderer then
stamps whichever template the family drew, and spells it against those slots. Two drawn templates
do not have that rhythm:

1. **Triple metres put the dominant before the half bar.** `final_neighbour` (and `final_ninth`,
   `cadenza_finale`) in 3/4 play bass `4 (1/4) 5 (1/2)`: the dominant starts on beat 2 (rel 1/4),
   but the grid's D slot starts at bl/2 = 3/8. The soprano's degree 7 in `final_neighbour` also
   starts at 1/4, so `spell_line` looks it up in the PD (iv) slot and leaves it NATURAL. The same
   holds in 3/8 (7 at 1/8, split at 3/16), 9/8 (3/8 vs 9/16), 6/4 and 3/2 (1/2 vs 3/4). 4/4, 2/2,
   2/4 and 6/8 are aligned. So every minor `final_neighbour` close in a triple metre -- octave or
   tenth -- closes WITHOUT its leading tone (a minor-v cadence), and in the Picardy tenth the soprano
   then leaps G natural -> C# (an augmented fourth).
2. **Downbeat-landing finals against a held-dominant resolution half.** `final_neighbour` lands the
   tonic on the resolution downbeat for the whole bar, but a non-Picardy resolution bar is planned
   `D | T`. The Picardy branch alone was re-planned as `T | T` (the 2026-08-20 grid warrant), which
   is why only it is warning-clean.

The root is one: the cadence's harmonic rhythm is authored twice -- in the template's durations
and again as the planner's half-bar protos -- and the two copies disagree (L017).

## Repro

Master `ff98a95f`, `tools/compose.py --genre sarabande --home-key Am --no-pdf`:

- **seed 1003** (final `final_neighbour` IAC, minor tenth): bar 20 soprano A4 G4, bass D2 E2 --
  G natural, no leading tone; bar 21 C5 over A2. Checker: `chord_not_stated` (bar 21 beats 1-1.5,
  "the V of A minor plans E G# B, but E G# B never sound") and `unrooted_arrival` (bar 21, bass A
  on a planned V).
- **seed 1022** (final `final_neighbour` IAC, Picardy tenth): bar 23 soprano A4 G4 over D2 E2 --
  again G natural; the #0387 fix makes bar 24 C#5, so the soprano leaps an augmented fourth.

Exposure, from the pure final draw over seeds 1000-1999 (minor, `authentic`, 3/4): `final_neighbour`
octave 300 + tenth-minor 84 + tenth-Picardy 98 = 482 of 1000 minor 3/4 finals lack the leading tone.

## Impact

Every minor sarabande and minuet (3/4) and hornpipe (3/2) whose final draws `final_neighbour` ends
on a leading-tone-less cadence. Major keys are unaffected in pitch (the leading tone is diatonic) but
carry the same slot misalignment.

## Fix sketch

Derive the cadence bars' slot boundaries from the drawn template's own bass rhythm (the onset of
each bass degree), so the grid and the stamp state ONE harmonic rhythm -- rather than a fixed half-bar
split. Needs its own analysis first: which templates share `_cadence_bar_protos`, what the corpus says
about the minor triple-metre final's leading tone, and the byte-identity blast radius (every
triple-metre full cadence re-spells).

## Analysis and prediction (2026-09-15, written before the change)

**Corpus fact** (`data/mined/*/decorated`, the final bars of every minor triple-metre movement read):
Bach sounds the RAISED leading tone over the final dominant and lands the tonic on the resolution
downbeat. The dominant enters on a beat, never on the 3/4 half bar (3/8). By movement id:
`preludes` 1699 (E minor 3/4) bar 21 `ii | V`, D#4 on beat 3, tonic on bar 22 beat 1; `preludes` 1692
(C minor 3/4) bar 39, B (raised 7) over G on beat 3, bar 40 tonic downbeat; `preludes` 1902 (A minor
3/4) bar 163 G#, bar 164 downbeat; `inventions` 18 (F minor 3/4) E natural (raised 7) over C, bar 34
downbeat; `preludes` 1693 and `inventions` 13 (D minor 3/8) C#, the dominant on beat 3, tonic
downbeat; `preludes` 1700 (A minor 9/8) G#; `preludes` 1124 (C# minor 6/4) B#. The template rhythm
agrees with the corpus; the planner's held-dominant resolution half does not.

**Root and authority.** The template's bass line is the cadence's harmonic rhythm, authored once in
`templates.yaml`. The planner keeps authoring WHICH harmonies a cadence type plans (full cadence
IV V T/vi, a one-bar full cadence V T, HC V, Phrygian iv V, the grande IV ii V I); WHEN each starts
is read from the bass: the k planned harmonies take the bass's last k degree runs, and a bass that
moves inside the opening harmony (composta's 4-2, the grande's 4-3) stays inside it. A re-struck
degree (composta's 5-5) is one harmony. A RETRIEVED final has no template: its slots stay the
half-bar annotation they are today (the checker scopes the chord checks out of retrieved spans).

**Consumers of `_cadence_bar_protos`.** `harmonic_planner.plan_harmonic_grid` (periodic, prelude_arch,
imitative, canon_engine's ground preset) and `canon_grid_infer.infer_grid` (the canon close). Every
shipped canon_engine, imitative and device_schedule genre is continuous or running, so its final is
retrieved: unchanged. The builder must now know the metre (templates are keyed by it), so
`canon_grid_infer._close_protos` forwards the `metre` `infer_grid` already holds -- a signature plumb,
no canon behaviour change (its test's template-less PAC is composta 4/4, whose rhythm is the old
split).

**Slot boundaries that move** (template x metre; production-reachable templates first):

| template | approach split | resolution | metres where the approach moves |
|---|---|---|---|
| `final_neighbour`, `cadenza_finale`, `final_ninth` | bass-5 onset | one T slot from the downbeat (was V then T at the half; Picardy T\|T merges) | 3/4 3/8->1/4, 3/8 3/16->1/8, 9/8 9/16->3/8, 6/4 and 3/2 3/4->1/2; 4/4 2/2 2/4 6/8 unchanged |
| `cadenza_piana` (major) | bass-5 onset | T from the downbeat | 4/4 and 2/2 1/2->1/4, 2/4 1/4->1/8, 9/8 9/16->1/8, 3/4 3/8->1/4 |
| `cadenza_grande` (major, 3 bars) | ii at the bass-2 onset, V at the bass-5 onset | one V, one I slot per bar | 3/4 ii 3/8->1/2; 4/4 2/2 IV fills bar 1, ii bar 2 first half, V second half; 2/4 and 9/8 likewise |
| `comma` (interior, 1 bar) | V then T at the bass-1 onset | -- | 3/4 3/8->1/4, 3/2 3/4->1/2; 4/4 unchanged |
| `phrygian_cadence`, `half_cadence` | unchanged (Phrygian's bass splits at the half bar; HC plans one V) | -- | none |
| unreachable in production (tests): `cadenza_composta` 4/4 unchanged; composta other metres, `cadenza_doppia`, `cadenza_trillata`, `cadenza_semplice` move | | | |

**Pitches that change.** Only a degree-7 note that the moved boundary brings into a dominant slot:
the NON-suspended `final_neighbour` in a MINOR key in 3/4, 3/8, 9/8, 6/4 or 3/2 -- its soprano 7
becomes the raised leading tone (A minor: G4 -> G#4). No resolution-bar note changes (the tonic and
its third carry no raise under V or T); `cadenza_finale`'s and `final_ninth`'s notes over the old
PD half are degrees 3, 4 and 6, never raised; major keys raise nothing in IV, ii, V or I. A trilled
7 (octave PAC) sounds its trill against G# in the `.mid`.

**Exposure, corrected.** Replaying `draw_final` over seeds 1000-1999 (minor, `authentic`; the minor
draw is metre-independent): `final_neighbour` octave 300, tenth with minor third 84, Picardy tenth
98. The finding's 482 over-counts the periodic genres: their final tension draws a suspension on
every octave close (sarabande's `episodic` curve ends at 0.5, minuet/hornpipe/bourree `arch` at 0.4,
threshold 0.4 -> `7-6`), which already moves the 7 to beat 3, inside the old D half. So:
- sarabande and minuet (3/4), hornpipe (3/2): **182 / 1000** minor finals change pitch (the tenths).
- prelude_arch (`calm` ends at 0.3, no suspension), in its seed-drawn 3/4, 3/8, 9/8: **482 / 1000**
  minor finals.
- bourree (4/4) and every 2/2, 2/4, 6/8 piece: none. Every major-key piece: none.

**Warnings.** Every non-Picardy template final, every metre: `chord_not_stated` and
`unrooted_arrival` at the resolution downbeat disappear. None appears: G# over E is a consonant
third (no masked resolution), no voice sounds G natural in the new V slot (no cross relation), and
V warrants the G# (no unwarranted chromatic).

**Confirming composes** (baseline composed from this worktree BEFORE the change, at base `3e83fde8`;
the main checkout's `maurice` is behind master and lacks #0387, so it cannot be the baseline):
1. sarabande Am/1003: `.note` `14.5,67,0.5,0,20,2.00,G4` -> `...68...G#4`, the only `.note` line
   that changes; 0 errors; warnings 2 -> 0.
2. sarabande Am/1022: `16.75,67,...,23,2.00,G4` -> G#4, ending C#5 unchanged; 0 errors, 0 warnings.
3. minuet Am/1020 (`final_neighbour` minor tenth): `12.25,67,...,17,2.00,G4` -> G#4; warnings 2 -> 0.
4. hornpipe Am/1052 (Picardy tenth, 3/2): `24.5,67,1,0,17,2.00,G4` -> G#4; 0 / 0.
5. bourree Am/1003 (4/4 minor tenth): `.note` and `.mid` byte-identical; warnings 2 -> 0.
6. minuet C/1000 (3/4 `cadenza_grande`, major, comma medial): `.note` and `.mid` byte-identical.
The `.trace` L2h lines move with the slots in all six.

## Resolution

Fixed on `s/f0393-cadence-grid-rhythm` (commit pending operator approval). The template is the one
authority for a template cadence's harmonic rhythm; the planner keeps the harmonies.

- `cadence_template.bass_harmonic_rhythm` reads the stamp's rhythm: the onsets at which its bass moves
  to a new degree (a re-struck degree is one held harmony). `stamp_template_name` is the one reading of
  which template a spec stamps, shared by the renderer and the planner.
- `harmonic_planner_cadence` is rewritten around it. `_planned_harmonies` states WHICH harmonies a
  cadence type plans (unchanged roots: IV V I/vi/Picardy I, a one-bar V I, HC V, Phrygian iv V, the
  grande IV ii V I); `cadence_harmony_protos` starts the k planned harmonies on the bass's last k degree
  runs and clips them to the bar. It refuses a template of another length, and a bass with fewer degree
  runs than planned harmonies. A retrieved final keeps its half-bar annotation (`_retrieved_protos`,
  byte-identical to before). `_cadence_bar_protos` now takes the METRE (templates are keyed by it).
- `cadence_voice_geometry._assert_grid_states_rhythm`: before spelling on a grid, the renderer refuses
  a slot that starts inside the cadence where the bass does not move and no barline falls.
  `cadence_render_pipeline` calls it at no statement cost (80 -> 80).
- `formal_planner_trace` tags an off-barline slot with its exact in-bar offset (`bar 20+1/4`); the old
  `.5` tag would have misreported every beat-2 cadence slot.
- `canon_grid_infer._close_protos` forwards the `metre` `infer_grid` already holds -- the one line of
  canon code touched, forced by the builder's signature; canon closes are retrieved, so no canon output
  changes, and its template-less test close (composta 4/4) keeps the old split by its own bass.

**Verified once, branch vs the pre-change worktree** (`--no-pdf`; every prediction above held):

| piece | `.note` | `.mid` | errors | warnings |
|---|---|---|---|---|
| sarabande Am/1003 (minor tenth) | bar 20 G4 -> **G#4**, the only line | 2 bytes | 0 -> 0 | 2 -> **0** |
| sarabande Am/1022 (Picardy tenth) | bar 23 G4 -> **G#4**, ends C#5 | 2 bytes | 0 -> 0 | 0 -> 0 |
| minuet Am/1020, Am/1023 (minor tenths) | bar 17 G4 -> **G#4** | 2 bytes | 0 -> 0 | 2 -> **0** |
| hornpipe Am/1052, Am/1059 (Picardy tenths, 3/2) | bar 17 G4 -> **G#4** | 2 bytes | 0 -> 0 | 0 -> 0 |
| bourree Am/1003 (4/4 minor tenth) | identical | identical | 0 -> 0 | 2 -> **0** |
| minuet C/1000 (3/4 grande, major) | identical | identical | 0 -> 0 | 0 -> 0 |

Trace, as predicted: the comma's tonic at `+1/4` (3/4) and `+1/2` (3/2); the final's V at `+1/4` (3/4)
or `+1/2` (3/2) and one tonic slot from the resolution downbeat; the grande's ii at `+1/2`, its V|V and
I|I halves merged.

**Tests** (targeted only, 200 passed): new `tests/cadence_harmonic_rhythm_test.py` (91: the rhythm
reading; every template x metre's planned slots tile the stamp and start only on a bass onset or
barline; the minor `final_neighbour` tenth sounds G# in all nine metres, both thirds, with a tonic slot
on the resolution downbeat; MUST REJECT a half-bar grid in 3/4 and 4/4, a bass too static for its
harmonies, a stamp of another length; a retrieved final keeps its half-bar slots), plus
`cadence_family_test` 22, `harmonic_planner_test` 25, `canon_grid_infer_test` 8, `cadence_renderer_test`
28, `cadence_ninth_close_test` 7, `notation_ornament_test` 8, `canon_bass_grid_test` 11. Lawcheck
`--new-only` clean on every changed `.py`. M008 measured directly: `harmonic_planner_cadence.py` 52
statements (largest function 12), `cadence_template.py` 45, `cadence_voice_geometry.py` 71,
`cadence_render_pipeline.py` 80 (unchanged), `canon_grid_infer.py` 40, `formal_planner_trace.py` 8.

**Docs reconciled:** `harmonic_grid.md` (cadence rows, the harmonic-rhythm paragraph, trace format),
`cadence_renderer.md` (the grid-rhythm contract; also the live `render_cadence` signature and the
suspension-type paragraph, both stale), `cadence_redesign.md` (build note), `cadence_planner.md`,
`canon_breathing_specs.md` and `planner_authority_specs.md` (the builder's signature and the held-V
example), `data/cadences/_readme.md`, the `templates.yaml` comments, `src/planner/_readme.md`, and the
`harmonic_planner` / `cadence_voice_geometry._insert_suspension` docstrings.

**Seen, not changed:** the one-bar `half_cadence` stamp opens its bass on the tonic, but an HC plans
one V, so beat 1 is planned V over a tonic bass. That is a question of which harmonies an HC plans, not
of rhythm; no shipped genre reaches an interior HC today (only a non-continuous `plan_cadences` spine
with a low-tension key arrival draws the phrase-antecedent slot).

## Bob -> Chaz checkpoint (sarabande Am/1003, branch Y vs pre-change X)

**Bob was isolated.** He was given only `workflow/bob.md` and the two `.note` files under neutral
names (X = pre-change, Y = branch), with no goal, diff or context. (A first version of this section
was written before his verdict arrived, from an inline, non-blind read. It is superseded here, and
a follow-up log entry corrects the first.)

**Bob (perceptual, blind).**
- X and Y differ in one note: bar 20 beat 2, upper voice, X G4, Y G#4, over E2.
- **X: not fit.** Its final cadence has no leading note: E with G natural, then A minor. The close
  sags, and it is weaker than the cadence two bars earlier (bars 18-19). Bars 7, 10 and 18 have
  already taught the ear the sharpened leading note, and X withholds it at the one cadence that
  matters.
- **Y: not fit as it stands, but he chooses Y.** It gets the one differing note right. Its cost is
  one awkward interval, the Y-only fault below. X's cost is the final cadence itself.
- **Faults** (Y only, X only, or both):
  - Bar 20, **X only**: the final cadence lacks its leading note [high].
  - Bars 20-21, **Y only**: G#4 leaps a diminished fourth up to C5 instead of resolving to A in the
    top voice [medium].
  - Bars 9-10, both: the upper voice leaps a major seventh, E4 to D#5 [high].
  - Bars 6-7, both: consecutive octaves, D4/D3 to E4/E3, both voices rising a step [medium].
  - Bars 13-14, both: consecutive fifths hidden by an octave shift, D5/G2 to C5/F3 [medium].
  - Bars 17-18, both: a direct octave into E4/E3, the top voice by leap [low-medium].
  - Bars 19-20, both: the bass plunges 22 semitones, C4 to D2 [high as data].
  - Bars 15-17, both: the bass climbs to D4, a minor third under F4 at bar 16 [medium].
  - Bars 1-20, both: the bass strikes the same pitch twice (minim, crotchet) in 15 of 20 bars and
    hops octaves; it is a root pulse, not a line [low, interpretation].
  - Bars 1-19, both: bare octaves between the voices on 13 main beats [medium].
  - Bars 18-19, both: a literal replay of bars 7-8 in both voices; A minor closes at bar 19 and
    again at bar 21 [medium].
  - Bars 8 and 19, both: G natural as a lower neighbour straight after a G# [low].
  - Whole piece, both: one rhythm (crotchet, two quavers, crotchet in 11 bars; minim, two quavers in
    4 more); the bass is minim-crotchet in 18 of 20 bars [low, interpretation].
- Density check (identical): upper 70 notes, bass 41; nothing shorter than a quaver; the lower
  voice never out-chatters the upper; the upper voice is clearly the lead throughout. The bass is
  too recessive: it never answers, so there is no call-and-response. The upper line has direction
  (bars 1-4 climb to G5, bars 11-14 to F5); the bass has none.

**Chaz (architectural).**
- **Bar 20, the leading tone is now sounded (Y).**
  - Cause: `harmonic_planner_cadence.cadence_harmony_protos` starts the V slot at the template bass's
    degree-5 onset, offset 14.5 (`final_neighbour` 3/4 bass 4@0, 5@1/4). `cadence_render_pipeline._select_pitches`
    then passes the grid to `spell_lines`, which reads `raised_natural_pcs` {7} there. Before the fix,
    the V slot started at the half bar, 14.625, so the same note read the iv slot.
  - Location: `.note` line 109, the only line that changed; 2 `.mid` bytes.
  - Trace: `L2h Harmony bar 20+1/4 Am V D`, `bar 21 Am i T`.
- **Bar 21, the two warnings are gone.**
  - Cause: the resolution bar is one T slot from the bass-1 onset. `check_chord_stated` now finds its
    root sounding, and `check_rooted_arrivals` finds A in the bass at the cadence onset
    (`driver_pipeline`: `(c.bar - 1) * bl`).
- **Bars 20-21, the leap from the leading tone (Bob: Y only in this metre).**
  - Cause: `final_family.yaml` `land_3` draws the tenth close on the `final_neighbour` template (soprano
    1-7-1). `cadence_render_pipeline._substitute_degrees_octaves` replaces the final soprano degree with
    3 for an IAC. The degree-7 note is therefore always followed by a leap to degree 3.
  - This is pre-existing wherever the 7 was already spelled raised. Bourree Am/1003 (4/4) sounds
    G#4 -> C5 on both sides, byte-identical. #0393 extends the raised spelling, and so the same
    diminished fourth, to the triple-metre minor tenths: 84 of 1000 minor draws. The Picardy tenths
    leap G#4 -> C#5, a perfect fourth.
  - Not a checker fault: 0 errors, and no rule reads melodic diminished intervals. It is the land_3
    soprano clausula's design, outside #0393's harmonic-rhythm scope. See Outstanding.
- **Bar 20, X only: no leading note.** This is the defect #0393 removes (the V slot started at the
  half bar, 14.625, after the 7's onset). Y does not have it.
- **The shared faults are byte-identical on both sides and outside this change.**
  - Rhythm cell, re-struck bass, bars 13-14 fifths, bars 6-7 octaves, bars 17-18 direct octave,
    bars 15-17 spacing, the bare octaves: the periodic model's gait span output
    (`gait.gait_span.render_gait`, its melody over the light bass).
  - Bars 18-19 replaying bars 7-8: `PeriodicModel.build_spans` stamps ONE `GaitVariant` (one
    `cadence_rank`) on every span, and `render_gait` renders each span's last bar from that
    variant's cadence cell. The spans ending at bars 8 and 19 therefore end with the same two bars.
  - Bars 9-10 seventh: the medial `comma` stamp's soprano seat (`cadence_planner_octaves._octaves_for`)
    against the gait span's last note.
  - Bars 19-20 bass drop: `_octaves_for`'s `is_final` grounding, which does not read the preceding
    gait seat (as #0387's checkpoint found).

## Outstanding: operator rulings, 2026-09-15 (the commit was approved)

- **The tenth close leaves its leading tone by a leap.** In every minor `final_neighbour` tenth, the
  soprano 7 leaps to 3: a diminished fourth under a minor third, a perfect fourth under a Picardy
  third. Before #0393, only duple metres raised that 7; now triple metres do too. It is not a
  regression in the checker sense. **Ruled: file it, own session.** Filed as #0402.
- **One line of canon code was touched.** `src/canon/canon_grid_infer.py` `_close_protos` now forwards
  `metre`, because `_cadence_bar_protos` needs the metre to find the template. No canon output can
  change: shipped canon_engine finals are retrieved, and its test's template-less close keeps its
  rhythm. The brief put canon code off limits; there was no signature-compatible, fallback-free way
  around it. **Ruled: accepted.**
- **The periodic renderer's shared faults** (Chaz above: one `GaitVariant` cadence cell on every
  span, so bars 18-19 replay bars 7-8, plus the octaves at bars 6-7 and 17-18 and on 13 main beats).
  They are byte-identical on both sides and outside #0393. **Ruled: file it, own session.** Filed as
  #0403.
