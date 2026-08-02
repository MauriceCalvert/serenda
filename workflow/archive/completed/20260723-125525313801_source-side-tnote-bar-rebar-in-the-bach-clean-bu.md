## 2026-07-23 (12:55) — Source-side tNote.bar rebar in the bach_clean build

Fixed the corrupt upstream tNote.bar AT SOURCE (the bach_clean corpus writer), after a
3-agent investigation settled that stored bar is 98.24% correct at the note level (the
"absurd maxbar 2230" is stray-note noise), authored upstream (external music21), with all
of T1/T2/T3 reading raw bar uncovered. Operator-approved 2026-07-23: source rebar + flag
the metre-unreliable pieces (keep, do not delete).

- gestures/tools/bach_clean/rebar.py (new): recompute bar = floor(Offset/bar_len)+1 (the
  #0155-validated formula) per piece. FLAG rather than rebar the metre-unreliable ones:
  a `1/X` signature -> tMeta bar_unreliable=degenerate_meter (metre mis-derived, bar+beat
  meaningless); >1% disagreement with the single-metre recompute -> bar_unreliable=
  meter_change. Constant-metre pieces are scrubbed (stray garbage bars fixed). Deterministic;
  tNote.bar is the only column written.
- p6_hygiene.py: call rebar.run(conn) after tTimeSignature is populated (it needs the metre).
- p7_certify.py: new hard guard _assert_bars_scrubbed -- every rebarred (non-flagged)
  piece's max bar fits its span (proves the inflating strays were scrubbed).
- gestures/tests/bach_clean_rebar_test.py (new, E007): a stray garbage bar is scrubbed to
  the metre-correct value; a metre-suspect piece is flagged + left untouched (reject); a
  1/X-metre piece is flagged even when its bars happen to agree (reject).
- docs/Tier3_Design/bach_clean_spec.md: Phase-6 rebar documented (S5 + phase table).
- workflow/findings/0189: the per-change tTimeSignature schema (the real fix for the 113)
  + audit T1-T4 consumers to respect the flag.

FULL BUILD (bach.db -> scratch bach_clean.db, all 7 phases): 882 pieces, 1,040,073 notes
(conserved). rebar: 769 rebarred (1,129 stray notes scrubbed), 113 flagged (51
degenerate_meter + 62 meter_change = 12.8%; 200k notes = 19.3%, kept, pitch/offset data
intact). Worst rebarred maxbar 2230 -> 438; certify guard held; BWV0784 Invention now a
correct 25 bars. 17 bach_clean tests + lawcheck + validate (182 findings) clean.

FOLLOW-UP for the operator: re-point build.py --target at the real gestures/corpus/
bach_clean.db (this run wrote to scratch), then RE-RUN the decoration pipeline (decorate
-> build -> harmony_build -> nct_build -> cadence_build) so T1-T4 pick up the corrected
bars. The read-time rebar (form_windows.bar_of) stays for the uncleaned bach.db/telemann.
NOT committed -- awaiting approval.
