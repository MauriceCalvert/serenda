# lawcheck: M008 analysis tool -- a flat list of probe, render, read and report helpers building one measurement.
r"""Measure how evenly every key of a consort's instruments sounds, and report it.

    .venv\Scripts\python.exe tools\measure_key_evenness.py --consort organ
    .venv\Scripts\python.exe tools\measure_key_evenness.py --consort violin_cello --voices 2
    .venv\Scripts\python.exe tools\measure_key_evenness.py --consort organ --scale-mid scale.mid

Operator 2026-09-25: the organ's high notes sank under the bass drone. Measured key by key, its
samples spread 6.7 dB across the compass, and it was regulated (tools/regulate_sfz.py). Every
instrument here is a VCSL or VPO sample set recorded note by note, so any of them may carry the
same fault; this tool reads each the same way, and ``publisher.key_evenness`` separates a
neighbour JUMP (a recording artefact) from a register TREND (maybe the instrument's character).
The measurement is not the fix: the fix is the operator's ruling.

The probe: every key of each measured voice's sounding compass (the compass its temperament
certificate covers, ``publisher.certificate_key``) played ALONE, ``--passes`` times in a row, held
``_HOLD_S`` and one every ``--period`` seconds, at ONE fixed dynamic: the midpoint of the voice's
humanisation velocity window (``data/humanisation/instruments/``, the consort voice's profile) as
the note-on velocity, and -- for a patch that reads CC1, the VPO dynamic -- as a flat CC1 too, the
value the humaniser's curve gives a note of that velocity (``humanisation.curve``). A voice not
measured plays one note after the probe: a render sounds every consort voice.

It is rendered through the consort's own tracks, each voice's patch tuned and certified exactly
as a render is (tools/reaper_render.py), but CENTRED and at unity (pan 0, level 0 dB), dry and
unnormalised: a panned stereo sample set would weight each key's two channels by the seat's pan
law, which is the seat's colour, not the samples'. Each note is read as ITU-R BS.1770 loudness
(pyloudnorm, the render normaliser's meter) of the stereo render over a window after its onset:
0.2-0.95 s for a sustained instrument, its steady tone past the attack (the window the organ's
regulation was measured over); 0-0.5 s for a decaying one, because a plucked or struck string's
loudness IS its attack, and by a second it has died away. A key's loudness is the mean of its
passes (the VPO patches draw a fresh 0-1.5 dB ``amp_random`` per note). The 0.4 s before every
onset must read ``_RESIDUAL_DB`` under the note, or the previous note's tail is inside the
reading: the tool refuses, naming ``--period``.

Writes ``<out-dir>/<consort>.yaml`` (every key's loudness and pass range, and the reading) and
prints the report as Markdown. The probe render is deleted unless ``--keep-render``. With
``--scale-mid`` it only writes a slow chromatic scale of the measured voices at the probe's
dynamic, for the ear (render it with tools/reaper_render.py --allow-flat-dynamics: the scale is flat
and unarticulated on purpose, which the render gate refuses on a cc or keyswitch voice without that
flag; a velocity voice needs none). One REAPER at a time.
"""
import argparse
import dataclasses
import logging
import math
import re
from pathlib import Path

import mido
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
import yaml

import reaper_render as rr
from common.constants import SAMPLE_READ_DECAYING_S, SAMPLE_READ_SUSTAINED_S
from common.note_event import midi_name
from humanisation.profile import load_profile
from mix.consort import consort_voice_count, load_consort
from mix.reaper_host import load_reaper_host
from publisher.key_evenness import JUMP_DB, TREND_SPAN_DB, Evenness, key_evenness
from publisher.rpp_sforzando import repoint_file
from publisher.sfz_regions import sfz_key, sfz_regions
from publisher.temperament import Temperament

_ROOT: Path = Path(__file__).resolve().parent.parent
logger: logging.Logger = logging.getLogger("measure_key_evenness")

_PPQ: int = 480
_TEMPO_US: int = 500_000          # 120 bpm: a beat is half a second
_SECONDS_PER_BEAT: float = 0.5
_LEAD_IN_S: float = 1.0           # silence before the first note
_HOLD_S: float = 1.0              # every probe note is held this long
_PERIOD_S: float = 2.5            # one note every this many seconds: 1.5 s for the release to die
_PASSES: int = 8                  # notes per key: the mean of 8 holds a VPO key to ~0.15 dB
_SCALE_PERIOD_S: float = 0.6      # the audition scale: one note every this many seconds
_SCALE_HOLD_S: float = 0.5
_STYLE: str = "baroque"           # the humanisation style every profile is merged with
_OTHER_VELOCITY: int = 64         # the one note an unmeasured voice plays, after every reading
_DYNAMIC_CC: int = 1              # the CC a VPO patch reads its dynamic from
_READS_CC1: re.Pattern[str] = re.compile(r"cc1$")   # gain_cc1, delay_cc1, amp_oncc1, xfin_locc1
_RESIDUAL_WINDOW_S: float = 0.4   # one BS.1770 gating block before each onset
_RESIDUAL_DB: float = 20.0        # a tail this far under a note moves its reading < 0.05 dB
# Every fx_source mix, by how its note behaves: a string plucked or struck decays from its attack;
# everything blown, bowed or winded holds a steady tone while the key is down.
_DECAYING: frozenset[str] = frozenset({"harpsichord", "harpsichord_lute", "clavichord", "piano",
                                       "harp"})
_SUSTAINED: frozenset[str] = frozenset({
    "organ", "violin", "viola", "cello", "viol_treble", "viol_tenor", "viol_bass", "violone",
    "recorder_soprano", "recorder_alto", "recorder_tenor", "recorder_bass", "recorder_great_bass", "flute_concert",
    "oboe", "bassoon", "horn_natural", "trumpet_natural"})
_SILENT_TRIGGERS: frozenset[str] = frozenset({"release", "release_key", "legato"})
# A region's CC condition: its range (loccN / hiccN) or the crossfade point below or above which
# it is silent (xfin_loccN / xfout_hiccN).
_CC_CONDITION: re.Pattern[str] = re.compile(r"(locc|hicc|xfin_locc|xfout_hicc)(\d+)")


@dataclasses.dataclass(frozen=True)
class _Voice:
    """One measured consort voice: its index (= MIDI channel), mix, instrument, the library patch
    its fx_source loads, its sounding compass, the probe dynamic and the reading window."""
    index: int
    mix: str
    instrument: str
    patch: Path
    compass: tuple[int, int]
    velocity: int
    reads_cc1: bool
    window_s: tuple[float, float]


@dataclasses.dataclass(frozen=True)
class _Note:
    voice: int
    key: int
    onset_s: float


@dataclasses.dataclass(frozen=True)
class _Reading:
    """One note's stereo loudness (LUFS) and its left-minus-right balance (dB)."""
    level: float
    balance: float


@dataclasses.dataclass(frozen=True)
class _Keys:
    """A voice's per-key means over its passes: loudness, pass range and stereo balance."""
    levels: dict[int, float]
    ranges: dict[int, float]
    balances: dict[int, float]


def _keys(passes: dict[int, list[_Reading]]) -> _Keys:
    return _Keys(levels={k: sum(r.level for r in p) / len(p) for k, p in passes.items()},
                 ranges={k: max(r.level for r in p) - min(r.level for r in p)
                         for k, p in passes.items()},
                 balances={k: sum(r.balance for r in p) / len(p) for k, p in passes.items()})


def _window(mix: str) -> tuple[float, float]:
    assert (mix in _DECAYING) != (mix in _SUSTAINED), (
        f"mix {mix!r} is classed neither decaying nor sustained (or both): add it to one of "
        f"_DECAYING / _SUSTAINED in {Path(__file__).name}, so its notes are read over the right window")
    return SAMPLE_READ_DECAYING_S if mix in _DECAYING else SAMPLE_READ_SUSTAINED_S


def _library_patch(fx_path: Path) -> Path:
    slots = repoint_file(fx_path, ()).slots
    assert len(slots) == 1, f"{fx_path} loads {len(slots)} Sforzando patches; one voice is one patch"
    return Path(slots[0].old)


def _velocity(profile: str) -> int:
    """The middle of the voice's humanisation velocity window: the typical dynamic it plays at."""
    dynamics = load_profile(profile, _STYLE).dynamics
    return round((dynamics.velocity_min + dynamics.velocity_max) / 2)


def _voices(host, consort: str, binding, consort_mix, key: dict,
            chosen: list[int] | None) -> list[_Voice]:
    """The voices to measure: *chosen* (0-based), or the first voice of each distinct mix."""
    mixes: list[str] = [m.name for m in consort_mix.mixes]
    indices: list[int] = chosen if chosen is not None else [
        i for i, m in enumerate(mixes) if m not in mixes[:i]]
    assert all(0 <= i < len(mixes) for i in indices), (
        f"--voices {[i + 1 for i in indices]}: consort {consort} has voices 1-{len(mixes)}")
    out: list[_Voice] = []
    for i in indices:
        patch: Path = _library_patch(rr._resolve_fx(host.fx_source_for(mixes[i], consort)))
        regions: list[dict[str, str]] = sfz_regions(patch.read_text(encoding="utf-8", errors="replace"))
        compass: list[int] = key["voices"][i]["compass"]
        out.append(_Voice(index=i, mix=mixes[i], instrument=binding.instruments[i], patch=patch,
                          compass=(compass[0], compass[1]),
                          velocity=_velocity(consort_mix.profiles[i]),
                          reads_cc1=any(_READS_CC1.search(op) for r in regions for op in r),
                          window_s=_window(mixes[i])))
    return out


def _probe_notes(voices: list[_Voice], passes: int, period_s: float) -> list[_Note]:
    notes: list[_Note] = []
    onset: float = _LEAD_IN_S
    for voice in voices:
        for key in range(voice.compass[0], voice.compass[1] + 1):
            for _ in range(passes):
                notes.append(_Note(voice=voice.index, key=key, onset_s=onset))
                onset += period_s
    return notes


def _scale_notes(voices: list[_Voice]) -> list[_Note]:
    notes: list[_Note] = []
    onset: float = _LEAD_IN_S
    for voice in voices:
        for key in range(voice.compass[0], voice.compass[1] + 1):
            notes.append(_Note(voice=voice.index, key=key, onset_s=onset))
            onset += _SCALE_PERIOD_S
        onset += _LEAD_IN_S
    return notes


def _ticks(seconds: float) -> int:
    return round(seconds / _SECONDS_PER_BEAT * _PPQ)


def _track(channel: int, notes: list[_Note], hold_s: float, velocity: int,
           cc1: bool) -> mido.MidiTrack:
    """One voice's track: a flat CC1 first when the patch reads it, then each note held *hold_s*."""
    events: list[tuple[int, mido.Message]] = (
        [(0, mido.Message("control_change", channel=channel, control=_DYNAMIC_CC, value=velocity))]
        if cc1 else [])
    for note in notes:
        events.append((_ticks(note.onset_s), mido.Message(
            "note_on", channel=channel, note=note.key, velocity=velocity)))
        events.append((_ticks(note.onset_s + hold_s), mido.Message(
            "note_off", channel=channel, note=note.key, velocity=0)))
    track: mido.MidiTrack = mido.MidiTrack()
    now: int = 0
    for tick, message in sorted(events, key=lambda e: e[0]):
        track.append(message.copy(time=tick - now))
        now = tick
    return track


def _midi(voices: list[_Voice], notes: list[_Note], hold_s: float, key: dict) -> mido.MidiFile:
    """Every consort voice's track: a measured voice plays its notes; every other voice one note
    of its compass, after the last of them, so the render sounds it but never inside a reading."""
    after: float = max(n.onset_s for n in notes) + hold_s + _LEAD_IN_S
    measured: dict[int, _Voice] = {v.index: v for v in voices}
    mid: mido.MidiFile = mido.MidiFile(type=1, ticks_per_beat=_PPQ)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=_TEMPO_US, time=0)]))
    for index, keyed in enumerate(key["voices"]):
        voice: _Voice | None = measured.get(index)
        mine: list[_Note] = ([n for n in notes if n.voice == index] if voice is not None
                             else [_Note(voice=index, key=keyed["compass"][0], onset_s=after)])
        mid.tracks.append(_track(index, mine, hold_s, voice.velocity if voice else _OTHER_VELOCITY,
                                 voice is not None and voice.reads_cc1))
    return mid


def _render(host, consort: str, binding, consort_mix, probe: mido.MidiFile, out_flac: Path,
            temperament: Temperament) -> None:
    """The probe through the consort's own tuned tracks, centred at unity, dry, certified."""
    specs, base_nodes = rr._consort_specs(host, consort, consort_mix, probe, None, temperament)
    centred = [dataclasses.replace(s, pan=0.0, level_db=0.0) for s in specs]
    project: str = rr.build_project(
        base_nodes=base_nodes, specs=centred, out_flac=out_flac, bpm=rr._tempo_bpm(probe),
        ppq=probe.ticks_per_beat, render_bits=host.render_bits(), tail_ms=host.tail_ms,
        reverb_nodes=None)
    rpp: Path = out_flac.with_suffix(".rpp")
    rpp.write_text(project, encoding="utf-8")
    rr.assert_render_in_temperament(host=host, consort_name=consort, binding=binding,
                                    consort_mix=consort_mix, project=project,
                                    temperament=temperament)
    rr.run_reaper(host, rpp, out_flac)


def _loudness(audio: np.ndarray, rate: int, start_s: float, end_s: float) -> float:
    segment: np.ndarray = audio[int(round(start_s * rate)):int(round(end_s * rate))]
    with np.errstate(divide="ignore"):
        return float(pyln.Meter(rate).integrated_loudness(segment))


def _balance(audio: np.ndarray, rate: int, start_s: float, end_s: float) -> float:
    """Left minus right loudness: where the key sits in the samples' own stereo image."""
    return (_loudness(audio[:, :1], rate, start_s, end_s)
            - _loudness(audio[:, 1:], rate, start_s, end_s))


def _read(flac: Path, voices: list[_Voice], notes: list[_Note]) -> dict[int, dict[int, list[_Reading]]]:
    """voice index -> key -> each pass's reading; refuses a note with a tail inside it."""
    audio, rate = sf.read(str(flac), always_2d=True)
    windows: dict[int, tuple[float, float]] = {v.index: v.window_s for v in voices}
    out: dict[int, dict[int, list[_Reading]]] = {v.index: {} for v in voices}
    for note in notes:
        lo, hi = windows[note.voice]
        level: float = _loudness(audio, rate, note.onset_s + lo, note.onset_s + hi)
        before: float = _loudness(audio, rate, note.onset_s - _RESIDUAL_WINDOW_S, note.onset_s)
        assert math.isfinite(level), (
            f"voice {note.voice + 1} key {note.key} ({midi_name(note.key)}) is silent in {flac}")
        assert not before > level - _RESIDUAL_DB, (
            f"voice {note.voice + 1} key {note.key}: the 0.4 s before its onset reads {before:.1f} "
            f"LUFS against the note's {level:.1f}: a tail is inside the reading. Raise --period")
        out[note.voice].setdefault(note.key, []).append(_Reading(
            level=level, balance=_balance(audio, rate, note.onset_s + lo, note.onset_s + hi)))
    return out


def _cc_sounds(region: dict[str, str], cc1: int) -> bool:
    """Whether *region*'s CC conditions let it sound: CC1 at *cc1*, every CC the probe never
    sends at 0 (the piano's pedal is up)."""
    for name, value in region.items():
        condition: re.Match[str] | None = _CC_CONDITION.fullmatch(name)
        if condition is None:
            continue
        cc: int = cc1 if int(condition[2]) == _DYNAMIC_CC else 0
        bound: int = int(value)
        if not {"locc": cc >= bound, "hicc": cc <= bound, "xfin_locc": cc > bound,
                "xfout_hicc": cc < bound}[condition[1]]:
            return False
    return True


def _samples_at(regions: list[dict[str, str]], key: int, voice: _Voice) -> tuple[str, ...]:
    """The samples a struck *key* sounds at the probe's dynamic on the patch's default switch,
    each as its folder and file, in the patch's region order (a VPO sustain layer before its
    spiccato attack layer, whose files share the sustain's names)."""
    cc1: int = voice.velocity if voice.reads_cc1 else 0
    def sounds(r: dict[str, str]) -> bool:
        return (r.get("trigger", "attack") not in _SILENT_TRIGGERS
                and sfz_key(r.get("lokey", "0")) <= key <= sfz_key(r.get("hikey", "127"))
                and int(r.get("lovel", "0")) <= voice.velocity <= int(r.get("hivel", "127"))
                and voice.velocity > int(r.get("xfin_lovel", "-1"))
                and voice.velocity < int(r.get("xfout_hivel", "128"))
                and ("sw_last" not in r or sfz_key(r["sw_last"]) == sfz_key(r.get("sw_default", "")))
                and _cc_sounds(r, cc1))
    named: list[str] = ["/".join(Path(r["sample"].replace(chr(92), "/")).parts[-2:])
                        for r in regions if sounds(r)]
    return tuple(dict.fromkeys(named))


def _jump_lines(voice: _Voice, evenness: Evenness, regions: list[dict[str, str]]) -> list[str]:
    lines: list[str] = []
    for jump in evenness.jumps:
        low: tuple[str, ...] = _samples_at(regions, jump.low_key, voice)
        high: tuple[str, ...] = _samples_at(regions, jump.high_key, voice)
        where: str = ("the same sample(s) " + ", ".join(low) if low == high else
                      f"{', '.join(low)} | {', '.join(high)}")
        lines.append(f"  - keys {jump.low_key}-{jump.high_key} ({midi_name(jump.low_key)}-"
                     f"{midi_name(jump.high_key)}): {jump.step_db:+.2f} dB, "
                     f"{jump.excess_db:+.2f} net of the trend -- {where}")
    return lines


def _verdict(evenness: Evenness) -> str:
    if evenness.jumps:
        return (f"**artefact jumps** at " + ", ".join(
            f"{midi_name(j.low_key)}-{midi_name(j.high_key)} ({j.excess_db:+.1f})"
            for j in evenness.jumps))
    return f"**{evenness.verdict}**"


def _report(consort: str, voice: _Voice, keys: _Keys, evenness: Evenness,
            regions: list[dict[str, str]]) -> list[str]:
    levels: dict[int, float] = keys.levels
    loud: int = max(levels, key=levels.get)
    quiet: int = min(levels, key=levels.get)
    left: int = max(keys.balances, key=keys.balances.get)
    right: int = min(keys.balances, key=keys.balances.get)
    return [
        f"### {voice.mix} (consort {consort}, voice {voice.index + 1})", "",
        f"- patch: `{voice.patch.name}`",
        f"- compass: {voice.compass[0]}-{voice.compass[1]} ({midi_name(voice.compass[0])}-"
        f"{midi_name(voice.compass[1])}); dynamic: velocity {voice.velocity}"
        + (f", CC1 {voice.velocity}" if voice.reads_cc1 else "")
        + f"; window {voice.window_s[0]}-{voice.window_s[1]} s",
        f"- spread **{evenness.spread_db:.1f} dB** (loudest {midi_name(loud)} {levels[loud]:.1f}, "
        f"quietest {midi_name(quiet)} {levels[quiet]:.1f} LUFS); pass range at most "
        f"{max(keys.ranges.values()):.2f} dB",
        f"- register trend {evenness.trend_db_per_octave:+.2f} dB/octave "
        f"({evenness.trend_span_db:+.1f} dB across the compass); scatter about it "
        f"{evenness.scatter_rms_db:.2f} dB RMS",
        f"- stereo image: left-minus-right balance {keys.balances[right]:+.1f} dB "
        f"({midi_name(right)}) to {keys.balances[left]:+.1f} dB ({midi_name(left)}) -- the range "
        f"a panned seat turns into loudness",
        f"- neighbour jumps above {JUMP_DB:g} dB net of the trend: {len(evenness.jumps)}",
        *_jump_lines(voice, evenness, regions),
        f"- verdict: {_verdict(evenness)}", ""]


def _record(voice: _Voice, keys: _Keys, evenness: Evenness) -> dict:
    return {"index": voice.index, "mix": voice.mix, "instrument": voice.instrument,
            "patch": voice.patch.as_posix(), "compass": list(voice.compass),
            "velocity": voice.velocity, "cc1": voice.reads_cc1, "window_s": list(voice.window_s),
            "spread_db": evenness.spread_db, "trend_db_per_octave": evenness.trend_db_per_octave,
            "trend_span_db": evenness.trend_span_db, "scatter_rms_db": evenness.scatter_rms_db,
            "verdict": evenness.verdict,
            "jumps": [{"keys": [j.low_key, j.high_key], "step_db": j.step_db,
                       "excess_db": j.excess_db} for j in evenness.jumps],
            "loudness_lufs": {k: round(v, 2) for k, v in keys.levels.items()},
            "pass_range_db": {k: round(v, 2) for k, v in keys.ranges.items()},
            "balance_db": {k: round(v, 2) for k, v in keys.balances.items()}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--consort-layout", help="Layout in the canonical consort file.")
    parser.add_argument("--consort", required=True, help="a data/consorts/ stem")
    parser.add_argument("--voices", type=int, nargs="+", default=None,
                        help="1-based voices to measure (default: the first of each distinct mix)")
    parser.add_argument("--passes", type=int, default=_PASSES, help="notes per key")
    parser.add_argument("--period", type=float, default=_PERIOD_S,
                        help="seconds from one probe note to the next")
    parser.add_argument("--out-dir", type=Path, default=_ROOT / "output" / "key_evenness")
    parser.add_argument("--keep-render", action="store_true", help="keep the probe render")
    parser.add_argument("--scale-mid", type=Path, default=None,
                        help="only write a slow chromatic scale of the voices, for the ear")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    assert args.passes >= 1 and args.period > _HOLD_S + _RESIDUAL_WINDOW_S, (
        f"--passes {args.passes} / --period {args.period}: at least one pass, and a period longer "
        f"than the {_HOLD_S} s hold plus the {_RESIDUAL_WINDOW_S} s read before each onset")
    host = load_reaper_host()
    temperament: Temperament = rr.host_temperament(host)
    binding, consort_mix = load_consort(args.consort, voice_count=consort_voice_count(args.consort, layout=args.consort_layout), layout=args.consort_layout)
    for mix in consort_mix.mixes:   # the tuned copies the certificate key hashes
        rr._voice_prototype(rr._resolve_fx(host.fx_source_for(mix.name, args.consort)), temperament, {})
    key: dict = rr.consort_key(host=host, consort_name=args.consort, binding=binding,
                               consort_mix=consort_mix, temperament=temperament)
    chosen: list[int] | None = None if args.voices is None else [v - 1 for v in args.voices]
    voices: list[_Voice] = _voices(host, args.consort, binding, consort_mix, key, chosen)
    if args.scale_mid is not None:
        _midi(voices, _scale_notes(voices), _SCALE_HOLD_S, key).save(str(args.scale_mid))
        print(f"wrote {args.scale_mid}: render it with tools/reaper_render.py --mid "
              f"{args.scale_mid} --consort {args.consort} --allow-flat-dynamics")
        return
    notes: list[_Note] = _probe_notes(voices, args.passes, args.period)
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    flac: Path = (out_dir / f"{args.consort}_probe.flac").resolve()
    _render(host, args.consort, binding, consort_mix, _midi(voices, notes, _HOLD_S, key), flac,
            temperament)
    readings: dict[int, dict[int, list[_Reading]]] = _read(flac, voices, notes)
    lines: list[str] = []
    records: list[dict] = []
    for voice in voices:
        keys: _Keys = _keys(readings[voice.index])
        evenness: Evenness = key_evenness(keys.levels)
        regions = sfz_regions(voice.patch.read_text(encoding="utf-8", errors="replace"))
        lines += _report(args.consort, voice, keys, evenness, regions)
        records.append(_record(voice, keys, evenness))
    record_path: Path = out_dir / f"{args.consort}.yaml"
    record_path.write_text(yaml.safe_dump(
        {"consort": args.consort, "passes": args.passes, "period_s": args.period,
         "hold_s": _HOLD_S, "jump_db": JUMP_DB, "trend_span_db": TREND_SPAN_DB,
         "voices": records}, sort_keys=False, width=100), encoding="utf-8")
    print("\n".join(lines))
    print(f"wrote {record_path}")
    if not args.keep_render:
        flac.unlink()
        flac.with_suffix(".rpp").unlink()


if __name__ == "__main__":
    main()
