"""The chord-span certify battery -- one reject fixture per clause (invariant 14 / E007).

Split from `certify_interpret_test` with the battery itself (M008). Four of the six campaign
checks (harmonic_grammar_campaign.md section 5.7) have their REAL reject fixture in the
pre-5.7 corpus -- median span one sixteenth, 8.37 spans/bar on BWV 846/1, 43.6% bare-dyad rows
-- which no synthetic fixture reproduces; what is rejected here is each clause's corruption
shape on the tiny fixture corpus, so the gate is shown to fire at all. The BWV 846
calibration clause is deliberately NOT tested here: the fixture corpus registers as BWV 846
ordinal 1 (three bars), and the gate's own guard skips an 846/1 shorter than the twelve
calibration bars -- demanding the real prelude of the fixture was the adversarial pass's
blocking finding.
"""
from __future__ import annotations

from certify_fixture import rejects


def check_a_sub_beat_chord_span_is_rejected(tmp_path) -> None:
    """The section 5.7 identifier builds spans from whole beat windows; a sixteenth-long span
    is the retired salami defect (median span one SIXTEENTH, campaign section 5.6)."""
    rejects(tmp_path,
            ("UPDATE tHarmony SET span = 0.0625 "
             "WHERE ID = (SELECT MIN(ID) FROM tHarmony)",),
            phrase="shortest notated beat")


def check_adjacent_same_root_spans_are_rejected(tmp_path) -> None:
    """Roots coalesce BEFORE the quality is decided (section 5.7, element 4). Two adjacent
    rows on one root are the un-coalesced state whose quality alternated by template order --
    the rejected first simulation's `D dom7 / D minor7 / D dom7 / D minor7`."""
    rejects(tmp_path,
            ("INSERT INTO tHarmony (movement, onset, span, local_key, root_pc, quality, "
             "inversion, bass_pc, function, method, confidence, run_date) "
             "SELECT movement, onset + span, span, local_key, root_pc, 'minor', inversion, "
             "bass_pc, 'other', method, confidence, run_date FROM tHarmony LIMIT 1",),
            phrase="sharing one root")


def check_a_dyad_heavy_harmony_is_rejected(tmp_path) -> None:
    """Corpus-wide, spans at the bare-dyad signature (confidence exactly 0.667) must stay
    below 10%; the retired scorer left 43.6% there. The gate arms at 1,000 rows -- a share
    needs a denominator -- so the reject floods the fixture past the evidence floor."""
    rejects(tmp_path,
            ("WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq "
             "WHERE n < 1200) "
             "INSERT INTO tHarmony (movement, onset, span, local_key, root_pc, quality, "
             "inversion, bass_pc, function, method, confidence, run_date) "
             "SELECT h.movement, h.onset + seq.n, h.span, h.local_key, h.root_pc, h.quality, "
             "h.inversion, h.bass_pc, h.function, h.method, 0.667, h.run_date "
             "FROM tHarmony h, seq",),
            phrase="bare-dyad signature")


def check_a_harmony_bought_with_silence_is_rejected(tmp_path) -> None:
    """Section 5.7's sixth check: the withheld share is banded, so a build that 'improves' its
    segmentation number by naming almost nothing fails the gate. Stretching one note's onset
    inflates the beat-window universe past the evidence floor while the named spans stay put --
    the corpus is then almost entirely silence."""
    rejects(tmp_path,
            ("UPDATE tNote SET rawOffset = 300.0 "
             "WHERE ID = (SELECT MAX(ID) FROM tNote)",),
            phrase="the silence is gated")
