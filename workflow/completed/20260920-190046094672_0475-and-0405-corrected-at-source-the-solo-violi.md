## 2026-09-20 (19:00) — 0475 and 0405 corrected at source -- the solo-violin keys, and the one WTC label that was wrong

Both are catalogue-data defects in one file, so they are one commit.

#0475: every movement of BWV 1001-1006 now carries a `key` in bach_catalogue.yaml -- 31 records.
Without one, a divided work's movement takes its key from the MIDI key signature in force, and
none of these sources sets the minor flag, so Bach's G minor sonata was stored in F major and
every Tier-2 layer that reads the movement key inherited the wrong tonic AND mode. The keys are
exactly the ones the finding's own sketch names: 1001 g/g/Bb/g, 1002 b x8, 1003 a/a/C/a, 1004 d x5,
1005 C/C/F/C, 1006 E x6.

#0405: BWV 873's work key was `C# major` -- BWV 872's. It is WTC II No. 4, so C# minor. Its fugue
movement carries no key of its own, which is how the wrong work key reached it.

AND THE AUDIT #0405 ASKED FOR, done: all 48 WTC work keys read off the catalogue and compared with
the chromatic order of both books. Three rows differ from a naive expectation and only ONE is a
defect. BWV 853 (I/8) reads `Eb minor / D# minor` and is CORRECT -- Bach writes the prelude in Eb
minor and the fugue in D# minor, and the compound label says so. BWV 877 (II/8) reads `D# minor`
and is CORRECT -- WTC II's eighth pair really is D# minor, and my own expectation of Eb minor was
the thing that was wrong. 873 is the only mislabel in either book. (Whether every downstream reader
parses 853's compound label is a separate question and was not tested.)

Verified structurally against HEAD: 1497 works and 834 movements before and after, and the only
records that differ at all are 873 and 1001-1006. canonical_catalogue_test,
canonical_catalogue_reject_test and canonical_certify_test are green.

BOTH LEFT OPEN, DELIBERATELY. The catalogue is the source but the stored key only changes on a
rebuild, and this drain did not run one. #0473 measured that the smart build cannot SEE a catalogue
change (it reports CURRENT), so the DB must be deleted and rebuilt from scratch; the same finding
measured the source roster as having moved underneath the DB (17 .mid files added, 8 gone), so a
rebuild would also pull in corpus content nobody has reviewed; and a CORPUS FREEZE ruling is owed.
Deleting the operator's corpus and rebuilding it unattended, on those three facts, is not a
findings-drain decision. Close both when the rebuild lands and canonical_certify passes; the
countersubject figure mine's 7 affected windows re-mine with it.
