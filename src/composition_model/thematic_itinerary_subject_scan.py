"""Rank complete reference complexes by the devices their sounding material supports."""
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import lru_cache

from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.note_event import NoteEvent
from common.yaml_cache import read_yaml
from subject_generator.subject_dcp_frame import LIBRARY_ROOT, PRIZES_MANIFEST, frame_dirname
from theory.metre import bar_length


@dataclass(frozen=True)
class Device:
    name: str
    lines: tuple[tuple[NoteEvent, ...], ...]


@dataclass(frozen=True)
class Complex:
    pair: GeneratedSubjectPair
    devices: tuple[Device, ...]
    score: tuple[int, int, int, int]


def _devices(pair: GeneratedSubjectPair, reference: ResolvedBrief) -> tuple[tuple[Device, ...], int]:
    from midi.subject_demo import build_demo
    from output.subject_demo_mx_layout import place_sections
    from subject_generator.subject_dcp_clean_audition import is_diatonic, prepare_clean_pair

    audition = prepare_clean_pair(pair=pair, brief=reference, device=None)
    timeline = audition.timeline if audition else build_demo(pair, reference)
    bar = bar_length(timeline.metre)
    sections = place_sections(timeline)
    result: list[Device] = []
    for index, section in enumerate(sections):
        start = (section.first_bar - 1) * bar
        name = timeline.markers[index][1].partition(". ")[2]
        parts = sorted(section.lines.values(), key=lambda line: -sum(e.pitch for e in line) / len(line))
        lines = tuple(tuple(e._replace(onset=e.onset - start) for e in line) for line in parts)
        if not is_diatonic([e for line in lines for e in line], key=timeline.home_key):
            continue
        result.append(Device(name, lines))
    return tuple(result), len(audition.devices) if audition else 0


@lru_cache(maxsize=4)
def scan(metre: tuple[int, int], distances: tuple[int, ...]) -> tuple[Complex, ...]:
    from subject_generator.subject_dcp_render import pair_from_survivor
    from subject_source_dcp_select import _library_rows

    frame = frame_dirname(metre=metre, bars=1, harmonic_rhythm="bar", voice_count=3)
    path = LIBRARY_ROOT / frame / PRIZES_MANIFEST
    manifest = read_yaml(path)
    candidates: list[Complex] = []
    for row in _library_rows(manifest=manifest, manifest_path=path):
        if (row["home_mode"] != "major" or not set(distances) <= set(row["invertible_at"])
                or not row.get("cs2_degrees") or not row.get("stretto_offsets") or not row.get("inversion_stretto_offsets")):
            continue
        pair, reference = pair_from_survivor(row, manifest["frame"])
        pair = replace(pair, source_stem=row["stem"])
        devices, families = _devices(pair, reference)
        if devices:
            coverage = sum(any(_prefix(d.name, interval) for d in devices) for interval in distances)
            coverage += sum(any(d.name.startswith(kind) for d in devices)
                            for kind in ("Direct stretto @ ", "Mirror stretto @ "))
            triples = sum(len(d.lines) == 3 for d in devices)
            score = (coverage, families, triples, pair.zones.kopfmotiv_end)
            candidates.append(Complex(pair, devices, score))
    return tuple(sorted(candidates, key=lambda c: c.score, reverse=True))


def _prefix(name: str, interval: int) -> bool:
    return name.startswith(f"Invertible @ {interval} ") or (
        name.startswith("Duet: ") and f" @ {interval} " in name)
