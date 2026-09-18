---
id: 485
slug: the-s0-tools-pre-registered-bands-and-shared-vocabulary-are-still-python
severity: medium
disposition: open
scope: tools
rules: [A007, L029]
blocked_by: []
---

# The S0 tools' pre-registered bands and shared vocabulary are still python

The operator's 2026-09-18 ruling — *"tools\nvoice_corpus is a huge hard-coded mess, this must be yaml
data, not code"* — was implemented for the module he named: which movements and by what criteria are
`data/selection/`, and `nvoice_corpus` is a facade over sixteen siblings that spell no threshold,
member list or population of their own. **The same disease is present in the eleven SIBLING tools, and
it was not fixed**, because the fix needs a decision the ruling does not make: where the design's
pre-registered predictions live.

## What is still code

**(a) Pre-registered predictions and quoted corpus bands, as python tables.** The largest instance is
`mine_texture_grammar.py:117-168` — `BANDS_2V`, `BANDS_3V`, `DESIGN_2V`, `DESIGN_3V`,
`DOWNBEAT_DESIGN_2V`, `TIE_LEGAL_DESIGN_2V`, `POOLED_CHANGE_DESIGN_2V`. Its own comment says *"nothing
but the design edits this table"*, which states the defect exactly: a change to `prelude_voices.md`
§10 S0's predictions is a code change. The same shape recurs at `mine_register_frame_ranks.py:111-118`
(`HOME_BAND_2V` in MIDI numbers, the G3 .90 share, the dock 5-of-6 rule, the C<=4 clearance boundary)
and `mine_sequence_trio.py:139-145` (the E1-E5 verdict rules as English sentences beside their n).

These are already WRITTEN OUT as data (`data/mined/nvoice/texture_2v/predictions.yaml`), exactly as the
populations were before the ruling — one-way, with nothing reading them back. `mine_quote_class.py` is
the pattern the others should follow: it reads its whole pre-registration from
`data/mined/nvoice/quotes_4v/preregistration.yaml` and pins it by sha256.

**(b) A ten-cell hard-coded movement table.** `nvoice_finals_census.py:226` `PRIOR_SEC_3_4` keys BWV
numbers by (voices, mode, metre). It is a movement list in code, which is what `data/selection/` exists
to hold — but it is a PRIOR (revision 4's table, kept to show what the census overturned), not a
population, so it does not fit `populations.yaml` as written.

**(c) Shared vocabulary with no owner.** Twenty-two duplications were inventoried across the sixteen
S0 modules. Three were folded on 2026-09-18 (the rank vocabulary into `nvoice_rank`; the Q4
floor-exception waiver, which was stamped into two artefacts under two different names, into
`nvoice_settings.FLOOR_EXCEPTION_3V`; `fig4_solo_clean`'s 158 census bars, which the calibration re-typed
beside the population that already carried it). The rest stand, the load-bearing ones being:

- the **companion-class** strings `runner`/`principal`/`secondary` in three modules
  (`texture_grammar_roles.py:26-28`, `mine_sequence_trio.py:53-55`, `mine_companion_profile.py:59-60`);
- the **quantile triple** p10/p50/p90 in six spellings, with **two implementations** of the function
  (`texture_grammar_stats.quantiles` and `mine_register_common.quantiles`, which differ in the empty
  case and the rounding);
- the **device vocabulary**: `nvoice_corpus.DEVICE_PRECEDENCE` is the one list and the only place
  membership is checked, while `mine_sequence_trio.py:46-47`, `census_nvoice_seats.py:112,123` and
  `mine_texture_grammar.py:38` spell its members as load-bearing selectors with no membership check —
  and `census_nvoice_seats.py:123` lists `migration`, **which is not a member**, with nothing to catch it;
- the **backoff SE multiple** (2) and **ALPHA** (.05), each in two homes, one of them the preregistration;
- the **prelude3 metre palette** `((4,4),(3,4))` in two python literals beside the live read of
  `data/genres/prelude.yaml` that `mine_companion_profile.py:633` already does;
- **seven** spellings of "how many places a share gets" (3 in five modules, 4 in three);
- **`PITCH_CLASSES = 12` has two homes and NEITHER is `common/constants.py`**: `nvoice_settings.py`
  (the S0 tools' one spelling) and `src/common/domain_model_parts.py:14`, added by the cello-prelude
  work. CLAUDE.md puts a cross-module normative constant in `common/constants.py`; this one is in a
  domain-parts module and in a tools module, and the S0 side was left alone deliberately because S0
  edits no `src/`.

## Repro

```
grep -n "BANDS_2V\|DESIGN_2V" tools/mine_texture_grammar.py
grep -rn "RANK\|CLASS_\|QUANTILES\|SHARE_PLACES\|DECIMALS" tools/texture_grammar_*.py tools/mine_*.py
```

`census_nvoice_seats.py:123` naming a device that `DEVICE_PRECEDENCE` does not carry is the one entry
here with a possible live consequence: a device selector that matches nothing selects nothing, silently.

## Why this is its own session

The ruling is done for the file it named and every measured value was held still (62 of the 66 staged
artefacts identical bar the corpus stamp; the other four differ only in a cite string, a finding number
and the waiver's single spelling). Finishing the sweep needs three things this change deliberately did not decide:

1. **Where a pre-registered prediction lives.** `data/selection/` is "which movements a measurement
   reads, and by what criteria" — a prediction is neither. It wants either a sibling kind
   (`data/measurements/`?) or the `mine_quote_class` pattern, where each topic's preregistration is
   authored in its own staged folder and read back under a hash.
2. **A re-stage of every affected topic**, with the artefact-by-artefact comparison this change used,
   because the band tables are stamped into the reports that quote them.
3. **An operator ruling on the folder**, since a new data kind is a `data/_readme.md` entry and the
   charter says each folder holds one kind.

Doing it inside the change that moved the populations would have made that change unreviewable, which
is the triage test in `way_of_working.md` § *When you find an issue*.
