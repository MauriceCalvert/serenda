---
id: 501
slug: the-woven-surface-merges-the-subjects-owed-attacks
severity: medium
disposition: open
scope: weave.weave_realizer_wiring (the N-voice continuous body), the sinfonia's entries
rules: []
blocked_by: []
---

# The woven sinfonia sounds the subject's paired semiquavers as quavers, at every entry

## Problem

Surfaced by the entry attestation built for #0500. On the 2-voice `entry_renderer` path the rule
"an entry sounds `pair.subject_durations` verbatim" is that renderer's own emission contract. The
N-voice weave (`weave.weave_realizer_wiring`) does not use that renderer -- it lays ONE continuous
body -- and it does not honour that contract.

Sinfonia C/1002, drawn subject `subject_C_1183_86` (12 notes). Bar 1, voice 0, realised:

```
0        C5  1/16
0.0625   B4  1/16
0.125    C5  1/16
0.1875   D5  1/16
0.25     B4  1/16
0.3125   A4  1/16
0.375    B4  1/16
0.4375   C5  1/8     <- two owed 1/16 attacks sounded as ONE quaver
0.5625   D5  1/16
0.625    C5  1/8     <- again
0.75     E5  1/4
```

Eleven notes where the subject owes twelve, and the owed onsets at `1/2` and `11/16` carry no
attack -- they fall INSIDE a longer note. The same two merges appear at **every entry of the
piece** (bars 1, 2, 3, 4, 8, 13, 18, 25, 28) and at the same relative offsets, so it is systematic,
not a seat accident. Sinfonia C/1004 merges three (`1/2`, `11/16`, `7/8`) at all thirteen of its
entries.

## Why it matters, and what is NOT yet known

A restruck note and a held one are different rhythms and the ear hears the difference: the
subject's identity is its rhythm before it is its pitches. If the weave is silently re-rhythming
every statement of the subject, the sinfonia never states the subject it drew.

**But this is an observation, not yet a defect.** It is unknown whether the merge is deliberate
(a notation/tie decision the weave makes on a repeated pitch) or a loss. The distinction needs the
weave realiser's own emission contract read -- exactly the reading that was NOT done for this
finding, because the #0500 session's gate was verified against `entry_renderer` only. That is why
`checker.entry_attest` deliberately does NOT attest a woven surface: reporting it wholesale from a
rule whose premise does not hold there would be an instrument that cries wolf.

Two entries behave differently again and want their own look: sinfonia C/1001 bar 23 and C/1004
bar 24 each sound **2 of 12** owed onsets, which is not a merge.

## What this finding needs

1. Read `weave.weave_realizer_wiring` and state its emission contract: what rhythm does a woven
   entry owe, and where is a merge introduced?
2. Decide whether a merge on a repeated pitch is deliberate. If it is, the attestation needs a
   woven rule expressed in that contract's terms; if it is not, it is a rhythm defect at every
   sinfonia entry.
3. The two 2-of-12 entries.

Relation: #0411 already records that the weave transports the triple diatonically and the planned
journey never sounds. This is the same seam read from the rhythm side.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1002 --out output\f0501
```

Then compare bar 1 voice 0 of the `.note` against `subject_C_1183_86`'s `subject_durations` in
`data/counterpoint/subjects/4-4_1bar_bar_3v/subject_prizes.yaml`.
