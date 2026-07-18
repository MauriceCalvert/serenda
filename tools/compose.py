"""Compose pieces from a brief YAML, or inline from --genre.

Usage:
    python tools/compose.py briefs/v1_freude_c.yaml [--seed N ...]
        [--out output/v1] [--tempo 96] [--bars N]

    # inline -- no brief file, the fields come from flags:
    python tools/compose.py --genre fortspinnung --home-key C \
        --seed 42 --publish

    # inline vectors (genre_taxonomy.md S4) -- a genre is shorthand for an
    # occasion/form/idiom point; the explicit flags override the preset:
    python tools/compose.py --occasion prelude --form figuration \
        --idiom broken_chord --home-key C --seed 42
    # an omitted --form is inferred from the occasion's default form; an omitted
    # --idiom is seed-drawn from the (occasion, form) legal set.

    # a MINOR home key -- append 'm' (sharps or flats both work):
    python tools/compose.py --genre prelude --home-key Ebm --publish

The brief is EITHER a YAML file (positional) OR an inline --genre (with optional
--home-key / --seed / --total-bars); a minimal genre+home_key+seed triple
resolves fully against the genre file. --home-key takes a MAJOR key as the bare
letter (C, Eb, F#) and a MINOR key with a trailing 'm' (Am, Ebm, F#m); sharp or
flat spellings both resolve. --total-bars sizes the bar-planned genres;
a genre whose length is emergent (fortspinnung's spun tour) self-sizes and IGNORES
it. One piece per seed; with no --seed the brief's own seed is used (42 inline).
Exit code is the total hard-fault count across the batch (0 for --publish).

This module is the thin CLI facade: argument parsing + the brief-source builder.
The per-seed compose orchestration (batch / publish / assembly) lives in the
compose_run.py sibling (finding #0140, M008).
"""

import argparse
import logging
import sys
from pathlib import Path

import yaml

_ROOT: Path = Path(__file__).resolve().parent.parent
_HERE: Path = Path(__file__).resolve().parent
sys.path.insert(0, str(_ROOT / "src"))
sys.path.insert(0, str(_ROOT))  # so `import publisher` resolves for --publish
sys.path.insert(0, str(_HERE))  # so `import compose_run` resolves as a sibling

from common.constants import HUMANISATION_DEFAULT_PROFILE  # noqa: E402
from brief.vector_resolver import resolve_vectors  # noqa: E402
from driver_scoring import GENRES_DIR  # noqa: E402
from theory.harmony_scale import KEY_PC  # noqa: E402  (the accepted key roots)
from compose_run import (  # noqa: E402
    _SeedResult, _run_assembly, _run_batch, _run_publish,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("compose")


def _assert_home_key(key: str) -> None:
    """Reject a malformed --home-key at the entry point, with a message that
    names the rule. The resolver silently tolerates a bad root, so catch it here:
    MAJOR is the bare note (C, Eb, F#), MINOR appends 'm' (Am, Ebm, F#m); 'auto'
    lets the seed draw one. Sharps and flats both resolve (KEY_PC carries both);
    only a non-note root (H, Xb, a bare 'm') is refused."""
    if key == "auto":
        return
    root: str = key[:-1] if (key.endswith("m") and len(key) > 1) else key
    assert root in KEY_PC, (
        f"--home-key {key!r} is not a key. MAJOR = the bare note (C, Eb, F#); "
        f"MINOR = append 'm' (Am, Ebm, F#m). Valid roots: "
        f"{', '.join(sorted(KEY_PC))}"
    )


def _brief_dict_from_args(args: argparse.Namespace) -> dict:
    """The brief to compose: EITHER a YAML file (positional ``brief``) OR an
    inline vector triple built from flags (``--genre`` and/or
    ``--occasion``/``--form``/``--idiom``) -- exactly one source. Both, or
    neither, is ambiguous and fails loud; a YAML that is not a mapping (a list, a
    scalar) is rejected before it reaches the resolver (external data is faulty
    until proven otherwise). Seed is not set here -- the per-seed loop injects
    it, so it stays the single owner of the seed.

    `--genre` is a preset (a named occasion/form/idiom point, genre_taxonomy.md
    S4); the explicit `--occasion/--form/--idiom` flags override the preset's
    triple (last writer wins). An omitted `--form` is inferred from the occasion's
    default and an omitted `--idiom` is seed-drawn, both in the vector resolver."""
    from_file: bool = args.brief is not None
    from_flags: bool = (
        args.genre is not None
        or getattr(args, "occasion", None) is not None
    )
    assert from_file != from_flags, (
        "provide EITHER a brief YAML path OR inline vectors (--genre and/or "
        "--occasion/--form/--idiom, with optional --home-key / --seed / "
        "--total-bars), not both and not neither"
    )
    if from_file:
        assert args.brief.exists(), f"Brief not found: {args.brief}"
        with args.brief.open(encoding="utf-8") as fh:
            loaded: object = yaml.safe_load(fh)
        assert isinstance(loaded, dict), (
            f"brief {args.brief} must be a YAML mapping (genre: ...), "
            f"got {type(loaded).__name__}"
        )
        return loaded
    brief: dict = {}
    for field in ("genre", "occasion", "form", "idiom"):
        value: object = getattr(args, field, None)
        if value is not None:
            brief[field] = value
    if args.home_key is not None:
        _assert_home_key(args.home_key)
        brief["home_key"] = args.home_key
    if getattr(args, "realizer", None) is not None:
        brief["realizer"] = args.realizer      # the figuration engine knob (legacy|vm), D016
    return brief


def _build_parser() -> argparse.ArgumentParser:
    """The CLI parser (split from main for M008: the argument wall is not the
    control flow)."""
    parser = argparse.ArgumentParser(description="Serenda composition driver")
    parser.add_argument(
        "brief", type=Path, nargs="?", default=None,
        help="brief YAML path; omit it and pass --genre to compose inline",
    )
    parser.add_argument(
        "--genre", default=None,
        help="compose inline from this genre preset instead of a brief file "
             "(e.g. fortspinnung, prelude, minuet); a genre is shorthand for an "
             "occasion/form/idiom point. Mutually exclusive with a brief file",
    )
    parser.add_argument(
        "--occasion", default=None,
        help="the Occasion vector (genre_taxonomy.md S3): the piece's title / "
             "function (prelude, minuet, fugue, ...). Use in place of or "
             "alongside --genre; combines with --form/--idiom",
    )
    parser.add_argument(
        "--form", default=None,
        help="the Form vector (the composition_model spine-grammar): imitative, "
             "figuration, periodic, variation. Omit to infer the occasion's "
             "default form; an occasion x form pair outside the legality matrix "
             "throws",
    )
    parser.add_argument(
        "--idiom", default=None,
        help="the Idiom vector (surface manner): broken_chord, chromatic, "
             "walking_bass, fortspinnung, ... . Omit to seed-draw from the "
             "(occasion, form) legal set; an idiom illegal for the form throws",
    )
    parser.add_argument(
        "--home-key", "--home", dest="home_key", default=None, metavar="KEY",
        help="home key for --genre. MAJOR = the bare letter (C, Eb, F#); "
             "MINOR = append 'm' (Am, Ebm, F#m). Sharps or flats both work. "
             "Default: seed-drawn from the affect's key set",
    )
    parser.add_argument("--seed", type=int, action="append", default=None)
    parser.add_argument("--out", type=Path, default=Path("output") / "v1")
    parser.add_argument(
        "--realizer", choices=("legacy", "vm"), default=None,
        help="figuration engine (device_schedule genres): 'vm' = the mined-grammar realizer "
             "(src/realizer/); default legacy. Overrides the genre YAML `realizer:`.",
    )
    parser.add_argument(
        "--tempo", type=int, default=None,
        help="override playback tempo (BPM); default uses the genre's tempo",
    )
    parser.add_argument(
        "--bars", "--total-bars", dest="bars", type=int, default=None,
        help="total bars for the bar-planned genres (default: the genre's "
             "seed-drawn length); a genre whose length is emergent "
             "(fortspinnung's spun tour) self-sizes and IGNORES this",
    )
    parser.add_argument(
        "--workers", type=int, default=0,
        help="parallel compose workers (0 = one per seed, capped at cpu count)",
    )
    parser.add_argument(
        "--humanise", type=str, default=HUMANISATION_DEFAULT_PROFILE,
        metavar="INSTRUMENT/STYLE",
        help="humanisation profile for the rendered .mid "
             f"(default {HUMANISATION_DEFAULT_PROFILE}); the .note stays "
             "mechanical",
    )
    parser.add_argument(
        "--mechanical", action="store_true",
        help="render a mechanical .mid (disable the default humanisation)",
    )
    parser.add_argument(
        "--target", type=str, default=None, metavar="NAME",
        help="render-engine target (data/humanisation/targets/<name>.yaml): maps "
             "the performance dynamics/articulation into a sampler's MIDI dialect "
             "-- e.g. 'vpo' puts the dynamic curve on CC1 for Virtual Playing "
             "Orchestra (its sfz de-emphasises velocity). Default: none "
             "(velocity-only -- right for the plucked harpsichord path, but VPO / "
             "SINE sustained instruments need their cc target or they render one "
             "flat dynamic)",
    )
    parser.add_argument(
        "--publish", action="store_true",
        help="publish each seed to publish/NNN_Title_Key_Mode_Ensemble/ (bundle: "
             ".note, .mid, .flac Werckmeister-III/415, .pdf, resolved .brief, "
             "trace); the .ly is compiled but not kept",
    )
    parser.add_argument(
        "--index", type=int, default=None, metavar="N",
        help="publish into this exact NNN_ slot (default: the next free index); "
             "refuses to overwrite an existing bundle. Only affects --publish, and "
             "single-seed (each seed needs its own slot)",
    )
    parser.add_argument(
        "--reverb", action=argparse.BooleanOptionalAction, default=True,
        help="render the published .flac through the shared convolution room "
             "(docs/Tier5_Guides/reverb_setup.md); --no-reverb publishes a dry "
             "render. Default on; only affects a --publish render",
    )
    parser.add_argument(
        "--pdf", action=argparse.BooleanOptionalAction, default=True,
        help="compile the engraved .ly to a LilyPond .pdf (default on; "
             "--no-pdf skips it). Needs LilyPond installed; a no-op unless "
             "notation is engraved (--annotate or SERENDA_NOTATION=1)",
    )
    parser.add_argument(
        "--annotate", action=argparse.BooleanOptionalAction, default=True,
        help="engrave the piece SELF-DESCRIBING (annotation.md): the tonal/rhetorical "
             "marks and the per-voice device/passage analysis spans "
             "(subject/answer/stretto/inversion/episode) under the staves in the .ly. "
             "Forces notation on. Default ON; --no-annotate engraves a clean urtext "
             "score. The header dashboard is never engraved -- it duplicates the .trace",
    )
    return parser


def main() -> int:
    args = _build_parser().parse_args()
    humanise: str | None = None if args.mechanical else args.humanise

    brief_dict: dict = _brief_dict_from_args(args)

    seeds: list[int] = args.seed if args.seed else [int(brief_dict.get("seed", 42))]

    # An assembly occasion (suite / partita) is a container of movements, not a
    # single piece: route it to the suite composer (genre_taxonomy.md Phase 5). The
    # vector resolver reports the Form; a `--publish` suite is out of scope for now.
    vectors = resolve_vectors(
        brief={**brief_dict, "seed": seeds[0]}, genres_dir=GENRES_DIR,
    )
    if vectors.form == "assembly":
        assert not args.publish, (
            "--publish is not yet supported for an assembly (suite/partita); "
            "compose the movements without --publish"
        )
        return _run_assembly(
            occasion=vectors.occasion, brief_dict=brief_dict, seeds=seeds,
            args=args, humanise=humanise,
        )

    if args.publish:
        return _run_publish(brief_dict=brief_dict, seeds=seeds, args=args)
    results: list[_SeedResult] = _run_batch(
        brief_dict=brief_dict, seeds=seeds, args=args, humanise=humanise,
    )

    dashboard: list[str] = [
        "seed  bars  notes  errors  warns  smooth  stepw0  stepw1  "
        "mean_iv  harm_q  key_corr",
    ]
    for r in results:
        dashboard.append(r.row)
        if r.ok:
            _logger.info(
                "seed %d: %d bars, %d notes, %d error(s), %d warning(s) -> %s",
                r.seed, r.bars, r.notes, r.errors, r.warnings, r.note_path,
            )
        else:
            _logger.warning("seed %d: %s", r.seed, r.row)
    total_faults: int = sum(r.errors for r in results)
    summary: str = "\n".join(dashboard) + "\n"
    print(summary, file=sys.stdout)   # deliberate CLI stdout (L016-exempt)
    if args.out is not None:
        (args.out / "batch_summary.txt").write_text(summary, encoding="ascii")
    return total_faults


if __name__ == "__main__":
    sys.exit(main())
