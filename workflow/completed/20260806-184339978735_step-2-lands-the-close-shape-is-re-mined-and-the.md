## 2026-08-06 (18:43) — Step 2 lands; the close shape is re-mined and the length fixtures go green

Step 2 of planner_authority (length is an output) is complete, and the close-length
half of step 3's artefact is mined, promoted and covered.

WHAT LANDED

* The `authored` assert and parameter are gone from `draw_debt_body_bars`. The
  authored route resolves through TWO tables -- GENRE_BARS_RANGE and
  _FORM_DEFAULT_BARS_RANGE -- and `_genre_length_bounds` already answers the
  question the assert re-asked, differently and wrongly, for every form-defaulted
  genre. The real "no third state" gate is that function's `assert form in
  _FORM_DEFAULT_MIN_BARS`, and it now carries both a reject and an accept fixture.

* M010: the four culled genres (fugue, chaconne, fortspinnung, fantaisie_canon) are
  deleted from GENRE_BARS_RANGE and GENRE_MIN_BARS. invention, prelude and minuet
  survive as enumerated debt (#0285). Test code no longer hard-codes a genre where
  the genre is an opaque label.

* Step 3's PURE half: close_context.py (the end-anchored bar-context resolver) and
  rhythm_plan_context.py (multiply then renormalise). Neither reads the close shape
  and neither has a call site; the close engine itself is deliberately not built.

* The close shape is re-mined against a recorded criterion (#0283). The retired
  752-movement population was never reproducible. 433 movements now: median 1 not 2,
  the ONE-bar close is the common case at 62.4% not a 42% minority, max 15 not 22.
  close_statistics.py, close_shape.py and close_length.py all restated.

* The "not a proportion" evidence was an ARTEFACT. close-as-share regressed on total
  bars puts the divisor on both sides; a shuffle null puts the observed -0.859 inside
  itself. The design conclusion stands, its stated reason did not. The kill is
  independence: rho -0.044, p 0.365.

MEASURED, NOT ASSUMED

The whole 7-genre roster composed at seed 1000. Six of seven produce music; canon
24 bars and invention 35 bars are byte-identical before and after every edit here,
which is what shows the length plumbing changed no behaviour. prelude (29 bars) and
sarabande (27 bars) went from "close shape not found" to composing. hornpipe still
cannot compose a bar -- 3/2 is in no metre table (#0286), unrelated to this work.

1000 draws off the promoted CDF reproduce the mine: median 1, share at 1 = 0.626
against 0.6236, mean 1.669 against 1.674.

TWO INSTRUMENT ERRORS, BOTH CAUGHT BY MEASURING

I read compose.py's exit code as a pass/fail signal and nearly escalated a false
contradiction. It is the FAULT COUNT, so a piece that failed early scores better
than one that produced music (#0287). Separately, close_statistics' gate compares
against figures recomputed from the file's rounded masses, not the mine's raw
sample -- the two differ in the fourth decimal and the raw ones fail the assert.
Both are now recorded in the modules themselves rather than in anyone's head.

NOT DONE

The Bob -> Chaz checkpoint has not been run. This commit is length plumbing, a data
promotion and fixtures; prelude and sarabande now produce music that has never been
auditioned, and that audition is a separate act.
