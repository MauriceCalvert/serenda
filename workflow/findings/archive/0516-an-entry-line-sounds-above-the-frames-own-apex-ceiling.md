---
id: 516
slug: an-entry-line-sounds-above-the-frames-own-apex-ceiling
severity: low
disposition: wontfix
scope: planner.register_frame_draw (the drawn apex vs the hand's planning band), planner.register_script_costs (the entry span's candidates), subject_source_register_admits
rules: [L003]
blocked_by: []
---

# Six of twelve inventions plan an entry whose line sounds above the apex the frame drew for that hand

## Problem

With the entry span's window stated as its line's real extent (#0514),
`plan_invariants_register._apex` -- apex supremacy: a corridor-shaped voice sounds below
`frame.apex.midi_by_voice` everywhere -- stops proving clean. It was never proving anything before:
the old window was `seat +/- 3` semitones and no line occupied it.

## Measured

Twelve pieces, `invention` x C, G, Am, Dm x seeds 1000-1002: **6 apex_supremacy rows across 4
pieces**, every one of them the upper voice, every breach 1 semitone.

| piece | row |
|---|---|
| C/1000 | `v0 bar 16: seat 79 sounds [78,86], hi > apex 85` |
| C/1002 | `v0 bars 3, 9, 34: seat 72 sounds [79,86], hi > apex 85` |
| G/1002 | `v0 bar 27: seat 72 sounds [79,86], hi > apex 85` |
| Dm/1000 | `v0 bar 7: seat 74 sounds [81,86], hi > apex 85` |

The DP already prices the breach (#0514: the semitones a window sounds above the ceiling, co-equal
per D016) and that removes the breaches it can -- `Dm/1001` went from 2 to 0. What remains is where
the only cheaper seat is a whole octave down, which costs ten semitones of home distance to save one
of ceiling.

## The arithmetic, settled 2026-09-21 -- and BOTH of this finding's suspicions were wrong

The suspicion was that the frame draws an apex the hand's own tessitura rule already puts out of
bounds, and that nothing checks it. Read rather than assumed:

**`_feasibility_violations` DOES check the drawn apex** -- `if frame.apex.midi_by_voice[voice] >
compass[voice][1]` -- against the COMPASS ceiling (89), which is the right bound: a tessitura
ceiling says where a line LIVES and an apex is where it goes once. 85 is inside it. Nothing is
missing.

**And the three numbers are three JOBS, not three values of one thing.** On the right hand:

| | value | what it is |
|---|---|---|
| `arc_planner.voice_register_apex` | **78** | authored, 80% up the planning band. Per CONSORT and seed-free, so it is what a blind POOL FILTER can use: `register_admits` rejects a row whose best seat pokes above it *in every voice* -- one no piece could place at all. |
| `Instrument.planning_high()` (`tessitura_high`) | **84** | the ceiling a line may not LIVE above (#0018/OD-4). It bounds bands, not peaks. |
| `RegisterFrame.apex.midi_by_voice` | **85** | MINED from the genre's slice, drawn per piece and per seed: the ceiling the register plan's windows sit below (apex supremacy), priced where the seat is chosen (#0514). |

A per-consort filter and a per-piece ceiling are not interchangeable and **must not be unified** --
the filter runs before any frame exists, and it is deliberately the weaker of the two ("in every
voice"). The only real defect was the naming: `voice_register_apex`'s docstring called itself "the
SINGLE definition of the apex", which stopped being true when the frame acquired its own. Corrected
in place, with all three named where a reader will meet them.

## So what of the six rows

They stand, and they are a 1-semitone breach of a MINED statistic -- the highest the upper voice
goes in Bach's own inventions for that slice -- by a line the DP already prices against it and
cannot seat lower without dropping a whole octave (#0514's ceiling term is a price, not a bound,
deliberately). That is a marginal edge on a drawn number, not a musical fault, and it becomes
gating only at S7.

**This does NOT block S4** -- the earlier "must be settled before S4 seats entries from this plan"
is withdrawn. An entry seated one semitone above a mined apex, well inside its compass, puts no
audible breach in the notes; three blind reads of S4's own output named the register SPACING and
never this (#0519).

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1002 --out output\f0514 --no-pdf --mechanical
```

`R4 Ladder entry:` in the `.trace` names each row; `R1 Register frame` gives the drawn apex.

## Severity and disposition

Low, and the arithmetic is now settled: the naming defect is fixed, the missing check was not
missing, and the six rows are a marginal edge on a mined number that becomes gating only at S7.

## Resolution -- WONTFIX (2026-09-21, branch `s/f0516-apex`)

Both of this finding's suspicions are measured WRONG, which closes it: a finding whose premise a
measurement refutes is terminal, not re-framed in place (way_of_working.md § *When you find an
issue*). Every claim above was re-read against the tree before closing, and each one holds:

- `register_frame_draw._feasibility_violations` DOES check the drawn apex --
  `if frame.apex.midi_by_voice[voice] > compass[voice][1]` -- against the right bound. The
  harpsichord's right hand is `range: [53, 89]`, `tessitura_high: 84`, so the three numbers are
  `53 + round(0.8 * 31) = 78`, `84` and the drawn `85`, and 85 sits inside the compass ceiling 89.
  Nothing was missing.
- The naming correction this finding claims as done IS in the tree:
  `arc_planner.voice_register_apex`'s docstring no longer says "the SINGLE definition of the
  apex"; it names all three and states that a per-consort filter and a per-piece ceiling **must
  not be unified**.
- The six rows reproduce. `invention C/1002 --mechanical` traces
  `R1 Register frame [legacy]: ... apex v0=85` and three `apex_supremacy v0 bar {3,9,34}: seat 72
  sounds [79,86], hi > apex 85`, at 0 checker errors. They are a 1-semitone breach of a MINED
  statistic by a line the DP already prices against it (#0514) and cannot seat lower without
  dropping a whole octave -- a marginal edge on a drawn number, not a musical fault, and not a
  defect to fix.

**What survives the close, and where it now lives.** The one live item was never this finding's
own: S7 must rule whether a mined apex is a hard CEILING or a TARGET when the remaining ledger
rows are promoted to throwing. That is S7's decision, so it is recorded in S7's own contract --
`register_authority_specs.md` §8 -- rather than held open here. No code changed.
