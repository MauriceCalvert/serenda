"""Render a Fortspinnung prelude audition batch to a .mid.

Usage:
    python tools/prelude_audition.py --out D:\\Downloads\\s2_prelude_odd.mid
        [--mode production|repro]

``production`` (default) ships the odd-note "pure Bach" selection with the
INVENTION solo-and-answer opening (operator ruling 2026-07-02): the soprano
states the head alone for ``--solo-chords`` chords, then the low voice enters as
the voice-led answer and the running role trades every ``--chords-per-lead``
chords (the carrier-swap dialogue). Pass ``--chords-per-lead 0`` for the static
broken-bass texture instead. ``repro`` reproduces the original probe's
s1_low.mid byte-for-byte (the port-fidelity anchor). ``planner`` renders the
PLANNED preludes (docs/Tier3_Design/prelude_planner_design.md): generated gated
heads (--notes), each head's own journey, the wheel bent at the seams, the
doorstep lock and the single PAC, the intensity arch. ``full`` composes one
full-length prelude in ``--home`` with the per-section texture map (finding
#0120 Tier 1); it ignores --chords-per-lead/--bass/--follower -- the map owns
the textures. The operator judges by ear.
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from figuration.fortspinnung.audition import (  # noqa: E402
    PRODUCTION_BASS,
    PRODUCTION_CHORDS_PER_LEAD,
    PRODUCTION_ENGINE,
    PRODUCTION_FOLLOWER,
    PRODUCTION_REPEATS,
    PRODUCTION_SOLO_CHORDS,
    REPRO_ALLOWED,
    batch_midi_bytes,
    production_allowed,
)
from figuration.fortspinnung.audition import events_to_midi_bytes  # noqa: E402
from figuration.fortspinnung.engine_library import engine_names  # noqa: E402
from figuration.fortspinnung.forms_load import form_names, load_form  # noqa: E402
from figuration.fortspinnung.full_prelude import compose_full_prelude  # noqa: E402
from figuration.fortspinnung.keys import key_from_name  # noqa: E402
from figuration.fortspinnung.planner_audition import planned_batch_bytes  # noqa: E402
from repetition_cli import warn_repetition  # noqa: E402  (sibling tool)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("prelude_audition")


def _render(out: str, data: bytes) -> None:
    """Write the rendered .mid, then run the pre-audition repetition gate on it
    (operator ruling 2026-07-04): every render to Downloads is gated, and a
    literal loop is surfaced as a WARNING before the ear is spent on it."""
    Path(out).write_bytes(data)
    warn_repetition(path=Path(out))


def _render_full(args: argparse.Namespace) -> None:
    """The ``full`` mode: one full-length prelude in ``--home`` under ``--form``
    (forms.yaml) -- the grand descending-fifths tour, one PAC, each leg its own
    texture (the operator-approved #0120 Tier-1 map: conversation -> stillness
    -> quicker conversation -> drive -> liquidated lock), the register climbing
    to the directed climax at the dominant. ``--form evolved`` additionally
    rides the magnitude-respecting slot figure on the static legs (Phase 2)."""
    events, plan, head, end = compose_full_prelude(
        home=key_from_name(args.home), notes=args.notes, repeats=args.repeats,
        solo_chords=args.solo_chords, form=load_form(args.form))
    _render(args.out, events_to_midi_bytes(events))
    _logger.info("wrote a full prelude to %s (home=%s, form=%s, head=%s, %d chords, "
                 "~%.1f whole notes, repeats=%d)", args.out, args.home, args.form,
                 head.name, len(plan), float(end), args.repeats)


def _build_parser() -> argparse.ArgumentParser:
    """The CLI argument parser (factored out of main to keep it within M008)."""
    parser = argparse.ArgumentParser(description="Render a Fortspinnung prelude audition batch.")
    parser.add_argument("--out", required=True, help="output .mid path")
    parser.add_argument("--mode", choices=("production", "repro", "planner", "full"), default="production")
    parser.add_argument("--home", default="C", metavar="KEY",
                        help="full mode: the home key (sharp notation, e.g. C, F#, Am)")
    parser.add_argument("--form", choices=form_names(), default="grand",
                        help="full mode: the prelude recipe (forms.yaml). 'grand' is the "
                             "shipped tour+texture map; 'evolved' rides the magnitude "
                             "slot figure on the static legs (Phase 2 knob ii)")
    parser.add_argument("--notes", type=int, default=5, metavar="N",
                        help="planner/full mode: head length in notes (the generated "
                             "5^(N-1) space is gated per key, section 10)")
    parser.add_argument("--bass", choices=("held", "sparse", "broken", "running"),
                        default=PRODUCTION_BASS,
                        help="static bass intensity, used only with --chords-per-lead 0 "
                             "(repro forces held)")
    parser.add_argument("--chords-per-lead", type=int, default=PRODUCTION_CHORDS_PER_LEAD, metavar="N",
                        help="carrier-swap dialogue: the lead runs ~N chords before handing off "
                             "(counted in chords so the swap lands mid-bar). 0 = the static "
                             "broken-bass texture instead (repro forces static)")
    parser.add_argument("--follower", choices=("held", "sparse"), default=PRODUCTION_FOLLOWER,
                        help="dialogue follower intensity (never broken)")
    parser.add_argument("--engine", choices=engine_names(), default=PRODUCTION_ENGINE,
                        help="harmonic engine (engines.yaml; repro forces descending_fifths)")
    parser.add_argument("--solo-chords", type=int, default=PRODUCTION_SOLO_CHORDS, metavar="N",
                        help="second voice tacet for the first N chords -- the invention solo "
                             "opening; then the low voice enters as the answer (repro forces 0)")
    parser.add_argument("--repeats", type=int, default=PRODUCTION_REPEATS, metavar="N",
                        help="spin the engine circle N times per prelude before its cadence "
                             "(more spin, fewer cadences; repro forces 1)")
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    if args.mode == "full":
        _render_full(args)
        return
    if args.mode == "planner":
        cpl = None if args.chords_per_lead == 0 else args.chords_per_lead
        data = planned_batch_bytes(notes=args.notes, repeats=args.repeats,
                                   solo_chords=args.solo_chords, chords_per_lead=cpl)
        _render(args.out, data)
        _logger.info("wrote %d bytes to %s (mode=planner, notes=%d, solo_chords=%d, "
                     "repeats=%d, chords_per_lead=%s)", len(data), args.out,
                     args.notes, args.solo_chords, args.repeats, cpl)
        return
    repro = args.mode == "repro"
    # repro reproduces the S1 held-bass golden byte-for-byte; production ships the
    # invention solo-and-answer opening over the carrier-swap dialogue (operator
    # ruling 2026-07-02). --chords-per-lead 0 selects the static broken bass.
    allowed = REPRO_ALLOWED if repro else production_allowed()
    bass_intensity = "held" if repro else args.bass
    cpl = None if (repro or args.chords_per_lead == 0) else args.chords_per_lead
    engine = "descending_fifths" if repro else args.engine
    solo = 0 if repro else args.solo_chords
    repeats = 1 if repro else args.repeats
    data: bytes = batch_midi_bytes(
        allowed_notes=allowed, bass_intensity=bass_intensity,
        chords_per_lead=cpl, follower=args.follower,
        engine_name=engine, solo_chords=solo, repeats=repeats,
    )
    _render(args.out, data)
    texture = f"dialogue chords_per_lead={cpl} follower={args.follower}" if cpl else f"bass={bass_intensity}"
    _logger.info("wrote %d bytes to %s (mode=%s, engine=%s, solo_chords=%d, repeats=%d, %s)",
                 len(data), args.out, args.mode, engine, solo, repeats, texture)


if __name__ == "__main__":
    main()
