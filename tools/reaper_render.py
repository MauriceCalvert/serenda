"""Generate a REAPER project from a consort + a multitrack MIDI, and render it to FLAC
automated (perf-render P6 Reaper manifest).

The one thing that cannot be synthesised is the instrument's plugin state (which
Sforzando SFZ patch, Mono/Switch, CC mapping): that lives as an opaque base64 chunk
in a saved REAPER track. So each instrument is ONE track configured by hand and saved
as a full REAPER PROJECT carrying its own FLAC <RENDER_CFG> -- an fx_source, mapped by
reaper.yaml -- and this tool clones each consort voice's fx_source track for that voice,
one voice per track on its own clean MIDI channel (no channel remapping by hand), then
renders via `reaper.exe -renderproject`, which renders and exits on its own.

    # render an existing multitrack .mid through a consort:
    python tools/reaper_render.py --mid output/.../florence.human.mid \
        --consort recorders_viol --out mix.flac

    # or compose first, then render:
    python tools/reaper_render.py \
        --genre invention --consort recorder_duo --seed 42 --key C --out mix.flac

Every render plays through a consort: the genre's own, or --consort. A genre that binds
none, or a --mid given no --consort, is refused before anything is composed or rendered,
naming --consort (the --template clone-one route was deleted, operator ruling 2026-09-16).

Every rendered voice must speak its patch's MIDI dialect, and the patch the dialect its mix declares
(publisher.render_dialect): no switch arm outside the voice's mix map, a moving dynamic CC and armed
switches on a cc / keyswitch voice, and a patch whose loudness CC and switch range match the mix. It
runs before the project is built, so a refused render writes nothing (not even a tuned patch copy).
A velocity voice (harpsichord, organ, recorder) needs no flag; --allow-flat-dynamics exists only for
a deliberately flat, unarticulated measurement MIDI (tools/measure_key_evenness.py --scale-mid).

FLAC is the project's render standard. The base project (an fx_source .rpp) supplies the
project settings; this tool repoints the output file and writes the FLAC <RENDER_CFG> at the
bit depth reaper.yaml `render_format` names (24-bit, operator 2026-09-16), overriding the
fx_source's own saved 16-bit setting. An fx_source saved as a bare track template, with no
project settings, is rejected (save a project).

Pass --no-render to only write the .rpp (inspect it before rendering). REAPER runs from
reaper.yaml's `executable`.

The temperament is tuned into each voice's patch (#0469): every voice track loads a copy of its
fx_source's library patch with every key tuned to reaper.yaml `tuning:` (publisher.temperament),
written beside the library's own. Before REAPER runs, the render must be certified in temperament
(#0412): every voice loads exactly that tuned copy, and the consort holds a current temperament
certificate (publisher.temperament_certificate; tools/certify_temperament.py makes one).

Format basis: REAPER 7 .rpp text format and the `-renderproject` CLI (verified 2026-06-26).
"""
# lawcheck: M008 render CLI tool -- a flat list of independent .rpp-generation and
# render-edge helpers, not cohesive engine code (operator ruling 2026-08-31).
import argparse
import base64
import logging
import os
import struct
import subprocess
from collections.abc import Callable
from functools import partial
from tempfile import NamedTemporaryFile, TemporaryDirectory
import sys
from dataclasses import dataclass, field
from pathlib import Path

import mido

from common.constants import RENDER_TARGET_LUFS as _TARGET_LUFS
from publisher.certificate_io import CERTIFICATES_DIR
from publisher.certificate_key import VoiceSlot, certificate_key
from publisher.reaper_desktop import run_on_desktop
from publisher.reaper_resource import reaper_licensed
from publisher.render_dialect import assert_patch_speaks, assert_voice_speaks
from publisher.render_progress import RenderStage, render_progress_line
from publisher.reverb_ir import assert_impulse_response_present, render_bus_text
from publisher.held_duck import held_duck_points
from publisher.raw_note_lanes import calibrated_lanes
from publisher.rpp_sforzando import Remap, repoint_text
from publisher.sympathetic_strings import (
    JSFX_NAME, install_jsfx, reaper_effects_dir, resonance_key, resonance_sliders, slider_line)
from publisher.tone_shelf import JSFX_NAME as SHELF_JSFX_NAME, JSFX_SOURCE as SHELF_JSFX_SOURCE, shelf_sliders
from mix.mix_tone_shelf import HighShelf
from publisher.temperament import (
    Temperament, assert_tuned_patch, load_temperament, write_tuned_patch,
)
from publisher.temperament_certificate import assert_certified
from retired_target import add_retired_target

_ROOT: Path = Path(__file__).resolve().parent.parent

logger: logging.Logger = logging.getLogger("reaper_render")


def _resolve_fx(rpp: str) -> Path:
    """Resolve an fx_source path from reaper.yaml: an absolute path as-is, else
    relative to the repo ROOT -- so committed, repo-relative fx_sources
    (src/publisher/fx_sources/*.rpp) work from any cwd or clone location, while an
    absolute machine-specific path still overrides per machine (reaper.yaml S3.1)."""
    p: Path = Path(rpp)
    return p if p.is_absolute() else (_ROOT / p)

_RENDER_TAIL_MS: int = 3000       # trailing silence (ms) after the notes for the decay to ring out
# The render bound IS the MIDI item length: REAPER's RENDER_RANGE render-tail flag is NOT
# honoured by -renderproject here (verified by measuring the output, 2026-07-08), so the
# tail must live in the item -- content + tail_ms. It must exceed the longest instrument's
# natural decay or the final chord is truncated (a French harpsichord bass rings ~4-6s).
_DEFAULT_TEMPO_BPM: float = 120.0
# REAPER's FLAC <RENDER_CFG> is one base64 line: the fourcc b"calf" then two little-endian
# int32s, the bit depth and the compression level (decoded from the committed fx_sources, all
# b"calf", 16, 5). The level only trades file size for encode time; 5 is what they were saved at.
_FLAC_RENDER_FOURCC: bytes = b"calf"
_FLAC_COMPRESSION_LEVEL: int = 5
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
    # A performance's pitch wheel passes through (until #0366 listed it, a wheel event was
    # dropped silently). The temperament no longer rides it: it is tuned into the patch (#0469).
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


def _voice_event_lines(track: "mido.MidiTrack", *, apply_role_gain: bool = True) -> _VoiceMidi:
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
            if apply_role_gain:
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
                 bpm: float, held_points: tuple[tuple[float, float], ...] = ()) -> Node | None:
    """A track volume-automation envelope (<VOLENV2>) from the stripped CC7 level
    ride (spec section 5.2): each CC7 value 0..127 maps to a linear gain point
    `(time_s, value/127)`. Exact and visible, and outside the loudness contest (it
    is the mixer's level, not the player's CC). Returns None when the voice carried
    no ride (the lead, or an M2 render -- then the track keeps its prototype's
    volume).

    It must be VOLENV2 -- the track's MAIN (post-FX, fader) volume envelope. `<VOLENV>` is
    REAPER's PRE-FX volume lane, and every voice track here is a virtual instrument: its audio
    is GENERATED by the FX chain (the Sforzando sampler), so a pre-FX lane has no input signal
    to scale and the whole ride was inaudible. It was written as <VOLENV> from the start, so no
    REAPER render of any consort has ever carried the duck; measured 2026-09-18 by rendering one
    hand at a time (`--voice`) and reading the per-bar levels, which did not move."""
    if not level_points and not held_points:
        return None
    sec_per_tick: float = (60.0 / bpm) / ppq  # lawcheck: L028 ticks to seconds through the tempo -- a unit conversion, not musical arithmetic
    pts: list[str] = []
    for tick, value in level_points:
        time_s: float = tick * sec_per_tick
        gain: float = value / 127.0
        pts.append(f"    PT {time_s:.6f} {gain:.6f} 0")
    if held_points:
        pts = [f"    PT {time_s:.6f} {gain:.6f} 0" for time_s, gain in held_points]
    return Node(
        header="  <VOLENV2",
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
    held_points: tuple[tuple[float, float], ...] = ()
    sampler: Node | None = None
    note_lanes: tuple[tuple[_VoiceMidi, float], ...] = ()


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
    volenv: Node | None = _volenv_node(spec.voice.level_points, ppq, bpm, spec.held_points)
    if volenv is not None:
        track.children.append(volenv)
    if not spec.note_lanes:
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


def _flac_render_cfg(bits: int) -> str:
    """The base64 line of a FLAC <RENDER_CFG> at *bits* (see _FLAC_RENDER_FOURCC); the host's
    render_format is the one authority on which depths are legal."""
    return base64.b64encode(
        _FLAC_RENDER_FOURCC + struct.pack("<ii", bits, _FLAC_COMPRESSION_LEVEL)).decode("ascii")


def _set_render_format(project: Node, bits: int) -> None:
    """Write the project's FLAC <RENDER_CFG> at *bits* (reaper.yaml render_format), replacing
    the fx_source's own saved format -- every committed fx_source was saved at 16-bit. Rewrites
    the one existing block or inserts one; two blocks would leave REAPER's choice ambiguous."""
    blocks: list[Node] = _child_nodes(project, "RENDER_CFG")
    assert len(blocks) <= 1, (
        f"the base project carries {len(blocks)} <RENDER_CFG> blocks; re-save the fx_source "
        f"in REAPER so it has one")
    line: str = _flac_render_cfg(bits)
    if blocks:
        indent: str = blocks[0].header[:len(blocks[0].header) - len(blocks[0].header.lstrip())]
        blocks[0].children = [f"{indent}  {line}"]
        return
    project.children.insert(0, Node(header="  <RENDER_CFG", children=[f"    {line}"], close="  >"))


def _set_unity_master(project: Node) -> None:
    """Use the same master gain in ensemble, isolated, and diagnostic projects."""
    _strip_leaf_lines(project, "MASTER_VOLUME")
    project.children.insert(0, "  MASTER_VOLUME 1 0 -1 -1 1")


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


def _add_calibrated_tracks(
    tracks: list[Node], specs: list[VoiceTrackSpec], *, ppq: int, bpm: float, tail_ms: int,
) -> None:
    """Add sampler lanes after the stable voice-bus indices used by the room."""
    for bus, spec in zip(tuple(tracks), specs, strict=True):
        for voice, gain in spec.note_lanes:
            assert spec.sampler is not None
            index = len(tracks)
            lane = VoiceTrackSpec(spec.sampler, voice, 0.0, 0.0, f"{spec.name} sampler {index}", gain)
            seconds = voice.end_ticks / ppq * (60.0 / bpm) + tail_ms / 1000.0  # lawcheck: L028 MIDI tick-to-seconds conversion
            track = _voice_track_node(lane, ppq, seconds, bpm)
            _strip_leaf_lines(track, "MAINSEND")
            track.children.append("    MAINSEND 0 0")
            bus.children.append(f"    AUXRECV {index} 0 1 0 0 0 0 0 0 -1:U 0 -1 ''")
            tracks.append(track)


def _raw_sampler_lanes(
    track: mido.MidiTrack, mix, prototype: Node, milliseconds_per_tick: float,
) -> tuple[tuple[_VoiceMidi, float], ...]:
    _, slots = repoint_text("\n".join(serialize(prototype)), ())
    if mix.fixed_registration or len(slots) != 1:
        return ()
    return tuple((_voice_event_lines(lane, apply_role_gain=False), gain) for lane, gain in
                 calibrated_lanes(track, mix, Path(slots[0].old), milliseconds_per_tick))


def _first_track_of(nodes: list[Node]) -> Node:
    track: Node | None = _find_first_track(nodes)
    assert track is not None, "the reverb-bus .rpp has no <TRACK> block"
    return track


def build_project(base_nodes: list[Node], specs: list[VoiceTrackSpec],
                  out_flac: Path, *, bpm: float, ppq: int, render_bits: int,
                  tail_ms: int = _RENDER_TAIL_MS,
                  reverb_nodes: list[Node] | None = None) -> str:
    """Generate the render-ready project from per-voice track specs (M4). Each
    voice rides its OWN base track (its fx_sources prototype), with the static pan
    and the mix-level <VOLENV>. When `reverb_nodes` is given, exactly ONE shared
    reverb aux is appended with an AUXRECV per voice (M5); the single-bus invariant
    is asserted. A full base project keeps its other render settings (output repointed,
    its FLAC <RENDER_CFG> rewritten at `render_bits`, the host's render_format); a bare
    track template with no project settings is rejected -- the render settings live in a
    saved project, not a template."""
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
            length_s=spec.voice.end_ticks / ppq * (60.0 / bpm) + tail_ms / 1000.0,  # lawcheck: L028 ticks to seconds through the tempo -- a unit conversion
            bpm=bpm)
        for spec in specs
    ]
    _add_calibrated_tracks(track_nodes, specs, ppq=ppq, bpm=bpm, tail_ms=tail_ms)
    if reverb_nodes is not None:
        aux: Node = _reverb_aux_node(reverb_nodes, specs, len(track_nodes))
        track_nodes.append(aux)
        reverb_aux_count: int = sum(
            1 for t in [aux]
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
        _set_unity_master(project)
        _set_render_file(project=project, out_flac=out_flac)
        _clear_render_pattern(project=project)
        _set_render_format(project=project, bits=render_bits)
        _set_project_tempo(project=project, bpm=bpm)
        return "\n".join([*serialize(project), ""])

    assert False, (
        "the render source has no <REAPER_PROJECT> (a bare track template): FLAC "
        "render settings live in a saved PROJECT, not a track template. Save the "
        "instrument as an .rpp project carrying its own FLAC <RENDER_CFG>, and point "
        "reaper.yaml fx_sources at that .rpp."
    )


def _find_first_track(nodes: list[Node]) -> Node | None:
    """The first `<TRACK>` block anywhere in the tree -- at the top level, or nested
    under a saved project's REAPER_PROJECT."""
    for node in nodes:
        if node.header.strip().startswith("<TRACK"):
            return node
        nested: Node | None = _find_first_track(
            [c for c in node.children if isinstance(c, Node)])
        if nested is not None:
            return nested
    return None


def no_consort_refusal(what: str) -> str:
    """The refusal for a render with no consort to play through, naming how to pass one."""
    return (f"{what} names no consort, and every render plays through one: its voices' "
            f"fx_sources (reaper.yaml), under the consort's temperament certificate (#0412). "
            f"Pass --consort <name>, a data/consorts/ stem (harpsichord, organ, violin_cello, "
            f"wind_trio, ...) -- or bind `consort:` in the genre YAML.")


def _compose(args: argparse.Namespace) -> tuple[Path, object]:
    """Compose the genre and return its .mid path AND the resolved brief (so the
    caller can read the brief's consort for the per-voice host build). A brief with
    no consort is refused BEFORE composing: there is nothing to render it through."""
    from driver import compose, GENRES_DIR, AFFECTS_DIR
    from brief.brief_resolver import resolve
    out_dir: Path = args.out.parent / f"_compose_{args.genre}"
    brief_dict: dict = {"genre": args.genre, "affect": args.affect,
                        "home_key": args.key, "tension_curve": "arch",
                        "seed": args.seed}
    # Override the genre's consort (e.g. to audition a duck-magnitude variant).
    # The override supersedes the genre's consort: in the resolved brief and the
    # compose, so the per-voice host build below reads it (render_mix spec 2).
    if getattr(args, "consort", None):
        brief_dict["consort"] = args.consort
    if getattr(args, "consort_layout", None) is not None:
        brief_dict["consort_layout"] = args.consort_layout
    resolved = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                       brief=brief_dict)
    assert resolved.consort is not None, no_consort_refusal(f"genre {args.genre!r}")
    result = compose(brief_dict=brief_dict, output_dir=out_dir, trace=False)
    assert result.human_mid_path is not None, (
        "compose produced no performance render (.human.mid) -- the HQ host "
        "renders the humanised performance, not the score .mid"
    )
    return result.human_mid_path, resolved


def _voice_prototype(rpp: Path, temperament: Temperament | None, cache: dict[Path, Node]) -> Node:
    """The first <TRACK> of a saved .rpp with every Sforzando slot repointed at its patch's copy
    tuned to *temperament* (written beside the library's own if absent or stale, #0469), parsed
    once and memoised by path. *temperament* None keeps the library patches untuned: only the
    certificate probe's reference render asks for that."""
    if rpp not in cache:
        text: str = rpp.read_text(encoding="utf-8")
        if temperament is not None:
            _, slots = repoint_text(text, ())
            remaps: tuple[Remap, ...] = tuple(
                (s.old, write_tuned_patch(Path(s.old), temperament).as_posix()) for s in slots)
            tuned, _ = repoint_text(text, remaps)
            assert tuned is not None, f"{rpp} loads no Sforzando patch to tune"
            text = tuned
        cache[rpp] = _first_track_of(parse_rpp(text))
    return cache[rpp]


def voice_resonance(mix, host: "ReaperHost") -> tuple[float, ...] | None:
    """The sympathetic resonator bank's sliders for a voice whose instrument has its open strings
    switched on (``mix.mix_open_strings``), or None: the bank exists only then
    (docs/Tier5_Guides/bowed_string_dynamics.md 8.2). Tuned to the DECLARED temperament whichever
    patch the voice loads, so a certificate's library-patch twin carries the same bank."""
    ring = mix.string_ring
    resonance = None if ring is None else ring.resonance()
    if resonance is None:
        return None
    return resonance_sliders(open_midis=[midi for _name, midi in ring.geometry.strings],
                             resonance=resonance, temperament=host_temperament(host),
                             reference_hz=host.tuning.reference_hz)


def _with_resonance(prototype: Node, sliders: tuple[float, ...] | None, host: "ReaperHost") -> Node:
    """*prototype* with the resonator bank appended to its FX chain, after the sampler, and the
    bank installed where REAPER loads it -- or the prototype itself when the voice has none."""
    if sliders is None:
        return prototype
    install_jsfx(reaper_effects_dir(Path(host.executable), os.environ.get("APPDATA")))
    track: Node = _clone(prototype)
    chains: list[Node] = _child_nodes(track, "FXCHAIN")
    assert len(chains) == 1, f"a voice track needs exactly one <FXCHAIN> for its bank, found {len(chains)}"
    chains[0].children.extend([
        "      BYPASS 0 0 0",
        Node(header=f'      <JS "{JSFX_NAME}" ""', children=[f"        {slider_line(sliders)}"],
             close="      >"),
        "      FLOATPOS 0 0 0 0", "      WAK 0 0"])
    return track


def _with_shelf(prototype: Node, shelf: "HighShelf | None", host: "ReaperHost") -> Node:
    """*prototype* with the tone shelf (``publisher.tone_shelf``) appended as the last FX of its chain -- after
    the sampler and any resonator bank -- and the shelf installed where REAPER loads it; or the prototype itself
    when the voice's mix states no ``high_shelf``."""
    if shelf is None:
        return prototype
    install_jsfx(reaper_effects_dir(Path(host.executable), os.environ.get("APPDATA")),
                 committed=SHELF_JSFX_SOURCE, name=SHELF_JSFX_NAME)
    track: Node = _clone(prototype)
    chains: list[Node] = _child_nodes(track, "FXCHAIN")
    assert len(chains) == 1, f"a voice track needs exactly one <FXCHAIN> for its shelf, found {len(chains)}"
    chains[0].children.extend([
        "      BYPASS 0 0 0",
        Node(header=f'      <JS "{SHELF_JSFX_NAME}" ""', children=[f"        {slider_line(shelf_sliders(shelf))}"],
             close="      >"),
        "      FLOATPOS 0 0 0 0", "      WAK 0 0"])
    return track


def rendered_indices(voice_count: int, only_voice: int | None) -> list[int]:
    """The 0-based consort indices a render plays: every voice, or the one --voice names."""
    indices: list[int] = (list(range(voice_count)) if only_voice is None
                          else [only_voice - 1])
    assert all(0 <= i < voice_count for i in indices), (
        f"--voice {only_voice} out of range; the piece has {voice_count} voices")
    return indices


def assert_render_speaks(*, host: "ReaperHost", consort_name: str, consort_mix, mid: "mido.MidiFile",
                         only_voice: int | None, flat_ok: bool) -> None:
    """The render gate (publisher.render_dialect), for every voice this render plays: its MIDI speaks
    the dialect its mix declares, and every patch its fx_source loads speaks that dialect. Reads the
    library patches the fx_source names (the tuned copy carries the same opcodes, #0460) and writes
    nothing, so it runs before ``_consort_specs`` writes a tuned copy. Render-edge IO (A008)."""
    voices: list["mido.MidiTrack"] = _voice_tracks(mid)
    assert len(voices) == len(consort_mix.mixes), (
        f"the .mid has {len(voices)} voices but consort {consort_name!r} binds "
        f"{len(consort_mix.mixes)}; they must match")
    for i in rendered_indices(len(voices), only_voice):
        mix = consort_mix.mixes[i]
        assert_voice_speaks(voices[i], mix, voice=i, consort=consort_name, flat_ok=flat_ok)
        rpp: Path = _resolve_fx(host.fx_source_for(mix.name, consort_name))
        assert rpp.exists(), (
            f"reaper.yaml fx_sources[{mix.name!r}] -> {rpp}, but that file does not exist at render "
            f"time; save the instrument's REAPER project there")
        _, slots = repoint_text(rpp.read_text(encoding="utf-8"), ())
        assert slots, f"{rpp} loads no Sforzando patch, so voice {i + 1} has no dialect to check"
        for slot in slots:
            patch: Path = Path(slot.old)
            assert patch.is_file(), (
                f"{rpp} loads {patch}, which is not on disk; repoint the fx_source "
                f"(tools/fix_rpp_sample_paths.py --check)")
            assert_patch_speaks(mix, patch.read_text(encoding="utf-8", errors="replace"),
                                where=f"voice {i + 1}, fx_source {rpp.name}, patch {patch}")


def _consort_specs(host: "ReaperHost", consort_name: str, consort_mix,
                    mid: "mido.MidiFile", only_voice: int | None,
                    temperament: Temperament | None, *, calibrate: bool = False) -> tuple[list[VoiceTrackSpec], list[Node]]:
    """Build the per-voice track specs from the consort + reaper.yaml (M4): each
    voice's base track is its mix's fx_sources `.rpp`, loading its patch tuned to
    *temperament* (``_voice_prototype``), its pan/send from the consort. Returns the specs, in
    ``rendered_indices`` order, and the base project nodes (the first fx_source's project, for
    its render settings; its own tracks are replaced by the voices')."""
    voices: list["mido.MidiTrack"] = _voice_tracks(mid)
    assert voices, "the MIDI has no sounding voices to render"
    assert len(voices) == len(consort_mix.mixes), (
        f"the .mid has {len(voices)} voices but consort {consort_name!r} binds "
        f"{len(consort_mix.mixes)}; they must match"
    )
    voice_midis: list[_VoiceMidi] = [
        _voice_event_lines(track, apply_role_gain=not mix.fixed_registration)
        for track, mix in zip(voices, consort_mix.mixes, strict=True)
    ]
    indices: list[int] = rendered_indices(len(voice_midis), only_voice)
    held_depths = consort_mix.held_duck_depths or (0.0,) * len(voices)
    assert not any(held_depths) or len(voices) == 2, "held accompaniment ducking requires a duet"
    seconds_per_tick = (60.0 / _tempo_bpm(mid)) / mid.ticks_per_beat  # lawcheck: L028 MIDI tick-to-seconds conversion
    cache: dict[Path, Node] = {}
    specs: list[VoiceTrackSpec] = []
    for i in indices:
        mix_stem: str = consort_mix.mixes[i].name
        rpp: Path = _resolve_fx(host.fx_source_for(mix_stem, consort_name))
        assert rpp.exists(), (
            f"reaper.yaml fx_sources[{mix_stem!r}] -> {rpp}, but that file does not "
            f"exist at render time; save the instrument's REAPER project there")
        sampler = _voice_prototype(rpp, temperament, cache)
        lanes = _raw_sampler_lanes(voices[i], consort_mix.mixes[i], sampler, seconds_per_tick * 1000.0) if calibrate else ()  # lawcheck: L028 seconds-to-milliseconds conversion
        base = Node(header="  <TRACK", children=[Node("    <FXCHAIN", [], "    >")], close="  >") if lanes else sampler
        specs.append(VoiceTrackSpec(
            sampler=sampler, note_lanes=lanes,
            prototype=_with_shelf(_with_resonance(base,
                                                  voice_resonance(consort_mix.mixes[i], host), host),
                                  consort_mix.mixes[i].high_shelf, host),
            voice=voice_midis[i],
            pan=consort_mix.pans[i], send=consort_mix.sends[i],
            level_db=consort_mix.levels[i], name=f"Voice {i + 1}",
            held_points=tuple(held_duck_points(voices[i], own=voice_midis[i].level_points,
                partner=voice_midis[1-i].level_points, seconds_per_tick=seconds_per_tick,
                depth_db=held_depths[i])) if held_depths[i] else ()))
    base_path: Path = _resolve_fx(
        host.fx_source_for(consort_mix.mixes[indices[0]].name, consort_name))
    base_nodes: list[Node] = parse_rpp(base_path.read_text(encoding="utf-8"))
    return specs, base_nodes


# Bound the wait for the render, including time spent in any REAPER dialogs.
_RENDER_TIMEOUT_S: int = 1800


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

_NORMALIZE_CLIP_CEILING: float = 10.0 ** (-0.5 / 20.0)   # -0.5 dBTP estimated ceiling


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
    from scipy.signal import resample_poly
    subtype: str = sf.info(str(out_flac)).subtype
    data, sr = sf.read(str(out_flac), always_2d=True)
    oversampling: int = 4
    peak: float = max(float(np.max(np.abs(resample_poly(channel, oversampling, 1))))
                      for channel in data.T)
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
        "LUFS-I %.1f -> %.1f LUFS (%+.1f dB%s, estimated true peak %.1f dBTP) on %s",
        loudness, loudness + 20.0 * float(np.log10(gain)),
        20.0 * float(np.log10(gain)),
        "" if gain == target_gain else "; peak-clamped under target",
        20.0 * float(np.log10(peak * gain)), out_flac)


def host_temperament(host: "ReaperHost") -> Temperament:
    """The temperament reaper.yaml's ``tuning:`` declares (#0366)."""
    return load_temperament(scale=host.tuning.scale_path(), tonic=host.tuning.tonic)


def consort_key(*, host: "ReaperHost", consort_name: str, binding, consort_mix,
                temperament: Temperament) -> dict:
    """The key a render of *consort_name* needs its temperament certificate to have been measured
    under (publisher.certificate_key, #0412): each voice's index, mix, fx_source, patch files and
    compass, its resonator bank while its open strings are switched on, and the declared tuning."""
    slots: list[VoiceSlot] = [
        VoiceSlot(index=i, mix=mix.name, instrument=binding.instruments[i],
                  fx_source=host.fx_source_for(mix.name, consort_name),
                  fx_path=_resolve_fx(host.fx_source_for(mix.name, consort_name)),
                  resonance=None if (sliders := voice_resonance(mix, host)) is None
                  else resonance_key(sliders))
        for i, mix in enumerate(consort_mix.mixes)]
    return certificate_key(slots=slots, scale=host.tuning.scale,
                           scale_path=host.tuning.scale_path(), tonic=host.tuning.tonic,
                           reference_hz=host.tuning.reference_hz, temperament=temperament)


def assert_render_in_temperament(*, host: "ReaperHost", consort_name: str, binding, consort_mix,
                                 consort_layout: str | None = None,
                                 certificate_dir: Path = CERTIFICATES_DIR,
                                 project: str, temperament: Temperament) -> None:
    """The temperament gate, before REAPER is invoked (#0412, #0469). Two questions, one
    authority each:

    - does THIS project load every voice's patch tuned to the declared temperament? -- read off
      the Sforzando slots written into the project text: each must name a tuned copy holding
      exactly its library patch tuned key by key (publisher.temperament.assert_tuned_patch);
    - does each tuned patch SOUND its offsets, at full size, in every register, at the declared
      reference pitch? -- the consort's temperament certificate, measured once on a probe
      rendered through the tuned and the library patches, and current for exactly this consort,
      these patches and this tuning (publisher.temperament_certificate).

    Reading the piece's own audio answers neither for a patch that tunes its own samples: the
    VPO strings' and flute's random detune are the size of the temperament, so that reading
    cannot certify them (#0409). Render-edge IO (A008)."""
    _, slots = repoint_text(project, ())
    assert slots, "the project loads no Sforzando patch, so no voice has a tuning to check"
    for slot in slots:
        assert_tuned_patch(Path(slot.old), temperament)
    from mix.consort_layouts import certificate_owner
    assert_certified(consort=certificate_owner(consort_name, consort_layout), temperament=temperament, directory=certificate_dir,
                     key=consort_key(host=host, consort_name=consort_name, binding=binding,
                                     consort_mix=consort_mix, temperament=temperament))
    logger.info("temperament certified: consort %s, %d patch slot(s) tuned to %s", consort_name,
                len(slots), temperament.label)


def _report_render_progress(
    stage: RenderStage, percent: int | None = None, *, enabled: bool = True,
) -> None:
    if not enabled:
        return
    print(render_progress_line(stage=stage, percent=percent), flush=True)


def run_reaper(
    host: "ReaperHost", rpp_path: Path, out_flac: Path, *,
    normalize: bool = False, report_progress: bool = False,
) -> None:
    """Render to an isolated destination and publish only a fresh, readable FLAC."""
    import soundfile as sf

    with TemporaryDirectory(dir=out_flac.resolve().parent) as directory:
        staged: Path = Path(directory) / out_flac.name
        project: Node | None = _find_project(parse_rpp(rpp_path.read_text(encoding="utf-8")))
        assert project is not None, f"{rpp_path} contains no REAPER project"
        _set_render_file(project, staged)
        _set_unity_master(project)
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=rpp_path.resolve().parent,
                                suffix=".rpp", delete_on_close=False) as job:
            job.write("\n".join([*serialize(project), ""]))
            job.close()
            _invoke_reaper(host, Path(job.name), report_progress=report_progress)
        _report_render_progress("finalising", enabled=report_progress)
        assert staged.is_file() and staged.stat().st_size > 0, (
            f"REAPER produced no fresh FLAC for {out_flac}; check the project's render settings")
        audio = sf.info(staged)
        assert audio.format == "FLAC" and audio.frames > 0, f"REAPER produced no FLAC audio for {out_flac}"
        if normalize:
            _normalize_flac(staged)
        staged.replace(out_flac)
    logger.info("rendered %s", out_flac)


def _invoke_reaper(host: "ReaperHost", rpp_path: Path, *, report_progress: bool) -> None:
    """Invoke REAPER; on Windows a licensed REAPER renders on a hidden desktop of its own, an
    unlicensed one on the screen, where its evaluation notice can be answered (operator 2026-12-08)."""
    reaper_exe: Path = Path(host.executable)
    assert reaper_exe.exists(), (
        f"REAPER not found at {reaper_exe}; fix reaper.yaml executable / install path")
    cmd: list[str] = [str(reaper_exe), *host.launch_flags, host.render_verb, str(rpp_path)]
    logger.info("rendering: %s", " ".join(cmd))
    if sys.platform != "win32":
        code: int = subprocess.run(cmd, check=False).returncode
        assert code == 0, f"REAPER exited {code}; the render may have failed"
        return
    report: Callable[[int], None] | None = None
    if report_progress:
        _report_render_progress("rendering")
        report = partial(_report_render_progress, "rendering")
    hidden: bool = reaper_licensed(reaper_exe, os.environ.get("APPDATA"))
    returncode: int = run_on_desktop(cmd=cmd, timeout_s=_RENDER_TIMEOUT_S, hidden=hidden, report=report)
    assert returncode == 0, f"REAPER exited {returncode}; the render may have failed"


def main() -> None:
    parser = argparse.ArgumentParser(description="REAPER project + automated render")
    parser.add_argument("--mid", type=Path, help="multitrack MIDI to render")
    parser.add_argument("--genre", type=str, help="compose this genre instead")
    parser.add_argument("--consort-layout", help="Explicit layout from the chosen consort file.")
    parser.add_argument("--consort", type=str, default=None,
                        help="the consort to render through: required with --mid; with "
                             "--genre it overrides the genre's own (audition a variant)")
    parser.add_argument("--affect", type=str, default="Freude")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--key", type=str, default="C")
    parser.add_argument("--out", type=Path, required=True,
                        help="output .flac (the standard; its bit depth is reaper.yaml "
                             "render_format, 24-bit)")
    parser.add_argument("--voice", type=int, default=None,
                        help="render only this 1-based voice (default: all)")
    parser.add_argument("--certificate-dir", type=Path, default=CERTIFICATES_DIR)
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
                        help="a deliberately flat, unarticulated measurement MIDI "
                             "(measure_key_evenness --scale-mid): waives the render gate's "
                             "moving-CC and arm-presence rules. The foreign-arm and patch "
                             "rules always run, and a velocity voice (harpsichord, organ, "
                             "recorder) never needs it")
    parser.add_argument("--report-progress", action="store_true",
                        help="emit structured render progress for Composer")
    add_retired_target(parser)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    _report_render_progress("preparing", enabled=args.report_progress)

    assert args.mid or args.genre, "give --mid or --genre to render"
    # Every render plays through a consort (the --template clone-one route was deleted,
    # operator ruling 2026-09-16): a --mid with none is refused here, before its MIDI is read;
    # a --genre whose brief resolves none is refused in _compose, before anything is composed.
    assert not args.mid or args.consort, no_consort_refusal(f"--mid {args.mid}")
    out_flac: Path = args.out.resolve()
    out_flac.parent.mkdir(parents=True, exist_ok=True)

    resolved = None
    if args.mid:
        mid_path: Path = args.mid
    else:
        mid_path, resolved = _compose(args)
    mid = mido.MidiFile(str(mid_path))
    # The temperament (#0366, #0469). Sforzando's Scala microtuning never reaches the audio, so
    # every voice loads its patch tuned key by key to reaper.yaml's temperament.
    from mix.reaper_host import load_reaper_host
    host = (load_reaper_host(args.reaper_config) if args.reaper_config
            else load_reaper_host())
    bpm: float = _tempo_bpm(mid)
    ppq: int = mid.ticks_per_beat

    # The consort comes from the composed brief (the genre's own, or the --consort that
    # overrode it) OR, on the --mid path (no compose), directly from --consort -- so an
    # existing .human.mid renders through its consort's per-voice fx_sources without
    # recomposing.
    consort_name: str = resolved.consort if resolved is not None else args.consort
    from mix.consort import load_consort
    # voice_count from the composed brief, else the sounding voices of the .mid.
    voice_count: int = (
        resolved.voice_count if resolved is not None
        else len(_voice_tracks(mid)))
    from mix.consort_layouts import canonical_consort_name, resolve_layout
    consort_name = canonical_consort_name(consort_name)
    requested_layout = resolved.consort_layout if resolved is not None else args.consort_layout
    consort_layout, _ = resolve_layout(consort_name, voice_count=voice_count, layout=requested_layout)
    binding, consort_mix = load_consort(consort_name, voice_count=voice_count, layout=consort_layout)
    certificate_dir = args.certificate_dir
    if args.reaper_config is None:
        from composer.build_reaper_pack import CACHE, portable_host
        host = portable_host(host, tuple(mix.name for mix in consort_mix.mixes))
        if certificate_dir == CERTIFICATES_DIR:
            certificate_dir = CACHE / "certificates"
    temperament: Temperament = host_temperament(host)
    logger.info("temperament %s, tuned into each voice's patch", temperament.label)
    # The render gate, before anything is written (_consort_specs writes the tuned patch copies).
    assert_render_speaks(host=host, consort_name=consort_name, consort_mix=consort_mix, mid=mid,
                         only_voice=args.voice, flat_ok=args.allow_flat_dynamics)
    specs, base_nodes = _consort_specs(
        host, consort_name, consort_mix, mid, args.voice, temperament, calibrate=True)
    reverb_nodes: list[Node] | None = None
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
        # buried in the plugin's base64 state, which goes stale whenever the checkout
        # moves (#0240, #0470). The render points it at the IR of the same name in ir/
        # beside the bus, on this machine, and never trusts the committed path.
        bus_text, ir = render_bus_text(rpp_path=reverb_rpp)
        logger.info("reverb IR %s (room %s)", ir, consort_mix.reverb_room or "default")
        reverb_nodes = parse_rpp(bus_text)

    project: str = build_project(
        base_nodes=base_nodes, specs=specs, out_flac=out_flac, bpm=bpm, ppq=ppq,
        render_bits=host.render_bits(), tail_ms=host.tail_ms, reverb_nodes=reverb_nodes)
    rpp_path: Path = out_flac.with_suffix(".rpp")
    rpp_path.write_text(project, encoding="utf-8")
    logger.info("wrote project %s (%d voice track(s)%s)", rpp_path, len(specs),
                ", +reverb bus" if reverb_nodes is not None else "")

    if args.no_render:
        logger.info("--no-render: skipping REAPER; inspect %s", rpp_path)
        return
    # A missing IR hangs a automated render on a modal dialog, or renders it dry (#0240): read
    # the IR back out of the project REAPER will open, and refuse before invoking it.
    if reverb_nodes is not None:
        assert_impulse_response_present(rpp_text=project, where=str(rpp_path))
    if args.reaper_config is None:
        from certify_temperament import certify_host
        from mix.consort_layouts import certificate_owner
        from publisher.certificate_io import certificate_path, read_certificate
        from publisher.temperament_certificate import key_difference

        owner = certificate_owner(consort_name, consort_layout)
        path = certificate_path(certificate_dir, owner)
        current = consort_key(host=host, consort_name=consort_name, binding=binding,
                              consort_mix=consort_mix, temperament=temperament)
        if not path.is_file() or key_difference(read_certificate(path, consort=owner).key, current):
            _report_render_progress("certifying", enabled=args.report_progress)
            logger.info("Measuring the local %s temperament certificate in REAPER. THIS WILL TAKE A MOMENT...", owner)
            assert certify_host(host, consort_name, consort_layout, binding, consort_mix, certificate_dir) == 0, (
                f"The REAPER probe failed for {owner}. See its measured readings at {path}.")
    # Every render is certified in temperament before REAPER runs (#0412).
    assert_render_in_temperament(
        host=host, consort_name=consort_name, binding=binding, consort_mix=consort_mix, consort_layout=consort_layout, certificate_dir=certificate_dir,
        project=project, temperament=temperament)
    run_reaper(host, rpp_path, out_flac, normalize=not args.no_normalize,
               report_progress=args.report_progress)


if __name__ == "__main__":
    main()
