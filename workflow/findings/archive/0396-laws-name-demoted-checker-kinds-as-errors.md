---
id: 396
slug: laws-name-demoted-checker-kinds-as-errors
severity: medium
disposition: implemented
scope: docs.Tier1_Normative.laws, common.constants_piece
rules: [D012, E010]
blocked_by: []
---

## Problem

The Tier-1 law text and the live checker tiers disagree on whether parallel perfects and voice
crossings gate an audition. One of them is wrong, and only the operator can say which.

- **The law text.**
  - `laws.md` D012: "parallel fifths/octaves are reported as errors".
  - `laws.md` E010 defines the audition gate as "the D012 tier: parallel perfect intervals,
    unwarranted chromatics, voice crossings, and the rest".
- **The live tiers.** `src/common/constants_piece.py` `PIECE_ERROR_KINDS` is `range`,
  `literal_repeat`, `span_boundary` and `unwarranted_chromatic`. `parallel_perfect`,
  `voice_crossing` and `voice_unison` sit in `PIECE_WARNING_KINDS`. The code comment cites an
  "operator ruling 2026-08-28, corpus-calibrated": over the 14 two-part inventions, real Bach trips
  them 16, 10 and 5 times.
- **A third voice.** `docs/Tier3_Design/checker_bach_calibration.md`, the document that comment
  cites, still opens "PROPOSED — awaiting operator approval. No rule changed yet."
- **Generation keeps them hard.** `TWO_VOICE_HARD_ERROR_KINDS` still lists `parallel_perfect`, so
  the subject and seat gates refuse parallels at source. This is deliberate (the same 2026-08-28
  comment), and a ruling should state that it stands.

Why it matters now: #0368 (inversion entries sound parallel perfects that pass as warnings) needs
to know which tier to design against. Its open question is exactly this.

## Repro

```
git grep -n "D012\|E010" -- docs/Tier1_Normative/laws.md
git grep -n "PIECE_ERROR_KINDS\|PIECE_WARNING_KINDS" -- src/common/constants_piece.py
git grep -n "PROPOSED" -- docs/Tier3_Design/checker_bach_calibration.md
```

Read on the tree 2026-09-15 (`33f7155e`).

## Fix sketch

Ask the operator one question: does the audition gate (E010) refuse parallel perfects and voice
crossings, or are they corpus-calibrated warnings?

- **If the tiers stand:**
  - amend D012 and E010 to name the calibrated tier;
  - flip `checker_bach_calibration.md` to ruled, with the date;
  - reconcile every doc that states the old tier (`git grep parallel_perfect -- docs`);
  - no code changes.
- **If the laws stand:**
  - move the three kinds back into `PIECE_ERROR_KINDS`;
  - expect pieces that carry Bach-rate parallels to stop auditioning, so re-check the audition
    anchors before the change lands;
  - retire the calibration proposal.

## Why its own session

It waits on an operator ruling, it edits Tier-1 text, and #0368's design depends on the answer.

## Resolution

Operator ruling 2026-09-15: **the checker tiers win.** `parallel_perfect`, `voice_crossing` and
`voice_unison` stay piece-level warnings, as calibrated on Bach on 2026-08-28. The laws now match
the tiers. No code and no tier changed. `TWO_VOICE_HARD_ERROR_KINDS` still keeps `parallel_perfect`
hard at the two-voice generation gates, and D012 now says so.

- `laws.md` D012 states the live tiers: errors, cadence-scoped kinds and warnings. It grounds the
  warning tier for parallels, crossings and unisons in the Bach calibration, and it keeps its
  falsifiable half: the checker still reports those faults. E010 names the same error tier and the
  ruling date. D015 no longer calls a parallel fifth "an error".
- `docs/Tier3_Design/checker_bach_calibration.md` is marked RULED 2026-09-15.
- Docs that stated the old tier are reconciled: `piece_checker.md` (the tier table, the crossing
  and unison sections), `nvoice_checker_rules.md`, `continuo_realization.md`, `bicinium_genre.md`,
  `compose_pipeline.html`, and the Composer's Guide D012 row (`digests.json`, rebuilt).
- #0368 records that its tier question is answered.

Commit pending operator approval.

**Later amendment (2026-09-23, W4 — a kind added under a later ruling, not a reopening).** The tier
list this finding reconciled gained one kind by a SEPARATE operator ruling (2026-09-18):
`beat_octaves`, an octave/unison on two consecutive beats with a voice moving between them, at
WARNING tier (`PIECE_WARNING_KINDS`; `laws.md` D012/D013/E010, `piece_checker.md`). The same session
listed the two kinds `check_piece` emitted and tiered but had left out of `PIECE_FAULT_KINDS`
(`masked_resolution`, `exposed_second_over_sustain`), and made the tier list a partition of the
vocabulary, asserted at import. This finding's ruling — the checker tiers win, and a tier changes
only on an operator ruling — is what the addition followed; `TWO_VOICE_HARD_ERROR_KINDS` is
untouched by it.
