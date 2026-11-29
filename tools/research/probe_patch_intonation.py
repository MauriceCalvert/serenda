r"""Probe every region of a generated patch ALONE through the render, and read how far it is off.

    .venv\Scripts\python.exe tools\research\probe_patch_intonation.py --consort cello [--write]

Sounds every region of the patch the consort's one voice loads, each ALONE -- through a probe
copy of the patch whose every region answers only at the one dynamic-CC value it is probed at
(``publisher.patch_intonation``), written beside the patch as ``<patch> (intonation probe).sfz``
and deleted with its tuned copy after the render -- its switch armed, ``--passes`` notes each,
once through the consort's own track in reaper.yaml's temperament, dry and unnormalised, into
``output/patch_intonation/<consort>/`` (delete it after; one REAPER at a time). Each region is read
against its key's DECLARED pitch; prints every region, then per key and per switch and CC, and
exits 1 unless the patch is in tune (the median region within ``MEDIAN_LIMIT_CENTS``, none beyond
``REGION_LIMIT_CENTS``).

``--write`` closes the loop: it writes each sample's pitch as played (its regions' residuals less
their tune) into the patch's calibration record as ``played``, from which the builder tunes it
(``tools/build_philharmonia_cello_patch.py --write``); then probe again. It refuses unless the
patch on disk is the one the record makes, since the reading is only a measurement of that patch.
"""
import argparse
import dataclasses
import logging
import statistics
import sys
from pathlib import Path

import mido
import soundfile as sf

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import reaper_render as rr
from mix.consort import ConsortMix, consort_voice_count, load_consort
from mix.reaper_host import ReaperHost, load_reaper_host
from publisher.patch_calibration import PatchCalibration, region_trims
from publisher.patch_calibration_io import read_calibration, write_calibration
from publisher.patch_intonation import ProbeRegion, probe_midi, probe_regions, solo_patch_text
from publisher.patch_intonation_reading import intonation_refusals, played_pitch, residuals
from publisher.rpp_sforzando import repoint_text
from publisher.sfz_regions import sfz_regions
from publisher.temperament import tuned_patch_path

_ROOT: Path = Path(__file__).resolve().parents[2]
_RECORD: Path = _ROOT / "data" / "tuning" / "calibration" / "cello_philharmonia.yaml"
_DYNAMIC_CC: int = 1
logger: logging.Logger = logging.getLogger("probe_patch_intonation")


def _render(host: ReaperHost, consort_mix: ConsortMix, fx_source: Path, mid: mido.MidiFile,
            out_flac: Path) -> None:
    """One render of *mid* through the consort's one track as *fx_source* sets it up, its patch
    tuned to the declared temperament (as tools/certify_temperament.py renders its probe)."""
    spec: rr.VoiceTrackSpec = rr.VoiceTrackSpec(
        prototype=rr._voice_prototype(fx_source, rr.host_temperament(host), {}),
        voice=rr._voice_event_lines(rr._voice_tracks(mid)[0]), pan=consort_mix.pans[0],
        send=consort_mix.sends[0], level_db=consort_mix.levels[0], name="Voice 1")
    out_flac.with_suffix(".rpp").write_text(rr.build_project(
        base_nodes=rr.parse_rpp(fx_source.read_text(encoding="utf-8")), specs=[spec],
        out_flac=out_flac, bpm=rr._tempo_bpm(mid), ppq=mid.ticks_per_beat,
        render_bits=host.render_bits(), tail_ms=host.tail_ms, reverb_nodes=None), encoding="utf-8")
    rr.run_reaper(host, out_flac.with_suffix(".rpp"), out_flac)


def _report(probes: list[ProbeRegion], found: list[float | None]) -> None:
    print(f"{'key':>3} {'sw':>3} {'cc':>3} {'power':>5} {'tune':>5} {'off':>7}  sample")
    for p, r in zip(probes, found):
        print(f"{p.key:3d} {p.switch or 0:3d} {p.cc:3d} {p.power:5.3f} {p.tune:+5.0f} "
              f"{'-' if r is None else f'{r:+7.2f}':>7}  {p.sample}")
    for label, group in (("key", lambda p: (p.key,)), ("switch/cc", lambda p: (p.switch, p.cc))):
        print(f"\nper {label}: median off, largest |off|, regions")
        for name in sorted({group(p) for p in probes}):
            mine: list[float] = [r for p, r in zip(probes, found)
                                 if group(p) == name and r is not None]
            print(f"  {name}: {statistics.median(mine) if mine else float('nan'):+6.2f} "
                  f"{max(map(abs, mine), default=float('nan')):6.2f}  {len(mine)}")


def _write(record: Path, probes: list[ProbeRegion], found: list[float | None]) -> None:
    """The played pitch into the record, once the probed patch is proved to be the record's."""
    cal: PatchCalibration = read_calibration(record)
    made: list[tuple] = [(t.place.sample, t.place.key, t.place.switch, float(t.tune_cents))
                         for t in region_trims(cal)]
    assert made == [(p.sample, p.key, p.switch, p.tune) for p in probes], (
        f"the patch probed is not the one {record.name} makes; rebuild it from the record "
        f"(tools/build_philharmonia_cello_patch.py --write) and probe again")
    write_calibration(dataclasses.replace(cal, played=played_pitch(probes, found)), record)
    logger.info("wrote the played pitch of %d samples into %s", len(cal.samples), record)


def _probe_source(rpp: Path, slot: str, probes: list[ProbeRegion],
                  out_dir: Path) -> tuple[Path, Path]:
    """Write the solo probe copy beside the patch *rpp*'s slot loads (*slot*), and a copy of *rpp*
    loading it instead into *out_dir*: (the probe copy, the rpp copy)."""
    patch: Path = Path(slot)
    solo: Path = patch.with_name(f"{patch.stem} (intonation probe).sfz")
    solo.write_text(solo_patch_text(
        patch.read_text(encoding="utf-8"), probes, _DYNAMIC_CC,
        f"GENERATED by tools/research/probe_patch_intonation.py from {patch.name}, and deleted after its "
        f"render -- every region alone at its probe's CC{_DYNAMIC_CC} value."),
        encoding="utf-8", newline="\n")
    text, _ = repoint_text(rpp.read_text(encoding="utf-8"), ((slot, solo.as_posix()),))
    assert text is not None, f"{rpp} did not repoint onto {solo}"
    (out_dir / "probe_source.rpp").write_text(text, encoding="utf-8")
    return solo, out_dir / "probe_source.rpp"


def _probe(host: ReaperHost, consort: str, consort_mix: ConsortMix,
           passes: int) -> tuple[list[ProbeRegion], list[float | None]]:
    """Every region of the consort's one patch, and its residual as the render plays it alone."""
    rpp: Path = rr._resolve_fx(host.fx_source_for(consort_mix.mixes[0].name, consort))
    _, slots = repoint_text(rpp.read_text(encoding="utf-8"), ())
    assert len(slots) == 1, f"{rpp} loads {len(slots)} Sforzando patches; the probe reads one"
    probes: list[ProbeRegion] = probe_regions(
        sfz_regions(Path(slots[0].old).read_text(encoding="utf-8")), _DYNAMIC_CC)
    out_flac: Path = _ROOT / "output" / "patch_intonation" / consort / "probe.flac"
    out_flac.parent.mkdir(parents=True, exist_ok=True)
    mid, onsets = probe_midi(probes, passes=passes, cc=_DYNAMIC_CC)
    solo, source = _probe_source(rpp, slots[0].old, probes, out_flac.parent)
    _render(host, consort_mix, source, mid, out_flac)
    for scratch in (solo, tuned_patch_path(solo, rr.host_temperament(host))):
        scratch.unlink()
    signal, rate = sf.read(str(out_flac), always_2d=True)
    return probes, residuals(signal.mean(axis=1), rate, probes=probes, onsets=onsets,
                             temperament=rr.host_temperament(host),
                             reference_hz=host.tuning.reference_hz)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--consort-layout", help="Layout in the canonical consort file.")
    parser.add_argument("--consort", required=True, help="a one-voice data/consorts/ stem")
    parser.add_argument("--passes", type=int, default=2, help="notes per region")
    parser.add_argument("--record", type=Path, default=_RECORD, help="the calibration record")
    parser.add_argument("--write", action="store_true", help="write `played` into the record")
    args = parser.parse_args()
    _, consort_mix = load_consort(args.consort, voice_count=consort_voice_count(args.consort, layout=args.consort_layout), layout=args.consort_layout)
    assert len(consort_mix.mixes) == 1, f"{args.consort} is not one voice: probe a patch alone"
    probes, found = _probe(load_reaper_host(), args.consort, consort_mix, args.passes)
    _report(probes, found)
    refusals: list[str] = intonation_refusals(probes, found)
    print("IN TUNE" if not refusals else "NOT IN TUNE:\n  " + "\n  ".join(refusals))
    if args.write:
        _write(args.record, probes, found)
    return 1 if refusals else 0


if __name__ == "__main__":
    sys.exit(main())
