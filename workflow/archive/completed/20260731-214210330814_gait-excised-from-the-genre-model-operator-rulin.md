## 2026-07-31 (21:42) — Gait EXCISED from the genre model (operator ruling)

The `gait` axis is gone. Built finding 0209's acceptance probe, measured it, got no
convincing separation, and the operator ruled the axis out entirely. What landed is the
excision and the record of why.

## Why gait was abandoned

Three attempts over the project's life, none convincing:

1. As axes.md S3a first wrote it, the measurement FAILED and blamed the corpus -- with
   `tVoice` empty the profile aggregated every track, so gait was recorded as blocked on
   voice separation.
2. Phase 3 was built to unblock it (2026-07-28): `track_mono` over the whole corpus,
   5,298 lines from 6,451 streams, certify green. Gait got WORSE -- beat-2 votes fell
   4/12 -> 1/8 -> 0/8 as the reading narrowed to claimed lines, because the filter
   refuses streams that SUSTAIN and sustain is where the tell lives. Phase 3 discarded,
   voice surface excised.
3. The diagnosis was corrected (0209): the blocker was the statistic, not `tVoice`.
   Normalise per piece, read `durationDoubt = 0` -- sarabande 0.360/0.391/0.249 against
   minuet 0.406/0.290/0.304, separation 0.101, clear beat-2 peak. S3a rewritten SATISFIED.
4. Re-measured on canonical.db (2026-07-31, this session, finding 0224) the figures did
   not hold:

   | reading | sarabande | menuet | beat-2 separation |
   |---|---|---|---|
   | every actuator, bucketed by beat span | 0.364/0.322/0.314 | 0.386/0.310/0.305 | 0.012 |
   | every actuator, on-beat attacks only | 0.391/0.312/0.297 | 0.391/0.305/0.303 | 0.007 |
   | upper actuator only (S3a's "one part") | 0.351/0.342/0.307 | 0.394/0.306/0.300 | 0.036 |

   Direction survives all three; magnitude does not. Best separation 0.036, and under
   every reading the sarabande aggregate peaks on beat 1, not beat 2.

The operator's call, and the reasoning now recorded in S3a: an axis is a parameter of a
PIECE, and this one was only ever readable as a population aggregate -- the per-movement
majority favours beat 1 in BOTH dances -- so it could never have told one sarabande from
one minuet, which is the entire reason it was proposed. Keeping it defined-but-unusable
would repeat the `tVoice` mistake exactly: an empty socket invites the next analyst to
read it, and that cost a corpus-wide build to learn once already.

## What changed

- axes.md S3a REPLACED by the excision record: what the axis was for, the three
  attempts and what each returned, why excised rather than weakened, what replaces it,
  and the entry condition for ever reopening it (a measurement that separates the dances
  PER PIECE, not as an aggregate -- "it ought to be measurable" has been claimed three
  times and been wrong three times).
- The `gait` axis row removed from the metre dimension table, with a one-line note in its
  place so its absence reads as deliberate; the metre dimension no longer lists gait; the
  S9 "not blocked" bullet rewritten (it was never blocked -- it was just not convincing).
- The probe built earlier this session (`gait_weight.py`, `gait_corpus.py`, its 12-check
  test) DELETED.
- Doc drift chased: `quantise_duration.py` and `canonical_corpus_population.md` both cited
  S3a's gait measurement as the live justification for `durationDoubt = 0`. Rewritten --
  the flag is justified by the truncation it names, not by any one reader. The phase-3
  write-off evidence in canonical_corpus_spec.md S4a is untouched: it stands independently
  of whether gait is an axis, and it is still why a separator is refused.

## What survives

The dance accent tell stays an AUTHORED per-dance property (operator ruling): hand-written
in `src/common/dance_readme.md` -- "Beat 1 short, beat 2 held/stressed. The beat-2 weight
IS the dance" -- ear-gated, and realised by `src/figuration/gait_renderer*.py`. Those
renderers are UNTOUCHED; they are the dance realisation and merely share the name. Where a
dance needs its accent built rather than described, that is the dance-overlay debt already
tracked on data/genres/sarabande.yaml and finding #0134.

## Findings

- 0209 -> superseded, with the full closing record.
- 0224 -> superseded the same day it was raised; kept because it is the evidence the
  excision rests on.
- 0223 (new, low) -- `interpret_occasion._FORMS` normalises every spelling pair except
  menuet/minuet, against its own docstring. Independent of gait; still open.
- 0225 (new, medium) -- THE ONE THAT OUTLIVES GAIT. `quantise_rebar` documents `bar` as
  FILE-ABSOLUTE while `canonical_quantise._origin` anchors bar 1 beat 1 at the movement's
  FIRST ONSET, so any movement opening on an upbeat or after a rest has every bar and beat
  silently rotated. Measured: 5 of 34 sarabandes and 1 of 25 menuets, shifts of 2, 5/2 and
  7/4 beats -- upbeats, not noise. Every beat-keyed Tier-2 consumer reads `tNote.beat`.
