## 2026-09-21 (15:10) — Both inert-knob findings parked on the operator: #0381 has five homes, #0440 has none

Unattended drain of #0381 and #0440. Both are "built-but-inert knob" cases; both end
PARKED with assignee: operator, after every part that needed no ruling was done.

#0381 -- plan_root_pins. Repro re-verified and it is WIDER than filed: the realizer has
FOUR inline homes for the root-statement decision, not two. spun_support:190,
spun_suspension:167 and spun_leapbass:94 all pass state_root=(fig_is_upper and j == 0)
into spun_support._ranked_support_positions, and spun_peer:245 spells the same decision a
fourth way as is_downbeat and fig_is_upper (is_downbeat = j == 0 and not change_pcs).
spun_parallel has no root rule. Scope widened to name spun_leapbass and spun_peer.

Two facts decide the shape of the fix and neither was in the finding:

(1) A009 makes the obvious consolidation ILLEGAL, not merely undone. The executor must
not import the planner, statically checked, so the realizer can never call into
planner/root_pin.py. The only legal wire is planner -> plan-carried object -> realizer,
and none of the three modules in this territory owns that channel. There is therefore NO
provably byte-neutral wiring slice available here, which is why nothing was wired.

(2) The finding's "needs the operator's ear, not a byte-neutral wire" is true of only one
of the two wirings, and a decision taken since (prelude_voices.md S1.0, 2026-09-18) picked
the other: carry the per-family onset rule as planner data, which is note-identical by
construction. Wiring plan_root_pins AS BUILT pins every slot start and does move notes.

So the ruling owed is which of the two gets built -- (a) as built, ear-gated, one
before/after pair on prelude C seed 1000; or (b) the S1.0 wiring, no listen at all but it
belongs to the prelude-voices branch's build order. Recorded in the finding.

Also fixed: root_pin.py's module docstring still claimed Stage 2 was ahead of it. Stage 2
landed at 26352484 -- as the inline sort key, not as a read of RootPin. The docstring now
states the real build state, the five homes and the A009 constraint.

#0440 -- the four inert affect fields. Repro re-verified on today's tree: HOLDS exactly,
the only brief-path hits are the threading in brief_resolver.py:365-369 and the validation
in brief_resolver_affect.py:148-151; every other hit is an unrelated same-named attribute.

Three things the filed repro did not have:
- A second read exists now and is not a consumer: brief_keys.RECORDED_KEYS names all four
  and brief_recorded.assert_recorded_agree iterates that set (#0506, which post-dates the
  finding). That is what makes RETIRE non-free -- dropping the four from RECORDED_KEYS
  makes every .brief already written unloadable, the exact breakage #0506 was filed to end.
  A second small ruling hides inside the first.
- The chain BELOW notes_per_bar is dead too: rhythm_enumerate:158-190 derives a zone
  note-count window through rhythm_shape._derive_zone_note_counts:66, and the one
  production caller (gait_rhythm:68,89) passes note_count_range instead, so that branch
  never runs.
- domain_brief.py:59 says the BPM comes from "tempo_term x metre x notes_per_bar (#0065)".
  It does not -- planner/tempo.py:89 computes its own prevailing notes-per-bar from the
  base subdivision and the metre. That is the most misleading claim in the tree about this
  field. Same class: domain_instrument.py:14 calls max_leap_semitones a stylistic ceiling
  "clamped at generation" (nothing clamps), and domain_subject.py:160 says
  cell_sequenceability is weighted by sequenceability_weight (nothing weights it, and
  cell_sequenceability is itself declared and never read). All three are outside this
  session's territory and are named in the finding rather than edited.

Doc drift fixed in territory, no behaviour moved: the affects readme, the _READ_BY_PARSER
comment and subject_dcp_brief's docstring now say plainly that the four are parsed,
validated and recorded but shape no note. The readme keeps each gloss as what the field
MEANT, so neither ruling loses what it needs. subject_dcp_brief had them in the wrong
group -- "search-DOMAIN bounds" for fields that bound nothing; they are now listed as the
inert placeholders they are.

The full retire blast radius is tabulated in the finding, file by file, so the ruling
costs one sentence and the next session writes code and nothing else.

Gates: targeted pytest 49 passed (root_pin, affect_keys, subject_dcp_brief, tempo_term,
common_testing_builders); lawcheck exit 0; validate 489 findings valid. No compose: the
whole diff is comments, docstrings, a data readme and two finding files -- nothing can
reach composed output, so there was nothing to confirm.
