# analysis / style

Style measures shared by Scarlatti's sonatas and our pieces -- the W4-03 STYLE SCORECARD
(`tools/scarlatti_style_scorecard.py`).

- `style_metrics.py` — the scorecard's measures of one keyboard piece (chord shares, cell entropy, restatement,
  figures per ten bars, hand gaps, line range and climax, leaps, repeated notes, ...), read from the notes alone
  (`analysis/pattern/pattern_points.py` onsets and the metre), so a sonata and one of ours are measured by one
  definition, each aimed at a fault a blind reader has named in our pieces.
