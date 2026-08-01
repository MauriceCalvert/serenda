"""The round-trip acceptance gate (operator 2026-07-14).

executor -> notes -> RECOVER the device chain -> it must equal the planned chain. This is the
objective test the whole device-schedule design rests on, and the answer to the "only 2 devices
in the .note" defect: each device must leave a signature recoverable from the notes alone. The
three seeds together exercise all six devices (sequence.down, trade, pedal, solo, modulate,
close).
"""
from analysis.device.device_recover import matches, read_note, recover
from composition_model.device_schedule_geometry import tiled_blocks
from driver import compose


def _roundtrip(genre: str, seed: int, out_dir):
    result = compose(
        brief_dict={"genre": genre, "seed": seed, "home_key": "C"},
        output_dir=out_dir, trace=False, humanise_profile=None,
    )
    cadences = result.plan.cadences
    cadence_bars = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    total_bars = max([f.start_bar + f.bars - 1 for f in result.plan.figurations] + sorted(cadence_bars))
    blocks = tiled_blocks(
        brief=result.brief, total_bars=total_bars, cadence_bars=cadence_bars)
    planned = [dev for (_s, _b, dev) in blocks] + ["D.close"]
    cad_start = min(c.bar - c.bars + 1 for c in cadences)
    cad_end = max(c.bar for c in cadences)
    spans = [(s, s + b - 1) for (s, b, _d) in blocks] + [(cad_start, cad_end)]
    recovered = recover(read_note(str(result.note_path)), spans)
    return planned, recovered


def check_roundtrip_recovers_what_was_planned(tmp_path):
    """The roundtrip recovers the PLANNED chain from the emitted notes -- every planned device,
    in order.

    It used to name seed 1000's devices (`D.trade`, `D.pedal`, two `D.sequence.down`), which is
    what the grammar committed at the time made that seed walk. The grammar is a MINED artefact
    and a regeneration is free to move the chain -- #0204's dropped `D.pedal` and gained
    `D.modulate` -- so those names tested the artefact rather than the recovery.

    `matches(planned, recovered)` is the actual contract and was already here. What the named
    devices added was a guard against a TRIVIAL fixture -- a chain of nothing but `D.close`
    would match vacuously -- and that is kept in the form that survives a regeneration.
    """
    planned, recovered = _roundtrip("prelude_fortspinnung", 1000, tmp_path)
    assert matches(planned, recovered), f"planned {planned}\nrecovered {recovered}"
    body = [d for d in recovered if d != "D.close"]
    assert len(body) >= 2, (
        f"the recovered chain is only {recovered}, so `matches` above proves almost nothing -- "
        f"this fixture needs a seed whose walk carries real devices")


def check_roundtrip_recovers_modulate(tmp_path):
    # seed 1001 contains a D.modulate -> a real key change must be recovered
    planned, recovered = _roundtrip("prelude_fortspinnung", 1001, tmp_path)
    assert matches(planned, recovered), f"planned {planned}\nrecovered {recovered}"
    assert "D.modulate" in recovered


def check_roundtrip_recovers_solo(tmp_path):
    # solo_moto seed 1000: pedal -> trade -> solo -> pedal -> close
    planned, recovered = _roundtrip("prelude_solo", 1000, tmp_path)
    assert matches(planned, recovered), f"planned {planned}\nrecovered {recovered}"
    assert "D.solo" in recovered


def check_recover_reads_note_columns_by_name():
    # the reader must resolve columns by NAME (executor bar=col4 vs corpus bar=col5)
    import io
    text = "offset,midi,duration,track,bar,beat,pitch\n0.0,60,0.25,0,1,1.0,C4\n0.0,48,1.0,1,1,1.0,C3\n"
    path = "does_not_exist"
    # exercise via a temp file
    import tempfile, os
    fd, path = tempfile.mkstemp(suffix=".note")
    os.write(fd, text.encode()); os.close(fd)
    notes = read_note(path)
    os.unlink(path)
    assert notes == [(0.0, 60, 0, 1), (0.0, 48, 1, 1)]
