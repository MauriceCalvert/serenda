"""The AUTHORED phrase grammar: how long a phrase runs, and how it closes.

Read this docstring before reading the numbers, because the two halves of this file have very
different standing and conflating them would be the exact mistake it exists to avoid.

**The close menu is MEASURED.** Every weight below is a raw event count from the 452 interior
closes of the 126-movement prelude slice of `corpus/canonical.db`, measured 2026-08-03 for the
harmonic grammar campaign and independently re-derived by a second reading that reproduced the
corpus's own interior-arrival scan byte-identically on 126 of 126 movements.

**The phrase LENGTHS are AUTHORED, and the corpus cannot supply them.** This was measured and
the answer was negative -- see section 2. Nothing in this file pretends otherwise.

---

## 1 The close menu (measured), and the three shapes deliberately dropped

Bach's interior closes, collapsed from cadence LABELS to the bass approach that reaches them:

| label | n | share |
|---|---|---|
| IAC | 223 | 0.493 |
| HC | 134 | 0.297 |
| PAC | 40 | 0.089 |
| Phrygian | 20 | 0.044 |
| plagal | 20 | 0.044 |
| deceptive | 15 | 0.033 |

Collapsing those labels to root motion says "authentic" is 0.582 of interior closes. **That
reading is wrong by 3.4x and would have been authored into this file.** Only 0.17-0.20 of interior
closes actually move V -> I in the ROOTS -- because the commonest thing under an IAC label is
`1 -> 1`, a tonic PROLONGATION (92 of 223 IACs, 0.413), and the commonest thing under an HC label
is `4 -> 5`, a STEP (48 of 134, 0.358). A close menu authored from the labels would have put a
descending fifth under two closes in three, which is the very fabric the campaign just removed.

So the weights below are the measured counts of the actual approach -> arrival pairs, not of the
labels. THREE measured shapes are deliberately absent, and each omission is an authored decision
about THIS engine rather than a disagreement with the corpus:

* `1 -> 1` (92 events, the single commonest) and `5 -> 5` (31) -- PROLONGATION closes. In Bach they
  close a phrase because the soprano and the surface do the work: a suspension resolves, the
  rhythm arrests. This engine has neither. One chord per bar and one invariant cell tiled per
  chord means a repeated root renders as a LITERALLY repeated bar (which is why
  `harmonic_grammar._closing_a_loop` exists at all), so a prolongation close would announce
  nothing and cost a repeat. Authoring 0.203 of closes as inaudible bar-repeats would be copying
  a number whose mechanism we do not have.
* `5 -> 6` (deceptive, 15 events) -- omitted, and since 2026-09-22 omitted BY RULING rather than
  by mechanism. The original reason was that `_should_force_dominant` upgraded a degree-5 slot only
  when the next slot was a tonic-function root a fifth below, and degree 6 is not, so a deceptive
  close would sound its dominant WITHOUT the raised leading tone -- a step in the bass and no
  cadential signal whatever. **L010's amendment (#0411) voids that reason in MINOR**, where the
  degree-5 slot now carries its leading tone unconditionally, so a minor deceptive close WOULD be
  deceptive about a real dominant. The operator ruled the widening out anyway and with a
  measurement: of Bach's twelve minor degree-5 chords moving to degree 6, 7 are raised and 5
  natural (58%), BELOW the 75% base rate. **Do not add `5 -> 6` to this menu.**

What remains is audible in this texture without a single note of cadential decoration, which is
what law D017 asks for: an interior close must be light, elided, and must never halt the running
surface. An authentic close gets its leading tone free from `_should_force_dominant`; a
`2 -> 5` close gets a secondary dominant free from
`harmonic_planner_dominant._apply_sequence_applied_dominants` on the device-schedule path.

**And there is a cost, which is recorded here rather than hidden in a weight.** Dropping the
prolongation closes for the engine reason above also dropped 123 of the corpus's 452 interior
closes, and every one of them was a NON-fifth. So the kept menu is 0.566 root-fifths where the
corpus's own interior closes are 0.301. That is not a mis-weighting to be corrected: it is the
direct consequence of only authoring closes this engine can actually sound.

It has a price, and the price is paid in phrase LENGTH -- see section 3.

## 3 The tension this grammar cannot resolve, and what would

At ONE CHORD PER BAR an audible interior close costs a whole barline of fifth motion. Bach's
0.187 fifth budget survives his own punctuation because most of his interior closes are either
prolongations (`1 -> 1`) or a V and a I inside the SAME bar -- his harmonic rhythm accelerates
into a cadence. This engine can do neither: `realizer.spun_gesture.render_spun_span` read one
grid slot per bar at the downbeat and tiled one invariant cell from it, so a chord change inside
a bar was invisible to the figure that would have to sound it. (Corrected 2026-09-16: it now walks
every chord window of a bar, and a `half_bar` piece changes chord at the half -- prelude break plan
B3 -- but the half-bar clock HOLDS a bar whose root falls a fifth into the next, so a close's
dominant still spends its whole bar, and the price below stands for the closes.)

So the campaign's section 4 target contains two clauses that pull against each other at one chord
per bar -- "a sequence of PHRASES, each closing" and "root-motion mix within ~1.5x of fifth
0.187" -- and the only free variable connecting them is the phrase length. That is why the
authored mean below is pinned by arithmetic rather than by taste.

**What would actually resolve it is already identified and already closed.** Campaign row A4
measured the harmonic rhythm, concluded the engine's one-chord-per-bar is CORRECT, and named the
single refinement the data supports: *a second chord in the bar about 43% of the time* -- "a
two-state choice, not an axis". That is exactly the mechanism Bach's cadences use. Building it
means teaching the spun orchestrator to read the grid twice a bar, which is a change to the
shared figure engine and is not in this campaign's scope. Until it exists, every close this
grammar makes costs a barline, and the phrase length is what pays for it.

## 2 Phrase length -- AUTHORED, because the corpus was asked and could not answer

The obvious source is the measured spacing between interior cadences. It was measured, twice, and
it does not carry the information:

* The spacing MODE is **1 bar**, not 4. Over 378 consecutive interior-arrival gaps: 0 bars 0.177,
  1 bar 0.222, 2 bars 0.148, 3 bars 0.090, **4 bars 0.079** -- fifth by count. A movement-level
  bootstrap over 2,000 resamples returns the mode as 1 in 0.81 of resamples and as 4 in **none**.
* There is no 4-bar PERIODICITY. Per movement the best mod-4 residue share has median 0.400
  against a random-placement null of 0.400 (95% band 0.375-0.464): indistinguishable from chance.
  A strict 4-bar grid scores 1.000 on the same statistic.
* The detector is measuring TEXTURE, not phrase. Interior-cadence density correlates rho = 0.793
  with a pure bass-rhythm statistic (how long the longest strong-beat bass note is against the
  movement's median note), because the corpus's interior test IS that ratio. 43 of 125 preludes
  can provably never fire it and yield zero arrivals; BWV 846 sits at 1.26 closes per BAR.

So the CENTRE of the distribution below is authored and is not claimed to be Bach's. What the
corpus does support, and the one measured constraint the fitting honours, is that spacing is
**never uniform**: over the 35 movements with enough arrivals to measure, the per-movement
coefficient of variation of the gaps has median 0.77, no movement falls below 0.33, and NO
movement in the slice has all its gaps equal. Hence `PHRASE_LENGTHS_DIFFER`.
"""

# --- Phrase length (AUTHORED -- section 2) -----------------------------------------------------

# The length menu and its weights. Mean 8.1 bars.
#
# The centre is authored (section 2), but it is not free: it is PINNED by the fifth budget, and
# the pinning was measured rather than guessed. A phrase spends TWO of its barlines on
# punctuation -- the close itself, and the approach into the close's first degree, which the walk
# must aim at -- so the piece's fifth share is
#
#     fifth  ~=  (2 / L) * P(fifth at a close)  +  (1 - 2 / L) * P(fifth in free walk)
#
# Measured on the 18-piece `prelude_fortspinnung` sweep: P(fifth at a close/prep barline) = 0.593
# and P(fifth away from one) = 0.17. At the first authored mean of 5.0 that model predicts 0.339
# and the sweep measured 0.340 -- so the model is trusted, and it says the mean length must be
# about 8 for the fifth share to stay inside the campaign's own acceptance band (~1.5x Bach's
# 0.187 = 0.281). At 8.1 it predicts 0.274.
#
# That correction moved the authored centre TOWARD the corpus rather than away from it: over the
# 74 prelude movements carrying any interior arrival, bars-per-implied-phrase has median 9.9
# (p25 4.7, p75 18.0). The first draft's 5.0 came from a "4-bar norm" intuition that section 2's
# measurement had already refuted; 8.1 sits inside the corpus's own implied range.
PHRASE_LENGTH_WEIGHTS: tuple[tuple[int, int], ...] = (
    (5, 1),
    (6, 2),
    (8, 3),
    (10, 2),
    (12, 1),
)

# The shortest phrase that is still a phrase: two bars of close plus at least one bar of walk.
PHRASE_MIN_BARS: int = 3

# Consecutive phrases must differ in length. This is the ONE thing about spacing the corpus
# states robustly (section 2: median CV 0.77, zero uniform movements), and it is also what stops
# the phrase plan from re-imposing the periodicity the campaign removed -- equal phrases over an
# invariant cell are a loop with extra steps.
PHRASE_LENGTHS_DIFFER: bool = True


# --- The close menu (MEASURED -- section 1) ----------------------------------------------------

# (name, approach -> arrival degrees, measured event count) over the 452 interior closes of the
# 126-movement prelude slice. The weight IS the event count for that exact degree pair, so the
# menu can be re-derived from the corpus and argued with row by row.
#
#   authentic            5 -> 1   38 IAC + 40 PAC      the real V -> I; leading tone free
#   authentic_leading    7 -> 1   30 IAC               vii -> I, the leading-tone bass; a STEP
#   authentic_supertonic 2 -> 1   26 IAC               ii -> I; a STEP
#   half                 4 -> 5   48 HC                Bach's commonest half close; a STEP
#   half_tonic           1 -> 5   20 HC                I -> V
#   half_applied         2 -> 5   18 HC                blooms a V/V on the device-schedule path
#   plagal               4 -> 1   20 plagal            IV -> I
PHRASE_CLOSES: tuple[tuple[str, tuple[int, ...], int], ...] = (
    ("authentic",            (5, 1), 78),
    ("authentic_leading",    (7, 1), 30),
    ("authentic_supertonic", (2, 1), 26),
    ("half",                 (4, 5), 48),
    ("half_tonic",           (1, 5), 20),
    ("half_applied",         (2, 5), 18),
    ("plagal",               (4, 1), 20),
)

# The measured share of interior closes that genuinely move V -> I in the ROOTS, as opposed to the
# 0.582 the cadence LABELS imply. Recorded because it is the number that killed the naive menu,
# and as a band rather than a point: the two readings landed on 0.173, it moves to 0.192 once the
# duplicate BWV 846/846a encoding is dropped, and the underlying density strata differ by 3.5x.
ROOT_AUTHENTIC_SHARE_BAND: tuple[float, float] = (0.17, 0.20)

# The two close NAMES that are no draw from the menu above (`planner.phrase_plan.Phrase.close_name`): the body's last
# phrase, which states its caller's contract, and a phrase the final prep's fixed roots close (#0527). Read by the
# phrase plan that writes them and by the phrase breath (stage BR), which breathes at neither: one home (L017).
PHRASE_CLOSE_TERMINAL: str = "terminal"
PHRASE_CLOSE_BY_FINAL_PREP: str = "closed_by_final_prep"
