## 2026-07-30 (17:40) — Decoration resuscitated as a canonical pipeline phase

Operator ruling 2026-07-30: resuscitate the whole Tier-1/Tier-2 stack against
canonical.db, extending the canonical PIPELINE rather than writing a sidecar. A009 makes
that a relocation as well as a rewrite -- only `analysis` may import `analysis`, so a
pipeline phase cannot reach the harness. The decoration stack therefore now lives in
`src/corpus/tools/canonical/` and the split is clean: corpus/ WRITES canonical.db,
analysis/ only READS it.

BUILT (12 modules): decorate_rows (read edge), decorate_schema, decorate_read,
decorate_music, decorate_key, decorate_line, decorate_frames, decorate_slices,
decorate_verticals, decorate_spans, decorate_figures, decorate_metrics, plus the
canonical_decorate driver. 62 new checks.

The substitution that made this cheap: the retired stack used `voice` only as an OPAQUE
label (bass = lowest mean pitch, upper = pitch comparison, grouping = dict key), so the
`(track, channel)` STREAM drops straight in. It is a re-founding of the read edge, not a
rewrite of 26 modules.

THREE THINGS THE CORPUS REFUSES, and decoration refuses with it rather than defaulting:
  * METRIC -- 24 movements (4.95% of notes) carry bar/beat NULL because their source's
    metre is untrustworthy. The old read edge coerced with int(bar) and would have
    crashed on the first one; it never met one because BWV 846 is clean.
  * DEGREE -- 200 movements carry no catalogue key and 7 are ambiguous, so 207 get no
    degree layer. A guessed tonic mislabels every degree in a movement.
  * MELODIC -- carried, not withheld, per the ruling; the read edge forces the decision.
Each is withheld independently: a movement can lose one and keep the others.

`vMovement.key_sig` was REJECTED as the home key. Measured: it reads `C` for works in
G major, B-flat major and G minor alike, because a MIDI file with no key signature set
defaults to C -- the same unreliability the retired InferPitch had. The catalogue
(`tWork.work_key`) is the authority, per the 2026-07-22 ruling. 1019/1226 parse cleanly.

FORCING FUNCTION (the "ensure later consumers actually make the decision" half of the
ruling): tNoteDeco carries every melodic field plus mel_doubt; vNoteDecoStrict withholds
exactly the three fields the doubt destroys; and `decorate_read.read_movement` takes a
keyword-only `policy` with NO DEFAULT, so omitting it is a TypeError rather than a silent
inheritance. `check_policy_has_no_default` reads the signature, so the hole cannot be
re-opened by adding a default back.

#0214 FIXED (bar origin). The origin is no longer computed but READ: tNote.beat already
holds the denominator-unit position the quantise pass derived, so `_bar_starts` is gone
and a bar resting through its downbeat is measured from the true bar line. num/den come
from `quantise_rebar.segment_at`, extracted here so decoration and rebar share ONE metre
walk instead of two that can drift (A007); the 13 existing quantise checks guard the
extraction.

#0215 FILED (parallel_perfect). The full pass reports 406,166 parallel perfects, which
cannot be Bach. Measured cause: ~99% are at semitone 0/12/24 -- literal orchestral
DOUBLING between streams (continuo on the bass, oboes on the violins), not counterpoint.
Only 1,823 are fifths. The rate tracks ensemble size (617 across all 2-stream movements,
35,243 in one 13-stream cantata aria) and BWV 846 Prelude reports 0, so the detector is
sound and the MEASURE is what no longer means what it says over a stream corpus that
includes doubled parts. Filed rather than fixed: what the flag should say is a musical
ruling, and the same reasoning reaches `hidden`.

VALIDATED at full scale WITHOUT touching the operator's corpus (rebuild hold, 2026-07-30):
cloned canonical.db via SQLite's backup API (never shutil.copyfile -- a stale WAL corrupts
a copied DB, #0200) and ran the pass over the clone. 1,226 movements, 2.1M decorated
notes, 7.1M verticals, 4.3M motions; exactly 24 movements withheld the metric layer,
matching the independently measured NULL-bar count. The two read policies reconcile
exactly: strict withholds 528,666 = 523,513 doubtful + 5,153 stream-final (one per
stream). BWV 846 Prelude decorates to 103 arpeggios of 135 figures, 739 oblique motions
of 791, note density 15.67 per whole note (continuous semiquavers are 16) and 35 downbeats
over 36 bars.

Checks: 491 tests pass against the real corpus, zero skips; lawcheck clean on every
touched file; validate.py OK (208 findings). The driver is guarded in-suite for schema
coverage, derivation stamping, idempotence, the doubt reaching the read edge, the
withheld-degree path and the empty-corpus refusal.

No audition: corpus infrastructure, emits no music.
