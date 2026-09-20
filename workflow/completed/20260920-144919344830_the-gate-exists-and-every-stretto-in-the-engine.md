## 2026-09-20 (14:49) — The gate exists, and every stretto in the engine fails it

Step 1 of the #0500 plan, on `s/f0497-prizes` off master `8cd49f47`. No music changed: the gate
REPORTS (a `L2a Entry attest` trace line + a WARNING) and does not gate. Its severity is his call.

## What it asserts

`src/checker/entry_attest.py`, modelled on `canon_invariant.canon_breaches` -- the one place in the
engine that already holds derived material to its model note for note. Two halves:

- `span_shortfalls` reads the PLAN alone: an entry's granted window, `entry_bars * bar_length`, must
  hold what it owes, and a delay-bearing entry owes `delay + subject_span`. Exact, no notes needed.
- `missing_onsets` reads the NOTES: every onset a subject-carrying entry line owes must carry a note
  in that voice, searched WHEREVER the line falls -- not inside the granted window, which is how
  `device_attest_recover` is blind to exactly this.

Deliberate scope, written into the docstring so it never cries wolf: onsets only, never pitch (a
tonal answer mutates degrees, an inversion mirrors them) and never duration (`apply_breaths`
legitimately shortens notes on a wind consort). An owed onset another line happens to fill counts as
sounded, so it can UNDER-report and never over-report. Runs for EVERY genre -- unlike
`checker.device_attest`, whose sole call site is gated on keys only the duetto sets.

12 tests, both directions: every reject fixture it must refuse, and every accept fixture a shape it
must not report (an undelayed entry, a widened window, a complete follower running past its leader's
bar, fragmentation, a subjectless Form, a woven surface).

## The report, on master's behaviour

**Invention C/1000 pinned `prize_C_24_1000`** -- both halves fire and disagree in exactly the
documented direction:

    bar 33 stretto follower v0 2/7 -- granted 1 bar (1), owes 1/2 + 1 = 3/2; the last 5 of 7
                                     start at or past the granted end and are dropped
    bar 33 stretto follower v0 5/7 -- nothing sounds at 529/16, 531/16

The plan half gives the true 2/7; the note half sees only 2 genuinely empty because the episode's
D-major arpeggio fills three of the dropped onsets. That is the under-reporting the docstring
predicts, and it is why both halves are needed.

**Duetto C: 6 of 6 strettos breach, across three seeds** (1000 bar 29 + bar 44 at 7/8; 1001 bar 29 +
bar 47 at 7/10; 1003 bar 26 + bar 44 at 9/11). Inversions and exchanges attest CLEAN in all three --
no false positives on entries that do sound.

**Invention blind at `ordinary` (seeds 1000, 1002, 1003): zero breaches** -- they schedule only an
inversion, which shifts nothing and sounds whole. The control holds.

## What it found that I had to scope OUT

The 3-voice sinfonia reported every statement leader at 9-10 of 12. Read the notes: not dropped,
MERGED -- bar 1 voice 0 sounds the subject's two pairs of semiquavers as quavers, at every entry of
the piece, at the same relative offsets. The weave does not use `entry_renderer` and does not honour
its emission contract, so my rule's premise does not hold there and reporting it would be an
instrument that cries wolf. The gate now skips a woven surface, with the reason in the docstring, and
the observation is **#0501** (including two entries that sound 2 of 12, which is not a merge).

Open: #0466, #0472, #0489, #0490(3), #0492, #0496, #0497, #0498, #0499, #0500, #0501.
Next, on his say-so: step 2, the span arithmetic -- which re-renders every piece.
