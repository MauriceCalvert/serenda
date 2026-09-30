## 2026-09-30 (14:44) — N-voice parts WS: the woven stretto's sounding parts reach the mix (010 approved)

N-voice parts core, stage WS (his ruling 2026-09-30, "Fix mix after W"): a woven stretto's sounding parts reach
the mix. No note moved.

**The fault.** Published 010's bar-20 stretto is planned with the subject in part 1 (the bass recorder), but the
weave has always led a stretto from the foundation, the first part answering and part 1 holding the dwell. The
mix read the plan's single `lead_voice`: it kept the recorder forward and ducked the bassoon and the flute. Measured
on the way: every woven stretto ducked its ANSWERING part, against the exemption's own stretto rule ("both subject
voices stay un-ducked"); X's sinfonia and CS recorder_trio too.

**The fix (design S10.6 items 150-153).** The weave's search records each stretto it deploys (`weave/weave_deployed.py`:
`DeployedStretto(bar, lead, follower, delay)`, returned in a `WovenBody`; recorded in `weaver_search._try` only on
the successful path, from the parts the stretto's coordinate now carries); `weave_realise` passes the records on;
`driver_weave` traces one `L2w Stretto` line each and writes them onto the planned stretto entry as the new
`EntrySpec.sounding_parts` (lead, follower), read ONLY by the mix: the phrase leader is the first sounding part, and
every sounding part is exempt from the duck. `weaver_search` split first for M008 (`weaver_search_steps.py`).
Pre-existing drift fixed on the way: `grammar.md`'s "FormalPlan.entries must be non-empty" (the canon, spun and
periodic Forms plan none), `EntrySpec.delay`'s unit (whole notes, not beats), `src/mix/_readme.md`.

**Gate.** Spec reviewed first (`wf_a8d654aa-861`: 2 material -- `domain_plan.py` at M008's cap, so the field only;
the declared moves disagreed across the records -- and 7 minor, all folded); built by three parallel writers
(`wf_3bc5f05b-c79`); the built diff reviewed (`wf_951aacb5-f31`: 3 material -- domain.md's EntrySpec block stale, no test driving the real stretto coordinate, test type hints -- and 9 minor, all folded by two writers `wf_d0583ac7-497`: `StrettoCoord` NamedTuple, the tracer spec's L2w section, the substitution loop un-nested); Q1 re-taken after the fold, identical; targeted 54 files 749 passed. Master moved twice under the stage (`53e05f81f`,
the WTC-II-keys canonical swap with every N-voice artefact re-stamped, then `97ee94c72`, docs): the tree was
patch-rebased and the baseline composed in the main checkout at `53e05f81f`. Q1 all sets, performed pass: EXACTLY
the declared files moved -- the `.human.mid` of 010, X_sinfonia_C and CS_sinfonia_recorder_trio_C, and the four
woven `.trace` files by one `L2w Stretto` line each (CS flute_harpsichord's mix unchanged: its flute never ducks) --
plus the checkout path inside 007's pre-existing refusal; every `.note` and `.mid` identical; exit lines identical;
the plan mirror and the chromatic probe identical. Tests: 23 weave/mix/driver files, 249 passed; targeted 54 files,
746 passed; pyflakes 0 new; lawcheck `--new-only` clean; M008 within caps (`domain_plan.py` 80, `weaver_search.py`
79 -> 65). The render of 010 (the consort, performed) delivered to `d:\downloads\serenda\WS_010_stretto_mix\` for
his ear (Bob cannot read a mix): APPROVED ("WS_010_stretto_mix approved", 2026-09-30); republishing 010 stays his call. Put to him, not changed: the duetto's and invention's strettos exempt only the
planned lead, so on a consort their answering part is ducked too.
