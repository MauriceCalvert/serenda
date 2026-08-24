## 2026-08-23 (16:29) — fix(dcp): render-entry stems from home_mode

Landed 3920bdec on master + maurice (branch s/dcp-render-mode pruned).

dcp_render_entry.py built the demo stem from row['home_key']; the sweep now
writes key-free rows carrying home_mode, so --prizes/--ranked KeyError'd before
rendering any row. Two-line fix to read home_mode (matches subject_dcp_render
_REQUIRED). Render library + its 14 tests untouched; rebased over master's
3ff19bbe (episode certified-exchange) cleanly, disjoint files.

Rendered the first 5 V/grail prizes of output/subjects_dcp/4-4_1bar_bar to
d:/downloads/serenda/dcp_prizes_4-4_1bar_bar (seeds 199,220,490,499,266; full
demo family). One .note spot-checked: correct subject -> CS -> invertible
exchange -> stretto layout.

Diagnosis (two Explore agents, file:line confirmed): the imitative engine
cashes only ONE of a grail subject's four certifications -- the self-stretto.
invertible_at/inversion_shifts ride on the pair unread (dead on the compose
path); inversion_stretto_offsets is dropped before the pair is built; no
checker attests a device fired; a device that won't seat degrades silently.
So the grail sweep optimises properties the deployer discards.

Direction (operator): design a new 2-voice `bicinium` genre whose dramaturgy
displays double counterpoint at the 10th/12th + mirror-stretto -- NOT fugue/
sinfonia (those need triple counterpoint, would strand this 2-line library).
Design prompt written to d:/downloads/bicinium_design_prompt.md. Open fork for
operator: the FORM has no Bach 2-voice-ricercar corpus twin -> authored form.
