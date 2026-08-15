## 2026-08-06 (15:02) — Step 2 part 1: the mined genre length, the body/total split, and S5.3 pulled forward

Step 2 of `planner_authority_specs.md` lands in two parts. This is the first: everything
UPSTREAM of the model protocol change.

**S4.3b complete, and the mine has RUN.** `GENRE_BARS_RANGE`'s tuples -- invention (30,40),
prelude (30,40), fugue (44,52) -- were authored numbers nobody measured. 20 genres of 52
seen now carry an empirical CDF of PIECE bar counts from canonical.db. Inverse-CDF, not
mean-plus-jitter: a mean with randomness around it is a symmetric model laid over a skewed
distribution, which is R4b's exact objection.

Two independent confirmations the mine reads what it claims: exactly **92** movements carry
no bar numbers and were excluded, the figure S4.3b states; and the emitted corpus stamp
matches S4.3b's example derivation list character for character. `invention` came out at
**15**, below HULL_MIN_POPULATION and omitted -- which is the spec's own illustration of
the rule. Neither was aimed at.

**The mine STAGES.** Operator ruling: a corpus-wide mine stages into `data/mined/_corpus/`
exactly as a per-slice one does, and more so -- re-mining one slice moves the genres built
on it, re-mining this file moves the length of EVERY piece the engine produces. Promotion
to `data/grammars/genre_length.yaml` stays a deliberate manual copy.

**`FormalPlan` gains a REQUIRED `body_bars`.** `total_bars` is the BODY's at plan time and
the PIECE's after the close engine appends; `body_bars` is what the model DECLARED and is
never extended. Without the field, the body's length at the post-close gate would be
derived as `total_bars - len(close_bars)` and `assert_declared_total_matches_spans` would
read `total_bars == total_bars` -- a check that passes on every input including a wrong
one. Two construction sites, as predicted.

That invariant is written and DELIBERATELY UNWIRED: its only call site is S5.10 step 5,
which is step 3. An unwired checker is the check_l025 failure mode, so it must be wired
the moment the close engine lands. Its fixtures exercise the POST-close state, the only
state where either assertion bites, and one of them pins `len(close_bars)` rather than
`ClosePlan.span_bars` -- reading the length off the range the engine actually returned is
what stops the check agreeing with a draw the engine did not honour.

**S5.3 pulled forward from step 3**, because S4.3 step 2 calls `plan_close_length(
shape=load_close_shape())` and step 2 cannot compile without it. The build-order table now
records the dependency running backwards over exactly three modules. `close_statistics.py`
carries the 752-movement population gate as one table: every published figure asserted at
load, so a re-mine against a different population cannot silently change the close.

Two contradictions were found and stopped on rather than guessed, both ruled since: S4.7's
call site and its tautological second assertion (stale text from an earlier revision), and
S15's step-2 prediction, which was step 3's sitting in step 2's row.

Gate: 75 passed, 1 skipped; `lawcheck --new-only` exit 0; `validate.py` OK 272. Modules
measured, max 56 against the cap of 80.

STILL TO COME in step 2: `CompositionModel.body_bars` abstract, `resolve_total_bars`
deleted from the protocol and seven models, `_LENGTH_DEBT_MODELS`, the planner's new
order, `--bars` renarrowed, S4.6's coverage parameter, and the confirming compose --
now predicted as body-only, total == sum(span_bars over the walked chain).
