"""Generate a REAPER project from a configured track template + a multitrack
MIDI, and render it to FLAC headless (perf-render P6 Reaper manifest).

The one thing that cannot be synthesised is the instrument's plugin state (which
Sforzando SFZ patch, Mono/Switch, CC mapping): that lives as an opaque base64 chunk
in a saved REAPER track. So you configure ONE track exactly how you want it, save
it as a full REAPER PROJECT (carrying its own FLAC <RENDER_CFG>), and this tool
clones it across the piece's voices -- one voice per track on its own clean MIDI
channel (no channel remapping by hand) -- then renders via
`reaper.exe -renderproject`, which renders and exits on its own.

    # render an existing multitrack .mid through a per-voice consort (fx_sources):
    python tools/reaper_render.py --mid output/.../florence.human.mid \
        --consort florence --out mix.flac

    # or compose first, then render:
    python tools/reaper_render.py \
        --genre invention --consort baroque_recorder_duo --target vcsl_recorder \
        --seed 42 --key C --out mix.flac

FLAC is the project's render standard: the base project (an fx_source .rpp) carries
its own FLAC <RENDER_CFG>, inherited verbatim; this tool only repoints the output
file. A bare track template with no project settings is rejected (save a project).

Pass --no-render to only write the .rpp (inspect it before rendering). The
REAPER path defaults to the standard Windows install; override with --reaper.

Format basis: REAPER 7 .rpp / track-template text format and the `-renderproject`
CLI (verified 2026-06-26).
"""
# lawcheck: M008 render CLI tool -- a flat list of independent .rpp-generation and
# render-edge helpers, not cohesive engine code (operator ruling 2026-08-31).
import argparse
import logging
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import mido

from publisher.reverb_ir import assert_impulse_response_present
from publisher.rpp_sforzando import repoint_file
from publisher.temperament import (
    Temperament, assert_patch_bends, load_temperament, temper_midi,
)
from publisher.temperament_measure import TemperamentReading, measure_voices

_ROOT: Path = Path(__file__).resolve().parent.parent

logger: logging.Logger = logging.getLogger("reaper_render")


def _resolve_fx(rpp: str) -> Path:
    """Resolve an fx_source path from reaper.yaml: an absolute path as-is, else
    relative to the repo ROOT -- so committed, repo-relative fx_sources
    (src/publisher/fx_sources/*.rpp) work from any cwd or clone location, while an
    absolute machine-specific path still overrides per machine (reaper.yaml S3.1)."""
    p: Path = Path(rpp)
    return p if p.is_absolute() else (_ROOT / p)

_DEFAULT_REAPER: str = r"C:\Program Files\REAPER (x64)\reaper.exe"
_RENDER_TAIL_MS: int = 3000       # trailing silence (ms) after the notes for the decay to ring out
# The render bound IS the MIDI item length: REAPER's RENDER_RANGE render-tail flag is NOT
# honoured by -renderproject here (verified by measuring the output, 2026-07-08), so the
# tail must live in the item -- content + tail_ms. It must exceed the longest instrument's
# natural decay or the final chord is truncated (a French harpsichord bass rings ~4-6s).
_DEFAULT_TEMPO_BPM: float = 120.0
# Audition master level: the saved fx_source projects render quiet (a VCSL
# harpsichord lands ~-13 dBFS peak), so a post-render LUFS-I loudness normalise
# (_TARGET_LUFS, applied by _normalize_flac below) brings every render to the same
# perceived loudness. It is a single UNIFORM gain, deliberately NOT a peak-normalise --
# that would re-pin the loudest note and undo per-voice level_db seats (operator
# 2026-07-09). Done here at the render edge (REAPER's own RENDER_NORMALIZE token is
# unreliable via -renderproject).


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
    # The pitch wheel carries the render's temperament (#0366). Until it was listed here a
    # wheel event was dropped silently, so no bend could ever have reached REAPER.
    "pitchwheel": 0xe0,
}
_WHEEL_CENTRE: int = 8192   # a 14-bit wheel's rest position; mido's pitch is signed about it
_EVENT_DATA: dict[str, "Callable[[mido.Message], str]"] = {
    "note_on":        lambda m: f"{m.note:02x} {m.velocity:02x}",
    "note_off":       lambda m: f"{m.note:02x} 00",
    "control_change": lambda m: f"{m.control:02x} {m.value:02x}",
    "program_change": lambda m: f"{m.program:02x}",
    # 14-bit value, least-significant 7 bits first (MIDI pitch-bend byte order).
    "pitchwheel":     lambda m: (f"{(m.pitch + _WHEEL_CENTRE) & 0x7f:02x} "
                                 f"{(m.pitch + _WHEEL_CENTRE) >> 7:02x}"),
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
    # Close the SOURCE at the track's TRUE end. `pending` carries the leftover delta
    # from trailing skipped meta (the .mid's end_of_track sits after the last note), so
    # the all-notes-off lands at the real end -- not at the last note. Then emit an
    # explicit END-OF-TRACK (FF 2F 00): it DEFINES the MIDI source length. Without it
    # REAPER sizes the source by the last note and "loop source" (a TAKE property) fills
    # the gap to the item length by replaying the piece from the top (operator 2026-07-08).
    lines.append(f"E {pending} b0 7b 00")   # all-notes-off at the true track end
    lines.append("E 0 ff 2f 00")            # end-of-track meta -> sets the source length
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


# The dynamic-CC a cc-mode sampler reads its volume from (VPO/SINE = CC1). A voice
# with notes but no MOVING stream on it renders dead-flat, because such a sampler
# de-emphasises note velocity (VPO: amp_veltrack=60).
_DYNAMIC_CC: int = 1
_DYNAMICS_CHECK_NOTES: int = 100    # the span each voice must carry dynamics over


def _voice_has_dynamics(track: "mido.MidiTrack") -> bool:
    """True if the voice carries a MOVING dynamic-CC (`_DYNAMIC_CC`) stream over its
    first `_DYNAMICS_CHECK_NOTES` sounding notes. A constant CC (or none) is flat."""
    notes: int = 0
    cc_values: list[int] = []
    for msg in track:
        if msg.type == "control_change" and msg.control == _DYNAMIC_CC:
            cc_values.append(msg.value)
        elif msg.type == "note_on" and msg.velocity > 0:
            notes += 1
            if notes >= _DYNAMICS_CHECK_NOTES:
                break
    return len(set(cc_values)) >= 2


def assert_dynamics_present(mid: "mido.MidiFile") -> None:
    """Hard-fail (the reaper interface refuses a lifeless render) if any sounding
    voice lacks a moving CC dynamic stream over its first notes -- the exact
    signature of a cc-mode render (VPO) whose dynamic curve was dropped, e.g.
    composed with no target: every note lands at one dead level. A genuinely
    velocity/plucked render (harpsichord, organ) opts out with --allow-flat-dynamics."""
    for v, track in enumerate(_voice_tracks(mid)):
        assert _voice_has_dynamics(track), (
            f"voice {v}: no moving CC{_DYNAMIC_CC} dynamic stream over its first "
            f"{_DYNAMICS_CHECK_NOTES} notes -- this render would be dead-flat. Compose "
            f"the consort through its cc dynamic target (e.g. --target vpo) so the "
            f"dynamic curve reaches the sampler; pass --allow-flat-dynamics only for a "
            f"true velocity/plucked render (harpsichord, organ)."
        )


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
            # "loop source" OFF: the item is 3s longer than the notes (the decay
            # space), and with loop off REAPER fills that with SILENCE instead of
            # replaying the piece (operator 2026-07-08).
            "    LOOP 0",
            f'    NAME "{name}"',
            source,
        ],
        close="  >")


def _set_volpan(track: Node, pan: float, volume: float = 1.0) -> None:
    """Set the track's static VOLPAN seat (spec section 5.3): replace the existing
    VOLPAN leaf's volume+pan fields, or insert one. `pan` is the consort's lateral
    seat in [-1, 1]; `volume` is its static linear gain (1.0 = unity/0 dB), the
    consort voice's `level_db` seat as `10**(level_db/20)`. Both are static -- they
    never change with the lead (the dynamic role ride is the separate <VOLENV>,
    section 5.2). BOTH the replace and insert branches must carry the volume, else a
    prototype that already ships a VOLPAN silently stays at unity."""
    line: str = f"    VOLPAN {volume:.4f} {pan:.4f} -1 -1 1"
    for i, child in enumerate(track.children):
        if isinstance(child, str) and child.strip().startswith("VOLPAN"):
            indent: str = child[:len(child) - len(child.lstrip())]
            track.children[i] = f"{indent}VOLPAN {volume:.4f} {pan:.4f} -1 -1 1"
            return
    track.children.insert(1, line)


@dataclass(frozen=True)
class VoiceTrackSpec:
    """One voice's render-track recipe (M4): the per-voice base `prototype` (its
    fx_sources `.rpp` track, carrying that instrument's opaque plugin state), the
    voice MIDI, the static `pan`, the reverb `send` depth (M5), and the static
    `level_db` loudness seat (0.0 = unity; applied as the VOLPAN volume, section 5.3)."""

    prototype: Node
    voice: _VoiceMidi
    pan: float
    send: float
    name: str
    level_db: float = 0.0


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
    _set_volpan(track, spec.pan, 10.0 ** (spec.level_db / 20.0))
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


def _set_render_file(project: Node, out_flac: Path) -> None:
    """Point the base project's render output at `out_flac`, preserving every
    other render setting (format, bounds, tail) exactly as the user saved them
    -- so REAPER recognises them and renders the way the source project does."""
    for i, child in enumerate(project.children):
        if isinstance(child, str) and child.strip().startswith("RENDER_FILE"):
            indent: str = child[:len(child) - len(child.lstrip())]
            project.children[i] = f'{indent}RENDER_FILE "{out_flac}"'
            return
    project.children.insert(0, f'  RENDER_FILE "{out_flac}"')


def _clear_render_pattern(project: Node) -> None:
    """Blank the project's RENDER_PATTERN. A saved fx_source project may carry a
    render-filename PATTERN (e.g. ``$project``); with a pattern set, REAPER treats
    RENDER_FILE as a DIRECTORY and writes ``<pattern>.flac`` INSIDE it -- so the
    output lands at ``out.flac/out.flac`` (a nested folder), not the single file we
    asked for (operator 2026-07-08). Clearing the pattern makes RENDER_FILE the full
    output path. Rewrites an existing RENDER_PATTERN or inserts an empty one."""
    for i, child in enumerate(project.children):
        if isinstance(child, str) and child.strip().startswith("RENDER_PATTERN"):
            indent: str = child[:len(child) - len(child.lstrip())]
            project.children[i] = f'{indent}RENDER_PATTERN ""'
            return
    project.children.insert(0, '  RENDER_PATTERN ""')


def _set_project_tempo(project: Node, bpm: float) -> None:
    """Set the project TEMPO to the piece's tempo. The MIDI source ticks are QN
    (musical time), so REAPER plays them at the PROJECT tempo -- if that differs from
    the tempo the item LENGTH (seconds) was computed at, the sounding length mismatches
    the item and REAPER loop-fills the gap. The fx_source projects ship `TEMPO 120`;
    at a 159bpm piece that is a 0.23s over-run replayed from the top (operator diagnosis
    2026-07-08). Keeps the time-signature fields; rewrites (or inserts) the bpm."""
    for i, child in enumerate(project.children):
        if isinstance(child, str) and child.strip().startswith("TEMPO "):
            indent: str = child[:len(child) - len(child.lstrip())]
            rest: str = " ".join(child.strip().split()[2:]) or "4 4"
            project.children[i] = f"{indent}TEMPO {bpm:g} {rest}"
            return
    project.children.insert(0, f"  TEMPO {bpm:g} 4 4")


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
                  out_flac: Path, *, bpm: float, ppq: int,
                  tail_ms: int = _RENDER_TAIL_MS,
                  reverb_nodes: list[Node] | None = None) -> str:
    """Generate the render-ready project from per-voice track specs (M4). Each
    voice rides its OWN base track (its fx_sources prototype), with the static pan
    and the mix-level <VOLENV>. When `reverb_nodes` is given, exactly ONE shared
    reverb aux is appended with an AUXRECV per voice (M5); the single-bus invariant
    is asserted. A full base project keeps its render settings (output repointed,
    its FLAC <RENDER_CFG> inherited); a bare track template with no project settings
    is rejected -- the FLAC render format lives in a saved project, not a template."""
    assert specs, "no voices to render"
    end_ticks: int = max(s.voice.end_ticks for s in specs)
    # The MIDI item length = the note content + `tail_ms` of trailing silence. With
    # tail_ms 0 (the default) the item is exactly the notes, so the FLAC length equals
    # the MIDI length (operator 2026-07-08). "Loop source" is OFF (_midi_item_node
    # LOOP 0), so any tail_ms > 0 is silence, never a replay of the piece.
    # Each item is exactly ITS OWN voice's note content (+ tail_ms) -- sized per voice,
    # not to the longest, so a shorter voice's item does not over-run its notes and loop.
    track_nodes: list[Node] = [
        _voice_track_node(
            spec=spec, ppq=ppq,
            length_s=spec.voice.end_ticks / ppq * (60.0 / bpm) + tail_ms / 1000.0,
            bpm=bpm)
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
        _set_render_file(project=project, out_flac=out_flac)
        _clear_render_pattern(project=project)
        _set_project_tempo(project=project, bpm=bpm)
        return "\n".join([*serialize(project), ""])

    assert False, (
        "the render source has no <REAPER_PROJECT> (a bare track template): FLAC "
        "render settings live in a saved PROJECT, not a track template. Save the "
        "instrument as an .rpp project carrying its own FLAC <RENDER_CFG>, and point "
        "reaper.yaml fx_sources (or --template) at that .rpp."
    )


def clone_one_specs(prototype: Node, mid: "mido.MidiFile",
                    only_voice: int | None) -> list[VoiceTrackSpec]:
    """The degenerate single-instrument path (spec section 5.5): one saved track
    cloned across every voice, centre pan, no reverb send. The `--template` flow
    with no consort -- a flat consort with the same instrument on every line."""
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
    caller can read the brief's consort for the per-voice host build)."""
    from driver import compose, GENRES_DIR, AFFECTS_DIR
    from brief.brief_resolver import resolve
    from humanisation.target import load_target
    target = load_target(args.target) if args.target else None
    out_dir: Path = args.out.parent / f"_compose_{args.genre}_{args.target}"
    brief_dict: dict = {"genre": args.genre, "affect": args.affect,
                        "home_key": args.key, "tension_curve": "arch",
                        "seed": args.seed}
    # Override the genre's consort (e.g. to audition a duck-magnitude variant).
    # The override supersedes the genre's consort: in the resolved brief and the
    # compose, so the per-voice host build below reads it (render_mix spec 2).
    if getattr(args, "consort", None):
        brief_dict["consort"] = args.consort
    resolved = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                       brief=brief_dict)
    result = compose(brief_dict=brief_dict, output_dir=out_dir, trace=False,
                     target=target)
    assert result.human_mid_path is not None, (
        "compose produced no performance render (.human.mid) -- the HQ host "
        "renders the humanised performance, not the score .mid"
    )
    return result.human_mid_path, resolved


def _assert_patches_bend(*, rpps: list[Path], temperament: Temperament) -> None:
    """Every SFZ patch these fx_sources load bends over the span the temperament's bend values
    assume (#0366). Read-only: ``repoint_file`` with no remaps rewrites nothing."""
    for rpp in rpps:
        for slot in repoint_file(rpp, ()).slots:
            assert_patch_bends(sfz=Path(slot.old), temperament=temperament)


def _parsed_first_track(path: str, cache: dict[str, Node]) -> Node:
    """The first <TRACK> of a saved .rpp, parsed once and memoised by path (so a
    consort that reuses one fx_source parses it a single time)."""
    if path not in cache:
        cache[path] = _first_track_of(parse_rpp(Path(path).read_text(encoding="utf-8")))
    return cache[path]


def _consort_specs(host: "ReaperHost", consort_name: str, consort_mix,
                    mid: "mido.MidiFile",
                    only_voice: int | None) -> tuple[list[VoiceTrackSpec], list[Node]]:
    """Build the per-voice track specs from the consort + reaper.yaml (M4): each
    voice's base track is its mix's fx_sources `.rpp`, its pan/send from the
    consort. Returns the specs and the base project nodes (the first fx_source's
    project, for its render settings)."""
    voices: list["mido.MidiTrack"] = _voice_tracks(mid)
    assert voices, "the MIDI has no sounding voices to render"
    assert len(voices) == len(consort_mix.mixes), (
        f"the .mid has {len(voices)} voices but consort {consort_name!r} binds "
        f"{len(consort_mix.mixes)}; they must match"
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
        mix_stem: str = consort_mix.mixes[i].name
        rpp: Path = _resolve_fx(host.fx_source_for(mix_stem, consort_name))
        assert rpp.exists(), (
            f"reaper.yaml fx_sources[{mix_stem!r}] -> {rpp}, but that file does not "
            f"exist at render time; save the instrument's REAPER project there")
        specs.append(VoiceTrackSpec(
            prototype=_parsed_first_track(str(rpp), cache), voice=voice_midis[i],
            pan=consort_mix.pans[i], send=consort_mix.sends[i],
            level_db=consort_mix.levels[i], name=f"Voice {i + 1}"))
    base_path: Path = _resolve_fx(
        host.fx_source_for(consort_mix.mixes[indices[0]].name, consort_name))
    base_nodes: list[Node] = parse_rpp(base_path.read_text(encoding="utf-8"))
    return specs, base_nodes


# SW_HIDE (Win32 ShowWindow cmd): start the render's REAPER with its window hidden.
# REAPER has no true no-GUI render mode -- -renderproject spins up the app -- so a
# headless render would otherwise flash to the foreground. Minimised-no-activate
# (SW_SHOWMINNOACTIVE=7) still let the window/render dialog flash, so we hide it
# outright; REAPER still renders and self-exits.
_SW_HIDE: int = 0


def _reaper_startupinfo() -> "subprocess.STARTUPINFO | None":
    """Windows STARTUPINFO that launches REAPER with its window hidden, so a
    headless render never flashes to the foreground. None off Windows (nothing to
    suppress, and STARTUPINFO does not exist there)."""
    if sys.platform != "win32":
        return None
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = _SW_HIDE
    return info


# Render leveling is a LUFS-I loudness normalise (ITU-R BS.1770-4 INTEGRATED
# loudness) to a fixed target, by a single UNIFORM gain -- NOT a peak-normalise. A
# peak-normalise re-pins the loudest note (a plucked keyboard bass) to the ceiling,
# silently undoing a per-voice level_db seat: the left hand never gets quieter, only the
# right louder (the fugue-bass complaint, operator 2026-07-09). A LUFS-I normalise
# measures the WHOLE piece and applies one gain, so it moves only the absolute level and
# preserves the seat balance -- deepening a seat genuinely lowers that hand -- while
# giving every render the SAME perceived loudness (the fixed makeup it replaces gave a
# fixed gain, so a quiet render stayed quiet). The gain is clamped so the full signal
# stays a hair under full-scale. -23 LUFS is the EBU R128 integrated-loudness target.
_TARGET_LUFS: float = -23.0
_NORMALIZE_CLIP_CEILING: float = 10.0 ** (-0.5 / 20.0)   # -0.5 dBFS, inter-sample headroom


def _normalize_flac(out_flac: Path) -> None:
    """Loudness-normalise the FLAC in place to ``_TARGET_LUFS`` (integrated loudness,
    LUFS-I, ITU-R BS.1770-4) by a single uniform gain, clamped so the full signal never
    exceeds ``_NORMALIZE_CLIP_CEILING``. A LUFS-I normalise moves only the absolute
    level, so -- like the fixed makeup it replaces, and unlike a peak-normalise -- it
    preserves every per-voice ``level_db`` seat while giving each render the same
    perceived loudness. Render-edge IO (A008); numpy/soundfile/pyloudnorm are lazy; the
    original subtype (bit depth) is preserved."""
    import numpy as np
    import pyloudnorm as pyln
    import soundfile as sf
    subtype: str = sf.info(str(out_flac)).subtype
    data, sr = sf.read(str(out_flac), always_2d=True)
    peak: float = float(np.max(np.abs(data)))
    assert peak > 0.0, (
        f"{out_flac} is digital silence; the render produced no signal "
        f"(check the SFZ loaded and the MIDI has notes)"
    )
    meter: "pyln.Meter" = pyln.Meter(sr)
    assert data.shape[0] >= meter.block_size * sr, (
        f"{out_flac}: {data.shape[0] / sr:.2f}s is shorter than the "
        f"{meter.block_size:.1f}s BS.1770 gating block -- too short to loudness-measure"
    )
    loudness: float = float(meter.integrated_loudness(data))
    assert np.isfinite(loudness), (
        f"{out_flac}: integrated loudness gated out to {loudness} (the whole signal "
        f"sits below the -70 LUFS absolute gate); it is effectively silent"
    )
    target_gain: float = 10.0 ** ((_TARGET_LUFS - loudness) / 20.0)
    gain: float = min(target_gain, _NORMALIZE_CLIP_CEILING / peak)
    sf.write(str(out_flac), data * gain, sr, subtype=subtype)
    logger.info(
        "LUFS-I %.1f -> %.1f LUFS (%+.1f dB%s, peak %.1f dBFS) on %s",
        loudness, loudness + 20.0 * float(np.log10(gain)),
        20.0 * float(np.log10(gain)),
        "" if gain == target_gain else "; peak-clamped under target",
        20.0 * float(np.log10(peak * gain)), out_flac)


def _played_midi(mid: "mido.MidiFile",
                 only_voice: int | None) -> tuple["mido.MidiFile", tuple[int, ...]]:
    """The part of *mid* the render actually played, with the 1-based numbers of those voices:
    all of it, or under --voice the tempo/meta tracks plus that one voice -- so a single-voice
    render is never measured against notes it did not play, and a refusal names the voice the
    operator asked for rather than calling it voice 1."""
    if only_voice is None:
        return mid, tuple(range(1, len(_voice_tracks(mid)) + 1))
    played: mido.MidiFile = mido.MidiFile(type=1, ticks_per_beat=mid.ticks_per_beat)
    played.tracks.extend(t for t in mid.tracks if not any(m.type == "note_on" for m in t))
    played.tracks.append(_voice_tracks(mid)[only_voice - 1])
    return played, (only_voice,)


def _refusal_line(voice: int, reading: TemperamentReading) -> str:
    """One refused voice, in the terms that say WHY: its residual under each hypothesis, and
    the separation those residuals have to beat for the reading to decide anything."""
    return (f"voice {voice} is {reading.verdict} -- {reading.rms_vs_temperament:.2f} cents RMS "
            f"from the declared scale against {reading.rms_vs_equal:.2f} from equal, on "
            f"hypotheses that sit {reading.separation_cents:.2f} cents apart (A4 "
            f"{reading.a4_hz:.2f} Hz, {reading.notes_measured} notes)")


def _assert_in_temperament(*, out_flac: Path, played: "mido.MidiFile",
                           voice_numbers: tuple[int, ...],
                           temperament: Temperament) -> None:
    """Refuse a render unless EVERY VOICE's audio is measurably in the declared temperament
    (#0366, #0409) -- read from the recording against the notes each voice played, never assumed.

    Two ways this gate used to certify what it had not shown. Measured on the MIX it passed a
    consort whose flute and left hand read equal-tempered, the one clean voice carrying the
    average. And deciding on a bare comparison it called a 0.49-cent difference between two
    five-cent residuals a verdict, so a voice the measurement could not read at all got one
    anyway. A voice is now refused both when it reads EQUAL and when it reads UNDECIDED: a
    render that cannot be shown to be in temperament is not certified to be (#0409).

    An equal-tempered render sounds perfectly well, which is how every FLAC from 2026-07-08 to
    2026-09-15 went out equal-tempered while every document said Werckmeister III. Render-edge
    IO (A008)."""
    import soundfile as sf
    signal, rate = sf.read(str(out_flac), always_2d=True)
    readings: list[TemperamentReading] = measure_voices(
        signal=signal.mean(axis=1), rate=rate, mid=played, temperament=temperament,
        voice_numbers=voice_numbers)
    refused: list[tuple[int, TemperamentReading]] = [
        (v, r) for v, r in zip(voice_numbers, readings)
        if not (r.is_decisive and r.is_tempered)]
    assert not refused, (
        f"{out_flac}: {len(refused)} of {len(readings)} rendered voice(s) are not certified in "
        f"the declared temperament -- "
        + "; ".join(_refusal_line(v, r) for v, r in refused)
        + ". EQUAL means the tempering pitch bends did not reach that voice's audio. UNDECIDED "
          "means the audio cannot answer the question -- a patch whose samples carry their own "
          "per-note tuning (a real harpsichord's hand-tuned bass), that randomises its pitch "
          "(every VPO patch sets pitch_random=12), or that vibratos across the search band. "
          "tools/measure_temperament.py --voice N prints the per-pitch-class reading "
          "(#0366, #0409)."
    )
    for voice, reading in zip(voice_numbers, readings):
        logger.info(
            "temperament verified on %s voice %d: %.2f cents RMS from the declared scale, %.2f "
            "from equal, %.2f cents apart (A4 %.2f Hz, %d notes)", out_flac, voice,
            reading.rms_vs_temperament, reading.rms_vs_equal, reading.separation_cents,
            reading.a4_hz, reading.notes_measured)


def main() -> None:
    parser = argparse.ArgumentParser(description="REAPER project + headless render")
    parser.add_argument("--template", type=Path,
                        help="saved REAPER project/track template (clone-one path; "
                             "omit to use the consort's per-voice fx_sources)")
    parser.add_argument("--mid", type=Path, help="multitrack MIDI to render")
    parser.add_argument("--genre", type=str, help="compose this genre instead")
    parser.add_argument("--consort", type=str, default=None,
                        help="override the genre's consort (audition a variant)")
    parser.add_argument("--target", type=str, help="render target descriptor")
    parser.add_argument("--affect", type=str, default="Freude")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--key", type=str, default="C")
    parser.add_argument("--out", type=Path, required=True,
                        help="output .flac (the standard; the base .rpp's "
                             "<RENDER_CFG> supplies the FLAC format, inherited)")
    parser.add_argument("--voice", type=int, default=None,
                        help="render only this 1-based voice (default: all)")
    parser.add_argument("--reaper-config", type=Path, default=None,
                        help="reaper.yaml (defaults to the repo root)")
    parser.add_argument("--no-render", action="store_true",
                        help="write the .rpp only; do not invoke REAPER")
    parser.add_argument("--reverb", action=argparse.BooleanOptionalAction,
                        default=True,
                        help="apply the shared convolution reverb bus when "
                             "reaper.yaml configures one "
                             "(docs/Tier5_Guides/reverb_setup.md); --no-reverb "
                             "renders dry. Default on")
    parser.add_argument("--no-normalize", action="store_true",
                        help="skip the post-render LUFS-I loudness normalise "
                             "(keep the raw render level)")
    parser.add_argument("--allow-flat-dynamics", action="store_true",
                        help="skip the dynamics guard (which hard-fails a render "
                             "whose voices carry no moving CC dynamic stream). Use "
                             "ONLY for a genuine velocity/plucked render "
                             "(harpsichord, organ); a cc sampler like VPO renders "
                             "dead-flat without its dynamic CC")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    assert args.mid or args.genre, "give --mid or --genre to render"
    out_flac: Path = args.out.resolve()
    out_flac.parent.mkdir(parents=True, exist_ok=True)

    resolved = None
    if args.mid:
        mid_path: Path = args.mid
    else:
        mid_path, resolved = _compose(args)
    mid = mido.MidiFile(str(mid_path))
    if not args.allow_flat_dynamics:
        assert_dynamics_present(mid)
    # The temperament (#0366). Sforzando's Scala microtuning never reaches the audio, so every
    # render plays reaper.yaml's temperament itself, as a per-note pitch bend -- on the consort
    # AND the --template path, so no render is silently equal-tempered.
    from mix.reaper_host import load_reaper_host
    host_config = (load_reaper_host(args.reaper_config) if args.reaper_config
                   else load_reaper_host())
    temperament: Temperament = load_temperament(
        scale=host_config.tuning.scale_path(), tonic=host_config.tuning.tonic,
        bend_range_cents=host_config.tuning.bend_range_cents)
    mid = temper_midi(mid, temperament)
    logger.info("temperament %s on %s (pitch-wheel span +/-%g cents)", host_config.tuning.scale,
                host_config.tuning.tonic, host_config.tuning.bend_range_cents)
    bpm: float = _tempo_bpm(mid)
    ppq: int = mid.ticks_per_beat

    # The consort comes from the composed genre (resolved) OR, on the --mid path
    # (no compose), directly from --consort -- so an existing .human.mid renders
    # through its consort's per-voice fx_sources without recomposing.
    consort_name: str | None = getattr(resolved, "consort", None) or args.consort
    reverb_nodes: list[Node] | None = None
    host = None
    if consort_name is not None and args.template is None:
        from mix.consort import load_consort
        host = host_config
        # voice_count from the composed brief, else the sounding voices of the .mid.
        voice_count: int = (
            resolved.voice_count if resolved is not None
            else len(_voice_tracks(mid)))
        _binding, consort_mix = load_consort(
            consort_name, voice_count=voice_count)
        specs, base_nodes = _consort_specs(
            host, consort_name, consort_mix, mid, args.voice)
        _assert_patches_bend(
            rpps=[_resolve_fx(host.fx_source_for(m.name, consort_name))
                  for m in consort_mix.mixes],
            temperament=temperament)
        # Per-consort room SELECTION (finding 0323): the consort's reverb_room names
        # its room; None resolves to the host default reverb_bus (St Margaret's
        # chamber), which may itself be None (reverb disabled). The organ consort names
        # `organ` -> the Lady Chapel bus. `_resolve_fx` handles repo-relative vs absolute
        # exactly as for fx_sources, so a committed bus travels with the repo (S3.1).
        if args.reverb and (
                room_bus := host.reverb_room_for(consort_mix.reverb_room)) is not None:
            reverb_rpp: Path = _resolve_fx(room_bus)
            assert reverb_rpp.exists(), (
                f"reaper.yaml reverb room "
                f"{consort_mix.reverb_room or '(default reverb_bus)'} = {room_bus} "
                f"-> {reverb_rpp}, but that file does not exist at render time; save "
                f"the reverb-bus REAPER project there")
            # The bus existing is not its ROOM existing: ReaVerb's IR is an absolute path
            # buried in the plugin's base64 state, and a missing one hangs a headless
            # render on a modal dialog -- or renders silently dry past it (#0240). Read it
            # and refuse here, before REAPER is invoked.
            logger.info("reverb IR %s (room %s)", assert_impulse_response_present(
                rpp_path=reverb_rpp), consort_mix.reverb_room or "default")
            reverb_nodes = parse_rpp(reverb_rpp.read_text(encoding="utf-8"))
    else:
        assert args.template is not None and args.template.exists(), (
            f"no consort on the genre (or --template given): pass --template with "
            f"one configured instrument track for the clone-one path")
        base_nodes = parse_rpp(args.template.read_text(encoding="utf-8"))
        _assert_patches_bend(rpps=[args.template], temperament=temperament)
        prototype: Node | None = _find_first_track(base_nodes)
        assert prototype is not None, "the template/project has no <TRACK> block"
        specs = clone_one_specs(prototype, mid, args.voice)

    tail_ms: int = host.tail_ms if host is not None else _RENDER_TAIL_MS
    project: str = build_project(
        base_nodes=base_nodes, specs=specs, out_flac=out_flac, bpm=bpm, ppq=ppq,
        tail_ms=tail_ms, reverb_nodes=reverb_nodes)
    rpp_path: Path = out_flac.with_suffix(".rpp")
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
    completed = subprocess.run(cmd, check=False, startupinfo=_reaper_startupinfo())
    assert completed.returncode == 0, (
        f"REAPER exited {completed.returncode}; the render may have failed"
    )
    assert out_flac.exists(), (
        f"REAPER returned 0 but {out_flac} is missing; check the project's render "
        f"settings / that the SINE plugin is installed"
    )
    logger.info("rendered %s", out_flac)
    if not args.no_normalize:
        _normalize_flac(out_flac)
    # After the normalise, so a silent render is still reported as silence (its own assert).
    played, voice_numbers = _played_midi(mid, args.voice)
    _assert_in_temperament(out_flac=out_flac, played=played, voice_numbers=voice_numbers,
                           temperament=temperament)


if __name__ == "__main__":
    main()
