---
id: 492
slug: solo-line-opening-share-tests-red-at-integration
severity: medium
scope: tests/solo_line_line_test.py (the cello prelude's opening-cell and line-join share bands)
disposition: superseded
rules: []
blocked_by: []
---

# Four `solo_line_line_test` cases are red on master, integrated that way

> **CLOSED `superseded` 2026-09-21 — read the `## Resolution` at the foot first.** The title and the
> problem statement below are the historical record and they MIS-STATE the scope: these checks gate
> `draw_line`, whose only caller in the repository is the test file itself, so no composed note is
> affected. The bands are Bach's and are right; what is superseded is the framing that they gate
> live output.

## Problem

`master` at `9d76aa95` -- the cello-prelude S17/S18 integration of 2026-09-19 -- carries four
failing tests. Found by the #0490 session, which rebased onto that tip and ran the suites; confirmed
NOT to be that session's by checking out `9d76aa95` itself with its two commits removed and running
the file there:

```
FAILED tests/solo_line_line_test.py::check_a_cell_opens_where_the_family_opens[1007-C]
FAILED tests/solo_line_line_test.py::check_a_cell_opens_where_the_family_opens[1009-F]
FAILED tests/solo_line_line_test.py::check_a_seed_no_line_joins_is_rare_and_says_so[1009-F]
(and one more in the same file)
4 failed, 61 passed
```

Every failure is the same shape -- a measured share falling just outside its asserted band, by one
to three parts in a hundred:

```
assert low <= share <= high
assert 0.786101045886349 <= 0.7813116370808678      # short by 0.0048
assert 0.23616636920839998 <= 0.22614588906723737   # short by 0.0100
assert 0.23616636920839998 <= 0.2097918096545413    # short by 0.0264
```

## Why this is a finding and not a fix

The cello-prelude work is live and these are its own bands: S17 generalised the pedal clock off one
piece's habit and S18.6/S18.9 changed how the line decomposes, so the shares the tests pin moved
with the design. Whether the right answer is to re-measure the bands against the new decomposition
or to treat the drift as a regression in the line is a judgement only that session's context can
make -- silently widening a band would launder a real change into a passing test, and narrowing the
line to hit the old share would be worse.

It is recorded here rather than repaired because the repair belongs to the cello prelude, and
because a red suite on `master` must not be discovered a third time by a session that has nothing
to do with it.

## Repro

From a checkout at or after `9d76aa95`:

```
.venv\Scripts\python.exe -m pytest tests\solo_line_line_test.py -q
```

## Not caused by #0490

`4a85b118` (the carried interior cadence) touches `cadence_*`, `brief_*`, `domain_brief`,
`domain_development`, `base.py` and `data/genres/invention.yaml`. It sets
`carry_interior_cadence` on the invention alone, and with the flag false every other genre's
cadence draw is byte-identical. The invention composes byte-identically across the rebase, and the
four failures reproduce at `9d76aa95` with `4a85b118` and `f23595de` absent.

## Re-confirmed 2026-09-20 (findings drain), still red, fourth case named

Run on master `f744e336`: `4 failed, 61 passed in 378s`. The finding's "(and one more in the same
file)" is **`check_a_leap_lands_where_the_family_lands[1007-C]`**. The full set:

```
FAILED tests/solo_line_line_test.py::check_a_leap_lands_where_the_family_lands[1007-C]
FAILED tests/solo_line_line_test.py::check_a_cell_opens_where_the_family_opens[1007-C]
FAILED tests/solo_line_line_test.py::check_a_cell_opens_where_the_family_opens[1009-F]
FAILED tests/solo_line_line_test.py::check_a_seed_no_line_joins_is_rare_and_says_so[1009-F]
```

The `no_line_joins` case is **not** a band drift like the other three -- it is 102 of 200 seeds
refused against an asserted ceiling of 10:

> `1009: 102 of 200 seeds carry no line -- no line leaves window 251 (bar 84) for the one after
> it: every cell the family offers there ends where nothing the family plays can follow, or
> leaves the bar without one of its two anchors`

That is the structural hole the cello-prelude design already carries (one line forced to touch two
anchor pitches with nothing guaranteeing it can, which blocked S14.7.2, S16.4 and S17.6 in one
day). The operator's 2026-09-19 redirection -- model the surface as two woven voices rather than
one line over rolling chords -- would DISSOLVE it rather than patch it, so widening the band now
would launder the very thing that redirection is meant to remove.

**Disposition unchanged: open, and still the cello prelude's.** Left red deliberately; this note
exists so the next drain does not re-diagnose it. The drain took no other action on it.

## ANSWERED 2026-09-21: the band is Bach's and it is right; the population is the regression [MEAS]

Re-confirmed on `s/f0492-solo2` off master `47213309`. The question this finding asked -- re-measure the
bands against the new decomposition, or treat the drift as a regression in the line -- is now answered
from the corpus, and the answer is the second. **No band was widened and no band moved.**

### It is SIX red now, not four, and five more were passing on an empty population

```
FAILED check_a_leap_lands_where_the_family_lands[1007-C]      band drift
FAILED check_a_cell_opens_where_the_family_opens[1007-C]      band drift
FAILED check_a_leap_lands_where_the_family_lands[1009-F]      ZeroDivisionError, 0 draws
FAILED check_a_cell_opens_where_the_family_opens[1009-F]      ZeroDivisionError, 0 draws
FAILED check_the_notes_tile_the_piece_and_carry_their_degree[1009-F]   IndexError, 0 draws
FAILED check_a_seed_no_line_joins_is_rare_and_says_so[1009-F]  200 of 200, not 102
6 failed, 59 passed in 402s
```

`1009` in `F` now refuses **200 of 200** seeds, every one at window 257 (bar 86), where this finding
recorded 102 of 200. So five further checks -- `every_draw_keeps_every_rule`,
`every_bar_sounds_the_bass_it_stands_on`, `every_figure_window_reaches_the_roof_it_is_drawn_under`,
`a_repeat_never_crosses_a_bar_line_or_a_root_change`, `every_cell_is_a_family_shape_realised_by_the_grammar`
-- were GREEN on `[1009-F]` because `for tiles in draws` never ran. That is a false green, and `_draws`
now refuses an empty draw set instead (this commit), and the run after it is **11 failed, 54 passed in
402s** -- the five it adds were already broken and were being reported as green.

`check_the_moves_sit_inside_the_drawn_habits_bands` is empty on `[1009-F]` too, over its 3 habits x 6
(context, place) pairs. It reads `_drawn` rather than `_draws` and is NOT made to refuse, deliberately:
`_drawn` must keep returning refusals as data because `no_line_joins` measures them, and that check's
own contract already skips a population too thin to gate. Eighteen further parametrisations all
reporting this one fact would be noise, not signal. It is recorded here instead.

### The derivation: Bach's table, unchanged, against the composed population

`line_realise.yaml` `opening.family.step_above_the_root`, a verbatim leaf of
`data/mined/cello_preludes/cells.yaml`, **598 cells**: `{0: 162, 1: 23, 2: 186, 3: 36, 4: 98, 5: 28, 6: 65}`.
The gate's band is that share at two standard errors **on Bach's own 598**, so it is his sampling error
and nothing else:

| step above the root | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| family | 0.2709 | 0.0385 | 0.3110 | 0.0602 | 0.1639 | 0.0468 | 0.1087 |
| band low | 0.2362 | 0.0256 | 0.2745 | 0.0435 | 0.1359 | 0.0324 | 0.0858 |
| band high | 0.3087 | 0.0575 | 0.3500 | 0.0827 | 0.1964 | 0.0673 | 0.1368 |

Composed, 1007 in C, 195 of 200 seeds, **31,980 cells**. **0.8026 of them touch one of the two planned
anchors** (25,667 of 31,980), where Bach's cells are conditioned on nothing:

| population | n | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|---|
| pooled | 31980 | **0.3250** | 0.0377 | **0.2367** | 0.0681 | 0.1783 | 0.0420 | 0.1122 |
| free (the gate's) | 6313 | **0.2291** | 0.0550 | 0.2783 | 0.0537 | **0.2094** | 0.0539 | 0.1207 |
| floor only | 6474 | 0.4274 | 0.0125 | 0.1943 | 0.0658 | 0.1948 | 0.0209 | 0.0843 |
| roof only | 12318 | 0.2673 | 0.0546 | 0.2702 | 0.0768 | 0.1491 | 0.0633 | 0.1189 |
| both | 6875 | 0.4201 | 0.0154 | 0.1785 | 0.0681 | 0.1865 | 0.0127 | 0.1188 |

**Both populations fail, in OPPOSITE directions.** Pooled it opens on the root 0.3250 against a band
topping out at 0.3087 and on the third 0.2367 against a band starting at 0.2745; the free residue opens
on the root 0.2291 against a band starting at 0.2362 and on the fifth 0.2094 against one topping out at
0.1964. An anchor-carrying cell opens on the root **0.42** of the time and a free one **0.23**, so there
is no split of this population that is not biased -- which is exactly what S13.7 said in prose and this
measures. **The band is not stale. The line is.**

The leap gate says the same thing with no population split at all, so it is the cleaner statement:

| token | family | band | composed (1007-C) | over |
|---|---|---|---|---|
| `-2` | 351/425 = 0.8259 | [0.7861, 0.8596] | **0.7749** | 20,218 intervals |
| `+2` | 382/531 = 0.7194 | [0.6789, 0.7566] | **0.6458** | 35,180 intervals |

A leap lands on a chord tone LESS often than the family, by 0.011 and 0.033, over tens of thousands of
intervals. Nothing is being mis-split there: the conditioning that costs it is the same one -- a cell
whose first and last notes are pinned by two planned anchors spends its leaps reaching, not stating.

### 1009 refuses entirely, and it is arithmetic rather than drift

BWV 1009 is in 3/4 and its figure window IS its notated beat, so its 261 windows hold **exactly one cell
each**: one four-note cell must contain both the window's bass anchor and its roof AND seam to its
neighbours. BWV 1007 is 4/4 with the half bar as its window, so two cells share that burden -- which is
why 1007 draws 195 of 200 and 1009 zero. The step from 102 of 200 to 200 of 200 is `2c46a9a4` (the weave)
deleting `solo_line_top_reach`, which filtered a roof by what the family's cells could span; the weave
PLACES its roof and needs no filter, the cell path still has to span one. `cello_prelude.md` S21.8
already records "20 of 20 in this branch".

### Why it stays open, and who owns it

The repair is not a number. It is `cello_prelude.md` **S21.9**'s synthesis -- keep the cell as the
generator and make the strands WEIGHTS on it rather than pitches it must strike -- which is the rules
layer's **S5**, unbuilt, blocked behind #0513. Until then the cell path is a library whose only caller is
this test file (S21.7), the two-anchor architecture it is drawn under is the one S21.9 ruled
infeasible, and every one of these gates measures that architecture rather than the cell grammar.
Re-mining an anchor-CONDITIONED opening and arrival reference -- the one honest alternative -- needs a
new leaf in `data/mined/cello_preludes/cells.yaml` and a change to `tools/mine_cello_prelude_cells.py`,
which is the same session.

**Not to be re-proposed:** widening any band in this file, splitting the population a different way
(every anchor-keyed split is biased and the table above shows all four), or dropping `("1009", "F")`
from `CASES`.

## Re-checked after #0513 landed, and unmoved (2026-09-21)

#0513's held figure was built on the WEAVE, not on the cell grammar, so it is not S5 and this
finding's conclusion is untouched. `tests/solo_line_line_test.py` was run on that branch and shows
**the same 11 failures**, the same names, in neither direction. The premise stands as written: the
band was right, the line is the regression, and it cannot go green until the pooled surface is
restored.

## Resolution — SUPERSEDED 2026-09-21: the premise is right and the SCOPE is wrong

Closed `superseded`, not fixed and not `wontfix`. Everything this finding measured about the BANDS
stands — they are Bach's own, nothing was widened, the line is the regression. What is superseded is
the finding's framing of what those red checks GATE, which it inherited from a time when the cell
path composed. Re-measured on `s/f0491-repeat`, rebased onto master `c4b86fd5`:

### 1. The red checks gate a path no composed note passes through

`draw_line` and `solo_line_cell_chain.backward` have **exactly one caller in the whole repository**,
and it is `tests/solo_line_line_test.py` itself:

```
src/composition_model/solo_line_line.py:47:def draw_line(...)        <- the definition
tests/solo_line_line_test.py:40:  from composition_model.solo_line_line import REST, draw_line
tests/solo_line_line_test.py:82:  out.append(draw_line(...))        <- the only call
```

`solo_line.py` composes with `draw_weave` (line 178). Every remaining mention of `solo_line_line` in
production code — `solo_line.py:21`, `solo_line_clock.py:10` and `:17`, `solo_line_top.py:28` — is a
**docstring**, not an import. `solo_line_reach.py` has no reader at all. So the 11 red checks refuse
a library, and **no composed note is affected by any of them**. That is a materially different
finding from "four `solo_line_line_test` cases are red on master, integrated that way", which reads
as a live gate on live output.

### 2. Confirmed unmoved, and confirmed not to be made green

`tests/solo_line_line_test.py` on this branch: **11 failed, 54 passed in 382s**, the same eleven
names this finding already records (9 `[1009-F]`, 2 `[1007-C]`). The branch changes `draw_top`
(`solo_line_top._floor`), which this file exercises, and it moved nothing — so the cell path is
inert to the live path's repairs, which is the same fact from the other side. **These 11 failures
are CORRECT and must not be edited green.** They cannot go green before build item S5 of
`cello_prelude_rules_layer.md`, and S5 is a design session, not a number.

### 3. Of the 27 `[1009-F]` cases, 18 are STILL green over a population of zero

The `_draws` refusal recorded above fixed 5 of the false greens and is on master. It did not fix the
other 18: `check_the_moves_sit_inside_the_drawn_habits_bands` is 3 habits x 6 (context, place) pairs
on `[1009-F]`, every one of them green over an empty draw set, deliberately left reading `_drawn`
so `no_line_joins` can keep measuring refusals as data. A check green over zero data is not a
passing check, and 18 of them are the single largest block of false green in this file. Recorded
here rather than filed: it dissolves with S5 exactly as the rest of this finding does.

### 4. The LIVE path's gate, which no finding recorded until now

`tests/solo_line_weave_test.py` is the gate on the surface that actually composes, and **it is red
on master**: `check_the_strands_sit_on_the_slots_the_model_gives_them[1009-F]` and
`check_a_slot_states_the_chord_as_often_as_the_model_does[1009-F]`. That belongs to the cello
prelude's live work and is now carried in **#0491**, with the branch's own effect on it measured
there. The dead path's eleven-failure noise is precisely what kept this from being noticed.

### What replaces this finding

Nothing new was filed. The live half is #0491 (the weave's per-slot gate and the repeat-run law) and
the structural half is build item **S5**, already written up in
`docs/Tier3_Design/cello_prelude_rules_layer.md` §7 and `cello_prelude.md` S21.9. **Not to be
re-proposed, unchanged and now with a second reason:** widening any band in this file, splitting the
population a different way, or dropping `("1009", "F")` from `CASES`.
