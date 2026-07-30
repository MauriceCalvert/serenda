## 2026-07-30 (18:27) — Bach catalogue converted to YAML: section, genre, BWV-sorted

Operator asked for four things on the catalogue: movement titles are often empty, we need
a genre, the reference doc needs a genre column and must stop truncating on the right, and
the BWV should not be repeated in titles. This entry lands the first half -- the format and
the parser. The Wikipedia dance names are a separate pass by operator ruling.

TWO OF THE EXAMPLES DID NOT RESOLVE, but the diagnosis behind them was right. BWV 595 is
catalogued as a Concerto for solo organ, has one source file and ZERO movements; BWV
1245-1251 are neither BWV numbers present (highest is 1179) nor movement ids (highest is
1234). The pattern described -- a prelude-and-fugue whose two ordinals carry no titles --
is real and sits at BWV 531-552. Reported rather than papered over.

MEASURED FIRST. 403 of 1226 movements (32.9%) carry no title, and they split by fix route:
~70 derivable from a paired work title (ordinal 1/2 of "Prelude and Fugue"), ~58 derivable
from the ordinal (Goldberg -> "Variation N", Sarabanda con Partitis -> "Partita N"), ~180
suites/partitas needing external dance names, the rest odd. So a third needs no research.

THE BWV-REPETITION ITEM WAS AIMED AT THE WRONG FILE. Only 11 catalogue titles mention a
BWV and every one is a CROSS-REFERENCE to another work ("Cantata model for BWV 248VI",
"previous Prelude to BWV 902/2"). My first pass stripped them and produced "Cantata model
for"; the transform was dropped. The redundant self-repeats are in the CORPUS movement
titles derived from filenames: 164 cases, 144 repeating their own number ("No.13 in A,
BWV784" for catalog_number 784) and 2 referencing another work, which must survive.

THE TRUNCATION WAS WIDTH, NOT STRUCTURE. All 1,917 markdown rows carried exactly 11 cells;
lines ran to 494 characters. The widest column was `DB ids` at 351 -- and it held bach.db
`tPiece.ID` values, which are dead (S12/S13), so it was both the cause and a live misjoin
hazard. Dropped. Longest YAML line is 215.

BUILT: `docs/Tier6_Reference/bach_catalogue.yaml` -- 1,901 records sorted by BWV, with
`section` (bibliographic, 100% assigned from the markdown's own headings, which the re-sort
destroys) and `genre` (musical form, 1,777 = 93.5%). The 289 BWV values that normalise to
no key ('161, v2', '232I e. v.') sort into a stable terminal block rather than being
interleaved at a guessed position. Genre rules: the term need not lead the title ("Secular
cantata", "Brandenburg Concerto"); a compound work is its own genre ("prelude-and-fugue",
not "prelude" -- a standalone prelude and the prelude OF a pair select differently); a
dash or colon separates a COLLECTION from the work, so "Inventions and Sinfonias No. 1 -
Invention No. 1" is an invention; "P. & F." is the WTC's abbreviation, 52 rows. TEMPO
MARKINGS ARE NOT GENRES (operator: "drop tempo, unreliable") -- allegro/adagio and friends
refuse rather than polluting the vocabulary. 124 records state no genre and are left EMPTY;
deriving one from the section would launder the section back in as independent evidence.

`catalogue_parse.py` rewritten markdown -> YAML. The contract did not move with the format:
only `kind: work` creates works, and a bwv that does not normalise is counted, never
guessed. `CatalogueWork` gains `section` and `genre`; `catalog_row` is now the 1-based
record index. New reject fixtures: a non-list catalogue, a catalogue with no work records,
and a numeric `bwv: 1027` (YAML reads it as int -- coerced, not crashed).

The markdown catalogue is DELETED, not kept alongside: two sources drift. Every live
reference repointed (canonical_build path, two test path constants, two docstrings, three
design docs); the archived and completed-log mentions stay as the historical record.

Closed two findings as a side effect. #0206 (the Coverage header over-counting its own rows
by one per table) is resolved by removal -- a YAML list has no table headers to miscount,
and its record counts ARE the counts: 1,379 + 271 + 251 = 1,901, exactly the numbers the
finding established against the header's claimed 1,917/267. #0205 (spec claiming 248
movement rows) was already corrected in the spec and is now confirmed against the file.

Checks: 300 corpus tests pass; lawcheck clean; validate.py OK (208 findings). Full suite
not run -- other changes are in flight.

Still open on this thread: fill the ~128 derivable titles, strip the own-number suffix from
the 144 corpus movement titles, add `section`/`genre` to `tWork`, and the Wikipedia dance
names. All of it needs a metadata pass to reach canonical.db without a rebuild.
