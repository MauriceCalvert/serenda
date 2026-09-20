---
id: 500
slug: the-stretto-follower-is-cut-at-the-barline-after-two-notes
severity: high
disposition: open
scope: EVERY delayed entry (stretto, mirror_stretto) in every genre; W2's exhibition ledger
rules: [L030]
blocked_by: []
---

# The exhibition ledger claims a stretto the notes do not sound: the follower is cut at the barline

## Problem

Invention C/1000 at `intricacy: grail`, drawn subject `prize_C_24_1000` -- a row certified strettable
against itself AND against its own mirror. The plan fires the device and records it:

```
L1 Exhibition: [inversion@None bar 13, stretto@1/2 bar 33]
L2d Entry bar 33: treatment=stretto cause=peroration combination=1 delay=1/2 octaves={1: 3, 0: 4}
```

The LEADER sounds in full: voice 1, bar 33, `C3 D3 | E3 C3 G3 G3 | G3` -- the subject, one bar.
The FOLLOWER enters at the planned half-bar delay and then stops:

| | planned | sounded |
|---|---|---|
| bar 33 beat 3 | C (crotchet) | C4 crotchet |
| bar 33 beat 4 | D (crotchet) | D4 crotchet |
| bar 34 beat 1 | E, C, G, G (semiquavers) then G | D4, F#4, A4, F#4, D4 ... a D major arpeggio |

**The follower sounds the subject's first two notes and is cut at the barline.** Its entry spans
exactly the remainder of the leader's bar -- the delay, 1/2 -- instead of running its full
subject length into the next bar, which is what a stretto at a half-bar delay IS.

So no two statements of the subject ever overlap for more than two notes, in a piece whose whole
point was that its row could. Blind Bob, reading the notes with no context (2026-09-20):

> The nearest approach is bar 33 beat 3, where the upper voice enters C4-D4 against the bass's
> subject already in progress. **It survives two notes.** ... No statement of the subject overlaps
> another.

## Why it matters

This is L030's certify-on-deploy read from the other end: the row certifies a capability, the plan
schedules it, the ledger reports it FIRED, and the surface does not carry it. Every reader
downstream -- the trace, W2's exhibition attestation, and anyone measuring whether a genre exhibits
its devices -- is told a stretto happened. It did not.

It also explains a result that has now survived three independent blind reads: the invention has
never once been heard to stretto (#0496; Bob on `subject_C_7_411`, "nowhere in 37 bars do two
statements of the subject sound at the same time"; Bob here). #0497 assumed the cause was the
MATERIAL -- that the drawn rows could not stretto. That half is real and is fixed. This is the
other half, and it is in the deployment: **even a row certified for stretto does not get to sound
one.**

## What this is NOT

Not the subject's static tail (#0497's screen) and not #0498's joint stall -- those govern whether
a fired device is AUDIBLE. This governs whether it is sounded at all, and it would truncate a
perfect subject just the same.

## Repro

The piece was composed with the invention at `intricacy: grail`, which is REVERTED; the row is
pinnable on master and the pin reproduces it exactly (it bypasses the pool, not the realiser):

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --subject prize_C_24_1000 --out output\f0500
```

37 bars, 0 errors. Read bars 33-34 of the `.note` against the `L2d Entry bar 33` line of the
`.trace`. The inversion at bar 13 is by contrast sounded in FULL -- voice 1, `G3 F#3 | E3 G3 C3 C3
| C3`, the subject's exact diatonic mirror with its rhythm, in the arrival key -- so the entry
machinery can place a whole derived statement; it is the stretto's second voice that is clipped.


## It is not the invention, and it is not this subject: EVERY delayed entry is cut, in every genre

Checked against the DUETTO -- a different genre, a different frame (the invertible one), a
different subject (`prize_C_21_20`, 8 notes, one bar), a different delay (1/4), and a
`0 errors / 2 warnings` piece composed on master's own draw at seed 1000. Its ledger claims more
than the invention's:

```
L1 Exhibition: [exchange@8 bars 8-9, exchange@10 bars 11-12, inversion@None bar 17,
                exchange@12 bars 22-23, mirror_stretto@1/4 bar 29, stretto@1/4 bar 44]
```

**Both of its strettos are cut at the same place.**

*`stretto@1/4 bar 44`.* The leader sounds the subject entire in bar 44: `C4 C5 B4 C5 D5 E5 E5 C5`.
The delayed copy enters on time at beat 2 and sounds `C3 C4 B3 C4 D4 E4 E4` -- **seven of eight
notes** -- and the final crotchet, which would cross into bar 45, is gone: at bar 45 beat 1 that
voice plays D3.

*`mirror_stretto@1/4 bar 29`.* Same. The mirror enters at beat 2, sounds its seven notes
(`D4 D3 E3 D3 C3 A#2 A#2`, the exact diatonic inversion), and loses the eighth at the barline.

### The rule, and it is arithmetic

A delayed copy sounds exactly **`bar_length - delay`** of the subject and stops at the barline:

| piece | subject | delay | of the bar left after the delay | notes sounded |
|---|---|---|---|---|
| duetto C/1000 bar 44 | 8 notes, 1 bar | 1/4 | 3/4 | 7 of 8 |
| duetto C/1000 bar 29 (mirror) | 8 notes, 1 bar | 1/4 | 3/4 | 7 of 8 |
| invention C/1000 bar 33 | 7 notes, 1 bar | 1/2 | 1/2 | **2 of 7** |

In every case the sounded prefix fills the remainder of the leader's bar to the tick and no further.
So this is not a subject property, not a genre property and not a seed: **no stretto in this system
has ever completed its follower.** The fault's audibility scales with the delay, which is why it
survived -- at 1/4 the copy is 7/8 complete and reads as a stretto with a clipped tail; at 1/2 it is
two notes and blind Bob hears antiphony, not counterpoint.

The duetto's whole genre premise is the self-stretto peroration (`bicinium_genre.md` S2.2). It has
never sounded one either.

### Consequence for the campaign

#0496 ("the invention can only stamp its subject block, never develop it") has been read as a
MATERIAL problem for two sessions -- #0497 measured which rows can stretto, swept, screened and
promoted for them. **A row that cannot stretto and a row whose stretto is cut at the barline sound
the same**, so none of that work could have been falsified by listening. The material half is real
and separate; this is why the devices are still not heard.

## Root cause, traced in code and adversarially verified (2026-09-20)

**One line, and it is asserted rather than accidental.**

`_emit_stretto` (`src/entry/entry_renderer_treatments.py:159-167`) emits the leader with
`start=start, end=end` and the follower with `start=start + spec.delay, end=end` -- **the leader's
unchanged end.** `_emit_line` (`:62-71`) then does `if onset >= end: onset += dur; continue
# R016: dropped entirely`, so every follower note at or past the end is dropped whole (a note
straddling the end is shortened instead, `:70`).

`end` has no delay term at either call site (`src/entry/entry_renderer.py:58-59`, `:88-89`:
`end = start + spec.entry_bars * bar_length`), and neither does `entry_bars`
(`src/planner/entry_planner_spans.py:151`: `ceil(sum(subject_durations) / bar_length)`;
`src/common/domain_plan.py:80` states it in the data model, with `delay` as a separate,
unrelated field). `entry_bars` is computed ONCE (`entry_planner_sequence.py:136`) and threaded
unchanged to exposition, development and peroration -- so inversion and stretto get the same span
by construction, and the inversion survives only because `_emit_inversion` (`:104`, `:122-127`)
shifts nothing.

`entry_renderer.py:108-114` then ASSERTS R016 over the rendered notes (`assert start <= n.onset <
end`, `assert n.onset + n.duration <= end`). **A complete follower would be a hard failure under
the current span arithmetic.** The clip is enforced.

**The exact rule** (corrected from the first reading): the follower loses `delay - slack`, where
`slack = entry_bars * bar_length - subject_span`. Because `entry_bars` is the CEILING of the
subject's own span, slack is zero whenever a subject exactly fills its bars -- which every
committed subject does. So loss == delay exactly, for every frame in the library, at every
certified offset.

### Three consequences the trace did not show

1. **The library certifies what the renderer structurally cannot produce.**
   `subject_dcp_stretto_offsets.py:36-40` certifies "the FULL subject ... not just the head" against
   its delayed copy, at offsets up to `sum(subject_durations)/2` (`:53`). For a subject that fills
   its bars, **every certified offset clips.** The sweep and the renderer have disagreed by
   construction since the sweep was written.

2. **The seat chooser is REWARDED for clipping harder.** `entry_planner_build.py:225-262` builds each
   candidate seat, calls `render_entry` on it and ranks by `check_piece` over the result. The
   clipping happens upstream of the fault tally, so a larger delay presents FEWER notes to fault.
   Nothing prices the loss. (This is #0466's root read from the other side -- the same workstream.)

3. **The 3-voice path already does it right, and says so.** `src/checker/piece_checker.py:106-110`:
   `check_span_boundary: when False the R016 span-boundary check is skipped ... the woven surface is
   laid as ONE continuous body, not rendered span-by-span, so its notes legitimately cross the
   plan's nominal span ends (a stretto follower runs past its lead's entry bar)`. The woven
   (N-voice) realiser renders a complete follower. Only the 2-voice span-by-span path clips.

### Why nothing caught it: there IS no gate on this path

`src/checker/device_attest.py` is the ONLY code comparing a planned device to the realised notes on
the imitative path. It has one call site, `src/publisher/publish.py:166`, guarded by
`if brief.deploy_exchange or brief.deploy_mirror_stretto` -- keys set only in
`data/genres/duetto.yaml:72-73`, and read from a closed `duetto:` block
(`brief_resolver.py:139-141`) that no overlay can switch on for another genre. **An invention's
stretto is attested by nothing at all.**

And where it does run, it cannot catch this: `device_attest_recover.recover_delayed_imitation`
(`:49-87`) tests only that the lead sounds, that some other voice sounds, and that
`foll[0].onset - lead[0].onset` is within 1/8 of the planned delay (`:72-77`). It never reads the
follower's pitches. **A two-note stump attests as a held stretto.** (For a `mirror_stretto` it adds
one bit of contour, `_first_move` at `:40-44` -- still not a subject comparison.)

The shape of the gate that is missing already exists in the repo, on another path:
`src/canon/canon_invariant.canon_breaches` (`:45-88`) enforces a BIJECTION between dux and comes --
"every dux note must have exactly one comes note a `distance` later, so a comes that deviates by a
single note fails in both directions at once" -- and it is called unguarded from
`composition_model/canon_model.py:187`. The imitative entry path has no equivalent.
