"""Isolation tests for DcpSubjectSource (the committed DCP subject library).

Selection is by frame -> mode -> seed against a committed manifest, then the
chosen row realises to the brief's key. The tests build a tiny committed library
on disk and assert: the right row is picked (seed modulo the mode pool), the key
is relabelled to the brief's, mode filtering is honoured, and the two coverage
gaps (no frame folder / no row in the brief's mode) are FALSIFIABLY refused. The
register-arch gate keys on the FRAME's own line count (its header's `voice_count`,
nvoice_parts.md S10.6 item 124), so a header that omits it, or states a non-integer, is
refused naming the manifest on the imitative consort path that reads it.
"""
import dataclasses
import re
from pathlib import Path

import pytest
import yaml

from common.domain import GeneratedSubjectPair
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_frame import frame_dirname
from subject_source import SubjectSource
from subject_source_dcp import DcpSubjectSource
from theory.harmony_degrees import compute_pitch_levels

# Every committed frame header states its own line count (`voice_count`), which the register-arch draw gate reads.
_FRAME: dict = {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar", "voice_count": 2}


# The countersubject's diatonic offset from the subject: a THIRD above makes a trivially legal
# pair (parallel thirds, no hard fault against the answer either), a UNISON makes an illegal one.
# The fixtures carry no `answer_clean` stamp: `pair_from_survivor` recomputes the verdict from the
# pitches (2026-09-21, #0510), so a row must genuinely BE what it claims. The old fixtures stamped
# `answer_clean: True` on pairs the gate refuses, and the stamp is no longer read.
_CS_CLEAN_STEPS: int = 2
_CS_DIRTY_STEPS: int = 0
_CS2_STEPS: int = -2


def _row(*, seed: int, home_mode: str, degrees: list[int], cs_steps: int = _CS_CLEAN_STEPS) -> dict:
    """A committed, NAMED library row (every committed row carries a stem) whose countersubject sits
    *cs_steps* diatonic steps from the subject. The subject's pitch levels are DERIVED from its
    degrees, so the row is internally consistent and the second-entry gate can judge it truthfully;
    selection is what these fixtures test, so the default offset is one the gate passes."""
    n: int = len(degrees)
    levels: list[int] = compute_pitch_levels(degrees)
    cs_levels: list[int] = [level + cs_steps for level in levels]
    return {
        "stem": f"subject_{home_mode}_{seed}_{''.join(str(d) for d in degrees)}",
        "seed": seed, "home_mode": home_mode, "subject_degrees": degrees,
        "subject_durations": ["1/4"] * n,
        "subject_pitch_levels": levels,
        "cs_degrees": [((degrees[0] - 1 + level) % 7) + 1 for level in cs_levels],
        "cs_durations": ["1/4"] * n, "cs_pitch_levels": cs_levels,
        "kopfmotiv_notes": 2,
    }


_MAJ_A: dict = _row(seed=0, home_mode="major", degrees=[1, 4, 2, 3, 5])
_MAJ_B: dict = _row(seed=1, home_mode="major", degrees=[1, 2, 3, 4])
_MIN_C: dict = _row(seed=0, home_mode="minor", degrees=[1, 3, 5, 3])


def _triple_row(*, seed: int, home_mode: str, degrees: list[int]) -> dict:
    """A committed TRIPLE row (design S8): a 2-voice row PLUS a moving third line (cs2)
    a register below CS1 and the skeleton it solved over. What a promoted 3-voice frame
    lists; the source realises it to a cs2-bearing pair."""
    r: dict = _row(seed=seed, home_mode=home_mode, degrees=degrees)
    n: int = len(degrees)
    cs2_levels: list[int] = [level + _CS2_STEPS for level in r["subject_pitch_levels"]]
    r["cs2_degrees"] = [((degrees[0] - 1 + level) % 7) + 1 for level in cs2_levels]
    r["cs2_durations"] = ["1/4"] * n
    r["cs2_pitch_levels"] = cs2_levels
    r["harmonic_skeleton"] = ["I"]
    return r


def _three_voice_library(tmp_path: Path, rows: list[dict]) -> Path:
    """A committed 3-voice sinfonia frame under *tmp_path*: the `_3v`-suffixed folder a
    voice_count=3 brief resolves to (subject_dcp_frame.frame_dirname), with a voice_count
    header so the promoter/reader recover it."""
    root: Path = tmp_path / "subjects"
    (root / "4-4_1bar_bar_3v").mkdir(parents=True)
    (root / "4-4_1bar_bar_3v" / "subject_prizes.yaml").write_text(
        yaml.safe_dump({
            "frame": {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar", "voice_count": 3},
            "subjects": rows,
        }), encoding="utf-8")
    return root


def _library(
    tmp_path: Path, rows: list[dict], frame: dict = _FRAME, prizes: list[dict] | None = None,
) -> Path:
    """Write a committed one-frame library under *tmp_path* and return its root. *rows* is the
    capped ranked `subjects:` span; *prizes* the full grail stratum a real manifest carries above
    it (a prize inside the cap is repeated VERBATIM in both spans, one outside it is not)."""
    root: Path = tmp_path / "subjects"
    frame_dir: str = frame_dirname(
        metre=tuple(frame["metre"]), bars=frame["bars"],
        harmonic_rhythm=frame["harmonic_rhythm"],
        voice_count=frame.get("voice_count", 2), invertible=frame.get("invertible", True))
    (root / frame_dir).mkdir(parents=True)
    manifest: dict = {"frame": frame, "subjects": rows}
    if prizes is not None:
        manifest["prizes"] = prizes
    (root / frame_dir / "subject_prizes.yaml").write_text(
        yaml.safe_dump(manifest), encoding="utf-8")
    return root


def check_selects_by_seed_and_realises_to_brief_key(tmp_path: Path) -> None:
    """seed indexes the mode pool (modulo its length); the returned pair carries
    the BRIEF's key, not the library row's spelling key."""
    root: Path = _library(tmp_path, [_MAJ_A, _MAJ_B])
    src: DcpSubjectSource = DcpSubjectSource(library_root=root)

    first: GeneratedSubjectPair = src.generate(
        brief=a_brief(mode="major", home_key="G", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=0))
    assert isinstance(first, GeneratedSubjectPair)
    assert first.subject_degrees == _MAJ_A["subject_degrees"]
    assert first.home_key == "G"  # realised to the brief's key

    second: GeneratedSubjectPair = src.generate(
        brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=1))
    assert second.subject_degrees == _MAJ_B["subject_degrees"]


def check_seed_wraps_modulo_the_pool(tmp_path: Path) -> None:
    """A seed past the pool size wraps (no index error): seed 2 -> pool[0]."""
    root: Path = _library(tmp_path, [_MAJ_A, _MAJ_B])
    out: GeneratedSubjectPair = DcpSubjectSource(library_root=root).generate(
        brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=2))
    assert out.subject_degrees == _MAJ_A["subject_degrees"]


def check_a_line_brief_draws_the_line_frame(tmp_path: Path) -> None:
    """A brief with `invertible: false` (the invention, sg_engaging_subjects_solution.md 4.6) draws from the
    `_line` folder. REJECT: an invertible brief over a library holding only the line frame is refused with
    the missing invertible frame named -- the two frames never stand in for each other."""
    root: Path = _library(tmp_path, [_MAJ_A], frame={**_FRAME, "invertible": False})
    src: DcpSubjectSource = DcpSubjectSource(library_root=root)
    line: GeneratedSubjectPair = src.generate(brief=a_brief(
        mode="major", metre=(4, 4), subject_length_bars=1, harmonic_rhythm="bar", seed=0,
        invertible=False))
    assert line.subject_degrees == _MAJ_A["subject_degrees"]
    with pytest.raises(AssertionError, match="frame '4-4_1bar_bar_2v'"):
        src.generate(brief=a_brief(
            mode="major", metre=(4, 4), subject_length_bars=1, harmonic_rhythm="bar", seed=0))


def check_mode_filter_selects_minor_row(tmp_path: Path) -> None:
    """A minor brief draws ONLY from minor-key rows, even when majors precede."""
    root: Path = _library(tmp_path, [_MAJ_A, _MAJ_B, _MIN_C])
    out: GeneratedSubjectPair = DcpSubjectSource(library_root=root).generate(
        brief=a_brief(mode="minor", home_key="Em", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=0))
    assert out.subject_degrees == _MIN_C["subject_degrees"]
    assert out.home_key == "Em"


def check_a_minor_draw_walks_past_a_subject_that_never_sounds_its_tonic(tmp_path: Path) -> None:
    """A minor seed landing on a row whose subject never sounds degree 1 (it is heard in the relative major: Bob,
    "ends in the wrong key") draws the next row that does."""
    tonicless: dict = _row(seed=1, home_mode="minor", degrees=[5, 6, 7, 6, 5, 4, 3])
    root: Path = _library(tmp_path, [tonicless, _MIN_C])
    out: GeneratedSubjectPair = DcpSubjectSource(library_root=root).generate(
        brief=a_brief(mode="minor", home_key="Dm", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=0))
    assert out.subject_degrees == _MIN_C["subject_degrees"]


def check_a_minor_library_that_never_sounds_its_tonic_is_refused(tmp_path: Path) -> None:
    """REJECT: no minor row states its tonic, so the draw refuses with the cause named -- never a tonicless subject."""
    root: Path = _library(tmp_path, [_row(seed=1, home_mode="minor", degrees=[5, 6, 7, 6, 5, 4, 3])])
    with pytest.raises(AssertionError, match="states its tonic"):
        DcpSubjectSource(library_root=root).generate(
            brief=a_brief(mode="minor", home_key="Dm", metre=(4, 4),
                          subject_length_bars=1, harmonic_rhythm="bar", seed=0))


def check_a_major_subject_is_not_read_for_its_tonic(tmp_path: Path) -> None:
    """A major row that never sounds degree 1 is still drawn (the rule is the minor mode's relative-major pull)."""
    tonicless: dict = _row(seed=0, home_mode="major", degrees=[3, 4, 5, 4, 3, 2])
    root: Path = _library(tmp_path, [tonicless])
    out: GeneratedSubjectPair = DcpSubjectSource(library_root=root).generate(
        brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=0))
    assert out.subject_degrees == tonicless["subject_degrees"]


def check_pinned_subject_stem_overrides_the_seed_draw(tmp_path: Path) -> None:
    """A `brief.subject_stem` names one committed row exactly (the --subject pin),
    overriding the seed/mode draw; a stem absent from the frame is FALSIFIABLY
    refused, never silently seed-drawn."""
    rows: list[dict] = [dict(_MAJ_A, stem="alpha"), dict(_MAJ_B, stem="prize_target")]
    src: DcpSubjectSource = DcpSubjectSource(library_root=_library(tmp_path, rows))
    # seed=0 would draw pool[0] (_MAJ_A); the pin forces prize_target (_MAJ_B).
    base = a_brief(mode="major", home_key="C", metre=(4, 4),
                   subject_length_bars=1, harmonic_rhythm="bar", seed=0)
    pinned: GeneratedSubjectPair = src.generate(
        brief=dataclasses.replace(base, subject_stem="prize_target"))
    assert pinned.subject_degrees == _MAJ_B["subject_degrees"]
    assert pinned.source_stem == "prize_target"  # the pair names the row it came from
    with pytest.raises(AssertionError, match="not in committed frame"):
        src.generate(brief=dataclasses.replace(base, subject_stem="no_such_stem"))


def check_pin_names_its_row_ignoring_case(tmp_path: Path) -> None:
    """A pin names its row ignoring case (operator ruling 2026-09-28: `prize_c_42_09` typed for the
    committed `prize_C_42_09`); the pair carries the ROW's own spelling, not the pin's."""
    rows: list[dict] = [dict(_MAJ_A, stem="alpha"), dict(_MAJ_B, stem="prize_C_42_09")]
    src: DcpSubjectSource = DcpSubjectSource(library_root=_library(tmp_path, rows))
    base = a_brief(mode="major", home_key="C", metre=(4, 4),
                   subject_length_bars=1, harmonic_rhythm="bar", seed=0)
    pinned: GeneratedSubjectPair = src.generate(
        brief=dataclasses.replace(base, subject_stem="prize_c_42_09"))
    assert pinned.subject_degrees == _MAJ_B["subject_degrees"]
    assert pinned.source_stem == "prize_C_42_09"


def check_pin_matching_two_rows_by_case_is_refused(tmp_path: Path) -> None:
    """FALSIFIABLE: two committed rows that differ only by case would make a case-insensitive pin
    ambiguous, so the pin is refused with both rows named -- never the first one silently."""
    rows: list[dict] = [dict(_MAJ_A, stem="prize_C_1"), dict(_MAJ_B, stem="prize_c_1")]
    src: DcpSubjectSource = DcpSubjectSource(library_root=_library(tmp_path, rows))
    base = a_brief(mode="major", home_key="C", metre=(4, 4),
                   subject_length_bars=1, harmonic_rhythm="bar", seed=0)
    with pytest.raises(AssertionError, match="differ only by case"):
        src.generate(brief=dataclasses.replace(base, subject_stem="prize_C_1"))


def check_seed_draw_carries_the_row_stem(tmp_path: Path) -> None:
    """An unpinned seed draw carries the drawn row's stem on the pair (`source_stem`), so the
    piece can name the subject it played while the brief's subject_stem stays the absent pin."""
    root: Path = _library(tmp_path, [_MAJ_A, _MAJ_B])
    out: GeneratedSubjectPair = DcpSubjectSource(library_root=root).generate(
        brief=a_brief(mode="major", home_key="G", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=1))
    assert out.source_stem == _MAJ_B["stem"]


def check_unnamed_row_is_refused(tmp_path: Path) -> None:
    """FALSIFIABLE: every committed row is named (operator ruling 2026-09-15); a manifest holding
    a row with no stem is refused with the finalizer named, never played anonymously. The library
    is the two spans deduped BY stem (#0497), so the refusal fires while they are unioned."""
    root: Path = _library(tmp_path, [dict(_MAJ_A, stem=None)])
    with pytest.raises(AssertionError, match="carries no stem"):
        DcpSubjectSource(library_root=root).generate(
            brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                          subject_length_bars=1, harmonic_rhythm="bar", seed=0))


# --- the library is BOTH spans (#0497) ------------------------------------------------

def check_a_prize_outside_the_ranked_cap_is_drawable_by_seed(tmp_path: Path) -> None:
    """#0497 FALSIFIER: a prize listed in `prizes:` but truncated out of the capped `subjects:`
    span is reachable by a blind seed -- the line frame's twelve best rows were drawable only by
    a `--subject` pin. Seed 1 indexes past the one ranked row onto the prize; reading `subjects:`
    alone wraps back onto the ranked row instead."""
    root: Path = _library(tmp_path, [_MAJ_A], prizes=[_MAJ_B])
    out: GeneratedSubjectPair = DcpSubjectSource(library_root=root).generate(
        brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=1))
    assert out.subject_degrees == _MAJ_B["subject_degrees"]
    assert out.source_stem == _MAJ_B["stem"]


def check_a_prize_inside_the_cap_is_not_drawn_twice(tmp_path: Path) -> None:
    """A prize whose rank floats it inside the cap is listed VERBATIM in both spans (all 33 of the
    invertible frame's are), so the union dedups it by stem: the pool stays two rows and seed 2
    wraps to pool[0]. Undeduped it would be three rows, drawing that prize at double weight and
    landing seed 2 on the duplicate."""
    root: Path = _library(tmp_path, [_MAJ_A, _MAJ_B], prizes=[_MAJ_B])
    out: GeneratedSubjectPair = DcpSubjectSource(library_root=root).generate(
        brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=2))
    assert out.subject_degrees == _MAJ_A["subject_degrees"]


def check_prize_only_draw_walks_only_the_prize_span(tmp_path: Path) -> None:
    third = _row(seed=2, home_mode="major", degrees=[1, 3, 2, 1])
    # A prize is a row that meets the grail rung on its own profile: the manifest's stored list does not make one.
    grail = {"invertible_at": [8, 10, 12], "stretto_offsets": [{"offset": "1/4", "overlap": 0.5, "quality": 0.5}],
             "inversion_stretto_offsets": [{"offset": "1/4", "overlap": 0.5, "quality": 0.5}],
             "inversion_shifts": [{"distance": 8, "diatonic_shift": 14}, {"distance": 10, "diatonic_shift": 16},
                                  {"distance": 12, "diatonic_shift": 18}]}
    root = _library(tmp_path, [third], prizes=[{**_MAJ_A, **grail}, {**_MAJ_B, **grail}])
    source = DcpSubjectSource(library_root=root)
    brief = a_brief(mode="major", home_key="C", metre=(4, 4),
                    subject_length_bars=1, harmonic_rhythm="bar", seed=0)
    assert source.generate(brief=brief).source_stem == third["stem"]
    prize_brief = dataclasses.replace(brief, subject_prizes_only=True)
    assert source.generate(brief=prize_brief).source_stem == _MAJ_A["stem"]
    next_prize = dataclasses.replace(prize_brief, draw_offset=1)
    assert source.generate(brief=next_prize).source_stem == _MAJ_B["stem"]
    with pytest.raises(AssertionError, match="No committed minor prize"):
        source.generate(brief=dataclasses.replace(prize_brief, mode="minor", home_key="Am"))


def check_unnamed_prize_row_is_refused(tmp_path: Path) -> None:
    """FALSIFIABLE: the naming invariant covers the PRIZE span too, because the union dedups by
    stem -- an unnamed prize would otherwise be silently dropped behind a `None` key rather than
    drawn. Refused with the finalizer named, although the drawn row itself is named."""
    root: Path = _library(tmp_path, [_MAJ_A], prizes=[dict(_MAJ_B, stem=None)])
    with pytest.raises(AssertionError, match="carries no stem"):
        DcpSubjectSource(library_root=root).generate(
            brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                          subject_length_bars=1, harmonic_rhythm="bar", seed=0))


def check_missing_frame_folder_is_refused(tmp_path: Path) -> None:
    """FALSIFIABLE coverage gate: a brief whose frame has no committed folder is
    refused with the sweep+promote fix named."""
    root: Path = _library(tmp_path, [_MAJ_A])  # only 4-4_1bar_bar_2v exists
    with pytest.raises(AssertionError, match="no committed DCP subjects"):
        DcpSubjectSource(library_root=root).generate(
            brief=a_brief(mode="major", home_key="C", metre=(3, 4),
                          subject_length_bars=2, harmonic_rhythm="bar", seed=0))


def check_missing_mode_is_refused(tmp_path: Path) -> None:
    """FALSIFIABLE: a frame present but with no row in the brief's mode is refused
    (not silently back-filled from the other mode)."""
    root: Path = _library(tmp_path, [_MAJ_A, _MAJ_B])  # major only
    with pytest.raises(AssertionError, match="no minor subject"):
        DcpSubjectSource(library_root=root).generate(
            brief=a_brief(mode="minor", home_key="Am", metre=(4, 4),
                          subject_length_bars=1, harmonic_rhythm="bar", seed=0))


def check_satisfies_subject_source_protocol(tmp_path: Path) -> None:
    """DcpSubjectSource is structurally a SubjectSource (the port contract)."""
    src: SubjectSource = DcpSubjectSource(library_root=_library(tmp_path, [_MAJ_A]))
    assert isinstance(
        src.generate(brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                                   subject_length_bars=1, harmonic_rhythm="bar",
                                   seed=0)),
        GeneratedSubjectPair)


def check_three_voice_pair_never_lacks_cs2(tmp_path: Path) -> None:
    """#0076 (design S8): a 3-voice sinfonia brief resolves to the promoted TRIPLE frame
    (`4-4_1bar_bar_3v`, keyed by brief.voice_count) and draws a pair that ALWAYS carries a
    complete second countersubject -- never a cs2=None. The source admits only cs2-bearing
    triples into a 3-voice frame, so a 3-voice draw cannot silently degrade to a two-voice
    pair. (The old generate()-targeted guard was excised ec7ca91d; this retargets it to the
    live DcpSubjectSource draw path.)"""
    row: dict = _triple_row(seed=0, home_mode="major", degrees=[1, 4, 2, 3])
    src: DcpSubjectSource = DcpSubjectSource(library_root=_three_voice_library(tmp_path, [row]))
    pair: GeneratedSubjectPair = src.generate(
        brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=0, voice_count=3))
    assert pair.cs2_degrees is not None, (
        "a 3-voice draw must carry a second counter-subject (the #0076 guarantee)")
    assert pair.cs2_durations is not None and pair.cs2_pitch_levels is not None
    assert len(pair.cs2_degrees) == len(pair.cs2_durations) == len(pair.cs2_pitch_levels), (
        "the cs2 line's degrees, durations and pitch_levels must be parallel")


def check_two_voice_brief_draws_the_unsuffixed_frame(tmp_path: Path) -> None:
    """A voice_count=2 brief still resolves to the un-suffixed 2-voice frame -- the `_3v`
    suffix is 3-voice-only, so the committed 2-voice library is reached exactly as before."""
    out: GeneratedSubjectPair = DcpSubjectSource(library_root=_library(tmp_path, [_MAJ_A])).generate(
        brief=a_brief(mode="major", home_key="C", metre=(4, 4),
                      subject_length_bars=1, harmonic_rhythm="bar", seed=0, voice_count=2))
    assert out.subject_degrees == _MAJ_A["subject_degrees"]
    assert out.cs2_degrees is None  # a 2-voice draw carries no third line


# --- the intricacy ladder (settled 2026-08-19) -------------------------------------

def _prof_row(
    *, seed: int, degrees: list[int], invertible_at: list[int], stretto: bool,
) -> dict:
    """A major row stamped with an invertibility profile (and matching exchange shifts,
    which pair_from_survivor requires) and an optional viable stretto."""
    r: dict = _row(seed=seed, home_mode="major", degrees=degrees)
    r["invertible_at"] = list(invertible_at)
    r["inversion_shifts"] = [{"distance": d, "diatonic_shift": 14} for d in invertible_at]
    r["stretto_offsets"] = (
        [{"offset": "3/16", "overlap": 0.8, "quality": 0.9}] if stretto else []
    )
    return r


# octave-only + stretto (fails rich AND tour_de_force); {10,12} no stretto (passes rich,
# fails tour_de_force); {10,12} + stretto WITHOUT octave (the prize -- octave not required).
_OCT_STR: dict = _prof_row(seed=0, degrees=[1, 4, 2], invertible_at=[8], stretto=True)
_RICH_NOSTR: dict = _prof_row(seed=1, degrees=[1, 2, 3], invertible_at=[8, 10, 12], stretto=False)
_PRIZE: dict = _prof_row(seed=2, degrees=[3, 2, 1], invertible_at=[10, 12], stretto=True)


def _major_brief(*, seed: int, intricacy: str):
    return dataclasses.replace(
        a_brief(mode="major", home_key="C", metre=(4, 4),
                subject_length_bars=1, harmonic_rhythm="bar", seed=seed),
        intricacy=intricacy,
    )


def check_intricacy_ordinary_draws_the_whole_pool(tmp_path: Path) -> None:
    """The default rung filters nothing -- seed 0 draws pool[0] regardless of profile."""
    src = DcpSubjectSource(library_root=_library(tmp_path, [_OCT_STR, _RICH_NOSTR, _PRIZE]))
    out = src.generate(brief=_major_brief(seed=0, intricacy="ordinary"))
    assert out.subject_degrees == _OCT_STR["subject_degrees"]


def check_intricacy_rich_requires_tenth_and_twelfth(tmp_path: Path) -> None:
    """`rich` keeps only {10 & 12} rows (the octave-only row is filtered out), so seed 0
    lands on the first {10,12} row, not the octave-only pool[0]."""
    src = DcpSubjectSource(library_root=_library(tmp_path, [_OCT_STR, _RICH_NOSTR, _PRIZE]))
    out = src.generate(brief=_major_brief(seed=0, intricacy="rich"))
    assert out.subject_degrees == _RICH_NOSTR["subject_degrees"]


def check_intricacy_tour_de_force_draws_the_prize(tmp_path: Path) -> None:
    """`tour_de_force` keeps only {10 & 12} + stretto rows; here exactly one qualifies
    (WITHOUT the octave -- proving octave is not required), so it is drawn."""
    src = DcpSubjectSource(library_root=_library(tmp_path, [_OCT_STR, _RICH_NOSTR, _PRIZE]))
    out = src.generate(brief=_major_brief(seed=0, intricacy="tour_de_force"))
    assert out.subject_degrees == _PRIZE["subject_degrees"]


def check_intricacy_empty_stratum_is_refused(tmp_path: Path) -> None:
    """FALSIFIABLE: a frame with no row at the requested rung is refused with the
    lower-rung fix named, never silently drawn from a stratum it does not meet."""
    root = _library(tmp_path, [_OCT_STR, _RICH_NOSTR])  # no {10,12}+stretto row
    with pytest.raises(AssertionError, match="no major subject at intricacy"):
        DcpSubjectSource(library_root=root).generate(
            brief=_major_brief(seed=0, intricacy="tour_de_force"))


# --- the answer-clean draw gate (fixes the committed-library crash) --------------------

def _ac_row(*, seed: int, clean: bool) -> dict:
    """A major row that GENUINELY is, or is not, answer-clean, so a test can place a non-clean row
    at a chosen seed index. Cleanliness is carried by the countersubject's own offset and verified
    by the gate itself (`pair_from_survivor` -> `answer_profile`), never by a stamp: a stamp is a
    sweep-time cache and the composer stopped reading it when the answer transform moved (#0510)."""
    return _row(seed=seed, home_mode="major", degrees=[1, 4, 2, 3, 5],
                cs_steps=_CS_CLEAN_STEPS if clean else _CS_DIRTY_STEPS)


def _exp_brief(*, seed: int, exordium: str):
    return dataclasses.replace(
        a_brief(mode="major", home_key="C", metre=(4, 4), subject_length_bars=1,
                harmonic_rhythm="bar", seed=seed),
        exordium=exordium)


def check_answer_recipe_skips_non_answer_clean_row(tmp_path: Path) -> None:
    """A `standard_exposition` sounds the countersubject against the ANSWER, so the draw must skip
    a non-answer-clean row: seed 0 indexes pool[0] (non-clean), the walk substitutes pool[1] (clean),
    never handing the recipe a pair it would throw on (the committed-library C/1000 crash)."""
    root = _library(tmp_path, [_ac_row(seed=0, clean=False), _ac_row(seed=1, clean=True)])
    out = DcpSubjectSource(library_root=root).generate(
        brief=_exp_brief(seed=0, exordium="standard_exposition"))
    assert out.answer_clean, "the draw returned a non-answer-clean pair for an answer-based recipe"


def check_plan_walk_advances_past_the_previous_eligible_row(tmp_path: Path) -> None:
    """Several raw ranks can share one eligible successor. Each eligible row is visited once."""
    rows = [
        dict(_ac_row(seed=0, clean=False), stem="dirty"),
        dict(_ac_row(seed=1, clean=True), stem="first"),
        dict(_ac_row(seed=2, clean=False), stem="also_dirty"),
        dict(_ac_row(seed=3, clean=True), stem="second"),
    ]
    source = DcpSubjectSource(library_root=_library(tmp_path, rows))
    brief = _exp_brief(seed=0, exordium="standard_exposition")
    assert source.generate(brief=brief).source_stem == "first"
    assert source.generate(brief=dataclasses.replace(brief, draw_offset=1)).source_stem == "second"
    with pytest.raises(AssertionError, match="no additional eligible major subjects"):
        source.generate(brief=dataclasses.replace(brief, draw_offset=2))


def check_non_answer_recipe_takes_seed_row_byte_identical(tmp_path: Path) -> None:
    """A `stretto_exposition` uses the countersubject against the SUBJECT (answer-clean-agnostic), so
    the draw takes the seed-indexed row directly -- here the non-clean pool[0] -- unchanged by the
    answer-clean gate."""
    root = _library(tmp_path, [_ac_row(seed=0, clean=False), _ac_row(seed=1, clean=True)])
    out = DcpSubjectSource(library_root=root).generate(
        brief=_exp_brief(seed=0, exordium="stretto_exposition"))
    assert not out.answer_clean, (
        "a non-answer recipe must draw the seed-indexed row (pool[0], non-clean here), not skip it")


def check_answer_recipe_refuses_when_no_clean_row(tmp_path: Path) -> None:
    """FALSIFIABLE: an answer recipe over a pool with NO answer-clean row is refused with the
    re-sweep / other-exposition fix named -- never silently handed a non-clean pair."""
    root = _library(tmp_path, [_ac_row(seed=0, clean=False), _ac_row(seed=1, clean=False)])
    with pytest.raises(AssertionError, match="is answer_clean"):
        DcpSubjectSource(library_root=root).generate(
            brief=_exp_brief(seed=0, exordium="standard_exposition"))


def check_pin_on_non_answer_clean_row_is_refused_for_an_answer_recipe(tmp_path: Path) -> None:
    """FALSIFIABLE: a `--subject` pin skips the pool filters but NOT answer-cleanliness -- a pinned
    non-answer-clean row under `standard_exposition` is refused AT SELECTION with the cause named,
    never handed to the recipe to throw mid-compose (the invention prize_Am_24_01 crash). A pin on
    an answer-clean row in the same frame deploys."""
    rows = [dict(_ac_row(seed=0, clean=False), stem="dirty"),
            dict(_ac_row(seed=1, clean=True), stem="clean")]
    src = DcpSubjectSource(library_root=_library(tmp_path, rows))
    base = _exp_brief(seed=0, exordium="standard_exposition")
    with pytest.raises(AssertionError, match="pinned subject_stem 'dirty' is not answer_clean"):
        src.generate(brief=dataclasses.replace(base, subject_stem="dirty"))
    assert src.generate(brief=dataclasses.replace(base, subject_stem="clean")).answer_clean


def check_pin_on_non_answer_clean_row_deploys_for_a_subject_recipe(tmp_path: Path) -> None:
    """A `stretto_exposition` sounds the countersubject against the SUBJECT (answer-clean-agnostic),
    so the same pinned non-clean row still deploys -- the pin gate fires only where the exposition
    needs it."""
    rows = [dict(_ac_row(seed=0, clean=False), stem="dirty")]
    out = DcpSubjectSource(library_root=_library(tmp_path, rows)).generate(
        brief=dataclasses.replace(
            _exp_brief(seed=0, exordium="stretto_exposition"), subject_stem="dirty"))
    assert not out.answer_clean, "a subject-entry exposition must not refuse a non-clean pin"


# --- the register-arch gate reads the frame's own line count (nvoice_parts.md S10.6 item 124) ------

# A three-player consort of single-line instruments: the brief shape the register-arch gate runs for.
_TRIO_CONSORT: str = "wind_trio"


def _headed_three_line_library(tmp_path: Path, frame: dict) -> Path:
    """A committed `_3v` frame (the folder a voice_count=3 brief resolves to) whose header is *frame*."""
    root: Path = tmp_path / "subjects"
    (root / "4-4_1bar_bar_3v").mkdir(parents=True)
    rows: list[dict] = [_triple_row(seed=0, home_mode="major", degrees=[1, 4, 2, 3])]
    (root / "4-4_1bar_bar_3v" / "subject_prizes.yaml").write_text(
        yaml.safe_dump({"frame": frame, "subjects": rows}), encoding="utf-8")
    return root


@pytest.mark.parametrize("frame, refusal", [
    ({"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar"}, "states no `voice_count`"),
    ({"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar", "voice_count": "3"}, "must be an integer line count"),
], ids=["omitted", "not_an_integer"])
def check_a_frame_header_without_its_line_count_is_refused_naming_the_manifest(
        tmp_path: Path, frame: dict, refusal: str) -> None:
    """REJECT: an imitative three-part consort brief reaches the register-arch gate, which reads the FRAME's own
    line count; a header that omits it (or states a non-integer) is refused naming the manifest path and the
    re-promote fix, never read as a default."""
    root: Path = _headed_three_line_library(tmp_path, frame)
    brief = dataclasses.replace(
        a_brief(mode="major", home_key="C", metre=(4, 4), subject_length_bars=1, harmonic_rhythm="bar", seed=0,
                voice_count=3, composition_model="imitative"),
        consort=_TRIO_CONSORT)
    manifest: str = re.escape(str(root / "4-4_1bar_bar_3v" / "subject_prizes.yaml"))
    with pytest.raises(AssertionError, match=f"{manifest}.*{re.escape(refusal)}.*dcp_promote_subjects"):
        DcpSubjectSource(library_root=root).generate(brief=brief)
