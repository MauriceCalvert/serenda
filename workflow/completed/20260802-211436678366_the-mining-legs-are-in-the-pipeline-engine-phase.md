## 2026-08-02 (21:14) — the mining legs are IN the pipeline: engine phases 9-11, FLAGGED 11 -> 4

Operator ruling 2026-08-02: *"the 11 flagged should have been run directly after the 8
phases, as part of the analyse pipeline"*. Done, and the diagnosis matters more than the
wiring.

WHY THEY WERE OUT, AND WHY THAT WAS WRONG. The FLAGS reason said each mining leg
"OVERWRITES a frozen artefact that composition currently runs on". Checked against the
tree rather than taken on trust, that is wrong twice:

  * The overwrite was never a property of the code. It was
    `extract_type_grammars._DEFAULT_OUT_DIR` -- a DEFAULT ARGUMENT pointing at
    data/grammars/device_schedule/. `build_grammars(out_dir=...)` is keyword-only, so a
    caller that passes it mines into its own run and a caller that forgets overwrites the
    composer. One keyword separated "frozen forever" from "runs every time".
  * The stated hazard named the wrong file. It said a blind re-mine would silently revert
    978fcc6a's hand-edit -- but that commit edited `base_recipes.yaml`, and
    extract_type_grammars writes `out_dir / f"{type}.yaml"`, which never includes it. The
    five type grammars were regenerated from canonical.db at 2ee8bcf3 and `git log
    2ee8bcf3..HEAD` on them is EMPTY. Nothing old was being protected.
  * The figure leg's extra obstacle -- no decorated .txt set to point --decorated at, the
    committed src/analysis/discovery/ trees having gone with the corpus rebuild -- was a
    missing STEP, not a missing capability. `device_probe.decorate` emits those exact bytes
    from an open connection, and `piece_key` takes the tonic from what the corpus STATES.

THE PIPELINE, three new phases after the payload, all writing ONLY into the run dir:
  9  decorate  -> decorated/<id>.txt        (device analyser Part 1; phase 11's input)
  10 grammar   -> grammar.json + grammars/<type>.yaml
  11 figure    -> figure_recipes.yaml + .evidence.json

MEASURED, not asserted. `--coverage` on the invention slice: FLAGGED 11 -> 4, and the
coverage tool itself reports the seven removed entries as "EXERCISED NOW, so this reason
has expired" -- so the declarations were deleted rather than reworded. A reason for not
running something that now runs is not a reason, it is drift. First green run: 15/15
decorated; 4 type grammars (imitative 8 pieces, figural 3, fortspinnung 3,
solo_moto_perpetuo 1 -- cadential_miniature 0, correctly, no invention is one); 9 figures
at 100% coverage / 0 residue cells over 1492.

Read that 100% as a WEAK claim, not a triumph: fifteen uniform two-voice 16th-note pieces
against a vocabulary of arpeggio/scale/trill/osc_axis/turn/neighbour/hold/suspension +
F.subject, and self_keep_recall = 1.0 is a floor a recipe accepting everything also clears.

THE FOUR THAT REMAIN, and none is a gap:
  contract/       exercised by the CHAIN (dossier.py validates on the way out), not by this
                  driver -- there is no result to validate until the workflow returns.
  device_recover  input is a GENERATED .note; it belongs to the COMPOSE pipeline.
  db_structured   the other of two decoration routes; phase 9 settles which. Running both
                  would be a cross-check -- a new purpose, an operator decision.
  gesture_ruler   needs TWO composers; canonical.db is Bach alone and phase 1 refuses a
                  legacy DB.

TESTS. tests/analysis/mining_phases_test.py holds the invariant the wiring rests on --
that the engine never writes data/ -- from BOTH sides: the run directory fills AND
data/grammars/device_schedule/ is byte-identical afterwards, because either alone is
satisfied by a mine that silently did nothing. Plus an AST check failing any
`build_grammars` call that omits out_dir. The first version of that check grepped for the
constant's NAME and failed on the comment explaining why the constant is dangerous -- a
check that cannot tell a call from a comment reports prose as a defect and is silenced by
deleting the explanation. It reads the syntax tree now, with a comment among its reject
fixtures. 286 passed in tests/analysis/, lawcheck clean.

STILL A DELIBERATE ACT: promoting a mined grammar into data/. That half of the old reason
survives intact -- the files record no slice and no corpus stamp, so a diff against a fresh
mine conflates the corpus generation with the slice mined. Mining is now a read; installing
is still a decision.

Also landed: #0271's ruling (`src/analysis/workflows/*.js text eol=lf`, scoped to the
package because the constraint is "this consumer refuses CR", not "JavaScript needs LF"),
the working tree renormalised, and a launch guard that reads the FILESYSTEM rather than git
-- the blob was always LF, it was the working tree that carried CR, so a git-reading check
would have passed throughout the outage.
