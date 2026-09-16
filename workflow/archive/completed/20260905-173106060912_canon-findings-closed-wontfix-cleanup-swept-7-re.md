# Canon findings triaged; two measured OUT of the canon set; survivors retriaged

Operator direction: the canon stream is being reduced and restructured in another session
(`s/canon-breathing`), so mark the canon-related findings `wontfix`, run `cleanup.py`, and
analyse what is left.

## What the parallel session did first (and what this one therefore did NOT do)

Mid-session, `s/canon-breathing` landed `55af8e76` and advanced `master`. It closed **#0349
canon-subject-lacks-gesture** as **`implemented`** (the subject axis built and landed; the journey
axis closed by operator ruling as too ambitious) and ran `cleanup.py` itself. So the `wontfix`
flip and the archival sweep this session had prepared were **superseded and dropped on rebase** —
`implemented` is the correct close, because the work landed rather than being abandoned. What
survives from this session is the triage, which the other session's close does not carry.

## Only ONE finding was canon-related. Two that look canon-shaped were measured OUT.

Of the 8 open findings, three mentioned canon. Triaged on `scope`, not on the title:

- **#0349** — genuinely the canon stream. Closed by the other session (`implemented`). This
  session appended one cross-reference block so the canon close-out is not read as closing the
  two below.
- **#0352 two-voice-close-hammers-the-final-tonic** — **STAYS OPEN.** Its "2-voice canons only"
  Scope claim is **refuted by measurement**: `compose --genre invention --home-key C --seed 1000`
  (37 bars, 701 notes, **0 errors**) produces the identical artefact — lower voice, longest
  same-pitch run **28**, bar 36 beat 1 into bar 37: 1/8, 2x 1/16, then 26 consecutive 1/32 of C3,
  then the final whole note. Same count, same rhythm, same tonic role, same position. The variable
  is `voice_count 2`, not the genre and not the canon solver, so the blast radius is every 2-voice
  genre (invention, duetto) and this is NOT canon-stream work. The stale Scope paragraph now
  carries a SUPERSEDED banner; the measurement is an Update in the finding.
- **#0351 repetition-gate-flags-ground-bass-canons** — **STAYS OPEN.** `scope: checker.repetition`;
  the evidence is 10 real Bach corpus openings, not engine output. Only the proposed CURE was
  canon-shaped (an exemption pinned to `canon_spec`'s `cantus` voices), so the Update records that
  the exemption must be re-sited on whatever survives the reduction and must not be re-proposed as
  a canon fix. The 2% false-positive ceiling guard stands meanwhile.

## Two stale citations in the survivors, found by re-verifying every referent

- **#0344** cited `device_isa.py`; the rename-hygiene phases (2026-09-02) moved it to
  `src/device_schedule/device_schedule_device_isa.py`, and `render_model_body` seam 3b is now
  `device_schedule_model.py:369` with the voice-1 drop at `:388`. Re-anchored in an Update; the
  mechanism, direction (A), the S13.7 constraint and the ear gate are unaffected.
- **#0348** claimed "there is no `resolve_total_bars` in `src/`". True of the function, false of
  the text: five source comments still narrate the retired name
  (`device_schedule_geometry.py:96`, `formal_planner.py:118,121,134,137`). The fix widens from
  doc-only to doc + five comments; two of the five carry the canon length model, so that pass is
  sequenced AFTER the reduction lands.

## The shape of what remains

Four of the pre-existing survivors are the CLOSE — #0352 (2-voice figuration collapses onto one
pitch), #0347 (retrieved-final vocabulary thin + `_closes_rooted_triad` admits bare octaves),
#0346 (`--bars N` off by 3-16 because `ClosePlan.span_bars` budgets an S5.4-S5.9 lead-in engine
that was never built), #0348 (its doc). A fifth, #0344, is the pre-close region (the solo inherits
the harmonic-rhythm broadening AND loses its bass). The close is also where NO checker fires:
#0352 is 0-error, #0347's bare octave is 0-error, and the archived #0343 was the miner emitting
illegal cadences.

`55af8e76` also filed new canon findings (#0353, #0355, #0356 and the keyboard-bands one), so the
queue is re-counted after the rebase, not from this session's pre-rebase reading of 7.

Worktree `s/findings-canon-wontfix`, rebased onto `55af8e76`.
