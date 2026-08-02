## 2026-08-02 (23:19) — invention_schedule genre: promoted, composed, AUDITIONED -- solo opening too long

The mined inventions grammar is promoted, wired to a genre, and auditioned. The chain runs
end to end for the first time: mine -> promote -> genre -> seeded walk -> notes -> harpsichord.

WHAT LANDED
  * `data/grammars/device_schedule/inventions.yaml` -- the promoted grammar. It is the FIRST
    file in that directory carrying its own provenance: the copy brought `meta.slice` and
    `meta.corpus` with it. The legacy five carry neither.
  * `data/genres/invention_schedule.yaml` -- a NEW genre. `data/genres/invention.yaml` was
    NOT overwritten: it is the shipped, ear-tested route on the imitative Form and stays the
    occasion's default. This is a second reading of the same repertoire through another Form.
  * legality.yaml, two lines, both on mined evidence: occasion `invention` gains
    `device_schedule` as a legal form; form `device_schedule` gains `scalar` as a legal idiom
    (F.scale in 13 of 15 movements over 406 voice-bar cells, against F.arpeggio's 216 -- a
    form whose only legal idiom is broken_chord cannot describe a repertoire whose commonest
    figure is a run).

AUDITION (harpsichord, Werckmeister III, A4=415, reverb on; both 0 errors)
  Am/1000  23 bars 320 notes  D.solo - D.trade - D.sequence.up - D.modulate - D.close
  C/1003   23 bars 382 notes  D.trade - D.sequence.down - D.imitate - D.sequence.down - D.close
  Chosen deliberately: the mined openings split D.trade 9 / D.solo 5, so one of each is the
  honest sample rather than two draws of the same shape.

OPERATOR EAR VERDICT
  * NO MIDDLE PUNCTUATION -- confirmed. The arc holds, which is the single strongest claim
    the form analysis made (one cadence in 12 of 15 movements, nothing before 81% of span).
  * HANDS CO-EQUAL -- confirmed. D.trade in 15/15 and imitation degree 0.708 survive into
    the rendered surface; neither hand reads as accompaniment.
  * SEVEN SOLO OPENING BARS IS TOO MUCH -- REJECTED, and the corpus agrees. The opening
    dossier's two_voice lens measured the solo-exposure state at a HALF-BAR (1362) to nearly
    three bars (1363, 1364). `base_recipes.yaml` sets `D.solo: span_bars: 6`, which with its
    lead-in reads as seven -- more than twice the longest real instance and fourteen times
    the shortest. The defect is in the hand-authored base recipe, not in the mined schedule:
    the mine says WHEN a device runs, base_recipes says HOW LONG, and nothing had ever
    checked that number against the repertoire it claims to model.

NOT FIXED HERE (operator said commit/merge/ff/prune): `D.solo: span_bars` wants re-grounding
against the measurement above, and the same question applies to every other span_bars in
base_recipes -- all six are authored numbers that no analysis has ever falsified.

TESTS: 317 passed, 2 FAILED -- tests/archetype_steer_test.py's two pinned-head checks
(`check_pinned_triadic_head_is_thirds`, `check_pinned_sequence_head_repeats_a_cell`). The
operator ruled to skip tests and audition, so whether they are caused by this branch or
pre-existing is NOT established. Stated as unknown rather than guessed at.
