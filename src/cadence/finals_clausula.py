"""Is a two-line Bach final a CADENCE in its own two lines? (the landing frame's authentic gate)

A two-voice piece closes on the LANDING FRAME of a real Bach final (`finals_geometry.landing_voice_lines`):
the voice sounding the top of the final sonority and the voice sounding its bottom, every inner voice
dropped. The vocabulary's premise is that this pair IS the cadential clausula. It is not wherever the
cadence lived in the voices the reduction drops. An Orgelbuechlein chorale prelude (BWV 604) keeps the
chorale tune's tonic, held seven beats, over a pedal climbing vi-vii-I: its plagal close went with the
alto and tenor. An organ prelude's tonic pedal (BWV 531, 535, 536, 541) keeps one held bass under a
soprano scale. Stamped into duetto D/37 and A/1005, BWV 604 was blind Bob's worst fault in the piece:
"no root-position V-I ... the tonic bass arrives on beat 2 by B-C#-D".

The corpus fact the gate states: of Bach's 19 two-voice inventions and duetti (BWV 772-786, 802-805;
`canonical.db`, measured 2026-09-29), 18 reach the final tonic in the bass by a step FROM THE DOMINANT
ROOT, usually the octave drop; BWV 777 arpeggiates the tonic through its last bar instead. All 19 arrive
on a main beat, 14 on the downbeat. `states_authentic_bass` asks it of the drawn
bass: inside its closing TONIC REGION -- the trailing run of notes on the tonic triad, which holds
Bach's arpeggiated tonic after the arrival as well as the dominant root itself (the triad's fifth) --
the bass steps from the dominant root to the tonic root. Over the two-line vocabulary 149 of the 179
drawable finals pass. Each of the 30 refused reaches its tonic some other way: a leading-tone or
supertonic bass, a scale, a held pedal, the subdominant. At the imitative Form's own request (4/4, a
16th surface) every pass is a root-position V-I, read note by note.

The pair must also SOUND THE LEADING TONE (`states_leading_tone`). A bass that steps 5-1 under a dominant whose third
lived in a dropped voice is a bare fifth: the Scarborough partite closed on BWV 1002's frame, a minor-key `E F# B`
under `C# C# B B`, and blind Bob heard it "modal (no C sharp, a repeated E)" (2026-10-06). All 19 of Bach's two-voice
inventions and duetti sound the leading tone in their own two lines in their last two bars, 17 in the last bar
(canonical.db). Of the 6 drawable minor 3/4 quaver frames, 3 do not (1067, 1002, 814). At the inventions'
semiquaver surface every metre keeps at least one frame that does.

And the pair ARRIVES TOGETHER (`arrives_together`): the bass is on the tonic when the top's last note strikes. The
frame reads each note to the next onset, so a bass that RESTS on Bach's final downbeat (BWV 839, the tonic in the
dropped inner voice) became a dominant held under the final -- a six-four, the root a beat late (blind Bob, the
partite's next draw). Of every authentic frame drawable in any metre and surface, it refuses 839 alone.

Scope (operator ruling 2026-09-29): the imitative Form's two-voice close -- invention and duetto --
asks it (`CompositionModel.final_frame_authentic`). A prelude may close over a pedal and the canons are
closed; neither asks.
"""

# The tonic-triad pitch classes a closing line may land on, relative to the tonic: root, third and
# fifth. Minor admits BOTH the natural third (3) and the raised Picardy third (4).
_MAJOR_TRIAD_PCS: frozenset[int] = frozenset({0, 4, 7})
_MINOR_TRIAD_PCS: frozenset[int] = frozenset({0, 3, 4, 7})
_MODES: frozenset[str] = frozenset({"major", "minor"})
_TONIC_ROOT: int = 0      # pitch class of the tonic, relative to itself
_DOMINANT_ROOT: int = 7   # pitch class of the dominant's root, relative to the tonic
_LEADING_TONE: int = 11   # pitch class of the leading tone (in minor the RAISED seventh), relative to the tonic


def tonic_triad_pcs(mode: str) -> frozenset[int]:
    """The tonic-triad pitch classes (relative to the tonic) a line may close on."""
    assert mode in _MODES, f"tonic_triad_pcs: mode must be one of {sorted(_MODES)}, got {mode!r}"
    return _MAJOR_TRIAD_PCS if mode == "major" else _MINOR_TRIAD_PCS


def states_authentic_bass(bass: tuple, *, tonic_pc: int, mode: str) -> bool:
    """True when the ``bass`` line of (onset, dur, midi) notes reaches its final tonic from the dominant
    root: inside its closing tonic region it steps from the dominant root to the tonic root.

    The region is the longest run of tonic-triad notes ending the line. Bach's own closes arpeggiate
    the tonic after arriving (BWV 819: 5 5 1 | 5 3 1), and the dominant root is the triad's fifth, so
    the arrival sits INSIDE that run rather than at its start. A bass whose region never makes the step
    -- a held tonic pedal, or a run entered by the leading tone -- states no V-I in its own lines."""
    triad: frozenset[int] = tonic_triad_pcs(mode)
    degrees: list[int] = [(midi - tonic_pc) % 12 for _onset, _dur, midi in bass]  # lawcheck: L028 pc relative to the tonic
    start: int = len(degrees)
    while start > 0 and degrees[start - 1] in triad:
        start -= 1
    region: list[int] = degrees[start:]
    return any(a == _DOMINANT_ROOT and b == _TONIC_ROOT for a, b in zip(region, region[1:]))


def arrives_together(lines: tuple, *, tonic_pc: int) -> bool:
    """True when the pair ARRIVES together: whatever the bass (``lines[1]``) sounds as the top's last note
    (``lines[0]``) strikes is the tonic. BWV 839's frame failed it: in Bach the bass's dominant is a crotchet and RESTS
    on the final downbeat while the inner voice the frame drops sounds the tonic chord, but the frame holds the
    dominant to the bass's next onset -- a six-four under the final, the root a beat late (blind Bob, 2026-10-06,
    the Scarborough partite). It refuses 839 alone of every authentic frame drawable in any metre or surface."""
    top, bass = lines
    arrival = top[-1][0]
    sounding: list[int] = [midi for onset, dur, midi in bass if onset <= arrival < onset + dur]
    return bool(sounding) and all((midi - tonic_pc) % 12 == _TONIC_ROOT  # lawcheck: L028 pc relative to the tonic
                                  for midi in sounding)


def states_leading_tone(lines: tuple, *, tonic_pc: int) -> bool:
    """True when either of the pair's ``lines`` of (onset, dur, midi) notes sounds the leading tone -- in minor the
    raised seventh. Without it the dominant over the 5-1 bass is a bare fifth and the close is heard modal."""
    return any((midi - tonic_pc) % 12 == _LEADING_TONE  # lawcheck: L028 pc relative to the tonic
               for line in lines for _onset, _dur, midi in line)
