## 2026-09-23 (13:32) — Violin prelude plan: the cello post-mortem and the design, ten rulings owed

Operator: "study the recent cello preludes bwv1007-1012 work. there were many mistakes, false starts, wrong approaches and the result is mediocre. learn from that and devise a plan to implement the violin preludes based on bwv1001-1006."

# THE PLAN IS WRITTEN: docs/Tier3_Design/violin_prelude.md (design only, 10 rulings owed)

A ten-slice post-mortem (chronology, both halves of cello_prelude.md, the rules layer, the defect record, the code, the ear record with a fresh blind read, the violin corpus, shared infrastructure, the operator's principles), then three independent plans (method, architecture, ear), two critics (lesson compliance, feasibility against the repo), one synthesis, corrected by two things measured the same day on the cello rescue.

The cello's three root failures: the object was never settled before measuring; marginals where Bach holds a joint object, at every layer including the form; statistics as the target instead of the listener's sentence. Record: 8 days, 44 commits, 17 of 50 solo_line modules unreachable, ~19 blind Bob reads all NOT FIT, master still copying BWV 1007/1009.

Recommendations: family L (form + harmony from the seven bowed preludes 1006/1 + 1007-1012, idiom from the six violin running-line movements, instrument from violin.yaml); one sounding line with ranked implied voices; Stage 0 = the source audit and the committed sources the build reads as truth (ruled today); a crude piece WITH its frame (statement, return, summit by a run, cadence) in session one; law M011 "no code names an instrument"; a budget of four landed stages / five sessions.

Operator rulings taken today: the verified BWV 1001-1012 are committed to a repo path, and the build reads that path as the source of truth. Other sessions read the same DB: rebuild in the worktree, swap only at his moment.

Nothing built.
