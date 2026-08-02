## 2026-07-23 (14:25) — Tier-2 T5: theme + vocabulary (mined cells + TF-IDF distinctiveness)

Built Tier-2 layer 5 (spec bach_clean_decoration_interpretive.md T5): thematic layer +
mined-cell vocabulary, as dated-snapshot parallel tables keyed to tPiece.ID (never mutates
tNote). Designed via a 3-agent understand workflow (cell machinery + theme machinery +
TF-IDF, grounded on nct_scratch.db).

VOCABULARY (tCell + tCellOccurrence) -- analysis/interpret/:
- cells.py: cell = directed-semitone interval n-gram (n=3) from tNoteDeco.mel_interval per
  (piece,voice) ordered by rawOffset, segmented on None (voice-line boundary).
  Distinctiveness = idf=ln(N/df), df = distinct pieces containing the cell -- DF-ONLY (no
  tf weighting), so a fingerprint repeated inside one witness still scores distinctive.
  label: genre-general if df>=5% of pieces (idf<=ln20), else distinctive.
- cells_schema.py / cells_build.py: tCell(n,intervals,df,tf,idf,label) + tCellOccurrence
  (cell,piece,voice,off_lo,off_hi); two-pass driver (aggregate df, then locate).
  Grain chosen n=3 over n=4 on the df-spread (n=4 -> 53% one-witness, "distinctive" becomes
  near-trivial; n=3 gives a meaningful genre-general band).
- Full corpus: 26,854 cells, 1,032,211 occurrences. 93.4% distinctive / 6.6% genre-general
  (1,778 cliches). Top cliches are exactly stepwise descents/turns: (-2,-1,1) df=850,
  (-2,-2,-1) df=847 (idf~0.04); one-witness fingerprints are wide-leap idioms (high tf,
  df=1), correctly distinctive.

THEMATIC (tTheme) -- analysis/interpret/:
- theme.py: head = opening HEAD=5 intervals of the earliest-onset voice; subject = head
  restatement (exact = same directed intervals conf 0.85; contour = same up/down signs conf
  0.5, gated to a SHAPELY head so a bare run doesn't flood); answer = first entry in another
  voice. theme_schema.py / theme_build.py.
- Full corpus: 882 heads, 30,280 subjects (3,022 exact / 27,258 contour), 735 answers;
  735/882 (83%) pieces imitative. BWV0781 surfaces head(S)+answer(B off 1.12) invention
  structure. DEFERRED (finding 0190, verify tail): episode / ritornello / countersubject.

Falsifiable validators (E007), 11 tests each with reject fixtures: single-witness cell ->
distinctive (+ ubiquitous -> genre-general + df-only-ignores-tf + n-gram span +
voice-boundary segmentation); exact/contour restatement + shapeliness gate; answer only on
real imitation (reject: non-imitative -> head only). Lawcheck clean.

Run order: decorate -> interpret/build -> harmony_build -> nct_build -> cadence_build ->
cells_build -> theme_build (--run-date). NOT committed; awaiting approval. REMAINING Tier 2:
T6 classification (form-type/idiom/texture) -> T7 certify.
