"""The render gate: every voice speaks its patch's dialect, and the patch speaks what its mix declares.

A voice's MIDI dialect -- loudness by note velocity or on a CC, articulation by note length or by
switch keys -- is a property of the PATCH that plays it, declared by the instrument mix its consort
seats it on (``mix.instrument_mix``: ``target`` and ``keyswitch``). Two things can still disagree
with that declaration, and each is heard as a wrong render, never as an error:

- the MIDI: a ``.human.mid`` written for another patch arms switch keys this patch plays as full-level
  NOTES (the violin's 36/40 on the Philharmonia cello, whose switches are 24/25), a cc voice whose
  dynamic curve never reached the file sits dead-flat on one layer (#0486, ported), and a keyswitch
  voice with no arms plays its default switch throughout;
- the patch: a mix declaring a CC the patch does not read, a velocity dialect on a patch whose loudness
  rides a CC (every note at the resting CC -- #0486 declared wrongly), or switch keys outside the
  patch's switch range.

``assert_voice_speaks`` judges the MIDI, ``assert_patch_speaks`` the patch. ``tools/reaper_render.py``
runs both for every rendered voice BEFORE it builds the project (which writes the tuned patch copies),
so a refused render has no side effect. Arms and played notes are told apart by the reserved arm
velocity (``midi.midi_played``); the patch is read in full scope (``publisher.sfz_regions``).

This replaces ``reaper_render.assert_dynamics_present`` (2026-09-29, the Philharmonia cello landing,
phase B), which asked one question of every voice alike -- is there a moving CC1? -- so it refused
every keyboard render unless the operator lifted it, and every edge that composed with no ``--target``
lifted it (the reversal of archived #0488's "no target lifts the guard").
"""
import re

import mido

from humanisation.target import RenderTarget
from midi.midi_played import is_played_note_on, is_switch_arm
from mix.instrument_mix import InstrumentMix
from publisher.sfz_regions import sfz_key, sfz_regions

# The span a voice must carry its dynamics and its arms over: its first sounding notes.
_DYNAMICS_CHECK_NOTES: int = 100
# An opcode through which a CC changes loudness: a gain / amplitude / volume ride, or a
# crossfade between layers. A condition on a CC (the piano's locc64/hicc64 pedal) is not one.
_LOUDNESS_OPCODE: re.Pattern[str] = re.compile(
    r"(?:gain|amplitude|volume)_(?:on)?cc(\d+)|xf(?:in|out)_(?:lo|hi)cc(\d+)")


def switch_arms(track: mido.MidiTrack) -> list[int]:
    """The keys this track ARMS, one per arm, in file order."""
    return [msg.note for msg in track if is_switch_arm(msg)]


def _opening(track: mido.MidiTrack) -> list[mido.Message]:
    """The track's messages up to and including its `_DYNAMICS_CHECK_NOTES`-th sounding note."""
    out: list[mido.Message] = []
    played: int = 0
    for msg in track:
        out.append(msg)
        played += is_played_note_on(msg)
        if played >= _DYNAMICS_CHECK_NOTES:
            break
    return out


def assert_voice_speaks(track: mido.MidiTrack, mix: InstrumentMix, *, voice: int, consort: str,
                        flat_ok: bool) -> None:
    """Refuse a voice whose MIDI does not speak its patch's dialect: a switch arm outside its mix's
    map (always); and, unless *flat_ok*, a cc voice whose dynamic CC does not move over its opening,
    or a keyswitch voice that arms nothing there. *flat_ok* is for a deliberately flat, unarticulated
    measurement MIDI (``tools/measure_key_evenness.py --scale-mid``); it never waives a foreign arm."""
    where: str = f"voice {voice + 1} of consort {consort!r} (mix {mix.name!r}, target {mix.target.name!r})"
    foreign: list[int] = sorted(set(switch_arms(track)) - set(mix.keyswitch.values()))
    assert not foreign, (
        f"{where}: the MIDI arms switch keys {foreign}, which this patch's map "
        f"{sorted(set(mix.keyswitch.values()))} does not hold, so the patch would SOUND them as notes. The "
        f".human.mid was written for another patch (an old --target render, or one humanised with no "
        f"consort): re-humanise it through the consort (tools/humanise_midi.py IN OUT --consort "
        f"{consort}), or recompose")
    if flat_ok:
        return
    opening: list[mido.Message] = _opening(track)
    moving: set[int] = {m.value for m in opening
                        if m.type == "control_change" and m.control == mix.target.dynamic_cc}
    assert mix.target.dynamic_mode != "cc" or len(moving) >= 2, (
        f"{where}: no moving CC{mix.target.dynamic_cc} over its first {_DYNAMICS_CHECK_NOTES} sounding "
        f"notes (values {sorted(moving)}), and this patch's loudness rides that CC, so the render would "
        f"be dead-flat. Compose it, or humanise it with --consort, so its dynamic curve is written")
    assert mix.target.artic_mode != "keyswitch" or any(is_switch_arm(m) for m in opening), (
        f"{where}: arms no switch key over its first {_DYNAMICS_CHECK_NOTES} sounding notes, so every "
        f"note would play the patch's default switch. Compose it, or humanise it with --consort, so "
        f"its articulation is armed")


def loudness_ccs(regions: list[dict[str, str]]) -> frozenset[int]:
    """Every CC through which the patch's regions change loudness (`_LOUDNESS_OPCODE`)."""
    found: set[int] = set()
    for region in regions:
        for name in region:
            match: re.Match[str] | None = _LOUDNESS_OPCODE.fullmatch(name)
            if match is not None:
                found.add(int(match[1] or match[2]))
    return frozenset(found)


def switch_keys(regions: list[dict[str, str]]) -> frozenset[int]:
    """The union of the regions' keyswitch ranges (``sw_lokey``..``sw_hikey``)."""
    keys: set[int] = set()
    for region in regions:
        assert ("sw_lokey" in region) == ("sw_hikey" in region), (
            f"a region declares half a keyswitch range (sw_lokey={region.get('sw_lokey')}, "
            f"sw_hikey={region.get('sw_hikey')}); declare both, or neither")
        if "sw_lokey" in region:
            keys.update(range(sfz_key(region["sw_lokey"]), sfz_key(region["sw_hikey"]) + 1))
    return frozenset(keys)


def assert_patch_speaks(mix: InstrumentMix, patch_text: str, where: str) -> None:
    """Refuse a patch that does not speak the dialect *mix* declares for it: a cc target's CC must
    change the patch's loudness, and a velocity target's patch may ride no CC; a keyswitch target's
    patch must hold every key the mix arms in its switch range, and a duration target's patch may
    have no switch range (every note would play its default switch). *where* names the patch."""
    regions: list[dict[str, str]] = sfz_regions(patch_text)
    loud: frozenset[int] = loudness_ccs(regions)
    keys: frozenset[int] = switch_keys(regions)
    target: RenderTarget = mix.target
    fix: str = (f"declare the dialect this patch speaks in data/humanisation/mix/{mix.name}.yaml "
                f"(`target:`, `keyswitch:`), or load the patch the mix was written for (reaper.yaml "
                f"fx_sources)")
    assert target.dynamic_mode != "cc" or target.dynamic_cc in loud, (
        f"{where}: mix {mix.name!r} declares loudness on CC{target.dynamic_cc} (target "
        f"{target.name!r}), but the patch changes loudness on CC {sorted(loud)} -- {fix}")
    assert target.dynamic_mode == "cc" or not loud, (
        f"{where}: mix {mix.name!r} declares loudness by velocity (target {target.name!r}), but the "
        f"patch rides CC {sorted(loud)}, so every note would sit at its resting CC -- {fix}")
    armed: set[int] = set(mix.keyswitch.values())
    assert target.artic_mode != "keyswitch" or (keys and armed <= keys), (
        f"{where}: mix {mix.name!r} arms switch keys {sorted(armed)}, but the patch's switch range is "
        f"{sorted(keys) or 'empty'}, so they would sound as notes -- {fix}")
    assert target.artic_mode == "keyswitch" or not keys, (
        f"{where}: mix {mix.name!r} selects articulation by note length (target {target.name!r}), but "
        f"the patch switches on keys {sorted(keys)}, so every note would play its default switch -- {fix}")
