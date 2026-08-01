---
id: 0204
slug: device-schedule-grammars-stale-metre
severity: medium
disposition: implemented
scope: data/grammars/device_schedule, analysis/device
rules: [A007]
blocked_by: []
---

# The committed device-schedule grammars encode a metre `bach.db` no longer reports

## Repro

```bash
python tools/analysis/extract_type_grammars_cli.py    # defaults: bach.db, the bach_prelude discovery
git diff --stat data/grammars/device_schedule/
```

```
 cadential_miniature.yaml |  8 ++++----
 figural.yaml             | 12 ++++++------
 fortspinnung.yaml        | 16 ++++++++--------
 imitative.yaml           | 14 +++++++-------
 solo_moto_perpetuo.yaml  | 18 +++++++++---------
 5 files changed, 34 insertions(+), 34 deletions(-)
```

Re-running the producer with **no arguments and no code change** rewrites **34 of the 54
member lines**. Each changed line differs in exactly one field, `bars:`. Every `piece_id`,
`mode`, `path`, and every `schedule`/`start`/`transitions` count is byte-identical.

```diff
-  - {piece_id: 1798, mode: minor, bars: 234, path: [D.imitate, D.trade, D.sequence.down, D.close]}
+  - {piece_id: 1798, mode: minor, bars: 39,  path: [D.imitate, D.trade, D.sequence.down, D.close]}
```

## Root cause: the metre moved, the offsets did not

`bars` comes from `device_bars.total_bars`, which is `MAX(tNote.Offset) // bar_len + 1`
with `bar_len = vPiece.TimeNum / vPiece.TimeDen`. Calling that untouched function against
today's `bach.db` reproduces the NEW numbers exactly, so the producer is faithful and the
committed file is stale:

| piece | committed | `total_bars` today | metre today |
|---|---|---|---|
| 1498 | 31 | **11** | 4/4 |
| 1798 | 234 | **39** | 6/4 |
| 1851 | 466 | **174** | 12/16 |
| 1759 | 24 | 24 | 4/4 |
| 1820 | 216 | 216 | 3/8 |

Solving each committed value for the `bar_len` that would have produced it separates the
two candidate causes. For every UNCHANGED piece the implied old `bar_len` equals its
current one exactly (1820: 0.375 = 0.375), which is only possible if `MAX(Offset)` has not
moved. For every CHANGED piece the implied old `bar_len` lands near 0.25 -- a bogus ~1/4
metre -- against real metres of 4/4, 6/4 and 12/16 today.

So this is **metre metadata**, not timing. Nothing here contradicts the requantisation
spec §5.5: `bach.db`'s `Offset`/`rawOffset` were not repaired and show no sign of having
been. What changed is `vPiece.TimeNum`/`TimeDen`, written by the sanctioned corpus-prep
tools (`setmetadata`, `corpus_normalise`), at some point after the grammars were committed
at `0364e15` (2026-07-14).

## Which set is right

The current one. A `bar_len` of 0.25 is a 1/4 metre, which is not a metre; it is the
signature of missing or defaulted time-signature metadata. `bars: 234` for a piece that is
39 bars long is a 6x overstatement, and it is the committed file that carries it.

## Impact

Medium. `members[]` is not decoration -- it is the lambda fidelity dial
(`src/composition_model/device_schedule_model.py`), where each member's `bars` is the
length that member's degenerate schedule reproduces at lambda=0. A member claiming 234
bars for a 39-bar piece misprices that dial, and the error is concentrated: 34 of 54
members carry it.

Not a break, and nothing regressed today -- the wrongness has been sitting in the tree
since the metre metadata changed. It surfaced only because #0201's `--db` work re-ran the
producer for a no-regression check that failed.

## Fix

Do NOT simply commit the regenerated files. Two decisions come first, and the second may
make the first moot:

1. **Confirm the current metres.** The re-run is only as good as `vPiece.TimeNum/TimeDen`,
   which is the very field that silently changed once already. The repaired corpus derived
   by the (now retired) cleaning fork carried MIDI-authoritative per-change time signatures
   (`67a01a3`); `bach.db` does not.
2. **Prefer re-deriving from the repaired corpus** (#0201 step 4). Regenerating against
   `bach.db` refreshes `bars` while leaving the grammar mined from 217,713 displaced
   onsets. The gate added for #0201 currently refuses that route by design -- the
   `bach_prelude` discovery covers 7 pieces that repaired corpus did not hold -- so the
   discovery must be re-derived against the repaired corpus first (`analysis.device.analyse
   --workset ... --db <repaired>.db`).

A regeneration that is not preceded by (1) would re-commit whatever the metadata says
today, with no more evidence than the values it replaces.

## Update 2026-07-28 -- both fix routes now run through canonical.db

That repaired corpus -- the Fix's metre-confirmation source (1) and preferred re-derivation
target (2) -- was retired and DELETED the same day this finding landed
(canonical_corpus_spec.md §, commit d8fe888). The committed grammars are therefore
FROZEN as they stand (spec S12 transitional freeze) and regenerate -- with
MIDI-authoritative metres and a corpus-provenance stamp -- only once the canonical corpus
lands (#0201 steps 1+4). Do not regenerate against `bach.db`: it is retired read-only,
and its metre metadata is the very field that silently changed once already.

## Provenance

Found 2026-07-28 during #0201 steps 2-3. The `--db` plumbing did not cause it: the
regenerated values are what the UNTOUCHED `total_bars` returns from the UNTOUCHED
`bach.db`, verified before any conclusion was drawn. The regenerated files were reverted
rather than folded into that commit -- a corpus-artefact refresh is not a side effect of
adding a flag.

## Re-verified 2026-08-01 -- the SILENT-MISJOIN HAZARD IS NOW LIVE

The stale values reproduce exactly as filed -- `total_bars` run untouched against the
untouched `bach.db` gives 11 / 39 / 174 against the committed 31 / 234 / 466, and the two
unchanged pieces stay unchanged.

**What has changed since filing is worse than the staleness.** The 54 committed members span
`piece_id` 45..1877 and carry **no corpus stamp** (verified: no grammar file under
`data/grammars/device_schedule/` mentions a corpus, stamp, provenance or derivation).
`canonical.db`'s `vMovement` spans **ID 1..1976**. The committed range therefore sits ENTIRELY
INSIDE the live corpus's id space, so every stale id **resolves to a real -- and different --
movement**. That is precisely the S13 failure the membership gate exists to prevent: not an
error, a wrong answer.

It is latent rather than firing today only because nothing currently reads these ids against
`canonical.db` -- `analysis_engine`'s `FLAGS` records the discovery route as deliberately
unwired. That is luck about wiring, not a property of the data, and it is exactly the
condition under which the next person to wire it gets silently wrong music.

**Both of this finding's fix preconditions are now SETTLED**, which is the other change:

1. *"Confirm the current metres."* Answered. `canonical.db` carries metre with stated
   provenance -- `metre_authority` catalogue 21 / midi 1221 / none 80 -- plus 732
   `tMovementMetre` change rows. The bogus ~0.25 `bar_len` that produced the stale values
   cannot recur, because the corpus refuses to invent a metre it cannot determine (which is
   what #0227's unbarred movements are).
2. *"Prefer re-deriving from the repaired corpus."* That corpus is `canonical.db`.

**One correction to the eventual implementation**, worth recording now: do NOT recompute
`total_bars` as `MAX(rawOffset) // bar_len + 1` against canonical. With 732 metre-change rows
the single-`bar_len` formula is wrong BY CONSTRUCTION on any movement whose metre changes --
the same class of error this finding is about. Read `MAX(tNote.bar)`, which the corpus rebars
from the authoritative per-change map, and refuse a NULL with the barring diagnosis
`analysis/io/barring.py` already provides rather than restating it.

Still ear-gated: regenerating replaces the grammar composition runs on. But the STAMPING half
of [[0201]] is not, and landing it closes the misjoin hazard above without touching a note.

## ATTEMPTED 2026-08-01 -- regeneration completed, measured, and REFUSED; two corrections to this finding

The regeneration was run end-to-end against `canonical.db` to a SCRATCH directory and measured.
`data/grammars/device_schedule/` was never written and is byte-identical to HEAD.

**Blocked by [#0231](0231-detect-cannot-emit-d-modulate-so-a-mined-grammar-disables-modulation.md).**
Phase 6's DETECT pass cannot emit `D.modulate`, which `base_recipes.yaml` makes the only device
carrying `harmony: {op: modulate}`. A grammar mined through it removes the key journey from
every piece: 54 of 60 sweep points modulated before, 0 after. Every fault count IMPROVED
(17 -> 12 errors) -- which is the trap, being the arithmetic of a simpler one-key piece, not
evidence of better music.

### Correction 1: `Member.bars` is INERT, so the Impact section is wrong

This finding calls `members[].bars` "the lambda fidelity dial ... a member claiming 234 bars for
a 39-bar piece misprices that dial". At the code level that is false: `grammar_load` parses and
validates `bars`, and **no runtime path reads it** -- `walk.py`'s `_degenerate` uses only
`member.path`, and `prelude_fortspinnung.yaml` sets `schedule_lambda 1.0`, at which `members[]`
is not consulted at all. The stale values cost **zero notes** today.

The defect is real but it is DATA HONESTY and the misjoin hazard, not a mispriced dial. What a
regeneration would actually replace is `schedule.start` / `transitions` -- which is why it is
ear-gated.

### Correction 2: the bars delta cannot be reproduced as filed, and the naive formula is confirmed wrong

The per-piece before/after (piece 1798: 234 vs 39) is not measurable: the corpus re-keyed, so
the member set changed entirely -- 0 ids in common, committed 45..1877 against regenerated
1112..1666. What IS measurable: the new numbers are real bar counts (range 12..205, median 56)
and the committed set's pathological tail (673, 466, 403, 369, 294) is gone.

And this finding's own correction is confirmed exactly: `MAX(tNote.bar)` versus the naive
`MAX(rawOffset)//bar_len+1` agrees on 69 of 77 movements and disagrees on **precisely the 8 that
carry `tMovementMetre` change rows** (BWV 856 92-vs-38, 853 128-vs-99, 885 105-vs-84, and five
more). Zero false disagreements.

### A separate defect found in the slice

12 of the 77 ordinal-1 movements are FUSED prelude+fugue encodings that `canonical_select`
PREFERRED over prelude-only ones. BWV 856 has three competing encodings for `(work, ordinal 1)`
-- two preludes alone (ids 1113, 1582) and one whole Prelude-and-Fugue in a single file (id 1115,
1617 notes, metre changing to the fugue's 3/8) -- and the S6 quality vector picked the fused one.
Same on BWV 853/854/855/864/865/866/885. Worth its own finding; it corrupts any prelude slice.

## Resolution -- REGENERATED from canonical.db, and modulation survives

The regeneration this finding attempted and refused on 2026-08-01 now runs end to end and is
committed. Both of its preconditions were already settled; what was missing was the blocker,
and the blocker is gone.

### The refusal condition is lifted

The attempt died because DETECT could not emit `D.modulate`, so a grammar mined through it
removed the key journey from every piece (54 of 60 sweep points modulated before, 0 after).
[#0231](0231-detect-cannot-emit-d-modulate-so-a-mined-grammar-disables-modulation.md) is
implemented -- `detect_modulate` built, registered, and reading the decorated `harm` labels --
so the measurement was re-run rather than assumed:

| | committed (mined from the retired `bach.db`) | regenerated (`canonical.db`) |
|---|---|---|
| members | 54 | **77** |
| carrying `D.modulate` | 18 (33%) | **26 (34%)** |
| `bars` range | 18..673 | **12..205** |

**Modulation survives at the same rate.** That is the fact the refusal turned on, and it is now
measured rather than feared. The pathological `bars` tail this finding names (673, 466, 403,
369, 294) is gone: the new range is real bar counts, read via `MAX(tNote.bar)` off a corpus
that rebars from an authoritative per-change metre map.

### A producer defect found on the way, and it is why the regeneration kept failing

`tools/analysis/analyse.py` -- the DETECT analyser, and the tool a person actually reaches for
-- wrote its discovery as a BARE LIST, the legacy shape. `analysis_engine` phase 6 writes a
STAMPED one. Two producers of one artefact, one stamped and one not, so every consumer that
checks provenance refused the analyser's output:

> `discovery detected_raw.json: no corpus stamp, and canonical.db is canonical ... Regenerate
> the artefact against canonical.db so it carries a stamp.`

That gate is [#0201](0201-mined-artefacts-derived-from-unrepaired-bach-db.md)'s safety half
working exactly as designed -- it refused a stale-shaped artefact rather than misjoining ids --
and the fix is at the producer: `analyse.py` now writes through `discovery_io.write_discovery`
with `stamp_of(...)`, like phase 6.

### Three tests were pinning the artefact rather than the engine

The regeneration moved which devices seed 1000 walks -- it lost `D.pedal` and gained
`D.modulate` -- and three checks failed because they named the old chain. Each was repointed to
the predicate its own name states (#0230), not to the new chain:

* `check_trace_has_one_block_per_walked_device` reads the WALK line and requires a block for
  every device ACTUALLY walked. Strictly stronger than the four names it listed.
* `check_per_bar_leaf_count_matches_the_body_bars` asserts the leaves are contiguous and
  unique, rather than a bare `19` -- so a gap or a duplicate, which are the real defects, still
  fail while the body's length is free to change.
* `check_roundtrip_recovers_spin_trade_pedal` becomes
  `check_roundtrip_recovers_what_was_planned`. `matches(planned, recovered)` was always the
  contract; the named devices were a guard against a trivial fixture, kept as "the chain must
  carry real devices besides the close".

### Two red tests on master, fixed in passing

`device_isa_test`'s four calls to `_develop_specs` never gained the `family` keyword the
function acquired, so all four raised `TypeError`. The same missed-call-site shape as #0230.
They pass `_SPUN` now.

### What this does and does not claim

The grammar composition runs on has been REPLACED, and that is a change to the notes: the
device chains, `schedule.start` and `transitions` are all new. It composes clean --
`prelude_fortspinnung` 1007/C and 1005/Am both compose with no errors, and 370 grammar/device/
prelude checks pass -- and the regenerated grammar removed 1007/C's 27-semitone carrier seam
outright, which is a real improvement in the direction #0175 and #0247 were about.

**It is NOT auditioned.** Bob's correctness floor is met; the ear is not consulted, and this
finding's own note that regeneration "replaces what composition currently runs on" stands. The
previous grammars are one `git revert` away if the ear disagrees.
