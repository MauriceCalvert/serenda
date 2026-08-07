## 2026-08-02 (21:52) — mined artefacts get a permanent home: data/mined/<slice>/, authored from there to there

Operator ruling 2026-08-02: *"analysis contains code only, everything related to mining
inventions belongs alongside in data/mined/inventions and it should be authored from there,
to there."* The mined set was landing in `src/analysis/runs/<name>/` -- gitignored scratch a
worktree prune deletes -- which is the wrong home for weeks of corpus work.

WHAT MOVED. Phases 6, 7, 9, 10 and 11 now write `data/mined/<slice>/`, and phases 10/11 READ
their inputs from there too (authored from there, to there):

    data/mined/inventions/
      detected_raw.json              phase 6  -- the discovery both mines consume
      decorated/<id>.txt   (15)      phase 9  -- device analyser Part 1, phase 11's input
      gesture_grammar.yaml           phase 7  -- marginals, succession, conversation
      grammar.json                   phase 10 -- device relation graph
      grammars/<type>.yaml (4)       phase 10 -- per-type schedules
      figure_recipes.yaml + evidence phase 11
      provenance.json                the stamp

The folder is SELF-CONTAINED -- inputs sit beside the outputs mined from them, so the mine
re-runs from the folder without the corpus -- and DATED. `provenance.json` carries the slice
as a QUERY (name/catalog/numbers/ordinals/genre/work_genre/limit/voice_roles), the corpus
stamp, and the movement ids resolved at the time. The query is the durable part: ids are
assigned by the build and a rebuild reassigns every one, which is exactly how the six legacy
worksets died. A PERMANENT home makes the stamp more load-bearing, not less -- without it a
later reader has an imitative.yaml mined from 8 pieces and no way to learn which 8.

WHAT STAYED in `src/analysis/runs/<name>/` (gitignored): the agent-step scratch -- piece/,
form/, tier2/, features.json, payload/, args.json, run.json. Those are digests prepared FOR
the workflow step, regenerated every run, and not mined artefacts.

ONE DESIGN NOTE. `Context.mined_root` defaults to empty = `<repo>/data/mined`, which every
real run takes; the end-to-end test redirects it at tmp_path. That override exists for one
reason only -- without it, exercising the mining phases would deposit a
`data/mined/mining_phases_test/` in the repo, and a test that dirties the tree it is testing
is how junk becomes convention.

The test now asserts the positive (all seven artefact names present, provenance carrying both
the slice query and the corpus stamp) and the negative (data/grammars/device_schedule/
byte-identical afterwards). `data/mined/` is NOT `data/grammars/`: the latter is what
composition executes at runtime, this is evidence, and promoting one into the other stays a
deliberate act.

Clean re-run green: 15/15, 4 type grammars, 9 figures. 6 passed, lawcheck clean.

FLAGGED for the operator, not decided: `src/analysis/runs/` still exists under src/, so
"analysis contains code only" is true of the MINED artefacts but not yet of the run scratch.
Moving that too touches args.json paths, the workflow payload, dossier.py, .gitignore and the
committed-dossier convention -- a bigger change than this one and worth doing on its own.
