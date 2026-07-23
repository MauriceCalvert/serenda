---
id: 0190
slug: ttheme-deferred-roles
severity: low
disposition: open
scope: analysis/interpret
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
