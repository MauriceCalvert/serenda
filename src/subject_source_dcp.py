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
(`register_admits` -- no line perforates the arch in every voice) and, where the exposition
sounds the countersubject against the answer, to ANSWER-CLEAN rows; picks one by seed (or
exactly the row a `brief.subject_stem` pins, which bypasses the pool filters but is still
refused when that exposition needs an answer-clean pair and the row is not one), and
realises it to the brief's key, answering at the brief's `answer_interval` (`subject_source_answer`: the
octave answer is the subject itself, in the home key; ruling 2026-12-15), stamping the row's `stem` on the pair
(`source_stem`) so the piece can name the subject it played -- an unnamed row is refused.
A DCP subject carries a MODE, not a key -- the contour lives in the committed pitch
levels, keyless, so the row records `home_mode` (major/minor) and the draw matches it
to the brief's mode; "realise to key" then stamps the brief's key on the pair, nothing
transposed.

The SOLO rung (`intricacy: solo`, sg_engaging_subjects_solution.md 4.1) is the exception:
a bare product-A subject is COMPOSED ON DEMAND (`generate_subject`, gesture-first
construction), never read from a manifest -- there is no committed solo library (operator
ruling 2026-09-03). `generate` short-circuits a solo brief to `pair_from_subject`, so a
consumer that reads only the subject line (the canon family) gets a fresh subject per seed
with no sweep. A pinned `subject_stem` always names a committed row, so it bypasses the
solo route.

`pair_from_survivor` (the row->pair reconstruction) is lazy-imported inside
`subject_source_answer.played_pair`: it pulls the DCP bridge (and, until the severing phase, the old
generator), so a module-level edge would reintroduce the composition_model <->
subject_generator import cycle the subject-source seam exists to break. The
frame-directory naming is a LEAF import (no engine), safe at module scope.
"""
import dataclasses
import random
from pathlib import Path

import yaml

from common.yaml_cache import read_yaml

from common.constants import HEAD_RHYTHM_DISTINCTIVE, INTRICACY_SOLO, WEAVE_LINE_COUNT
from common.domain import GeneratedSubjectPair, ResolvedBrief, Subject
from subject_generator.subject_dcp_frame import (
    PRIZES_MANIFEST, frame_dirname, library_root)
from subject_generator.subject_dcp_flat_library import flat_subject
from subject_source_dcp_pinned import pinned_rows
from subject_source_dcp_prizes import prize_rows
from subject_source_answer import played_pair
from subject_source_dcp_select import _select_row

# On-demand SOLO (product-A) composition: one subject drawn per seed, no committed library
# (operator ruling 2026-09-03). The head class is the archetype's corpus-prior schedule
# (gesture_class.schedule) indexed at the seed; the composer is tried down the schedule until one
# comes out legal (compose_subject refuses an illegal draw). The slot count cycles each class
# several times so a seed reliably reaches a composable class; the seed mix decorrelates the
# per-attempt rng across the canon draw's seed stride.
_SOLO_CLASS_TRIES: int = 24
_SOLO_SEED_MIX: int = 997


def pair_from_subject(subject: Subject) -> GeneratedSubjectPair:
    """Wrap a product-A `Subject` as a subject-only `GeneratedSubjectPair` for the consumers that
    read ONLY the subject line (the canon family; sg_engaging_subjects_solution.md 4.5 -- they
    derive their follower and free bass themselves). The answer and CS fields carry the subject's
    own line as a legal placeholder, marked `cs1_transform='solo'`; no consumer of a solo pair
    reads them. Keeps the canon pipeline byte-identical (it still receives a pair)."""
    deg: list[int] = list(subject.degrees)
    dur = list(subject.durations)
    pl: list[int] = list(subject.pitch_levels)
    alt: list[int] | None = list(subject.alteration) if subject.alteration is not None else None
    snd: list | None = list(subject.sounding) if subject.sounding is not None else None
    return GeneratedSubjectPair(
        subject_degrees=deg, subject_durations=dur,
        answer_degrees=list(deg), answer_durations=list(dur), answer_type="octave",
        cs1_degrees=list(deg), cs1_durations=list(dur),
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=pl, cs1_pitch_levels=list(pl), cs2_pitch_levels=None,
        zones=subject.zones, home_key=subject.home_key, metre=subject.metre,
        cs1_transform="solo", gesture=subject.gesture,
        subject_alteration=alt, cs1_alteration=alt, subject_sounding=snd,
    )


def _flat_pair(flat: tuple[str, dict, dict], *, brief: ResolvedBrief,
               frame_dir: str) -> GeneratedSubjectPair:
    name, frame, row = flat
    assert name == frame_dir and row["home_mode"] == brief.mode, "The pinned subject needs its own frame and mode."
    selected = _select_row(manifest={"frame": frame, "subjects": [row]}, brief=brief, frame_dir=frame_dir,
                           manifest_path=library_root("committed").with_suffix(".yaml"), pinned=[])
    pair = played_pair(selected, frame, brief=brief)
    return dataclasses.replace(pair, home_key=brief.home_key, source_stem=row["stem"])


class DcpSubjectSource:
    """The production `SubjectSource`: the committed DCP subject library. One
    pair per (frame, mode, seed) -- deterministic, no retry loop (a committed row
    is already certified), so `max_attempts` is inert."""

    def __init__(self, *, library_root: Path | None = None) -> None:
        # None (production) = follow the brief's named library (`committed` by default); an
        # explicit root is the test seam and wins, as it always did.
        self._root: Path | None = library_root

    def generate_subject(self, *, brief: ResolvedBrief) -> Subject:
        """Compose ONE product-A subject on-demand (no committed library): a head class drawn from
        the archetype's corpus-prior schedule at the seed offset, developed by spin operators into
        a broadened close and CHECKED legal (counterpoint.gesture_compose, the CANONS' composer --
        construct, do not solve; sg_engaging_subjects_solution.md 4.2; the library sweep composes with
        counterpoint.subject_library_compose). Deterministic in brief.seed; loops down the
        schedule until one comes out legal (compose_subject refuses an illegal draw, D008/L021),
        asserting loudly if none does. The canon family calls this via the `solo` route below."""
        from counterpoint.gesture_class import schedule
        from counterpoint.gesture_close import TONIC_ARRIVAL
        from counterpoint.gesture_compose import compose_subject
        from counterpoint.gesture_rhythm import RhythmSource
        # WHICH mined rhythm table the composer draws its window, breath and close from -- a genre
        # key (canon_breathing_solution.md Stage A1). The canon genres declare `canon`, so a canon
        # subject can hold a minim and breathe where Bach's canonic voices do; every other genre
        # keeps `inventions`, whose draw is the composer's own former constants.
        rhythm = RhythmSource(name=brief.subject_rhythm_source, metre=tuple(brief.metre))
        order: list[str] = schedule(_SOLO_CLASS_TRIES, brief.archetype)
        for j in range(len(order)):
            cls: str = order[(brief.seed + j) % len(order)]  # lawcheck: L028 deterministic class index (seed + walk offset) into the corpus-prior schedule, not a musical quantity
            subject: Subject | None = compose_subject(
                cls=cls, metre=tuple(brief.metre), n_bars=brief.subject_length_bars,
                home_key=brief.home_key, opening_degree=brief.opening_degree,
                rng=random.Random(brief.seed * _SOLO_SEED_MIX + j), rhythm=rhythm,
                # The canon family appends its coda after the subject, so the subject arrives on
                # the tonic alone -- no arrival draw, the close it always composed -- and keeps the
                # distinctive head rhythm: canons are closed, so their subjects must not change.
                # A canon imitates its subject WHOLE and spins no zone, so the canons' composer
                # carries no #0496 zone refusal (it left with the library composer,
                # counterpoint.subject_library_compose), and this draw stays byte-identical.
                arrival_degrees=TONIC_ARRIVAL, head_rhythm_policy=HEAD_RHYTHM_DISTINCTIVE)
            if subject is not None:
                return subject
        assert False, (
            f"no legal product-A subject composed for archetype {brief.archetype!r} in "
            f"{brief.home_key} at {brief.subject_length_bars}-bar/{tuple(brief.metre)} "
            f"(seed {brief.seed}) after {len(order)} class draws; widen the class schedule, "
            f"the frame, or the composer's legality window -- do not relax the check"
        )

    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None,
    ) -> GeneratedSubjectPair:
        # SOLO (product A): compose the subject on demand and wrap it as a subject-only pair --
        # no committed library, no manifest (operator ruling 2026-09-03). A pinned subject_stem
        # still names a committed row, so it bypasses the solo route and reads the manifest below.
        if brief.intricacy == INTRICACY_SOLO and brief.subject_stem is None:
            return pair_from_subject(self.generate_subject(brief=brief))
        # The brief's `invertible` flag picks the invertible frame or its LINE frame, whose
        # countersubjects were chosen for their line (sg_engaging_subjects_solution.md 4.6).
        frame_dir: str = frame_dirname(
            metre=tuple(brief.metre), bars=brief.subject_length_bars,
            harmonic_rhythm=brief.harmonic_rhythm, voice_count=min(brief.thematic_voices, WEAVE_LINE_COUNT),
            invertible=brief.invertible,
        )
        if self._root is None and brief.subject_library == "committed":
            if (flat := flat_subject(brief.subject_stem, frame_dir)) is not None:
                return _flat_pair(flat, brief=brief, frame_dir=frame_dir)
        # WHICH library the pin reads (operator ruling 2026-09-19): the swept `committed` tree by
        # default, or the pin-only `imported` tree of subjects read from the operator's own `.mid`
        # (tools/dcp/dcp_subject_import.py). A NAME is resolved to a root, never joined as a path.
        root: Path = self._root or library_root(brief.subject_library)
        manifest_path: Path = root / frame_dir / PRIZES_MANIFEST
        assert manifest_path.is_file(), (
            f"no committed DCP subjects for frame {frame_dir!r} (brief "
            f"metre={brief.metre} bars={brief.subject_length_bars} "
            f"harmonic_rhythm={brief.harmonic_rhythm} invertible={brief.invertible}): expected "
            f"{manifest_path}. Sweep the frame (tools/dcp/dcp_subject_search.py; a line frame with "
            f"--invertible false) then promote it "
            f"(tools/dcp/dcp_promote_subjects.py) -- DCP is the sole subject source."
        )
        manifest: dict = read_yaml(manifest_path, yaml.CSafeLoader, copy_result=False)
        if brief.subject_prizes_only:
            prizes: list[dict] = prize_rows(manifest=manifest, manifest_path=manifest_path)
            assert any(row.get("home_mode") == brief.mode for row in prizes), (
                f"No committed {brief.mode} prize for subject frame {frame_dir!r}. "
                "Choose Custom to import a subject for this frame, or change the brief "
                "to use a frame with eligible prizes.")
            manifest = {**manifest, "subjects": [], "prizes": prizes}
        # The frame's pin-only store (subject_source_dcp_pinned): rows a re-sweep dropped that a published
        # or approved piece still pins. Only a pin reads it; the seed draw is the manifest's alone.
        row: dict = _select_row(
            manifest=manifest, brief=brief, frame_dir=frame_dir,
            manifest_path=manifest_path,
            pinned=pinned_rows(frame_dir=root / frame_dir, frame=manifest["frame"]),
        )
        # Every committed row is NAMED (operator ruling 2026-09-15): the stem travels on the pair so
        # the .trace and the .brief can say which subject the piece played. An unnamed row is a
        # library that predates the ruling -- refused, never drawn anonymously.
        stem: object = row.get("stem")
        assert isinstance(stem, str) and stem, (
            f"row (seed {row.get('seed')}, {row.get('home_mode')}) in {manifest_path} "
            f"carries no stem ({stem!r}): every library row must be named so a piece can say "
            f"which subject it played. Name the frame's rows with "
            f"tools/dcp/dcp_finalize_manifest.py {root / frame_dir}, then compose again."
        )
        pair = played_pair(row, manifest["frame"], brief=brief)
        assert tuple(pair.metre) == tuple(brief.metre), (
            f"library row metre {pair.metre} != brief metre {brief.metre} "
            f"for frame {frame_dir!r}"
        )
        return dataclasses.replace(pair, home_key=brief.home_key, source_stem=stem)
