## 2026-09-15 (14:28) — Every library subject is named; the trace and .brief say which one a piece played

Operator report: duetto_G_1.brief did not say which subject was chosen. Root cause: DcpSubjectSource
dropped the drawn row's `stem` when it built the pair, so no writer downstream could name it.
Second root, found on the way: 888 committed rows had `stem: null` (3-4_1bar_bar_2v 426,
4-4_2bar_bar_2v 339, 4-4_2bar_bar_3v 123) because the sweep named a row only when it rendered its
demo. Operator ruled (2026-09-15): name every row now.

- GeneratedSubjectPair.source_stem, stamped on every library draw; an unnamed row is refused.
- Trace: `L1 Subject: library row <stem> (seed draw|pinned by --subject), sounding in <key>` right
  after the draw, and again on a weave substitution (driver; subject_provenance.describe_subject).
- .brief: `drawn_subject` written directly after `subject_stem` (ComposeResult.drawn_subject; all
  three dump_brief callers). A pin that contradicts the played subject is refused.
- Sweep: survivor_stem names every ranked survivor; write_top_n renders only top-n + prizes.
  Finalize also names the subjects span by rank (refusing a name that disagrees with its rank, and
  a prize name absent from the prize span); promote refuses an unnamed row.
- Data: ran dcp_finalize_manifest on all five committed frames: 0 prizes rendered, exactly 888 stem
  lines stamped, 0 nulls left; the two fully named 1-bar frames passed the rank check unchanged.
- Docs: tracer.md (L1 Subject), runbook S1/S6, data/counterpoint/subjects/_readme.md.
- Filed #0370 (drafted as #0368; renumbered at integration, master had taken 0368): the duetto
  device attestation passes devices the planner never placed.

Gate: lawcheck clean; validate OK (361 findings); 73 targeted tests pass. Confirming compose duetto
G seed 1: 0 errors / 6 warnings; trace names prize_C_10_04; .brief drawn_subject: prize_C_10_04;
.note byte-identical to the operator's render from 7 minutes after the master tip, so there is no
audible change and nothing for a Bob/Chaz checkpoint to judge.
