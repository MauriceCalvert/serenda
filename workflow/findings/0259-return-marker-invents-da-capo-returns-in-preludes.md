---
id: 0259
slug: return-marker-invents-da-capo-returns-in-preludes
severity: medium
disposition: implemented
scope: src/analysis/form/form_windows.py, src/analysis/workflows/form.js
rules: [E007, L002]
blocked_by: []
---

# The form digest's `~bX` return marker is an uncalibrated interval-shape match, and `form.js` reads `~b1(OPENING)` to the agent as "the head returns = a ritornello/da-capo" — it fires on 21 of 77 preludes

## Problem

Sibling of [#0257](0257-cadence-arrest-flag-is-metre-blind-and-fires-on-56-percent.md), same
file, different root cause, so filed separately. The digest's thematic-return marker has no
measured fire rate and no test, and the form workflow converts it directly into a claim about
FORM — the single most consequential judgement the interpretation leg makes.

## Repro

```bash
tools\analyse.cmd --work-genre prelude-and-fugue --ordinals 1 --name returns
```

`form/1562.txt` — the BWV 846 prelude, 35 bars of unbroken semiquaver arpeggiation with no
thematic return of any kind:

```
b13 -16      16th    16.0   48:8   0.0   52-74      F       ~b5
b17 -20      16th    16.0   48:8   0.0   43-65      G       ~b9
b25 -28      16th    16.0   48:8   0.0   43-66      G       ~b1(OPENING)
```

`~b1(OPENING)` fires at bar 25 because the first twelve semiquavers of an arpeggio bar have a
similar interval shape to bar 1's — not because anything returns.

`src/analysis/workflows/form.js:28` then tells the agent what that means:

> a `~bX` marker when that window RECURS earlier material (`~b1(OPENING)` = the head returns =
> a ritornello/da-capo)

and `form.js:80` asks the question it primed: *"does the head come back? a ritornello refrain?
a da capo?"*

## Root cause

`src/analysis/form/form_windows.py:36-42` builds a window signature from **at most the first 12
distinct onsets** of a 4-bar window and compares intervals **position-wise**; `:87` matches on
`_SIM_HITS = 0.7` (`:17`) behind a `len(sig) >= 5` gate.

Three properties follow, none of them stated anywhere:

- the comparison sees only the window's opening, so a window that begins alike and continues
  differently matches;
- position-wise interval comparison is scale-free and rhythm-free, so any two arpeggio bars over
  related harmony match;
- `0.7` is a magic number with no derivation (L002) and no fixture.

## Blast radius

Over the 77-movement prelude slice: `~bX` fires on **130 of 1,053 windows (12.3%)**, and
`~b1(OPENING)` on **34 windows across 21 of 77 movements**.

Twenty-one of seventy-seven preludes and fantasias carrying a da-capo or ritornello return is
not credible as a musical claim, and the marker is the only evidence the agent is given for it.
Unlike #0257, the failure is not a fire rate that is too high overall — 12.3% is plausible — it
is that the fires land where the music does not return, and the preamble converts them into a
form verdict.

## Fix sketch

Same fork as #0257: calibrate or delete.

- **Calibrate**: compare the whole window rather than its first 12 onsets, require rhythmic as
  well as intervallic agreement, and derive `_SIM_HITS` from a measurement instead of asserting
  it. Ship the fire rate.
- **Delete**: drop `~bX` from the digest and the two sentences from `form.js`, and let the
  corpus's own `tTheme` layer (58,294 rows, 199 on BWV 847 alone, currently unread —
  [#0258](0258-tier2-layers-are-gated-then-never-read.md)) answer the return question. The
  digest's `RECURRENCE` cousin in `piece_digest` is the better-founded machinery and is already
  validated against a hand analysis (`analysis_harness.md` §14).

The second is coherent with #0258's direction and is probably the honest answer: this marker
exists because nothing was reading `tTheme`.

## Reject fixtures (E007)

**Direction 1 — must reject a fire on a non-return.** A synthetic movement of continuous
arpeggiation over a changing bass, with NO repeated material: assert no `~bX` fires. HEAD fires.
The corpus fixture is `BWV 846 ordinal 1`, whose `~b1(OPENING)` at b25 must go silent.

**Direction 2 — must reject a miss on a real return.** A synthetic da-capo: bars 1–8 material,
9–16 contrasting, 17–24 an exact repeat of 1–8. Assert `~b1(OPENING)` fires at b17 and nowhere
else. A checker that simply deletes the marker fails this, so deletion must be accompanied by
the alternative reading (`tTheme`) rather than by silence.

**Direction 3 — the calibration guard.** Over `--work-genre prelude-and-fugue --ordinals 1` the
count of movements carrying `~b1(OPENING)` must be ≤ 5; HEAD measures 21.

## Not part of this finding

`homo` in the same digest line is a MEASUREMENT — the share of the longest actuator's onsets
coinciding with another's (`form_windows.py:101-102`) — defined, reproducible, no threshold.

## Resolution

**Deleted** @b9658f70, with the alternative reading wired in the same commit -- which is this
finding's own Direction-2 condition: *"deletion must be accompanied by the alternative reading
(`tTheme`) rather than by silence."*

`win_sig`, `similar`, `_SIM_HITS` and `_return_marker` are gone from `form_windows`; the
`return` column is gone from the digest table and the `RETURNS:` footer with it; `form.js` no
longer describes a `~bX` marker, and its FormProfile phase now reads the Tier-2 THEMES block
(head span, per-role counts, entry offsets) and is told to say `no return stated` where the
corpus states none rather than inferring one from the window table.

`tTheme` holds 58,676 rows on the rebuilt corpus and is read by `analysis.form.tier2_report`,
reduced the same way `tHarmony` is -- 199 theme rows for one prelude is a dump, so what is
printed is the head span, the role counts and the entry offsets, which is what "does the head
come back, and where?" actually needs.

The reject fixture is grep-level and shared with #0257
(`check_the_deleted_markers_stay_deleted`): the digest must carry no `~b`, and must still name
where the question is answered.
