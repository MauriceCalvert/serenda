## 2026-08-16 (08:15) — Idiom axis retired from device_schedule (#0306 route A)

#0306 route A. `device_schedule` now admits no idiom: `legality.yaml` carries
`legal_idioms: []` for it beside `assembly`, and `prelude.yaml` / `invention.yaml`
no longer declare one. The operator's report -- "prelude.yaml declares idiom:
broken_chord but the generated preludes don't seem to have broken chords" -- is
answered on its correctness half: no genre now declares a surface its notes lack.

The fix sketch in the finding was one step short, and the missing step came from
prediction rather than a failed run. Emptying the roster alone breaks the INVENTION:
`_resolve_idiom` folded three sources into one `explicit` value and asserted it was
absent, but the third source is the occasion's `default_idiom`, which is FORM-BLIND --
`invention` inherits `dialogue` for its imitative Form and is legal on device_schedule
too, so the assert would have fired on a genre that asked for nothing. The resolver
now separates a REQUEST (brief `--idiom` or the preset file's `idiom:` key -- refused,
loudly, naming the Form and the roster) from an INHERITED occasion default (not
applicable there, so it drops). That distinction is the whole code change and is what
makes an empty roster a usable state rather than a trap for the next Form to reach it.

`continuous_flow: true` went into `prelude.yaml` EXPLICITLY and FIRST, as the finding's
coupling warning demanded. It had been riding on `broken_chord`'s membership of
`CONTINUOUS_FLOW_IDIOMS`; without the explicit key, removing the idiom would have
flipped it False and let the cadence loop stamp interior PACs back into a running
surface the operator ruled against by ear (#0289). `invention.yaml` and `canon.yaml`
already pinned it; `prelude.yaml` was the only genre exposed.

One confirming compose each, five predictions, no surprises. Notes unchanged (`grep -i
idiom` over the .trace returns nothing -- the axis leaves no architectural trace on this
Form, which is the finding's premise confirmed from the output side). prelude 45 bars /
833 notes / 8 errors, invention 36 bars / 533 notes / 12 errors, all chord_not_stated +
unrooted_arrival, the VM's standing profile. `idiom: null` and `continuous_flow: true`
in both briefs. Running text unchanged: the ISA stamps spun_dialogue / spun_parallel /
spun_gesture, never broken_chord, so build_running already emitted its first `Idiom`
mark at bar 1 and still does. Header `Idiom` becomes `-` via the fallback that already
existed for assembly. `--genre prelude --idiom broken_chord` now refuses.

Chaz: clean -- the axis had no architectural presence to remove. Bob: nothing to judge,
no note moved.

Docs in the same commit: definitions.md gains the normative statement that a Form may
admit no idiom and what follows (request refused, inherited default dropped, vocabulary
unaffected), and its Idiom prose stops citing the excised IDIOM_FIGURE_FAMILY. laws.md
M009's evidence clause said "every genre calling itself a prelude declares idiom:
broken_chord" -- now false, repaired without weakening the ruling, whose load-bearing
criterion (prelude is never an `idiom:` nor a `form:`) is untouched.

Tests: tests/vector_resolver_idiom_test.py, five checks over a SYNTHETIC matrix (the
rule is under test, not today's rosters). Two must-reject fixtures -- a brief request and
a preset-file request -- plus the counter-fixture that the inherited default still
applies on the Form that does take one, which is the other way this can regress.

Filed #0308 from the outstanding list: definitions.md's Form table lists figuration /
variation / sectional as [live] (none exist) and omits device_schedule / canon /
ritornello (the Forms everything actually composes on), and genre_taxonomy.md's worked
examples still read `--form figuration`, which throws. Pre-existing T10 drift, a survey
rather than an edit, deliberately not folded in.

NOT closed: the operator's other half -- a prelude that actually arpeggiates. That is
route C or the prelude_arch restoration in its own session; route B stays refused.
