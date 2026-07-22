"""Falsifiable tests for the bach_clean pure core (spec S6 / E007).

Every validator ships an assertion it MUST reject as well as one it accepts -- a
checker that only ever passes proves nothing (CLAUDE.md testing rule). Covers key
spelling, instrument classification, occasion resolution + the title-count split
oracle, the rightmost-BWV rule + provenance, and SATB register ranking.
"""
from __future__ import annotations

import pytest

from tools.bach_clean import classify, identity, keys, occasions, voice
from tools.bach_clean.plan import PiecePlan


def _plan(**kw) -> PiecePlan:
    base = dict(piece_id=1, sourcefile="x_BWV772 - Invention.mid", bwv=772,
                foreign=False, inst_ok=True, ntracks=2, min_midi=40, max_midi=90,
                seams=(), occasions=("invention",), authkey="C Major", cat_title="")
    base.update(kw)
    return PiecePlan(**base)

_SHARP = chr(0x266F)
_FLAT = chr(0x266D)


# ---- keys ---------------------------------------------------------------------
def check_canonical_key_accepts_plain_major_minor() -> None:
    assert keys.canonical_key("C major") == "C Major"
    assert keys.canonical_key(f"C{_SHARP} minor") == f"C{_SHARP} Minor"
    assert keys.canonical_key(f"E{_FLAT} major") == f"E{_FLAT} Major"
    assert keys.canonical_key("A minor") == "A Minor"


def check_canonical_key_rejects_modal_and_ambiguous() -> None:
    # falsifier: modal, ambiguous alternate, and junk must NOT produce a key.
    assert keys.canonical_key("G Dorian") is None
    assert keys.canonical_key(f"B{_FLAT} major / G major") is None
    assert keys.canonical_key("") is None


# ---- classify -----------------------------------------------------------------
def check_classify_partitions_instruments() -> None:
    assert classify.classify("Harpsichord") == classify.PERIOD_CAT
    assert classify.classify("Trumpet") == classify.PERIOD_CAT       # brass kept (App B)
    assert classify.classify("String Ensemble 1") == classify.PAD_CAT
    assert classify.classify("Clarinet") == classify.MODERN_CAT
    assert classify.classify("Timpani") == classify.MODERN_CAT        # unlisted -> delete


def check_piece_kept_rejects_any_non_period() -> None:
    assert classify.piece_kept(["Harpsichord", "Violin"])
    # falsifier: one pad / one modern track sinks the whole piece.
    assert not classify.piece_kept(["Harpsichord", "String Ensemble 1"])
    assert not classify.piece_kept(["Flute", "Clarinet"])


# ---- occasions (split oracle) -------------------------------------------------
def check_occasions_in_counts_movements_by_title() -> None:
    assert occasions.occasions_in("Prelude and Fugue No.5 in D") == ["prelude", "fugue"]
    assert occasions.occasions_in("No.9 in F, BWV780 Invention") == ["invention"]
    assert occasions.occasions_in("1.Allegro") == ["allegro"]


def check_occasions_in_rejects_substring_false_hits() -> None:
    # falsifier: "aria" hides inside "Bavaria" (no word boundary) -- must not fire.
    assert occasions.occasions_in("Bavaria") == []
    assert occasions.occasions_in("in G major") == []
    # but a real "Variatio N" title IS the variation occasion (Goldberg).
    assert occasions.occasions_in("Goldberg Variatio 5") == ["variation"]


def check_resolve_falls_back_filename_then_container_then_catalogue() -> None:
    assert occasions.resolve("French Suite No.4 in Eb_BWV815", "") == ["suite"]
    assert occasions.resolve("bwv0772.mid", "Inventions and Sinfonias No. 1 - Invention No. 1") == ["invention"]
    assert occasions.resolve("Ach bleib bei uns_BWV649", 'chorale setting "Ach bleib"') == ["chorale"]
    # falsifier: no signal anywhere -> flag, never invent.
    assert occasions.resolve("Alla breve in D_BWV589", "") == []


def check_resolve_uses_movement_segment_not_work_title() -> None:
    # an already-split file keeps the WORK title; the movement segment is the truth.
    assert occasions.resolve("Prelude and Fugue in A_BWV536 - 2.Fugue", "") == ["fugue"]
    assert occasions.resolve("English Suite No.1_BWV806 - 1.Prelude", "") == ["prelude"]
    # but an un-split whole-P&F file still splits into two movements.
    assert occasions.resolve("Well_tempered - Prelude and Fugue No.1 in C", "") == ["prelude", "fugue"]


# ---- identity -----------------------------------------------------------------
def check_rightmost_bwv_beats_range_prefix() -> None:
    assert identity.rightmost_bwv("Inventions, BWV772-786 - No.9 in F, BWV780") == 780
    assert identity.rightmost_bwv("Well_tempered Clavier, BWV846-869 - No.10, BWV855") == 855
    # falsifier: a file with no BWV token yields None, not 0 or a crash.
    assert identity.rightmost_bwv("bach-jc_piano_sonata_5_1_1") is None


def check_is_foreign_flags_non_jsbach() -> None:
    assert identity.is_foreign("18 Probestucke_Wq.63, No.6 in F, H.75")
    assert identity.is_foreign("12 Polonaises_F.12 - No.10 in F")
    assert identity.is_foreign("bach-jc_piano_sonata_5_1_1")
    assert identity.is_foreign("Anna Magdalena_BWV Anh.113")
    # falsifier: a genuine J.S. work must NOT read as foreign.
    assert not identity.is_foreign("Well_tempered Clavier, BWV846-869 - No.1, BWV846")


def check_build_name_matches_spec_regex() -> None:
    import re
    name = identity.build_name(772, "invention", "C Major")
    assert name == "BWV0772 Invention in C Major"
    assert re.match(rf"^BWV\d{{4}} \w+ in [A-G][{_SHARP}{_FLAT}]? (Major|Minor)$", name)


# ---- voice (SATB ranking) -----------------------------------------------------
def check_label_tracks_ranks_by_register() -> None:
    stats = [voice.TrackStat(10, 53.8, 40), voice.TrackStat(20, 71.3, 60)]
    assert voice.label_tracks(stats) == {20: "S", 10: "B"}
    four = [voice.TrackStat(i, m, int(m)) for i, m in
            [(1, 72.2), (2, 66.6), (3, 57.9), (4, 50.8)]]
    assert voice.label_tracks(four) == {1: "S", 2: "A", 3: "T", 4: "B"}


def check_label_tracks_rejects_out_of_range_count() -> None:
    # falsifier: 1-track and 5-track pieces are deleted before voicing; assert fires.
    with pytest.raises(AssertionError):
        voice.label_tracks([voice.TrackStat(1, 60.0, 60)])


# ---- plan (scope + segment decision) ------------------------------------------
def check_plan_delete_reason_priority() -> None:
    assert _plan().delete_reason == ""                       # kept
    assert _plan(foreign=True).delete_reason == "foreign"
    assert _plan(inst_ok=False).delete_reason == "modern_or_pad"
    assert _plan(ntracks=1).delete_reason == "tracks"
    assert _plan(ntracks=5).delete_reason == "tracks"
    assert _plan(max_midi=120).delete_reason == "junk_notes"
    assert _plan(bwv=None).delete_reason == "no_bwv"
    # falsifier: a 6-seam file is a whole-book collection, deleted not split.
    assert _plan(seams=tuple((float(i), 2.0) for i in range(6))).delete_reason == "collection"


def check_plan_movement_count_is_title_bounded_by_seams() -> None:
    # 2 title occasions + 1 seam -> split into 2; 2 occasions + 0 seams -> attacca, 1.
    assert _plan(occasions=("prelude", "fugue"), seams=((10.0, 2.0),)).n_movements == 2
    assert _plan(occasions=("prelude", "fugue"), seams=()).n_movements == 1
    assert _plan(occasions=("suite",)).n_movements == 1
    # falsifier: a kept piece with no occasion is flagged (name NULL), not named.
    assert _plan(occasions=()).flagged is True
    assert _plan(occasions=("invention",)).flagged is False
