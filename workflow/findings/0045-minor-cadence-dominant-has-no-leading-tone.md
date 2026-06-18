---
id: 45
slug: minor-cadence-dominant-has-no-leading-tone
severity: high
scope: cadence/templates
rules: [L007, L010, D004]
blocked_by: []
disposition: implemented
---

# A full cadence in a minor key sounds no leading tone — the dominant is hollow (aeolian)

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

The piece journeys C -> Am (bars 14-20) -> Dm (21-26) -> C. Count the
leading tones of each minor section in `output/x/invention_C_42.note`:

- A minor leading tone is G# (pc 8: midi 56/68/80). **Zero occurrences
  in the whole piece.**
- D minor leading tone is C# (pc 1: midi 49/61/73). **One occurrence**,
  and not at the cadence.

The A-minor deceptive cadence (bars 19-20, trace `L2 Cadence bar 20 Am
DC`) sounds, over its dominant (bass E), a soprano of C then B then the
resolution — never G#. The dominant is an open E-B fifth: functionally
aeolian, no leading-tone pull.

## Root cause

The grid declares the cadence dominant correctly as a TRUE V
(`L2h Harmony bar 19.5 Am V D`; `dominant_triad_pcs` puts pc 8 in
`chord_pcs`, `raised_natural_pcs` = {7}). But `spell_line`
(`harmonic_planner.py:156`) is a *respelling* pass: it raises a sounded
natural pc that is listed in `raised_natural_pcs`. It cannot *inject*
the leading tone. If no voice sounds degree 7, there is nothing to
raise, and the leading tone is simply absent.

No voice sounds degree 7 at the cadential dominant because the cadence
template never voices the cantizans clausula. `CADENCE_TEMPLATE_FOR_TYPE`
(`constants.py:140`) maps PAC, IAC, and DC all to `cadenza_composta`.
Its 4/4 form (`data/cadences/templates.yaml:33`):

```
soprano degrees: [4, 3, 2, 1]
bass    degrees: [4, 2, 5, 5, 1]
```

Over the dominant (bass degree 5) the soprano sounds degree 3 then
degree 2. The leading tone (degree 7) is in neither voice. In three+
voices it would sit in an inner part; in two voices the cantizans must
be carried by the upper voice or it disappears. `cadenza_semplice`
([2,1]/[5,1]) and `half_cadence` ([3,2]/[1,5]) have the same gap; only
`comma` ([7,1]) and `cadenza_trillata` voice the leading tone.

This is precisely the "aeolian wash in minor, cold closes" defect that
harmonic_grid.md states the grid was built to cure. The grid fixed the
*labels*; the leading tone is still emergent at the surface and, for the
workhorse cadence in minor, emerges as absent.

## Scope: three voicing paths, this finding covers the cadence path

A declared true dominant is voiced by one of three routes; none
guarantees degree 7 is sounded:

1. **Cadence-owned dominant half-bars** -> template degrees (this
   finding). The workhorse template omits degree 7 entirely.
2. **Episode dominant-prep pedal** (`episode_renderer.py:612`,
   `_pedal_follower`) -> the follower re-strikes the dominant ROOT
   (degree 5); the leader keeps its solved line. Leading tone present
   only if the solved leader happens to land on degree 7. (Follow-on
   finding.)
3. **Free episode dominants** (V->I motion slots) -> the solver's
   `chord_tone_cost` is a soft bias toward chord degrees (which include
   degree 7 via `chord_degrees_in_frame`). Often not voiced. (Follow-on
   finding.)

## Direction

Voice the cantizans in the upper voice of the full-cadence template so a
functioning minor dominant sounds its leading tone. Constraints the fix
must respect:

- No augmented leap into degree 7. In minor, degree 3 -> degree 7 is an
  augmented fifth / diminished fourth (R014 ugly leap). Approach degree
  7 from degree 2 (descending minor third, consonant) or by step.
- The `4-3` suspension path (`_insert_suspension`,
  `cadence_renderer.py:285`) expects a degree-3 soprano over the
  dominant; reconcile the new clausula with the suspension types or
  scope the suspension to templates that still carry degree 3.
- Octave provisioning: the planner supplies one octave per template
  degree. Changing the note count changes that contract; prefer a
  same-count edit ([4,3,2,1] -> [4,2,7,1]) unless the planner side is
  updated in lockstep.

Validator (D010, falsifiable): the piece checker should flag a
true-dominant slot at a cadence over which no voice sounds the
leading-tone pc (`unvoiced_leading_tone`), scoped as an error inside
cadence bars and a warning elsewhere (D012). Ship it with a fixture that
voices a hollow minor dominant and must be rejected.

## Resolution

Fixed in two coordinated layers (the template change alone was necessary
but not sufficient — see below).

1. **Template voices the cantizans.** `data/cadences/templates.yaml`:
   `cadenza_composta` soprano `[4, 3, 2, 1] -> [4, 2, 7, 1]` (4/4 and
   3/4). The leading tone (degree 7) now sounds in the upper voice over
   the dominant. The `2 -> 7` step is a descending consonant third (not
   the augmented `3 -> 7` minor would force); `assign_octaves` places
   degree 7 just below the tonic, so `7 -> 1` resolves up a semitone.

2. **Grid warrants the held dominant.**
   `harmonic_planner._cadence_bar_protos`: the full-cadence resolution
   bar now splits half-bar `D` (true V, held) | half-bar `T` (I for
   PAC/IAC, vi for DC), where it was a whole `T` bar. The 2-bar
   templates hold the dominant across the barline (composta bass deg 5
   spans rel 0.5-1.5, resolving on resolution-beat-3), so the cantizans
   leading tone sounds in that first half and takes its raise warrant
   (`raised_natural_pcs`) from a real `D` slot. Without this, `spell_lines`
   saw the leading tone over a tonic slot and left it natural; a
   renderer-local force (tried and discarded as the wrong layer) instead
   raised it and the checker rejected it as `unwarranted_chromatic` —
   the grid is the single source of harmonic truth the checker reads.

The cadence renderer is unchanged.

Verified: freude C seed 42 -> the Am and Dm deceptive cadences now sound
G#/C# over their held dominants (warranted); klage Am seed 42 -> the
home-key Am final PAC sounds its leading tone (G# count 3); both 0 hard
faults. Falsifiable guards: `check_render_pac_minor_voices_leading_tone`
(cadence_renderer_test) and
`check_minor_full_cadence_resolution_warrants_leading_tone`
(harmonic_planner_test). Docs updated: harmonic_grid.md, design.md.

The validator above (`unvoiced_leading_tone` piece-checker fault) is NOT
shipped here; the falsifiable tests cover the cadence path. The two
non-cadence voicing paths remain open: see #0046 (episode dominant-prep
pedal) and #0047 (free episode dominants).
