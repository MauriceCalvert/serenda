---
id: 440
slug: affect-fields-parsed-and-read-by-nothing
severity: low
disposition: open
scope: brief, data.rhetoric
rules: []
blocked_by: []
---

## Problem

Four affect fields are parsed, validated and carried onto the `ResolvedBrief`, and nothing reads them
after that. They are `contour`, `notes_per_bar`, `sequenceability_weight` and the whole
`interval_vocabulary` block (`step_bias`, `max_leap_semitones`, `ascending_bias`, `chromaticism`,
`min_characteristic_leap_semitones`).

Their one read is `brief_dump`'s `asdict` into the `.brief`. That is the same state `codetta` was in
before #0375 retired it.

The affect files and their docs still say these fields shape the music. For example, the affects readme
calls `notes_per_bar` "the subject/figure density band" and `step_bias` "how strongly the line prefers
steps over leaps". Their consumers went with the kopfmotiv engine (`128812bf`) and the joint subject path
(SG Session 4, see #0419).

- `harmonic_grammar_campaign.md` already records `interval_vocabulary.chromaticism` as a dead field.
- `subject_dcp_brief.py` still sets all four. Its docstring calls `contour`, `notes_per_bar` and
  `interval_vocabulary` "search-DOMAIN bounds", which nothing now reads, and already lists
  `sequenceability_weight` as an inert placeholder.

The other affect fields are live: `mode` and `key_set` (the journey), `tempo_term` (the bpm),
`rhythmic_archetype` (`composition_model/base.py`) and `default_tension_curve` (the arc).

Found by #0397 while enumerating every affect reader. #0397 closed the affect key set, so these keys
stay legal because the parser reads them. Whether they should exist is a separate question.

## Repro — re-verified 2026-09-21, HOLDS, and the dead reach is longer than filed

```
git grep -n -E "\.(contour|notes_per_bar|sequenceability_weight|interval_vocabulary)\b" -- src tools ":!tools/lab"
```

On today's tree the hit list is exactly what the finding claimed: the threading in
`brief_resolver.py:365-369`, the validation in `brief_resolver_affect.py:148-151`, and unrelated
same-named attributes (`analysis/form/break_events.py` and `break_grammar_report.py` windows,
`analysis/harmony/harmony_rungs.py` and `checker/repetition_invariant.py` decorated-note contours,
`corpus/tools/canonical/*` `d.contour` rows, `realizer/realize_resolve.py`'s mined recipe contour,
and the `tools/mine_cello_prelude_*` tiles). No planner, realizer or checker reads any of the four
off a brief.

Two things the filed repro did not have:

1. **A SECOND read exists now, and it is not a consumer.** `brief_keys.RECORDED_KEYS` (`:80-82`)
   names all four, and `brief_recorded.assert_recorded_agree` iterates that set to refuse a `.brief`
   whose recorded value disagrees with the resolution (#0506, which post-dates this finding). That
   is a self-consistency check on the dumped value, not a music-shaping read — but it means
   retiring the four is not free (below).
2. **The consumer chain BELOW `notes_per_bar` is dead too.** `theory/rhythm_enumerate.py:158-190`
   still takes a `notes_per_bar: (min, max)` and derives a zone note-count window from it through
   `theory/rhythm_shape._derive_zone_note_counts:66`; the only production caller,
   `gait/gait_rhythm.py:68,89`, passes `note_count_range` instead, so that branch never runs
   (`rhythm_enumerate.py:182` asserts `notes_per_bar is not None` only on the path nothing takes).
   And `common/domain_brief.py:59` still
   says the BPM is derived from "tempo_term x metre x notes_per_bar (#0065)" — it is not:
   `planner/tempo.py:89` computes its own prevailing notes-per-bar from the base subdivision and
   the metre, and `data/rhetoric/tempo_terms.yaml`'s `reference_notes_per_bar` is the reference it
   divides by. That comment is the single most misleading claim in the tree about this field.

Same-named-but-unrelated `IntervalVocabulary` claims that are also false and were not listed:
`common/domain_instrument.py:14` calls `max_leap_semitones` a "STYLISTIC ceiling from affect
(clamped at generation)" — nothing clamps to it (and the PHYSICAL leap ceiling was excised entire
on 2026-08-31); `common/domain_subject.py:160` says `cell_sequenceability` is "weighted by
sequenceability_weight from affect" — nothing weights it, and `cell_sequenceability` is itself
declared and never read.

## What was fixed here without a ruling

Doc drift only; no behaviour moved and no field was added or removed.
`data/rhetoric/affects/_readme.md`, `brief/brief_resolver_affect.py`'s `_READ_BY_PARSER` comment and
`subject_generator/subject_dcp_brief.py`'s docstring now say plainly that these four are parsed,
validated and recorded but shape no note, and cite this finding. The readme's glosses are kept as
what each field MEANT, so neither ruling below loses the information it needs.

## What the operator must decide

**Retire the four, or wire one to a live generator.** One sentence either way; the analysis is done
and is below, so whichever you say the next session writes code and nothing else.

**RETIRE** — the blast radius, verified file by file:

| | |
|---|---|
| data | `data/rhetoric/affects/*.yaml` x8: drop `contour`, `notes_per_bar`, `sequenceability_weight` and the `interval_vocabulary:` block (5 sub-keys) |
| parser | `brief/brief_resolver_affect.py`: 4 `AffectResolution` fields, 4 names out of `_READ_BY_PARSER`, `INTERVAL_VOCABULARY_KEYS`, `VALID_CONTOURS`, `VALID_CHROMATICISM`, the `interval_vocabulary` mapping assert in `load_affect_data`, and 6 checks in `_validate_affect` |
| threading | `brief/brief_resolver.py:365-369` (4 lines); `brief/brief_keys.py:80-82` (4 names out of `RECORDED_KEYS`) |
| DTOs | `common/domain_brief.py:46-50` (4 `ResolvedBrief` fields); `common/domain_instrument.py:12-17` (`IntervalVocabulary` entire) and its re-exports `common/domain.py:27`, `common/domain_brief.py:20`; `common/testing/dto_builders.py:290-298,312-336` (`a_interval_vocab`, 4 `a_resolved_brief` params) |
| callers | `subject_generator/subject_dcp_brief.py:143-152` plus its 6 module constants and its docstring |
| tests | `affect_keys_test.py` (3 `interval_vocabulary` reject fixtures + the `contuor` repro's message assert), `common_testing_builders_test.py:57`, `exordium_recipe_test.py:80,84`, `formal_planner_fixtures.py:103-107`, `formal_planner_test.py:24`, `subject_dcp_brief_test.py:56-60`, `tempo_term_test.py:255,265` |
| docs | `docs/Tier1_Normative/grammar.md:39-43,147-151,354-359`; `data/rhetoric/affects/_readme.md`; `tools/composition_guide/digests.json` + the regenerated `docs/Tier5_Guides/composition_guide.html`; `src/subject_generator/rules.md:97` (already SUPERSEDED) |
| stale comments to correct either way | `common/domain_brief.py:59`, `common/domain_instrument.py:14`, `common/domain_subject.py:160` |

**The one cost of RETIRE that is easy to miss:** every `.brief` already written carries the four
keys, and `brief_keys.assert_known_keys` refuses a key no reader reads. Dropping them from
`RECORDED_KEYS` makes every existing `.brief` unloadable as input — the exact class of breakage
#0506 was filed to end. So retiring must either keep the four in `RECORDED_KEYS` as
write-nothing/read-nothing legacy names, or accept that old `.brief` files stop re-composing. That
is a second small ruling hiding inside the first, and it is why this is not a mechanical cull.

**WIRE** — if you would rather one of them earned its keep, `notes_per_bar` is the only one with a
consumer still standing: `theory/rhythm_shape._derive_zone_note_counts` already turns a `(min, max)`
band plus a zone ratio into a note count, and it is one call site (`gait/gait_rhythm.py`) away from
being live again. `contour`, `sequenceability_weight` and `interval_vocabulary` have no standing consumer
at all — wiring any of those is a new generator, not a wire, and would be its own design session.

Unblocks: nothing is blocked ON this; it is the affect layer's last untruth, and the queue keeps
re-discovering it (#0375, #0397, #0419 and now #0506 all brushed past it). Deciding it once stops
the rediscovery.

## Operator ruling 2026-09-21

**DELETE ALL FOUR.** `contour`, `notes_per_bar`, `sequenceability_weight` and the whole
`interval_vocabulary` block go -- from the affect data, from the brief, from the resolver's
threading and from its validation. Not a note changes anywhere.

Wiring the busyness knob is REFUSED: it would mostly repeat what the affect's rhythm setting
already does, and it would replace today's per-seed variety with a fixed band per mood -- fewer
pieces, not better ones.

**The second ruling, which the drain correctly said was hiding inside the first: BREAK THE OLD
BRIEFS.** `brief_keys.RECORDED_KEYS` names all four and `brief_recorded.assert_recorded_agree`
iterates that set, so deleting them makes an already-written `.brief` unloadable as INPUT. Accepted
deliberately: exactly three such files exist in the repo, nothing re-loads them, and keeping four
dead words legal in the vocabulary just to preserve that would leave the next reader tripping over
them. Drop them from `RECORDED_KEYS` in the same change.

Also name-and-leave, do NOT fix here (they are outside this territory and each is its own claim):
`domain_brief.py:59` says the BPM comes from "tempo_term x metre x notes_per_bar" while
`planner/tempo.py:89` computes its own; `domain_instrument.py:14` says "clamped at generation" and
nothing clamps; `domain_subject.py:160` says cells are "weighted by sequenceability_weight" and
nothing weights them. The dead chain below `notes_per_bar` -- `rhythm_shape._derive_zone_note_counts`,
unreachable because the one production caller passes `note_count_range` -- goes WITH the field.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
