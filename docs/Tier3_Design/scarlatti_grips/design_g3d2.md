# G3d.2 -- the left hand's chord texture: triads by bass role, passage length, restruck chords

**CLOSED after C3 (2026-10-10, the operator agreeing):** C0-C3 are built (G3d.2a's triads by bass role and class
chain, G3d.2p's priced bass -- both stay). C4/C5 (re-struck chords) are SUPERSEDED by the phrase plan's P3
(`../scarlatti_phrase_design.md` S2.3), and G3d.2a's passage cap by its phrase boundaries; `build_log.md` § *G3d.2
CLOSED after C3*.

2026-10-10. The design of `design.md` B10 and ORCHESTRATOR RULING R-c (G3d's three measured LH shortfalls), in the
house style of `design.md`. Base: master `76f3cda96` (G3d complete, `grip: lockstep`), worktree
`serenda-wt\scarlatti-g3d2`, branch `s/scarlatti-g3d2`. Nothing in `src/`, `data/` or `tests/` was changed.

**Revised 2026-10-10 for the judge's findings** (verdict "sound with fixes", every number reproduced): Major 1 -- the
loader's key-set edit moves into C0 (S9); Major 2 -- the class chain is gated by the new cell's share and keeps each
class at its own chance-corrected persistence (S2.2); Major 3 -- the LH COST stays on P(shape | band), the role table
drives the TARGET only, with a stated sparse-cell rule (S2.2); Major 4 -- a loop guard at the bass line's selection
(S4.2); minors 1-6 (S0, S2.1, S3.3-3.4, S7, S8). Every Part 1 number was re-probed (`ABg-*` probes); S10 is restated.
**Revised again for the operator's rulings of 2026-10-10** (top): G-1 and G-2 confirmed; G-3 ruled "price them first",
so a new audible change, **G3d.2p** (S4.3), sits between G3d.2a and G3d.2b, measured by its own probes (`*P`).

**How it was measured.** Every number below comes from one of these scratch scripts (`output\build_scratch\`, never
committed; their printed outputs are copied into Appendix B, which is the record) or from the cited docs:

| Script | What it measures |
|---|---|
| `g3d2_corpus.py` | `scarlatti.db` (read-only), the 22 single-metre 3/8 sonatas, through the miner's own readers (`tools/research/mine_keyboard_texture._staff_onsets`, `analysis.keyboard_grips._grip_bar`, the expert labels): P(shape \| bass role, band); LH passages per R3 row; windows of a piece's chain length; both-hands co-onsets; LH bars that re-strike their bass / chord; one-pitch LH bars; class keeping by bass motion. Reproduces `grip_plan.yaml`'s `lower.rows` and `shape_by_band` exactly (asserted in its output) |
| `g3d2_keep.py` | per-class LH class persistence, its chance level and the chance-corrected keep (revision, Major 2) |
| `g3d2_rowfacts.py` | per R3 row (both hands): its passages and longest passage; per LH row its re-struck bars |
| `g3d2_density.py` | the planner's walk and four alternatives simulated on the four pieces' chain lengths against the corpus windows |
| `g3d2_probe_one.py`, `g3d2_probe_all.py` | **the probes**: each of the four pieces (C/1, G/2, Am/2, Dm/4, seeds as G3c/G3d) composed IN-PROCESS, one process per compose under `timeout 180` and the machine lock, with one option monkeypatched in (the tree is not edited); `D2-O0-off` (no patch) is byte-equal to the delivered `d:\downloads\serenda\scarlatti_g3d\` four (`.note`, `.lines`; checked) |
| `g3d2_report.py`, `g3d2_passages.py`, `g3d2_keepable.py`, `g3d2_moved.py`, `g3d2_rhcheck.py`, `g3d2_triadbars.py` | read the probes: counts, shapes, rare shapes, class keeping, moved line rows, warnings added/removed, rows moved (E011), triads by bar |
| `g3d2_alternation.py` | the literal-repeat exposure of a re-struck bass in the four's harmony (their `.trace`) |
| `m008.py` | statement counts by `workflow/tools/lawcheck/check_m008._statement_lines` |

**Why probes, not a written prediction alone** (`way_of_working.md` § *Process weight*): which triads a role-conditioned
target can strike depends on G3c's bass at each planned onset -- its role in the slot chord, its band, what the
member rule and the LH compass leave legal there, and what the DP then strikes against the RH. That cannot be read off
paper. The probes answer only that question, and they cost one compose (5 s) each; they are not a plan-mirror
re-implementation (each patches one function and runs the real engine).

---

## Operator rulings, 2026-10-10 (Appendix A has the questions as asked and the measurements behind them)

- **G-1 -- CONFIRMED: the passage cap on the LEFT hand only**, as R-c names it.
- **G-2 -- CONFIRMED: rate 0 for the two rows with no measured re-strike**, read explicitly as "none measured" (the
  loader marks `[0, 0]` so, with its own fixture); they re-strike nothing and draw no uniform.
- **G-3 -- the operator chose "price them first":** before G3d.2b, a separate audible change, **G3d.2p** (S4.3), makes
  `beat_bass` PRICE `beat_octaves` and `metric_parallels` -- as costs in its line search, never vetoes (warnings are
  costs in a generator) -- which moves every scarlatti LH line. **G3d.2b then keeps S11.4 item 2 unrestated: no new
  warning of any kind against its BEFORE (the G3d.2p tree)**, and Major 4's loop guard is still built. The build order
  is **G3d.2a -> G3d.2p -> G3d.2b** (S9).

## Settled here

- **Part 1:** the LH TARGET drawn from **P(shape | bass role, band)** over the onset's legal shapes (option (a) with
  (b)'s renormalisation; a role x band cell under 10 grips reads its band row), the LH COST kept on today's
  P(shape | band), and a **gated class chain** (the target keeps the previous target's class at that class's
  chance-corrected persistence, only on a shape holding >= 5% of the new cell). Decisive, on the four: triads
  **1 of 182 (D2) -> 7 ((b) alone) -> 23 ((a)) -> 23 ((a)+(b), revised)**; with Part 2's cap **20 of 151 (13.2%)**,
  per piece 17 / 12 / 21 / 7% (Scarlatti 16.0% of his built-shape LH grips, 140 / 877); rare shapes struck (under 5%
  of their role x band cell) **1** (today 8; the first draft's ungated chain 6); no candidate newly dropped, no forced
  "none".
- **Part 2:** a **passage-length cap at the drawn row's own longest measured passage**, LH (G-1). Today's walk writes a
  passage longer than its sonata ever wrote in 34% of 57-bar pieces (simulated up to the whole 57-bar chain; the
  corpus's longest passage in any sonata is 21); the cap keeps the bulk of the passage-length distribution (1 bar
  39.7% vs the corpus's 39.9%) and the row's density (median share bias -0.016). Dm/4's LH 101 -> 66 planned, 88 -> 57
  struck; both-hands onsets 12 -> 3.
- **Both hands need no term of their own:** in the corpus they co-grip at the rate independence predicts (observed /
  expected **0.97**; P(RH grip | LH grip) 0.263 vs 0.288 | LH plain); the cap alone takes Dm/4 from 12 to 3.
- **Part 3:** a per-bar **RESTRIKE** flag (B10's "HOLD", renamed: *held* is taken by design.md S1.4's held tone),
  drawn in the planner at the drawn row's own measured rate, read by `beat_bass` as a ranking preference on the bar's
  later pulses, with a loop guard at the line's selection; the gated chain makes the restruck bass carry a repeated
  chord. No structural wall (S4.1); it is its own change, G3d.2b, after G3d.2a.
- **G3d.2p (G-3):** the bass line search becomes an exact least-warning search -- the checker's own pair finders
  (`find_pair_beat_octaves`, `find_pair_metric_parallels`) price each bass note against the lead, a backward pass over
  the reach graph with a two-note state finds the least total, and today's preference order picks among the
  least-warning lines. Measured on the four: warnings 12 / 15 / 20 / 13 -> **2 / 9 / 4 / 7** (every priced kind inside
  a span gone; 3 warnings of unpriced kinds or at a cadence seam appear, listed in S10.2p); LH line onsets moved 26 /
  9 / 52 / 47; RH lines and cadence stamps untouched.
- **Three audible changes**, in this order: **G3d.2a** (Parts 1 + 2: grip rows only, every line byte-identical),
  **G3d.2p** (the pricing: moves LH line notes), **G3d.2b** (Part 3: moves LH line notes; no new warning against
  G3d.2p), each with its written prediction (S10), its confirming compose and its Bob.

---

## 0. Verdict

1. **Triads (Part 1).** D2 failed at a wall it could not see: `shape_by_band` mixes the shapes Scarlatti strikes on
   every bass role, but each close triad is legal on ONE role (5/3 on the root, 6/3 on the third, 6/4 on the fifth --
   the member rule, R-c). On the four, 51% of the planned LH onsets stand on a root (corpus 46.7%), so a 6/3 or 6/4
   target drawn from the band (the band 48-54 holds 25 of its 26 triads as 6/3 or 6/4) is illegal there. Drawing the
   TARGET from the role's own row puts each role's triads where they are legal (the third-role bass at 48-54 takes a
   6/3 27% of the time, the fifth-role bass at 55-59 a 5/3 or 6/4 64%); restricted to the legal shapes, every target
   is strikable (triad targets struck 20 of 20 with the cap). The COST stays P(shape | band), so no candidate that is
   legal today is dropped by a thin role cell. The gated chain keeps classes only where Scarlatti's own cell admits
   the kept shape. **The per-piece spread is wide:** triads 17 / 12 / 21 / 7% under G3d.2a, 17 / 12 / 24 / 11% under
   G3d.2p and 17 / 18 / 5 / 10% under G3d.2b (pooled 13.2% / 15.3% / 12.0%): the share depends on where the bass sits
   (role, band, compass) and on the chain.
2. **Density (Part 2).** A row's stay is its sonata's long-run mean; on a 41-61-bar chain the geometric walk's tail
   writes passages its sonata never wrote. The cap bounds each passage at the drawn sonata's own longest (a mined
   number per row). Dm/4's LH passage over chain bars 33-35 + 37-64 (bar 36 is off the chain) ends after 18 chain bars,
   at bar 51; Bob's "chordal hammering" at 57-60 loses its left hand.
3. **Restruck chords (Part 3).** Scarlatti re-strikes his LH bass through the bar in 52.3% of the LH grip bars that
   strike two or more chords (64.2% under one harmony), a per-sonata habit (median 0.70, quartiles 0.08 / 0.85). The
   bass re-strikes only inside a chord bar, never across one -- so the one-pitch drum Bob named in G1 (every bar, the
   whole piece) is not rebuilt: one-pitch LH bars become 0 / 6 / 7 / 1 of 38 / 56 / 56 / 50 multi-note bars (corpus
   13.3% of LH bars; 40.6% of LH grip bars, 5.0% of plain ones).
4. **What does not move.** G3d.2a: every line row in the four; every RH grip but one (Dm/4 bar 59, a grip the LH grip
   used to block); the LH grip ONSETS of C/1, G/2, Am/2. G3d.2p: every RH line row, every cadence stamp, every gait
   genre; it moves LH line notes in the bars S10.2p lists. G3d.2b: the RH line, every cadence stamp, every LH line note
   before the first re-struck pulse of its span, C/1 entire.
5. **Walls found, recorded, not attempted:** (i) the LH compass 65 admits no close triad over a bass >= 59, where 51%
   of Scarlatti's LH triads stand (71 / 140) and 23% of the four's planned LH onsets (48 / 211) -- G3c's register;
   (ii) G3c's arpeggiating bass changes chord role every onset, so the previous grip's class is legal at the next onset
   in only 59% of consecutive LH grip pairs (73% with re-strikes) against Scarlatti's 79% kept -- class keeping is
   capped there by the line, not the draw.

---

## 1. The corpus facts (3/8, `scarlatti.db`; `g3d2_corpus.py`, `g3d2_rowfacts.py`, `g3d2_keep.py`)

### 1.1 The LH shape by bass role and band (every lockstep LH grip of the 22 sonatas, the population of `shape_by_band`)

Bass role at every LH eligible onset: root 59.2%, third 25.4%, fifth 6.7%, seventh 2.4%, other 6.3% (n 4,033). At LH
GRIP onsets: root 46.7%, third 34.2%, fifth 9.5%, seventh 2.8%, other 6.8% (n 1,034) -- chords lean to inversions
(W1-02 a: 53.7% root position). P(shape | role, band), built shapes only (each cell's n, then its shares):

| role \ band | <48 | 48-54 | 55-59 | >=60 |
|---|---|---|---|---|
| root | 138: 8ve 98%, 5th 2% | 71: 8ve 49%, 5th 28%, 3rd 11%, 6/4 10%, 5/3 1% | 70: 3rd 47%, 5th 26%, 5/3 14%, 6/4 7%, 6th 4%, 8ve 1% | 156: 3rd 62%, 5th 17%, 5/3 16%, 6/4 4%, 6th 1% |
| third | 50: 8ve 90%, 6th 8%, 6/3 2% | 45: 6th 31%, 8ve 27%, 6/3 27%, 3rd 13%, 5th 2% | 81: 3rd 53%, 6th 27%, 6/3 19%, 8ve 1% | 135: 3rd 70%, 6/3 16%, 5/3 8%, 6th 5% |
| fifth | **7**: 8ve 100% | 13: 6/4 46%, 8ve 38%, 6th 15% | 19: 3rd 37%, 5/3 32%, 6/4 32% | 20: 3rd 55%, 6/4 30%, 6th 15% |
| seventh | **2**: 8ve | **0** | **1**: 8ve | **1**: 6th |
| other | 13: 8ve 100% | 12: 3rd 58%, 8ve 42% | **9**: 3rd 100% | 34: 3rd 100% |

(bold: under the sparse-cell size 10, S2.2.) Summed over roles the table is `shape_by_band` exactly (the script
asserts it). Triads by role: root 55 (5/3 36, 6/4 19 -- the 6/4s are cadential 6/4s the experts label V(64), whose
upper tones are not V's members, so the member rule never builds them), third 61 (6/3 50, 5/3 11), fifth 24 (6/4 18,
5/3 6). Built-shape mix: 3rd 39.8%, 8ve 29.9%, 5th 7.9%, 6th 6.5%, 5/3 6.0%, 6/3 5.7%, 6/4 4.2% -- **triads 16.0%**
(140 / 877; W1-02's "3+ 21%" also counts the other three- and four-note shapes, which nothing builds). **71 of the 140
triads stand on a bass >= 60.**

### 1.2 LH passages, per R3 row (the 18 rows of `grip_plan.yaml`, re-derived and matched)

Passages on the chain (chain bars): 130, median 2.5, mean 4.07, single-bar 36%, P90 9.2, P95 14, **max 21**. Chain
length and a row's mean passage correlate 0.54. Each row's longest passage (the order of `lower.rows`): **6, 11, 7, 4,
4, 6, 3, 2, 7, 19, 5, 15, 9, 11, 14, 9, 18, 21**; passages per row 2-16 (five rows have only 2-3). The C/1 and Dm/4
row `[178, 58, 52, 120, 7]` (stay 0.90, enter 0.06) wrote passages 7, 18, 4, 3, 5, 18, 4; over any 57 consecutive
chain bars of its sonata its grip-bar share never exceeds 0.47 and its longest passage 18.

### 1.3 Both hands at one onset

Common eligible onsets (LH eligible, RH eligible and hand-safe), 22 sonatas: both gripped **89 / 1,314 = 6.8%**;
expected under per-sonata independence 91.3 (6.9%), **observed / expected 0.97**. P(RH grip | LH grip) 0.263, P(RH
grip | LH plain) 0.288. (S6.2's "2.8% of common 8th-grid onsets" is another population, bE's; this one is the
grip plan's.)

### 1.4 Re-struck LH chords

- LH grip bars (on the chain) striking >= 2 grips: **287; the bass is one pitch through the bar in 150 (52.3%)**, the
  whole chord repeats in 115 (40.1%). Under one expert label (151 bars): bass 64.2%, chord 58.3%.
- Consecutive grips WITHIN a bar: bass holds 55.7%, chord repeats 47.8% (n 492); ACROSS a bar line inside a passage:
  21.0% / 11.4% (n 405). Given the bass re-struck, the chord repeats 86% (47.8 / 55.7): the re-strike is a bar's.
- **A sonata's habit:** per R3 row with >= 5 such bars, the re-struck share has median 0.70, quartiles [0.077, 0.846],
  range 0-1. Per row `[bars with >= 2 grips, bass one pitch]`, in `lower.rows` order: [0,0] [20,14] [7,0] [4,0] [11,1]
  [3,0] [4,0] [0,0] [13,11] [28,27] [13,0] [28,3] [9,9] [33,25] [47,35] [24,22] **[17,1]** (C/1, Dm/4) [26,2]; the
  G/2 and Am/2 row `[130, 57, 44, 73, 13]` is **[33,25]**.
- One-pitch LH bars (>= 2 LH onsets): 13.3% (228 / 1,710) -- **40.6% of LH grip bars, 5.0% of plain bars**.

### 1.5 LH class persistence per class (revision, Major 2; `g3d2_keep.py`)

Consecutive eligible grips both of a BUILT shape (the population a target chain can produce; 657 pairs): kept 88.7%,
chance (sum of the second grips' class shares squared) 28.9%, chance-corrected 84.2%. Per class, P(kept | c), the
chance level p_c (the class's share of second grips) and **k_c = (P(kept | c) - p_c) / (1 - p_c)**:

| class | n | P(kept \| c) | p_c | k_c |
|---|---|---|---|---|
| third | 255 | 0.929 | 0.400 | **0.882** |
| octave | 210 | 0.967 | 0.311 | **0.952** |
| triad | 106 | 0.736 | 0.149 | **0.690** |
| fifth | 45 | 0.689 | 0.075 | **0.664** |
| sixth | 41 | 0.829 | 0.065 | **0.817** |

Over every pair (`class_kept`, 849, "other" shapes included): 79.2% kept, 22.0% chance, 73.3% corrected (the judge's
figures). The built-shape population is the chain's; on it persistence runs from fifth 0.66 to octave 0.95. Under a
chain that keeps with k_c and otherwise draws afresh, P(same class) = k_c + (1 - k_c) P(c | cell) -- the measured
persistence, not the pooled observed keep applied twice.

- LH class kept between consecutive eligible grips by bass motion: 82.8% when the bass is re-struck (289 / 349), 76.6%
  when it moves (383 / 500); 79.2% in all (672 / 849, `class_kept`).

---

## 2. Part 1 -- LH triads by bass role

### 2.1 The options, measured on the four (`g3d2_report.py`; all at today's density unless marked)

At the four's 211 planned LH onsets the bass is root 108 (51%), third 64 (30%), fifth 37 (18%), other 2; a close
triad is legal at 116 (55%). "Rare" = a struck shape holding under 5% of its role x band cell (1.1).

| Option | Triads struck | LH shape mix struck (pooled %) | Class kept | Rare | Notes |
|---|---|---|---|---|---|
| D2 today (P(shape \| band)) | **1 / 182 (0.5%)** | 8ve 44, 3rd 43, 6th 9, 5th 3, 5/3 1 | 52% (67/130) | 8 | targets struck 122 / 211 |
| (b) P(shape \| band) over the legal shapes | 7 (3.8%) | 8ve 43, 3rd 39, 6th 9, 5th 5, triads 4 | 47% | -- | |
| (a) P(shape \| role, band), target over all shapes, role cost | 23 (12.6%) | 8ve 40, 3rd 34, 5th 9, 6/3 5, 6th 5, 6/4 5, 5/3 3 | 39% | -- | triad targets struck 23 of 47 |
| (a) + (b), role cost | 23 (12.6%) | 8ve 40, 3rd 32, 5th 9, 6th 5, 6/4 5, 6/3 4, 5/3 3 | 39% | -- | 23 of 25 |
| first draft: (a)+(b)+ungated chain at pooled 0.79, role cost (`ABk`) | 31 (17.0%) | 8ve 40, 3rd 32, 5th 7, 5/3 7, 6/4 6, 6/3 4, 6th 4 | 51% | -- | Major 2 / 3 |
| first draft, with the cap (`ABk-O2L-off`) | 28 / 151 (18.5%) | 8ve 36, 3rd 35, 5/3 7, 5th 7, 6/4 6, 6/3 5, 6th 3 | 52% | **6** | 10 legal candidates dropped by a role cost |
| first draft, + re-strikes (`ABk-O2L-onx`) | 21 / 158 (13.3%) | -- | 65% | **11** | Am/2 b37 open fifth A2+E3 x3 |
| **revised: role TARGET (sparse rule), band COST, gated chain at k_c (`ABg-O0-off`)** | **23 (12.6%)** | 8ve 44, 3rd 35, 5th 6, 6/4 5, 5/3 4, 6/3 3, 6th 3 | 49% (64/130) | **2** | 0 new drops |
| **revised, with the cap (`ABg-O2L-off`) = G3d.2a** | **20 / 151 (13.2%)** | 8ve 42, 3rd 36, 5th 6, 5/3 5, 6/4 5, 6/3 4, 6th 3 | 50% (53/105) | **1** | 0 new drops |
| revised, + re-strikes, unpriced bass (`ABg-O2L-ong`) | 16 / 158 (10.1%) | 8ve 42, 3rd 35, 5th 8, 5/3 5, 6th 4, 6/3 3, 6/4 3 | 64% (74/115) | 1 | guard re-ranked 0 |
| **revised, priced bass = G3d.2p (`ABg-O2L-offP`)** | **23 / 150 (15.3%)** | 3rd 39, 8ve 37, 5th 7, 6/4 6, 5/3 5, 6/3 4, 6th 2 | 54% (56/103) | **1** | S4.3 |
| **revised, priced bass + re-strikes = G3d.2b (`ABg-O2L-ongP`)** | **19 / 158 (12.0%)** | 3rd 38, 8ve 38, 5th 9, 5/3 6, 6/4 4, 6th 3, 6/3 3 | 68% (77/114) | **1** | S10.2 |
| a per-PASSAGE u (A / AB with one u per passage) | 26-28 (17-19%) | -- | **28-31%** | -- | refuted: one u over an arpeggiating bass maps to a different shape at every role |

Scarlatti: triads 16.0% of built shapes; class kept 79.2%. Line rows moved: 0 under every option without re-strikes;
the warning lists equal G3c's (12 / 15 / 20 / 13) under every option without re-strikes.

**Why (b) alone fails.** It renormalises the BAND's mass, and at 48-54 the band's triads are 6/3 and 6/4 (third and
fifth roles) while half the onsets are roots; over a root's legal set {8ve, 3rd, 5th, 5/3} the band leaves 5/3 1 of
100 counts. **Why (a) is decisive:** the role's own row puts its triads where they are legal. **Why add (b):** under (a)
alone an illegal target (a 6/4 on a root, a cadential 6/4) yields to the cheapest survivor -- the mode -- which is D2's
failure again (23 of 47 triad targets struck); renormalised, every target is a legal shape and is struck unless it
loses on W or U.

**What the revision changed, and why the first draft over-counted.** The first draft's chain kept the previous class
wherever it was LEGAL, at the pooled observed 0.79 for every class: it struck shapes Scarlatti almost never writes at
the new bass (rare shapes 6 under G3d.2a, 11 under G3d.2b -- 5/3 over a root at 48-54 four times, corpus 1 in 71;
6/3 over a third below 48, corpus 1 in 50; Am/2 bar 37's open fifth A2+E3 three times, corpus 2% of root < 48), and
its role COST made thin cells drops (10 legal candidates dropped on the four; the empty seventh x 48-54 cell prices
every candidate infinite). Gating the keep by the new cell's share (>= 5%) and the per-class k_c removes the rare
shapes (6 -> 1, 11 -> 1; the one left is Dm/4 bar 30's fifth over a root below 48, a TARGET the role row drew at its
2% share -- his own rate, not the chain's); the band cost drops nothing. The triads the first draft added through the
chain were mostly such rare shapes, so the pooled triad share falls from 18.5% to 13.2% (G3d.2a), under Scarlatti's
16.0% -- the price of not writing what he does not write.

**Class keeping.** G3c's bass ARPEGGIATES (it moves a third 43.8% of the time vs Scarlatti's 15.8%, W1-09): the role
changes at every onset, and with it the legal set. Measured (`g3d2_keepable.py`), the previous grip's class is legal
at the next onset in 59% of pairs (73% with Part 3's re-strikes) -- the ceiling. The gated chain keeps 50% (G3d.2a)
and 64% (G3d.2b); on the two re-striking pieces 73% / 84% (G/2, Am/2), the corpus's 79-83%.

### 2.2 The design

**Data (mined, `grip_plan.yaml`, new keys under `metres.3/8.lower`, appended after `shape_by_band`):**

```yaml
      shape_by_role_band:            # P(shape | bass role, band): every lockstep LH grip, role from the expert label
        root:  {<48: {octave: 135, third: 0, fifth: 3, sixth: 0, triad_53: 0, triad_63: 0, triad_64: 0}, 48-54: {...},
                55-59: {...}, '>=60': {...}}
        third: {...}
        fifth: {...}
        seventh: {...}
        other: {...}
      class_keep:                    # per class, consecutive built-shape grips: pairs from it, kept, pairs into it
        octave: {n: 210, kept: 203, into: ...}
        third: {...}
        fifth: {...}
        sixth: {...}
        triad: {...}
```

(`shape_by_role_band`: exact keys `common.grip_classes.ROLES` x `BANDS` x `LOWER_SHAPES`, the counts of 1.1;
`class_keep`: the classes of `lower_class`, n / kept / into of 1.5, so k_c is computed, never stored.)

**Miner.** `analysis/keyboard_grips.py` (51 -> ~54): `HandGrips` gains `roles: tuple[str, ...]` aligned with
`contexts` -- for the lower staff the bass's role, `analysis.keyboard_grips_shape.line_role(pc=bass % 12,
label=_label_at(...))`, the one role reading (`common.grip_classes.chord_role`, L017) the upper staff already uses;
`staff_grips` 11 -> ~12; the built-shape class pairs beside `class_pairs`. `analysis/keyboard_grips_table.py`
(32 -> ~42): `_lower` writes `shape_by_role_band` and `class_keep`. `tools/research/mine_keyboard_texture.py` (74) untouched.

**Loader** -- see S7 (the key-set edit is C0's).

**Style carrier.** `common/domain_grip_plan.py` (53 -> ~66): `GripStyle` KEEPS `shape_by_band` (the cost; `share`
unchanged) and ADDS `shape_by_role_band: tuple[tuple[str, str, str, int], ...]` and `class_keep: tuple[tuple[str,
float], ...]` (k_c per class, computed at load). `GripStyle.target(band, u)` becomes

```python
SPARSE_CELL: int = 10      # a role x band cell with fewer grips than this reads its band row (stated, measured below)
KEEP_FLOOR: float = 0.05   # the chain keeps a class only on a shape holding at least this share of the new cell

def lower_cell(self, *, role: str, band: str) -> dict[str, int]:
    """The counts the LH TARGET is drawn from: the role x band row of shape_by_role_band when it holds at least
    SPARSE_CELL grips, else the band row of shape_by_band (the same grips, pooled over roles)."""

def lower_target(self, *, role: str, band: str, u: float, legal: tuple[str, ...]) -> str:
    """The LH TARGET shape (D2 restated, G3d.2): the first of *legal* (LOWER_SHAPES order) whose integer cumulative
    count in lower_cell(role, band), restricted to *legal*, exceeds u * their total; "" when no legal shape is measured
    in that cell -- then nothing is targeted and every candidate keeps its BAND cost (no candidate is dropped and no
    "none" is forced by an empty or thin role cell)."""
```

*The sparse-cell rule, stated:* below 10 grips one grip moves a cell's share by more than 10 points, and the cells
under 10 are exactly the ones G3c's bass rarely reaches (fifth < 48, every seventh cell, other 55-59: bold in 1.1);
the band row is the same grips pooled over roles, the table S11 already used. On the four the rule decided 4 of 211
targets under G3d.2a (target sources `band` 4, `role` 172 -- including the kept ones; `g3d2_report_rev.txt`).

**Plan.** `GripPlan` gains `lower_keep: tuple[tuple[float, ...], ...]` -- one uniform per LH grip onset, aligned with
`lower` and `lower_u`, drawn on **salt 947** in bar and index order (A005); `grips_fit` refuses a misaligned or
out-of-range `lower_keep` (10 -> ~12). The D2 uniforms (`lower_u`, salt 937) are unchanged.

**Surface.**
- `surface/surface_grip_candidates.py` (63 -> ~61; `candidates` 26 -> ~24, `_style` 9 -> ~8): the LH style stays
  `-log P(shape | band)`; only the target logic moves OUT (no `target` argument; `Candidate.target` defaults False).
  So the candidate SET is today's, bit for bit (no new `unmeasured` drop).
- New **`surface/surface_grip_target.py`** (~32): `with_lower_targets(*, scene, options, style) -> Options` walks the
  LH planned onsets in time order and marks each onset's target among its survivors (`style 0.0, target True` by
  `dataclasses.replace`):
  1. the role (`line_role(pc=bass % 12, slot)`) and band; `cell = style.lower_cell(role, band)`;
  2. **the gated chain:** when the previous LH line note was a planned LH onset of the same span with a non-empty
     target of class c, and `keep < k_c`, and a survivor of class c holds >= `KEEP_FLOOR` of `cell`, the target is
     that survivor (the previous shape itself when it qualifies; a triad class has at most one legal shape on a bass,
     by the member rule);
  3. else `style.lower_target(role, band, u, legal)`.
  Deterministic in the plan's uniforms (A005); path-independent (it reads targets, never the search's choices), so
  the DP is unchanged.
- `surface/surface_grip.py` (36 -> ~37; `lockstep_grips` 16 -> 17): one call between `candidates` and `search_grips`.
- `surface/surface_grip_context.py` (51 -> ~52): `Planned.keep` (None for the RH) from `lower_keep[b][j]`.
- `surface/surface_grip_search.py` (**76/80**) untouched: a target's whole style cost is 0, its class relation
  included (B8b's deviation 1), exactly as today.
- Trace `L2g`: the LH part gains `targets <t> (chain-kept <k>, band-row <s>)`.

**Not addressed.** The >= 60 band (S0.5 (i)); RH triads; the LH three-note chords that are not close triads (doubled or
spread, 157 grips, S2.8).

---

## 3. Part 2 -- LH density

### 3.1 The options, simulated against the corpus (`g3d2_density.py`; 600 walks per row, rows uniform, D1's
conditioning on >= 1 grip)

Reference: the corpus's own stretches of a piece's chain length -- a row drawn uniformly, then a window of W
consecutive chain bars of its sonata. W = 57 (Dm/4's chain; 41 and 61 agree, Appendix B):

| | grip-bar share median [Q1, Q3; P95] | P(share >= 0.70) | longest passage median [P95; max] | P(longest >= 20) | a passage over its row's longest | share bias (median, range) |
|---|---|---|---|---|---|---|
| **corpus windows** | 0.316 [0.175, 0.526; 0.625] | 1.6% | 7 [19; 21] | 1.4% | -- | -- |
| O0 today (Markov stay/enter) | 0.316 [0.193, 0.509; 0.684] | 4.8% | 7 [20; **57**] | 5.1% | **33.6%** | -0.001 |
| O1 walk redrawn while a passage exceeds the row's longest | 0.263 [0.140, 0.456; 0.632] | 1.5% | 5 [14; 21] | 0.2% | 0 | **-0.049** [-0.112, +0.001] |
| **O2 a passage capped at the row's longest** | 0.281 [0.175, 0.491; 0.667] | 2.6% | 6 [15; 21] | 0.5% | 0 | -0.016 [-0.057, +0.022] |
| O3 stay scaled by piece chain / sonata chain (enter re-solved) | 0.316 [0.193, 0.474; 0.684] | 4.4% | 5 [18; 53] | 3.6% | 26.8% | -0.001 |
| O4 semi-Markov: passage lengths drawn from the row's own | 0.298 [0.175, 0.509; 0.684] | 3.7% | 6 [18; 21] | 1.1% | 0 | -0.003 |

Every passage (truncated at the window edge), lengths 1 / 2 / 3-5 / 6-10 / >10: corpus 39.9 / 15.5 / 28.3 / 8.9 / 7.4%;
O0 39.5 / 17.8 / 24.7 / 12.6 / 5.3 (max 55); **O2 39.7 / 17.6 / 26.7 / 12.0 / 4.1 (max 21)**; O4 35.9 / 19.5 / 26.6 /
12.1 / 5.8; O3 51.2 / ... (it shortens every passage).

**Choice: O2.** The fault is the tail only -- O0's bulk already matches the corpus -- and O2 removes exactly the tail
(no passage longer than its sonata wrote), keeps O0's bulk, biases the density least of the bounded options but O4,
and is ADDITIVE (one condition on today's walk; the uniform is drawn as before, so a walk is unchanged until a cap
fires). O4 is as faithful but replaces the stay draw (not additive) and needs every row's passage list; O1 thins the
density 5 points; O3 is refuted (the cross-sonata correlation 0.54 does not make a long sonata's 57-bar stretch short).
For the C/1 and Dm/4 row on 57 bars: O0 longest P90 25, max 57; O2 longest <= 18, share P95 0.596.

**Why a row's longest is an acceptable bound though five rows hold only 2-3 passages (minor 2).** A sample maximum
is the generous end of what the sonata wrote -- the bound can only be LOW for a row that happened to write few
passages, and then it trims only that row's tail: it never lengthens a passage, never raises the density (median bias
-0.016) and never prevents an entry (D1 binds unchanged). The five rows with 2-3 passages (longest 4, 4, 3, 7, 9) are
also the sparsest rows (enter 0.02-0.08), whose walks rarely reach their bound: the share of their simulated walks
the cap shortens is part of O2's 0-tail row above. A per-row bound is the faithful one (the rows are one sonata's
habit each, R3); a pooled bound (21) would leave the C/1 / Dm/4 row its 25-57-bar tail.

### 3.2 Both hands

Independent in the corpus (1.3). On the four (probes): both-hands onsets 3 / 1 / 2 / **12** today -> 3 / 1 / 2 / **3**
under the cap (S11.3's 0-5). No term of its own.

### 3.3 On the four (probe `D2-O2L-off`)

The cap fires on **Dm/4 only**: its LH passage on the chain bars 33-35 and 37-64 (bar 36 is off the LH chain, so the
state carries across it; 31 chain bars, 75 onsets) stops after 18 chain bars, at bar 51 (33-35 + 37-51, 40 onsets);
the walk does not re-enter. C/1, G/2, Am/2 compose byte-identical `.note` files. Dm/4: LH planned 101 -> **66**, struck
88 -> **57** (31.5% of its 181 LH notes; Scarlatti's per-sonata LH chord share of onsets: median 16.1% [5.6, 30.2], max
58.2%, W1-02 g); RH planned 23 (unchanged), struck 19 -> 20 (bar 59: the RH grip the LH grip tone B♭3 used to block,
R-a's one GRIP `key`). The RH cap (G-1) measured: it would cut Dm/4's RH 23 -> 8 planned (its row `[35, 4, 3, 31, 1]`
wrote ONE passage, of 4 bars); RH rows hold 1-11 passages each, so a row's longest is a noisy bound there.

### 3.4 The design

**Data:** `lower.rows_longest: [6, 11, 7, 4, 4, 6, 3, 2, 7, 19, 5, 15, 9, 11, 14, 9, 18, 21]` -- aligned with
`lower.rows`, each the row's longest passage on the chain (`analysis.keyboard_grips_chain.passages`, the miner's and
the planner's one chain, L017). Miner: `keyboard_grips_chain.py` (31 -> ~40) gains `longest(hand, chorded) -> int`;
`keyboard_grips_table._hand` (5 -> ~9) writes the aligned list, sorted with the rows (rows are distinct; asserted, S7).

**Planner** (`planner/grip_plan.py` 72 -> ~76):
- `draw_grip_plan` (14 -> ~17): the row is drawn as `i = rng.choice(range(len(hand.rows)))`, `row = hand.rows[i]` --
  the same draw from the same stream (`choice` consumes one `_randbelow(len)` either way) -- so the LH walk receives
  `longest = texture.rows_longest[i]`; the RH walk receives none (G-1).
- `_walk` (21 -> ~23): a `run` of consecutive chain grip bars; the stay/enter test becomes `rng.random() < p and run <
  longest` (the uniform drawn first, so the stream is today's until a cap fires); `run` updated per chain bar.
- D1 is unchanged and still binds (a cap ends a passage, it never prevents the first entry).
- `GripHabit` gains `longest: int | None` and `capped: int` (traced). `L1 Grips` LH: `... , longest 18 (capped 1x)`.

---

## 4. Part 3 -- restruck LH chords (G3d.2b; it moves the LH line)

### 4.1 Analysis before design

1. **Bob's one-pitch drum (G1).** The gait ranked the ROOT first on every beat of every bar: every bar one pitch, the
   whole piece (G1's Bob: "a one-pitch drum bass"). G3 added `prefer_motion` (the bar's first pulse prefers the root,
   every later pulse a pitch other than the one before), and G3c has 0 one-pitch LH bars. Scarlatti: 13.3% -- and they
   live in his CHORD bars (40.6%) far more than in plain ones (5.0%). A re-strike drawn only on LH grip bars with >= 2
   planned grips, at the drawn sonata's own rate, rebuilds the corpus's distribution, not the drum: on the four 0 / 6 /
   7 / 1 one-pitch bars of 38 / 56 / 56 / 50 (pooled 7%; the re-striking row's pieces 11-12.5%). The downbeat keeps
   G3c's root-and-motion preference, so no pitch is re-struck ACROSS a bar line by this change (Scarlatti 21% there
   inside a passage -- not built).
2. **`literal_repeat` (ERROR).** The checker reads LINES (`voice_lines`; design.md S4.2), so grip tones never enter
   it. A re-struck bar is three equal (pitch, 8th) symbols: period 1, a pedal, exempt (`repetition_scan.
   _MIN_PERIOD_EVENTS`). Two re-struck bars alternating two chords (x x x y y y ...) are a TWO-pitch cell, which the
   hard gate calls a loop only when one run drones 3 bars (`repetition._one_cell_drones`, #0158): period 6 x 3 copies
   = 18 events = **6 bars**. A cell mixing a re-struck bar and a moving bar is a three-pitch FIGURE, an error at 3
   copies -- also 6 bars of an identical harmony pattern. **The bass search already guards part of this at its
   selection pass** (corrected by the judge, Major 4): `_gait_bass_line`'s final pass holds the whole line, and
   `_swept` (`gait_bass.py:230`) ranks a return to the pitch two pulses back after every other move -- the ping-pong
   G3c met; `repetition_scan.closes_figure_loop` is "the one definition a solver reads to refuse writing the loop the
   checker would fault". The first draft switched `_swept` off on re-strike beats and added nothing in its place; the
   revision adds the guard of S4.2. The reach DP itself does not see the loop (its state is the previous position),
   and `closes_figure_loop` covers FIGURES (more than two pitches) only: the residual -- a two-pitch drone over six
   bars of alternating re-struck harmony -- is the checker's (E010). Exposure on the four (`g3d2_alternation.py`):
   their longest two-chord alternation is **5 bars** (Dm/4 33-37; the others 4); probes: `literal_repeat` 0 in all
   four, and the guard re-ranked nothing (it checked 16 / 16 / 2 re-strike beats on G/2 / Am/2 / Dm/4).
3. **Parallels.** A re-struck pulse is oblique to the RH, so it can make no consecutive parallel (`_walk_parallel`
   needs both voices to move); its consonance under the RH pulse note is still ranked FIRST, so a dissonant re-strike
   yields to a consonant move (9 planned re-strike bars on G/2 -> 6 realised; Am/2 9 -> 7). The ripple: the next
   downbeat's OCTAVE is chosen nearest the previous bass, which is now the re-struck pitch, so the line can differ
   until it reconverges (G/2: bars 7-9, 15-16, 34-40, 54-58). `beat_bass` does not price the downbeat-to-downbeat kinds
   (`beat_octaves`, `metric_parallels`, WARNINGs; G3c's four carry 7 / 7 / 13 / 7 beat octaves), so they move with the
   line: **G/2 +2 beat_octaves (bars 55, 58), +1 metric_parallels (bar 57), -1 beat_octaves (bar 15), -1
   chord_not_stated (bar 40, a grip)**; C/1, Am/2, Dm/4 unchanged. No ERROR. Hence G-3, ruled "price them first":
   on the G3d.2p tree (S4.3) the same re-strikes change no priced warning -- G/2 9 -> 8 (only bar 40's
   chord_not_stated goes), the other three equal (probe `ABg-O2L-ongP`).
4. **Contracts.** The bar's candidates are its one chord's tones (`bass_base_pos` per bar), so a re-struck pitch is a
   chord tone (`assert_accompaniment_chord_tones` holds); the rhythm is untouched (a re-strike re-attacks, it never
   ties), so the grip scene's "a planned onset is a line note of exactly that onset and value" holds; legality is
   unchanged, so the forward reach and `can_finish` sets are the same SETS and the extracted line is byte-identical up
   to the first re-strike pulse of each span (probes: the first moved LH note is in a re-strike bar in every span).
5. **The chord with the bass.** Given the bass re-struck, Scarlatti's chord repeats 86% (1.4). Part 1's gated chain
   gives it: on a re-struck bass the role and band are the previous onset's, so a kept class is the same shape --
   consecutive grips with the bass re-struck repeat the chord 11 of 13 on G/2 and 13 of 13 on Am/2. No per-bar uniform
   is shared (a variant sharing one u per re-struck bar repeated 13 of 13, probe `D2-O2L-on`; the chain suffices).
6. **Why Am/2's triads fall from 8 to 1 under G3d.2b (minor 1).** Its eight G3d.2a triads stand in bars 9, 10, 15, 34,
   36, 37, 46, 54 (`g3d2_triadbars.py`); seven of them are in or beside the re-strike bars (7, 8, 9, 15, 27, 34, 36,
   37, 54). There the re-strike moves the bass (21 LH line onsets, bars 7-9, 15, 34-38, 54-55): onsets with a legal
   triad fall 28 -> 26, and in a re-struck bar the first grip's class -- here octaves and thirds (k_c 0.95, 0.88) -- is
   kept through the bar (chain-kept targets 14 -> 23). Only bar 46's 5/3 survives. It is the per-piece spread, not a
   fault: G/2 gains (4 -> 7), Am/2 loses, pooled 13.2% -> 10.1%. On the G3d.2p tree (the build order) the same holds:
   Am/2 9 -> 2, G/2 4 -> 7, pooled 15.3% -> 12.0%.

### 4.2 The design

**Name.** RESTRIKE (vocabulary.md S5, new): *a left-hand bar whose later pulses re-strike its first pulse's bass (and,
through the class chain, its grip)*. B10's "HOLD" / `prefer_hold` renamed: *held* is design.md S1.4's held tone (a
grip tone with its own release, the next stage).

**Data:** `lower.rows_restrike: [[0, 0], [20, 14], [7, 0], [4, 0], [11, 1], [3, 0], [4, 0], [0, 0], [13, 11], [28,
27], [13, 0], [28, 3], [9, 9], [33, 25], [47, 35], [24, 22], [17, 1], [26, 2]]` -- aligned with `lower.rows`: per row,
its chain bars striking >= `RESTRIKE_MIN_GRIPS` (2, new in `common/grip_classes.py`, read by miner and planner, L017)
grips, and how many of those re-strike one bass pitch. Counted over every such bar (not only one-label bars): it
defines 16 of the 18 rows (one-label counting leaves 6 undefined), and G3c's body bars carry one harmony each. **A
`[0, 0]` row is "none measured" (G-2)**: the loader marks it so explicitly, and the planner re-strikes nothing on it
(never a pooled default). Miner: `keyboard_grips_chain.restrikes(hand, chorded) -> tuple[int, int]` (from
`GripBar.gripped` and `GripBar.line`).

**Planner** (new module **`planner/grip_plan_lower.py`** ~25, so `grip_plan.py` stays ~76/80): after both walks,
`restrike_bars(*, lower, measured, seed) -> tuple[bool, ...]`: on **salt 941**, in bar order, one uniform per bar with
>= 2 LH grips, the bar re-struck when it is below the row's `hits / n`; a "none measured" row draws nothing (no
uniform consumed); `keep_uniforms(...)` (Part 1's salt 947) lives here too. `GripPlan.lower_restrike: tuple[bool,
...]` per piece bar; `grips_fit` refuses one on a bar with fewer than `RESTRIKE_MIN_GRIPS` LH grips. Trace `L1 Grips`
LH: `restrike 0.76 -> 9 bars` (`restrike none measured` for G-2's rows).

**Bass** (`gait/gait_bass.py` 72 -> ~75; new **`gait/gait_bass_loop.py`** ~12; `surface/surface_beat_bass.py` 20 ->
~22):
- `GaitBassBeat.prefer_restrike: bool = False` (after `downbeat`; every gait span and every existing beat unchanged).
- `_gait_bass_candidates` (25/30, +0 statements): the ranking's second key becomes `t[1] != prev_bass_midi if
  beat.prefer_restrike else (beat.prefer_motion and t[1] == prev_bass_midi)` -- consonance stays first, legality is
  untouched. (The probe applied the same order as a stable re-sort.)
- `_swept` (3 -> 4): a re-strike beat is returned unswept (`_swept` would rank the previous pitch last).
- **The loop guard (Major 4):** `gait_bass_loop.restrike_order(*, beats, k, cands, line) -> list[int]` -- at a
  re-strike beat's SELECTION -- in `gait_bass_priced.priced_line`'s extraction, the line `beat_bass` calls since
  G3d.2p (the gait's `_gait_bass_line` never sees a re-strike) -- the candidates are stably re-ranked so that one whose
  pitch, appended to the line so far as `(pitch, beat.duration)`, would close a literal figure loop
  (`repetition_scan.closes_figure_loop` over `figure_loop_periods`, the checker's own definition, L017) comes after
  its alternatives. Ranking only: `reach` and `can_finish` are computed exactly as before, so a re-strike that alone
  can finish is still taken (the checker then decides, E010). Probe (`ABg-O2L-ong`, `line_guarded`): checked 16 / 16 /
  2 beats, re-ranked 0 -- the four are byte-identical with and without it.
- `beat_bass` (20 -> 22): for a bar with `grips.lower_restrike[bar]`, its beats after the first are
  `dataclasses.replace(b, prefer_restrike=True)`. `gait_span._bass_beats` untouched.

On the G3d.2p tree the restrike extraction sits inside the priced selection of S4.3: the restrike rank, `_swept` and
the loop guard order the candidates only among those on a least-warning completion.

### 4.3 G3d.2p -- `beat_bass` prices `beat_octaves` and `metric_parallels` (G-3, the operator's ruling)

**Where the bass ranks today.** `surface_beat_bass.beat_bass` builds one `GaitBassBeat` per LH cell onset of the span
(`gait_span._bass_beats`) and calls `gait_bass._gait_bass_line(beats=...)`: a forward pass builds `reach[k]` (the
positions legal at beat k after some legal prefix), a backward pass `can_finish[k]`, and the extraction takes, beat by
beat, the first candidate in `_gait_bass_candidates`' rank order (consonance, motion, root, nearest, imperfect; then
`_swept`) that can still finish. Nothing in it reads a WARNING kind except `_walk_parallel`, which VETOES consecutive
parallel perfects between two bass attacks (D013's similar perfects) -- so `beat_octaves` (W4: octaves on two
consecutive beats, any motion but held) and `metric_parallels` (the metric class on the beat and subdivision grids) go
unseen: 7 / 7 / 13 / 7 beat octaves and 3 / 0 / 3 / 1 metric parallels on the four.

**The authority (L017).** `checker/piece_checker_beat_octaves.py` is the one home of both kinds:
`find_pair_beat_octaves(a_notes, b_notes, *, metre)` -- "the SINGLE authority the checker walk and the seats share" --
and `find_pair_metric_parallels(...)` -- "the WHOLE metric class ... the single authority a pricing seat would read"
(it counts members D013 or W4 already report: a seat prices the event, whoever reports it). Both are already read by
pricing seats (`realizer/support_cost.py:43-44`, `counterpoint/episode_exchange.py:287`, `weave/weave_veto.py:145`).
G3d.2p calls them; it copies no predicate.

**The cost of one bass note.** `W(k, state, p)` = the number of distinct ARRIVALS t2 (the faults' onsets) with `onset_k
<= t2 < onset_k + duration_k` that the two finders report on a WINDOW: the bass notes of the state and of candidate p
(each at its beat's onset and duration, `beat.pos_midi`), against the lead notes overlapping the window (the
`(onset, duration, natural_midi, degree)` events `beat_bass` already holds), as `Note`s, `metre` the piece's. Each
arrival is decided by exactly one bass note -- the one sounding at t2 -- so the span's total is the sum of W over its
notes, and no arrival is counted twice (W4 and the metric class can name one arrival: counted once). The pitches are
the search's own naturals, as every other test of the search reads (`_walk_parallel`, the consonance key).

**The state the search needs.** An arrival at t2 compares t2's vertical with the vertical ONE GRID STEP earlier: a
beat (an 8th in 3/8) or a subdivision (a 16th). The bass note sounding at t2 - 1/8 is the previous note, or -- under a
bar of 16ths (the six-16th cell, 14% of LH bars) -- the note before it. So `W` needs the TWO previous positions, and
the probe's first version, with one, missed exactly those arrivals (G/2 bars 55, 58 kept their beat octaves; the
window debug `g3d2_wdebug.py`). The state is `(p[k-2], p[k-1])`; a span's first beat has none (S4.3 residual).

**The search** (new **`gait/gait_bass_priced.py`**, ~35; exhaustive, no budget, no greedy completion -- 2026-10-08):
1. `reach` and `can_finish` exactly as today (a helper `_reach_sets(beats)` factored out of `_gait_bass_line`, which
   keeps its behaviour; legality never changes).
2. `best(k, state)` = min over `p in _line_candidates(k, state[1]) & can_finish[k+1]` of `W(k, state, p) + best(k+1,
   (state[1], p))`, `best(n, _) = 0` -- memoised on `(k, state)` (states are pairs of reachable positions: at most a
   few hundred per beat).
3. Extraction, beat by beat: today's candidate order (with `_swept`, and on G3d.2b the restrike rank and the loop
   guard), filtered to the candidates on a least-warning completion (`W + best(k+1, ...) == best(k, state)`); the first
   is taken. So the line has the least warning total of all legal lines, and among those it is today's
   preference-first line. A span whose least total is 0 everywhere is today's line byte for byte.
4. **Lexicographic, no weight:** WARNING units first, then today's rank -- the order the grip search uses (W before U
   before S), because a checker verdict outranks a style preference (CLAUDE.md, *Out of the rut*). Consonance off the
   downbeat is a ranked preference (G3), so it now yields to a warning -- measured below (Dm/4 bar 58).

**Wiring.** `GaitBassBeat` is unchanged. `surface_beat_bass.beat_bass` (22 -> ~24 after G3d.2b's +2) builds the price
with new **`surface/surface_beat_bass_price.py`** (~25: `warning_units(*, lead, beats, metre) -> Callable[[int,
tuple, int], int]`, the window and the two finders) and calls `gait_bass_priced.priced_line(beats=..., price=...)`.
The gait (every dance, `gait_span._emit_gait_bars`) keeps calling `_gait_bass_line`: byte-identical.

**Measured** (probe `ABg-O2L-offP` on the G3d.2a tree; `g3d2_faultdiff.py`, `g3d2_linediff.py`, ~5 s per compose):

| | C/1 | G/2 | Am/2 | Dm/4 |
|---|---|---|---|---|
| warnings 2a -> 2p | 12 -> **2** | 15 -> **9** | 20 -> **4** | 13 -> **7** |
| beat_octaves | 7 -> 0 | 7 -> 1 (bar 69: the cadence seam) | 13 -> 0 | 7 -> 0 |
| metric_parallels | 3 -> 0 | 0 -> 0 | 3 -> 0 | 1 -> 0 |
| other kinds changed | none | none | none | **+exposed_second bar 58, +chord_not_stated bar 60** |
| LH line onsets moved | 26 (bars 10-12, 26-27, 31-35, 41, 49-50) | 9 (15, 17, 24, 29, 44, 68) | 52 (2, 5, 19, 21-22, 24-31, 46, 55-59, 66-68) | 47 (3, 5-8, 20-22, 34, 53-60) |
| RH line / cadence stamps moved | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| grips changed | RH bar 50 (struck 6 -> 7); LH onsets 35, 50 | LH onset 15 (struck 33 -> 32) | none | RH bar 59 (20 -> 19); LH onsets 21, 22 |
| rows moved | 7.7% | 1.6% | 9.7% | 10.6% |

Errors 0 in all four. The three warnings that appear are the measured price of pricing two kinds only:
- **G/2 bar 69 (`beat_octaves`, B4/B2 -> C5/C3):** an arrival in the cadence stamp, against bar 68's last bass. The
  stamp's notes are not in the span's search, so the seam arrival is unpriced (the stamp's first LH pitch is not
  plumbed to the surface: R-d's boundary). Residual, recorded.
- **Dm/4 bar 58 (`exposed_second`, F4 against E4) and bar 60 (`chord_not_stated`):** the least-warning line put a
  weak-beat 2nd under a leap and left bar 60's A♯ unsounded -- kinds the bass search does not price (the consonance key
  is a preference, now ranked after the two priced kinds). Pricing them is not ruled: recorded on the outstanding list
  as a candidate extension of the same W (their authorities: `piece_checker_sonority.exposed_second`,
  `check_chord_stated`).


---

## 5. A005, L017 and the contracts kept

- **A005:** every new random choice is the planner's -- the cap (no new draw), `lower_keep` (salt 947), the re-strike
  flags (salt 941); salts clear of 907/911/919/923/929/937. The surface target pass, the bass ranking and the loop guard
  read them and draw nothing. Existing streams are untouched: `lower_u`, the RH and LH walks up to a cap.
- **L017, one authority:** the bass role -- `common.grip_classes.chord_role` (miner via the expert label, surface via
  the slot chord); the shape and its class -- `grip_classes.lower_shape` / `lower_class`; the chain and its passages --
  `analysis.keyboard_grips_chain` (`passages`, the new `longest`, `restrikes`), the planner walking the same chain;
  `RESTRIKE_MIN_GRIPS` -- `grip_classes`, read by miner, planner and `grips_fit`; the loop -- `repetition_scan.
  closes_figure_loop`; G3d.2p's price -- `piece_checker_beat_octaves.find_pair_beat_octaves` /
  `find_pair_metric_parallels`, called, never copied; eligibility -- `grip_eligibility`. `SPARSE_CELL`, `KEEP_FLOOR`:
  `domain_grip_plan`, one each.
- **A005:** G3d.2p draws nothing: it is an exact search over a fixed graph with a fixed tie order.
- **B7-B9 contracts kept:** `grips_fit` (extended, never relaxed); `surface_contract.assert_grips` unchanged (RH below,
  LH above, members, eligible onsets, previews); the candidate SET unchanged (the cost is today's); D1 (still binds); D2
  restated (still one planner uniform per LH grip onset; its mapping table becomes P(shape | role, band) over the legal
  shapes, the band row in a sparse cell); R-a's "none" line; R-c's member rule (it is what makes a role table
  necessary); R-d's boundary; the marker, the line rule, `.lines`, CLI parity (all untouched). For G3d.2a the S11.1
  proof (strip the grip rows, the rest equals G3c) still holds; for G3d.2b it holds for the RH and for the LH before
  each span's first re-struck pulse.

---

## 6. M008, now -> after (`m008.py`; ~ = estimate)

| Module | Now | After | Note |
|---|---|---|---|
| `planner/grip_plan.py` | 72 (`_walk` 21, `draw_grip_plan` 14) | ~76 (`_walk` ~23, `draw_grip_plan` ~17) | the draws go to a new module to stay under 80 |
| `planner/grip_plan_lower.py` | new | ~25 | `restrike_bars`, `keep_uniforms` |
| `planner/grip_plan_load.py` | **79** | 79 | literal key set only (C0) |
| `planner/grip_plan_lower_load.py` | new | ~48 | the four new keys, alignment, "none measured" |
| `planner/figure_plan.py` | 51 (`figure_plan_for_piece` 5) | ~52 (6) | loads the lower texture, passes it |
| `common/domain_grip_plan.py` | 53 (`target` 11, `grips_fit` 10) | ~66 (`lower_cell` ~4, `lower_target` ~12, `grips_fit` ~13) | |
| `common/grip_classes.py` | 23 | 24 | `RESTRIKE_MIN_GRIPS` |
| `surface/surface_grip_candidates.py` | 63 (`candidates` 26, `_style` 9) | ~61 (~24, ~8) | target logic out; cost unchanged |
| `surface/surface_grip_target.py` | new | ~32 | the target pass and gated chain |
| `surface/surface_grip.py` | 36 (`lockstep_grips` 16) | ~37 (17) | |
| `surface/surface_grip_context.py` | 51 | ~52 | `Planned.keep` |
| `surface/surface_grip_search.py` | **76** | 76 | untouched |
| `gait/gait_bass.py` | 72 (`_gait_bass_candidates` 25, `_swept` 3, `_gait_bass_line` 18) | ~76 (25, 4, `_gait_bass_line` ~10 + `_reach_sets` ~10) | 2p factors the reach sets out; 2b's field and `_swept` line |
| `gait/gait_bass_priced.py` | new (2p) | ~35 (`priced_line` ~20, `_best` ~8) | the least-warning search; 2b adds the restrike order call |
| `gait/gait_bass_loop.py` | new (2b) | ~12 | the loop guard |
| `surface/surface_beat_bass_price.py` | new (2p) | ~25 | the window and the two finders |
| `surface/surface_beat_bass.py` | 20 (`beat_bass` 20) | ~24 (24) | 2p: build the price, call `priced_line`; 2b: the restrike flags |
| `gait/gait_span.py` | 75 | 75 | untouched |
| `analysis/keyboard_grips.py` | 51 (`staff_grips` 11) | ~55 (~12) | `roles`, built-shape pairs |
| `analysis/keyboard_grips_chain.py` | 31 | ~40 | `longest`, `restrikes` |
| `analysis/keyboard_grips_table.py` | 32 (`_hand` 5, `_lower` 4) | ~42 (~9, ~8) | four keys |
| `tools/research/mine_keyboard_texture.py` | 74 | 74 | untouched |

Tight: `grip_plan_load.py` 79/80 and `surface_grip_search.py` 76/80 untouched; `grip_plan.py` ~76 and `gait_bass.py`
~75 (any further growth goes to `grip_plan_lower.py` / `gait_bass_loop.py`).

---

## 7. The mined table, the re-mine, and the two loaders

One run of `tools\research\mine_keyboard_texture.py --db D:\projects\serenda\corpus\scarlatti.db` writes both files.
**`figure_plan.yaml` byte-identical; `grip_plan.yaml` byte-identical except four keys appended at the end of
`metres.3/8.lower`** (`shape_by_role_band`, `class_keep`, `rows_longest`, `rows_restrike`, after `shape_by_band`,
which is the file's last key today; `yaml.safe_dump(sort_keys=False)` keeps insertion order, so no earlier line moves;
the corpus stamp is unchanged while the DB is).

**Major 1 -- the existing loader refuses unknown keys.** `planner/grip_plan_load._hand` reads each hand through
`artefact_gates.exact_keys` (`grip_plan_load.py:87-90`), so the re-mined file with the new `lower` keys does not load
until its key set names them: every scarlatti compose would fail. The key-set edit (a literal, 0 statements) is
therefore part of **C0**, in the same step as the re-mine, and C0's proof is the full Q1 (S9).

**Two loaders parse `grip_plan.yaml` (minor 6).** `grip_plan_load` (79/80) keeps parsing what it parses today --
rows, subsets, `class_kept`, `interval_by_role`, `shape_by_band` -- and the coverage against the figure plan; the new
`grip_plan_lower_load` parses the four new keys of the same `lower` block (reading `rows` and `shape_by_band` from the
raw block only to check against them). Acceptable because: (i) both go through `artefact_gates.exact_keys` /
`unique_yaml` on one file, so no key can be read by neither (the old loader's exact key set lists the new keys, and
the new loader refuses any it does not parse); (ii) the split is forced by M008 (79/80) and keeps `MetreGrips`
unchanged; (iii) `shape_by_band` keeps both readers: the old loader as the COST table (`GripStyle.shape_by_band`, read
by `share`) and the new one assert-only (the role table must sum to it cell by cell) -- it is not "assert-only" in the
engine, only in the second loader.

**Loader asserts** (`grip_plan_lower_load`, each with a must-reject fixture, S9a): exact keys ROLES x BANDS x
LOWER_SHAPES; counts; `shape_by_role_band` summed over roles == `shape_by_band` cell by cell; `class_keep` exact keys =
the `lower_class` classes, `kept <= n`, `n >= 1`, `into >= 1`, and `sum(n) == sum(into)`; **`rows` pairwise distinct
and `rows_longest` / `rows_restrike` each exactly `len(rows)` long** (minor 5: the alignment is positional, so a
duplicate row would make it ambiguous); per row `1 <= longest <= stay_hits + enter_hits` and `longest >=
ceil((stay_hits + enter_hits) / enter_hits)` (the passages are `enter_hits` runs summing to the grip bars); per
restrike `0 <= hits <= n <= stay_hits + enter_hits`, with `[0, 0]` read as "none measured" (G-2).

---

## 8. Docs to change (in the commit of the step that changes the behaviour)

| Doc | Change | Step |
|---|---|---|
| `docs/Tier3_Design/scarlatti_genre.md` S2.8 | the role table (1.1), passage longest and both-hands independence (1.2-1.3), re-strikes (1.4), per-class persistence (1.5) | C0 |
| `docs/Tier3_Design/scarlatti_genre.md` S4 | a G3d.2a entry with S10.1's prediction BEFORE C2; a G3d.2p entry with S10.2p's BEFORE C3; a G3d.2b entry with S10.2's BEFORE C5; *As built* after each | C2, C3, C5 |
| `docs/Tier3_Design/scarlatti_grips/design.md` | the rulings block (G-1..G-3 as taken); S6.4 step 2 (the cap), step 6 (D2 restated: role table, legal set, sparse cell), new steps 8 (keep uniforms) and 9 (re-strikes); S6.6's LH style term (the cost unchanged; the target pass and gated chain); S6.2's table rows (role, passages, both hands, re-strikes, per-class persistence); B10 -> this design; S14 | C1-C4 |
| `docs/Tier3_Design/scarlatti_grips/build_log.md` | one section per step | each |
| `docs/Tier1_Normative/vocabulary.md` S5 | **Restrike** (restruck bar); "held" stays S1.4's held tone | C4 |
| `docs/Tier3_Design/surface_algebra.md` **:241** ("its uniform through P(shape \| band)") | the LH target's uniform through P(shape \| bass role, band) over the legal shapes, the band row in a sparse cell, the gated class chain; the cost unchanged (minor 4) | C2 |
| `docs/Tier3_Design/surface_algebra.md` S4 (`beat_bass`) | G3d.2p: the least-warning line (the two priced kinds, their authority, the two-note state, the order); G3d.2b: the re-strike preference on a planned bar's later pulses, the loop guard | C3, C5 |
| `docs/Tier3_Design/scarlatti_genre.md` S4 G3 (`beat_bass`, "a MOTION preference") | the line is now the least-`beat_octaves`/`metric_parallels` legal line, the motion preference ordering the ties | C3 |
| `docs/Tier4_Specs/metric_parallels.md` (its "C2, analysed and not built") and `checker/piece_checker_beat_octaves.py` docstrings | a pricing seat now reads the class: `beat_bass` (G3d.2p) | C3 |
| `src/gait/_readme.md`, `src/surface/_readme.md` | `gait_bass_priced`, `surface_beat_bass_price` | C3 |
| `data/mined/_readme.md` | `grip_plan.yaml`'s four new lower keys; the two loaders | C0 |
| `src/planner/_readme.md`, `src/surface/_readme.md`, `src/gait/_readme.md`, `src/analysis/_readme.md`, `src/common/_readme.md` | `grip_plan_lower{,_load}`, `surface_grip_target`, `prefer_restrike`, `gait_bass_loop`, the miner's `roles` / `longest` / `restrikes`, `RESTRIKE_MIN_GRIPS`, `SPARSE_CELL`, `KEEP_FLOOR` | per step |
| `common/domain_grip_plan.py`, `planner/grip_plan.py`, `planner/grip_plan_load.py`, `surface/surface_grip_candidates.py`, `surface/surface_beat_bass.py`, `gait/gait_bass.py` docstrings | the restated D2, the cap, the chain, the re-strike, the guard, the second loader | per step |

---

## 9. Build steps (each with its Q1; tests written with the step, run at the gate, E009)

Q1 = `tools\q1.py compose` of `N2,X,SQ,DA,CS,T,K,C,V,G3D` before and after the step on this tree, `tools\q1.py diff`
(`--performed` at the audible steps). A move outside the step's row is a surprise: stop.

| Step | What | Must be byte-identical | May move |
|---|---|---|---|
| **C0** mine + accept (dark) | `roles` in `staff_grips`; built-shape pairs; `longest`, `restrikes`; the four keys; `RESTRIKE_MIN_GRIPS` (the miner reads it); **`grip_plan_load._hand`'s literal key set (Major 1)**; S2.8 text | **the full Q1, including scarlatti** (the old loader accepts and ignores the new keys; nothing reads them); `figure_plan.yaml`; `grip_plan.yaml` but its appended keys (`git diff`: additions only, and their values equal Appendix B's) | -- |
| **C1** new loader + carriers (dark) | `grip_plan_lower_load`; `GripStyle.shape_by_role_band`, `class_keep`, `lower_cell`, `lower_target` (unread); `GripPlan.lower_keep` (drawn, salt 947, unread) and `lower_restrike` (all False); `grips_fit`; `RESTRIKE_MIN_GRIPS` | everything **including scarlatti** (no surface reads the new fields; the new salt shifts no stream; no trace text changes) | -- |
| **C2 audible: G3d.2a** | the cap (LH); the target pass with the gated chain; the target logic out of `candidates`; trace L1/L2g; S4 G3d.2a prediction committed first | every genre but scarlatti; in scarlatti every LINE row (the S11.1 strip check), the RH grips of C/1, G/2, Am/2, the LH grip ONSETS of C/1, G/2, Am/2 | scarlatti grip rows (LH shapes everywhere; Dm/4's LH onsets in bars 52-64 and its RH grip at bar 59), `.lines`, `L1 Grips`/`L2g`, counts, `.mid`/`.human.mid`/`.ly`/`.mxl` |
| **C3 audible: G3d.2p** (G-3) | `gait_bass._reach_sets` factored out; `gait_bass_priced.priced_line`; `surface_beat_bass_price.warning_units`; `beat_bass` calls the priced line; S4 G3d.2p prediction committed first | every genre but scarlatti (every gait span keeps `_gait_bass_line`); in scarlatti the RH line rows, every cadence stamp, every span whose least warning total is already its line's (C/1, G/2, Am/2, Dm/4: none is -- S10.2p lists the moved bars) | scarlatti LH line notes in the bars S10.2p lists, the grips over them (S10.2p), counts, trace, renders; warnings exactly as S10.2p |
| **C4** re-strike plumbing (dark) | `GaitBassBeat.prefer_restrike`; the ranking key; `_swept`; the loop guard (`gait_bass_loop`, called by `priced_line`'s extraction); `beat_bass` reads `lower_restrike` (all False) | everything including scarlatti and every gait genre | -- |
| **C5 audible: G3d.2b** | `restrike_bars` (salt 941) fills `lower_restrike`; trace; S4 G3d.2b prediction committed first | every genre but scarlatti; scarlatti's RH line, cadence stamps, every LH line note before its span's first re-struck pulse, and C/1 entire; **no new warning of any kind against C3's tree (S11.4 item 2, unrestated -- G-3)** | scarlatti LH line notes from a span's first re-struck pulse on (S10.2 lists them), the grips over them, counts, trace, renders |

Each audible step: the full gate (all tests; lawcheck and `m008.py` on every new/edited module), the four composes
(one machine-lock job, 180 s timeout each, one per process, stdin closed), `tools\research\grip_scan.py scan`, CLI parity, the
checks of S10, Bob (S10.4), then delivery and the build-log entry; then ask to commit.

---

## 9a. Tests (E008: properties, no golden files; every new assert or validator with fixtures it must reject)

| File | Must reject | Accept |
|---|---|---|
| `tests/keyboard_grips_test.py` (miner, hand-built onsets) | -- | an LH grip's role is its bass's role in the label in force (a root, a 6/3's third); a bar of three grips on one bass counts as re-struck, on two basses not; a one-grip bar is not counted; a row's longest is its longest chain run; a built-shape pair into "other" is not counted in `class_keep` |
| `tests/grip_plan_load_test.py` | the OLD loader on a file with an unknown `lower` key (exact keys, exists); `shape_by_role_band` missing a role, band or shape; a cell sum over roles differing from `shape_by_band`; `class_keep` missing a class, `kept > n`, `sum(n) != sum(into)`; **two equal rows; `rows_longest` / `rows_restrike` of another length than `rows`** (minor 5); a longest 0, over the row's grip bars, or under its grip bars / passages; a restrike `hits > n` or `n` over the grip bars | the mined file loads in BOTH loaders; a `[0, 0]` restrike row loads as "none measured" (G-2) |
| `tests/grip_plan_test.py` | `GripPlan` with `lower_keep` misaligned or outside [0, 1); `lower_restrike` of another length, or True on a bar with < 2 LH grips | a row with stay 0.99 and longest 3 never walks a passage over 3 chain bars and still grips (D1); the RH plan identical with and without the LH cap; the same row index from `choice(range)` as `choice(rows)` on one stream; `lower_u` identical with and without `lower_keep`; **a "none measured" row re-strikes nothing and consumes no uniform** (G-2), a rate-1 row every >= 2-grip bar; same seed, same plan |
| `tests/surface_grip_test.py` (restated: `lower_target`, the role table) | `lower_target` with u outside [0, 1); a target outside the legal set | a root bass at 55-59 targets 5/3 at its quantile of {3rd, 5th, 5/3} (the role row); a third-role bass at 48-54 targets 6/3 in its quantile; a cadential 6/4 is never targeted on a root; **the empty seventh x 48-54 cell reads the band row: a target is drawn, every candidate keeps its finite band cost, none is dropped and "none" is not forced** (Major 3); a fifth-role bass below 48 (7 grips) reads the band row; the candidate set with and without the target pass is equal; the gated chain keeps a previous third when `keep < k_third` and a third holds >= 5% of the new cell, draws afresh when `keep >= k_c`, **refuses a 5/3 over a root at 48-54 (1% of its cell) and an open fifth over a root below 48 (2%)** (Major 2), and breaks across an unplanned LH line note |
| `tests/gait_test.py` / `tests/surface_beat_bass_test.py` | -- | a restrike beat re-strikes the previous pitch when it is consonant under the RH; yields to a consonant move when it is not; the reach and `can_finish` SETS are equal with and without the flag; a beat without the flag ranks exactly as today (every gait beat); **the loop guard ranks a re-strike that would close a three-pitch figure loop after an alternative that does not, and takes it when it alone can finish** (Major 4) |
| `tests/gait_bass_priced_test.py` (G3d.2p; hand-built beats over a hand-built lead) | `priced_line` given beats with no legal line (the dead-line assert, as `_gait_bass_line`); a price returning a negative or non-integer unit (assert) | **a line whose today's choice makes a beat octave (bass D3 -> E3 under D5 -> E5 on consecutive 8ths) takes the legal alternative that makes none** (fails on today's code); a contrary octave arrival under 16th-note bass cells is seen through the two-note state (the G/2 bar 55 case: E5/E3 -> C5/C4 one beat apart, two bass 16ths between -- fails with a one-note state); a price of 0 everywhere returns `_gait_bass_line`'s line byte for byte; ties keep today's order; an unavoidable warning is taken once, not refused; the reach and `can_finish` SETS equal today's |
| `tests/surface_beat_bass_price_test.py` | -- | `warning_units` counts exactly the arrivals the two finders report in the note's own span, once each (an arrival both W4 and the metric class name counts 1); an arrival in the previous note's span is not this note's; a held octave (neither voice moves) costs 0 |
| `tools/research/grip_scan_test.py` | unchanged | unchanged |

---

## 10. Written prediction -- the four (C/1, G/2, Am/2, Dm/4; seeds as G3c/G3d)

The probes ran the designed streams and rules (the cap on today's uniforms; the target from the role row over the legal
shapes, the band row under 10 grips, on the D2 uniforms; the band cost; the gated chain on salt 947 at k_c with the 5%
floor; the least-warning bass line with the two-note state; the re-strikes on salt 941 at each row's `hits / n`; the
loop guard). **The built tree must reproduce these numbers exactly**; a difference that a named build deviation does
not explain is a surprise and a stop. Order: 10.1 (C2) -> 10.2p (C3) -> 10.2 (C5), each on the tree before it.

### 10.1 G3d.2a (step C2; probe `ABg-O2L-off`)

**What does not move:** every line row in the four (342 / 514 / 514 / 428; the strip check); the LH grip onsets and the
RH grip rows of C/1, G/2, Am/2; Dm/4's RH grips but bar 59; the warning lists (12 / 15 / 20 / 13, identical kinds and
places); the LH candidate sets (cost unchanged), so the "none" counts equal D2-with-cap's.

| | C/1 | G/2 | Am/2 | Dm/4 | pooled |
|---|---|---|---|---|---|
| RH grip onsets planned / struck | 7 / 6 | 6 / 5 | 6 / 6 | 23 / **20** | 42 / 37 |
| LH planned / struck | 26 / 23 | 42 / 33 | 42 / 38 | **66 / 57** | 176 / 151 |
| LH share of LH notes | 17.2% | 18.3% | 21.1% | **31.5%** (was 48.6%) | |
| LH none (all reasons) | 3 | 9 | 4 | 9 | 25 = 14.2%; forced by a cell: 0 |
| LH shapes | 8ve 10, 3rd 6, 6/3 2, 5th 2, 5/3 1, 6/4 1, 6th 1 | 3rd 16, 8ve 12, 5/3 2, 6/4 2, 5th 1 | 8ve 16, 3rd 11, 5/3 3, 6/4 3, 6/3 2, 5th 2, 6th 1 | 8ve 25, 3rd 22, 5th 4, 6th 2, 6/3 2, 5/3 1, 6/4 1 | 8ve 42%, 3rd 36%, 5th 6%, 5/3 5%, 6/4 5%, 6/3 4%, 6th 3% |
| **triads** | 4 (17%) | 4 (12%) | 8 (21%) | 4 (7%) | **20 (13.2%)**; corpus 16.0% |
| rare shapes struck | 0 | 0 | 0 | 1 (bar 30, 5th over a root < 48) | 1 |
| LH class kept | 5/14 | 13/22 | 14/30 | 21/39 | 53/105 = **50%**; corpus 79% |
| both-hands onsets | 3 | 1 | 2 | **3** (was 12) | 9 |
| grip tones (RH + LH) | 33 | 42 | 52 | 81 | |
| rows moved (E011) | 2.4% | 0.9% | 2.3% | 7.1% | 3.3% |

Dm/4's LH passages: bars 7, 9-11, 13-16, 18-24, 30-31, and **33-35 + 37-51** (18 chain bars, capped; no LH grip in
52-64). `L1 Grips` LH for C/1 and Dm/4: `longest 18`, Dm/4 `capped 1x`.

### 10.2p G3d.2p (step C3; probe `ABg-O2L-offP`, on 10.1's tree)

**What does not move:** every RH line row; every cadence stamp; the grip PLANS (no planner change); every gait genre.
**Every ERROR-free piece stays ERROR-free** (all four: 0 errors before and after).

| | C/1 | G/2 | Am/2 | Dm/4 | pooled |
|---|---|---|---|---|---|
| warnings before -> after | 12 -> **2** | 15 -> **9** | 20 -> **4** | 13 -> **7** | 60 -> 22 |
| `beat_octaves` before -> after | 7 -> 0 | 7 -> 1 (bar 69, the cadence seam: new) | 13 -> 0 | 7 -> 0 | 34 -> 1 |
| `metric_parallels` | 3 -> 0 | 0 | 3 -> 0 | 1 -> 0 | 7 -> 0 |
| other kinds: added / removed | none | none | none | **+exposed_second bar 58, +chord_not_stated bar 60** | +2 |
| kept unchanged | monotone_pitch_field, exposed_second_over_sustain | monotone_pitch_field, exposed_second_over_sustain x3, chord_not_stated x4 | monotone_pitch_field, bar_shape_repeat x2, chord_not_stated | monotone_pitch_field, chord_not_stated x2, unrooted_arrival, bar_shape_repeat | |
| **LH line onsets moved** | **26** (bars 10-12, 26-27, 31-35, 41, 49-50) | **9** (15, 17, 24, 29, 44, 68) | **52** (2, 5, 19, 21-22, 24-31, 46, 55-59, 66-68) | **47** (3, 5-8, 20-22, 34, 53-60) | 134 |
| RH grips changed | bar 50 (struck 6 -> 7) | none | none | bar 59 (20 -> 19) | |
| LH grip onsets struck changed | 2 (bars 35, 50) | 1 (bar 15; struck 33 -> 32) | 0 | 2 (21, 22) | |
| LH struck / triads / class kept | 23 / 4 / 6 of 12 | 32 / 4 / 13 of 21 | 38 / 9 / 15 of 30 | 57 / 6 / 22 of 40 | 150 / **23 (15.3%)** / 56 of 103 (54%) |
| both-hands onsets | 4 | 1 | 2 | 3 | 10 |
| rows moved | 7.7% | 1.6% | 9.7% | 10.6% | |

### 10.2 G3d.2b (step C5; probe `ABg-O2L-ongP`, on 10.2p's tree)

**What does not move:** C/1 entire (its row re-strikes 1 in 17; no bar drawn); the RH line and every RH grip in all
four; every cadence stamp; every LH line note before its span's first re-struck pulse. **No new warning of any kind
against 10.2p (S11.4 item 2, G-3).**

| | C/1 | G/2 | Am/2 | Dm/4 |
|---|---|---|---|---|
| re-strike rate (row) / bars drawn | 0.06 / 0 | 0.76 / 9 (bars 7, 8, 9, 15, 27, 34, 36, 37, 54) | same plan as G/2 | 0.06 / 1 (bar 48) |
| bars whose bass is re-struck (one-pitch LH bars) | 0 (0 / 38) | 6 (7 / 56) | 7 (8 / 56) | 1 (1 / 50) |
| **LH line onsets moved** | 0 | **45** (bars 7-9, 15-16, 34-37, 39-40, 54-59) | **21** (7-9, 15, 34-38, 54-55) | **12** (48-52) |
| LH grip onsets changed | 0 | 8 (bars 7-9, 15-16, 35-36) | 3 (35, 37, 54) | 3 (48, 50, 51) |
| LH planned / struck | 26 / 23 | 42 / 38 | 42 / 39 | 66 / 58 |
| triads | 4 | 7 | **2** (S4.1.6) | 6 |
| rare shapes struck | 0 | 0 | 0 | 1 (bar 30) |
| LH class kept | 6/12 | **22/30 (73%)** | **27/31 (87%)** | 22/41 (54%) |
| consecutive grips with the bass re-struck / chord repeated | 0 / 0 | 13 / 11 | 13 / 13 | 2 / 2 |
| both-hands onsets | 4 | 2 | 2 | 3 |
| warnings (10.2p -> 10.2b) | 2 = 2 | 9 -> **8** (-chord_not_stated bar 40) | 4 = 4 | 7 = 7 |
| rows moved (E011) | 0 | 9.4% | 6.0% | 2.5% |

Pooled: LH struck 158 of 176 planned (none 18 = 10.2%), triads 19 (12.0%; per piece 17 / 18 / 5 / 10%), rare 1, class
kept 77 / 114 = **68%**, mix 3rd 38%, 8ve 38%, 5th 9%, 5/3 6%, 6/4 4%, 6th 3%, 6/3 3%. (The unpriced G3d.2b probe on
10.1's tree, `ABg-O2L-ong`, added G/2's +2 beat_octaves / +1 metric_parallels; on the priced tree they do not arise.
Its loop guard checked 16 / 16 / 2 re-strike beats on G/2 / Am/2 / Dm/4 and re-ranked none; the priced probe applies the
same rule inside the least-warning set.)

### 10.3 Faults that must not appear; hard stops (all three steps)

1. Any checker ERROR in the four -- `literal_repeat` included (S4.1.2: the four's longest two-chord alternation is 5
   bars; the guard re-ranks nothing on them).
2. G3d.2a: any warning not in G3c's lists. **G3d.2p: any warning change outside 10.2p's rows** (a priced kind left
   inside a span, an unpriced kind other than Dm/4's two, a seam warning other than G/2 bar 69). **G3d.2b: any new
   warning of any kind against the G3d.2p tree** (G-3; predicted: G/2 loses one, nothing gained).
3. `grip_scan scan`: a grip off the 8th grid, on a shorter line note, in a cadence span, on the wrong side of its
   line, a hand over 12 st or 3 keys, a key in both hands.
4. G3d.2a: a line row moved; an LH candidate set changed (an onset "none" for a cell reason). G3d.2p: an RH line row
   or a cadence row moved; an LH line note moved outside 10.2p's bars; a gait genre moved. G3d.2b: an RH line row
   moved, a cadence row moved, an LH line note moved before its span's first re-struck pulse, or in C/1.
5. An LH passage longer than its row's `rows_longest`; a re-strike on a bar with < 2 LH grips or on a "none measured"
   row; a chain-kept target under 5% of its cell.
6. "None" over S11.4 item 6's lines (R-a reading): RH > 10%, LH > 30% pooled.
7. A piece gripping in neither hand; CLI parity broken; a Q1 move outside S9's row.
8. A number of 10.1 / 10.2p / 10.2 differing without a named build deviation; a second recompose; any surprise.

### 10.4 Bob (spot-check, one major and one minor, different seeds)

- **G3d.2a:** Dm/4 (the named fault: bars 57-60's LH hammering must be gone -- no LH grip after bar 51) and C/1 (the
  major with the most triads by share, 4). Expected FLAWs: LH grips changing shape over the arpeggiating bass (class
  kept 50%); low LH triads in the 48-54 band (6/3, 6/4); G3c's own (unchanged lines). A BLOCKER would be a wrong note or
  an unplayable LH triad -- both hard in the search.
- **G3d.2p:** Am/2 (52 LH notes moved, 16 warnings gone) and C/1 (26 moved, 10 gone). Expected: fewer exposed
  outer-voice octaves; risk -- a bass that now leaps where it stepped (the octave choice yields to the priced kinds), a
  weak-beat 2nd under a leap like Dm/4's bar 58 (not in the two read; the measured trade, S4.3). A BLOCKER would be a
  wrong note or a vanishing part -- the search changes no legality.
- **G3d.2b:** G/2 (9 re-strike bars) and Dm/4. Expected: re-struck chords in bars 7-9 heard as Scarlatti's
  `C . C . C .` repeated chord (W1-02 b: 8.0% of his 3/8 bars, 15 of 22 sonatas); risk -- "a one-pitch bass" across
  G/2 bars 7-9 (three consecutive re-struck bars on three harmonies: a drum per bar, not across bars).

---

## 11. What the goal requires that this design does not address; risks

**Not addressed** (CLAUDE.md, *Designing*): the LH compass wall over 59 (half of Scarlatti's triads), which also keeps
the pooled triad share under his (13.2% / 10.1% vs 16.0%); LH class keeping over the arpeggiating bass (the line,
W1-09's loudest tell, is G3c's -- the re-strike reaches only chord bars); re-strikes across a bar line (21% in his
passages); RH density and RH passage lengths (G-1); the bass search pricing kinds other than the two ruled ones
(`exposed_second`, `chord_not_stated`: G3d.2p trades into them at Dm/4 bars 58, 60 -- outstanding) and arrivals at a
span's seams with the cadence stamps (G/2 bar 69: the stamp's first LH pitch is not plumbed, R-d's boundary); a
two-pitch drone (S4.1.2); 4-note and spread LH chords; RH triads; held tones; every non-chord gap of W1-09.

**Risks, biggest first.**
1. **G3d.2p's trade (and G3d.2b's ripple, now priced).** The least-warning line prefers a weak-beat dissonance or a leap
   to a priced octave; on another seed it may add an `exposed_second` or a `chord_not_stated`, or a seam octave. On the
   four: 3 such against 41 priced warnings removed. The re-strike ripple of G3d.2b is inside the priced search, so it
   cannot add a priced kind inside a span; it can still move an unpriced one.
2. **`literal_repeat` on another seed:** the guard keeps a re-strike from closing a FIGURE loop where an alternative
   can finish; a two-pitch drone (six bars of two-chord harmonic alternation inside a re-struck LH passage on a
   re-striking row, G/2's row re-strikes 76%) is not a figure and stays the checker's: it refuses the piece (E010).
3. **The per-piece triad spread** (3-21%): a piece may sound almost triad-less (Am/2 under G3d.2b) beside one at
   Scarlatti's rate; the share follows G3c's bass, not a quota.
4. **Sparse role cells.** The fifth-role cells hold 13-20 grips in three bands: a target there rests on few counts (it
   is what he wrote; the band row takes over below 10).
5. **The chain is not the corpus's mechanism** (his class keeping comes with parallel steps and re-struck basses on a
   bass that rarely arpeggiates); it reproduces the measured persistence only where the class is legal and common.

---

## Appendix A -- the rulings as asked (operator, 2026-10-10: G-1 and G-2 CONFIRMED as proposed; G-3 the other option)

- **G-1 -- the passage cap's reach. CONFIRMED: LH only.** R-c names the LEFT hand's density. The same walk drives the
  RH, and its rows are sparse in passages (1-11 per row), so a row's longest is a noisy bound there: capping the RH
  would take Dm/4's RH from 23 to 8 planned grip onsets (row `[35, 4, 3, 31, 1]`, one 4-bar passage) and push it under
  S11.2's quartile.
- **G-2 -- rows with no measured re-strike. CONFIRMED: rate 0, "none measured".** Two LH rows (`[24, 15, 10, 9, 5]`,
  `[63, 17, 1, 46, 16]`) never strike two LH chords in one bar, so their rate is 0 / 0. They re-strike nothing and draw
  no uniform; the loader reads `[0, 0]` as "none measured" explicitly, with its fixture (S9a). The alternative was the
  pooled 52.3%, a habit neither sonata has.
- **G-3 -- G3d.2b's warning ripple. RULED: "price them first".** The question offered (a) restate S11.4 item 2 for
  G3d.2b (the proposed default) or (b) first make `beat_bass` price `beat_octaves` / `metric_parallels`, a change that
  moves every scarlatti LH line. The operator chose (b): **G3d.2p** (S4.3, step C3, prediction S10.2p) is that change,
  between G3d.2a and G3d.2b, pricing the two kinds as costs (never vetoes); G3d.2b keeps S11.4 item 2 unrestated (no new
  warning against G3d.2p) with the loop guard built. Measured: G3d.2b on the priced tree adds no warning (G/2 9 -> 8).
  Carried to the outstanding list from G3d.2p's measurement: the two unpriced kinds it trades into (Dm/4 bars 58, 60)
  and the cadence-seam arrival (G/2 bar 69) -- pricing them is not ruled.

## Appendix B -- measurement record (the scripts' printed outputs, abridged; `output\build_scratch\`)

- `g3d2_corpus.txt`: 1.1-1.4 as above; "R3 LH rows re-derived == grip_plan.yaml lower.rows: True"; "shape_by_band
  re-derived" equal to the yaml; windows of 41 / 57 / 61 chain bars: share median 0.317 / 0.316 / 0.295, P(share >=
  0.70) 2.8% / 1.7% / 2.6%, longest P95 18 / 19 / 19, max 21; the planner's walk on the same: P(share >= 0.70) 5.9% /
  4.9% / 4.2%, longest max 40 / 49 / 47.
- `g3d2_keep.txt`: 1.5's table; built-shape pairs 657, kept 0.887, chance 0.289, corrected 0.842.
- `g3d2_density.txt`: S3.1's table (W = 57) and the same at 41 and 61 (O2 at 41: share bias -0.013, P(share >= 0.70)
  3.8%, longest max 21; at 61: -0.014, 2.1%, 21); the C/1 + Dm/4 row on 57: O0 longest median 12, P90 25, max 57; O1
  redraw probability per walk 0.208; O2 longest P90 18, max 18.
- `g3d2_rowfacts.txt`: per row longest and passages (both hands), LH re-strikes (one-label and all bars); R3 LH pooled
  `{n: 151, held: 97, chord: 88, n_all: 287, held_all: 150}`.
- `g3d2_report*.txt`, `g3d2_passages.txt`, `g3d2_keepable.txt`: the probes, 22 variants x 4 pieces (all composed,
  exit 0, 0 errors): `D2-O0-off` (= B9, byte-checked), `A/B/AB-O0-off`, `D2/B/AB-O2-off` (cap on both hands),
  `D2/A/AB-O2L-off` (LH cap), `Ap/ABp/Bp-O2L-off` (one u per passage: refuted), `D2-O0-on`, `D2/A/AB/Ap/ABp-O2L-on`
  (re-strike with one u per bar), `ABk-O0-off`, `ABk-O2L-off`, `ABk-O2L-onx` (the first draft), and the revision's
  `ABg-O0-off`, `ABg-O2L-off`, `ABg-O2L-ong` (`g3d2_report_rev.txt`). Keepable pairs (the previous class legal at the
  next onset): D2 66% (19 changed although keepable); first draft 59% (7), with re-strikes 70% (6); revision 59% (9),
  with re-strikes 73% (10).
- G3d.2p probes `ABg-O2L-offP`, `ABg-O2L-ongP` (`g3d2_report_2p.txt`, `g3d2_faultdiff.py`, `g3d2_linediff.py`): S4.3
  and S10.2p / S10.2. A first priced probe with a ONE-note state left G/2's beat octaves at bars 55 and 58 (their
  previous beat lies two bass 16ths back; `g3d2_wdebug.py`, `g3d2_bodebug.py`): the two-note state is load-bearing.
- `g3d2_moved.py`, `g3d2_rhcheck.py`: S10's E011 and "does not move" rows; `g3d2_triadbars.py`: S4.1.6.
- `g3d2_alternation.txt`: longest two-chord alternation Am/2 4 (13-16), C/1 4 (26-29), Dm/4 5 (33-37), G/2 4 (13-16).
