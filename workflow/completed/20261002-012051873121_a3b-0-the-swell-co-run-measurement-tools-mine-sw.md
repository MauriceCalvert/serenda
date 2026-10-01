## 2026-10-02 (01:20) — A3b.0 -- the swell co-run measurement (tools/mine_swell_corun.py, swell_corun.yaml)

A3b.0 is the measurement commit of A3b, the swell's co-runner. It adds no src/ change.

What it adds:
- tools/mine_swell_corun.py, which reads canonical.db (read-only).
- data/mined/motion_preludes/swell_corun.yaml, with a readme paragraph and runbook §6a6.
- For each swell member of the break grammar, the yaml records:
  - the mechanism, tested in the order ornament -> figure_fill -> co_run
  - the figure and second streams
  - the per-bar class: B (both run), F (the figure runs), C (the second runs)
  - the shared/union onsets
  - the relation and sign of the travels

Results:
- 860, 865, 868 and 899 match the design's S0.2.
- 863: the tool's whole-window rule stands (F B B F, against, +). S0.2's b22-23 sub-window was ad hoc and has been corrected (design rev 3.1).
- 821: the joining-part rule reads B B F C. The hand reading disagrees: the opening head returns in a2 at b10. The tool's rule was ruled authoritative overnight (his veto stands), and 821 is recorded as a known limit of the rule.

The design is serenda-wt\nvoice-parts\output\nvoice_parts\a3b\design.md, rev 3.2. It is BUILDABLE after M1w lands, pending the C_9 b15 breath-row read.

Gate: 6 tests pass, each with hand-built must-rejects. lawcheck --new-only is clean. M008: the tool has 75 statements, its largest function 13. validate is OK.
