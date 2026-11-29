===== summary

# W4-03 -- Our pieces against Scarlatti: the style scorecard, and the shape of his line

2026-10-10. After W4-02 (chord placement), two questions: which of our pieces' faults are real and how big (a STYLE
SCORECARD measuring Scarlatti and our pieces by one definition), and -- the scorecard's biggest gap -- what shapes
Scarlatti's LINE (leaps, range, climax). Tools: `tools/research/scarlatti_style_scorecard.py` (library
`src/analysis/style/style_metrics.py`), `tools/research/scarlatti_line_shape.py`, and `tools/research/scarlatti_chord_context.py` /
`scarlatti_chord_predict.py` with `--outcome leap`. Not yet independently verified (W4-02's convention).

**VERDICT:**
1. **Our line is the largest gap.** Too few leaps (15% of steps against Scarlatti's 24%, outside his P10-P90), a
   narrower range, and the highest note halfway through the piece where his comes in the first quarter.
2. **Scarlatti's phrases peak early and fall to the cadence**: 56% of 993 expert phrases reach their highest note in
   their first third (median position 0.26), about three bars before the cadence; halves likewise (0.28).
3. **He leaps between chord tones** -- arpeggiation, above all on dominant and applied-dominant sevenths -- and
   reaches non-chord tones by step. Leaps belong to a figure's shape, not its place: held out by sonata they rank at
   AUC 0.78 (chords: 0.97), carried by the harmonic context, not by persistence.
4. Our outer-voice beat octaves are 0 where he writes about 1.2% of beats (G3d.2p's pricing scrubs them); our figures
   vary their intervals more (6.4 distinct per ten bars against 4.5: he restates literally); our right hand chords
   about 3% of onsets against his 12% (inside his wide spread).
5. A robustness defect surfaced on the way: 2 of 16 seeds refuse and 3 compose with checker ERRORs, all present on
   master before G3d.2 -- finding #528.

## The scorecard (W4-03)

Measured from the notes alone (`style_metrics`: chords, figures, hands, line, repetition), Scarlatti's 23 sonatas in
3/8 and all 69 against 14 of our pieces (16 seeds 1-16, keys rotating over C G D F Am Dm Em Gm, G3d.2p tree; Dm/6 and
F/12 refused -- #528). An earlier draft composed eight keys x seeds 1-2: the plan follows the SEED, not the key, so it
held only two independent pieces -- do not read it.

| measure | Scarlatti 3/8 median [P10, P90] | ours median [P10, P90] | flag |
|---|---|---|---|
| upper / lower chord share | 0.118 [0.001, 0.331] / 0.150 [0.017, 0.402] | 0.031 / 0.137 | |
| chords off the beat grid | 0.000 [0, 0.230] | 0.000 | |
| chords over a running hand | 0.134 [0.003, 0.383] | 0.167 | |
| upper / lower rhythm-cell entropy (bits) | 2.50 / 1.86 | 2.44 / 2.13 | |
| longest run of one upper cell (bars) | 12 [3.2, 22.4] | 8 | |
| bars restating the bar before | 0.260 [0.101, 0.477] | 0.312 | |
| distinct upper figures per ten bars | 4.45 [3.48, 6.40] | 6.38 [5.64, 7.47] | edge |
| hand gap median (st) / within an octave | 16 / 0.270 | 18 / 0.203 | |
| outer beat octaves per beat | 0.012 [0.003, 0.057] | **0.000** [0, 0.009] | **OUT** |
| lower staff busier than upper (bars) | 0.172 | 0.194 | |
| upper line range (st) | 32 [26, 39.6] | 28 [24, 31] | |
| climax position (0 start, 1 end) | 0.260 [0.034, 0.613] | 0.500 [0.177, 0.849] | edge |
| eight-bar window range (st) | 19 [14, 24] | 17 | |
| leaps (> 4 st) per step | 0.244 [0.185, 0.423] | **0.153** [0.130, 0.197] | **OUT** |
| tritone leaps / repeated notes per step | 0.008 / 0.028 | 0.014 / 0.036 | |
| bars repeating the bar before exactly | 0.011 | 0.000 | |

## The line's shape (W4-04; `scarlatti_line_shape.py`, all 69 sonatas, 137 halves, 993 expert phrases)

- Half: the highest note first sounds at median 0.28 of the half [P25 0.08, P75 0.52]; range 27 st [24, 32].
- Phrase: 5 bars [4, 7]; range 17 st [12, 20]; peak at 0.26 [0.06, 0.61] -- in the first third 55.8%, the middle
  22.5%, the last 21.8%; from the peak to the phrase's cadence 3 bars [1, 4], the peak at the cadence bar itself only
  5.2%. Longer phrases range wider (1-4 bars 15 st, 5-8 bars 17, 9-16 bars 19, 17+ bars 23) and still peak early.
- Leaps thin slightly toward the cadence: 30.9% of steps in a phrase's first third, 30.5% in its middle, 26.7% in its
  last.

## Where the line leaps (`--outcome leap`: the line pitch reached by a leap; split by the previous step)

Held out by sonata (5 folds), the nested models rank leaps at AUC 0.65 (base and persistence) -> **0.78** (+ context;
upper 0.77, lower 0.79); persistence and material add almost nothing (material is not defined for leaps and was
dropped with the line's own motion). The miner's replicated rules (training-ranked, held-out reported):

- A leap is rare onto a NON-CHORD tone (`line_role=other`): 0% in training on many conjunctions (n 50-104, 15-20
  sonatas), 0-13% held out, against a base of 22-24%.
- Leaps concentrate on DOMINANT harmony left by a further leap down -- an arpeggiated V7 (`Mm7`), an applied dominant
  (`applied=True`), the seventh or fifth of the chord as the line note (held out 54-74% against 22-24%).
- After a leap, the line keeps leaping (broken chord) until the harmony changes; it returns to steps on a non-chord
  tone or a new harmony.
- The bass leaps INTO the cadence (`cad_next=at`, low register: held out 84-86% against 30%).

## Consequences for the design

The planner design should treat the LINE beside chords and figures: arpeggiate chord tones on dominant harmony
(leaps), reach non-chord tones by step, shape each phrase as an early peak falling to its cadence, and widen the range
with the phrase's length. Our pieces' too-stepwise, late-peaking line is the scorecard's largest measured gap.

===== headline_claims
[
 {"claim": "Our scarlatti lines leap too rarely", "value": "leaps (> 4 st) 15.3% of steps (P10-P90 13.0-19.7%, 14 pieces) against Scarlatti 3/8 24.4% (18.5-42.3%, 23 sonatas)", "how_measured": "tools/research/scarlatti_style_scorecard.py: upper line = top note per upper-staff onset"},
 {"claim": "Scarlatti's phrases peak early and fall to the cadence", "value": "55.8% of 993 expert phrases peak in their first third; median peak position 0.26; peak 3 bars before the phrase's cadence (median)", "how_measured": "tools/research/scarlatti_line_shape.py: tScoreMark phrase marks; peak = first occurrence of the phrase's highest upper-line pitch"},
 {"claim": "Scarlatti leaps between chord tones, above all on dominant sevenths, and reaches non-chord tones by step", "value": "held-out leap rate on a non-chord line note 0-13% vs base 22-24%; on arpeggiated V7 / applied dominants 54-74%; AUC 0.78 held out", "how_measured": "scarlatti_chord_context.py / scarlatti_chord_predict.py --outcome leap"}
]
