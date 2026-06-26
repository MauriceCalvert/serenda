"""Generate a REAPER project from a configured track template + a multitrack
MIDI, and render it to WAV headless (perf-render P6 Reaper manifest).

The one thing that cannot be synthesised is the instrument's plugin state (which
SINE / BFO patch, Mono/Switch, CC mapping): that lives as an opaque base64 chunk
in a saved REAPER track. So you configure ONE track exactly how you want it, save
it as a track template, and this tool clones it across the piece's voices -- one
voice per track on its own clean MIDI channel (no channel remapping by hand) --
then renders via `reaper.exe -renderproject`, which renders and exits on its own.

    # render an existing multitrack .mid through your configured flute track:
    python tools/reaper_render.py --template flute.RTrackTemplate \
        --mid output/.../sinfonia_C_42.mid --out mix.wav

    # or compose first, then render:
    python tools/reaper_render.py --template flute.RTrackTemplate \
        --genre sinfonia --target berlin_free_orchestra --seed 42 --key C \
        --out mix.wav

Pass --no-render to only write the .rpp (inspect it before rendering). The
REAPER path defaults to the standard Windows install; override with --reaper.

Format basis: REAPER 7 .rpp / track-template text format and the `-renderproject`
CLI (verified 2026-06-26).
"""
import argparse
import logging
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import mido

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

logger: logging.Logger = logging.getLogger("reaper_render")

_DEFAULT_REAPER: str = r"C:\Program Files\REAPER (x64)\reaper.exe"
_RENDER_TAIL_MS: int = 1500       # padding added to the project length, seconds
_DEFAULT_TEMPO_BPM: float = 120.0


# ---------------------------------------------------------------------------
# Minimal .rpp / track-template text tree (whitespace-tolerant, like REAPER's).
# A node opens with `<TOKEN ...`, holds leaf lines (str) and child nodes, and
# closes with a `>`. Base64 chunk lines are ordinary leaf content and round-trip
# verbatim, so a copied <FXCHAIN> keeps the plugin state byte-for-byte.
# ---------------------------------------------------------------------------


@dataclass
class Node:
    header: str
    children: list = field(default_factory=list)   # list[str | Node]
    close: str = ">"


def parse_rpp(text: str) -> list[Node]:
    """Parse REAPER project / track-template text into top-level nodes."""
    roots: list[Node] = []
    stack: list[Node] = []
    for raw in text.split("\n"):
        line: str = raw.rstrip("\r")
        stripped: str = line.strip()
        if stripped.startswith("<"):
            node: Node = Node(header=line)
            if stack:
                stack[-1].children.append(node)
            else:
                roots.append(node)
            stack.append(node)
        elif stripped == ">":
            assert stack, "unbalanced '>' in REAPER text; the file is malformed"
            stack.pop().close = line
        elif stack:
            stack[-1].children.append(line)
        # a stray leaf line before any block (rare) is ignored
    assert not stack, "unbalanced block in REAPER text; a '>' is missing"
    return roots


def serialize(node: Node) -> list[str]:
    out: list[str] = [node.header]
    for child in node.children:
        if isinstance(child, Node):
            out.extend(serialize(child))
        else:
            out.append(child)
    out.append(node.close)
    return out


def _child_nodes(node: Node, token: str) -> list[Node]:
    prefix: str = f"<{token}"
    return [c for c in node.children
            if isinstance(c, Node) and c.header.strip().startswith(prefix)]


def _strip_leaf_lines(node: Node, prefix: str) -> None:
    """Recursively drop leaf lines starting with `prefix` (e.g. the per-instance
    FXID, so a cloned track gets a fresh one assigned on load)."""
    kept: list = []
    for child in node.children:
        if isinstance(child, Node):
            _strip_leaf_lines(child, prefix)
            kept.append(child)
        elif not child.strip().startswith(prefix):
            kept.append(child)
    node.children = kept


def _clone(node: Node) -> Node:
    return Node(
        header=node.header,
        children=[_clone(c) if isinstance(c, Node) else c for c in node.children],
        close=node.close,
    )


# ---------------------------------------------------------------------------
# MIDI -> REAPER in-project event lines
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _VoiceMidi:
    event_lines: list[str]
    end_ticks: int


def _voice_event_lines(track: "mido.MidiTrack") -> _VoiceMidi:
    """One voice's REAPER `<SOURCE MIDI>` event lines, on the voice's OWN MIDI
    channel (the source channel nibble is kept). Cloned instrument instances do
    not separate same-channel streams cleanly, so each voice stays on its own
    channel (voice 1/2/3 -> ch 1/2/3). Deltas are carried across any skipped meta
    event so timing never drifts."""
    lines: list[str] = []
    pending: int = 0
    end_ticks: int = 0
    for msg in track:
        end_ticks += msg.time
        delta: int = msg.time + pending
        channel: int = getattr(msg, "channel", 0)
        emitted: bool = True
        if msg.type == "note_on" and msg.velocity > 0:
            lines.append(f"E {delta} {0x90 | channel:02x} {msg.note:02x} {msg.velocity:02x}")
        elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
            lines.append(f"E {delta} {0x80 | channel:02x} {msg.note:02x} 00")
        elif msg.type == "control_change":
            lines.append(f"E {delta} {0xb0 | channel:02x} {msg.control:02x} {msg.value:02x}")
        elif msg.type == "program_change":
            lines.append(f"E {delta} {0xc0 | channel:02x} {msg.program:02x}")
        else:
            emitted = False
        pending = 0 if emitted else delta
    lines.append("E 0 b0 7b 00")   # all-notes-off, REAPER's conventional tail
    return _VoiceMidi(event_lines=lines, end_ticks=end_ticks)


def _tempo_bpm(mid: "mido.MidiFile") -> float:
    for track in mid.tracks:
        for msg in track:
            if msg.type == "set_tempo":
                return float(mido.tempo2bpm(msg.tempo))
    return _DEFAULT_TEMPO_BPM


def _voice_tracks(mid: "mido.MidiFile") -> list["mido.MidiTrack"]:
    """The voice tracks: every track that actually sounds notes (skips the
    tempo/meta track), in file order = voice order."""
    return [t for t in mid.tracks
            if any(m.type == "note_on" for m in t)]


# ---------------------------------------------------------------------------
# Project assembly
# ---------------------------------------------------------------------------


def _midi_item_node(voice: _VoiceMidi, ppq: int, length_s: float,
                    name: str) -> Node:
    source: Node = Node(header="    <SOURCE MIDI",
                        children=[f"      HASDATA 1 {ppq} QN",
                                  *(f"      {ln}" for ln in voice.event_lines)],
                        close="    >")
    return Node(
        header="  <ITEM",
        children=[
            "    POSITION 0",
            f"    LENGTH {length_s:.6f}",
            "    LOOP 0",
            f'    NAME "{name}"',
            source,
        ],
        close="  >")


def _voice_track_node(prototype: Node, voice: _VoiceMidi, ppq: int,
                      length_s: float, name: str) -> Node:
    """A cloned instrument track carrying one voice: the prototype's FX chain
    and settings, its track GUID and FXID dropped (fresh per instance, so the
    clones never collide), existing items removed, and this voice's MIDI item
    appended after the FX chain."""
    track: Node = _clone(prototype)
    track.header = "<TRACK"   # drop the prototype's track GUID; REAPER reassigns
    _strip_leaf_lines(track, "FXID")
    track.children = [c for c in track.children
                      if not (isinstance(c, Node)
                              and c.header.strip().startswith("<ITEM"))]
    # keep/replace the track name
    track.children = [c for c in track.children
                      if not (isinstance(c, str) and c.strip().startswith("NAME"))]
    track.children.insert(0, f'    NAME "{name}"')
    track.children.append(_midi_item_node(voice, ppq, length_s, name))
    return track


def _find_project(nodes: list[Node]) -> Node | None:
    for node in nodes:
        if node.header.strip().startswith("<REAPER_PROJECT"):
            return node
    return None


def _set_render_file(project: Node, out_wav: Path) -> None:
    """Point the base project's render output at `out_wav`, preserving every
    other render setting (format, bounds, tail) exactly as the user saved them
    -- so REAPER recognises them and renders the way the source project does."""
    for i, child in enumerate(project.children):
        if isinstance(child, str) and child.strip().startswith("RENDER_FILE"):
            indent: str = child[:len(child) - len(child.lstrip())]
            project.children[i] = f'{indent}RENDER_FILE "{out_wav}"'
            return
    project.children.insert(0, f'  RENDER_FILE "{out_wav}"')


def _fresh_header(bpm: float, out_wav: Path) -> list[str]:
    """A minimal project header with REAPER-7-correct render tokens, for the case
    where the template is a bare track template with no project settings."""
    return [
        '<REAPER_PROJECT 0.1 "7.75/win64" 1700000000 0',
        f"  TEMPO {bpm:g} 4 4",
        "  SAMPLERATE 44100 0 0",
        f'  RENDER_FILE "{out_wav}"',
        '  RENDER_PATTERN ""',
        "  RENDER_FMT 0 2 0",
        "  RENDER_RANGE 1 0 0 0 1000",
        "  RENDER_RESAMPLE 3 0 1",
        "  RENDER_DITHER 0",
        "  <RENDER_CFG",
        "    ZXZhdxgAAQ==",
        "  >",
    ]


def build_project(base_nodes: list[Node], mid: "mido.MidiFile",
                  out_wav: Path, only_voice: int | None) -> str:
    """Generate the render-ready project. If the template is a full project, it
    is reused verbatim with its track(s) swapped for the piece's voices and its
    render output repointed (so its real render settings carry over); a bare
    track template falls back to a fresh, correctly-tokened header."""
    prototype: Node | None = _find_first_track(base_nodes)
    assert prototype is not None, "the template/project has no <TRACK> block"
    voices: list["mido.MidiTrack"] = _voice_tracks(mid)
    assert voices, "the MIDI has no sounding voices to render"
    bpm: float = _tempo_bpm(mid)
    ppq: int = mid.ticks_per_beat
    voice_midis: list[_VoiceMidi] = [_voice_event_lines(t) for t in voices]
    end_ticks: int = max(v.end_ticks for v in voice_midis)
    length_s: float = end_ticks / ppq * (60.0 / bpm) + _RENDER_TAIL_MS / 1000.0

    indices: list[int] = (
        list(range(len(voice_midis))) if only_voice is None
        else [only_voice - 1]
    )
    assert all(0 <= i < len(voice_midis) for i in indices), (
        f"--voice {only_voice} out of range; the piece has "
        f"{len(voice_midis)} voices (1..{len(voice_midis)})"
    )
    track_nodes: list[Node] = [
        _voice_track_node(prototype=prototype, voice=voice_midis[i], ppq=ppq,
                          length_s=length_s, name=f"Voice {i + 1}")
        for i in indices
    ]

    project: Node | None = _find_project(base_nodes)
    if project is not None:
        project.children = [
            c for c in project.children
            if not (isinstance(c, Node) and c.header.strip().startswith("<TRACK"))
        ]
        project.children.extend(track_nodes)
        _set_render_file(project=project, out_wav=out_wav)
        return "\n".join([*serialize(project), ""])

    lines: list[str] = _fresh_header(bpm=bpm, out_wav=out_wav)
    for node in track_nodes:
        lines.extend(serialize(node))
    return "\n".join([*lines, ">", ""])


def _find_first_track(nodes: list[Node]) -> Node | None:
    """The first `<TRACK>` block anywhere in the tree -- so a saved track
    template (TRACK at top level) and a full project (TRACK nested under
    REAPER_PROJECT) both work as the prototype source."""
    for node in nodes:
        if node.header.strip().startswith("<TRACK"):
            return node
        nested: Node | None = _find_first_track(
            [c for c in node.children if isinstance(c, Node)])
        if nested is not None:
            return nested
    return None


def _compose_mid(args: argparse.Namespace) -> Path:
    from driver import compose
    from humanisation.target import load_target
    target = load_target(args.target) if args.target else None
    out_dir: Path = args.out.parent / f"_compose_{args.genre}_{args.target}"
    brief: dict = {"genre": args.genre, "affect": args.affect,
                   "home_key": args.key, "tension_curve": "arch",
                   "seed": args.seed}
    result = compose(brief_dict=brief, output_dir=out_dir, trace=False,
                     target=target)
    assert result.mid_path is not None, "compose produced no .mid"
    return result.mid_path


def main() -> None:
    parser = argparse.ArgumentParser(description="REAPER project + headless render")
    parser.add_argument("--template", type=Path, required=True,
                        help="saved REAPER track template (.RTrackTemplate)")
    parser.add_argument("--mid", type=Path, help="multitrack MIDI to render")
    parser.add_argument("--genre", type=str, help="compose this genre instead")
    parser.add_argument("--target", type=str, help="render target descriptor")
    parser.add_argument("--affect", type=str, default="Freude")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--key", type=str, default="C")
    parser.add_argument("--out", type=Path, required=True, help="output .wav")
    parser.add_argument("--voice", type=int, default=None,
                        help="render only this 1-based voice (default: all)")
    parser.add_argument("--reaper", type=Path, default=Path(_DEFAULT_REAPER))
    parser.add_argument("--no-render", action="store_true",
                        help="write the .rpp only; do not invoke REAPER")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    assert args.mid or args.genre, "give --mid or --genre to render"
    assert args.template.exists(), (
        f"template/project not found: {args.template}. Save a REAPER project (or "
        f"track template) with one configured instrument track and pass it here."
    )
    mid_path: Path = args.mid if args.mid else _compose_mid(args)
    out_wav: Path = args.out.resolve()
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    base_nodes: list[Node] = parse_rpp(args.template.read_text(encoding="utf-8"))
    mid = mido.MidiFile(str(mid_path))
    project: str = build_project(
        base_nodes=base_nodes, mid=mid, out_wav=out_wav, only_voice=args.voice)
    rpp_path: Path = out_wav.with_suffix(".rpp")
    rpp_path.write_text(project, encoding="utf-8")
    rendered: int = 1 if args.voice is not None else len(_voice_tracks(mid))
    logger.info("wrote project %s (%d track(s))", rpp_path, rendered)

    if args.no_render:
        logger.info("--no-render: skipping REAPER; inspect %s", rpp_path)
        return
    assert args.reaper.exists(), (
        f"REAPER not found at {args.reaper}; pass --reaper with the right path"
    )
    cmd: list[str] = [str(args.reaper), "-newinst", "-nosplash",
                      "-renderproject", str(rpp_path)]
    logger.info("rendering: %s", " ".join(cmd))
    completed = subprocess.run(cmd, check=False)
    assert completed.returncode == 0, (
        f"REAPER exited {completed.returncode}; the render may have failed"
    )
    assert out_wav.exists(), (
        f"REAPER returned 0 but {out_wav} is missing; check the project's render "
        f"settings / that the SINE plugin is installed"
    )
    logger.info("rendered %s", out_wav)


if __name__ == "__main__":
    main()
