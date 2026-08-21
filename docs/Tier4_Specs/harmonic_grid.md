# HarmonicGrid — per-bar/half-bar functional harmony

Status: implemented (v1_2_plan Phase H item 1, ratified 2026-06-11).
Module: `src/planner/harmonic_planner.py`. Types:
`HarmonicSlot`/`HarmonicGrid` in `src/common/domain.py`. Function
table: `data/harmony/functions.yaml` (A003). Design background:
docs/Tier5_Guides/harmony_design.md.

## Purpose

Before v1.2, harmony was emergent: episodes implied chords by
sequential transposition, cadences stamped formulas, and nothing else
in the piece argued a progression (ruling 5's diatonic floor). The
second listening (2026-06-11) heard the ceiling: pandiatonic drift,
aeolian wash in minor, cold closes. The grid replaces emergence with
a planned per-bar (half-bar near cadences) functional progression
that downstream consumers read:

- the episode solver takes chord-tone context per grid position from
  the slot sounding at that onset (was: per-repetition transposed
  numerals computed in the renderer);
- the renderers take chromatic spelling from the slot
  (`raised_natural_pcs` — the OD-1/B2 warrant), COORDINATED across
  all of a section's voices (`spell_lines`, v1.3 item 4, OD-3
  "suppress": a raise yields wherever another voice sounds the
  natural pc in the same slot window, and the cascade removes any
  augmented second the suppression would leave — no false
  relations by construction);
- the piece checker takes the chromatic warrant (a sounded pitch
  outside the natural scale must be licensed by its slot:
  unwarranted_chromatic fault, amended L007/L010);
- the episode renderer realises `is_dominant_prep` slots as a
  dominant pedal (Phase H item 4): a repetition or free tail lying
  wholly inside prep slots puts a re-struck dominant pedal in the
  LOWER voice (roles swap for the repetition when the planned leader
  was the bass) while the other voice keeps its solved line; the
  free tail's endpoint knots also snap to the grid chord at the
  episode end — bass to the root, upper voice to the nearest chord
  tone (item 3, functional bass at the joints).

## Types

```python
@dataclass(frozen=True)
class HarmonicSlot:
    start:              Fraction        # absolute, whole-note units
    end:                Fraction        # exclusive
    local_key:          str             # journey key in force
    function:           str             # "T" | "PD" | "D"
    numeral:            str             # in local_key; "V/V" = secondary dominant
    chord_pcs:          frozenset[int]  # chromatic pitch classes
    raised_natural_pcs: frozenset[int]  # natural pcs sounding +1 semitone
    is_dominant_prep:   bool
```

Chord content is pitch classes, not degrees, so a consumer in any
degree frame (an episode rendering in `from_key`, a cadence in
`local_key`) reads the same harmony without frame conversion errors.
`raised_natural_pcs` says: any sounded natural pc p in this slot is
spelled p+1 (subject to the melodic convention below).

## Construction (plan_harmonic_grid)

Runs in `formal_planner.plan` after entries/episodes/cadences (it
reads their bar ownership; the coverage invariant guarantees every
bar has exactly one owner). Per bar:

| owner | slots |
|---|---|
| cadence, approach bar (full) | half-bar PD (IV) then half-bar D (true V) |
| cadence, resolution bar (full) | half-bar D (true V, held) then half-bar T: I for PAC/IAC, vi for DC (#0045) |
| cadence, resolution bar (HC) | true V (whole bar — the half cadence arrives on the dominant) |
| cadence, HC approach bar | half-bar T then half-bar PD |
| entry | best-fit chord of the LEAD LINE's strong-beat degrees in the bar (treatment-transformed: inversions are mirrored first; v1.3 item 5 — replaced the tonic-half/dominant-half guess that declared dominants over content outlining nothing of the kind, #0014); falls back to the old convention when the line ends before the bar |
| episode (whole span) | a MOVING-bass progression: one root per HALF-bar (two slots per bar) from `episode.harmonic_progression` — a mined grammar walk (`plan_episode_progression`, `max_root_run=1`, open close). Replaced the single held transposition-root triad `root = wrap(1 + transposition_interval * rep + pl_offset)`, which held one chord across the bar on a non-modulating gap (every gap is single-key, so transposition is 0) and let the chord-tone figure TILE it (operator ruling 2026-08-21, episodes need real harmonic motion). ~2 root-changes/bar; no whole-bar-static chord. A **two-voice** episode also WITHHOLDS the key's diminished-triad degree(s) from the walk (`progression_planner._diminished_degrees`: vii in major, ii in minor): a root-position diminished triad has no omissible tone (root+dim-fifth tritone names its quality — all three tones essential), so two voices cannot state it and the grid would label a chord it never sounds (`chord_not_stated`). Bach's two-part inventions imply the diminished/dominant colour as a passing tritone between two lines, never as a spelled harmonic-skeleton root (operator ruling 2026-08-21). Gated on `voice_count == 2`; three+ voices spell it |

An entry's bars are all keyed in the entry's OWN `local_key`, never the
journey key at each bar. Key arrivals are placed by proportion (`key_planner`),
span-agnostic, so an arrival can fall inside a multi-bar entry; keying the
spilled bar by the journey would put the new key's harmony under a subject still
spelled in the entry key — a false relation at the seam. A subject statement is a
tonally-stable object, so the modulation defers to the following section boundary
(the episode), where baroque practice modulates. Episodes and cadences take the
journey key at their bar as usual. (A non-straddling entry has
`local_key == journey key` at every bar, so its grid is unchanged.)

Then dominant preparation (item 4) overrides episode-owned bars
immediately before each full cadence: the final close takes
`DOMINANT_PREP_BARS_FINAL` (2) bars — V/V then a V marked
`is_dominant_prep` — and intermediate full cadences take
`DOMINANT_PREP_BARS_INTERMEDIATE` (1) bar of V. Entry bars are never
overridden (the subject statement takes precedence); a cadence with
no episode bar before it gets no prep and the skip is traced
(`L2h Harmony: ... dominant prep skipped`).

Half-bar slots exist only in cadence approach and resolution bars and
nowhere else: that concentration IS the harmonic-rhythm acceleration of
item 5. Across a full cadence the dominant is one held chord spanning
the barline (approach beat 3 through resolution beat 2), because the
2-bar templates resolve on resolution beat 3, not the downbeat; the
cantizans leading tone sounds in the resolution bar's first (D) half and
takes its raise warrant from there (#0045).

## The dominant upgrade rule (OD-1/B2)

`data/harmony/functions.yaml` maps each diatonic root degree to
(numeral, function). A degree-5 D-function slot is upgraded to the
TRUE dominant chord (major third = leading tone, numeral "V",
`raised_natural_pcs` filled) exactly when the dominant functions:

1. cadence dominants (approach D half-slots, HC resolutions),
2. dominant-prep slots,
3. secondary dominants (always true dominants of their target), and
4. a slot whose successor is a T slot a fifth below (V -> I motion).

A sequence-interior minor v with no resolution keeps its natural
third: B2 licenses the leading tone where dominant function HOLDS,
and a passing step of a descending sequence is not a functioning
dominant. This is the deliberate reading of the amended L007/L010.

Secondary dominants currently deployed by construction: V/V (first
bar of the 2-bar final prep). The slot type supports any V/x; V/vi
and chromatic enrichment beyond dominants await the third listening.

## Validation

The builder asserts: contiguous coverage of [0, total_bars * bl);
nonempty triads; functions within the T/PD/D vocabulary; every chord
pc diatonic or one semitone above a diatonic pc of `local_key`
(raised_from_chord asserts — the grid can never demand an unwarranted
chromatic). Trace: one `L2h Harmony bar N[.5] key numeral function
[prep]` line per slot (D003).
