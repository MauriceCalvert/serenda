## 2026-08-01 (01:06) — Discovery artefacts carry their corpus stamp; the misjoin hazard is gated

#0201's SAFETY half built; the regeneration half stays open and ear-gated.

A discovery artefact now carries the corpus its ids came from. This matters more than it did
when the finding was written: the committed grammar members span piece_id 45..1877 and
canonical.db's vMovement spans 1..1976, so every stale id now resolves to a real -- and
different -- movement. That is a wrong answer, not an error, and it was unguarded.

write_discovery/read_discovery make the file {corpus, pieces}. The reader accepts the legacy
bare list and returns a None stamp DELIBERATELY, so an unstamped artefact fails at the
provenance gate, which names the problem, rather than at a KeyError, which does not. Phase 6
emits through it; confirmed live -- detected_raw.json now carries all five derivation stamps
and the engine reaches GREEN.

6 checks. The reject fixture is the unstamped-against-canonical refusal, which is the whole
reason the legacy shape returns None rather than raising; a second covers the subtler case of
an artefact stamped with a DIFFERENT generation, which is exactly what a rebuild produces.

The engine's FLAGS entry was corrected with it -- discovery_io's WRITE half is exercised now,
its READ half is not, and the declaration says so instead of claiming the module is untouched.

This does NOT close the finding. The committed grammars are still unstamped and still carry
ids in the live range; replacing them is the ear-gated step. What changed is that the gate now
refuses them the moment anything reads them against canonical.db -- loud, rather than silently
wrong.
