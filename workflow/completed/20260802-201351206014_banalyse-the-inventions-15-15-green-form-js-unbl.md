## 2026-08-02 (20:13) — banalyse the inventions: 15/15 green, form.js unblocked (#0270), launch path filed (#0271)

Ran the `banalyser` skill at default (`grammar`) depth over `--genre invention` --
BWV 772-786, all fifteen, from worktree `s/banalyse-inventions` with SERENDA_CORPUS
pointed at the main checkout.

ENGINE. `analyse.cmd --genre invention --name inventions` GREEN, 8 phases, 15/15
movements selected, barred and two-streamed. genre_bound: 598 of 1313 movements carry
no catalogue genre, so the slice is a LOWER BOUND -- but #0252's rule 2 has landed, so
the invention tier is addressable at all for the first time (`--genre invention` = 15,
where the finding measured 0). Corpus stamp: canonical.db, decorate/load/pin/quantise/
select @2.0.0 @2026-08-02T17:45:33.

TWO DEFECTS, BOTH FOUND BY TRYING TO RUN THE THING.

#0270 (high, IMPLEMENTED) -- `form.js` has shipped UNPARSEABLE since b9658f70. Line 97
is a backtick-delimited template literal whose prose contains a literal backtick pair
("Say `no return stated`"): the inner backtick closes the template and the file cannot
parse. Half the default depth, and all of `structure` depth, has been dead since it was
written. The escape is the fault; NOTHING LOOKING is the defect -- a workflow script is
not Python, nothing imports it, and it is first evaluated when an operator launches a
banalysis, so `grep -rl workflows tests/` returned nothing. Fixed at source, and
`tests/analysis/workflow_parse_test.py` added: parses every workflows/*.js in the
runtime's shape (strip `export`, wrap in an async function so top-level `return` is
legal; node gated by shutil.which exactly as LilyPond is), with THREE reject fixtures --
the nested backtick, a TypeScript annotation, an unclosed template -- so the checker
fails its own tests if it accepts everything.

#0271 (medium, OPEN) -- the launch the skill documents is refused on Windows. The
working tree is CRLF (correctly: blob is LF, `core.eol` defaults to native) and the
Workflow permission layer rejects control characters BEFORE parsing, so `{scriptPath:
src/analysis/workflows/form.js}` never reaches #0270's syntax error. The two masked each
other. Ran from LF copies. Fix direction stated (pin the scripts eol=lf / emit LF copies
from run.py / document only), not ruled -- .gitattributes is repo-wide policy.

WORKFLOWS. opening.js and form.js, 26 agents each, 0 errors, 0 empty. Both results
contract-validated through dossier.py.

VERIFICATION EARNED ITS KEEP. form: 3 PARTIAL, 1 REFUTED ("Fixed-grid canonic pairing" --
the entry-gap profile is a fugue's, not a canon's; one quoted phrase traced to no file in
the run). opening: 1 REFUTED, 2 PARTIAL -- the "Figuration exchange, NO SUBJECT" archetype
was falsified at byte level (BWV 784 imitates at the octave a half-bar apart, every MIDI
number +12 and every duration identical), and "whole-bar lag" was measured at exactly 2.00
bars in all three exemplars. Struck from the form taxonomy: "currency NEVER changes"
(7 of 15 change it mid-piece), "no boundary legible from rhythm", and the universal
2-4x terminal brake (only 5 of 15; 1366 does the opposite).

TWO RESULTS BEARING ON THE HARMONIC-FABRIC CAMPAIGN, arrived at independently from this
slice. (1) Root-motion census over the fifteen openings: falling-SECOND sequence is the
engine in eight, no root motion at all in five, descending fifths in only TWO -- and both
enter the circle late. Step-motion outnumbers fifth-motion four to one; the form lens says
the same from the other end (chains run 2-4 links, quarantined to entry-free episodes,
always exiting by step or third). "The circle is punctuation and intensification, never
fabric." (2) "Tonic-withheld bass": the lower stream does not seat the tonic pitch class
for most of the movement -- in 13, 1369, 1371 and 1373 it never appears as a window bass
root until the close. The dossier names this the strongest single correction available to
our root-anchored bass seat, which is #0264/#0265's subject.

DOC DRIFT CLOSED. analysis_harness.md §15a and the skill's step-4 block both named a
single dossier.md/result.json; `grammar` and `full` depth run TWO workflows returning two
results against two contracts. Both now specify `<kind>_dossier.md` / `<kind>_result.json`
with args.json and corpus_stamp.json shared and unprefixed. Committed at
docs/Tier3_Design/inventions_analysis/.

NOT DONE, deliberately: no grammar scaffold (that is `full` depth, and the surface figures
are authored by hand either way); the mining legs stay unwired (#0201/#0204, operator-gated).
The distinctiveness labels in both dossiers are AGENT JUDGEMENTS, not the TF-IDF that #0268
says has never been built -- read them as such.
