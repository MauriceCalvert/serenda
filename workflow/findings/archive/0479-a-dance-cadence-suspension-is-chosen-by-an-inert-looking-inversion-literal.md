---
id: 479
slug: a-dance-cadence-suspension-is-chosen-by-an-inert-looking-inversion-literal
severity: low
disposition: superseded
scope: composition_model.periodic, planner.cadence_planner
rules: [L029]
blocked_by: []
---

# A dance's cadential suspension is chosen by an inert-looking inversion literal

## Problem

`PeriodicModel.resolve_knobs` supplies `inversion_distances=[7] * (voice_count - 1)`, `stretto="none"` and
`opening_degree=1` as literals, commented as the inert defaults of a Form with no subject, with no
`# lawcheck: L029` justification (lawcheck reports all three; they pass the commit hook only as
pre-existing). One of them is not inert: `formal_planner` passes `brief.inversion_distances[0]` to
`plan_spine` as `inversion_interval`, and `cadence_planner.suspension_for` picks the cadential suspension
from it -- `"7-6" if inversion_interval == 7 else "4-3"`. So every dance's suspension type is decided by a
literal written for an imitative subject's inversion step, not by the dance or the corpus.

## Repro

Read: `periodic.py` `resolve_knobs` -> `formal_planner.py` (`inversion_interval=brief.inversion_distances[0]`)
-> `periodic.py` `plan_spine` -> `cadence_planner.plan_cadences(inversion_interval=...)` ->
`suspension_for`. Found while justifying the device_schedule Form's truly inert knobs (2026-09-17).

## Fix sketch

Measure which suspension Bach's dance cadences carry (7-6 against 4-3, by dance and metre) and draw it
for the dance's cadence plan from that mine, independent of the subject knobs; then `stretto` and
`opening_degree` can carry the inert L029 justification the other subject-less Forms use.

## Resolution -- superseded: the literal IS inert in effect, measured across the whole genre roster

Mixed scope, split by where the ROOT is. **No dance was composed.**

**The dance half -- `composition_model.periodic` -- closes with the shelving** (operator,
2026-09-21, *"it's still generating hornpipes and bourrees, tell it to stop that"*; the
precedent is `archive/0372-render-surface-opt-in-cannot-be-taken.md`). The fix sketch asks to
*"measure which suspension Bach's dance cadences carry ... and draw it for the dance's cadence
plan from that mine"*, which is a dance-only mine feeding a dance-only Form.
`PeriodicModel.resolve_knobs` is reachable only from `periodic`, and `periodic` is in
`legal_forms` in `data/taxonomy/legality.yaml` for exactly four occasions -- sarabande (line
149), minuet (150), bourree (151), hornpipe (152); the other five `periodic` matches (lines
27, 32, 34, 35, 36) are in the retired-occasion COMMENT block. All four are shelved.

**The shared half -- `planner.cadence_planner` -- was CHECKED, and it is clean. This is the
half that supersedes the finding.**

The finding's shape DOES reproduce in live code: the same literal appears in three Forms that
live genres select --
`composition_model/device_schedule_model.py:124` (`prelude`, `toccata_prelude`),
`composition_model/prelude_arch.py:272` (`prelude_arch`) and
`composition_model/solo_line.py:77` (`cello_prelude`) -- each commented *"inert -- no subject
to invert"*, each in fact read by `formal_planner.plan` at line 380
(`inversion_interval=brief.inversion_distances[0]`) and carried into
`cadence_planner.suspension_for`. So the coupling is real and it is not confined to the dance.

**But the choice it makes is degenerate, and that is a measurement, not an opinion.**
`suspension_for` branches only at `inversion_interval == 7`:

```
if tension >= 0.7: return "7-6" if inversion_interval == 7 else "4-3"
if tension >= 0.4: return "7-6"
return None
```

Every genre in `data/genres/` that states the knob opens it with **7**: `invention`, `duetto`,
`canon`, `canon_contrary`, `canon_fifth`, `canon_third` `[7]`; `sinfonia` `[7, 7]`;
`canon_engine`, `canon_contrary_accompanied`, `canon_fifth_accompanied`,
`canon_third_accompanied` `[7, 9]`. The planner reads index `[0]`, so it reads 7 in every one
of them; no genre file overrides it and there is no preset path that does. The genres that do
NOT state it get their Form's literal, which is also 7. **So the `else "4-3"` arm is
unreachable repo-wide**, the table collapses to `"7-6"` above tension 0.4 and `None` below,
and the literal selects exactly what a real subject knob selects. It is not the case that "the
dance's suspension type is decided by a knob written for a subject" in any way that a correct
knob would decide differently -- there is no discriminable difference to find, in the dance or
in any live genre. The finding's premise is superseded by that.

Two further narrowings found while checking, both reducing the reach further:
`build_cadence_spec` consults `suspension_for` only when the drawn clausula declares no figure
of its own (`draw.suspension_figure`, from `final_family.yaml`), and only when
`draw.suspension_ok and gesture.suspension`.

**What was FIXED (live code, no behavioural change, not ear-gated).** The defect that
survives the measurement is that the code and the spec both mis-state the situation, and doc
drift is a defect:
- `src/planner/cadence_planner.py` -- `suspension_for` now documents where
  `inversion_interval` actually comes from, that the four subject-less Forms pass a literal 7,
  that every stating genre also opens with 7, and that the 4-3 arm is therefore unreachable
  today. It also records that this is a fact about the current roster and NOT a licence to
  drop the parameter, since PR-021 is a real invertibility constraint.
- `docs/Tier4_Specs/cadence_planner.md` -- deleted the stale sentence *"The
  `inversion_interval` parameter is read from the `SubjectPair` passed to `plan_cadences`"*
  (it is read from `brief.inversion_distances[0]`), and replaced it with the supplier list and
  the dead-column fact, plus the `draw.suspension_figure` precedence.

No `.note` changed, so there is nothing to audition.

**Carried, not filed (the operator approves every finding, and none was created):**
1. `common/constants_cadence.py:195` `CADENCE_TELL_SUSPENSION_4_3 = "suspension-4-3"` is
   appended by `cadence_planner._tells_for` for ANY drawn suspension, including `"7-6"` and
   the clausula-declared `"9-8"`. Since the 4-3 arm is dead, the tell today names an interval
   the music never sounds, in every genre. Reaching it means changing a rendered-artefact
   string that data and readers may key on -- not a comment fix, so it was not taken here.
2. `composition_model/periodic.py:122`'s literal still carries no `# lawcheck: L029`
   justification, where its three sibling Forms do. Left deliberately: converting it means
   editing a dance-only module, and L029's *"existing sites are converted as the files
   carrying them are touched"* would pull that file's other sites in with it.
3. `src/composition_model/prelude_arch.py` currently fails lawcheck M009 pre-existing (a
   module named for the genre `prelude`). It was therefore NOT edited here, so this commit
   does not drag an unrelated rename in; its `[7]` comment is the one of the three left
   uncorrected.
