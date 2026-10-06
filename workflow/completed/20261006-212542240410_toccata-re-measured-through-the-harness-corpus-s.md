## 2026-10-06 (21:25) — toccata re-measured through the harness; corpus segmentation witness (915/808/810) fixed

Two threads, both on the operator's "both, go".

1. Toccata measurement re-done through the decorated corpus (operator: "the code to do all that should
already exist"). tools/toccata_measure.py is now a thin reader of tCadence / tSlice / tNoteDeco over the
hand cuts; texture per window is form_digest_cli's, Tier 2 is run_cli's. Corrections to the design
(toccata.md S2.3, S2.5): the first draft's seam claims (FREE lands on V, Adagio half-closes) came from an
ad hoc last-onset bass reading and are WITHDRAWN -- 16 stated section closes, 14 IAC/PAC tonic, 1 HC (915's
first Adagio into its fugue), 1 unclassified. Chords by sounding slices: the Adagio is the chordal section
(>=4 sounding at 40-62% of onsets), fugues 0-22% (915: 43%), the free line ~0. Chords inside one voice
already exist (the duetto's Device D, equal-duration double-stop; voice_line head, D008, chord_group,
humanisation/chords.py) -- T1 widens that path; D008 is the wall named (operator: "chords in the same will
probably trigger a checker"). Final aim recorded: the four-voice toccata, four as ceiling (S0).

2. Corpus: E18's premise (same ordinal = same music) measured false where two source families segment a
work differently. Witness = a stated-ordinal movement whose 12-pitch opening run recurs in another family's
movement at a different ordinal: BWV 807, 808, 810, 895, 915 (808's Gigue counted twice and titled Gavotte I
= #0217 returned; 810's Gigue displaced Passepied II; 915/1 contained 915/2). New
src/corpus/tools/canonical/segmentation_witness.py: coarser family barred, or the host file where the cuts are
equal (895). canonical_select drops barred candidates (SELECT_VERSION 2.1.0 -> REBUILD); certify invariant 15e
gates it; 3 new fixtures (reject, same-family da capo negative, three-family refusal). Predicted 7 barred / 4
preferred moves; the rehearsal build in the worktree (13 min + certify GREEN, 0 violations) moved exactly 4 of
1351 sets (808/5, 808/6, 810/6, 915/1), every other movement id unchanged. Docs: canonical_entity_model E18
amended, canonical_corpus_spec inv 15 prose written (15a-e), canonical _readme, bach_catalogue note. Stale but
not load-bearing: data/mined/nvoice/populations/populations.yaml lists 915.1 (movement 1010) in a metre-change
REFUSAL census; no population member moves; it re-derives at its next re-stage. Main checkout's canonical.db
not yet rebuilt (the resweep holds the machine).
