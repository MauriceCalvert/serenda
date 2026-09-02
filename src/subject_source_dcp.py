# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""DCP subject source -- draw a certified pair from the committed DCP library.

`DcpSubjectSource` selects a subject/countersubject pair from the committed
counterpoint-solver library
(`data/counterpoint/subjects/<frame>/subject_prizes.yaml`) by the brief's frame
config (metre, subject length, harmonic rhythm) and mode, filters that pool to the
brief's INTRICACY rung (a query over each row's stamped invertibility profile:
ordinary any / rich {tenth & twelfth} / tour_de_force + a viable stretto), then to the
consort's PLAYABILITY (`consort_admits`, #0345 -- each line fits the narrowest actuator
compass) and, on the apex-seating weave path, to the register ARCH
(`register_admits` -- no line perforates the arch in every voice), picks one by seed (or
exactly the row a `brief.subject_stem` pins, which bypasses the pool filters), and
realises it to the brief's key.
A DCP subject carries a MODE, not a key -- the contour lives in the committed pitch
levels, keyless, so the row records `home_mode` (major/minor) and the draw matches it
to the brief's mode; "realise to key" then stamps the brief's key on the pair, nothing
transposed.

`pair_from_survivor` (the row->pair reconstruction) is lazy-imported inside
`.generate()`: it pulls the DCP bridge (and, until the severing phase, the old
generator), so a module-level edge would reintroduce the composition_model <->
subject_generator import cycle the subject-source seam exists to break. The
frame-directory naming is a LEAF import (no engine), safe at module scope.
"""
import dataclasses
from pathlib import Path

import yaml

from common.constants import (
    _ROOT,
    INTRICACY_GRAIL,
    INTRICACY_LEVELS,
    INTRICACY_ORDINARY,
    INTRICACY_RICH,
    INTRICACY_TOUR_DE_FORCE,
)
from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST, frame_dirname
from subject_source_admits import consort_admits
from subject_source_register_admits import register_admits

LIBRARY_ROOT: Path = _ROOT / "data" / "counterpoint" / "subjects"

# The smallest voice count the apex-seating weave realizer drives (mirrors
# driver._WOVEN_VOICE_COUNT): at/above it the N-voice imitative sinfonia seats to the
# register arch and warns on a perforation, so the register-arch draw gate engages; below
# it the 2-voice block path neither seats to apex nor perforates, so its draw is untouched.
_WEAVE_VOICE_FLOOR: int = 3

# The tenth AND twelfth (interval numbers) -- the valuable, voice-generating
# invertibilities a rich/tour-de-force draw requires. The octave (8) is a measured
# capability, never a requirement (settled 2026-08-19).
_RICH_DISTANCES: frozenset[int] = frozenset({10, 12})


def _meets_intricacy(*, row: dict, level: str) -> bool:
    """Does the committed *row* satisfy intricacy *level*? An ORDERED rung over the row's
    stamped invertibility profile: `ordinary` admits any legal subject; `rich` requires
    double counterpoint at the tenth AND twelfth; `tour_de_force` requires that AND a
    viable stretto (the prize); `grail` requires that AND a viable MIRROR stretto (the
    subject strettos against its own melodic inversion -- the full four-capability grail,
    bicinium_genre.md S1.4). The prize/grail is thus a QUERY over the profile, not a stored
    list (settled 2026-08-19), so the draw needs no re-sweep."""
    assert level in INTRICACY_LEVELS, (
        f"unknown intricacy level {level!r}; expected one of {list(INTRICACY_LEVELS)}"
    )
    if level == INTRICACY_ORDINARY:
        return True
    invertible: set[int] = {int(x) for x in (row.get("invertible_at") or [])}
    if not _RICH_DISTANCES <= invertible:
        return False
    if level == INTRICACY_RICH:
        return True
    if not row.get("stretto_offsets"):        # tour_de_force and grail: a viable stretto
        return False
    if level == INTRICACY_TOUR_DE_FORCE:
        return True
    # grail: also a viable mirror stretto (the fourth capability)
    return bool(row.get("inversion_stretto_offsets"))


def _select_row(
    *, manifest: dict, brief: ResolvedBrief, frame_dir: str, manifest_path: Path,
) -> dict:
    """The library row this brief draws. A pinned `subject_stem` names one row
    exactly (from any listed span -- prizes or ranked subjects); otherwise a
    mode-filtered, seed-indexed draw (one row per frame/mode/seed)."""
    if brief.subject_stem is not None:
        listed: list[dict] = manifest.get("prizes", []) + manifest.get("subjects", [])
        named: list[dict] = [r for r in listed if r.get("stem") == brief.subject_stem]
        assert named, (
            f"pinned subject_stem {brief.subject_stem!r} is not in committed frame "
            f"{frame_dir!r} ({manifest_path}) -- check the stem, or re-mine/promote "
            f"the frame so it lists that subject."
        )
        return named[0]
    by_mode: list[dict] = [
        row for row in manifest.get("subjects", [])
        if row["home_mode"] == brief.mode
    ]
    assert by_mode, (
        f"committed frame {frame_dir!r} has no {brief.mode} subject: re-sweep the "
        f"frame with a mode covering {brief.mode} and re-promote it."
    )
    # The intricacy rung filters the mode pool to the chosen stratum of the invertibility
    # profile BEFORE the seed-index -- the prize is a query over the committed rows, not a
    # stored list (settled 2026-08-19). `ordinary` is the whole pool (byte-identical draw).
    pool: list[dict] = [row for row in by_mode if _meets_intricacy(row=row, level=brief.intricacy)]
    assert pool, (
        f"committed frame {frame_dir!r} has no {brief.mode} subject at intricacy "
        f"{brief.intricacy!r} ({len(by_mode)} exist at 'ordinary'): draw a lower rung "
        f"(ordinary < rich < tour_de_force), or re-sweep/re-promote a frame that reaches it."
    )
    # Consort admissibility (#0345, Tier-1 NECESSARY gate): when the brief binds a real
    # per-voice consort (a monophonic-instrument list -- a KEYBOARD consort leaves
    # `instrumentation` None, so this is a no-op and the draw stays byte-identical), skip
    # rows the consort physically cannot play (compass) BEFORE the seed index, so the
    # seed never lands on an unplayable subject. Developability still owns the rest (the solve).
    if brief.instrumentation is not None:
        playable: list[dict] = [
            row for row in pool
            if not consort_admits(row=row, instruments=brief.instrumentation, mode=brief.mode)
        ]
        assert playable, (
            f"committed frame {frame_dir!r}: no {brief.mode} subject at intricacy "
            f"{brief.intricacy!r} is playable by consort {list(brief.instrumentation)} "
            f"({len(pool)} exist ignoring the consort) -- re-sweep the frame within a "
            f"consort-playable compass, or bind a wider consort."
        )
        pool = playable
        # Register-arch admissibility (operator ruling 2026-08-31): the apex-seating weave
        # path (the N-voice imitative sinfonia) screeches a subject whose line perforates the
        # register arch in EVERY voice -- its head seats under the apex nowhere, so it sounds
        # above the register plan wherever the imitative scheme deploys it. Drop those rows
        # BEFORE the seed index so a blind seed never lands on one; a PINNED subject bypasses
        # (this filter narrows only the random draw). The 2-voice block path neither seats to
        # apex nor perforates, so it keeps the byte-identical draw.
        if brief.composition_model == "imitative" and brief.voice_count >= _WEAVE_VOICE_FLOOR:
            under_arch: list[dict] = [
                row for row in pool
                if not register_admits(
                    row=row, instrumentation=brief.instrumentation,
                    key=brief.home_key, metre=brief.metre)
            ]
            assert under_arch, (
                f"committed frame {frame_dir!r}: no {brief.mode} subject at intricacy "
                f"{brief.intricacy!r} seats under the register arch of consort "
                f"{list(brief.instrumentation)} ({len(pool)} are consort-playable) -- re-sweep "
                f"the frame within the arch, or widen the consort's register."
            )
            pool = under_arch
    index: int = (brief.seed + brief.draw_offset) % len(pool)  # lawcheck: L028 deterministic pool index (frame/mode/intricacy/seed + substitute-on-refuse offset), not a musical quantity
    return pool[index]


class DcpSubjectSource:
    """The production `SubjectSource`: the committed DCP subject library. One
    pair per (frame, mode, seed) -- deterministic, no retry loop (a committed row
    is already certified), so `max_attempts` is inert."""

    def __init__(self, *, library_root: Path = LIBRARY_ROOT) -> None:
        self._root: Path = library_root

    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None,
    ) -> GeneratedSubjectPair:
        frame_dir: str = frame_dirname(
            metre=tuple(brief.metre), bars=brief.subject_length_bars,
            harmonic_rhythm=brief.harmonic_rhythm, voice_count=brief.voice_count,
        )
        manifest_path: Path = self._root / frame_dir / PRIZES_MANIFEST
        assert manifest_path.is_file(), (
            f"no committed DCP subjects for frame {frame_dir!r} (brief "
            f"metre={brief.metre} bars={brief.subject_length_bars} "
            f"harmonic_rhythm={brief.harmonic_rhythm}): expected {manifest_path}. "
            f"Sweep the frame (tools/dcp_subject_search.py) then promote it "
            f"(tools/dcp_promote_subjects.py) -- DCP is the sole subject source."
        )
        manifest: dict = yaml.load(
            manifest_path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        row: dict = _select_row(
            manifest=manifest, brief=brief, frame_dir=frame_dir,
            manifest_path=manifest_path,
        )
        from subject_generator.subject_dcp_render import pair_from_survivor
        pair, _ = pair_from_survivor(row, manifest["frame"])
        assert tuple(pair.metre) == tuple(brief.metre), (
            f"library row metre {pair.metre} != brief metre {brief.metre} "
            f"for frame {frame_dir!r}"
        )
        return dataclasses.replace(pair, home_key=brief.home_key)
