## 2026-08-02 (18:12) — Cleanup sweep committed; 5 dead finding links repointed and a checker filed for wiring

Ran cleanup.py and landed it, then swept the damage it does silently.

THE SWEEP. 198 renames, all pure (git reports R for every one; no content or
line-ending touched):

  log entries   114 older than the 2 most recent dates -> archive/completed/
                52 remain live (20260801-20260802)
  findings       84 closed -> findings/archive/
                74 implemented + 6 wontfix + 4 superseded; 22 open remain

validate.py 259 findings valid, todo.py 22 ready / 0 blocked across the move --
FindingStore reads both directories, so id-uniqueness, #id references and
blocked_by integrity are untouched by where a file physically sits.

WHAT THAT TOLERANCE HIDES. The one thing an archive move DOES break is a
markdown link naming the live path, and nothing anywhere checked it. Measured on
master BEFORE this sweep: two links were already dead --
workflow/baselines/README.md -> #0023 and #0026, archived by an EARLIER
cleanup run and unnoticed since. This sweep would have added three more (#0136,
#0167 in the gigue spec, #0251 in the pipeline plan). So it recurs every sweep
and had never once been caught.

All five repointed to findings/archive/. The baselines README also called #0023
and #0026 "(open)" when both are implemented -- the same staleness, fixed in the
same pass.

THE CHECKER. workflow/tools/finding_links.py resolves each link against the
linking file's own directory, the way a renderer does, and names where the file
actually went so the message carries its own fix. 24 links, 0 broken. Four
reject fixtures (E007), including the no-op direction so a checker that rejects
everything cannot pass.

WHY IT IS NOT WIRED, AND WHY THAT WAS THE RIGHT CALL. Its natural home is
validate.py, which pre-commit runs. The one-line import plus one-line call
tripped four lawcheck violations that PREDATE it: L001 try/except at :16, L016
print at :61/:63/:65, all on master. Lawcheck only inspects CHANGED files, so
validate.py has been quietly red for as long as nobody edited it -- the same
class as #0250.

Clearing them cascades: the prints are mechanical (cleanup.py already uses
sys.stdout.write with an explicit "(L016: not print)" comment three files away),
but the try/except is not. Catching graphlib.CycleError is how graphlib signals
a cycle at all; CLAUDE.md permits try when "absolutely necessary" and lawcheck's
L001 admits no exception. Rewriting it means replacing working, exercised code
with a hand-rolled peel -- and _cycle_errors has NO fixture constructing a real
cycle, so the rewrite would be unverified against the single case it exists for.

That is a follow-on fix on a follow-on fix, which the way of working names as a
hard stop. Filed as #0266 with both options and their costs stated; the L001
half is the operator's question, not the implementer's. Until it is ruled,
cleanup.py's docstring and workflow/README.md both instruct running the checker
by hand after every sweep, and both say the instruction is temporary.

STILL OPEN BY DESIGN: every doc link to an OPEN finding is a future breakage,
since closing it archives the file. The checker turns that from silent into
loud; it does not stop it happening. Linking by id alone would, and is a bigger
change than this sweep warranted.
