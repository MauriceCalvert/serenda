## 2026-08-01 (21:24) — 0229 collateral -- check_l025 was written and never wired; lawcheck reported clean on it

fix(lawcheck): wire check_l025, which was written and never connected (#0229)

#0229's collateral section says "L025 has no checker". It does -- check_l025.py
exists, is written against `_thread_bar_octave` by name, and rejects it correctly.
It was simply never added to lawcheck_run._CHECKERS, nor imported by
lawcheck_test. So every lawcheck run since it was written reported clean on a
nine-line violation of all four of L025's clauses, and the module read as coverage
while proving nothing.

That is worse than the checker being absent: an absent checker is visible in the
directory listing.

The fix is the wiring plus the guard that makes it unrepeatable.
check_every_per_file_checker_is_wired derives the expected set from the directory
instead of listing it, so a checker written and forgotten fails immediately. It
earned its keep on its first run by catching check_m006, which is CROSS-FILE
(check_paths, run by lint_paths over the whole governed set) -- so the guard now
distinguishes the two wiring kinds rather than special-casing one module.

Three L025 checks: the reject fixture is `_thread_bar_octave` itself; the pass
fixture is ordinary octave arithmetic (a pitch-class fold, a GIVEN octave times
12, a distance measured in octaves) since only measure-then-move is forbidden; and
check_l025_is_live_against_the_real_module ties the checker to the live module, so
it must keep reporting figuration_spun_bar until that function is deleted. If it
goes quiet without the function going away, the checker was narrowed rather than
the code fixed.

Note this also means my earlier "lawcheck clean" runs this session were VACUOUS:
lawcheck_run lints the paths given as arguments and I passed none. Re-run properly
over every .py touched this session, it reports two M008 module-cap violations.

ornament_collapse_test was one, and it was mine: #0237's compound checks grew it
from 55 statements to 105. Split at the compound-ornament seam, which is a real
one (precedent #0210: test modules ARE governed by M008 and were split to comply)
-- ornament_collapse_test keeps the simple ornaments and the trill/mordent choice,
ornament_compound_test owns the approach-into-an-alternation case. The four-line
stream builder is restated in each rather than hoisted: the sibling-import
gymnastics a shared fixture module needed cost more than four lines are worth.

The other, canonical_certify.py at 116 statements, predates this session and
splitting the certify driver is a real refactor, not a tail to this commit.

758 analysis + corpus + lawcheck checks green.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
