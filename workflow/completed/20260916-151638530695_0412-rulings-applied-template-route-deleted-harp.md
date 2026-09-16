## 2026-09-16 (15:16) — #0412 rulings applied: --template route deleted, harp wontfix, #0420 compass ruling recorded

The operator's rulings on the #0412 report, applied on s/f0412-probe-certify.

- "Delete it": the reaper_render --template route is gone -- the --template flag, the clone-one
  path (clone_one_specs) and the post-gate --template refusal. Every render names a consort: a
  --mid with no --consort is refused before its MIDI is read, a --genre whose brief resolves no
  consort before it is composed, each naming --consort <name>. Checked first: no documented render
  used the route; the consort-less genres (invention, hornpipe, prelude_arch, sarabande) already
  rendered only through an explicit --consort (reaper_render --mid, or compose --render/--publish,
  which refuse at the render without one). Tests: the two clone-one tests now run the consort
  path; new rejects for a --mid with no consort, each consort-less genre (read from the roster,
  M010) and --template itself. Docs: runbook S3 (consort-less genres; re-certify BY HAND after
  REAPER/Sforzando/library updates), publisher readme S5/S9, render_mix S3/S5.5,
  render_mix_model S8, dated notes in #0366 and #0367.
- "Leave it uncertified": #0421 (harp) is wontfix, to reopen when a genre binds the harp.
- "Narrow the compass": recorded in #0420 (harpsichord top 84, organ top 89), kept open for its own
  session. No re-certification: the certificates key the sounding compass, already [29, 84] and
  [36, 89].
- "Delete": the 4.41 GiB of probe audio; nothing to commit, removed by the coordinator at prune.
- The constraint-4 decisions stand as built. All recorded in #0412's Resolution.

159 targeted tests green; validate.py clean; lawcheck --new-only clean.
