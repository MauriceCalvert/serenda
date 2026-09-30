"""Checks for a bowed instrument's open strings (2026-09-29, docs/Tier5_Guides/bowed_string_dynamics.md
8.2): the `open_strings` block of an instrument mix (`mix.mix_open_strings`), the ring either way off a
string nothing damps (`mix.mix_string_ring`, `playability_string_geometry`), and the sympathetic
resonator bank the render writes into REAPER (`publisher.sympathetic_strings`).

Every loader invariant ships a fixture it must reject. The switch is explicit and, off, changes
nothing: an instrument whose block is switched off rings exactly as the upward-only rule says and
has no bank."""
import dataclasses
import hashlib
from fractions import Fraction
from pathlib import Path

import pytest

from mix.instrument_mix import build_instrument_mix, load_instrument_mix
from mix.mix_open_strings import OpenStrings, SympatheticResonance, build_open_strings
from mix.mix_string_ring import StringRing
from playability.playability_string_geometry import (
    StringGeometry, on_open_string, string_left_ringing_either_way)
from publisher.patch_intonation_reading import declared_hz
from publisher.sympathetic_strings import (
    JSFX_NAME, JSFX_SOURCE, install_jsfx, reaper_effects_dir, resonance_key, resonance_sliders,
    slider_line)
from publisher.temperament import load_temperament

_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"
_RESONANCE: dict = {"decay_s": 1.0, "decay_high_s": 0.25, "decay_high_hz": 2000, "level_db": -24}
_BLOCK: dict = {"enabled": True, "ring_either_way": "open_strings", "ring_either_way_fill": 1.25,
                "resonance": _RESONANCE}
_BASE: dict = {"target": "vcsl", "default_fill": 0.85, "string_ring": 1.5}
_LABEL: Fraction = Fraction(17, 20)


def _mix(block: dict | None, **extra: object):
    data: dict = {**_BASE, **extra}
    if block is not None:
        data["open_strings"] = block
    return build_instrument_mix(data=data, name="cello")


def _ring(block: dict) -> StringRing:
    ring = _mix(block).string_ring
    assert ring is not None
    return ring


# --- The loader: every invariant has a fixture it must reject ---------------------------------


def check_rejects_open_strings_with_no_string_ring() -> None:
    with pytest.raises(AssertionError, match="no string_ring"):
        build_instrument_mix(data={"target": "vcsl", "open_strings": _BLOCK}, name="cello")


def check_rejects_a_block_missing_or_adding_a_key() -> None:
    for bad in ({k: v for k, v in _BLOCK.items() if k != "enabled"}, {**_BLOCK, "extra": 1},
                {k: v for k, v in _BLOCK.items() if k != "ring_either_way_fill"}):
        with pytest.raises(AssertionError, match="must be a mapping of exactly"):
            _mix(bad)
    for bad_res in ({k: v for k, v in _RESONANCE.items() if k != "level_db"}, {**_RESONANCE, "q": 3}):
        with pytest.raises(AssertionError, match="resonance must be a mapping of exactly"):
            _mix({**_BLOCK, "resonance": bad_res})


def check_rejects_a_switch_that_is_not_a_bool() -> None:
    for bad in ("yes", 1, None):
        with pytest.raises(AssertionError, match="the per-instrument switch"):
            _mix({**_BLOCK, "enabled": bad})


def check_rejects_an_unknown_ring_either_way() -> None:
    for bad in ("stopped", ["open_strings"], None):
        with pytest.raises(AssertionError, match="ring_either_way"):
            _mix({**_BLOCK, "ring_either_way": bad})


def check_rejects_a_ring_either_way_fill_that_is_no_ring_or_outlasts_the_upward_ring() -> None:
    """MUST-REJECT (2026-09-30): the downward ring is a fill above 1, a number, within MAX_FILL, and
    never longer than the instrument's string_ring (1.5 here) -- it sounds over the line."""
    for bad in (True, None, [1.25]):
        with pytest.raises(AssertionError, match="must be a number"):
            _mix({**_BLOCK, "ring_either_way_fill": bad})
    for bad in (1, 0.95, "1/2"):
        with pytest.raises(AssertionError, match="must be a fill above 1"):
            _mix({**_BLOCK, "ring_either_way_fill": bad})
    for bad in (0, -1.25):
        with pytest.raises(AssertionError, match="must be > 0"):
            _mix({**_BLOCK, "ring_either_way_fill": bad})
    with pytest.raises(AssertionError, match="exceeds 2"):
        _mix({**_BLOCK, "ring_either_way_fill": 2.5})
    for bad in (1.75, "8/5"):
        with pytest.raises(AssertionError, match="exceeds string_ring 3/2"):
            _mix({**_BLOCK, "ring_either_way_fill": bad})
    assert _ring({**_BLOCK, "ring_either_way_fill": 1.5}).open_strings.ring_either_way_fill == Fraction(3, 2)
    assert _ring({**_BLOCK, "ring_either_way_fill": "5/4"}).open_strings.ring_either_way_fill == Fraction(5, 4)


def check_rejects_resonance_numbers_out_of_their_range() -> None:
    for key, bad in (("decay_s", "long"), ("level_db", True)):
        with pytest.raises(AssertionError, match="must be a number"):
            _mix({**_BLOCK, "resonance": {**_RESONANCE, key: bad}})
    for key, bad in (("decay_high_s", 1.5), ("decay_s", 11.0), ("decay_high_s", 0.001)):
        with pytest.raises(AssertionError, match="never outlast its fundamental"):
            _mix({**_BLOCK, "resonance": {**_RESONANCE, key: bad}})
    for bad in (10, 30000):
        with pytest.raises(AssertionError, match="decay_high_hz"):
            _mix({**_BLOCK, "resonance": {**_RESONANCE, "decay_high_hz": bad}})
    for bad in (0, 3, -130):
        with pytest.raises(AssertionError, match="level_db"):
            _mix({**_BLOCK, "resonance": {**_RESONANCE, "level_db": bad}})


def check_rejects_more_strings_than_the_bank_tunes() -> None:
    seven = StringGeometry(strings=tuple((f"s{i}", 30 + 5 * i) for i in range(7)), max_position=10,
                           finger_reach=(0, 1, 2, 3), combinable=(), max_gap=1)
    block = build_open_strings(_BLOCK, "probe")
    with pytest.raises(AssertionError, match="at most 6 strings"):
        StringRing(instrument="probe", fill=Fraction(3, 2), geometry=seven, open_strings=block)
    StringRing(instrument="probe", fill=Fraction(3, 2), geometry=seven, open_strings=None)


def check_the_shipped_cello_block_loads() -> None:
    """HOLD: the cello authors its block, and it has a bank exactly when its switch is on; its
    downward ring is a ring no longer than the upward one."""
    ring = load_instrument_mix("cello").string_ring
    assert ring is not None and isinstance(ring.open_strings, OpenStrings)
    assert (ring.resonance() is not None) is ring.open_strings.enabled
    assert 1 < ring.open_strings.ring_either_way_fill <= ring.fill


# --- The ring either way -------------------------------------------------------------------


def check_switched_off_an_open_string_keeps_the_upward_only_ring() -> None:
    """MUST-REJECT for the switch: off, A3 (open) -> F3 crosses down and rings nothing."""
    ring = _ring({**_BLOCK, "enabled": False})
    assert ring.fill_into(first=57, second=53, otherwise=_LABEL) == _LABEL
    assert ring.fill_into(first=53, second=60, otherwise=_LABEL) == Fraction(3, 2)
    assert ring.fill_into(first=50, second=60, otherwise=_LABEL) == Fraction(3, 2)


def check_an_open_string_rings_either_way_and_a_stopped_note_does_not() -> None:
    ring = _ring(_BLOCK)
    assert ring.fill_into(first=57, second=53, otherwise=_LABEL) == Fraction(5, 4)   # open A down
    assert ring.fill_into(first=50, second=45, otherwise=_LABEL) == Fraction(5, 4)   # open D down
    assert ring.fill_into(first=60, second=53, otherwise=_LABEL) == _LABEL           # stopped C4 down
    assert ring.fill_into(first=57, second=59, otherwise=_LABEL) == _LABEL           # along the A string
    assert ring.fill_into(first=53, second=60, otherwise=_LABEL) == Fraction(3, 2)   # upward, as before
    assert ring.fill_into(first=50, second=60, otherwise=_LABEL) == Fraction(3, 2)   # open D UP: 1.5
    assert ring.resonance() == SympatheticResonance(1.0, 0.25, 2000.0, -24.0)


def check_a_fretted_instrument_rings_every_note_either_way() -> None:
    ring = _ring({**_BLOCK, "ring_either_way": "every_note"})
    assert ring.fill_into(first=60, second=53, otherwise=_LABEL) == Fraction(5, 4)   # stopped, down
    assert ring.fill_into(first=53, second=60, otherwise=_LABEL) == Fraction(3, 2)   # up
    assert ring.fill_into(first=58, second=60, otherwise=_LABEL) == _LABEL           # one string


def check_the_open_string_predicates() -> None:
    geometry = load_instrument_mix("cello").string_ring.geometry
    assert [p for p in range(36, 75) if on_open_string(p, geometry)] == [36, 43, 50, 57]
    assert string_left_ringing_either_way(57, 53, geometry, every_note=False)
    assert not string_left_ringing_either_way(58, 53, geometry, every_note=False)
    assert not string_left_ringing_either_way(50, 52, geometry, every_note=True)


# --- The bank the render writes ------------------------------------------------------------


def check_the_bank_is_tuned_to_the_keys_as_the_render_plays_them() -> None:
    temperament = load_temperament(scale=_WERCK3, tonic="C")
    sliders = resonance_sliders(open_midis=[36, 43, 50, 57],
                                resonance=SympatheticResonance(1.0, 0.25, 2000.0, -24.0),
                                temperament=temperament, reference_hz=415.0)
    assert sliders[:4] == tuple(round(declared_hz(k, temperament, 415.0), 6) for k in (36, 43, 50, 57))
    assert [round(v, 3) for v in sliders[:4]] == [62.110, 92.849, 138.803, 207.5]
    assert sliders[4:] == (0.0, 0.0, 1.0, 0.25, 2000.0, -24.0)
    tokens = slider_line(sliders).split()
    assert len(tokens) == 64 and tokens[10:] == ["-"] * 54
    for bad in ([], [36, 43, 50, 57, 62, 67, 72]):
        with pytest.raises(AssertionError, match="tunes 1-6 strings"):
            resonance_sliders(open_midis=bad, resonance=SympatheticResonance(1.0, 0.25, 2000.0, -24.0),
                              temperament=temperament, reference_hz=415.0)
    key = resonance_key(sliders)
    assert key["jsfx"] == JSFX_NAME and key["sliders"] == list(sliders)
    lf: bytes = JSFX_SOURCE.read_bytes().replace(bytes([13, 10]), bytes([10]))
    assert key["jsfx_sha256"] == hashlib.sha256(lf).hexdigest()


def check_the_key_hashes_the_pinned_form_whatever_is_on_disk(tmp_path: Path, monkeypatch) -> None:
    """MUST-REJECT (the organ.rpp lesson, #0412): a copy of the effect rewritten with CRLF keys
    exactly as the LF form every checkout holds -- and a real edit does not."""
    import publisher.sympathetic_strings as bank
    lf: bytes = JSFX_SOURCE.read_bytes().replace(bytes([13, 10]), bytes([10]))
    crlf = tmp_path / "crlf.jsfx"
    crlf.write_bytes(lf.replace(bytes([10]), bytes([13, 10])))
    pinned = resonance_key((1.0,))
    monkeypatch.setattr(bank, "JSFX_SOURCE", crlf)
    assert resonance_key((1.0,)) == pinned
    crlf.write_bytes(lf + bytes([10]))
    assert resonance_key((1.0,)) != pinned


def check_reapers_effects_folder_follows_its_own_rule(tmp_path: Path) -> None:
    portable = tmp_path / "portable"
    (portable / "Effects").mkdir(parents=True)
    (portable / "reaper.ini").write_text("", encoding="utf-8")
    assert reaper_effects_dir(portable / "reaper.exe", None) == portable / "Effects"
    appdata = tmp_path / "appdata"
    (appdata / "REAPER" / "Effects").mkdir(parents=True)
    installed = tmp_path / "installed"
    installed.mkdir()
    assert reaper_effects_dir(installed / "reaper.exe", str(appdata)) == appdata / "REAPER" / "Effects"
    with pytest.raises(AssertionError, match="APPDATA is not set"):
        reaper_effects_dir(installed / "reaper.exe", None)
    with pytest.raises(AssertionError, match="run REAPER once"):
        reaper_effects_dir(installed / "reaper.exe", str(tmp_path / "nowhere"))


def check_the_bank_is_installed_as_committed(tmp_path: Path) -> None:
    """A missing copy is written, a hand-edited one rewritten: REAPER only ever loads the file the
    repo holds."""
    path = install_jsfx(tmp_path)
    assert path == tmp_path / JSFX_NAME and path.read_bytes() == JSFX_SOURCE.read_bytes()
    path.write_bytes(b"desc:edited\n")
    assert install_jsfx(tmp_path).read_bytes() == JSFX_SOURCE.read_bytes()


def check_the_bank_declares_the_sliders_the_render_writes() -> None:
    """The JSFX's own declarations: six string pitches, then the decay pair, the reference and
    the level -- the order `resonance_sliders` writes."""
    text = JSFX_SOURCE.read_text(encoding="utf-8")
    declared = [line.split(":", 1)[0] for line in text.splitlines() if line.startswith("slider")]
    assert declared == [f"slider{i}" for i in range(1, 11)]
    assert all(ord(c) < 128 for c in text)


def check_a_switched_on_block_is_the_same_mix_otherwise() -> None:
    """HOLD: the block changes the ring and the bank, nothing else the mix carries."""
    off, on = _mix({**_BLOCK, "enabled": False}), _mix(_BLOCK)
    assert dataclasses.replace(on, string_ring=off.string_ring) == off


def check_a_performed_line_rings_off_an_open_string_only_when_switched_on() -> None:
    """The played-length pass (render_mix.md 5.1) on a descending cello line: C4 -> F3 (stopped,
    down), F3 -> D3 (one string), D3 -> A2 (open, down), A2 -> G2 (one string), G2 -> E2 (open,
    down). Switched off nothing rings -- every crossing is downward; on, exactly the two notes
    leaving an open string do, each for the block's ring_either_way_fill of its gap (not the
    upward string_ring)."""
    from exordium.exordium_writer import _Event, _apply_played_length
    from humanisation.target import NoteArticulation, VoiceCurves
    from mix.consort import load_consort
    from mix.resolve import static_mix_plan
    _, consort = load_consort("cello_solo", voice_count=1)
    ring = consort.mixes[0].string_ring
    assert ring is not None and ring.open_strings is not None

    def switched(enabled: bool):
        return dataclasses.replace(consort, mixes=(dataclasses.replace(
            consort.mixes[0], string_ring=dataclasses.replace(
                ring, open_strings=dataclasses.replace(ring.open_strings, enabled=enabled))),))
    step = Fraction(1, 16)
    events = [_Event(onset=i * step, duration=step, pitch=p, channel=0, velocity=80)
              for i, p in enumerate([60, 53, 50, 45, 43, 40])]
    curves = VoiceCurves(articulation={
        int(e.onset * 1920): NoteArticulation(label="staccato", shaping=Fraction(1),
                                              rest_follows=e is events[-1]) for e in events})

    def rings(consort_mix) -> list[tuple[int, Fraction]]:
        played = sorted(_apply_played_length(
            events=events, curves={0: curves},
            mix=static_mix_plan(consort_mix, lead_voice=0, total=Fraction(4))), key=lambda e: e.onset)
        return [(a.pitch, a.duration / step) for a, b in zip(played, played[1:])
                if a.onset + a.duration > b.onset]
    assert rings(switched(False)) == []
    held = ring.open_strings.ring_either_way_fill
    assert held < ring.fill
    assert rings(switched(True)) == [(50, held), (43, held)]
