---
id: 0232
slug: detect-guesses-the-home-key-instead-of-reading-the-anchored-one
severity: high
disposition: implemented
scope: src/analysis/device/device_probe.py, src/analysis/device
rules: [D003, A007]
blocked_by: []
---

# The DETECT path GUESSES the home key, disagreeing with the corpus's anchored one on 22% of a slice

## Repro

Over `--work-genre prelude-and-fugue --ordinals 1` (77 movements), compare
`device_probe.guess_key` (Krumhansl-Schmuckler over the notes) with `tKeyArea`'s
`method='anchored'` home key, which the corpus takes from the CATALOGUE per the 2026-07-22
ruling:

> **They disagree on 17 of 77 movements (22%).**

Almost every disagreement is MODE -- `G major` vs `G minor`, `A# major` vs `A# minor`,
`E major` vs `E minor` -- plus a few tonic misses (`D major` vs `B minor`, `G major` vs
`C minor`).

## Why this is HIGH: it poisons every device label, not one

**Every degree token in the decorated text is spelled against that tonic.** A wrong home key
does not mislabel one device -- it shifts `D.sequence.up`/`.down`, `D.close` and every figure
label on that movement, and it is invisible because the labels stay internally consistent.

Measured on the newly built `D.modulate` (#0231), where the effect is quantifiable: those 17
movements produce **122 of the 204 emitted bars -- 60% of the output from 22% of the
movements** -- because reading a minor movement as major makes its true tonic chord look like a
tonicisation of the parallel minor. Restricted to the 60 movements where the two agree:

| | all 77 | 60 clean-home |
|---|---|---|
| precision vs `tKeyArea` | 0.691 | **0.805** |
| key agreement where both fire | 55.3% | **66.7%** |

The one single-key-area movement the detector fires on corpus-wide (BWV 1078, 21 of 22 bars) is
this defect, not a detector fault: `guess_key` says G minor, `tKeyArea` says F major -- the two
key finders disagree about the piece entirely.

## Root cause

`canonical.db` already carries the anchored home key, and the DETECT path ignores it and
re-derives one statistically. That is the class the corpus's own rulings retired elsewhere:
`InferPitch` was dropped as unreliable, and `decorate_key` takes the home key as a GIVEN because
"a named piece takes its home key from the CATALOGUE ... a detected key is a judgement". DETECT
never got that memo.

## Fix

Read the anchored key where the corpus states one and fall back to `guess_key` only where it
does not -- the precedence `gesture_regions._canonical_tonics` already implements (catalogue
first, Tier-2 detected second). Keep the guess for the legacy `.txt` route, which has no DB.

**This moves EVERY device label on every movement**, so it must land with a measured
before/after over a slice, and because the mined grammars are downstream it is scheduled
alongside [#0204](0204-device-schedule-grammars-stale-metre.md)'s regeneration rather than
before it.

## Reject fixture (E007)

A movement whose catalogue key is minor must produce degree tokens spelled against that minor
tonic, not its relative or parallel major -- checkable on one movement without composing. And a
legacy piece with no DB key must still fall through to the guess.

## Provenance

Found 2026-08-01 building #0231's detector, by measuring its output against `tKeyArea` and
asking why the largest bucket ("the parallel minor of a major home", 23% of output) was so big.

## Resolution (2026-08-01)

The precedence now exists exactly ONCE and both analysis legs read it. New
`src/analysis/io/corpus_key.py` -- `stated_key(conn, movement)`: Tier-1 catalogue first, Tier-2
opening `tKeyArea` second, `None` on a legacy schema, an un-interpreted corpus, or an absent or
ambiguous catalogue key. Never a default. `device_probe.piece_key` chains it, guessing only
where the corpus states nothing; the notes are loaded only on the guess path.

`gesture_regions._canonical_tonics` was the SECOND implementation of the same precedence and now
delegates to it (A007), keeping only the region-membership half.

**The DB-free `.txt` route is untouched**, which the fix required: it reads the key from the
decorated header and never opens a connection, so `detect_eval` and the `.txt` consumers still
work with no corpus.

### Measured, before and after, over the same 77 movements

The BEFORE run reproduced #0231's figures exactly, so the metric is the same one.

| | before | after | clean-home reference |
|---|---|---|---|
| precision vs `tKeyArea` | 0.691 | **0.847** | 0.805 |
| key agreement where both fire | 55.3% | **67.0%** | 66.7% |
| false positives | 63 | **17** | -- |

Home key changed on **17 of 77** -- exactly this finding's count -- of which 16 came from the
catalogue and one from Tier 2 (BWV 853, catalogued "E-flat minor / D-sharp minor": ambiguous, so
Tier 1 refuses and the detected opening area supplies it. A catalogue-only fix would have left
that one guessing).

`D.modulate` output 204 bars -> 111, and the artefact bucket this finding identified -- "the
parallel minor of a major home", 47 bars -- is down to 2. Recall falls 0.059 -> 0.039, which is
the reported cost of removing false positives and was not tuned away.

### The blast radius is smaller than this finding claimed

"It shifts every device label" is **overstated**, and the reason is worth recording:
`device_labels.deg(pc, tonic)` is chromatic distance from the tonic and takes NO mode argument,
and `harm_label` is likewise tonic-only. So a MODE-only re-key -- 10 of the 17 -- changes not one
degree token and not one harm label, only the header's mode word, which only `detect_modulate`
consumes. Just the 7 TONIC changes re-spell the decorated text.

Measured radius: three device labels move (`D.modulate`, plus `D.close` 82 -> 83 and
`D.sequence.down` 620 -> 614, one movement each) and **zero figure labels**. The defect is still
real and still HIGH -- it is concentrated in the detectors that read the tonic as an absolute,
not smeared everywhere.

### A second defect fixed on the way

`gesture_regions` was LEAKING: its Tier-2 leg was restricted to the slice but never to the
two-actuator set, so `piece_tonics` returned 1,234 movements where the region is 284 -- its own
docstring was false. Harmless in effect (proven: zero of the 950 extra yield a gesture vector, so
`load_region`/`mine_composer` are output-identical), and the delegation removed it.

### Falsifiability (E007)

`tests/analysis/corpus_key_test.py`, hermetic. Reject fixture 1 was proven to fail against the
un-fixed behaviour (`assert ('C','major') == ('A','minor')`) across five checks, including the
degree tokens themselves -- the header must read `tonic A minor`, `C5:b3:` present and `C5:1:`
absent. Reject fixture 2 ("no corpus key must still guess") **cannot** fail against un-fixed
code, since code that always guesses passes every such assertion; it was falsified against a
plausible WRONG fix -- one demanding a stated key -- and that limit is written into the test
module rather than left implied.

191 analysis checks pass; lawcheck exit 0; `data/`, `src/composition_model/` and
`src/figuration/` untouched, so no composed note can have moved.
