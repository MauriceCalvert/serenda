# lawcheck: M008 analysis tool
"""probe_retrieved_chromatic -- does the checker's chromatic warrant refuse BACH'S OWN retrieved finals?

    .venv\\Scripts\\python.exe tools\\research\\probe_retrieved_chromatic.py

L010's retrieved-gesture clause (laws.md, 2026-09-29; cadence_redesign.md sec 11) rests on this
measurement. Every final any request can draw -- the two-voice landing frame and the three- and
four-voice actuator voices, over every metre in the vocabulary a piece can be composed in, the 8th/16th/32nd running surfaces,
the authentic-frame walk on and off -- is stamped in its OWN key over the grid a retrieved final
gets (the half-bar annotation, `harmonic_planner_cadence`) and put through the piece checker's
chromatic warrant, three ways:

  * **grid**   -- the grid and figural warrants alone (the checker before the clause);
  * **clause** -- the same, with the span owned by a retrieved final (the checker since);
  * **wrong**  -- with the clause, but stamped over the PARALLEL mode's grid at the same tonic: the
    falsification, i.e. what a mis-keyed transplant looks like to the gate.

A final counts once per distinct (source, mode, metre, lines). Only `unwarranted_chromatic` is read.
Reports only; writes no artefact. A005: deterministic. It reads the checked-in vocabulary
(`data/cadences/bach_finals.json`), never the corpus DB.
"""
from __future__ import annotations

from fractions import Fraction

from cadence.cadence_retrieval import _library, outer_frame_finals
from common.constants import CLOSE_ROW_ACTUATOR_VOICES
from cadence.cadence_retrieval_voices import voice_finals
from checker.pair_scope import PAIR_DEFAULT
from driver_capability import default_voice_ranges
from checker.piece_checker import check_piece
from common.constants import KEY_PC, PIECE_VALID_METRE_DENOMINATORS
from common.domain import CadenceSpec, HarmonicGrid, Note, RetrievedFinal
from planner.harmonic_planner_cadence import _cadence_bar_protos
from planner.harmonic_planner_resolve import resolve_protos
from theory.metre import bar_length

_SURFACES: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 16), Fraction(1, 32))
_OTHER_MODE: dict[str, str] = {"major": "minor", "minor": "major"}
_KIND: str = "unwarranted_chromatic"


def _key(tonic_pc: int, mode: str) -> str:
    """The serenda key string for a tonic pitch class and mode (the first spelling KEY_PC lists)."""
    root: str = next(name for name, pc in KEY_PC.items() if pc == tonic_pc)
    return root + ("m" if mode == "minor" else "")


def _pools() -> dict[int, dict[tuple, tuple[RetrievedFinal, str, tuple[int, int]]]]:
    """Every drawable final by voice count, keyed by its distinct content."""
    metres = sorted({tuple(e["metre"]) for e in _library()
                     if e["metre"][1] in PIECE_VALID_METRE_DENOMINATORS})  # the gate composes no other metre
    pools: dict[int, dict] = {2: {}, 3: {}, 4: {}}
    for mode in ("minor", "major"):
        for metre in metres:
            for sub in _SURFACES:
                for auth in (False, True):
                    for f in outer_frame_finals(mode=mode, metre=metre, subdivision=sub, variant=0,
                                                authentic_frame=auth, widened=True):
                        pools[2].setdefault((f.bwv, f.source_tonic_pc, mode, metre, f.lines), (f, mode, metre))
                for count in (3, 4):
                    for third in (True, False):
                        for f in voice_finals(mode=mode, metre=metre, subdivision=sub, variant=0,
                                              voice_count=count, require_third=third, widened=True,
                                              row=CLOSE_ROW_ACTUATOR_VOICES):
                            pools[count].setdefault((f.bwv, f.source_tonic_pc, mode, metre, f.lines),
                                                    (f, mode, metre))
    return pools


def _refused(final: RetrievedFinal, *, key_mode: str, metre: tuple[int, int], clause: bool) -> int:
    """How many `unwarranted_chromatic` faults the gate reports on *final* stamped in its own tonic."""
    spec = CadenceSpec(bar=final.bars, cadence_type="PAC", local_key=_key(final.source_tonic_pc, key_mode),
                       suspension=None, bars=final.bars, octaves={}, retrieved=final)
    protos = [p for bar in range(1, final.bars + 1) for p in _cadence_bar_protos(bar=bar, cadence=spec, metre=metre)]
    grid = HarmonicGrid(slots=tuple(resolve_protos(protos=protos)))
    notes = [Note(pitch=m, onset=o, duration=d, voice=v, degree=1)
             for v, line in enumerate(final.lines) for o, d, m in line]
    span = ((Fraction(0), final.bars * bar_length(metre=metre)),) if clause else ()
    faults = check_piece(notes=notes, metre=metre, harmonic_grid=grid, retrieved_spans=span,
                         voice_ranges=default_voice_ranges(notes), pairs=PAIR_DEFAULT)
    return sum(1 for f in faults if f.kind == _KIND)


def main() -> None:
    for count, pool in _pools().items():
        grid = clause = wrong = 0
        for (bwv, _tonic, mode, metre, _lines), (final, _m, _mt) in sorted(
                pool.items(), key=lambda kv: (kv[0][2], kv[0][3], kv[0][0])):
            before = _refused(final, key_mode=mode, metre=metre, clause=False)
            after = _refused(final, key_mode=mode, metre=metre, clause=True)
            grid += before > 0
            clause += after > 0
            wrong += _refused(final, key_mode=_OTHER_MODE[mode], metre=metre, clause=True) > 0
            if before:
                print(f"  {count}v {mode} {metre[0]}/{metre[1]} BWV {bwv}: grid {before}, clause {after}")
        print(f"{count}-voice: {len(pool)} drawable finals refused -- grid {grid}, clause {clause}, "
              f"wrong mode (clause) {wrong}")


if __name__ == "__main__":
    main()
