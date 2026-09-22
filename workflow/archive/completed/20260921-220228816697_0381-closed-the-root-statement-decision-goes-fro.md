## 2026-09-21 (22:02) — #0381 closed: the root-statement decision goes from five homes to one

#0381 is IMPLEMENTED and archived. Branch `s/f0381-pin`, tip `daf929a7` (three commits off
master). Not integrated -- the orchestrator serialises that.

WHAT THE RULING ASKED FOR, AND WHAT WAS BUILT. The operator's 2026-09-21 refinement was
"CARRY THE PER-FAMILY ONSET RULE AS PLANNER DATA. Note-identical by construction", with
wiring `plan_root_pins` AS BUILT explicitly not taken. That is exactly what landed.

THE FIVE INLINE HOMES ARE GONE -- all five, not the two the finding's title implies:
  * `spun_support:190`, `spun_suspension:167`, `spun_leapbass:94` -- `state_root=(fig_is_upper
    and j == 0)` becomes `owes_root(pin=root_pin, onset_index=j)`;
  * `spun_peer:245` -- `is_downbeat and fig_is_upper` becomes a `states_root` parameter handed
    the same answer, with the `and fig_is_upper` deleted;
  * `planner/root_pin.py`'s dead `plan_root_pins` stays dead BY DESIGN -- it is the every-slot
    policy, which moves notes; the module's live export is now `stamp_root_pins`.

THE CHANNEL, which A009 forces and which the ruling called the work: planner emits, the plan
carries, the families read. `RootPinRule(voice, windows)` in `common/domain_harmony.py` over
the closed set `ROOT_PIN_WINDOW_{EVERY,BAR_START,NONE}`; `planner.root_pin.stamp_root_pins`
owns the per-family table and is called from `formal_planner._finalize_plan`, the one point
every model's spans arrive -- so NO composition model was touched; `FigurationSpec.root_pin`
carries it (the `peer_grammar` precedent); `realizer.spun_request.window_root_pin` is the one
home in the executor and `owes_root` the one home for the onset.

THE LOUD FAILURE PATH. `render_spun_span` REFUSES a spun span the planner did not stamp. An
absent rule would silently owe no root statement -- a degrade dressed as a default (L030) --
so a spun family added without a row in the table dies on the first compose, which is also
what keeps the table honest against `realize_spun_delegate._SPUN_FAMILIES` without a second
copy of the family names.

NOTE-IDENTITY PROVEN, NOT ASSERTED, because the ruling says so. 20 pieces before and after,
lean recipe: prelude C/Am 1000 + C 1001-1008, toccata_prelude C/Am 1000, prelude_arch C/Am
1000, and invention / sinfonia / duetto C/Am 1000 as non-spun controls. All five spun families
exercised (prelude C/1004 alone carries four of them; toccata_prelude carries leapbass).
EVERY .note AND EVERY .mid BYTE-IDENTICAL. So there is nothing for Bob to hear and no ear
check is owed -- the finding's own "needs the ear, not a byte-neutral wire" line was true of
the OTHER wiring.

ONE THING WORTH REMEMBERING FOR NEXT TIME. The four families' rules collapse further than the
finding's table suggests: three of the four say "the family's own first onset in EVERY window"
and only the peer differs, with "only a window that STARTS its bar". So the per-family datum
is not an onset at all -- it is WHICH WINDOWS ARE PINNED, and the onset is always the family's
own first. That is why one enum of three values covers every family including the parallel
shadow's "none", and why the wire could be note-identical rather than approximately so.

Gates: 264 targeted tests green; lawcheck 0 on every changed file, explicit paths; validate
489. The five PRE-EXISTING L028 sites in the two realizer modules touched were justified by
those files' own `# lawcheck: L028` convention rather than left red (comments only; the two
richest pieces were recomposed after and stayed byte-identical).

Still open and deliberately untouched: wiring `plan_root_pins` as built (it pins every slot
start, moves notes, separate decision), and root_pin.md Stage 5's checker throw --
`chord_not_stated` remains a warning.
