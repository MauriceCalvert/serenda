---
id: 101
slug: family-archetype-knob-inert
severity: medium
scope: tools/lab/static (Family control), src/brief/brief_resolver, src/subject_generator/kopfmotiv, src/subject_generator/gestures, src/composition_model
rules: [L021, D005]
blocked_by: []
disposition: implemented
---

# The lab "Family" (archetype) knob is provenance-only -- it changes no notes for any genre

## Repro / evidence

Lab compose `prelude` / `freude` / arch (or `invention`), seed FIXED, vary the
"Family" dropdown across all five values {scalar, triadic, chromatic, compound,
sequence}. Every run is byte-identical .note. Confirmed by the operator for both
the prelude (figuration) and the invention (imitative).

Trace of the input:
- The lab "Family" control (tools/lab/static/index.html:135, id="archetype")
  sends `brief["archetype"] = <value>` (index.html:304). This is the SUBJECT's
  melodic family -- distinct from `figure_family` {arpeggio, chromatic} (the
  prelude's figuration idiom) and from `rhythmic_archetype` (the affect's rhythm
  character).
- brief_resolver honours the pin: `if "archetype" in brief: archetype =
  brief["archetype"]`, else a seed draw from `archetype_bias`
  (brief_resolver.py:358-365).
- A whole-tree search for `.archetype` finds the chosen value consumed in
  exactly two places, NEITHER of which generates pitch:
    - exordium_writer.py:758 -- writes it into the subject's provenance YAML;
    - subject_stats.py:178 -- prints it.
- The subject is built by search_kopfmotiv (kopfmotiv.py): it enumerates signed
  DIATONIC interval tuples scored by chord/inversion/transform utility
  (score_kopfmotiv) with no archetype term, then takes per-rhythm-best and calls
  `rng.shuffle` (kopfmotiv.py:259) -- the shuffle erases any score bias from
  SELECTION (documented at kopfmotiv.py:261-268). The only SELECTION channel is
  the positional reorder at kopfmotiv.py:275-293, which today carries only the
  gesture_bias + mode-congruence steer, gated on `gesture_seeds and
  gesture_bias > 0`.
- The archetype-tagged head-gesture vocabulary
  (data/subject_gestures/head_gestures.yaml: scalar/triadic/chromatic/compound/
  rhythmic/dance) is the only place archetype labels touch real material, and it
  is admitted only when GESTURE_POOL_BIAS != 0 -- the "wire-but-zeroed v8"
  default (generate.py:184, gestures.py:13-15). Even when on, admission is
  shaped by gesture_bias + affect/mode congruence, never matched against
  `brief.archetype`.

Net: the primary creative control in the lab is dead. For figuration/periodic/
variation the model also hardcodes `archetype_bias=["scalar"]`
(figuration.py:100, periodic.py:72, variation.py:88), so even the seed draw is
fixed; for imitative a real archetype is chosen but only recorded.

## Why it matters

L021: a brief/UI knob that cannot take effect must say so, not silently no-op.
The control even ships a precise five-way tooltip ("scalar (runs), triadic
(broken chords), chromatic (semitone colour), compound (implied two voices),
sequence (built to repeat)") promising an effect it never delivers -- doc/UI
drift of the worst kind, since here the doc IS the control.

D005: the subject is meant to be COMPUTED from the budget; the melodic archetype
is exactly such a budget input, and it is currently predefined-as-label rather
than computed-into-pattern.

## Resolution path (operator ruling 2026-06-25: option 1 + grey)

Two coupled halves.

(1) Make the pin steer the subject (imitative genres). When `archetype` is
explicitly pinned, bias kopfmotiv SELECTION toward heads of that family. The
bias must ride the POSITIONAL channel (kopfmotiv.py:275-293), not the score
(the shuffle erases score for selection). Per family:
- scalar / triadic / compound: classify each enumerated candidate's diatonic
  interval profile (steps / thirds / alternating wide leaps) and pull matching
  heads forward, mirroring the gesture-congruence positional steer.
- chromatic: NOT expressible by the diatonic enumerator (it emits no
  semitones). Honouring it requires turning the dormant head-gesture path on for
  a pinned chromatic and filtering the gesture pool to archetype=="chromatic".
- sequence: NO head_gestures entry and no enumerator support for a
  repeated-cell-at-transposition structure. Honouring it needs a NEW sequence
  head constructor (build the kopfmotiv as a cell restated at a fixed interval).
  This is net-new generative code, not a wiring change -- the largest piece.

Determinism (A005): fire the steer ONLY on an explicit pin (the
`if "archetype" in brief` path). Corpus pieces do not pin archetype, so the
engraved-.note and CP-SAT model-snapshot guards stay byte-identical with no
golden regen; only pinned lab outputs change, and those are ear-gated (the
operator auditions them live).

(2) Grey when inapplicable (lab UI). Once imitative honours the pin, the Family
control is meaningful there and genuinely inert for figuration/periodic/
variation (which fix `archetype_bias=["scalar"]`). Disable/grey it for those
models -- extend the lab's existing per-genre knob-omission mechanism
(lab_core.py:110-114 already omits genre-inapplicable knobs such as
subject_length_bars). The two halves are coupled: until (1) lands the knob is
inert for ALL genres, so "grey when inapplicable" is only well-defined after (1)
makes it applicable for imitative.

## Acceptance (falsifiable)

- Unpinned corpus: engraved-.note guard + CP-SAT snapshot byte-identical (no
  regen).
- Per pinned family, a fixture asserts the engraved subject's interval profile
  matches the family (pinned scalar -> step ratio above threshold; pinned
  triadic -> third ratio above threshold; pinned chromatic -> >= 1 semitone;
  pinned sequence -> a detectable transposed-cell repeat) AND flips when the pin
  is removed -- a validator that has never failed proves nothing.
- Operator ear approves the pinned outputs in the lab.

## Related

archived #0070 (episode figuration head-agnostic -- distinctive heads
inaudible) and the dormant composer_gesture_steering project (GESTURE_POOL_BIAS
zeroed) are the same theme: the archetype-bearing gesture corpus exists but its
steering wire is cut.

## Resolution

Implemented the operator's 2026-06-25 ruling (option 1 + grey) in two coupled
halves. The steer fires ONLY on an explicit pin, gated by a new
`ResolvedBrief.archetype_pinned: bool = False` set in `brief_resolver` exactly
when `"archetype" in brief` (a seed draw from `archetype_bias` is NOT a pin).
The unpinned corpus is therefore byte-identical -- the engraved-`.note`
byte-identity guard passes UNCHANGED with no golden regen (6 passed / 1 skipped,
the sinfonia fast-skip).

(1) Pin steers the subject (imitative). When `archetype_pinned` the kopfmotiv
SELECTION is biased toward heads of the family. The bias rides the POSITIONAL
channel (`kopfmotiv.py`), not the score (the shuffle erases score for
selection), in two parts:

- *Per-rhythm-best is now archetype-aware*: each rhythm's representative is the
  highest family-MATCHING candidate (rank breaks ties), so a family head is not
  collapsed away before the reorder. Unpinned keeps the historical
  top-ranked-per-rhythm collapse.
- *Positional reorder*: each candidate's shuffled slot is pulled forward by its
  family-match ratio (`_archetype_match_ratio`, in [0,1]) x
  `KM_ARCHETYPE_STEER_WEIGHT`.

  Per family (`_archetype_match_ratio`):
  - scalar / triadic / compound: classify the candidate's signed diatonic
    pitch-level profile -- fraction of adjacent intervals that are steps
    (|d|==1), thirds (|d|==2), or alternating wide leaps (|d|>=floor with sign
    reversal, the implied two voices). Enumerated candidates already carry these
    shapes; the steer pulls the matching ones forward.
  - chromatic: NOT expressible by the diatonic enumerator. `generate.py` now
    turns the dormant head-gesture path ON for a pinned chromatic
    (`want_gesture_path`), and the steer matches only candidates seeded by a
    gesture the YAML tags `archetype: chromatic` (`_is_chromatic_gesture`,
    data-driven off `head_gestures.yaml`). The surviving chromatic gesture
    (`chromatic_neighbour`) leads the pinned pool, carrying its semitone /
    leading-tone colour.
  - sequence: a NEW constructor (`_sequence_seeds`) builds the kopfmotiv as a
    short cell restated at a fixed diatonic transposition, enumerating
    (internal, transpose) pairs with internal != transpose (the D006 asymmetry
    that reads as a restatement, not a scale), each run through the SAME e/f/g
    legality gates so an illegal restatement falls out. The match
    (`_sequence_coverage`) is graded by how much of the head lies in a
    consistent transposed chain, with a stepwise-floor factor so a leapier
    constructed sequence outranks a stepwise figure that only incidentally
    restates a two-note cell.

(2) Grey when inapplicable (lab). `lab_core.build_manifest` now returns
`archetype_applicable` (`_archetype_applicable`), True only when the genre's
`composition_model` is `imitative`; figuration/periodic/variation fix
`archetype_bias=["scalar"]` and ignore the pin. The lab front-end
(`applyArchetypeApplicability`) disables + greys the toolbar "Family" select and
forces it to `auto` where inapplicable, so the control is never offered as a
no-op (L021).

Engraved-pipeline confirmation (invention / C / seed 42, voice-0 head pitches):
unpinned `C D B C G A`; scalar `C D E F ...` (run); triadic `C A F C ...`
(broken chord); chromatic `C D B C E B` (chromatic_neighbour, semitone colour);
compound `C F B C G D` (alternating wide leaps); sequence `C F E A D E`
(transposed-cell repeat). FIVE distinct engraved heads where before all five
were byte-identical.

Tests (`tests/archetype_steer_test.py`, 13 fixtures incl. rejecting ones; new
`tests/lab_core_test.py::check_archetype_applicable_tracks_composition_model` +
`check_manifest_carries_archetype_applicable`): per-family fingerprint on the
engraved head, cross-family distinctness, the five-families-differ headline,
classifier units with their rejecting cases, and the lab grey applicability with
its rejecting (non-imitative) half. `validate.py` OK. Docs updated:
`brief_resolver.md` (Step 4 sets `archetype_pinned`), `domain.md` (the new
field).

Cascade (reported, not filed): the chromatic family is honoured at SELECTION
(the chromatic gesture now leads the pinned pool) but the rendered subject still
carries no APPLIED chromatic inflection -- `head_gestures.yaml`'s
`chromatic_inflections` field is loaded nowhere, so the half-step colour is only
the diatonic leading-tone the gesture already implies. Rendering true chromatic
accidentals is a separate render-layer feature, larger than this selection
steer.
