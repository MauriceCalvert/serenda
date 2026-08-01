## 2026-08-01 (22:07) — 0204 -- device-schedule grammars regenerated from canonical.db; modulation survives

feat(grammar): regenerate the device-schedule grammars from canonical.db (#0204, #0201)

The regeneration #0204 attempted and refused on 2026-08-01 now runs end to end.
It died because DETECT could not emit D.modulate, so a grammar mined through it
removed the key journey from every piece -- 54 of 60 sweep points modulated
before, 0 after. #0231 is implemented, so the measurement was re-run rather than
assumed:

                     committed (bach.db)   regenerated (canonical.db)
  members                     54                      77
  carrying D.modulate    18 (33%)                26 (34%)
  bars range              18..673                 12..205

Modulation survives at the same rate -- the fact the refusal turned on. And the
pathological bars tail #0204 names (673, 466, 403, 369, 294) is gone: the new
range is real bar counts read via MAX(tNote.bar) off a corpus that rebars from an
authoritative per-change metre map.

A PRODUCER DEFECT found on the way, and it is why the regeneration kept failing.
tools/analysis/analyse.py -- the DETECT analyser, and the tool a person actually
reaches for -- wrote its discovery as a BARE LIST, the legacy shape, while
analysis_engine phase 6 writes a STAMPED one. Two producers of one artefact, one
stamped and one not, so every provenance-checking consumer refused the analyser's
output. That gate is #0201's safety half working exactly as designed: it refused a
stale-shaped artefact rather than misjoining ids. Fixed at the producer --
analyse.py now writes through discovery_io.write_discovery with stamp_of.

Three tests were pinning the ARTEFACT rather than the engine. The regeneration
moved which devices seed 1000 walks (lost D.pedal, gained D.modulate) and each
check named the old chain. Repointed to the predicate its own name states (#0230),
not to the new chain:

  check_trace_has_one_block_per_walked_device now reads the WALK line and requires
  a block for every device ACTUALLY walked -- strictly stronger than the four
  names it listed.

  check_per_bar_leaf_count_matches_the_body_bars asserts the leaves are contiguous
  and unique rather than a bare 19, so a gap or a duplicate still fails while the
  body's length is free to change.

  check_roundtrip_recovers_spin_trade_pedal becomes
  check_roundtrip_recovers_what_was_planned. matches(planned, recovered) was
  always the contract; the named devices were a guard against a trivial fixture,
  kept as "the chain must carry real devices besides the close".

Two red tests on master fixed in passing: device_isa_test's four calls to
_develop_specs never gained the `family` keyword the function acquired, so all
four raised TypeError -- the same missed-call-site shape as #0230.

WHAT THIS DOES NOT CLAIM. The grammar composition runs on has been REPLACED, so
the notes change: device chains, schedule.start and transitions are all new. It
composes clean -- 1007/C and 1005/Am both with no errors, 370 grammar/device/
prelude checks green -- and the new grammar removed 1007/C's 27-semitone carrier
seam outright, which is a real improvement in the direction #0175 and #0247 were
about. But it is NOT AUDITIONED: Bob's correctness floor is met, the ear is not
consulted, and the previous grammars are one revert away.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
