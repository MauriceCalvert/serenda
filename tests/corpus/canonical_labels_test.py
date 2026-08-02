"""Phase 2 -- label windows: the only in-file segmentation (POP section 2d).

Split from canonical_segment_test at M008. Movement labels live on FOUR meta channels
(marker, cue, lyric, text -- operator ruling 2026-07-28), which is why the junk filter
and the window cap carry the weight here: widening the search without them would let a
per-syllable lyric channel invent hundreds of movements.
"""
from __future__ import annotations

import os

import mido

from canonical_fixture import fresh_db, load_into, make_file, off, on
from corpus.tools.canonical.segment_plan import MarkerRow, plan_marker_windows, usable_markers
from corpus.tools.canonical.source_names import SourceName
from corpus.tools.canonical.source_rules_load import load_movement_rules

_HERE = os.path.dirname(os.path.abspath(__file__))
_RULES_PATH = os.path.normpath(os.path.join(
    _HERE, "..", "..", "src", "corpus", "tools", "canonical", "movement_rules.yaml"))


def _rules():
    return load_movement_rules(_RULES_PATH)


def check_markers_window_a_combined_source(tmp_path) -> None:
    """Three markers in one file are three MOVEMENTS OF THAT FILE (E2), each with its own
    actuators and notes.

    Run through the merged pass (E17) rather than a separate phase 2: there is no
    `segment_all` and no tEncoding window to assert on any more, so what is checked is the
    thing that survived -- the ordinals, the titles the markers supplied, the authority
    that named them, and the fact that each movement got its own note."""
    path = make_file(str(tmp_path / "Gamba Sonata, BWV1029.mid"), tracks=[[
        mido.MetaMessage("marker", text="Vivace"), on(60), off(60, t=480),
        mido.MetaMessage("marker", text="Adagio"), on(62), off(62, t=480),
        mido.MetaMessage("marker", text="Allegro"), on(64), off(64, t=480)]])
    conn = load_into(fresh_db(), path, number="1029", title="Gamba Sonata")
    rows = conn.execute(
        "SELECT m.ordinal, m.title, m.ordinal_authority, "
        "(SELECT COUNT(*) FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
        " WHERE a.movement = m.ID) "
        "FROM tMovement m ORDER BY m.ordinal").fetchall()
    assert rows == [(1, "Vivace", "midi_marker", 1), (2, "Adagio", "midi_marker", 1),
                    (3, "Allegro", "midi_marker", 1)]


def check_junk_markers_never_open_a_window() -> None:
    """REJECT: the corpus's marker namespace holds adverts and form labels."""
    markers = (MarkerRow(at_tick=0, text="MIDISCAN v2.51"),
               MarkerRow(at_tick=100, text="A"), MarkerRow(at_tick=200, text="/"),
               MarkerRow(at_tick=300, text="Allemande"))
    kept = usable_markers(markers, rules=_rules())
    assert [m.text for m in kept] == ["Allemande"]


def check_a_transcribers_email_never_opens_a_window() -> None:
    """REJECT fixture for #0253 section 5, verbatim from the corpus: BWV 537's marker file
    carries 'email - hotjuggle@hotmail.com', which opened a 3,471-note window holding the
    whole Fantasia AND Fugue beside the two real movements, and BWV 619/626 carry
    'dalmojr@magiclink.com.br'. A MIDI text event holding a transcriber's address was read
    as a movement label and then as a movement.

    Both directions: a heading that merely CONTAINS an '@' is a heading, so the filter
    cannot degenerate into banning the character."""
    markers = (MarkerRow(at_tick=0, text="email - hotjuggle@hotmail.com"),
               MarkerRow(at_tick=100, text="dalmojr@magiclink.com.br"),
               MarkerRow(at_tick=200, text="Aria @ 4 voci"),
               MarkerRow(at_tick=300, text="Fuga"))
    kept = usable_markers(markers, rules=_rules())
    assert [m.text for m in kept] == ["Aria @ 4 voci", "Fuga"]


def check_one_marker_is_a_label_not_a_boundary() -> None:
    name = SourceName(path="x.mid", catalog="BWV", number="806", letter="",
                      ordinal=None, authority="", confidence=0.0, title="",
                      shift_group="")
    plan = plan_marker_windows(name=name, markers=(MarkerRow(at_tick=0, text="Aria"),),
                               max_tick=960, confidence=0.7, expected=None, cap=96)
    assert not plan.claims
    assert "no usable labels" in plan.unsegmented_reason


def check_marker_count_must_match_an_attested_movement_count() -> None:
    name = SourceName(path="x.mid", catalog="BWV", number="806", letter="",
                      ordinal=None, authority="", confidence=0.0, title="",
                      shift_group="")
    markers = (MarkerRow(at_tick=0, text="Prelude"),
               MarkerRow(at_tick=480, text="Fugue"))
    plan = plan_marker_windows(name=name, markers=markers, max_tick=960,
                               confidence=0.7, expected=4, cap=96)
    assert not plan.claims
    assert "attested" in plan.unsegmented_reason


def check_a_per_syllable_lyric_channel_is_refused_as_boundaries() -> None:
    """REJECT: widening the label search to four channels brings the lyric channel,
    which carries one event PER SYLLABLE. Without the cap a cantata would be split
    into hundreds of 'movements' and the corpus would look richer for it."""
    name = SourceName(path="x.mid", catalog="BWV", number="806", letter="",
                      ordinal=None, authority="", confidence=0.0, title="",
                      shift_group="")
    syllables = tuple(MarkerRow(at_tick=i * 10, text=f"syl{i}") for i in range(120))
    plan = plan_marker_windows(name=name, markers=syllables, max_tick=9600,
                               confidence=0.7, expected=None, cap=96)
    assert not plan.claims
    assert "exceeds the 96" in plan.unsegmented_reason
