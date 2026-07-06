"""Mine invertible subject+answer+countersubject pairs from real Bach
expositions -- the mined replacement for the CP-SAT subject generator.

Bach's counterpoint is invertible by construction, so a mined pair is ADOPTED
and VERIFIED (D013 parallel-clean), never solved. `MinedSubjectSource` is a
drop-in `subject_source.SubjectSource` backed by the committed
data/mined_subjects/*.note fixtures.
"""
