## 2026-08-01 (01:48) — Two of #0199's three constants enforced, after measuring that they change nothing

#0199: the decisive measurement was run BEFORE writing code, and it settled two of the three.

Over all 48 shipped genre files the floor lifts the derived n_min in ZERO zones. So enforcing
FORT_MIN_NOTES and KAD_MIN_NOTES is a no-op on generated output -- it makes the specs true and
guards the future without moving a note, and needed no audition. Implemented.

The trap is avoided and PINNED: the floor is passed explicitly, never keyed off the zone
string. A check asserts the derivation takes no zone parameter at all, because
zone='fortspinnung' is an ORDERING mode for four non-subject callers -- gait_renderer_rhythm
twice, ground_bass_walk, rhythm_budget -- and a string-keyed floor would silently forbid their
1- and 2-note rhythms. Far larger blast radius than the constraint intends, in code with
nothing to do with subjects.

7 checks including the reject fixture and its complement (a generous zone must be UNAFFECTED,
which is precisely why no shipped genre moves). 55 rhythm regression checks green.

MIN_INDEPENDENCE_THRESHOLD stays open and is genuinely the ear-gated third: its equivalent
measurement needs subjects GENERATED, which is CP-SAT-bound -- 24 subjects across three genres
exceeded ten minutes without finishing. It cannot be settled by reading genre files the way
the note-count floors could.
