## 2026-08-23 (00:39) — 0318 voice-crossing law + idiomatic-entry exemption

Landed the operator's 2026-08-22 ruling: voice-crossing is a zero-tolerance check_piece ERROR
(VOICE_CROSSING_MIN_BAR_FRACTION=0) unless PLANNED. Commits on s/0318-voice-crossing:
5b2b5829 law (warning->error; TWO_VOICE_NON_ERROR_KINDS keeps two-voice/DCP gates byte-identical;
law_crossing threshold floored to max(1,...); fixtures) + entry-planner coupling fix.
a73a0061 widen crossing_exempt to all development/peroration entries (Bob: idiomatic imitation).
e9a38eaf widen to the exposition answer too + finding Resolution.
Bob confirmed every imitative-entry crossing incl the exposition answer is idiomatic. The disjoint
seat backfired (exordium gap-penalty pulls CS onto the dropped answer -> exposed-seconds+masked) and
is range-impossible for a wide subject, so the exposition answer was EXEMPTED too (reversal of #0318
secondary claim; operator to review; one-line revert). VERIFIED net-neutral: seeds 1000-1004
byte-identical to master; crossing law adds ZERO faults. Remaining errors are PRE-EXISTING (0314
family + generation), out of 0318 scope. Checker GAP surfaced: unison collapse undetected. Branch NOT
ff'd (operator reviews the reversal first).
