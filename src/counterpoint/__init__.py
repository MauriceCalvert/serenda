"""The counterpoint solver: feasible set = the subject-legal set.

A fresh package (docs/Tier3_Design/counterpoint_solver_legal_set.md). Two or three
voices on a fixed realised-pitch cell grid; every CP-SAT hard constraint admits exactly
the counterpoint-clean subject set -- no stricter, no looser -- for a given
harmonic frame and a corpus-grounded duration window. Taste is a separate
selection layer, never a constraint here.

Copy-and-adapt only: this package reuses the shared domain that lives OUTSIDE the
subject generator (theory tables, the check_piece realised detectors, the
slot/grid types, ResolvedBrief) and NEVER imports src/subject_generator (operator
ruling 2026-08-17: the old SG is being phased out; a new import into a doomed
package is forbidden).
"""
