## 2026-07-12 (05:54) — Wontfix #0118 + #0157 (gesture-stream generator ear-rejected)

Operator ruling 2026-07-12: dispositioned #0118 (gesture-stream 2-voice composer)
and #0157 (gesture_stream deploy washes out character) to `wontfix`.

The D3 note-MAKING layer was ear-REJECTED (Bach vs Telemann produced near-identical
pieces); the prelude was routed through the existing arpeggio family instead. #0157
is a defect inside that rejected layer, so it lapses with the parent.

SURVIVES in-tree (not reverted): D1 the character ruler (analysis/gesture_*, exempt
from the ear-oracle) and D2 the mining + authored grammar (gesture_grammar*,
data/gesture_grammar/). Reviving the generator would be a fresh finding predicated on
a clean single-composer (WTC-mined J.S.) grammar, not a resumption of #0118.

Side effect (operator chose to leave as-is): #0151 (sinfonia 3-voice) was
blocked_by:[118]; with #0118 no longer open it now surfaces as READY. blocked_by:[118]
kept on record per operator instruction.

Each finding carries a `## Wontfix` rationale section. Validator green (150 valid).
Metadata-only change; no code or pipeline touched.
