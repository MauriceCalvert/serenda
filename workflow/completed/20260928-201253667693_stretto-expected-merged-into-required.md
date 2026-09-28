## 2026-09-28 (20:12) — stretto: expected merged into required

Operator ruling 2026-09-28: rename stretto `expected` to `required`, remove `expected`.

Why: the two levels had one behaviour in every live reader. The only branch on the level is
checker.device_attest (the self-stretto is OWED at publish under expected/required) and
exhibition_ledger (refuses only `none`). Their old difference -- stretto-first subject generation
under `required` -- died with the subject generator at 128812bf.

Done (branch s/stretto-required): VALID_STRETTO = {none, optional, required}; duetto.yaml now
`stretto: required`; device_attest._EXHIBITED_STRETTO is the single level `required`. The
stretto x sequence-archetype L021 warning is RETIRED with it: it named a 5-semitone fugue span limit
no live code applies and told the user to use `stretto=expected`, and the rename would have made it
fire on every duetto that draws a sequence archetype. Docs updated in the same change (grammar.md,
Tier4 brief_resolver.md + domain.md, bicinium_genre.md, subject_gate_and_pick.md, the composer's
guide fragment + digests, rebuilt guide). Superseded, bannered records of the deleted generator
(subject_architecture.md, subject_scorer.md, subject_generator/rules.md) and the culled gigue spec
are left as history.

Tests: new REFUSE fixture (duetto genre with stretto: expected raises at resolve_knobs) and HOLD
(shipped duetto resolves at required); 19 fixture sites renamed. Targeted tests 147 passed.

Confirming compose: duetto Am seed 2468, before (master) vs after: .note byte-identical; the recorded
.brief differs only in `stretto: required`. A recorded .brief that still says `stretto: expected`
now refuses at resolve naming the valid set -- edit it to `required`.
