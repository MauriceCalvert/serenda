---
id: 0183
slug: rename-ambitus-to-compass-instrument-sites
severity: low
disposition: implemented
scope: src/composition_model, src/driver_pipeline, docs
rules: [A007]
blocked_by: []
---

# Rename A3: `ambitus` → `compass` at INSTRUMENT-range sites only (a misuse fix)

Per `d:\downloads\rename.md` §A3 and `vocabulary.md` §6: "ambitus" was being used for an
**instrument's** physical range, which is a **compass** question. Reserve **ambitus** for
a **line's** realised span. This is an audited, site-by-site fix, NOT a blanket sweep —
the two meanings coexist in the code.

## Repro (audit)

Instrument-range misuse (→ compass): `driver_pipeline._assert_ambitus_overlap` + its
message "voices' ambitus must overlap"; `composition_model/base.py`
`min_voice_overlap_semitones` docstring "instrument ambitus"; `imitative.py` "their
ambitus overlap". Correct line-span usage (KEEP ambitus): `episode_planner_skeleton.py`
`km_ambitus`/`cs_ambitus` (a line's max−min pitch), and `viterbi_design.md`
`diatonic_ambitus` / "ambitus must fit the target register".

## Resolution

`_assert_ambitus_overlap → _assert_compass_overlap` (def + all callers + the test);
the instrument-range prose in `base.py`, `imitative.py`, `driver_pipeline.py` and the
assert message → "compass"; `git mv tests/ambitus_overlap_test.py →
compass_overlap_test.py`. `composition_guide.html` "instrument ambitus overlap" → compass,
and its mis-linked "compass" glossary reference (which pointed at `ambitus.html`) →
a **new** `music4dummies/compass.html` page (instrument's fixed span); `ambitus.html`
definition realigned to "a line's realised span" with the compass/tessitura distinction.
The line-span `*_ambitus` variables and `viterbi_design.md` were correctly left as
**ambitus**. Test passes (4); compose (incl. imitative `invention`, which runs the
renamed assert) is **byte-identical** `.note` vs baseline (the rename touches no
generation logic). Relates to
[[0180-definitions-conflicts-vocabulary-hierarchy-forces]], A1 (0181), A2 (0182).
