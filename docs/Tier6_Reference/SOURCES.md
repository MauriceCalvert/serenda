# Sources

Sérenda's rules, vocabularies and scoring are grounded in the
historical and modern literature on counterpoint, figuration and form.
These are the works it draws on. They are cited here as references; the
in-copyright ones are **not** redistributed with this repository.

## Treatises (primary)

- Johann Joseph Fux, *Gradus ad Parnassum* (Vienna, 1725). The
  species-counterpoint backbone. A public-domain early English engraved
  edition is included under
  `docs/Tier6_Reference/SourceMaterial/gradusadparnassum.txt` for
  convenience; it is out of copyright.
- Johann Joachim Quantz, *Versuch einer Anweisung die Flote traversiere
  zu spielen* (Berlin, 1752). Source, with CPE Bach, of the diminution /
  Manieren vocabulary behind `data/figuration/`.
- Carl Philipp Emanuel Bach, *Versuch uber die wahre Art das Clavier zu
  spielen* (Berlin, 1753).
- Heinrich Christoph Koch, *Versuch einer Anleitung zur Composition*
  (1782-1793). Phrase structure and the punctuation of cadences.

## Modern scholarship (in copyright -- referenced, not included)

- Joel Lester, *Compositional Theory in the Eighteenth Century*
  (Cambridge, MA: Harvard University Press, 1992).
- Job IJzerman, *Harmony, Counterpoint, Partimento: A New Method
  Inspired by Old Masters* (New York: Oxford University Press, 2018).
- Robert O. Gjerdingen, *Music in the Galant Style* (Oxford University
  Press, 2007). The schema vocabulary (Prinner, Fonte, Monte, ...).
- Sergei Taneyev, *Convertible Counterpoint in the Strict Style*
  (trans. G. Ackley Brower, 1962). The index-of-vertical-shift (Jv)
  arithmetic for invertible counterpoint.
- David Huron, *Sweet Anticipation: Music and the Psychology of
  Expectation* (Cambridge, MA: MIT Press, 2006). The voice-leading
  smoothness measure in the evaluation scorer.
- Carol L. Krumhansl, *Cognitive Foundations of Musical Pitch* (Oxford
  University Press, 1990). The key-profile correlation in the scorer.
- David Temperley, *The Cognition of Basic Musical Structures* (MIT
  Press, 2001). Earmarked for the post-v1 expectation modelling.

If you want the modern works, buy them -- they are worth it, and the
authors deserve the royalty.

## Datasets (included)

- `docs/Tier6_Reference/bach_catalogue.yaml` -- a J.S. Bach works catalogue with
  key, time signature and meter, built 2026-07-11 from public web sources. 1,901
  records (1,379 `work`, 271 `movement`, 251 `section`), sorted by BWV, each carrying
  a bibliographic `section` and a musical `genre`. Converted 2026-07-30 from the
  intermediate `bach_catalogue.md`, itself a consolidation of the original
  `bach_catalogue/` CSVs; both are retired and the YAML is the source the corpus build
  parses. Two provenances, both redistributable:
  - Work list (title/key/scoring/date, complete BWV) -- the English Wikipedia
    *List of compositions by Johann Sebastian Bach* (CC-BY-SA 4.0).
  - Per-piece time signature + meter + key signature -- parsed from digitised
    Humdrum **kern editions (craigsapp/{bach-370-chorales, art-of-the-fugue,
    bach-musical-offering}, humdrum-tools/{bach-wtc, inventions},
    musedata/{humdrum-bach-chorales-185, humdrum-bach-brandenburg}), aggregated
    by humdrum-tools/humdrum-data. These are free scholarly encodings of
    public-domain scores.
