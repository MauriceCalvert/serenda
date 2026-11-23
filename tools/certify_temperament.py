r"""Certify a consort in temperament by probe (finding #0412).

    .venv\Scripts\python.exe tools\certify_temperament.py --consort wind_trio

Renders the consort's temperament probe (``publisher.temperament_probe``) twice through the
consort's own tracks -- once loading each voice's patch tuned to reaper.yaml's temperament, once
loading a generated patch at equal temperament (#0469) -- reads every note's shift between the two
(``publisher.probe_reading``). The default portable host writes its measured certificate in
``render_samples/certificates/``, where the render checks it before invoking REAPER.
Prints each voice's bands and
reference pitch and exits 1 when the certificate does not certify the consort: that is a render
defect to report, not something to re-run.

The two renders go to ``output/temperament_probe/<consort>/`` (dry, at their raw level): a
consort's probe is tens of minutes of audio per render. The temporary files are removed
after measurement.
"""
import argparse
import logging
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import mido
import soundfile as sf

import reaper_render as rr
from common.domain_formation_binding import FormationBinding
from mix.consort import consort_voice_count, load_consort
from mix.consort_descriptor import ConsortMix
from mix.reaper_host import ReaperHost, load_reaper_host
from publisher.certificate_io import CERTIFICATES_DIR, Certificate, VoiceReading, certificate_path, write_certificate
from publisher.certificate_key import instrument_compass
from publisher.probe_reading import band_reading, voice_a4_hz
from publisher.temperament import Temperament
from publisher.temperament_certificate import certificate_refusals
from publisher.temperament_probe import PROBE_PASSES, ProbeNote, probe_midi, probe_notes

_ROOT: Path = Path(__file__).resolve().parent.parent
logger: logging.Logger = logging.getLogger("certify_temperament")


def _render(*, host, consort: str, consort_mix, probe: mido.MidiFile,
            temperament: Temperament, out_flac: Path) -> None:
    """One render of *probe* through the consort's own tracks, each voice's patch tuned to
    *temperament*, with the same fixed sample selection in both probe arms."""
    specs, base_nodes = rr._consort_specs(host, consort, consort_mix, probe, None, temperament)
    rpp: Path = out_flac.with_suffix(".rpp")
    rpp.write_text(rr.build_project(base_nodes=base_nodes, specs=specs, out_flac=out_flac,
                                    bpm=rr._tempo_bpm(probe), ppq=probe.ticks_per_beat,
                                    render_bits=host.render_bits(), tail_ms=host.tail_ms,
                                    reverb_nodes=None), encoding="utf-8")
    rr.run_reaper(host, rpp, out_flac)


def _read(notes: list[ProbeNote], declared: Path, equal: Path, temperament: Temperament,
          reference_hz: float) -> tuple[VoiceReading, ...]:
    """Every voice's bands and reference pitch from the two temperament renders."""
    voices: list[VoiceReading] = []
    with sf.SoundFile(str(declared)) as bent, sf.SoundFile(str(equal)) as flat:
        for index in sorted({n.voice for n in notes}):
            mine: list[ProbeNote] = [n for n in notes if n.voice == index]
            bands = tuple(band_reading(declared=bent, equal=flat, temperament=temperament,
                                       reference_hz=reference_hz,
                                       notes=[n for n in mine if n.band_low == low])
                          for low in sorted({n.band_low for n in mine}))
            voices.append(VoiceReading(index=index, bands=bands, a4_hz=voice_a4_hz(
                declared=bent, notes=mine, temperament=temperament)))
            logger.info("read voice %d: %d band(s)", index + 1, len(bands))
    return tuple(voices)


def _silent(instrument: str, sounding: list[int]) -> str:
    """The instrument's keys its patch has no sample for, or an empty string."""
    low, high = instrument_compass(instrument)
    parts: list[str] = [f"{a}-{b}" for a, b in ((low, sounding[0] - 1), (sounding[1] + 1, high))
                        if a <= b]
    return (f"  -- {instrument} keys {', '.join(parts)} sound nothing through this patch: silent "
            f"in every render (finding #0420)") if parts else ""


def _report(certificate: Certificate, path: Path, refusals: list[str],
            instruments: tuple[str, ...]) -> None:
    print(f"\n{certificate.consort} -> {path}")
    for voice, keyed in zip(certificate.voices, certificate.key["voices"]):
        print(f"  voice {voice.index + 1} ({keyed['mix']}, sounding compass {keyed['compass']}"
              f"{_silent(instruments[voice.index], keyed['compass'])}): A4 {voice.a4_hz:.2f} Hz")
        for b in voice.bands:
            print(f"    keys {b.low:3d}-{b.low + 11:3d}  slope {b.slope:7.4f} +/- "
                  f"{b.slope_se:.4f}  fit {b.fit_rms_cents:5.2f} cents  ({b.pairs} pairs)")
    print("CERTIFIED" if not refusals else "NOT CERTIFIED:\n  " + "\n  ".join(refusals))


def certify(consort: str, reaper_config: Path | None, layout: str | None = None, certificate_dir: Path = CERTIFICATES_DIR) -> int:
    host = load_reaper_host(reaper_config) if reaper_config else load_reaper_host()
    from mix.consort_layouts import resolve_layout
    count = consort_voice_count(consort, layout=layout)
    layout, _ = resolve_layout(consort, voice_count=count, layout=layout)
    binding, consort_mix = load_consort(consort, voice_count=count, layout=layout)
    if reaper_config is None:
        from composer.build_reaper_pack import CACHE, portable_host
        host = portable_host(host, tuple(mix.name for mix in consort_mix.mixes))
        if certificate_dir == CERTIFICATES_DIR:
            certificate_dir = CACHE / "certificates"
    return certify_host(host, consort, layout, binding, consort_mix, certificate_dir)


def certify_host(host: ReaperHost, consort: str, layout: str | None, binding: FormationBinding,
                 consort_mix: ConsortMix, certificate_dir: Path) -> int:
    from mix.consort_layouts import certificate_owner
    declared: Temperament = rr.host_temperament(host)
    for mix in consort_mix.mixes:   # the tuned copies the key hashes and the probe plays
        rr._voice_prototype(rr._resolve_fx(host.fx_source_for(mix.name, consort)), declared, {})
    key: dict = rr.consort_key(host=host, consort_name=consort, binding=binding,
                               consort_mix=consort_mix, temperament=declared)
    notes: list[ProbeNote] = probe_notes(
        compasses=[(v["compass"][0], v["compass"][1]) for v in key["voices"]],
        passes=PROBE_PASSES)
    out_dir: Path = _ROOT / "output" / "temperament_probe" / certificate_owner(consort, layout)
    out_dir.mkdir(parents=True, exist_ok=True)
    equal: Temperament = Temperament(offsets_cents=(0.0,) * len(declared.offsets_cents), label="Equal probe")
    with TemporaryDirectory(dir=out_dir) as run:
        probe_dir = Path(run)
        for name, temperament in (("declared", declared), ("equal", equal)):
            _render(host=host, consort=consort, consort_mix=consort_mix, probe=probe_midi(notes),
                    temperament=temperament, out_flac=probe_dir / f"{name}.flac")
        try:  # lawcheck: L001 retain the measured signal when the certificate reader rejects it
            readings = _read(notes, probe_dir / "declared.flac", probe_dir / "equal.flac", declared,
                             host.tuning.reference_hz)
        except AssertionError as error:
            for name in ("declared", "equal"):
                (probe_dir / f"{name}.flac").replace(out_dir / f"failed-{name}.flac")
            assert False, f"{error} Probe audio retained in {out_dir}."
    certificate = Certificate(consort=certificate_owner(consort, layout), key=key,
                              passes=PROBE_PASSES, voices=readings)
    refusals: list[str] = certificate_refusals(certificate, declared, host.tuning.reference_hz)
    certificate_dir.mkdir(parents=True, exist_ok=True)
    path = certificate_path(certificate_dir, certificate.consort)
    with TemporaryDirectory(dir=certificate_dir) as stage:
        write_certificate(certificate, Path(stage)).replace(path)
    _report(certificate, path, refusals, binding.instruments)
    return 1 if refusals else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--consort-layout", help="Explicit layout to certify")
    parser.add_argument("--consort", required=True, help="a data/consorts/ stem")
    parser.add_argument("--reaper-config", type=Path, default=None,
                        help="reaper.yaml to render with (defaults to the repo root's)")
    parser.add_argument("--certificate-dir", type=Path, default=CERTIFICATES_DIR)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    return certify(args.consort, args.reaper_config, args.consort_layout, args.certificate_dir)


if __name__ == "__main__":
    sys.exit(main())
