## 2026-10-08 (02:19) — Walk: the S8.13 search deleted (S8.14.13); construction is the engine, every note unchanged

S8.14.13. As S8.14.7 registered, the old engine goes in the change that settles the switch, once the gate has passed (it passed: Bob found no BLOCKER the construction introduced).

Deleted:
- the modules `weave_walk_plans`, `_search`, `_start`, `_laws`, `_fits`, `_prefs`, `_episode` and `weave_run_runs`;
- the search-only parts of the modules the construction still reads;
- the CONSTRUCTION switch, and walk_run's `--budget`;
- the deleted search's tests.

The whole-line preference count moved to `weave_ep_events.whole_line`, and `weave_walk_episode_test` is ported to the construction. Docs updated: weaver_algorithm's module map and §6.4, and the docstrings of the modules that were cut down.

Proof that nothing moved: the twelve-capture dry run matches the last one in all 104 episode digests, and the four confirming composes give byte-identical `.note`s with 0 errors.

Lighting the walk stays his call.
