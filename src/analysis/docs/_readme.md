# analysis / docs

The analysis harness's **own documentation**, kept next to the code it describes rather than
in the project-wide `docs/` tree.

- `README.md` — the harness overview: what the moves are and how to run them.
- `detect_pass.md` — how the DETECT pass works and what it claims.
- `figure_recipe_mining.md` — the figure-recipe mining procedure and its acceptance gates.

These describe **METHOD, not current measurements.** Every number they were written with was
measured against the retired `bach.db`; each such number is now marked WITHDRAWN where it stands.
A live figure comes from a run against `canonical.db`, never from this folder. (`HANDOFF.md` — a
paste-into-a-new-chat prompt naming a worktree, a branch tip and a `master` commit that are all
long gone — was deleted for the same reason: nothing operational in it was still true.)

## Outputs

None — prose only. Doc drift is a defect: when the harness changes, these change in the same
commit.
