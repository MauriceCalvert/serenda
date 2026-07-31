## 2026-07-30 (19:04) — Finding #0218: catalogue movement records cannot reach a D2 family work

Filed #0218 (open, medium) out of the BWV 997 hole found while joining the new
suite/partita movement records to canonical.db.

ROOT CAUSE (not what it first looked like)
Not a work-identification bug. `work_identify._family_work` is doing exactly what
ruling D2 tells it to: a BWV number whose catalogue rows are ALL versions gets a
family tWork (variant '', catalog_row NULL) because picking a version would be
defaulting. The music hangs off the family work, correctly.

The gap is that `bach_catalogue.yaml` can only key a movement under a work key the
FILE carries -- and for those numbers the file carries only `997.1`, `997.2`. The
catalogue names the version, the movements live on the family, and no rule anywhere
bridges the two. The rule is missing from the DESIGN (canonical_corpus_population.md
D2 says nothing about movement records), not just from the code.

SCALE  25 family works carry 147 movements -- BWV 245 (30), 244 (18), 205 (15), 1080
(11), 243 (11), 207 (8), 1025 (7), 1006/1019/997 (5 each), ... And the mirror check
is the sharp one: of 139 versioned tWork rows, ZERO carry a single movement. The only
keys the catalogue can write are all empty.

WHY NOW  Nothing consumes movement records yet (catalogue_parse returns only
CatalogueWork), so nothing is broken today. That is the argument for settling it
before a consumer exists: a title pass on the obvious (catalog_number, variant,
ordinal) join drops 147 movements and REPORTS SUCCESS.

MEASURED  Of the 166 movement records added on 2026-07-30, 161 join and 5 do not --
the five BWV 997 records, exactly this shape. The join also surfaced 7 title
disagreements: the four #0217 mislabels (807/6, 808/5, 808/6, 810/6) plus three
benign spelling variants (Corrente/Courante, Giga/Gigue, and a "Passagio" typo in a
filename). A title pass therefore needs a stated precedence rule -- catalogue over
filename -- which is what #0217 already argues for.

FIX DIRECTION (not applied)  Resolution belongs to the movement consumer, not to
work_identify; D2 is right and should not move. Exact (catalog_number, variant)
first; on a miss, if the versioned work carries no movements and exactly one family
work exists for that number, resolve to it -- D2's own logic run backwards; assert on
anything else, because a number with two movement-carrying candidates is a real
ambiguity. Whatever is chosen gets written beside D2 in the design doc.

CHECKS  validate.py OK (211 findings); lawcheck clean on the new file. No code
changed.
