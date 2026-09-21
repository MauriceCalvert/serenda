## 2026-09-21 (18:38) — #0512: the dead probe's bootstrap goes, not the probe

`tests/import_root_test.py::check_only_the_sanctioned_bootstraps_survive` was RED on master.
`tools/probe_cello_prelude_voices.py` hard-coded `ROOT = Path(r"D:\projects\serenda-wt\cello-clock")`
-- a pruned worktree -- and bootstrapped sys.path from it.

The finding argued the file could only be deleted or re-pointed at another live worktree, because
deleting the two inserts "would leave `import mine_cello_prelude_strands` failing, since the flat
`tools/` dir is deliberately outside the distribution". That premise is wrong. The flat dir is
outside the DISTRIBUTION (`import tools.x` is refused, and the same test pins it), but a `tools/`
script run BY PATH has that dir at `sys.path[0]` -- which is how all twenty `mine_cello_prelude_*.py`
siblings import each other today, with no bootstrap at all. The two lines were never load-bearing.

So: deleted the `ROOT` constant and both inserts, exactly what the test's own message instructs.
Neither allowlist grew (both forbid their own growth). Test GREEN, 6 passed.

KEPT rather than deleted, on the evidence: `cello_prelude.md` S18.6 is retracted only IN PART --
"The cost/null result stands; the claim that the parts are VOICES does not." A surviving measurement
whose code cannot be run is not a record. The probe's docstring now carries that retraction itself
so the withdrawn circular reading cannot be re-cited from the file, and names
`tools/mine_cello_prelude_voices.py` as the successor. Its stale usage line (`probe_voices.py`, the
name it had in `cello-clock`) is corrected.

Verified by running it: `--bars 2` over BWV 1007/1008/1009 prints three blocks at k=2 and k=3 with
both nulls, exit 0.

No Bob read is owed: nothing here reaches composed output.
