# Cadence design notes (finding #0071)

The operator's brief: *"in all the generated pieces, I hear the same cadences
every time."* Two structural causes (finding #0071): the **type** collapsed to
PAC outside the imitative genres, and the dominant type (PAC) realised as one
of three near-identical fixed formulas. The cure is a canonical, universal,
data-driven cadence engine: **type follows the structural slot; realisation
follows the period tells and a seeded variant.**

The variant table (strength-ordered), then the policy it drives:

| Cadence | Motion | Strength | Primary slot |
|---|---|---|---|
| Perfect authentic (PAC) | V->I, root position, top voice on tonic | final | final close |
| Imperfect authentic (IAC) | V->I weakened (inversion or top voice off tonic) | strong | section / double bar |
| Half (HC) | ends on V | weak (open) | antecedent of a phrase pair |
| Phrygian half | iv6->V in minor, bass steps down a semitone | weak (open) | slow minor section end |
| Deceptive (DC) | V->vi | weak (evades) | phrase extension |
| Evaded | resolution chord replaced / bass leaps away | none | episode joint |
| Elided | resolution = downbeat of next phrase | none | perpetual-motion continuity |
| Plagal | IV->I | weak (afterthought) | coda, after the real close |

Cadence strength is inverse to distance from the end; only the final close is a
full stop. Internal joints are weakened (open, deceptive, evaded, or elided) so
the music keeps moving. Period tells (hemiola in triple metre, the 4-3
cadential suspension, the cadential trill) attach automatically to strong
authentic cadences.

## How serenda implements this

The policy is data: `data/cadences/policy.yaml`, loaded and validated by
`src/cadence/cadence_policy.py`. Three orthogonal axes (cadence_policy):

1. **structure -> slot** (`assign_slot`). serenda's planner does not carry an
   explicit phrase grammar, so the slot is read from the cadence's structural
   role: the final close is FINAL; the binary dance's medial is DOUBLE-BAR; an
   interior arrival's slot is read from the arc -- peak tension refuses to close
   (PHRASE-EXTENSION -> deceptive), low tension stays open (PHRASE-ANTECEDENT ->
   half / phrygian), the middle band closes authentically (SECTION-END ->
   PAC/IAC). This preserves the existing arc dramaturgy (the v1.1/v1.3 "peak
   refuses to close" rulings) while reaching the open and minor-colour types.
2. **slot -> (strength, type)** (`cadence_for_slot`), a seeded `variant` (A005:
   RNG in the planner) picking the type from the slot's permitted list.
   PHRYGIAN is filtered out in major keys.
3. **type + strength + metre -> tells** (`cadence_tells`); the tells choose the
   realisation template (`realise`) from a per-type menu of the existing
   templates -- so one PAC realises as composta / doppia / trillata across a
   piece and across seeds, instead of one fixed formula.

`SLOTS_BY_MODEL` (the `slots_by_model` table) is the placement layer: a binary
dance exposes DOUBLE-BAR + PHRASE + FINAL; a fugue / prelude exposes
SECTION-END + PHRASE + FINAL and lets episode joints stay open. The final close
is universal.

## Deferred (wired, realisation pending)

- **HEMIOLA tell** fires on triple-metre strong authentic cadences and is
  recorded + traced, but does not yet reshape the stamp: a metric 2+2+2 regroup
  crosses the cadence's harmonic-grid half-bar split, a seam that warrants its
  own audition before it ships.
- **PLAGAL / coda** is carried in the policy for completeness but no model
  places it -- a plagal coda extends the piece past the final close, a
  form-length change that is its own audition.
- **EVADED / ELIDED** are not renderable stamps; serenda already realises
  "arrival without a close" as the budget's passing-modulation demotion.
