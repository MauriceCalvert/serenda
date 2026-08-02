## 2026-07-30 (16:18) — Corpus-provenance stamp: the S13 repoint prerequisite

The §13 consumer repoint had an unbuilt prerequisite: the id-carrying-artefact gate
rested on piece-id PORTABILITY (bach.db <-> bach_clean.db shared ids), and canonical.db
ends that -- movement ids are assigned afresh by the build, so a bach.db id read against
canonical.db resolves to a DIFFERENT movement. It is PRESENT, so membership cannot see
the fault. Nothing else could safely repoint until identity was checkable.

Built (new): `analysis/io/provenance.py` -- corpus identity as
`(schema, db_label, derivations)`, the schema probe, and artefact-side JSON round-trip.
`analysis/io/membership.py` -- the gate, identity FIRST then membership.

Two deliberate deviations from the S13 sketch, both recorded in the spec:

- `db_label` is the DB BASENAME, not its path. A path makes one corpus stamp differently
  per checkout -- a false mismatch that would fire on every worktree run and get the gate
  switched off. The basename still separates telemann.db from corelli.db, which for
  legacy is the only discriminator there is.
- identity is the whole `tDerivation` set, not `canonical_stamp` alone. `canonical_stamp`
  is one derivation id (the `select` pass) and does not move when `load` or `quantise` is
  re-run; `ran_at` is inside the identity so a rebuild at an unchanged pass version still
  invalidates artefacts mined from the previous id space.

Policy: an UNSTAMPED artefact is refused against canonical (unstamped means pre-repoint,
which means bach.db ids) and allowed against legacy (those DBs are untouched, their ids
stable). Requiring a stamp on legacy would break every live work-set for no safety gain.

`assert_pieces_present` moved out of `corpus_reader` -- it is schema-agnostic, so it did
not belong in the LEGACY reader, and it hardcoded `vPiece`, which canonical.db poisons by
design. The membership surface now follows the schema. `is_canonical_schema` moved from
`canonical_reader` to `provenance`: "which corpus is this" is the question that module
answers, and `stamp_of` asks it first. Six import sites updated.

Doc drift fixed in the same change (S13 was wrong in two places):

- "note-reading consumers are rewritten" predates `canonical_reader`, which returns the
  SAME frozen Piece/Row types -- so the repoint is a two-line reader DISPATCH per
  consumer, not N rewrites. `piece_digest.py` is the worked precedent.
- the deferred "decoration stack" list included `features.py` and `form_digest`, which
  are not decoration (no tables; they are what `run.py` imports). That bundling put the
  harness's own dependencies behind a deferral aimed at the Tier-1/Tier-2 table stack,
  which is why the harness still cannot read canonical.db although the bridge exists.
  Flagged as an open operator question, not silently re-scoped.

`workflow/todo.md` carries the remaining repoint order and the two blocking decisions.

Checks: 192 analysis tests pass against the real corpus (0 skips), of which 26 are the
new/rewritten provenance + membership checks; lawcheck clean on all 13 touched files;
lawcheck's own 41 fixtures pass; validate.py OK (206 findings). Falsifiability: the
reject fixtures discriminate rather than merely raise -- the unstamped-vs-canonical and
mismatched-stamp cases both use ids the target corpus HOLDS, so membership alone would
pass them and only the identity check fails them.

No audition: this is analysis-harness infrastructure and emits no music.
