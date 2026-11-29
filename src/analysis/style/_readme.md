# analysis / style

Style measures shared by Scarlatti's sonatas and our pieces -- the W4-03 STYLE SCORECARD
(`tools/research/scarlatti_style_scorecard.py`).

- `style_metrics.py` — the scorecard's measures of one keyboard piece (chord shares, cell entropy, restatement,
  figures per ten bars, hand gaps, line range and climax, leaps, repeated notes, ...), read from the notes alone
  (`analysis/pattern/pattern_points.py` onsets and the metre), so a sonata and one of ours are measured by one
  definition, each aimed at a fault a blind reader has named in our pieces.
- The TWO-TUNE detector (`docs/Tier3_Design/scarlatti_two_tunes.md`, T1): one hand playing two interleaved tunes.
  `two_tune_runs.py` finds the zigzag runs in a staff's line; `two_tune_topics.py` cuts them into what the ear hears
  as two tunes (notes alone in the hand, not a disguised trill, restatements joined, long enough for the spacing);
  `two_tune_rules.py` names the rule a segment is built by (arpeggio, pair sequence, pedal, chord + stepping, both
  step) and `two_tune_segments.py` cuts a piece where its rule changes; `two_tune_measures.py` gives the scorecard
  its three two-tune measures; `two_tune_params.py` reads a segment's PLAN PARAMETERS (T3: the row the plan
  `common.domain_two_tune.TwoTuneBar` and the fill `surface.two_tune_fill` read, rule by rule), so the planner draws
  Scarlatti's own choices. The study is `tools/research/scarlatti_two_tunes.py`.
