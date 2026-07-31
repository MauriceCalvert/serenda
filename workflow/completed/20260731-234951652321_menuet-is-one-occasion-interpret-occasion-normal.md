## 2026-07-31 (23:49) — Menuet is one occasion: interpret_occasion normalises the last unmapped pair

interpret_occasion._FORMS normalised every spelling pair it names except the first: minuet
mapped to itself, so occasion carried two names for one dance -- against the table's own
docstring. A consumer following that docstring and selecting occasion = 'menuet' lost a
movement, and the query succeeded.

minuet -> menuet now, as chaconne -> ciacona and giga -> gigue already did, and the
unreachable minuet member is dropped from interpret_class._DANCE. INTERPRET_VERSION 2.1.0
-> 2.2.0.

The compensating duplicate is the part worth naming. _DANCE listing BOTH spellings is why
nothing downstream ever broke, and therefore why the split survived: a set member that
cannot fire is not harmless, it silently absorbs a vocabulary split instead of exposing it.

5 pure checks, no corpus needed. The reject fixture was proven: replayed against the
pre-fix table it fails on the first pair while every other pair passes. One honesty note
kept in the test -- the unreachable-member check is NOT a reject fixture for the original
defect (pre-fix, minuet WAS a _FORMS value, so the difference was empty and it passed); it
guards reintroduction, and says so rather than claiming a falsification it lacks.

The data reach cannot be in this commit and the reason is structural, not a shortcut:
occasion is written by the interpret pass, the DBs are main-checkout only, and only the
canonical pipeline may write canonical.db. This branch writing the main checkout's DB is
what the worktree rule forbids; the main checkout's CLI would run the OLD code. So: merge,
then rebuild. Expected delta menuet 28 -> 29, minuet 1 -> 0. The version bump is what makes
the interim code/DB disagreement legible instead of silent.
