---
id: 0190
slug: ttheme-deferred-roles
severity: low
disposition: implemented
scope: src/corpus/tools/canonical
rules: [E007]
blocked_by: []
---

# T5 tTheme emits head/subject/answer; episode/ritornello/countersubject deferred

## Context

Spec T5 (`docs/Tier3_Design/bach_clean_decoration_interpretive.md`) lists
`tTheme.role in {subject, answer, countersubject, head, episode, ritornello}`. The
first-pass build (`analysis/interpret/theme_build.py`, @merge) emits the three
**mechanical** roles only -- `head` (opening of the earliest-onset voice, conf 0.9),
`subject` (head restatement, exact 0.85 / contour 0.5), `answer` (first entry in another
voice, 0.5) -- matching the spec's framing that thematic roles are "subjective;
low-confidence rows go to verification."

## Deferred (the verify tail)

- **episode** -- the negative space between entries (no entry, no cadence). Derivable by
  inverting entry-coverage against `tCadence`, but needs an arrest/gap threshold; low value.
- **ritornello** -- a head-frame recurring near-verbatim at a `tSection.bar_lo` / after a
  `tCadence`. Reuse `analysis/form/form_windows._return_marker` (>=0.7 similarity) + cross-
  reference `tSection`/`tCadence`.
- **countersubject** -- the lead-voice material concurrent with the answer, IF it recurs
  against a later entry. Brittle; genuinely subjective (conf <=0.3).

## Observations from the corpus run (nct_scratch.db, 882 pieces)

- 882 heads, 30,280 subjects (3,022 exact / 27,258 contour), 735 answers; 735/882 (83%)
  pieces show a detected imitative answer. BWV0781 surfaces the head(S)+answer(B, off 1.12)
  invention structure correctly.
- Contour matching can over-produce on a highly repetitive piece (BWV0543 Prelude Am = 787
  themes vs median 20), all at conf 0.5. If ritornello/episode land, tighten the contour
  gate (require a longer or rhythm-keyed head) for such pieces.

## Fix

Add the three roles as a second pass over the same head-restatement machinery + `tSection`/
`tCadence`, each low-confidence (verify tail). Ship each with an E007 reject fixture
(a head stated once -> no ritornello; wall-to-wall entries -> no episode).

## Resolution (2026-07-31)

All three roles ship. Paths in the Context above are stale — the interpret layer moved into the
canonical pipeline as phase 9, so `theme_build.py` is `interpret_theme_build.py` and the spec is
`canonical_corpus_spec.md`, not the deleted `bach_clean_decoration_interpretive.md`.

**New code.** `interpret_theme_verify.py` (pure) holds the three detectors; `interpret_theme_build.py`
is the writer, split out of `interpret_vocabulary` because the theme half now carries the role
partition, the tail and T4's cadence read, and M008 caps a module at 80 SLOC. `streams_of` stays in
`interpret_vocabulary` and is imported, so the A007 one-read property that module's docstring
argues for is preserved.

**The roles, and what each is grounded in.**

- **ritornello** — an EXACT restatement whose onset falls at or within `RETURN_WINDOW` (2.0 whole
  notes) after an INTERIOR `tCadence.onset`; one per seam, earliest wins. Read off the offset axis,
  never bars, so nothing has to map a bar-keyed cadence onto an offset-keyed theme.
  `_return_marker` was deliberately NOT imported — A009 forbids `corpus -> analysis`, and its
  0.7-similarity signature is weaker than the exact interval match this pass already holds.
- **episode** — the gaps no entry occupies and no cadence divides. The length threshold is the
  HEAD'S OWN LENGTH rather than an authored "arrest/gap threshold": an episode is a stretch where
  the subject could have been stated and was not, so the subject is the only non-arbitrary
  yardstick. This removed the one knob the finding said the role needed.
- **countersubject** — the lead's interval figure against the answer, emitted ONLY if that figure
  recurs against a later entry in a stream not carrying it, at conf 0.3 (the finding's ceiling).
  A minimum of 3 intervals; a doubtful window refuses, as it does for a head.

**A schema change, deliberately.** `tTheme.actuator` is now nullable and is NULL for exactly
`MOVEMENT_ROLES` (`episode`): an episode is the head's absence from the WHOLE texture, so naming
one stream would be a location the label does not have. Per #0203 the NULL is not left to ride on
an absence — invariant 11's licence PERMITS it only there and invariant 14 REQUIRES it there, so
both directions are falsifiable.

**Gates widened, and built from the vocabulary rather than re-spelled.** `interpret_theme` now
exports `THEME_ROLES` / `ENTRY_ROLES` / `MOVEMENT_ROLES`; `certify_fields`'s `tTheme.role` domain
and the `actuator` licence are built from them, as is T6's entry query. Invariant 14's ref-span
clause was widened from `role IN ('subject','answer')` to every non-head role — a check naming
roles is exactly how three new ones arrive unchecked.

**`ritornello` is a REFINEMENT of `subject`, not a second row.** The roles partition the spans, so
T6's `_theme` reads `ENTRY_ROLES` and its `entries_all` / `has_answer` features are unchanged by
the new label. That count is also what finding #0191's third scan consumes, so the head-recurrence
scan is this role rather than a second implementation (A007).

**Tests.** `tests/corpus/interpret_theme_verify_test.py` — 12 checks, 8 of them rejects, including
both fixtures this finding named by hand. Existing suites stay green (531 passed over
`tests/corpus` + `tests/analysis`).

**Not done, and not deferred silently:** the contour-gate tightening this finding floats for
highly repetitive movements (BWV0543 at 787 themes). It was conditional on ritornello/episode
landing, and it is a CALIBRATION change to `interpret_theme`, judged against the built corpus
rather than a fixture — so it wants a corpus rebuild and a measurement, not a code change ridden
in on this one. Nothing here depends on it.
