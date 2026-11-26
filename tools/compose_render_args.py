"""Register the render / publish / notation CLI flags on the compose parser.

Split from compose.py's argument wall (finding #0168, M008): these nine flags
form one cohesive group that lives PAST the composed .note -- how a piece is
humanised (--humanise / --mechanical), published (--publish / --index / --video),
rendered to audio (--render / --reverb) and engraved (--pdf / --annotate). They
carry no control flow, so they sit apart from compose.py's brief-source and
genre-vector flags. The registrar mutates the parser in place and returns None;
it is called last in _build_parser, so these flags close the --help listing.

A tenth, `--target`, was retired 2026-09-29: each voice's MIDI dialect is its consort
mix's. It stays registered, hidden, only to refuse with the fix (tools/retired_target.py).
"""

import argparse

from common.formation_binding import default_humanise_profile
from retired_target import add_retired_target


def add_render_publish_args(parser: argparse.ArgumentParser) -> None:
    """Add the render/publish/notation flags to `parser` in place (the M008 split
    of compose._build_parser)."""
    humanise: str = default_humanise_profile()
    parser.add_argument(
        "--humanise", type=str, default=humanise,
        metavar="INSTRUMENT/STYLE",
        help="humanisation profile for the rendered .mid "
             f"(default {humanise}, built from the default binding's rows). With a "
             "consort only its STYLE is read -- each part is humanised as its "
             "consort row's profile; with none an explicit INSTRUMENT/STYLE is "
             "taken verbatim and a bare STYLE takes the default binding's rows; "
             "the .note stays mechanical",
    )
    parser.add_argument(
        "--mechanical", action="store_true",
        help="render a mechanical .mid (disable the default humanisation)",
    )
    add_retired_target(parser)
    parser.add_argument(
        "--publish", action="store_true",
        help="publish each seed to publish/NNN_Title_Key_Mode_Consort/ (bundle: "
             ".note, .mid, .flac Werckmeister-III/415, .pdf, resolved .brief, "
             "trace); the .ly is compiled but not kept",
    )
    parser.add_argument(
        "--video", action=argparse.BooleanOptionalAction, default=None,
        help="with --publish: also bundle <stem>.mp4, the engraved score scrolling under a "
             "cursor synced to the .flac, letterboxed (publisher/score_video.py, the vendored "
             "ly2video). On by default when publishing; use --no-video to omit it. A video failure refuses the publish",
    )
    parser.add_argument(
        "--index", type=int, default=None, metavar="N",
        help="publish into this exact NNN_ slot (default: the next free index); "
             "refuses to overwrite an existing bundle. Only affects --publish, and "
             "single-seed (each seed needs its own slot)",
    )
    parser.add_argument(
        "--render", action="store_true",
        help="render each composed seed's .human.mid to <stem>.flac beside its .note, "
             "through the piece's consort (tools/reaper_render.py: Werckmeister-III/415, "
             "LUFS-I normalised; the REAPER .rpp is removed). Renders one seed at a time "
             "after the batch (REAPER is single-instance). Refused beside --publish (it "
             "renders already) or --mechanical (no .human.mid). An assembly renders all its movements to one FLAC with --out.",
    )
    parser.add_argument(
        "--reverb", action=argparse.BooleanOptionalAction, default=True,
        help="render the .flac through the shared convolution room "
             "(docs/Tier5_Guides/reverb_setup.md); --no-reverb renders dry. Default on; "
             "only affects a --publish or --render render",
    )
    parser.add_argument(
        "--pdf", action=argparse.BooleanOptionalAction, default=True,
        help="compile the engraved .ly to a LilyPond .pdf (default on; "
             "--no-pdf skips it). Needs LilyPond installed; a no-op unless "
             "notation is engraved (--annotate or SERENDA_NOTATION=1)",
    )
    parser.add_argument(
        "--annotate", action=argparse.BooleanOptionalAction, default=None,
        help="engrave the piece SELF-DESCRIBING (annotation.md): the tonal/rhetorical "
             "marks and the per-voice device/passage analysis spans "
             "(subject/answer/stretto/inversion/episode) under the staves in the .ly. "
             "Forces notation on. Default depends on the mode: ON for a plain compose "
             "(a self-describing score), OFF for --publish (a clean urtext publication); "
             "--annotate / --no-annotate override either. The header dashboard is never "
             "engraved -- it duplicates the .trace",
    )
