import math

def bar_beat_from_offset(num: int, den: int, offset: float) -> tuple[int, float]:
    assert num > 0 and den > 0, "Time signature must be positive"
    assert offset >= 0, "Offset cannot be negative"
    beats_per_whole_note = den  # Denominator = note value that gets the beat
    whole_notes_per_bar = num / beats_per_whole_note
    total_bars = offset / whole_notes_per_bar
    bar = math.floor(total_bars) + 1
    position_within_bar_whole_notes = offset % whole_notes_per_bar
    position_within_bar_beats = position_within_bar_whole_notes * beats_per_whole_note
    beat = position_within_bar_beats + 1
    return bar, beat
# def bar_beat_from_offset(num: int, den: int, offset: float) -> tuple[int, float]:
#     """
#     Convert musical offset (in whole notes) to bar and beat position.
#
#     Args:
#         num: Time signature numerator
#         den: Time signature denominator
#         offset: Position in whole notes from start
#
#     Returns:
#         tuple[int, float]: (bar_number, beat_position)
#         Bar numbers start from 1, beat positions start from 0
#     """
#     assert num > 0 and den > 0, "Time signature must be positive"
#     assert offset >= 0, "Offset cannot be negative"
#     # Don't laugh, getting this right for strange time signatures like 12:8 was a PITA
#     beats_per_whole_note = 4 * (den / 4)  # Correct beats per whole note
#     whole_notes_per_bar = num / beats_per_whole_note  # Whole notes per bar
#     total_bars = offset / whole_notes_per_bar  # Total bars as a floating-point number
#     bar = math.floor(total_bars) + 1  # Integer part determines the bar number
#     position_within_bar_whole_notes = offset % whole_notes_per_bar
#     position_within_bar_beats = position_within_bar_whole_notes * beats_per_whole_note  # Convert whole notes to beats
#     beat = position_within_bar_beats  # Beat within the bar
#     return bar, beat

def offset_from_bar_beat(
    num: int,
    den: int,
    bar: int,
    beat: float
) -> float:
    beats_per_whole_note: float = 4 * (den / 4)
    whole_notes_per_bar: float = num / beats_per_whole_note
    offset: float = (bar - 1) * whole_notes_per_bar + (beat / beats_per_whole_note)
    return offset

def main() -> None:
    time_signatures: list[tuple[int, int]] = [
        (2, 2), (3, 2), (4, 2),  # Cut time
        (2, 4), (3, 4), (4, 4),  # Simple time
        (3, 8), (6, 8), (9, 8), (12, 8),  # Compound time
        (5, 4), (7, 8)  # Irregular time
    ]
    test_cases: list[float] = [0.0, 0.5, 1.25, 2.75, 4.0, 6.5]
    for num, den in time_signatures:
        for offset in test_cases:
            bar, beat = bar_beat_from_offset(num, den, offset)
            computed_offset = offset_from_bar_beat(num, den, bar, beat)
            print(f"{num}:{den} {bar},{beat} = {offset}")
            assert math.isclose(offset, computed_offset, rel_tol=1e-6), (
                f"Failed for {num}/{den} at offset {offset}"
            )
    print("All validate passed for common time signatures.")

if __name__ == "__main__":
    main()
