## 2026-08-02 (00:59) — Dance overlay re-scoped, M008 fixed at source, two red-on-master checks filed

#0134's ruling makes the 2-voice RE-SCOPE step one. Done, and it turned up a blocker the
ruling could not have known about: docs/Tier3_Design/dance_idiom_model.md -- the spec this
finding is written against -- was PRUNED at 6d27e2b8 with the rest of the retired Tier-3
design notes. Five live documents still linked to it (genre_taxonomy.md three times, plus the
sarabande / hornpipe / loure / sicilienne genre files), so the governing taxonomy pointed at a
file that does not exist. They point at the finding now, and genre_taxonomy records where the
note went. Recover the spec with `git show 6d27e2b8^:docs/Tier3_Design/dance_idiom_model.md`.

The re-scope itself: the overlay is ALREADY voice-count-neutral in three of its four facets.
metre is first-class everywhere; beat_unit/beat_tempo is a tempo conversion; upbeat_beats is a
bar layout; and rhythm_profile is explicitly "generative bias, never a literal cell list"
(D005) -- it re-weights the gait renderer's existing partition RANKING, which has no opinion
about voice count. The 2026-07-19 fear that the spec was written against the 4-voice arioso
surface is true of its illustrations and false of its mechanics.

The fourth facet is the one that needed the ruling. rhythm_profile.accent -- the sarabande's
beat-2 weight, this finding's lead discriminator -- looks like it wants is_strong_beat_onset
to read the dance's accent list. That is the WRONG LEVER and is now ruled out in the finding
with its blast radius named: is_strong_beat_onset is the metric-consonance authority behind
R015's unprepared-dissonance rule, the figure's strong-beat snap, the spun support's beat
placement, the rhythm budget's metric fit and the piece checker. Making it dance-dependent
makes the DISSONANCE RULE dance-dependent -- a sarabande and a minuet would disagree about
what a strong beat is. The correct lever is rhythm_budget._metric_fit: a sarabande's beat 2 is
realised as an AGOGIC accent, a longer note landing there, and _metric_fit already scores
exactly that. Voice-count-neutral, D005-clean, and it cannot move the dissonance rule.

The build order that follows is written into the finding (descriptor layer + byte-identity
guard, then the accent into _metric_fit, then the upbeat -- F0083 is a LIVE blocker, since
_resolve_anacrusis asserts anacrusis <= beat_unit and so rejects the gavotte's half-bar
upbeat, the very thing that distinguishes it from the bourree). Nothing is built; the finding
stays open with the design decided and the trap removed.

M008: linting the paths this session touched showed figuration_pedal.py pushed from clean to
82 statements by the cascade branch. Fixed AT SOURCE rather than filed -- the drone bar's
surface dispatch moved into figuration_pedal_scale, beside the branch it introduces, which is
where it belonged anyway (the two builders are one decision with two faces). Byte-identical:
wtc_prelude G/1000 is unchanged after the move.

Two red-on-master checks filed rather than left silent:
* #0249 -- check_passacaglia_uses_a_distinct_bass_ground fails on master. The ground is
  (1, 7, 6, 5), the descending tetrachord; the test wants (1, 4, 7, 5). The invariant with
  content (chaconne != passacaglia) still passes, so this is a drift between the data and the
  assertion, and which one is right is a data question the drain had no ruling on. Explicitly
  NOT fixed by retyping the assertion to match the code.
* #0250 -- domain_plan.py is 88 statements against M008's cap of 80, and was 87 before this
  session. lawcheck_run lints only the paths it is given, so the breach is reported only when
  someone happens to ask -- the same shape as the check_l025 trap the handoff records. The
  fix is a split, not a raised cap.
