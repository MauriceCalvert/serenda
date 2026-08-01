## 2026-08-01 (18:43) — Movement key gets the metre's catalogue-first treatment (#0241)

The operator reported the Bach inventions mis-keyed: BWV 775 is in D minor and
was labelled C. Scanned the catalogue and canonical.db against Wikipedia's
Inventions and Sinfonias list.

THE PREMISE DID NOT HOLD. `docs/Tier6_Reference/bach_catalogue.yaml` is correct
for all 30 works (BWV 772-801), and so is `tWork.work_key` -- BWV 775 reads
`D minor` in both. There was nothing for Wikipedia to correct.

The wrong label came from `tMovement.key_sig`, and it was not an invention
problem. `catalogue_parse` parsed the catalogue key into
`CatalogueMovement.movement_key` and `file_plan` then passed only
`record.time_sig` into `plan_metre`, dropping the key on the floor. `plan_metre`
therefore had nothing but the MIDI key-signature byte and returned it raw in all
three branches -- while giving the METRE strict catalogue-first precedence with
`metre_authority` recorded. `tMovement` carries `ordinal_authority`,
`title_authority` and `metre_authority`, and stored the key bare.

Measured on the built corpus, over the 184 single-movement works whose catalogue
key is one clean major/minor key: 74 (40%) of the stored keys CONTRADICTED the
catalogue. Independently, 352 (work, ordinal) pairs had two source files
disagreeing with each other -- BWV 526/528/537/538 disagree exactly along the
relative-major/minor axis, which is the byte being a signature rather than a key.
223 of 1322 preferred movements were labelled exactly `C`, the sequencer's
zero-accidental default.

Filed as #0241. Offered four fix shapes; the operator ruled for one: give the key
the metre's treatment, leave `key_sig` alone.

BUILT: `plan_key.py` (new, pure) returning `KeyPlan(key, authority)`, ranked
catalogue > midi > withheld, converting a mido signature name into the
catalogue's engraved spelling so `decorate_key.parse_key` reads one dialect
(L017) and throwing on a byte it cannot parse rather than defaulting (L021).
`file_plan._catalogue_key` resolves which catalogue key applies -- a movement
record's own, else the WORK's but only where the catalogue divides the work into
no movements AND the file plans exactly one, so a cantata's inner aria never
inherits the opening chorus's key. `tMovement.key` + `key_authority` with a
schema CHECK tying them, surfaced on `vMovement`, registered in
`certify_fields`; `WorkRef` carries `work_key`.

VERIFIED: scoped build of the 30 invention/sinfonia sources through the whole
chain including decorate and interpret, `canonical_certify` GREEN (0
violations). All 30 carry the catalogue key with `key_authority = 'catalogue'`,
matching Wikipedia exactly; BWV 775 reads `D minor` with the byte `C` still
recorded beside it. 8 new checks, mutation-checked -- removing the divided-work
guard, removing catalogue precedence, and defaulting an absent signature to C
major each fail the suite. tests/corpus + tests/analysis: 639 passed, 28
skipped. lawcheck and validate.py green.

Also closed a trap in `schema_fixture`: the constraint stripper is line-based,
and a comment parked among a table's constraints survives the strip and blocks
the dangling-comma repair, surfacing as `near ")": syntax error` in an unrelated
fixture. Found by hitting it; now asserted with a message that names the fix.

NOT DONE: the shared `corpus/canonical.db` still holds the old values -- it is
main-checkout only and gitignored, so a full `build_canonical.cmd` is required
after this merges. The operator declined the other three options: moving the
byte to a `tMovementKeySig` relation, dropping `key_sig` from `vMovement`, and
correcting the filename-derived titles (`No.4 in D` still titles the D minor
invention, because `plan_title` falls through to the filename for a
single-movement work and the filename drops the mode).
