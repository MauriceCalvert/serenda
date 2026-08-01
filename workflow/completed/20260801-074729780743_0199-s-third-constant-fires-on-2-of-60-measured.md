## 2026-08-01 (07:47) — #0199's third constant fires on 2 of 60: measured, not assumed

Ran #0199's third-constant sweep to completion instead of reasoning about it: 5 genres x 12
seeds = 60 subjects, 0 generator refusals. 53 scored 1.0000, 5 scored 0.7000, and TWO scored
exactly 0.0000 -- ricercar seed 4 and fantaisie_canon seed 12. Zero is one of the metric's
early-return paths, so those subjects have no usable secondary cell at all, which is precisely
what the spec says must be rejected.

So enforcing MIN_INDEPENDENCE_THRESHOLD is NOT a no-op: it refuses 2 of 60 and the generator
draws different subjects. Genuinely ear-gated, unlike FORT_MIN_NOTES/KAD_MIN_NOTES, which the
same kind of measurement showed touched nothing.

METHOD NOTE worth keeping: the first SIX subjects all scored exactly 1.0000 and pointed at
'no-op, land it'. Six was not sixty -- the two zeros sit at seeds 4 and 12 of genres not yet
reached. Closing on the partial sample would have shipped a generation change unauditioned.

The operator's call is now concrete rather than abstract: should a subject with no usable
secondary cell be refused? Yes -> enforce and audition those two seeds. No -> delete the
constant AND the spec paragraphs together, since the current state is a silent disagreement
either way.
