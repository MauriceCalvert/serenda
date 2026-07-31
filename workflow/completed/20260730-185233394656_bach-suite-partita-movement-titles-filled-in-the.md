## 2026-07-30 (18:52) — Bach suite/partita movement titles filled in the catalogue

Filled the missing movement titles for the Bach suites, partitas and lute suites as
DATA in `docs/Tier6_Reference/bach_catalogue.yaml` -- 166 `kind: movement` records over
28 works, covering 146 of the 403 movements `canonical.db` carries with no
`movement_title`. `canonical.db` was NOT rebuilt (operator hold) and could not have
changed anyway: `catalogue_parse.parse_catalogue` skips every non-`work` record, so the
catalogue is the source of truth waiting for a consumer.

Works: BWV 526, 807, 808, 809, 810, 811, 812, 814, 815, 817, 818a, 819a, 820, 821, 822,
823, 824, 825, 826, 827, 828, 829, 830, 832, 833, 995, 996, 997.1. A work is written as
a complete 1..N run, not just its blanks, because within a suite the ordinals only make
sense as a whole -- which is how the four mislabelled movements below surfaced.

SOURCES (per work, so a later reader can re-check)
  English Suites BWV 806-811 -- Wikipedia, "English Suites, BWV 806-811"
  BWV 807 movement list incl. "Les agrements de la meme Sarabande" -- IMSLP /
    pianolibrary.org, English Suite No.2 in A minor BWV 807
  BWV 808, 811 -- IMSLP, English Suite No.3 in G minor / No.6 in D minor
  French Suites BWV 812-817 -- Wikipedia, "French Suites (Bach)"
  Partitas BWV 825-830 -- Wikipedia, "Partitas for keyboard (Bach)" (verbatim lists)
  BWV 821 -- IMSLP, Suite in B-flat major BWV 821
  BWV 822 -- IMSLP / bachvereniging.nl, Suite in G minor BWV 822
  BWV 995, 996, 997 -- IMSLP, Suite in G minor / E minor / C minor
  BWV 526 -- IMSLP, Organ Sonata No.2 in C minor BWV 526
  BWV 818a, 819a, 820, 823, 824, 832, 833 and every partita -- corroborated by the
    MIDI track-0 names inside the sources themselves, e.g. bwv0827_03.mid carries
    "BWV.827/3    Partita #3 <Corrente>". These agree verbatim with the Wikipedia
    partita lists everywhere the two overlap, which is what makes them usable where
    Wikipedia is silent.

VERIFICATION (every record, before writing)
  * movement COUNT against canonical.db. Where a source lists more items than the corpus
    encodes, the corpus merged an adjacent pair into one file: BWV 812/4, 814/5, 819a/5,
    825/5 "Menuet I and II"; 822/5 "Menuet I, II and III"; 995/5 "Gavotte I and II";
    820/3 "Menuet and Trio"; 817/5 "Polonaise and Menuet" (the source file names itself
    "BWV.817/5,8", i.e. two non-adjacent movements concatenated). No count was padded or
    truncated to fit.
  * ordinal->name corroborated per movement by time signature, span in quarters, note
    count and a Krumhansl key estimate.
  * the two ornamented sarabandes (807/5, 808/5) proved by bar-by-bar bass comparison
    against their own sarabande: identical span, identical bass (56/56 and 48/48 bars),
    more notes. 811/5 "Double" likewise (48/48 bars, same span, 37/48 bass identical --
    a double thins the bass in places).
  * BWV 810/6 is E MAJOR against the suite's E minor -- Passepied II, not the Gigue the
    filename claims.

DEFECT FOUND -- finding #0217 (open, medium)
Two MIDI collections of the English Suites disagree on movement count and the build
merges them BY ORDINAL, so four movements carry a title from the wrong piece:
807/6 (is Bourree I), 808/5 (is Les agrements de la meme Sarabande), 808/6 (is
Gavotte I), 810/6 (is Passepied II). The catalogue records now state the truth; the DB
still does not.

LEFT OUT deliberately
The toccatas (910-916), keyboard sonatas (963-966), organ concerti (593, 594, 596, 597),
the Capriccio BWV 992 and the free-standing dances are NOT suites and their movement
headings are tempo markings or programmatic captions -- a different sourcing question,
and the catalogue header rules tempo markings out as genres. BWV 821 was included only
because IMSLP names all five of its movements; its section stays `fragment` (doubtful
work) as the catalogue already had it. No movement was named from its position in the
standard allemande-courante-sarabande-gigue order.

CHECKS  tests/corpus/canonical_catalogue_test.py 12 passed; validate.py OK (209
findings); lawcheck clean on both touched files.
