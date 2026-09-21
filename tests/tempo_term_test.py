"""Falsifiable tests for affect-sourced tempo (finding #0065).

Tempo *intent* (an Italian term, or deliberately unmarked) is owned by the
affect and carried on ResolvedBrief; the bpm is DERIVED from the term in its
metre/density context, in the planner; and the engraved marking shows the word
(never a bare number) or nothing when unmarked. Each test below is the
falsifiable counter-fixture the finding mandates: it FAILS for the wrong
design (a flat term->bpm table, a fabricated word on an unmarked piece, a
number printed without its word).
"""

from fractions import Fraction
from pathlib import Path

import mido
import pytest

from brief.brief_resolver import resolve
from driver import compose
from theory.tempo_notation import metronome_per_minute
from planner.tempo import derive_tempo_bpm, engraved_tempo_marking


@pytest.fixture
def dirs():
    root = Path(__file__).parent.parent
    return {
        "genres_dir": root / "data" / "genres",
        "affects_dir": root / "data" / "rhetoric" / "affects",
    }


# ---------------------------------------------------------------------------
# 1. Two affects with different tempo character -> different tempo_term AND
#    different derived tempo_bpm. (Rejects "every piece at 96".)
# ---------------------------------------------------------------------------


def check_contrasting_affects_yield_different_term_and_bpm(dirs):
    """Klage (grave minor) vs Freude (brisk major), both on the invention
    genre (no explicit `tempo:` so the bpm DESCENDS from the affect). The
    terms differ and the realised bpm differs -- and the grave one is the
    slower. Falsifiable: revert to the flat DEFAULT_TEMPO_BPM and both land on
    96, failing the strict inequality."""
    grief = resolve(
        genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Klage", "home_key": "Am"},
    )
    joy = resolve(
        genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Freude", "home_key": "C"},
    )
    assert grief.tempo_term == "Grave"
    assert joy.tempo_term == "Allegro"
    assert grief.tempo_term != joy.tempo_term
    assert grief.tempo_bpm != joy.tempo_bpm
    assert grief.tempo_bpm < joy.tempo_bpm, (
        "a grave lament must derive a slower bpm than a brisk joy"
    )


# ---------------------------------------------------------------------------
# 2. An unmarked tempo intent (tempo_term None) prints NO engraved marking and
#    still derives a playable bpm. No shipped affect is unmarked, but the None
#    path is live defensive handling (an affect file may omit tempo_term), so
#    it is pinned at the pure-function boundary. (Rejects fabricating a word
#    for an unmarked urtext piece.)
# ---------------------------------------------------------------------------


def check_none_term_prints_no_marking_and_still_plays():
    """A None tempo_term (an unmarked urtext piece) prints NO tempo marking --
    not even a metronome mark -- yet still derives a playable bpm. Falsifiable:
    make the marking builder bucket the bpm into a word, or the derivation
    return 0 for a None term, and this fails."""
    bpm = derive_tempo_bpm(None, metre=(4, 4), base_subdivision=16)
    assert bpm > 0, "an unmarked piece still needs a playable bpm"
    marking = engraved_tempo_marking(
        tempo_term=None, tempo_bpm=bpm, metronome=True,
    )
    assert marking is None, (
        "an unmarked piece must print NO tempo marking -- not even a metronome "
        "mark; the engraver emits nothing"
    )


# ---------------------------------------------------------------------------
# 3. Same term, two metres / note densities -> derived bpm differs. (Rejects a
#    flat term->bpm table.)
# ---------------------------------------------------------------------------


def check_same_term_different_metre_gives_different_bpm():
    """Andante in 4/4 vs Andante in 6/8 (same grain) -> different bpm: the compound metre counts
    its density over one dotted-quarter beat (6 sixteenths) against its own reference, where a
    simple metre counts per quarter (4) against its own. Pure planner function, no resolve.
    Falsifiable: collapse the two spans to one and both equal the base."""
    simple = derive_tempo_bpm("Andante", metre=(4, 4), base_subdivision=16)
    compound = derive_tempo_bpm("Andante", metre=(6, 8), base_subdivision=16)
    assert simple != compound, (
        "the same term at a different metre must derive a different bpm -- "
        "not a flat term->bpm table"
    )


def check_same_term_different_density_gives_different_bpm():
    """Andante over a coarse grain (eighths) vs a fine grain (sixteenths), same
    metre -> different bpm: the denser prevailing surface takes the beat slower.
    Falsifiable: drop the density factor and both equal the base."""
    coarse = derive_tempo_bpm("Andante", metre=(4, 4), base_subdivision=8)
    fine = derive_tempo_bpm("Andante", metre=(4, 4), base_subdivision=16)
    assert fine < coarse, (
        "a finer prevailing grain (denser surface) must derive a SLOWER bpm -- "
        "the density factor, not a flat term->bpm table"
    )


def check_none_term_derives_default_playable_bpm():
    """No term -> the historical default bpm (an unmarked piece still plays),
    independent of metre/grain."""
    from common.constants import DEFAULT_TEMPO_BPM
    bpm = derive_tempo_bpm(None, metre=(4, 4), base_subdivision=16)
    assert bpm == DEFAULT_TEMPO_BPM


def check_derive_is_deterministic():
    """A005: the derivation is pure -- identical inputs give identical bpm
    every call, no RNG."""
    a = derive_tempo_bpm("Allegro", metre=(4, 4), base_subdivision=16)
    b = derive_tempo_bpm("Allegro", metre=(4, 4), base_subdivision=16)
    assert a == b


# ---------------------------------------------------------------------------
# 4. Engraved marking with a non-None term shows the word, and (metronome on)
#    "term (quarter = N)"; the MIDI for the same piece carries the matching
#    set_tempo.
# ---------------------------------------------------------------------------


def check_marking_shows_word_without_metronome():
    """Term present, metronome off -> just the word (no number)."""
    assert engraved_tempo_marking("Allegro", 132, metronome=False) == "Allegro"


def check_marking_shows_word_and_metronome_together():
    """Term present, metronome on -> the word AND the number, side by side --
    never the number alone. Falsifiable: print "= 96" without the word and the
    membership assert below fails."""
    mark = engraved_tempo_marking("Andante", 84, metronome=True)
    assert mark is not None
    assert "Andante" in mark, "the word must be present"
    assert "84" in mark, "the metronome number must be present"
    assert mark.index("Andante") < mark.index("84"), (
        "the word leads the number; the number never stands alone"
    )


def check_marking_for_grave_klage_piece(dirs):
    """End-to-end: a Klage invention resolves Grave, and its marking shows
    Grave with its derived bpm."""
    result = resolve(
        genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Klage", "home_key": "Am"},
    )
    mark = engraved_tempo_marking(
        result.tempo_term, result.tempo_bpm, metronome=True,
    )
    assert mark is not None and mark.startswith("Grave")
    assert str(result.tempo_bpm) in mark


def _mid_set_tempo_bpm(mid_path: Path) -> int:
    """Read the set_tempo meta back as a quarter-note bpm (exact: the writer
    stores 60_000_000 // bpm microseconds-per-quarter)."""
    mid = mido.MidiFile(str(mid_path))
    for track in mid.tracks:
        for msg in track:
            if msg.type == "set_tempo":
                return 60_000_000 // msg.tempo
    raise AssertionError(f"no set_tempo meta in {mid_path}")


def check_midi_carries_derived_bpm_matching_term(dirs, tmp_path):
    """The same Freude invention whose term is Allegro: the rendered .mid's
    set_tempo equals the planner-derived bpm (the number stays in the model
    for MIDI/humanisation, even as the page shows the word). Falsifiable: if
    the writer ignored the derived bpm and hard-coded 96, the bpm read back
    would not equal the resolved tempo_bpm."""
    brief = {"genre": "invention", "affect": "Freude",
             "home_key": "C", "tension_curve": "arch", "seed": 42}
    result = resolve(
        genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
        brief=dict(brief),
    )
    assert result.tempo_term == "Allegro"
    composed = compose(
        brief_dict=dict(brief),
        output_dir=tmp_path,
        trace=False,
        humanise_profile=None,
    )
    assert composed.mid_path is not None
    written_bpm = _mid_set_tempo_bpm(composed.mid_path)
    assert written_bpm == result.tempo_bpm, (
        f"the .mid set_tempo ({written_bpm}) must equal the planner-derived "
        f"bpm ({result.tempo_bpm}); the derived number must reach the MIDI"
    )
    # And that derived bpm is NOT the flat 96 default -- the affect moved it.
    assert written_bpm != 96, (
        "a brisk Allegro invention must render faster than the old flat 96"
    )


def check_explicit_genre_tempo_wins_over_affect_term(dirs):
    """The minuet declares `tempo: 159`; that explicit notated speed is
    sovereign over the affect's derived term (a dance carries its
    characteristic pace). Falsifiable: derive from the term regardless and the
    bpm would not be 159."""
    result = resolve(
        genres_dir=dirs["genres_dir"], affects_dir=dirs["affects_dir"],
        brief={"genre": "minuet", "affect": "Freude", "home_key": "C"},
    )
    assert result.tempo_bpm == 159


# ---------------------------------------------------------------------------
# Guard falsifiability: the derivation and marking reject faulty input.
# ---------------------------------------------------------------------------


def check_derive_rejects_unknown_term():
    """A term outside the base-bpm ladder is a programming error, caught at
    the planner boundary. Falsifiable: a silent .get fallback would not raise."""
    with pytest.raises(AssertionError):
        derive_tempo_bpm("Sprightly", metre=(4, 4), base_subdivision=16)


def check_marking_rejects_unknown_term():
    with pytest.raises(AssertionError):
        engraved_tempo_marking("Sprightly", 100, metronome=False)


def check_bad_affect_tempo_term_rejected_at_resolve(dirs, tmp_path):
    """The affect YAML is untrusted: a typo'd tempo_term is a hard error at
    resolve time, not a silent fallback. Falsifiable: add the word to tempo_terms.yaml
    or drop the check and this stops raising. Every other key is legal (the
    affect key set is closed, #0397), so the tempo_term is the only fault."""
    bad_affect = tmp_path / "bogus.yaml"
    bad_affect.write_text(
        "name: Bogus\n"
        "mode: major\n"
        "key_set: [C]\n"
        "tempo_term: Sprightly\n"
        "interval_vocabulary:\n"
        "  step_bias: 0.7\n"
        "  max_leap_semitones: 7\n"
        "  ascending_bias: 0.5\n"
        "  chromaticism: none\n"
        "  min_characteristic_leap_semitones: 4\n"
        "contour: mixed\n"
        "default_tension_curve: arch\n"
        "notes_per_bar: [4, 7]\n"
        "rhythmic_archetype: running\n"
        "sequenceability_weight: 0.9\n",
        encoding="ascii",
    )
    with pytest.raises(ValueError, match="tempo_term"):
        resolve(
            genres_dir=dirs["genres_dir"], affects_dir=tmp_path,
            brief={"genre": "invention", "affect": "Bogus", "home_key": "C"},
        )


# ---------------------------------------------------------------------------------------------
# #0486: a BAR is notation, not time. A simple metre counts its density per QUARTER, so the same
# surface derives the same speed however it is barred; a COMPOUND metre keeps its dotted-quarter
# beat, which the operator's ear settled before #0486 existed. These pin BOTH halves, because the
# tempting "tidy-up" is to unify the two references -- which would undo his September ruling.


def check_barring_the_same_surface_does_not_change_its_speed():
    """THE #0486 fixture. Running sixteenths in 4/4, 3/4 and 2/4 are the SAME music barred three
    ways, and must derive ONE bpm. Before the fix they derived 51, 59 and 73 -- a 41% spread from
    nothing but the barlines. Falsifiable: count per bar again and all three diverge."""
    bpms = {metre: derive_tempo_bpm("Andante", metre=metre, base_subdivision=16)
            for metre in ((4, 4), (3, 4), (2, 4))}
    assert len(set(bpms.values())) == 1, (
        f"identical running music barred three ways must derive one tempo, got {bpms} -- "
        f"the density is being counted over the BAR, which is notation and not time")


def check_the_simple_anchor_is_the_ear_approved_speed():
    """The anchor is not arbitrary: Andante sixteenths derive 59, the render the operator's ear
    called "tempo is perfect" (2026-09-18, a 3/4 cello prelude). Falsifiable: move
    `reference_notes_per_quarter` and this fails."""
    assert derive_tempo_bpm("Andante", metre=(3, 4), base_subdivision=16) == 59


def check_compound_metres_keep_their_ear_set_speed():
    """The narrow half of the ruling. Compound was fixed by ear BEFORE #0486 -- the operator heard
    6/8 and 9/8 as "half speed" against a 4/4 (2026-09-17) and approved a 3/8 at dotted-quarter 56,
    "brisk" (2026-08-25). Counting compound per quarter too would derive 39 there, one notch from
    the 40 he rejected. Falsifiable: point compound at the simple reference and this fails."""
    for metre in ((3, 8), (6, 8), (9, 8), (12, 8)):
        quarter = derive_tempo_bpm("Andante", metre=metre, base_subdivision=16)
        assert quarter == 84, f"{metre} derived {quarter}, not the ear-set 84"
        assert metronome_per_minute(metre, quarter) == 56, (
            f"{metre} must print dotted-quarter 56, the 2026-08-25 'brisk' approval")


def check_a_denser_surface_still_takes_the_beat_slower():
    """The density factor must survive the unit change -- it is the whole point of the derivation.
    Sixteenths are denser than eighths and must derive a slower beat in the same metre."""
    assert (derive_tempo_bpm("Andante", metre=(4, 4), base_subdivision=16)
            < derive_tempo_bpm("Andante", metre=(4, 4), base_subdivision=8))
