"""Generate a REAPER project from a configured track template + a multitrack
MIDI, and render it to WAV headless (perf-render P6 Reaper manifest).

The one thing that cannot be synthesised is the instrument's plugin state (which
SINE / BFO patch, Mono/Switch, CC mapping): that lives as an opaque base64 chunk
in a saved REAPER track. So you configure ONE track exactly how you want it, save
it as a track template, and this tool clones it across the piece's voices -- one
voice per track on its own clean MIDI channel (no channel remapping by hand) --
then renders via `reaper.exe -renderproject`, which renders and exits on its own.

    # render an existing multitrack .mid through your configured recorder track:
    python tools/reaper_render.py --template recorder.RTrackTemplate \
        --mid output/.../invention_C_42.mid --out mix.wav

    # or compose first, then render:
    python tools/reaper_render.py --template recorder.RTrackTemplate \
        --genre invention --ensemble baroque_recorder_duo --target vcsl_recorder \
        --seed 42 --key C --out mix.wav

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


# L022-exempt: a parse tree is built incrementally (children appended while
# parse_rpp walks the file); the nodes never cross a call boundary mutably.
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


# MIDI CC 7 = channel volume: the mix-LEVEL ride the compose layer wrote (the
# duck). For the REAPER host it is realised as an exact track <VOLENV> instead
# (render_mix spec section 5.2), so it is STRIPPED from the emitted MIDI here and
# captured as `level_points` -- writing both would double the duck.
_LEVEL_CC: int = 7


@dataclass(frozen=True)
class _VoiceMidi:
    event_lines: list[str]
    end_ticks: int
    level_points: list[tuple[int, int]]   # (abs_tick, CC7 value 0..127) -> VOLENV


# MIDI message kind -> (status nibble, data-byte formatter): the declarative
# serialisation table (A001). A velocity-0 note_on is normalised to note_off
# before lookup; unlisted kinds (meta events) are skipped with their delta
# carried forward.
_EVENT_STATUS: dict[str, int] = {
    "note_on": 0x90, "note_off": 0x80,
    "control_change": 0xb0, "program_change": 0xc0,
}
_EVENT_DATA: dict[str, "Callable[[mido.Message], str]"] = {
    "note_on":        lambda m: f"{m.note:02x} {m.velocity:02x}",
    "note_off":       lambda m: f"{m.note:02x} 00",
    "control_change": lambda m: f"{m.control:02x} {m.value:02x}",
    "program_change": lambda m: f"{m.program:02x}",
}


def _event_line(msg: "mido.Message", delta: int, channel: int) -> str | None:
    """One REAPER `E` line for *msg*, or None for an unserialised kind."""
    kind: str = msg.type
    if kind == "note_on" and msg.velocity == 0:
        kind = "note_off"
    if kind not in _EVENT_STATUS:
        return None
    return f"E {delta} {_EVENT_STATUS[kind] | channel:02x} {_EVENT_DATA[kind](msg)}"


def _voice_event_lines(track: "mido.MidiTrack") -> _VoiceMidi:
    """One voice's REAPER `<SOURCE MIDI>` event lines, on the voice's OWN MIDI
    channel (the source channel nibble is kept). Cloned instrument instances do
    not separate same-channel streams cleanly, so each voice stays on its own
    channel (voice 1/2/3 -> ch 1/2/3). Deltas are carried across any skipped meta
    event so timing never drifts. CC7 (the mix-level ride) is stripped and returned
    as `level_points` -- the REAPER host realises it as a track <VOLENV> (section
    5.2), so leaving it in the MIDI would double the duck."""
    lines: list[str] = []
    level_points: list[tuple[int, int]] = []
    pending: int = 0
    end_ticks: int = 0
    abs_tick: int = 0
    for msg in track:
        end_ticks += msg.time
        abs_tick += msg.time
        delta: int = msg.time + pending
        channel: int = getattr(msg, "channel", 0)
        line: str | None = None
        if msg.type == "control_change" and msg.control == _LEVEL_CC:
            level_points.append((abs_tick, msg.value))  # stripped: <VOLENV>
        else:
            line = _event_line(msg, delta, channel)
        if line is not None:
            lines.append(line)
        pending = 0 if line is not None else delta
    lines.append("E 0 b0 7b 00")   # all-notes-off, REAPER's conventional tail
    return _VoiceMidi(
        event_lines=lines, end_ticks=end_ticks, level_points=level_points)


def _volenv_node(level_points: list[tuple[int, int]], ppq: int,
                 bpm: float) -> Node | None:
    """A track volume-automation envelope (<VOLENV>) from the stripped CC7 level
    ride (spec section 5.2): each CC7 value 0..127 maps to a linear gain point
    `(time_s, value/127)`. Exact and visible, and outside the loudness contest (it
    is the mixer's level, not the player's CC). Returns None when the voice carried
    no ride (the lead, or an M2 render -- then the track keeps its prototype's
    volume)."""
    if not level_points:
        return None
    sec_per_tick: float = (60.0 / bpm) / ppq
    pts: list[str] = []
    for tick, value in level_points:
        time_s: float = tick * sec_per_tick
        gain: float = value / 127.0
        pts.append(f"    PT {time_s:.6f} {gain:.6f} 0")
    return Node(
        header="  <VOLENV",
        children=["    ACT 1 -1", "    VIS 1 1 1", "    LANEHEIGHT 0 0",
                  "    ARM 0", "    DEFSHAPE 0 -1 -1", *pts],
        close="  >")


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


def _set_volpan(track: Node, pan: float) -> None:
    """Set the track's static pan (VOLPAN, spec section 5.3): replace the existing
    VOLPAN leaf's pan field, or insert one at unity volume. `pan` is the ensemble's
    lateral seat in [-1, 1]; it never changes with the lead."""
    line: str = f"    VOLPAN 1 {pan:.4f} -1 -1 1"
    for i, child in enumerate(track.children):
        if isinstance(child, str) and child.strip().startswith("VOLPAN"):
            indent: str = child[:len(child) - len(child.lstrip())]
            track.children[i] = f"{indent}VOLPAN 1 {pan:.4f} -1 -1 1"
            return
    track.children.insert(1, line)


@dataclass(frozen=True)
class VoiceTrackSpec:
    """One voice's render-track recipe (M4): the per-voice base `prototype` (its
    fx_sources `.rpp` track, carrying that instrument's opaque plugin state), the
    voice MIDI, the static `pan`, and the reverb `send` depth (M5)."""

    prototype: Node
    voice: _VoiceMidi
    pan: float
    send: float
    name: str


def _voice_track_node(spec: VoiceTrackSpec, ppq: int, length_s: float,
                      bpm: float) -> Node:
    """A per-voice instrument track (spec section 5.5): the prototype's FX chain
    and settings cloned, its track GUID and FXID dropped (fresh per instance, so
    clones/instances never collide), existing items removed, the static pan set,
    the mix-level ride written as a <VOLENV> (section 5.2), and this voice's MIDI
    item appended after the FX chain."""
    track: Node = _clone(spec.prototype)
    track.header = "<TRACK"   # drop the prototype's track GUID; REAPER reassigns
    _strip_leaf_lines(track, "FXID")
    track.children = [c for c in track.children
                      if not (isinstance(c, Node)
                              and c.header.strip().startswith("<ITEM"))]
    track.children = [c for c in track.children
                      if not (isinstance(c, str) and c.strip().startswith("NAME"))]
    track.children.insert(0, f'    NAME "{spec.name}"')
    _set_volpan(track, spec.pan)
    volenv: Node | None = _volenv_node(spec.voice.level_points, ppq, bpm)
    if volenv is not None:
        track.children.append(volenv)
    track.children.append(_midi_item_node(spec.voice, ppq, length_s, spec.name))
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


def _reverb_aux_node(reverb_nodes: list[Node], specs: list[VoiceTrackSpec],
                     voice_track_count: int) -> Node:
    """The ONE shared reverb-bus aux track (spec section 5.4): the saved reverb
    `.rpp`'s track (ReaVerb + IR + pre-delay + EQ) cloned, identity stripped, with
    one AUXRECV per voice referencing that voice's track index, receive volume =
    the voice's `send` (the apparent depth -- more send = further back). A single
    room fed by all voices, never per-track (which would be incompatible rooms)."""
    aux: Node = _clone(_first_track_of(reverb_nodes))
    aux.header = "<TRACK"
    _strip_leaf_lines(aux, "FXID")
    aux.children = [c for c in aux.children
                    if not (isinstance(c, Node)
                            and c.header.strip().startswith("<ITEM"))]
    aux.children = [c for c in aux.children
                    if not (isinstance(c, str) and c.strip().startswith("NAME"))]
    aux.children.insert(0, '    NAME "Reverb Bus"')
    # AUXRECV <srctrack> <mode> <vol> <pan> <mute> ...; dry stays on the voice
    # track, wet lives only here. Receive volume is the voice's send (linear).
    for v, spec in enumerate(specs):
        aux.children.insert(
            1 + v,
            f"    AUXRECV {v} 0 {spec.send:.6f} 0 0 0 0 0 0 -1:U 0 -1 ''")
    return aux


def _first_track_of(nodes: list[Node]) -> Node:
    track: Node | None = _find_first_track(nodes)
    assert track is not None, "the reverb-bus .rpp has no <TRACK> block"
    return track


def build_project(base_nodes: list[Node], specs: list[VoiceTrackSpec],
                  out_wav: Path, *, bpm: float, ppq: int,
                  tail_ms: int = _RENDER_TAIL_MS,
                  reverb_nodes: list[Node] | None = None) -> str:
    """Generate the render-ready project from per-voice track specs (M4). Each
    voice rides its OWN base track (its fx_sources prototype), with the static pan
    and the mix-level <VOLENV>. When `reverb_nodes` is given, exactly ONE shared
    reverb aux is appended with an AUXRECV per voice (M5); the single-bus invariant
    is asserted. A full base project keeps its render settings (output repointed);
    a bare track template falls back to a fresh, correctly-tokened header."""
    assert specs, "no voices to render"
    end_ticks: int = max(s.voice.end_ticks for s in specs)
    length_s: float = end_ticks / ppq * (60.0 / bpm) + tail_ms / 1000.0
    track_nodes: list[Node] = [
        _voice_track_node(spec=spec, ppq=ppq, length_s=length_s, bpm=bpm)
        for spec in specs
    ]
    if reverb_nodes is not None:
        aux: Node = _reverb_aux_node(reverb_nodes, specs, len(track_nodes))
        track_nodes.append(aux)
        reverb_aux_count: int = sum(
            1 for t in track_nodes
            if any(isinstance(c, str) and c.strip().startswith("AUXRECV")
                   for c in t.children))
        assert reverb_aux_count == 1, (
            f"render_mix section 5.4: exactly one shared reverb bus is allowed, "
            f"found {reverb_aux_count} aux tracks with sends -- a per-track reverb "
            f"is rejected (it would be incompatible rooms)"
        )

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


def clone_one_specs(prototype: Node, mid: "mido.MidiFile",
                    only_voice: int | None) -> list[VoiceTrackSpec]:
    """The degenerate single-instrument path (spec section 5.5): one saved track
    cloned across every voice, centre pan, no reverb send. The `--template` flow
    with no ensemble -- a flat consort with the same instrument on every line."""
    voices: list["mido.MidiTrack"] = _voice_tracks(mid)
    assert voices, "the MIDI has no sounding voices to render"
    voice_midis: list[_VoiceMidi] = [_voice_event_lines(t) for t in voices]
    indices: list[int] = (
        list(range(len(voice_midis))) if only_voice is None
        else [only_voice - 1])
    assert all(0 <= i < len(voice_midis) for i in indices), (
        f"--voice {only_voice} out of range; the piece has "
        f"{len(voice_midis)} voices (1..{len(voice_midis)})")
    return [
        VoiceTrackSpec(prototype=prototype, voice=voice_midis[i], pan=0.0,
                       send=0.0, name=f"Voice {i + 1}")
        for i in indices
    ]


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


def _compose(args: argparse.Namespace) -> tuple[Path, object]:
    """Compose the genre and return its .mid path AND the resolved brief (so the
    caller can read the brief's ensemble for the per-voice host build)."""
    from driver import compose, GENRES_DIR, AFFECTS_DIR
    from brief.brief_resolver import resolve
    from humanisation.target import load_target
    target = load_target(args.target) if args.target else None
    out_dir: Path = args.out.parent / f"_compose_{args.genre}_{args.target}"
    brief_dict: dict = {"genre": args.genre, "affect": args.affect,
                        "home_key": args.key, "tension_curve": "arch",
                        "seed": args.seed}
    # Override the genre's ensemble (e.g. to audition a duck-magnitude variant).
    # The override supersedes the genre's ensemble: in the resolved brief and the
    # compose, so the per-voice host build below reads it (render_mix spec 2).
    if getattr(args, "ensemble", None):
        brief_dict["ensemble"] = args.ensemble
    resolved = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                       brief=brief_dict)
    result = compose(brief_dict=brief_dict, output_dir=out_dir, trace=False,
                     target=target)
    assert result.human_mid_path is not None, (
        "compose produced no performance render (.human.mid) -- the HQ host "
        "renders the humanised performance, not the score .mid"
    )
    return result.human_mid_path, resolved


def _parsed_first_track(path: str, cache: dict[str, Node]) -> Node:
    """The first <TRACK> of a saved .rpp, parsed once and memoised by path (so a
    consort that reuses one fx_source parses it a single time)."""
    if path not in cache:
        cache[path] = _first_track_of(parse_rpp(Path(path).read_text(encoding="utf-8")))
    return cache[path]


def _ensemble_specs(host: "ReaperHost", ensemble_name: str, ensemble_mix,
                    mid: "mido.MidiFile",
                    only_voice: int | None) -> tuple[list[VoiceTrackSpec], list[Node]]:
    """Build the per-voice track specs from the ensemble + reaper.yaml (M4): each
    voice's base track is its mix's fx_sources `.rpp`, its pan/send from the
    ensemble. Returns the specs and the base project nodes (the first fx_source's
    project, for its render settings)."""
    voices: list["mido.MidiTrack"] = _voice_tracks(mid)
    assert voices, "the MIDI has no sounding voices to render"
    assert len(voices) == len(ensemble_mix.mixes), (
        f"the .mid has {len(voices)} voices but ensemble {ensemble_name!r} binds "
        f"{len(ensemble_mix.mixes)}; they must match"
    )
    voice_midis: list[_VoiceMidi] = [_voice_event_lines(t) for t in voices]
    indices: list[int] = (
        list(range(len(voice_midis))) if only_voice is None
        else [only_voice - 1])
    assert all(0 <= i < len(voice_midis) for i in indices), (
        f"--voice {only_voice} out of range; the piece has "
        f"{len(voice_midis)} voices")
    cache: dict[str, Node] = {}
    specs: list[VoiceTrackSpec] = []
    for i in indices:
        mix_stem: str = ensemble_mix.mixes[i].name
        rpp: str = host.fx_source_for(mix_stem, ensemble_name)
        assert Path(rpp).exists(), (
            f"reaper.yaml fx_sources[{mix_stem!r}] = {rpp}, but that file does not "
            f"exist at render time; save the instrument's REAPER project there")
        specs.append(VoiceTrackSpec(
            prototype=_parsed_first_track(rpp, cache), voice=voice_midis[i],
            pan=ensemble_mix.pans[i], send=ensemble_mix.sends[i],
            name=f"Voice {i + 1}"))
    base_path: str = host.fx_source_for(ensemble_mix.mixes[indices[0]].name,
                                        ensemble_name)
    base_nodes: list[Node] = parse_rpp(Path(base_path).read_text(encoding="utf-8"))
    return specs, base_nodes


def main() -> None:
    parser = argparse.ArgumentParser(description="REAPER project + headless render")
    parser.add_argument("--template", type=Path,
                        help="saved REAPER project/track template (clone-one path; "
                             "omit to use the ensemble's per-voice fx_sources)")
    parser.add_argument("--mid", type=Path, help="multitrack MIDI to render")
    parser.add_argument("--genre", type=str, help="compose this genre instead")
    parser.add_argument("--ensemble", type=str, default=None,
                        help="override the genre's ensemble (audition a variant)")
    parser.add_argument("--target", type=str, help="render target descriptor")
    parser.add_argument("--affect", type=str, default="Freude")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--key", type=str, default="C")
    parser.add_argument("--out", type=Path, required=True, help="output .wav")
    parser.add_argument("--voice", type=int, default=None,
                        help="render only this 1-based voice (default: all)")
    parser.add_argument("--reaper-config", type=Path, default=None,
                        help="reaper.yaml (defaults to the repo root)")
    parser.add_argument("--no-render", action="store_true",
                        help="write the .rpp only; do not invoke REAPER")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    assert args.mid or args.genre, "give --mid or --genre to render"
    out_wav: Path = args.out.resolve()
    out_wav.parent.mkdir(parents=True, exist_ok=True)

    resolved = None
    if args.mid:
        mid_path: Path = args.mid
    else:
        mid_path, resolved = _compose(args)
    mid = mido.MidiFile(str(mid_path))
    bpm: float = _tempo_bpm(mid)
    ppq: int = mid.ticks_per_beat

    ensemble_name: str | None = getattr(resolved, "ensemble", None)
    reverb_nodes: list[Node] | None = None
    host = None
    if ensemble_name is not None and args.template is None:
        from mix.reaper_host import load_reaper_host
        from mix.ensemble import load_ensemble
        host = (load_reaper_host(args.reaper_config) if args.reaper_config
                else load_reaper_host())
        _binding, ensemble_mix = load_ensemble(
            ensemble_name, voice_count=resolved.voice_count)
        specs, base_nodes = _ensemble_specs(
            host, ensemble_name, ensemble_mix, mid, args.voice)
        if host.reverb_bus is not None:
            assert Path(host.reverb_bus).exists(), (
                f"reaper.yaml reverb_bus = {host.reverb_bus}, but that file does "
                f"not exist at render time; save the reverb-bus REAPER project")
            reverb_nodes = parse_rpp(
                Path(host.reverb_bus).read_text(encoding="utf-8"))
    else:
        assert args.template is not None and args.template.exists(), (
            f"no ensemble on the genre (or --template given): pass --template with "
            f"one configured instrument track for the clone-one path")
        base_nodes = parse_rpp(args.template.read_text(encoding="utf-8"))
        prototype: Node | None = _find_first_track(base_nodes)
        assert prototype is not None, "the template/project has no <TRACK> block"
        specs = clone_one_specs(prototype, mid, args.voice)

    tail_ms: int = host.tail_ms if host is not None else _RENDER_TAIL_MS
    project: str = build_project(
        base_nodes=base_nodes, specs=specs, out_wav=out_wav, bpm=bpm, ppq=ppq,
        tail_ms=tail_ms, reverb_nodes=reverb_nodes)
    rpp_path: Path = out_wav.with_suffix(".rpp")
    rpp_path.write_text(project, encoding="utf-8")
    logger.info("wrote project %s (%d voice track(s)%s)", rpp_path, len(specs),
                ", +reverb bus" if reverb_nodes is not None else "")

    if args.no_render:
        logger.info("--no-render: skipping REAPER; inspect %s", rpp_path)
        return
    reaper_exe: Path = Path(host.executable) if host is not None else Path(_DEFAULT_REAPER)
    assert reaper_exe.exists(), (
        f"REAPER not found at {reaper_exe}; fix reaper.yaml executable / install path"
    )
    flags: list[str] = list(host.launch_flags) if host is not None else ["-newinst", "-nosplash"]
    verb: str = host.render_verb if host is not None else "-renderproject"
    cmd: list[str] = [str(reaper_exe), *flags, verb, str(rpp_path)]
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
