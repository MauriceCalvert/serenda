# lawcheck: M008 analysis tool -- a flat list of probe, render, read and report helpers building one measurement.
r"""Measure how loud each consort instrument sounds against the others, on the SAME notes.

    .venv\Scripts\python.exe tools\measure_consort_balance.py --consort recorder_quartet ^
        --human-mid D:\q1\four6\recorder_quartet\C_6\fugue4_C_6.human.mid

Operator 2026-10-03, on FOUR_fugue4_C_6: *"the upper recorders still drown out the tenor and bass.
Tweaking the consorts is a hack. Find the range of notes which all recorders can play, write a piece
where each recorder plays those notes, render and measure the loudnesses."*

The probe (a calibration .mid, written beside the record): one instrument at a time, every note SOLO,
held ``_HOLD_S`` and one every ``--period`` seconds, ``--passes`` times.

- every key of each voice's SAMPLED range (its patch's attack regions, ``sfz_regions`` -- wider than the
  consort compass: the samples are what sound) at the reference velocity ``--velocity``: the register curve;
- the keys EVERY voice's samples cover (``shared_keys``) at each probe velocity: the reference plus each
  part's median velocity in ``--human-mid`` (what the humaniser actually emits for it). The same notes at
  the same velocities on every instrument: the patch offset and the velocity slope.

It is rendered twice, dry, centred (pan 0: a pan law is the seat's colour, not the patch's) and
UNNORMALISED: RAW (every voice at level 0 dB, no tone shelf: the bare patches) and CONSORT (each voice's
``level_db`` and ``high_shelf`` as the consort renders them). Each note is read as ITU-R BS.1770 loudness
(the render normaliser's meter) over the sustained window, with its spectral centroid (brightness).

``--human-mid`` also gives each part's note count, sounding time and pitch/velocity medians, so the report
splits a part's loudness lead into (a) patch level, (b) velocity, (c) register and (d) density. Writes
``<out-dir>/<consort>.yaml`` and prints the report as Markdown. One REAPER at a time.
"""
import argparse
import dataclasses
import logging
import math
import statistics
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
import yaml

import measure_key_evenness as mke
import reaper_render as rr
from common.note_event import midi_name
from mix.consort import consort_voice_count, load_consort
from mix.reaper_host import load_reaper_host
from publisher.note_features import noise_share, spectral_centroid, vibrato_cents
from publisher.patch_intonation_reading import declared_hz
from publisher.recording_pitch import WINDOW_SAMPLES, note_cents
from publisher.sfz_regions import sfz_key, sfz_regions
from publisher.temperament import Temperament

_ROOT: Path = Path(__file__).resolve().parent.parent
logger: logging.Logger = logging.getLogger("measure_consort_balance")

_HOLD_S: float = 1.0
_PERIOD_S: float = 2.0
_PASSES: int = 2
_REFERENCE_VELOCITY: int = 64
_PITCH_FROM_S: float = 0.04       # the pitch window opens past the attack, as the certificates read
_PITCH_BAND_CENTS: float = 100.0
_PITCH_PARTIALS: int = 4


@dataclasses.dataclass(frozen=True)
class Probe:
    """One probe note: voice index, key, velocity, onset."""
    voice: int
    key: int
    velocity: int
    onset_s: float


@dataclasses.dataclass(frozen=True)
class PartStats:
    """One part of a performed piece, read from its human .mid."""
    notes: int
    sounding_s: float
    median_velocity: int
    median_key: int


def sampled_range(regions: list[dict[str, str]]) -> tuple[int, int]:
    """The lowest and highest key a patch's attack regions sound."""
    attacks: list[dict[str, str]] = [r for r in regions if r.get("trigger", "attack") == "attack"]
    assert attacks, "the patch has no attack region: nothing sounds on a note-on"
    return (min(sfz_key(r.get("lokey", r.get("key", "0"))) for r in attacks),
            max(sfz_key(r.get("hikey", r.get("key", "127"))) for r in attacks))


def shared_keys(ranges: list[tuple[int, int]]) -> list[int]:
    """The keys every range covers. Refuses an empty intersection: then no note is common to all, and
    the instruments can only be chained through pairwise overlaps, which this probe does not build."""
    lo: int = max(r[0] for r in ranges)
    hi: int = min(r[1] for r in ranges)
    assert lo <= hi, (
        f"the sampled ranges {ranges} share no key: chain the pairwise overlaps instead")
    return list(range(lo, hi + 1))


def velocity_slope(levels: dict[int, float]) -> float:
    """dB per velocity step: the least-squares slope of loudness over velocity."""
    assert len(levels) >= 2, f"a slope needs two velocities, got {sorted(levels)}"
    v: np.ndarray = np.array(sorted(levels), dtype=float)
    return float(np.polyfit(v, np.array([levels[int(x)] for x in v]), 1)[0])


def part_stats(mid: mido.MidiFile, ranges: list[tuple[int, int]], cc1: set[int]) -> list[PartStats]:
    """Every sounding track of a human .mid, in track order (voice i = the i-th), against voice i's sampled
    *ranges*: its notes inside the range (a note outside it is a keyswitch, which sounds nothing), their
    total sounding time, their median key, and the median DYNAMIC -- note velocity, or for a voice in *cc1*
    (its patch reads its dynamic from CC1, which the probe sends at the note's velocity) the median CC1."""
    out: list[PartStats] = []
    sounding_tracks: list[mido.MidiTrack] = [
        t for t in mid.tracks if any(m.type == "note_on" and m.velocity > 0 for m in t)]
    assert len(sounding_tracks) == len(ranges), (
        f"the .mid has {len(sounding_tracks)} sounding tracks; the consort binds {len(ranges)} voices")
    for index, track in enumerate(sounding_tracks):
        lo, hi = ranges[index]
        ccs: list[int] = [m.value for m in track if m.type == "control_change" and m.control == mke._DYNAMIC_CC]
        now: float = 0.0
        tempo: int = 500_000
        starts: dict[int, float] = {}
        sounding: float = 0.0
        vels: list[int] = []
        keys: list[int] = []
        for msg in track:
            now += mido.tick2second(msg.time, mid.ticks_per_beat, tempo)
            if msg.type == "set_tempo":
                tempo = msg.tempo
            elif msg.type == "note_on" and msg.velocity > 0 and lo <= msg.note <= hi:
                starts[msg.note] = now
                vels.append(msg.velocity)
                keys.append(msg.note)
            elif msg.type in ("note_off", "note_on") and msg.note in starts:
                sounding += now - starts.pop(msg.note)
        assert vels and (index not in cc1 or ccs), (
            f"voice {index + 1} plays no note inside its sampled range {ranges[index]}, or reads CC1 and has none")
        out.append(PartStats(notes=len(vels), sounding_s=round(sounding, 2),
                             median_velocity=round(statistics.median(ccs if index in cc1 else vels)),
                             median_key=round(statistics.median(keys))))
    return out


def _probe(ranges: dict[int, tuple[int, int]], shared: list[int], velocities: list[int],
           reference: int, passes: int, period: float) -> list[Probe]:
    notes: list[Probe] = []
    onset: float = mke._LEAD_IN_S
    for voice, (lo, hi) in ranges.items():
        plan: list[tuple[int, int]] = [(k, reference) for k in range(lo, hi + 1)]
        plan += [(k, v) for v in velocities if v != reference for k in shared]
        for key, velocity in plan:
            for _ in range(passes):
                notes.append(Probe(voice=voice, key=key, velocity=velocity, onset_s=onset))
                onset += period
    return notes


def _midi(notes: list[Probe], voice_count: int, cc1: set[int]) -> mido.MidiFile:
    """Every voice's track; a voice in *cc1* (its patch reads its dynamic from CC1) gets a CC1 at each
    note's velocity just before it, as measure_key_evenness probes those patches."""
    mid: mido.MidiFile = mido.MidiFile(type=1, ticks_per_beat=mke._PPQ)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=mke._TEMPO_US, time=0)]))
    for index in range(voice_count):
        events: list[tuple[int, mido.Message]] = []
        for n in (n for n in notes if n.voice == index):
            events += ([(mke._ticks(n.onset_s) - 1, mido.Message(
                "control_change", channel=index, control=mke._DYNAMIC_CC, value=n.velocity))]
                if index in cc1 else [])
            events.append((mke._ticks(n.onset_s), mido.Message(
                "note_on", channel=index, note=n.key, velocity=n.velocity)))
            events.append((mke._ticks(n.onset_s + _HOLD_S), mido.Message(
                "note_off", channel=index, note=n.key, velocity=0)))
        track: mido.MidiTrack = mido.MidiTrack()
        now: int = 0
        for tick, message in sorted(events, key=lambda e: e[0]):
            track.append(message.copy(time=tick - now))
            now = tick
        mid.tracks.append(track)
    return mid


def _render(host, consort: str, binding, consort_mix, probe: mido.MidiFile, out_flac: Path,
            temperament: Temperament, raw: bool) -> None:
    """The probe through the consort's own tuned tracks, centred, dry, unnormalised: RAW strips each
    voice's level seat and tone shelf, CONSORT keeps both."""
    mix = (dataclasses.replace(consort_mix, mixes=tuple(
        dataclasses.replace(m, high_shelf=None) for m in consort_mix.mixes)) if raw else consort_mix)
    specs, base_nodes = rr._consort_specs(host, consort, mix, probe, None, temperament)
    seated = [dataclasses.replace(s, pan=0.0, level_db=0.0 if raw else s.level_db) for s in specs]
    project: str = rr.build_project(
        base_nodes=base_nodes, specs=seated, out_flac=out_flac, bpm=rr._tempo_bpm(probe),
        ppq=probe.ticks_per_beat, render_bits=host.render_bits(), tail_ms=host.tail_ms,
        reverb_nodes=None)
    rpp: Path = out_flac.with_suffix(".rpp")
    rpp.write_text(project, encoding="utf-8")
    rr.assert_render_in_temperament(host=host, consort_name=consort, binding=binding,
                                    consort_mix=consort_mix, project=project, temperament=temperament)
    rr.run_reaper(host, rpp, out_flac)


def _read(flac: Path, notes: list[Probe], temperament: Temperament,
          reference_hz: float) -> dict[tuple[int, int, int], tuple[float, ...]]:
    """(voice, key, velocity) -> the means over its passes of: loudness LUFS, centroid Hz, cents from the
    declared pitch (the certificates' reader; NaN where no pass reads), vibrato cents, noise share."""
    audio, rate = sf.read(str(flac), always_2d=True)
    lo, hi = mke.SAMPLE_READ_SUSTAINED_S
    mono: np.ndarray = audio.mean(axis=1)
    acc: dict[tuple[int, int, int], list[tuple[float, ...]]] = {}
    for n in notes:
        level: float = mke._loudness(audio, rate, n.onset_s + lo, n.onset_s + hi)
        before: float = mke._loudness(audio, rate, n.onset_s - mke._RESIDUAL_WINDOW_S, n.onset_s)
        assert math.isfinite(level), f"voice {n.voice + 1} key {n.key} is silent in {flac}"
        assert not before > level - mke._RESIDUAL_DB, (
            f"voice {n.voice + 1} key {n.key}: a tail ({before:.1f} LUFS) is inside the reading "
            f"({level:.1f}). Raise --period")
        seg: np.ndarray = audio[int(round((n.onset_s + lo) * rate)):int(round((n.onset_s + hi) * rate))]
        hz: float = declared_hz(n.key, temperament, reference_hz)
        start: int = int(round((n.onset_s + _PITCH_FROM_S) * rate))
        cents: float | None = note_cents(mono[start:start + WINDOW_SAMPLES], rate, hz,
                                         band_cents=_PITCH_BAND_CENTS, partials=_PITCH_PARTIALS)
        acc.setdefault((n.voice, n.key, n.velocity), []).append((
            level, spectral_centroid(seg, rate), math.nan if cents is None else cents,
            vibrato_cents(seg, rate, hz), noise_share(seg, rate, hz)))
    return {k: tuple(float(np.nanmean([r[f] for r in v])) if any(math.isfinite(r[f]) for r in v) else math.nan
                     for f in range(5)) for k, v in acc.items()}


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)


def _analyse(names: list[str], raw: dict, consort: dict, shared: list[int], velocities: list[int],
             reference: int, parts: list[PartStats]) -> tuple[dict, list[str]]:
    """The record and the Markdown report."""
    n: int = len(names)
    patch: list[float] = [_mean([raw[(i, k, reference)][0] for k in shared]) for i in range(n)]
    bright: list[float] = [_mean([raw[(i, k, reference)][1] for k in shared]) for i in range(n)]
    seat: list[float] = [_mean([consort[(i, k, reference)][0] - raw[(i, k, reference)][0]
                                for k in shared]) for i in range(n)]
    slopes: list[float] = [velocity_slope({v: _mean([raw[(i, k, v)][0] for k in shared])
                                           for v in velocities}) for i in range(n)]
    tutti: float = _mean(patch)
    lines: list[str] = [
        f"## Shared keys {shared[0]}-{shared[-1]} ({midi_name(shared[0])}-{midi_name(shared[-1])}), "
        f"velocity {reference}, raw patches", "",
        "| voice | loudness LUFS | offset vs mean dB | centroid Hz | consort seat dB | dB / velocity step |",
        "|---|---|---|---|---|---|"]
    lines += [f"| {names[i]} | {patch[i]:.1f} | {patch[i] - tutti:+.1f} | {bright[i]:.0f} | "
              f"{seat[i]:+.1f} | {slopes[i]:.3f} |" for i in range(n)]
    lines += ["", "## Velocity sweep on the shared keys (raw LUFS)", "",
              "| voice | " + " | ".join(f"v{v}" for v in velocities) + " |",
              "|---|" + "---|" * len(velocities)]
    lines += [f"| {names[i]} | " + " | ".join(
        f"{_mean([raw[(i, k, v)][0] for k in shared]):.1f}" for v in velocities) + " |" for i in range(n)]
    lines += ["", "## Pitch and colour over each voice's own range (raw, reference velocity; medians)", "",
              "| voice | cents vs declared | cents IQR | unread | vibrato cents | noise share | centroid Hz |",
              "|---|---|---|---|---|---|---|"]
    for i in range(n):
        mine: list[tuple[float, ...]] = [r for (vi, _, v), r in raw.items() if vi == i and v == reference]
        cents: list[float] = [r[2] for r in mine if math.isfinite(r[2])]
        q: list[float] = statistics.quantiles(cents, n=4) if len(cents) > 1 else [math.nan] * 3
        lines.append(f"| {names[i]} | {statistics.median(cents) if cents else math.nan:+.1f} | {q[2] - q[0]:.1f} | "
                     f"{len(mine) - len(cents)}/{len(mine)} | {statistics.median(r[3] for r in mine):.1f} | "
                     f"{statistics.median(r[4] for r in mine):.3f} | {statistics.median(r[1] for r in mine):.0f} |")
    record: dict = {"shared_keys": shared, "velocities": velocities, "reference_velocity": reference,
                    "voices": []}
    decomposition: list[str] = []
    for i in range(n):
        own: list[tuple[int, float, float]] = sorted(
            (k, raw[(i, k, reference)][0], raw[(i, k, reference)][1])
            for (vi, k, v) in raw if vi == i and v == reference)
        entry: dict = {
            "voice": names[i], "patch_offset_db": round(patch[i] - tutti, 2),
            "shared_centroid_hz": round(bright[i]), "consort_seat_db": round(seat[i], 2),
            "db_per_velocity": round(slopes[i], 4),
            "register_curve": {k: {"lufs": round(raw[(i, k, reference)][0], 2), "centroid_hz": round(raw[(i, k, reference)][1]),
                                   "cents": round(raw[(i, k, reference)][2], 1), "vibrato_cents": round(raw[(i, k, reference)][3], 1),
                                   "noise_share": round(raw[(i, k, reference)][4], 4)} for k, _, _ in own},
            "shared": {v: {k: {"raw_lufs": round(raw[(i, k, v)][0], 2),
                               "consort_lufs": round(consort[(i, k, v)][0], 2),
                               "raw_centroid_hz": round(raw[(i, k, v)][1])} for k in shared}
                       for v in velocities}}
        if parts:
            p: PartStats = parts[i]
            curve: dict[int, float] = {k: l for k, l, _ in own}
            key: int = min(curve, key=lambda k: abs(k - p.median_key))
            register: float = curve[key] - patch[i]
            velocity: float = slopes[i] * (p.median_velocity - reference)
            entry["c6"] = {**dataclasses.asdict(p), "velocity_db": round(velocity, 2),
                           "register_db": round(register, 2)}
            decomposition.append((names[i], patch[i] - tutti, velocity, register, seat[i], p))
        record["voices"].append(entry)
    if decomposition:
        lines += ["", "## The performed piece: where each part's level comes from (dB vs the patch mean)", "",
                  "| voice | (a) patch | (b) velocity | (c) register | seat | predicted | notes | sounding s "
                  "| median vel | median key |", "|---|---|---|---|---|---|---|---|---|---|"]
        lines += [f"| {nm} | {a:+.1f} | {b:+.1f} | {c:+.1f} | {s:+.1f} | {a + b + c + s:+.1f} | {p.notes} | "
                  f"{p.sounding_s:.0f} | {p.median_velocity} | {p.median_key} ({midi_name(p.median_key)}) |"
                  for nm, a, b, c, s, p in decomposition]
    return record, lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--consort-layout", help="Layout in the canonical consort file.")
    parser.add_argument("--consort", required=True, help="a data/consorts/ stem")
    parser.add_argument("--human-mid", type=Path, default=None,
                        help="a performed piece: its parts' median velocities join the probe, and the "
                             "report decomposes each part's level")
    parser.add_argument("--velocity", type=int, default=_REFERENCE_VELOCITY, help="the reference velocity")
    parser.add_argument("--passes", type=int, default=_PASSES)
    parser.add_argument("--period", type=float, default=_PERIOD_S)
    parser.add_argument("--out-dir", type=Path, default=_ROOT / "output" / "consort_balance")
    parser.add_argument("--keep-render", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    assert 1 <= args.velocity <= 127 and args.passes >= 1 and args.period > _HOLD_S + mke._RESIDUAL_WINDOW_S, (
        f"--velocity {args.velocity} / --passes {args.passes} / --period {args.period}: a MIDI velocity, at "
        f"least one pass, a period longer than the {_HOLD_S} s hold plus the read before each onset")
    host = load_reaper_host()
    temperament: Temperament = rr.host_temperament(host)
    count: int = consort_voice_count(args.consort, layout=args.consort_layout)
    binding, consort_mix = load_consort(args.consort, voice_count=count, layout=args.consort_layout)
    for mix in consort_mix.mixes:
        rr._voice_prototype(rr._resolve_fx(host.fx_source_for(mix.name, args.consort)), temperament, {})
    names: list[str] = [m.name for m in consort_mix.mixes]
    assert all(m in mke._SUSTAINED for m in names), (
        f"{names}: this probe reads a sustained window; a decaying instrument needs its attack window")
    ranges: dict[int, tuple[int, int]] = {i: sampled_range(sfz_regions(mke._library_patch(
        rr._resolve_fx(host.fx_source_for(m, args.consort))).read_text(encoding="utf-8", errors="replace")))
        for i, m in enumerate(names)}
    shared: list[int] = shared_keys(list(ranges.values()))
    cc1: set[int] = {i for i, m in enumerate(names) if any(mke._READS_CC1.search(op) for r in sfz_regions(
        mke._library_patch(rr._resolve_fx(host.fx_source_for(m, args.consort))).read_text(
            encoding="utf-8", errors="replace")) for op in r)}
    parts: list[PartStats] = part_stats(
        mido.MidiFile(str(args.human_mid)), [ranges[i] for i in range(count)], cc1) if args.human_mid else []
    assert not parts or len(parts) == count, (
        f"{args.human_mid} has {len(parts)} sounding parts; consort {args.consort} binds {count}")
    velocities: list[int] = sorted({args.velocity, *(p.median_velocity for p in parts)})
    notes: list[Probe] = _probe(ranges, shared, velocities, args.velocity, args.passes, args.period)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    probe: mido.MidiFile = _midi(notes, count, cc1)
    probe.save(str(out_dir / f"{args.consort}_probe.mid"))
    readings: dict[str, dict] = {}
    for label, raw in (("raw", True), ("consort", False)):
        flac: Path = out_dir / f"{args.consort}_{label}.flac"
        _render(host, args.consort, binding, consort_mix, probe, flac, temperament, raw)
        readings[label] = _read(flac, notes, temperament, host.tuning.reference_hz)
        if not args.keep_render:
            flac.unlink()
            flac.with_suffix(".rpp").unlink()
    record, lines = _analyse(names, readings["raw"], readings["consort"], shared, velocities,
                             args.velocity, parts)
    record = {"consort": args.consort, "human_mid": str(args.human_mid) if args.human_mid else None,
              "sampled_ranges": {names[i]: list(r) for i, r in ranges.items()},
              "passes": args.passes, "period_s": args.period, "hold_s": _HOLD_S, **record}
    path: Path = out_dir / f"{args.consort}.yaml"
    path.write_text(yaml.safe_dump(record, sort_keys=False, width=100), encoding="utf-8")
    print("\n".join(lines))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
