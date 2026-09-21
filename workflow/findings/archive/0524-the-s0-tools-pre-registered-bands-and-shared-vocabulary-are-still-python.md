---
id: 524
slug: the-s0-tools-pre-registered-bands-and-shared-vocabulary-are-still-python
severity: medium
disposition: implemented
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

## Resolution

Implemented. Every S0 topic this finding names now carries its own staged pre-registration, read back and
key-checked, following the `mine_quote_class` pattern it pointed at. **Byte-neutral: all 56 regenerated
artefacts are identical.**

### Where a pre-registered prediction lives (question 1, which blocked this)

In the topic folder it governs, `data/mined/nvoice/<topic>/preregistration.yaml`, exactly as `quotes_4v`
already did. **No new data KIND and no `data/_readme.md` folder entry**, so question 3 (an operator ruling
on a new folder) does not arise: the charter already says `data/mined/nvoice/` is one folder per topic, and
a registration is an authored INPUT of that topic, told apart from its measured outputs by being read
rather than written. Each file is the complete registration of one run, so a value two runs share is stated
in both; each run reads only its own, before the corpus is opened, and refuses a schema or version it does
not implement.

| file | holds |
|---|---|
| `texture_2v/preregistration.yaml`, `texture_3v/...` | `BANDS_*`, `DESIGN_*`, `DOWNBEAT_DESIGN_2V`, `TIE_LEGAL_DESIGN_2V`, `POOLED_CHANGE_DESIGN_2V`, and the design SECTION each row is quoted from |
| `frame_ranks_2v/preregistration.yaml`, `frame_ranks_3v/...` | `HOME_BAND_2V`, `G3_CLEAR_SHARE_MIN_2V`, `DOCK_BAND_NEGATIVE_OF` / `DOCK_BAND_PIECES` |
| `sequence_trio_3v/preregistration.yaml` | R15's `PREREGISTERED` E1-E5 |
| `finals_census/prior_sec_3_4.yaml` | (b) `PRIOR_SEC_3_4`, under **its own descriptor** |

The prior gets its own file name and its own header because it is **not a prediction and not a
population**: it is a previous measurement's ANSWER, kept so the census can state what it overturned.
Nothing selects a movement from it, so it does not belong in `data/selection/populations.yaml`, and the
file says exactly that.

`tools/nvoice_preregistration.py` is the shared reader (49 statements, so no M008 opt-out is needed).
External data, so every read throws: a missing file, an empty one, a missing or unknown key, a wrong type,
a boolean where a number belongs, an empty string, a token the code does not implement, a schema or version
it does not implement. `tools/nvoice_preregistration_test.py` ships the reject fixture for each of those,
plus a check that all four live registrations load through the real tools' own key lists, plus the
falsifiers that matter: a registration stating a different band moves the verdict, and nothing else does.

### What deliberately stayed code, and why

Following the line `mine_quote_class` itself draws (its `IMPLEMENTED` table is code, its registered choices
are the file), and the one `tools/nvoice_rank.py` already states: a name every reader switches on, and that
the staged artefacts are KEYED by, can only drift if it is re-spelled in YAML.

1. **The C<=4 clearance boundary** (which the finding lists under `mine_register_frame_ranks.py:111-118`).
   It is not a prediction but the DEFINITION of the two classes every staged table is keyed by. It stays,
   and the defect it actually carried is fixed: `CLASS_SPARSE` / `CLASS_DENSE` were typed BESIDE the 4 and
   could have disagreed with it; both are now built from it.
2. **`mine_sequence_trio`'s `DEFINITIONS` and `VERDICT_RULE`** (only E1-E5 moved): those are the rules the
   code executes, and several are f-strings over its own constants, so a YAML copy would duplicate them.
3. **The sha256 pin.** `mine_quote_class` stamps its registration's digest into `result.yaml` and
   `provenance.json`. Doing that here would ADD a field to four staged artefacts, which is the one thing
   this change may not do. The pattern's load-bearing half -- the registration is READ, and one the tool
   does not implement is REFUSED -- is implemented in full; the digest is a staging decision for whoever
   next re-stages these topics, and there will be a re-stage anyway (below).

### (c) Shared vocabulary

- **The companion class has one home.** `CLASS_RUNNER` / `CLASS_PRINCIPAL` / `CLASS_SECONDARY` and, with
  them, sec 4.4's `principal_rank` rule move to `tools/nvoice_rank.py`, beside the rank vocabulary they
  belong with. `texture_grammar_roles` (which owned them as `KLASS_*`), `mine_sequence_trio` and
  `mine_companion_profile` now read that one home -- the last had also spelled `principal_rank`'s rule
  inline as a bare expression, so sec 4.4 could have been changed in one place and not the others while
  every staged table stayed keyed by the same three names. `texture_grammar_artic`, `texture_grammar_line`
  and the texture test import the tokens from the home rather than through `roles`.
- **The quantile has one implementation.** `mine_register_common.quantiles` is now a two-line CONTRACT over
  `texture_grammar_stats.quantiles`, which gained `places=None` for "unrounded". **The empty case is the
  one thing the two disagreed on, and the nan list is kept deliberately** rather than unified to the shared
  `None`: it is the weaker answer, but four M-tool callers already branch on their own emptiness
  (`... if values else [nan] * 3`) and the unguarded ones would begin ASSERTING where they now emit nan,
  which MOVES numbers in `data/mined/preludes/` -- a measurement change, not a tidy-up. It is now the last
  difference between the two, said so at the site, and it belongs to that slice's next re-stage. The fold
  was proved bit-identical to the deleted body over 28,000 comparisons (4,000 random samples x 7 quantile
  shapes, sizes 0/1/2/3/5/8/13/40/97, nan-aware).

### `census_nvoice_seats.py:123` -- the finding's one "possible live consequence" is REFUTED

The finding reads `SPUN_DEVICES`'s `migration` as "a device selector that matches nothing selects nothing,
silently". It is not a selector. The tuple is used at exactly one site, written into `census.yaml` as
`devices_sharing_the_spun_root_seat`, and nothing is ever filtered by it. `migration` is a real name from a
DIFFERENT vocabulary -- an engine break-plan event kind (`planner.break_grammar_vocabulary.EVENT_KINDS`),
which shares the spun root seat and has no corpus device label. The list is correct; that it mixes two
vocabularies is now stated in a comment at the site, which is the fix, and no value moved.

### Byte-neutrality, and how it was proved

**The committed artefacts are NOT the baseline, because the corpus moved underneath them.** They were
measured at stamp `2026-09-17T15:23:02`; the live `canonical.db` now stamps `2026-09-21T16:14:30`, and the
unchanged tools already reproduce different numbers from it (the corpus freeze, #0473, is still owed). The
baseline is therefore what the tools produce TODAY, unchanged, taken before any edit.

1. Ran every affected tool unchanged and snapshotted all 66 staged files.
2. Made the change.
3. **DELETED all 50 artefacts of the five re-runnable topics** and re-ran each tool, so a crashed tool
   could not pass on a stale file -- which is not hypothetical: the first attempt at this diff passed on
   stale files while `mine_texture_grammar` was in fact failing to import, and deleting first is what
   caught it.
4. For the three further tools the vocabulary fold reaches (`census_nvoice_seats`, `mine_b3_change_beat`,
   `mine_companion_profile`), took a separate baseline by restoring HEAD's `tools/` and running them, then
   restored the change and re-ran.
5. `diff -r` on both: **byte-identical, every file.** `data/mined/nvoice/` is untouched in this commit.

`nvoice_finals_census` is the one tool that could not be re-run (below), so its prior was proved instead by
loading the YAML and asserting equality with the deleted python literal, key for key AND in order.

### Left open, reported rather than parked

- **`tools/nvoice_finals_census.py` is DEAD ON MASTER**, pre-existing and unrelated to this change:
  `src/cadence/cadence_retrieval.py:289-291` made `tonic_pc` and `compasses` required keyword arguments and
  the tool at `:343-344` passes neither, so it raises `TypeError` before any measurement. Deciding what it
  should pass changes every number in `finals_census.yaml`, which is a re-stage and a measurement decision,
  not something a byte-neutral data move may do. Verified present at `master` by reading both files there.
- **`tools/mine_companion_profile.py`'s own `PREREGISTERED` (F1-F6), `DENSITY_BAND_PREL2FIG_C_P50` and
  `DENSITY_P50_FIG13_TOP_RUNNER` are the same shape** and are NOT converted. This finding's own inventory
  under (a) does not list them; the recipe above applies to them unchanged whenever that topic is re-staged.
- **Three pre-existing test failures**, present at HEAD with the tools untouched and untouched by this
  change: `texture_grammar_test.py::check_positions_are_heads_strong_beats_and_half_bar_window_starts`,
  `...::check_a_strong_beat_that_is_not_a_chord_window_start_never_enters_the_carry` and
  `mine_companion_profile_test.py::check_weak_slots_leave_out_strong_beats_and_window_starts`. All three
  encode the OLD half-bar / window-start behaviour of `src/theory/metre`, which moved under them; which
  reading is right is a measurement question in `src/`.
- The remaining (c) duplications this finding inventories and the prompt did not name (the device
  vocabulary's spellings, the backoff SE multiple and ALPHA, the prelude3 metre palette, the seven
  spellings of share places, `PITCH_CLASSES`) stand as the finding describes them.

Nothing here reaches composed output, so no Bob read is owed.

Commit: see the branch tip for `refactor(#0524)`.
