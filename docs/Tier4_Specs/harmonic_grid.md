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
  relations by construction — **except that it keeps a raise that
  is a CHORD TONE of its own slot, unless that tone is the chord's
  LEADING TONE and does not lead** (2026-09-22, #0411; L007's
  *"chord-required raises always"* and *"natural 6/7 in descent"*).
  A chromatic root or fifth keeps its raise either way (in the
  sharp-only encoding its "augmented second" is a third on paper);
  a leading tone entered by a rising augmented second keeps it only
  if its next pitch is the semitone above -- Bach takes that rising
  augmented second in 8.7% of his ascents from the 6th to the raised
  7th -- and falls to natural otherwise. Suppression and cascade
  repeat to a FIXPOINT, the repeat passes reading the other voices
  only, so a revert can never mint a natural against another
  voice's raise in the same slot);
- the piece checker takes the chromatic warrant (a sounded pitch
  outside the natural scale must be licensed by its slot:
  unwarranted_chromatic fault, amended L007/L010);
- the episode renderer realises `is_dominant_prep` slots as a
  dominant pedal (Phase H item 4): a repetition or free tail lying
  wholly inside prep slots puts a HELD dominant pedal in the LOWER
  voice (roles swap for the repetition when the planned leader was
  the bass) while the other voice keeps its solved line. **The hold
  owns the whole stretch** (operator ruling on #0465): the ZONE is
  the maximal contiguous run of prep slots, clipped to the episode
  (`render_seams.prep_zone`); the pedal pitch is chosen once at the
  zone's opening, so every repetition inside one build-up sounds the
  same note, and the emit path joins them into the ONE note the
  device is (`render_finalise.hold_pedals`). It is not re-struck per
  bar: that spelling relied on `tie_suspensions` to merge the
  attacks, and since #0037 that function tests what a suspension IS
  — a dissonance held and resolved down by step — which a consonant
  pedal is not, so nothing merged them. The corpus agrees
  (`tools/research/probe_dominant_pedal.py` over the two-part inventions:
  4 of 6 parks under a moving upper voice are ONE note, and Bach's
  one dominant park, BWV 774 b29, is a single note over 2.17 bars).
  A prep repetition also no longer loses the device to an ordinary
  figure: the finding-0314 arpeggio is excluded from a prep rep, as
  the two exchange paths already were. The free tail's endpoint
  knots snap to the grid chord at the episode end — bass to the
  root, upper voice to the nearest chord tone (item 3, functional
  bass at the joints).

## Types

```python
@dataclass(frozen=True)                 # src/common/domain_harmony.py, re-exported by common.domain
class HarmonicSlot:
    start:              Fraction        # absolute, whole-note units
    end:                Fraction        # exclusive
    local_key:          str             # journey key in force
    function:           str             # "T" | "PD" | "D"
    numeral:            str             # in local_key; "V/V" = secondary dominant
    root_pc:            int             # chromatic pitch class of the chord root
    chord_pcs:          frozenset[int]  # chromatic pitch classes
    raised_natural_pcs: frozenset[int]  # natural pcs sounding +1 semitone
    is_dominant_prep:   bool
    seam_grade:         str = ""        # the SEAM_GRADES member a W3 seam stamp wrote, else ""
```

`seam_grade` (fingerprints W3, 2026-09-23) records which graded approach a seam stamp put on the
slot: `light`, `approach` or `dwell` on the imitative model's episode seams. It is copied from the
proto by `resolve_protos`. The annotation's `Mod X (...)` text and the ` seam=` tag on the slot's
`L2h` trace line read it. No renderer reads it: the chord and its raises come from
`secondary_target` exactly as for any applied dominant.

Chord content is pitch classes, not degrees, so a consumer in any
degree frame (an episode rendering in `from_key`, a cadence in
`local_key`) reads the same harmony without frame conversion errors.
`raised_natural_pcs` says: any sounded natural pc p in this slot is
spelled p+1 (subject to the melodic convention below). It is the slot's OWN chord's raises
(`alterations_from_chord`), with one addition: a W3 approach's first half also declares the raises
of the chord it moves into, `V/incoming` (`Proto.leads_into`, `_forward_raises`; L010 as amended
2026-09-23), less any natural its own chord sounds. So that raise is the one a slot declares
WITHOUT a chord tone behind it.

## Construction (plan_harmonic_grid)

Runs in `formal_planner.plan` after entries/episodes/cadences (it
reads their bar ownership; the coverage invariant guarantees every
bar has exactly one owner). Per bar:

| owner | slots |
|---|---|
| cadence, full (2-bar stamp) | PD (IV), then D (true V), then T: I for PAC/IAC (the MAJOR I of a minor Picardy close), vi for DC (#0045). Each starts where the stamped template's bass arrives on it (below) |
| cadence, full (1-bar stamp, the interior `comma`) | D (true V) then T, at the bass's arrival on the tonic |
| cadence, 3-bar grand final | IV, ii, V, I, each at its bass arrival |
| cadence, HC | true V (the half cadence arrives on the dominant) |
| cadence, Phrygian | iv then true V, at the bass's (b)6 -> 5 step |
| entry (block-rendered: invention, duetto) | one chord per HARMONIC WINDOW — the half bar where the metre has one (`theory.metre.has_half_bar`), cut at a tonal answer's key windows — chosen from every note every entry voice sounds there, accidentals included (`harmonic_planner_windows`, #0462): each non-figural chromatic must be licensed (`theory.grid_harmony_warrant.pitch_is_licit`, via V or an applied V/x), a key-arrival bar's first window is the tonic unless that excludes it, and the admitted chord covering the most sounding duration wins; a window no line sounds in keeps the tonic-then-dominant convention. Replaces, for these genres, the whole-bar best fit of the lead line's two strong beats (v1.3 item 5, #0014) |
| entry (the woven sinfonia) | the whole-bar best fit of the subject's strong-beat degrees (v1.3 item 5, #0014; a tonal answer one slot per key window, #0436): the weave lays its surface after planning, so its sound cannot be read here (#0462) |
| figuration (device schedule) | the span's planned root for the bar, one whole-bar slot. On a `half_bar` piece (`ResolvedBrief.harmonic_rhythm`, prelude break plan B3) a plain bar is SPLIT at its half after every functional pass (`harmonic_planner_clock`): the planned root on the first half, a second chord drawn from the mined within-bar move and landing (`data/mined/_corpus/half_bar_clock.yaml`) on the second, never a degree whose root SET (its natural pc, plus the raised pc the #0360 quality draw may give a minor 6 or 7) meets the bar's own root or the next downbeat's, never the previous split bar's second chord again, before the final prep's V/V only a chord the final approach admits (`fixed_roots.final_approach`: not home V or vii, not the V/V's root, no natural of a pitch the V/V raises; #0527), and at a key seam only a PIVOT -- a degree whose natural triad lies inside the incoming key too (its scale; the raised sixth and seventh in minor); an excluded draw is re-mapped proportionally onto the admitted options (`half_bar_clock.drawn_admitted`), and a seam bar with no pivot holds (the B3 refit; `prelude_break_plan.md` S5.3). A bar whose root falls a fifth into the next downbeat holds (the dominant held into its resolution: one chord in 0.60 of such bars in the corpus against 0.21), as do a bar carrying an authored whole-bar function (dominant prep, applied V/V, seam pivot, Picardy tonic), a pedal bar, the last proto, and a bar the figure is planned to WALK -- a realised co-run's C bar (A3b, `plan_harmonic_grid(walked=)` from `texture_corun.planned_walk_bars`): Bach's breath slows the harmony with it (218 relief bars carry 217 chord windows, `relief_schedule` S10.4), and a walked cell may not attack the half at all; its ticket is still thrown, so every later bar draws as before. A metre with no half beat never reaches it: the brief narrows it to `bar` |
| episode (whole span) | a MOVING-bass progression: one root per HALF-bar (two slots per bar) from `episode.harmonic_progression` — a mined grammar walk (`plan_episode_progression`, `max_root_run=1`, open close). Replaced the single held transposition-root triad `root = wrap(1 + transposition_interval * rep + pl_offset)`, which held one chord across the bar on a non-modulating gap (every gap is single-key, so transposition is 0) and let the chord-tone figure TILE it (operator ruling 2026-08-21, episodes need real harmonic motion). ~2 root-changes/bar; no whole-bar-static chord. A **two-voice** episode also WITHHOLDS the key's diminished-triad degree(s) from the walk (`progression_planner._diminished_degrees`: vii in major, ii in minor): a root-position diminished triad has no omissible tone (root+dim-fifth tritone names its quality — all three tones essential), so two voices cannot state it and the grid would label a chord it never sounds (`chord_not_stated`). Bach's two-part inventions imply the diminished/dominant colour as a passing tritone between two lines, never as a spelled harmonic-skeleton root (operator ruling 2026-08-21). Gated on `voice_count == 2`; three+ voices spell it. A two-voice MINOR episode also withholds its natural VII (`progression_planner._minor_subtonic`, operator ruling 2026-09-28): with ii withheld VII was the tonic's only step neighbour and was drawn as a dominant that cancels the leading tone (i-VII-i, V-VII-V); Bach's minor inventions resolve VII to i 0 of 13, every one in a sequence or a modulation into III, so the free walk gives it nothing to do (the `D.sequence` panels keep it) |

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

**Authored bars** (`plan_harmonic_grid(authored=...)`, #0527; default empty, so every other caller
is unchanged): bars whose harmony the composition model writes itself after the grid — the device
schedule passes its pre-cadence gather, whose V7 … I arc over the pedal is its own approach. The prep
zone stops at an authored bar (a gather ending takes no prep) and no seam pivot arrives on one, so no
pass reads a chord that is never heard (the half-bar clock had read the prep's overwritten V/V there
as the next downbeat). The device schedule's body walk plans the prep's V/V and V (or the gather's
arc) as fixed roots before it draws (`device_schedule_sounding_roots`).

**The opt-in applied-dominant passes** (the planned secondaries before the dominant prep, the rest
after it in `_apply_harmony_passes`) each work on protos, never
re-keying `local_key`. Each stamps `secondary_target` (the key whose dominant the slot is) with a
`numeral_override`. `_resolve_chord` then builds `dominant_triad_pcs(target)` with function D, and
files its raised tones in `raised_natural_pcs`.

| pass | flag (who sets it) | what it stamps |
|---|---|---|
| planned secondaries (`apply_planned_secondaries`) | `secondaries` (the solo line) | the bars a Form placed up front, before any other pass |
| sequence bloom (`_apply_sequence_applied_dominants`) | `applied_dominants` | a descending-fifths sequence's 2 → 5 step as `V/V`, one per cycle |
| figuration seam pivot (`_apply_seam_applied_dominant`) | `pivot_seams` (the device schedule, always) | the last whole outgoing bar of a FIFTH-UP figuration→figuration seam as `V/V`; skip families, cadence-abutting seams, non-fifth seams and seams whose arrival bar is a dominant-prep or `authored` bar are left alone (`voices_seam`, #0527; W3's prelude arm grades it) |
| episode seam pivot (`_apply_seam_applied_dominant_imitative`) | `pivot_seams` (the imitative model, from `confirm_key_seams`) + `seam_grades` | the outgoing EPISODE bar's two halves, by the grade drawn for the arrival (fingerprints W3): `light` = the last half `V/incoming`; `approach` = V of the incoming key's dominant, then `V/incoming`; `dwell` = `V/incoming` on both halves; `deceptive` → `light`; on the WOVEN sinfonia every grade
stamps `light` until W8 §5 (`SeamGrade.stamp`, charter §5.1 item 18). An approach's first half also
declares `V/incoming`'s raises (L010 as amended 2026-09-23). A cadence joint (a carried cadence on the bar before, or a cadence-owned arrival) is traced and left alone; an entry-owned bar before an arrival is refused; so is an episode seam with no grades |

The episode pass's numerals, and an entry window's applied V/x (`harmonic_planner_windows`), come
from `harmonic_planner_seam_grade.applied_dominant_numeral`. It gives the target key's degree in the
OUTGOING key, cased by the target's mode, or plain `V` for the outgoing key's own dominant. So C→G
`approach` reads `V/II` (A major, raises {0}), then `V/V` (D major, raises {5}). The figuration pass
and the sequence bloom still write a literal `V/V`.
The sequence bloom and both seam passes leave a proto that already carries a functioning dominant
(`secondary_target`, `force_dominant`, `is_dominant_prep`) as it is. The graded episode pass traces
that case.

**A cadence's harmonic rhythm is its template's (#0393).** The planner
decides WHICH harmonies a cadence plans (the rows above); WHEN each one
starts is read from the stamped template (`data/cadences/templates.yaml`),
the one authority: the onsets at which the template's bass moves to a new
degree (`cadence_template.bass_harmonic_rhythm`). The k planned harmonies
take the bass's last k degree runs; a bass that moves inside the opening
harmony (composta's 4-2, the grande's 4-3) stays in it, and a re-struck
degree (composta's 5-5 across the barline) is one held harmony, cut at the
barline into one slot per bar. So `final_neighbour` in 3/4 (bass 4 5 1 at
0, 1/4, 3/4) plans IV on beat 1, V from beat 2 -- where its soprano's
leading tone sounds and takes its raise warrant -- and I from the
resolution downbeat, the whole bar; `cadenza_composta` in 4/4 (bass 4 2 5 5 1)
holds V from the approach half bar to the resolution half bar. The fixed
half-bar split this replaced put that 3/4 leading tone in the IV slot, left
it natural, and planned a held V under every downbeat tonic. The cadence
renderer refuses a grid whose slot starts where the stamp's bass does not
move (`cadence_renderer.md`, Minor mode).

A **retrieved** final (a verbatim Bach gesture, `cadence_redesign.md` §11)
has no template: its bars keep the half-bar functional annotation (IV | V,
V | I; the grand IV | ii, V | V, I | I), which the checker scopes the chord
checks out of.

Sub-bar slots exist in cadence bars, episode bars (the episode's half-bar
moving bass, above) and the figuration bars of a `half_bar` device-schedule
piece (above), and nowhere else: outside that clock the cadence concentration
IS the harmonic-rhythm acceleration of item 5.

## The dominant upgrade rule (OD-1/B2)

`data/harmony/functions.yaml` maps each diatonic root degree to
(numeral, function). A degree-5 D-function slot is upgraded to the
TRUE dominant chord (major third = leading tone, numeral "V",
`raised_natural_pcs` filled) exactly when the dominant functions:

1. cadence dominants (approach D half-slots, HC resolutions),
2. dominant-prep slots,
3. secondary dominants (always true dominants of their target), and
4. a slot whose successor is a T slot a fifth below (V -> I motion).

**RULED 2026-09-22 (#0411): a minor key area's dominant CARRIES its leading tone**, whether or
not it resolves down a fifth. This reverses the reading that stood here -- *"a sequence-interior
minor v with no resolution keeps its natural third"* -- which the corpus refuted and which the
operator has now amended out of L010 itself.

Over Bach's 15 Sinfonias a minor key area of >= 3 bars sounds its own leading tone in 33 of 36
cases (91.7%), and a degree-5-rooted chord in a minor local key carries it in 99 of 130 (76.2%)
-- against our 0%, while our MAJOR degree-5 slots carry it at 100% because there the plain triad
already is the dominant. The contrast is **91.7% inside the station against 6.1% at its
boundary**: the raised degree is a property of the station's INTERIOR, which is precisely what
the old reading forbade.

**It is a CONSTANT, not a draw.** No discriminator was found -- the successor chord, the position
in the key area and the metric position all fail -- and "always raise" beat every conditional
tested, 95/126 against 93/126. That is what settles it: there is no rule waiting to be found, so
the draw route (S18's `draw_quality`, blocked anyway at 15 sinfonia movements against
`HULL_MIN_POPULATION` 16) is not needed and the population floor no longer blocks anything here.

Accepted cost: it overshoots Bach's minor rate by 24 points -- the same overshoot already accepted
in major (100% against 80.8%) -- and takes a 100-point mode asymmetry to none.

Do not re-derive any of this, and **do not widen the rule to the deceptive V -> VI**: that was
measured at 58%, BELOW the base rate, and is outside the ruling.

Secondary dominants deployed by construction: V/V on the first bar of
the 2-bar final prep, and the applied dominants of the passes above,
any V/x (V/vi, V/ii, V/bVII, ... on the seam pivots; V/V in a fifths
sequence; a Form's planned secondaries). [2026-09-23: this read "V/V
only (first bar of the 2-bar final prep)", stale since the seam
pivots and the sequence bloom landed.] Chromatic enrichment beyond
dominants is not built.

## Validation

The builder asserts: contiguous coverage of [0, total_bars * bl);
nonempty triads; functions within the T/PD/D vocabulary; every chord
pc diatonic or one semitone above a diatonic pc of `local_key`
(raised_from_chord asserts — the grid can never demand an unwarranted
chromatic). Trace: one `L2h Harmony bar N[+offset] key numeral function
[prep] [seam=<grade>]` line per slot (D003), where `offset` is the slot's exact start
inside the bar in whole notes (`bar 20+1/4` is beat 2 of a 3/4 bar), and
`seam=` names the W3 grade a seam stamp wrote (Chaz reads it against
`L1 SeamGrades`).
