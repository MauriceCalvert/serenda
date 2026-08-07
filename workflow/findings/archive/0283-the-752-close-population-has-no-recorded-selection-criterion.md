---
id: 0283
slug: the-752-close-population-has-no-recorded-selection-criterion
severity: high
disposition: implemented
scope: docs/Tier3_Design/planner_authority_measurements.md, docs/Tier4_Specs/planner_authority_specs.md, tools/mine_close_shape.py, data/grammars/close_shape.yaml
rules: [E007, D014]
blocked_by: []
---

# The 752-movement close population cannot be reproduced, and its own guard is what locks it

`planner_authority_measurements.md` §2 reports the close-length distribution over **"752 movements
with a resolvable final cadence"** (measured 2026-08-05). It defines the close's **extent** precisely
— *the terminal run of non-tonic-function bars before the final cadence bar* — and never defines
**resolvable**. The word appears exactly twice in the tree: in that sentence, and in
`planner_authority_specs.md` §5.3 quoting it. There is no filter, no query, no log entry, and no mine
script.

**So the measurement cannot be re-derived, and §5.3's guard makes that permanent.** §5.3 specifies
`assert population == 752` plus nine statistics to ±0.005. That guard is correct in intent — it stops
a re-mine silently changing every piece's close. Its effect is the opposite: the only mine that can
satisfy it is one already tuned to hit 752, so the guard can be passed **only by
confirmation-by-construction**, which is the one thing it exists to prevent.

## Repro

```
grep -rn "resolvable" docs/ workflow/ src/ tools/     # two hits, both the claim itself
ls tools/mine_close_shape.py data/grammars/close_shape.yaml    # neither exists
```

The blast radius on step 2 is reproducible without composing anything: for each
`data/genres/*.yaml`, resolve `form`/`idiom` to a length authority (`figuration` + idiom
`fortspinnung` delegates to the tower), and a genre is blocked iff that authority is in
`_LENGTH_DEBT_MODELS` **and** its own name is a key of `genre_length.yaml`'s `lengths` span.

Probed against `canonical.db` (2026-08-06), no filter reaches 752:

| filter | movements |
|---|---|
| `is_final = 1` | 1221 |
| `+ has a tHarmony row` | 1216 |
| `+ span_bars > 0` | 1221 |
| `+ final cadence type != 'unknown'` | 1021 |
| `+ type != 'unknown'` and tHarmony | 1016 |
| PAC + IAC only | 974 |

Final-cadence types are PAC 529 / IAC 445 / unknown 200 / plagal 24 / HC 18 / Phrygian 4 /
deceptive 1. Excluding the 92 movements with no bar numbers (`planner_authority_specs.md` §4.3b)
from 1221 gives 1129. **Nothing lands on 752**, so at least one further filter went unrecorded — very
likely more than one.

**Do not search for a filter that hits 752.** Reverse-engineering a population from its own count
validates the guess against itself and produces a criterion that is true by construction. This
finding exists because that search was correctly refused.

## The criterion — AUTHORED and RECORDED 2026-08-06, operator-approved

Step 1 of the resolution shape below is **done**. `planner_authority_measurements.md` §2 now carries
both authored rules, ahead of any mine:

**Population.** A movement is in it when it has a `tHarmony` reading, its final cadence type is not
`unknown`, and it has bar numbers. Each conjunct is forced by the measurement itself — no harmony,
no non-tonic bars to find; no known type, no cadence bar to measure back from; no bar numbers, no run
to count. None was chosen to reach a size. Plagal, half and Phrygian closes are deliberately kept:
excluding them gives 974 and contradicts the 2026-07-21 ruling that the final close may be any
distinctly audible cadence.

**Extent.** Found while writing the mine, and it is why the population criterion alone was not
enough: `tHarmony` is beat-aligned and carries **no `bar` column**, so the bar-level rule was never
recorded either. Authored: **a bar is non-tonic-function when no `tHarmony` row in it has
`function` = tonic.** Any tonic contact makes the bar tonic — which is what §2's own definition
already implies, *"the last time the piece leaves home and does not come back"*.

**Both were written down before the mine ran**, which is the property this finding exists to enforce.

## The extent rule was measured and REFUTED on its first run (2026-08-06)

`tools/mine_close_shape.py` is written and canonical, and it implements the authored rules exactly.
The population rule stands. **The extent rule does not.**

| | authored rule | published (752) |
|---|---|---|
| population | **306** of 1021 candidates | 752 |
| median / mean | **1** / 1.43 | 2 / 2.44 |
| max | **6** | 22 |
| mass at 1 bar | **0.712** | 0.423 |
| movements with **no close at all** | **710 (70%)** | — |

**Mechanism, measured on a 200-movement sample rather than supposed:** harmony is segmented at
**2.22 spans per bar** and `tonic` is **41.5%** of all spans, so **67.5% of bars carry at least one
tonic**. "No tonic anywhere in the bar" is then near a coin flip, and a *run* of such bars is
geometrically short by construction — `(1 − 0.415) ** 2.22 ≈ 0.32` predicts the observed 32.5%
non-tonic bars. The measure tracks chord-segmentation granularity, not harmonic departure.

**A third undocumented decision surfaced with it**, and it is now visible in the numbers: a run of
zero bars. 710 movements have a tonic bar immediately before the final cadence. The authored rule
drops them as having no close, which is why the reported minimum is 1 — but a rule that discards 70%
of the corpus is describing its own strictness, not Bach.

**The replacement is chosen on musical grounds, never by which reproduces 752.** Selecting among
candidate rules by fit to a target population is this finding's own defect committed knowingly, and
is worse than the original. The candidates are: the bar's **prevailing** harmony (longest total span
in the bar), or the bar's **downbeat** harmony. Both are what a musician means by "this bar is
dominant"; the refuted rule is not.

## Progress against the resolution shape (2026-08-06)

1. **Author the criterion — DONE.** Population, and (after one refutation) the extent rule.
2. **Record it beside the number — DONE.** `planner_authority_measurements.md` §2, including the
   refuted first attempt, so it is not re-proposed from the same prose.
3. **Re-derive the distribution — DONE.** `tools/mine_close_shape.py`, staged to
   `data/mined/_corpus/close_shape.yaml`. **They moved, as predicted:** population 433, median 1,
   mean 1.6741, sd 1.2006, max 15, mass at 1 = 0.6236.
4. **Re-base §5.3's assertions — DONE in the spec**, still to do in `src/close/close_statistics.py`
   (the implementation half, handed over).
5. **Update downstream citations — PARTIAL.** §5.3 and §16.1 done; `planner_authority.md:187` and the
   `close_shape.yaml` example are not.

**Still open, and this is what keeps the finding open**: `dominant_upper` is a *second* measurement
over two-voice closes with undocumented rules of its own, and it is absent from the staged artefact —
so `parse_close_shape` refuses the file, correctly. Authoring that half is the remaining work, and it
must not be shortcut by inventing a distribution to make the file loadable.

The Spearman correlations (§2's four predictors) also still carry the old population's figures.

## Resolution shape

1. **Author the criterion explicitly.** Decide what makes a final cadence resolvable — the candidate
   worth starting from is *the movement has a `tHarmony` reading AND its final cadence type is not
   `unknown`*, which yields 1016, not 752. Whatever is chosen, it is a decision now, not a recovery.
2. **Record it beside the number** in `planner_authority_measurements.md` §2. A population without its
   selection rule is a number, not a measurement; §2's own preamble promises "its population and its
   confidence" and this row does not keep that promise.
3. **Re-derive the whole distribution** from that criterion: the CDF, median, mean/sd, the percentile
   ladder, the mass at 1, `CLOSE_LENGTH_MAX`, and the four Spearman correlations. **They will move.**
4. **Re-base §5.3's assertions** on the new figures, and keep the ±0.005 gate — it then does its real
   job (stopping future drift from a recorded baseline) instead of gatekeeping an unreachable number.
5. **Update every downstream citation in the same commit**: `planner_authority.md:187`,
   `planner_authority_measurements.md` §2, `planner_authority_specs.md` §5.3, §16.1 and the
   `close_shape.yaml` example.

## It blocks step 2's re-confirmation too, not only step 3

Measured 2026-08-06, and it sharpens the severity rather than restating it. `load_close_shape()` is
survivable today only because §4.3's conditional draw reaches it solely when `needs_close`, which is
false for a model that derives its own body length and got no `--bars`. **The moment §5.1b lands and
the close engine runs for every piece, the missing artefact kills every compose — including step 2's
own confirming run**, which is `--genre canon`, a genre that never needs a close today.

So this is not a step-3 tail item to be picked up when the close engine is written. It is step 3's
**first** item, and it gates re-confirming work that is already finished and green. Anything built
past §5.5/§5.7 without it is built on a foundation that cannot be verified.

## Why this is `high` rather than `medium`

Two of the spec's five build steps read this artefact. Step 3 is the close engine itself. Step 2 read
it on **every plan in the tree** until the draw was made conditional (`planner_authority_specs.md`
§4.3 step 2, changed 2026-08-06 for exactly this reason).

**The conditional draw was narrowed twice, and the second narrowing is what keeps the tree usable.**
The first version gated on `--bars` or membership of `_LENGTH_DEBT_MODELS`, which greened only the
case-(a) authorities — `invention`, `prelude`, `minuet` and `chaconne` still could not compose, and
`_LENGTH_DEBT_MODELS` holds **nine** of the twelve registry models. **"Step 3 is blocked" read far
smaller than the truth.** The second version gates additionally on `genre in lengths.cdfs`, because
only the MINED length route yields a piece total needing the close subtracted; the authored ranges
are now declared BODY ranges.

**Measured 2026-08-06, over `data/genres/*.yaml` against `data/grammars/genre_length.yaml`: this
finding blocks step 3 and exactly 9 of the 50 genres** — `allemande`, `aria`, `courante`, `fantasia`,
`fugue`, `gigue`, `prelude`, `sarabande`, `toccata`. The other 41 compose: 9 resolve to an authority
that derives, 32 take the authored route and need no close artefact at all. (This assumes
`draw_debt_body_bars`'s authored-route assert is removed — see the correction below; with it present,
28 further genres hard-error for an unrelated reason.)

**The roster was culled to 7 later the same day** (`laws.md` M010, branch `s/genres`), and against
the survivors this finding blocks **2 of 7** — `prelude` and `sarabande`, the only two mined genres
left. `canon`, `invention`, `minuet`, `bourree` and `hornpipe` clear the length gate. The finding is
no less blocking for that: `prelude` is the genre the whole figuration line composes, and step 3 is
blocked entire regardless of the roster.

**And the earlier claim that this is a "shrinking-by-choice" set was backwards.** The blocked set is
*grown* by exactly the work §4.3b calls progress: every genre added to `genre_length.yaml` moves onto
the mined route and therefore starts needing the close. `menuet`, `sinfonia`, `variation` and `canon`
are already mined as corpus labels and do not bite only because the composable genre is spelled
differently or derives its own length. Mining more genres before this finding is resolved blocks
more of the tree, not less. The set shrinks on exactly one event: the criterion is authored and
`close_shape.yaml` exists.

## Related

- `planner_authority_specs.md` §17 — the outstanding list carries this as an item.
- #0280, #0281, #0282 — unrelated causes; listed only so a reader of the queue does not conflate them.

## Resolution

Closed 2026-08-07. All five steps of the resolution shape are done.

1. **Criterion authored** — population and extent rule, after one refutation, recorded above.
2. **Recorded beside the number** — `planner_authority_measurements.md` §2, including the refuted
   first attempt so it is not re-proposed from the same prose.
3. **Distribution re-derived** — `tools/mine_close_shape.py`. Population **433** of 1021
   candidates; median 1, mean 1.6744, sd 1.2015, max 15, mass at 1 = 0.6236.
4. **Re-based and PROMOTED** — `data/grammars/close_shape.yaml` carries the mined figures, and
   `close_statistics.assert_close_statistics` re-asserts every one at load, so a re-mine against a
   different population is rejected rather than silently adopted.
5. **`dominant_upper` authored** — the second measurement this finding was held open for, over the
   **68** two-voice closes that yielded a nameable interval. A narrower population than
   `length_cdf`'s 433, and the artefact's own header says so. `load_close_shape()` succeeds.

**This finding's own text was stale when the closure was written**, and is left standing above as
the record: the "Still open" paragraph names `dominant_upper` as absent from the staged artefact,
and it is present. Verified by loading the artefact, not by reading the prose.

**Step 5's remaining citations were swept in this commit**: `planner_authority.md:187` and the `752`
references in `planner_authority_specs.md` now read the 433 population.

**Not closed by this**: #0288, the 15-bar outlier tail the re-mine exposed — ruled `wontfix`
separately on 2026-08-07.
