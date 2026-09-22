## 2026-09-20 (19:37) — 0506 landed -- a written .brief re-composes, and its derived fields are verified rather than obeyed

The fork this finding asked for, answered: a `.brief` both RECORDS and COMMANDS, and the two are
told apart by AUTHORITY rather than by which keys the file carries. The dump keeps every field --
it is still the provenance record D003/#0377 requires -- and the keys the SEED derived are legal
input that the resolver VERIFIES instead of obeying. So the file re-composes, and it can never
contradict its own seed: a recorded value that disagrees with the resolution refuses, naming the
field and both values.

That is deliberately NOT the "allowlist grows into a full override surface" branch the finding
warned about. Nothing a brief can COMMAND has changed.

Three parts. `brief_keys.RECORDED_KEYS` names the seventeen ResolvedBrief fields the dump writes
that no reader reads as input, plus `drawn_subject` (the dumper's own provenance key, naming a row
the resolver has not drawn yet, so legal and unverified there). `brief_recorded.
assert_recorded_agree` runs at the end of `resolve` and compares through `brief_dump.brief_mapping`
-- the same projection the dumper writes, so YAML's own round trip (Fraction -> str, tuple -> list)
cannot read as a disagreement. And `brief_mapping` speaks the INPUT vocabulary: it writes the Form
axis as `form:`, not `composition_model:`, which is the retired name every `.brief` was being
refused on at its own first field.

ONE MORE COLLISION THE ROUND TRIP EXPOSED, not in my original report. A consort-scored genre dumped
BOTH `consort:` and the `instrumentation:` it resolves to, and the resolver refuses a brief naming
both. So sinfonia and cello_prelude were still unloadable after the nineteen keys were fixed. The
consort IS the record of the scoring, so the mapping drops the derived list when a consort names it.

Verified by composing then re-composing the written file across seven genres -- invention, duetto,
sinfonia, canon, minuet, cello_prelude, toccata_prelude, plus prelude: .note byte-identical in every
one, and for the prelude the RE-WRITTEN .brief is byte-identical too, so the file is a FIXPOINT, not
merely loadable. Composing itself is untouched: prelude, invention and sinfonia at C/1000 are
byte-identical to master.

`tests/brief_round_trip_test.py` is the test this finding said was missing: the round trip per Form
family, the fixpoint, the consort collision, and a reject fixture that edits tempo_bpm to 999 and
requires the refusal (it fires: "the brief RECORDS values this resolution does not derive:
`tempo_bpm` says 999, resolved 84"). `brief_keys_test` gains the rule that no key may be both
RECORDED and input, and its two-way allowlist proof now expects the recorded set alongside
READ_BY_CONCATENATION -- both are read by iteration, which the AST scan cannot see as a literal.

#0478's premise is restored as a side effect and its finding says so: a re-compose really does read
the file's metre now, which is exactly what the pin landed this morning makes reproduce.
