## 2026-08-28 (02:53) — Direction A: retrieved finals must LAND (non-arrival fix)

Overnight unattended session under operator goal "run register_authority to completion; ask Bob for musical opinions; authority to commit/merge/ff/prune."

DIRECTION A (cadence non-arrival) — BUILT + Bob/Chaz-gated + committed on branch s/register-final-lands @2574a34a; UNMERGED pending operator ear (ear-gated taste change, per standing feedback).

ROOT CAUSE: the retrieved final is a real mined Bach gesture held-to-barline, so its rendered final-note length = Bach's own; a minority of is_final cadences run through the barline on a single sixteenth (BWV 988/592). _appropriate never checked that the final BROADENS -> a non-arrival could be drawn (Bob, isolated, seed 9: "it does not conclude, it simply stops").

CORPUS (finals ARE mined Bach): 80% hold >= 2x the surface, 83% >= 1 beat, mode = a half note; non-arrivals cluster at held == 1x subdivision.

FIX: cadence_retrieval._lands(entry, metre, subdivision) in the draw WALK (alongside _composable_on_grid/_two_voice_fit, NOT _appropriate -> seed->final map stable). Resolving tonic octave (held to barline) must exceed the running subdivision.

RESULT (Bb 1-24 mechanical): predicted then confirmed — ONLY seeds 7/9/10/21 change (BWV 988/592 sixteenth -> BWV 972/861 held a full 3/8 bar); 20/24 byte-identical; error+warning counts unchanged (0 new faults). Redirect target pre-validated (seeds 13/23 already draw it clean). +6 _lands tests w/ must-reject fixtures; cadence-path suite 89 green; lawcheck 0; M008 clean (module ~56, _lands ~5). Cross-slice safety: only major 12/16 at a quarter surface loses its landing final, unreachable by any running brief.

BOB (isolated before/after, seed 9): baseline "no arrival, one sixteenth long" -> fixed "it arrives, held a full 3/8 bar". Duration defect FIXED. RESIDUAL (his ear): fixed close still "hollow" = bare third-less octave + no leading tone. Part strict-2-voice IDIOM (bare octaves, operator-ratified at P1) = not a defect; part thin 3/8 vocab (3 survivors) + gesture char = separate TASTE+vocabulary follow-on.

STAGED: A/B .mid d:\downloads\serenda\final-lands\ (BASELINE vs FIXED, seeds 7/9/10/21). Docs: specs S13.12, design S4.5, memory LIVE DIRECTION.

CAMPAIGN STATE: A done to ear-gate. B (solo/gathering) ear-gated (his taste); C (S3-S8) blocked on re-approval vs refuted co-equal DP (§13.7). No further unattended musical work respects the way-of-working + standing rules; terminus reached.
