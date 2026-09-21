## 2026-09-21 (12:09) — 0521: Bach's own hand gap is mined, unread, and master already matches it -- W5's premise refuted

Went looking for the corpus ground under the ruling #0520 was waiting on, and found it had been in
the tree since S0.

`data/mined/inventions/register_frame.yaml` carries `gap_q` per movement -- the per-bar
`(upper - lower)` p10/p50/p90 of Bach's two hands. It is loaded and **read by nothing**.

| | p10 | p50 | p90 | within-piece spread |
|---|---|---|---|---|
| Bach, 15 two-part inventions | 10.8 | 18.0 | 25.1 | 13.9 |
| **master, 12 composed inventions** | **10.3** | **17.5** | **23.3** | **12.5** |
| entries seated from the register plan (#0520) | 13.4 | 21.0 | 29.3 | 15.1 |

Same basis both sides (`tools/probe_hand_gap.py`, shipped): bar -> MEAN midi per hand, close and
final cadence bar dropped, exactly as Bach's own mine drops them.

**So master already reproduces Bach's whole distribution to within a semitone at every quantile,
spread included -- and obeying the register plan moves every quantile 2-3 semitones wider.**

THREE THINGS THIS OVERTURNS.

(1) **#0466's premise.** "Nothing keeps the gap between the hands steady" asks for something Bach
does not do: his own gap swings ~14 semitones inside one piece (BWV 772 8.2 to 22.1, BWV 776 7.5
to 28.7), and ours swings 12.5. The lurch is not a defect against the corpus.

(2) **#0520's ruling.** Which rung the pair should take: neither. An octave lattice moves the gap
by twelve and the error being chased is three. I built the near rung to check -- it cost an L030
refusal (`invention C/1001`: "the joint pair solve was infeasible even at a full-octave follower
knot window" -- closing the hands crowds the two voices until the counterpoint cannot be solved),
reintroduced verbatim bars, and still did not reach master's spacing.

(3) **The recommendation on #0520's branch: do NOT merge as built.** It degrades a distribution
that already matches Bach. What it does buy -- 46 verbatim bars to 0 -- is real and belongs to the
seat LEDGER, not to the register plan; that half could be taken on its own.

AND THE ROOT, which is new: **the frame mines the JOINT fact and the DP places each voice from its
own MARGINAL.** `home`, `apex`, `opening`, `gather` are all per-voice; nothing relates the two.
Two marginals cannot reproduce a joint distribution, which is exactly why the fault-ranked grid
lands on Bach's `gap_q` by accident and the plan does not. Filed as **#0521**, with a falsifiable
target for the first time: reproduce `gap_q` within about a semitone, measured by the shipped
probe against the slice's own artefact.

What Bob hears as a gulf is therefore NOT the gap's distribution -- it is that our hands never
cross and never share compass, which is the LINES. He named it himself, twice, unprompted: "the
two hands are being written against a shared chord rather than against each other". That is W7's
and #0503's, not W5's.

Byte-inert: measurement, findings and docs only.
