## 2026-07-19 (22:34) — Lever 2: textural contrast (per-device figure_family) + spun_parallel + 0163 class-1 root fix

Lever 2 of the elaboration_rhetoric redesign (operator "go on to textural contrast"). Ran a
3-agent parallel investigation (corpus texture / reusable renderers / dispatch seam).

Corpus (bach.db): a real fortspinnung does NOT hold one texture -- 4/5 preludes ALTERNATE textures
across sections, pinned to harmonic/formal seams. Base alternation = FREE COUNTERPOINT <-> MELODY+
ACCOMPANIMENT; LOCKED parallel 3rds/6ths reserved for descending-fifths SEQUENCES + pre-cadential
intensification (a highlight, not the default); imitative opening dissolving into free spinning;
textural drop at the end. Only the moto-perpetuo BWV889 holds one texture (variety via harmony).

Seam: figure_family is the single render-dispatch knob; device_isa._spun_spec HARDCODED it to
spun_dialogue for every spin device, so device identity was lost before render. render_spun_span
already parameterises on a second_voice callback (spun_gesture=held support, spun_dialogue=moving
peer). Fix = data-authored per-device figure_family.

Built:
- New src/figuration/figuration_spun_parallel.py: a spun_parallel texture -- shadow each figure note
  a DIATONIC 6th on the support's side (below when the figure leads high). A diatonic 6th is always
  imperfect (8-9 st), so the two voices run in parallel 6ths with NO parallel perfects by
  construction (parallel-clean like chordal's root+third; no veto needed). Registered in
  figuration_renderer._METRE_FAMILIES + VALID_FIGURE_FAMILIES.
- DeviceRecipe.figure_family (data-authored A003), parsed + validated (recipe_device_parse:
  _SPIN_TEXTURES = {spun_dialogue, spun_parallel, spun_gesture}), threaded through device_isa
  _spin/_trade_specs/_develop_specs/_spun_spec (default spun_dialogue).
- base_recipes.yaml map: D.sequence.down/up -> spun_parallel (descending parallel-sixth sequence);
  D.modulate -> spun_gesture (melody+accompaniment, the key change sings over a thin support);
  D.trade -> spun_dialogue (free-counterpoint carrier-swap).

ROOT FIX forced by lever 2 (way_of_working follow-on-fault STOP): routing D.modulate -> spun_gesture
put prelude_imitative through the held support, which RESURFACED finding 0163 class 1 (the held
support lacked the find_pair_parallels veto the peer got) -> a parallel fifth. Fixed at source:
spin_bar_support now ranks candidates (_ranked_support_positions) + takes the first parallel-free one
via the peer's own _first_parallel_free (L017 one detector). 0163 class 1 now CLOSED (was dormant).

Confirmed: seed 1007/C --bars 30 -> 30 bars, 519 notes, 0 error/0 warning, 0 parallels; trace shows
per-section textures: b2-5 trade=spun_dialogue (24/10 free cpt), b6-10 sequence=spun_parallel (34/34
locked sixths), b15-18 modulate=spun_gesture (34/6 thin), etc. Sweep: 36 pieces across fortspinnung/
wtc_prelude/imitative = 0 crash, 0 parallels; wtc_prelude BYTE-IDENTICAL (support never paralleled).
Tests: tests/spun_parallel_texture_test.py (4 falsifiable: shadow is an imperfect 6th below / bass-led
sits above / device->texture map / textured piece parallel-free) + device_schedule_model 5-genre +
prelude_arch all green (44+). lawcheck clean except pre-existing figuration_spun_cell M008 (193; +3
for the held-support veto).

Audition (textured 30-bar) delivered to d:\downloads\prelude_fortspinnung_C_1007\ (flac+mid+trace+pdf
+note); byte-identical after the class-1 fix, so no re-render. Bob: the piece now CHANGES CHARACTER
section-to-section -- busy dialogue, planing parallel sixths in the sequences, a thinner singing
modulation -- a real contour, far less predictable. Lever 3 (harmonic enrichment) still to come.

NOT committed/merged (ear-gated). master still 4 commits ahead (rebase at integration).
