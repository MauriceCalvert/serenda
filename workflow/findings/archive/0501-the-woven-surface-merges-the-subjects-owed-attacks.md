---
id: 501
slug: the-woven-surface-merges-the-subjects-owed-attacks
severity: medium
disposition: superseded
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


## Resolution

**SUPERSEDED: the premise is refuted by the manifest the finding itself names. There is no merge,
and there is no site in the weave at which two attacks could become one.**

### 1. The emission contract, read and stated (the finding's own step 1)

`weave_place.realize_line` mints exactly ONE `Placed` per KEPT line note, at the line's own
cumulative offsets, carrying the line's own duration. Four coordinates act on that and no other:

- `drop_head` / `drop_tail` (a breath) RESTS notes off an END; the kept onsets do not move;
- `displace` (the certified dovetail, sec 4.3) shifts the WHOLE voice by a sub-bar `delta` and
  `breathe_tail` drops the notes that would overhang the bar;
- `ficta` is pitch only;
- `weave_rest_pass.grammar_rest_pass` (Step 4) only SHORTENS one note by 1/8 or 1/16 -- a tail
  breath, gate-screened -- and `surface_sorted` asserts a voice never overlaps itself.

None of those can merge two attacks. Written up as `weaver_algorithm.md` sec 5.1.

### 2. The merge does not exist (the finding's step 2 -- its fork is moot)

`subject_C_1183_86` owes **ELEVEN** notes, not twelve:
`['1/16','1/16','1/16','1/16','1/16','1/16','1/16','1/8','1/16','1/8','1/4']`, degrees
`[1,7,1,2,7,6,7,1,2,1,3]`. Bar 1 voice 0 of sinfonia C/1002 sounds **exactly** that -- the finding's
own quoted realisation, C5 B4 C5 D5 B4 A4 B4 C5 D5 C5 E5 at 1/16 x7, 1/8, 1/16, 1/8, 1/4 -- note for
note and pitch for pitch. The two quavers at 0.4375 and 0.625 are the subject's OWN quavers at
indices 7 and 9; they were read as merged pairs of semiquavers.

The manifest row is unchanged since `fd28ee68` (2026-09-17), three days BEFORE this finding was
filed, so the premise was already false at filing. Verified by reading the row out of the filing
commit itself.

### 3. The "2 of 12 owed onsets" entries (the finding's step 3) -- a REAL defect, now fixed

Measured over sinfonia seeds 1000-1011 in C -- 12 pieces, 120 planned entries -- **106 sounded the
subject's onset grid verbatim and 14 did not**, every one with the DOVETAIL DISPLACEMENT's signature:
a contiguous MISSING HEAD, the surviving onsets `delta` off the grid (a 3/4 dovetail sounds
`3/4, 13/16, 15/16` and breathes the rest). C/1001 bar 23 sounds 5 of 8 owed onsets, not 2 of 12: its
subject owes eight.

This resolution first read those 14 as the coordinate doing its job. **Chaz's architectural trace of
the same piece showed otherwise, and it is corrected here**: every one of the 14 was the LEAD voice
carrying the dovetail, and a displaced voice breathes at the bar
(`weave_entry.entry_notes` -> `breathe_tail`), so the SUBJECT was being truncated -- C/1002's bar-25
entry sounded four of its eleven notes and dropped seven. `weaver_key.entry_breaths` already states
the rule this violates, *"the subject voice is never breathed: it must sing whole"*, and enforces it
on the breath path; only the displacement path bypassed it. `weaver_station._seat_candidates` now
drops every shift whose voice is the entry's lead. **120 of 120 entries verbatim.** The stretto
follower keeps its tail breath: there the overlap IS the device (design sec 4.4).

So the finding saw a real fault from the wrong side: notes were being LOST, not MERGED. Its stated
premise stays refuted -- nothing in the weave merges two attacks -- and the defect it half-saw is
repaired rather than left standing.

### What stands from the finding

`checker.entry_attest` still, correctly, does not attest a woven surface -- but the reason is now
known and is not "the premise does not hold there". It is that a woven entry legitimately carries a
BREATH and a DISPLACEMENT, so the attestation a woven entry owes is *the grid shifted by its
displacement, minus its breathed ends*, which the 2-voice renderer's rule does not express. Guards
for the contract are in `tests/weave_realizer_test.py`
(`check_an_entry_sounds_its_lines_own_onset_grid_verbatim`, with the REJECT half that a line
repeating a pitch sounds TWO attacks, and `check_the_rest_pass_only_shortens_and_never_merges`).
