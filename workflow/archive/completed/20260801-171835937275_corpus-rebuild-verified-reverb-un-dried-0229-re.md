## 2026-08-01 (17:18) — Corpus rebuild verified, reverb un-dried, #0229 re-diagnosed and three cuts measured

Cleared the session's stated blocker by NOT acting on it: canonical_build was live
(operator-launched, one core pinned, DB growing), so corpus/canonical.db and its journal
were its working files, not debris from a failed run. Deleting them would have destroyed a
running build. The chain finished GREEN -- certify 0 violations -- and origin_tick certified
on real data at first contact (190 movements carry an anacrusis, 0 notes precede their
movement origin across 3.53M notes), so plan_metre.notated_origin needed no fix. Both data
halves landed: #0223 menuet 29 / minuet 0, #0225 origin populated.

REVERB HAD BEEN SILENTLY OFF since the import-root collapse. reaper.yaml followed publisher/
under src/, but the absolute IR path baked into reverb_bus.rpp's ReaVerb chunk did not --
base64, so invisible to a grep for the filename. A headless render HANGS on REAPER's modal
"replace missing file" dialog, and once past it renders DRY while logging success. Proved
both ways by hashing against --no-reverb: before, byte-identical; after the operator
re-pointed the bus in REAPER, different. Every audition FLAC since the collapse was dry.
Filed #0240; the fail-loud assert and the runbook's --ensemble/--consort error remain open.

#0229 re-diagnosed from the ground up. Its former cause (a 17-22 st cell in a 36-st compass,
fix by scoring) is a minority mechanism: on its own exhibit only 2 physical_leap faults
exist and ONE IS IN VOICE 1, which the figure thread never touches; 81% of the sweep's
faults sit at span OPENINGS where the thread is disabled by construction; and its proposed
reject fixture fires on nothing. Operator ruled the repair IS the root cause --
_thread_bar_octave breaks L025 on all four clauses in nine lines, and L025 has dated from
the initial commit while the repair landed 2026-07-20.

Built and measured three cuts at a planned register, then REVERTED all three. The
span-opening mechanism is genuinely fixed (17 -> 7 faults) and the 1-in-60 born-in-compass
crash with it (60/60 compose), but faults MIGRATE to bar seams (2 -> 9) for a net 21 -> 18.
Reverted for the ear rather than shipped on a fault count. Three lessons recorded in the
finding: within-span continuity was the repair's own doing, a separately-computed planning
band is silently overruled by the seat (35 of 60 pieces changed, not one fault moved), and
the ramp is a sequence STEP, not the figure's within-bar drift.

Shipped check_l025 instead -- the falsifiable checker L025 never had, which is how a
nine-line violation of all four of its clauses survived three findings. It rejects the
removed repair by name, accepts both legal neighbours, records two live sites and fails if a
third appears.

Also filed #0233 (the shared solve pool livelocks imitative genres -- static hazard traced,
honestly recorded as NOT reproduced) and #0239 (canonical_select prefers a FUSED
prelude+fugue file as ordinal 1 -- re-measured rather than transcribed: 10 works not the
reported 12, and the fugue is ALSO counted at ordinal 2). #0239 must land before #0201/#0204
or the defect gets mined into the regenerated grammars.

Audition APPROVED: canon_C_42 / canon_Am_13 / canon_G_101 (the new canon genre, first
hearing) and prelude_fortspinnung 1007/C + 3331/Em, at Werckmeister III / 415 / harpsichord
with reverb verified live. 1007/C carries 2 physical_leap errors and was approved anyway --
those are a PLAYABILITY bound, not an audible one, which de-prioritises #0229 against work
that changes what is heard.

Integrated through a finding-id collision: s/ornament-collapse reached master first with its
own #0234 and #0235, so mine renumbered to #0239/#0240 per CLAUDE.md, and #0239's
measurement was re-verified against the 16:44 rebuild rather than left on the 11:18 one.
