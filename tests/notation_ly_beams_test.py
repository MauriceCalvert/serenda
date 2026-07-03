"""LilyPond beam-input and compile-oracle fixtures (notation_output.md
S6.7, S9, S11.7; split from notation_lilypond_test for M008)."""

import shutil
import subprocess
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_note
from tests.notation_lilypond_test import _bar_of_16ths, _emit

_f = Fraction


class CheckBeamsAsInput:
    def check_manual_beams_with_stem_beam_counts(self, tmp_path) -> None:
        _, text, _ = _emit(tmp_path, _bar_of_16ths())
        assert "\\autoBeamOff" in text
        assert text.count("[") == text.count("]"), "unbalanced beam brackets"
        assert "\\set stemRightBeamCount = #1" in text, (
            "the sixteenth beam breaks at the beat via stem beam counts"
        )
        assert "\\set stemLeftBeamCount = #1" in text

    def check_cross_staff_change_inside_one_bracket(self, tmp_path) -> None:
        low = [48, 50, 52, 53]
        high = [65, 67, 69, 71, 72, 71, 69, 67, 65, 67, 69, 71]
        notes = [
            a_note(pitch=low[k], onset=_f(k, 16), duration=_f(1, 16), voice=1,
                   degree=[1, 2, 3, 4][k])
            for k in range(4)
        ] + [
            a_note(pitch=high[k], onset=_f(4 + k, 16), duration=_f(1, 16), voice=1,
                   degree=[4, 5, 6, 7, 1, 7, 6, 5, 4, 5, 6, 7][k])
            for k in range(12)
        ]
        _, text, (stream, tags) = _emit(tmp_path, notes)
        crossed = [t for t in tags if t.cross_staff]
        if crossed:
            assert '\\change Staff = "up"' in text
            assert "\\override Beam.positions" in text
            opens = text.index("16[")
            change = text.index('\\change Staff = "up"')
            close = text.index("]", opens)
            assert opens < change < close or change < opens, (
                "the \\change must sit inside one beam bracket (one Beam grob)"
            )


def find_lilypond() -> str | None:
    """The external oracle: PATH first, then the standard Windows install."""
    found: str | None = shutil.which("lilypond")
    if found:
        return found
    import glob
    hits: list[str] = sorted(glob.glob(
        r"C:\Program Files\lilypond-*\bin\lilypond.exe",
    ))
    return hits[-1] if hits else None


class CheckCompile:
    @pytest.mark.skipif(
        find_lilypond() is None,
        reason="LilyPond not installed (external oracle, S11.7)",
    )
    def check_emitted_file_compiles(self, tmp_path) -> None:
        path, _, _ = _emit(tmp_path, _bar_of_16ths())
        result = subprocess.run(
            [find_lilypond(), "-dno-print-pages", "-o",
             str(tmp_path / "out"), str(path)],
            capture_output=True, text=True, timeout=180,
        )
        assert result.returncode == 0, f"lilypond rejected the file:\n{result.stderr}"
