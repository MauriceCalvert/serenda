---
id: 0305
slug: one-idea-defined-in-several-files
severity: medium
disposition: implemented
scope: tools, src/common, src/composition_model
rules: [L002, A007]
blocked_by: []
---

# Two ideas are each defined several times over: the home-key guard, and the descending-fifths circle

L002 ends "never duplicate a constant across files". Two independent breaches, found while
splitting `tools/compose.py` under M008 (`e8290ee5`). Filed together because the rule and the
fix PATTERN are the same — one home, import it — but they are separately actionable and the
second carries risk the first does not.

## Repro

```bash
grep -rn "def _assert_home_key" tools/
```

```
tools/allgenres.py:66
tools/genresamples.py:62
tools/compose_brief_args.py:44
```

Three verbatim copies of the same validator, same message, same `KEY_PC` membership test.

```bash
grep -rnE "DESCENDING_FIFTHS_DEGREE_CYCLE|STATIONS_SPIN|_DESCENDING_FIFTH_STEP" src/
```

```
src/common/constants_figuration.py:29   DESCENDING_FIFTHS_DEGREE_CYCLE = (1, 4, 7, 3, 6, 2, 5)
src/common/constants_prelude.py:16      STATIONS_SPIN                  = (4, 7, 3, 6, 2)
src/composition_model/device_schedule_climax.py:20  _DESCENDING_FIFTH_STEP = 3
```

Plus the retired `_FIFTHS_CYCLE = (1, 4, 7, 3, 6, 2, 5)`, now surviving only in comments at
`device_isa.py:41` and `harmonic_grammar.py:3`.

## Why it is filed

Both breach L002, neither is a bug in any work in flight, and the second needs its own session
because two of its three sites sit on ear-approved output that must not move.

**This is the third open L002 duplication, not the first.** #0302 has pitch-class spelling
implemented twice (`plan_tree_block.py`, `annotation/vocab.py`) and #0304 has three duplicate
basenames under M006. Three independent findings for one rule is itself the signal: L002 has
no checker. A session taking any of them should consider whether a lawcheck rule for
duplicate top-level definitions across `src/` and `tools/` would close all three and stop the
fourth, which is what M006's checker already does for filenames.

## Instance 1 — `_assert_home_key`, unblocked and mechanical

`compose_brief_args.py` (new at `e8290ee5`) is now the natural home: it exists precisely to
hold the CLI entry-point guards, and `allgenres.py` / `genresamples.py` already sit beside it
in `tools/`. The two copies delete and import.

Byte-neutral by construction — the assert, the message and the `KEY_PC` test are identical
across all three today, which is what makes this safe and also what makes it worth doing: three
copies of a message is three places for it to drift.

## Instance 2 — the circle, and the primitive it is three views of

The three constants are not three ideas. They are one idea at three granularities, and the
primitive is the STEP:

- `_DESCENDING_FIFTH_STEP = 3` is the step on the 7-degree diatonic circle;
- iterating it from degree 1 gives `1 -> 4 -> 7 -> 3 -> 6 -> 2 -> 5`, which IS
  `DESCENDING_FIFTHS_DEGREE_CYCLE` exactly;
- dropping that cycle's first and last entries gives `(4, 7, 3, 6, 2)`, which IS
  `STATIONS_SPIN` exactly — the comment on it says "tonic withheld", and this is that,
  mechanically.

So one named step in `common/constants.py` (cross-module and normative, so `constants.py` by
L002's own scope rule) and the two tuples become derived.

**The risk, and why it is not a refactor to do casually.** `STATIONS_SPIN` is the WTC
phase-bank's SPIN stations, and `_DESCENDING_FIFTH_STEP` drives the #0207 climax panel — both
on ear-approved paths. A derivation that is off by a rotation changes music the operator has
already accepted. So the fix ships with a check asserting each derived tuple equals today's
literal, and that check is the gate; the literals are deleted only once it is green.

Do NOT fold in the fourth site: `harmonic_grammar.py`'s prose reference is a comment about the
RETIRED cycle and is correct as history.

## Impact

Low on output, real on maintenance. The circle's three sites are the reason
`docs/Tier3_Design/harmonic_grammar_campaign.md` has to state twice which reading of "fifths"
each measurement used — and a fourth copy is exactly what a session wanting a declared circle
device is most likely to add, because there is no single obvious place to reach for.

## Fix sketch

1. Instance 1: delete the two `tools/` copies, import from `compose_brief_args`. One commit.
2. Instance 2: name the step in `common/constants.py`; derive both tuples; ship the
   equals-today's-literal check FIRST and let it gate the deletion; leave the comments alone.

Instance 2 is a prerequisite for nothing, but a session restoring `prelude_arch` will touch
`constants_prelude.py` and should not do this at the same time — it would confound an
ear-gated change with a refactor.

## Resolution

Both instances closed; both byte-neutral (verified).

**Instance 1 -- `_assert_home_key`.** Deleted the copies in `tools/allgenres.py` and
`tools/genresamples.py` (and their now-dead `KEY_PC` imports); both import the single home
`compose_brief_args._assert_home_key`. NOTE the three copies were NOT byte-identical as the
finding assumed: the `compose_brief_args` version also early-returns on `--home-key auto`.
Adopting it is a strict superset -- `auto` is a valid home-key on the compose path these tools
feed, and neither tool defaulted to or documented `auto`, so nothing relied on rejecting it.

**Instance 2 -- the descending-fifths circle.** Named the primitive STEP
(`DESCENDING_FIFTH_STEP = 3`, `DIATONIC_DEGREE_COUNT = 7`) beside the cycle in
`constants_figuration` (its established home, re-exported through `common.constants`; a
circular import forbids putting it in `constants.py` itself, which aggregates that sub-module).
`DESCENDING_FIFTHS_DEGREE_CYCLE` is now derived from the step; `constants_prelude.STATIONS_SPIN`
is `DESCENDING_FIFTHS_DEGREE_CYCLE[1:-1]`; `device_schedule_climax` imports the step (its local
`_DESCENDING_FIFTH_STEP`/`_DIATONIC_DEGREES` deleted). The equals-today gate ships FIRST as
`check_descending_fifths_circle_derivations` (all derivations == the old literals), and the four
names joined the `theory_constant_single_home_test` guard so a re-typed copy trips. The retired-
cycle comments at `harmonic_grammar.py` / `device_isa.py` were left as history, per the finding.
