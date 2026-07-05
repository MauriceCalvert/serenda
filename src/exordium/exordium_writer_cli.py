"""CLI orchestration for the exordium writer: generate one subject pair, write the
per-genre exordium demos, the cell parade, and the subject YAML. Split out of
``exordium_writer`` (M008 size); the facade's ``main`` parses argv and calls
``run_exordium`` here. Kept off the facade module-load path (the facade lazy-imports
this inside ``main``) so the CP-SAT engine and the brief resolver -- which would form
an import cycle through the composition-model registry -- stay off the library path."""
import logging
from fractions import Fraction
from pathlib import Path

from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.note_event import NoteEvent as _Event
from theory.subject_yaml import save_subject_yaml
from subject_generator.subject_writer import GENRES_DIR, AFFECTS_DIR
from exordium.exordium_events import _make_pair_for_genre, _build_exordium_events
from exordium.exordium_cell_parade import _build_cell_parade_events
from exordium.exordium_buildmid import _write_mid, _write_note

logger: logging.Logger = logging.getLogger(__name__)

_SHARED_OVERRIDES: dict = {
    "affect": "Freude",
    "subject_length_bars": 2,
    "scope": "medium",
    "stretto": "expected",
    "harmonic_rhythm": "bar",
    "codetta": "optional",
    "opening_degree": 1,
    "opening_octave": 4,
    "exordium": "standard_exposition",
}


def _generate_fugue_pair(seed: int, key: str) -> tuple[GeneratedSubjectPair, ResolvedBrief]:
    """Generate once with fugue_2 (stricter: stretto=required, answer_interval=5),
    producing the fifth answer and a CS validated against a fifth-answer stretto
    check. Returns the generated pair and its resolved brief."""
    from brief.brief_resolver import resolve
    fugue_brief_dict: dict = {
        "genre": "fugue_2",
        "seed": seed,
        "home_key": key,
        **_SHARED_OVERRIDES,
    }
    fugue_brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=fugue_brief_dict,
    )
    # Lazy import (main() is a CLI/demo entry only): keep the CP-SAT subject
    # engine off the output-writers module-load path, so importing the .note/.mid
    # writers does not drag in subject_generator. Mirrors main()'s existing lazy
    # `from brief.brief_resolver import resolve`.
    from subject_generator.generate import generate
    pair: GeneratedSubjectPair = generate(brief=fugue_brief)
    return pair, fugue_brief


def _write_genre_demos(
    genre_pairs: list[tuple[str, GeneratedSubjectPair, ResolvedBrief]],
    out: Path,
    key: str,
    seed: int,
    tempo: int,
) -> None:
    """Write the `.mid` + `.note` exordium demo for each (genre, pair, brief)."""
    for genre, gpair, gbrief in genre_pairs:
        logger.info("=== Genre: %s ===", genre)
        events: list[_Event] = _build_exordium_events(
            pair=gpair,
            brief=gbrief,
        )
        stem: str = f"{genre}_{key}_{seed}"
        mid_path: Path = out / f"{stem}.mid"
        note_path: Path = out / f"{stem}.note"
        _write_mid(
            events=events,
            metre=gpair.metre,
            home_key=gpair.home_key,
            path=mid_path,
            tempo_bpm=tempo,
        )
        _write_note(
            events=events,
            metre=gpair.metre,
            path=note_path,
        )
        logger.info(
            "Written: %s, %s (subject=%s, answer=%s, answer_type=%s)",
            mid_path.name,
            note_path.name,
            gpair.subject_degrees,
            gpair.answer_degrees,
            gpair.answer_type,
        )


def _write_cell_parade(
    pair: GeneratedSubjectPair,
    fugue_brief: ResolvedBrief,
    out: Path,
    key: str,
    seed: int,
    tempo: int,
) -> None:
    """Write the cell pair parade `.mid` + `.note`, or log why it was skipped."""
    if pair.cell_tables is None:
        logger.warning("No cell tables on pair, skipping cell parade")
        return
    cell_events: list[_Event] = _build_cell_parade_events(
        pair=pair,
        brief=fugue_brief,
    )
    if not cell_events:
        logger.warning("No cell pairs to render")
        return
    cell_stem: str = f"{key}_{seed}.cells"
    _write_mid(
        events=cell_events,
        metre=pair.metre,
        home_key=pair.home_key,
        path=out / f"{cell_stem}.mid",
        tempo_bpm=tempo,
    )
    _write_note(
        events=cell_events,
        metre=pair.metre,
        path=out / f"{cell_stem}.note",
    )
    logger.info("Written cell parade: %s.mid/.note", cell_stem)


def run_exordium(out: Path, key: str, seed: int, tempo: int) -> None:
    """Generate once, write exordium demos for both genres, cell parade, and subject YAML."""
    out.mkdir(parents=True, exist_ok=True)
    pair, fugue_brief = _generate_fugue_pair(seed=seed, key=key)
    # The pair now has a fifth answer. Stash it.
    fifth_answer_degrees: list[int] = list(pair.answer_degrees)
    fifth_answer_durations: list[Fraction] = list(pair.answer_durations)
    fifth_answer_type: str = pair.answer_type
    # Derive octave answer (trivial: same degrees, same durations).
    octave_pair: GeneratedSubjectPair = _make_pair_for_genre(
        base_pair=pair,
        answer_degrees=list(pair.subject_degrees),
        answer_durations=list(pair.subject_durations),
        answer_type="octave",
    )
    yaml_path: Path = out / f"{key}_{seed}.subject.yaml"
    save_subject_yaml(
        pair=pair,
        fifth_answer_degrees=fifth_answer_degrees,
        fifth_answer_durations=fifth_answer_durations,
        fifth_answer_type=fifth_answer_type,
        seed=seed,
        affect=fugue_brief.affect,
        archetype=fugue_brief.archetype,
        inversion_distances=fugue_brief.inversion_distances,
        path=yaml_path,
    )
    genre_pairs: list[tuple[str, GeneratedSubjectPair, ResolvedBrief]] = []
    inv_brief: ResolvedBrief = _resolve_invention_brief(seed=seed, key=key)
    genre_pairs.append(("invention", octave_pair, inv_brief))
    # Fugue: fifth answer (pair as generated)
    genre_pairs.append(("fugue_2", pair, fugue_brief))
    _write_genre_demos(
        genre_pairs=genre_pairs, out=out, key=key, seed=seed, tempo=tempo)
    _write_cell_parade(
        pair=pair, fugue_brief=fugue_brief, out=out, key=key, seed=seed, tempo=tempo)
    logger.info("Done. Files in %s", out)


def _resolve_invention_brief(seed: int, key: str) -> ResolvedBrief:
    """Resolve the invention brief (octave answer) sharing the fugue overrides."""
    from brief.brief_resolver import resolve
    inv_brief_dict: dict = {
        "genre": "invention",
        "seed": seed,
        "home_key": key,
        **_SHARED_OVERRIDES,
    }
    return resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=inv_brief_dict,
    )
