## 2026-08-01 (17:05) — Closed #0234: the miner reads the canonical compound-metre predicate

mine_pair called theory.metre.is_compound_metre; the local copy is deleted.

The copy read `den == 8 and num % 3 == 0`, dropping the canonical predicate's `num > 3`, so
it called simple triple 3/8 compound and refused every 3/8 exposition. Two predicates for
one concept, disagreeing, with the wrong one deciding what may be composed -- and the
canonical one states the case explicitly in its own docstring ("Simple triple 3/8 (a single
beat, numerator 3) is NOT compound"). The stated reason for the exclusion, that the cadence
engine has no compound realisation, is untouched: 6/8, 9/8 and 12/8 are still refused.

FIXTURES. A synthetic 2-voice exposition built once and re-metred per check: a rising
hexachord answered an octave below against a descending countersubject, so the pair is D013
parallel-clean by CONTRARY MOTION rather than by luck, and diatonic in C so the chromatic cap
is not in play. A 4/4 control makes a None from a metre check mean "the metre was refused"
rather than "the fixture was flawed".

The check that matters is the one that proves the fixture DISCRIMINATES: it restores the
deleted predicate by monkeypatch and asserts the fixture flips with it -- 3/8 True->False,
9/8 False->False, 4/4 True->True. Measured exactly that. Without it, "3/8 now mines" would
pass just as well against a mine_pair that accepted anything.

WHAT THIS DOES NOT DO, recorded in the Resolution because the finding overclaimed it. "Buys
back BWV 774 and 777" is true of this gate only. Two blockers still stand between a
canonical movement and mine_pair, both on #0235: there is no canonical.db -> .note writer,
so no fixture for either invention exists; and canonical_reader emits no
inferpitch/infermode, while _major_root refuses a header without infermode == 'major' before
the metre is ever read. The honest statement is that 3/8 is no longer refused FOR BEING
COMPOUND.

13 checks green over the miner and the metre helpers, lawcheck clean, validate.py 227.
