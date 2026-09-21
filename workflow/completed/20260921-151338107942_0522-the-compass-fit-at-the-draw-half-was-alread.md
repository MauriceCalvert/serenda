## 2026-09-21 (15:13) — 0522: the compass-fit-at-the-draw half was already built by 0481

#0522 is SUPERSEDED by #0481 (f2709b91), which landed one commit after the base the finding was
measured on (7f1345eb): `git merge-base --is-ancestor f2709b91 7f1345eb` is FALSE.

PREDICTED before running: the repro composes error-clean, because the fix sketch -- ask compass fit
at the DRAW, through ONE shared function the renderer also calls -- is what #0481 built as
cadence/final_seat.py. CONFIRMED: toccata_prelude seed 1, G major, 29 bars, 543 notes, 0 errors,
1 warning. The close that carried 12 range errors on G6/F#6 against an F6 ceiling now resolves
G4 over G2 at bar 29.

The residual: final_coverage.final_drawable (the resolver metre filter) is compass- AND key-blind,
and the seat IS key-dependent, but the guarantee test only ever swept C and Am. Extended it to all
12 tonics of each mode across every genre, affect and offered metre -- one seed per key, because
the walk visits the whole pool from any start so existence cannot depend on the seed. 20 passed,
25s. Nothing in the roster can reach a key with no seatable close.

The one sentence the finding left to the operator needs no ruling: hand span is VACUOUS at two
voices. The N-voice filter bounds what ONE hand must hold; at two voices each voice rides its own
hand (Scoring.assignments is the per-hand band; voice_compass() unions them only to state the body
the checker gates on). No hand holds two voices.
