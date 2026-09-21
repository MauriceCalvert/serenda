---
id: 475
slug: solo-violin-movements-carry-the-relative-major-key
severity: medium
disposition: implemented
scope: docs/Tier6_Reference/bach_catalogue.yaml (BWV 1001-1005 movement records)
rules: [L021]
blocked_by: []
---

# The solo-violin sonatas and partitas are keyed in the corpus by their key signatures, so the minor movements read as major

## Problem

The movement records for BWV 1001 to 1006 in `bach_catalogue.yaml` carry titles and genres but no `key`.
A divided work's movement without a catalogue key takes its key from the MIDI key signature in force
(`plan_key`, authority `midi`). None of these sources sets the minor flag, and Bach writes the G minor
sonata with one flat. Every movement is therefore stored in the major key that shares its signature:

| Work | Movement(s) | Stored (authority `midi`) | Actual |
|---|---|---|---|
| 1001 | Adagio, Fuga, Presto | F major | G minor |
| 1001 | Siciliana | F major | B♭ major |
| 1002 | all 8 | D major | B minor |
| 1003 | Grave, Fuga, Allegro | C major | A minor |
| 1004 | all 5 | F major | D minor |

1003 Andante (C major), 1005 (C major, and its Largo in F major) and 1006 (E major) come out right, but
only by accident.

Every Tier-2 layer that reads the movement key inherits the wrong tonic and mode: key areas, degrees,
harmony, cadences. So would any solo-violin mining, and the operator's partita direction is exactly
that work. This was already wrong in the 2026-08-03 corpus. The 2026-09-17 rebuild kept it, and it
surfaced while the cello suites were keyed at source for #0461.

## Repro

```
SELECT w.catalog_number, m.ordinal, m.title, m.key, m.key_authority
FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
WHERE m.preferred = 1 AND w.catalog_number BETWEEN '1001' AND '1004' ORDER BY 1, 2
```

## Fix sketch

Author a `key` on each movement record of BWV 1001 to 1006, as #0461 did for 1007 to 1012:
- 1001: g, g, B♭, g;
- 1002: b throughout;
- 1003: a, a, C, a;
- 1004: d throughout;
- 1005: C, C, F, C;
- 1006: E throughout.

Then rebuild. `catalogue_agreement.cmd` projects the change first. Update
`tests/corpus/canonical_catalogue_test.py` only if the movement or work counts move. Adding keys moves
neither.


## Corrected AT SOURCE, rebuild owed (2026-09-20 drain)

Every movement of BWV 1001-1006 now carries a `key` in `bach_catalogue.yaml` -- 31 records, exactly
the keys this finding's own sketch names:

| work | movement keys |
|---|---|
| 1001 | G minor, G minor, B♭ major, G minor |
| 1002 | B minor x 8 |
| 1003 | A minor, A minor, C major, A minor |
| 1004 | D minor x 5 |
| 1005 | C major, C major, F major, C major |
| 1006 | E major x 6 |

Verified structurally against `HEAD`: 1497 works and 834 movements before and after, and the only
records that differ at all are BWV 873 (#0405, same commit) and 1001-1006.
`canonical_catalogue_test`, `canonical_catalogue_reject_test` and `canonical_certify_test` are green.

**Left `open`: the corpus still holds the wrong keys.** The catalogue is the source, but the stored
`tMovement.key` only changes on a rebuild, and this drain did not run one. Three reasons, all of them
outside a findings drain's authority: #0473 says the smart build cannot SEE a catalogue change (it
would report CURRENT), so the DB must be deleted and built from scratch; that same finding measured
the source roster as having moved under the DB (17 `.mid` files added, 8 gone), so a rebuild would
also pull in corpus content nobody has reviewed; and a CORPUS FREEZE ruling is owed by the operator.

Close it when the rebuild lands and `canonical_certify` passes.

## Operator ruling 2026-09-21

**REBUILD THE CORPUS NOW, ROSTER AND ALL** -- the same ruling as #0405, which is the same question.
See #0405 for the full statement; do both in one session.

The 31 solo-violin movement keys are corrected at source in the catalogue. The rebuild is what
makes the DB agree, so the G minor sonata stops being mined as F major. Until it lands, any
solo-violin mining is wrong at BOTH the tonic and the mode, which is the material the partita
direction needs.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Resolution

Closed by the from-scratch corpus rebuild ordered by #0405's operator ruling, which names
#0405 and #0475 as one question (2026-09-21). `canonical_certify` returned **GREEN (0
violations)**.

Measured against the previous DB, kept aside as `corpus/canonical.db.prerebuild`
(`tMovement.key`, preferred readings only):

| work | work_key | OLD movement keys | NEW movement keys |
|---|---|---|---|
| BWV 1001 | G minor | `F major` x4 | `G minor`, `G minor`, `B-flat major`, `G minor` |
| BWV 1002 | B minor | `D major` x8 | `B minor` x8 |
| BWV 1003 | A minor | `C major` x... | `A minor` |

The defect was wholesale: every solo-violin movement carried a single wrong key for its
whole work. It is now gone, and the correction is finer than "the relative major was
substituted" -- BWV 1001's third movement, the Siciliana, correctly reads **B-flat major**
against its G minor work, so the rebuild recovers real per-movement keys rather than
merely stamping the work key down onto each movement.

Note the old values were not even consistently the relative major: BWV 1001 is G minor,
whose relative major is B-flat, yet every movement read `F major`. The finding's title
describes the symptom on BWV 1002/1003 and understates it on BWV 1001.

Co-resolved with #0405, whose Resolution carries the caveat on the certify run both closures rest on.
