---
id: 55
slug: spell-lines-line-scope-forecloses-cadential-leading-tone
severity: high
scope: planner/harmonic_planner
rules: [D008, D010, D012]
blocked_by: []
disposition: implemented
---

# spell_lines leaves the cadential degree-7 natural at line scope, so the leading-tone soft cost can never raise it

# The real lever behind #0046 / #0047

The leading-tone findings (#0046 dominant-prep pedal, #0047 free episode
dominant) were scoped as a **leading-tone bonus** in the episode solve.
The bonus is correctly wired and unit-proven (it moves the solver's
argmin onto the leading tone in a free fixture, inert at weight 0). But
on seed-42 it changes nothing audible: the degree-7 that actually sounds
(e.g. bar 18, the follower pedal) is left **natural** by `spell_lines`
for line-scope reasons. Whether a leading tone is *raised* is a
**spelling** decision, not a degree-selection one — so a solver soft
cost is the wrong layer and can never reach it.

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

In `output/x/invention_C_42`, the dominant-functioning degree-7 in the
prep / V-V spans sounds natural rather than raised (no leading tone),
even at extreme leading-tone weight. The sounding degree-7 is the
follower pedal, which `spell_lines` spells natural at line scope.

## Root cause

`spell_lines` (`src/planner/harmonic_planner.py`) decides accidentals
per line, at line scope. Under dominant function the dominant's third
(scale degree 7 in the local key) must sound raised — the leading tone —
but the line-scope spelling leaves the follower pedal natural. The
leading-tone soft cost operates on *which pitch level* the solve picks,
not on *how the chosen degree is spelled*, so it cannot affect this
note. Pricing it in the solve is a downstream fix (D008); the spelling
generator must raise the leading tone where the dominant functions
(D010), and D012 makes leading-tone resolution required at authentic
cadences specifically.

## Direction

Raise the dominant leading tone at **spelling** time, scoped to dominant
function (cadence, dominant prep, V/V), in `spell_lines` — driven by the
HarmonicSlot's `raised_natural_pcs` / `function == "D"`, which already
carries the chromatic warrant (`domain.py:230`). The slot already knows
which natural pcs sound raised under dominant function; `spell_lines`
must honour it for the follower/pedal line, not only the leading voice.
Keep it cadence/dominant-scoped per D012 — do not raise degree-7 where
the dominant does not function.

Retire the leading-tone *soft cost* as the mechanism for #0046/#0047
(it can stay as a free-position nicety but is not the fix); the fix is
deterministic spelling.

## Re-disposition of the dependent findings

#0046, #0047 must be marked `blocked_by: [55]` and must not be closed
`implemented` by wiring the inert soft term — their repros still
reproduce.

## Falsifiable fixture

A spelling test: a HarmonicSlot with `function == "D"` whose
`raised_natural_pcs` includes the local degree-7, carried by a
follower/pedal line, must spell that degree raised; a companion fixture
with a non-dominant slot must leave degree-7 natural (the raise must not
leak outside dominant function — D012).

## Resolution (2026-06-18)

Investigated against the finding's own fixture spec and found the
spelling contract ALREADY HOLDS, and locked it with the fixture pair:

- `harmonic_planner_test.check_spell_lines_raises_the_dominant_follower_leading_tone`
  -- a follower/pedal carrying degree 7 (G in Am) under a functioning
  dominant (`function == "D"`, `raised_natural_pcs == {7}`), with no
  competing natural in the leader, IS spelled G# by `spell_lines`.
- `...check_spell_lines_keeps_degree7_natural_off_the_dominant` -- the
  same pedal under a minor TONIC slot stays natural (D012: the raise
  does not leak outside dominant function).

`spell_line` is per-line and symmetric, so it already honours
`raised_natural_pcs` for the follower exactly as for the leader (the
finding's "not only the leading voice" asymmetry does not exist in the
code). The original repro (the bar-18 prep-pedal degree 7 sounding
natural on v1_freude_c) is **obviated by #0053**: the dominant-prep
pedal in front of a self-prepared cadence is no longer stamped, so that
span no longer exists. Cadence leading tones already sound (#0045,
verified: G#/C# on the Full pieces).

NOT changed, deliberately: the cross-relation SUPPRESSION case (one
voice raises degree 7 while another sounds it natural, e.g. a descending
melodic-minor line) stays governed by #0014 (OD-3 "suppress") and L007
(natural 6/7 in descent). Reversing that to "the leading tone always
wins" under dominant function would reintroduce the false relations
#0014 removed and risk augmented seconds; it is a separate operator
ruling, to be filed only if a real repro surfaces (none on the three
acceptance seeds). The leading-tone solver bonus (committed, zeroed)
remains the operator-tunable lever for VOICING degree 7 at free
positions; once voiced, this spelling contract raises it.
