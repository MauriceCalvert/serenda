# Degree convention: 1-based (tonic=1, leading tone=7)

"""How the passage engine CONDITIONS the harmonic walk on its frame (`docs/Tier3_Design/violin_prelude.md`
S11.4, S11.6; `cello_prelude_passage.md` S5.4 G5, G7, G8, G12, G13): `admits`, `guarded`, `unheld` and `plain`,
the four things `solo_line_walk_rules.bar_rules` and `solo_line_quality.applied_dominants` take from a line
engine. This module defines `admits`, `guarded` and `plain`; `unheld` reads the frame's pedals and their
`pedal_holds` rules, so `solo_line_frame_keys.walk_guards` defines it, over `guarded_bars` here.

`admits` narrows a bar to the roots the passage's SURFACE can stand on there, read as the grid will realise
each chord (`realised_triad`: the natural triad, but a minor key's V is the true dominant --
`theory.grid_harmony`, never restated here):

  * a section's first bar keeps to its `anchor` degree (the departure's V of X, a pin passage's I);
  * a PIN bar admits a root only if (1) its chord holds the walker's note and (2) it leaves the other rank
    O a pitch -- a member on the far side of the pin from the walker, never the pin's or the walker's
    pitch, inside the compass and under the apex; under `other: distinct` never their pitch CLASS either
    (`other_pitches`, G7);
  * a FALL bar admits a root only if its chord has a voicing by the slice's `fall` rule, `spacing` semitones
    or more above the bass and under the apex (`voiced`, over `fall_voicings`, the one definition the surface's
    re-fit and its free bass choose among, G5, G12): `complete`, its three members, one each; `six_five`, the
    same, but where a FREE bass ENTERS on its chord's third -- a dominant's leading tone -- the ranks sound the
    root, the fifth and the minor seventh above the root, never the bass's pitch class (the V6 is a V6/5, C2
    S5a); where the bass is free, above some member in the compass -- on the passage's first bar a member the
    `departure_bass` rule lets it enter on (`bass_classes`: any member, or the chord's third, G8).

(2) and the voicing are the free ranks having a pitch (`ranks_hold`): the plan census holds every
walk to them bar by bar, and admitting on them is what makes that true by construction. `guarded` is every
fall bar but each passage's first (two identical fall bars can only come from a hold, and the guard refuses
a second consecutive one); `unheld` maps each guarded bar of a fall over a pedal whose `pedal_holds` rule
refuses some hold to the roots no hold may enter it on at all (a bar refusing none is not named); `plain` is
every bar outside the sections the frame lets carry an applied dominant.
"""
from __future__ import annotations

from collections.abc import Iterable
from itertools import combinations

from common.domain_frame import FIGURES, SIDES, Passage
from common.domain_frame_rules import PassageRules
from common.domain_model_parts import PITCH_CLASSES
from composition_model.solo_line_walk_anchors import NUMERALS, natural_scale
from theory.grid_harmony import dominant_triad_pcs, triad_pcs
from theory.harmony_scale import parse_key

FAR = "far"                  # `passages.yaml` other: never the pin's or the walker's pitch (V1's)
DISTINCT = "distinct"        # `passages.yaml` other: never their pitch class either (G7)
OTHERS = (FAR, DISTINCT)     # the rules `other_pitches` implements
COMPLETE = "complete"        # `passages.yaml` fall: every member once above the bass (C1's, the violin's)
SIX_FIVE = "six_five"        # `passages.yaml` fall: the same, but a free bass entering on its third under a V6/5
FALLS = (COMPLETE, SIX_FIVE)  # the rules `fall_voicings` implements
NEAREST = "nearest"          # `passages.yaml` departure_bass.member: any chord member (V1's)
THIRD = "third"              # `passages.yaml` departure_bass.member: the chord's third (G8)
MEMBERS = (NEAREST, THIRD)   # the rules `bass_classes` implements
_FALL, _PIN = FIGURES
_BELOW = SIDES[0]
DOMINANT_INDEX = NUMERALS.index("V")    # the dominant's index on a natural scale; the one definition
_MINOR = "minor"
_FIFTH = 7                   # semitones from a triad's root to its fifth
_THIRDS = (3, 4)             # semitones from a triad's root to its minor and its major third
_SEVENTH = 10                # semitones from a root to the minor seventh above it


def realised_triad(*, key: str, root: int) -> frozenset[int]:
    """The pitch classes `root`'s chord sounds in `key`, as the grid realises it."""
    at = natural_scale(parse_key(key)).index(root)
    if parse_key(key)[1] == _MINOR and at == DOMINANT_INDEX:
        return dominant_triad_pcs(key)
    return triad_pcs(key, at + 1)


def other_pitches(*, members: frozenset[int], passage: Passage, bar: int, floor: int, apex: int,
                  other: str) -> tuple[int, ...]:
    """O's admissible pitches at `bar` of a pin passage under a chord of these pitch classes -- the realised
    triad where the walk admits a root, the grid slot's own chord where the surface re-fits O -- by the
    `other` rule: `far` excludes the pin's and the walker's pitches, `distinct` their pitch classes (G7)."""
    assert other in OTHERS, f"`other` is one of {OTHERS}, the rules the conditioning implements; got {other!r}"
    pin, walker = passage.pin, passage.walker[bar - passage.first_bar]
    low, high = (pin + 1, apex - 1) if passage.side == _BELOW else (floor, pin - 1)
    taken = {pin % PITCH_CLASSES, walker % PITCH_CLASSES} if other == DISTINCT else set()  # lawcheck: L028 pc fold
    return tuple(p for p in range(low, high + 1)
                 if p % PITCH_CLASSES in members - taken and p not in (pin, walker))  # lawcheck: L028 pitch-class fold


def voicings(*, members: frozenset[int], bass: int, apex: int, spacing: int,
             upper: frozenset[int] | None = None) -> tuple[tuple[int, ...], ...]:
    """Every voicing of a chord of these pitch classes over `bass`: as many ranks as it has members, rising,
    `spacing` semitones or more above the bass and under the apex (G5), sounding exactly the pitch classes
    `upper` -- the chord's members, one each (COMPLETE), when None -- lowest first, so the first is the close
    voicing."""
    sounds = members if upper is None else upper
    pool = [p for p in range(bass + spacing, apex) if p % PITCH_CLASSES in sounds]  # lawcheck: L028 pitch-class fold
    return tuple(v for v in combinations(pool, len(members))
                 if {p % PITCH_CLASSES for p in v} == sounds)  # lawcheck: L028 pitch-class fold


def fall_voicings(*, members: frozenset[int], bass: int, entering: bool, apex: int, spacing: int,
                  fall: str) -> tuple[tuple[int, ...], ...]:
    """A fall bar's voicings over `bass` by the slice's `fall` rule (G12): `complete`, the chord's members, one
    each; `six_five`, the same, but where a free bass ENTERS (`entering`, its passage's first bar) on the chord's
    third, the root, the fifth and the minor seventh above the root, one each -- never the bass's pitch class
    (C2 S5a). A V6/5 is a DOMINANT's, so under `six_five` an entering bass's chord must read a unique root and,
    where the bass is its third, a major one: anything else refuses, naming the fix -- never a quiet `complete`."""
    assert fall in FALLS, f"`fall` is one of {FALLS}, the rules a fall's voicing implements; got {fall!r}"
    if fall == COMPLETE or not entering:
        return voicings(members=members, bass=bass, apex=apex, spacing=spacing)
    rooted = _rooted(members=members)
    assert len(rooted) == 1 and (rooted[0][1] != bass % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
                                 or (rooted[0][1] - rooted[0][0]) % PITCH_CLASSES == _THIRDS[-1]), (  # lawcheck: L028
        f"`fall: {SIX_FIVE}` voices a free bass entering on its chord's third as a V6/5, a DOMINANT's, but the chord "
        f"{sorted(members)} entered over MIDI {bass} is not a major triad over its third (its (root, third) readings: "
        f"{rooted}) -- anchor the passage's first bar on the key's V (`anchor: departure`), or state "
        f"`fall: {COMPLETE}`")
    (root, third), = rooted
    upper = (members - {third} | {(root + _SEVENTH) % PITCH_CLASSES}  # lawcheck: L028 pitch-class fold
             if third == bass % PITCH_CLASSES else None)  # lawcheck: L028 pitch-class fold
    return voicings(members=members, bass=bass, apex=apex, spacing=spacing, upper=upper)


def _rooted(*, members: frozenset[int]) -> list[tuple[int, int]]:
    """(root, third) for each member r whose fifth and exactly one of whose thirds are members: one pair where the
    chord has a unique root (a major or minor triad), none for a diminished one."""
    thirds = {r: [(r + t) % PITCH_CLASSES for t in _THIRDS if (r + t) % PITCH_CLASSES in members]  # lawcheck: L028
              for r in members if (r + _FIFTH) % PITCH_CLASSES in members}  # lawcheck: L028 pitch-class fold
    return [(r, found[0]) for r, found in thirds.items() if len(found) == 1]


def bass_classes(*, members: frozenset[int], member: str) -> frozenset[int]:
    """The pitch classes a free bass may ENTER on under a chord of these pitch classes (G8): any member
    (`nearest`), or the chord's THIRD (`third`) -- its root read from the chord's own pitch classes as the one
    member r with r's fifth and exactly one of its thirds also members, asserted unique (L021), so a minor
    third is read as surely as a major one."""
    assert member in MEMBERS, f"`departure_bass.member` is one of {MEMBERS}; got {member!r}"
    if member == NEAREST:
        return members
    found = _rooted(members=members)
    assert len(found) == 1, (
        f"the chord {sorted(members)} has no unique root (a member with its fifth and one third), so it has no "
        f"third for a free bass to enter on; found {[root for root, _third in found]}")
    return frozenset({found[0][1]})


def voiced(*, members: frozenset[int], bass: int | None, floor: int, apex: int, spacing: int,
           classes: frozenset[int], fall: str, entering: bool) -> bool:
    """Whether a chord of these pitch classes has a voicing by the `fall` rule above `bass` -- or, a free bass
    (None), above some pitch of `classes` in the compass, `entering` on its passage's first bar or not."""
    basses = [bass] if bass is not None else [
        p for p in range(floor, apex) if p % PITCH_CLASSES in classes]  # lawcheck: L028 pitch-class fold
    return any(fall_voicings(members=members, bass=low, entering=entering, apex=apex, spacing=spacing, fall=fall)
               for low in basses)


def ranks_hold(*, key: str, root: int, passage: Passage, bar: int, floor: int, apex: int,
               rules: PassageRules) -> bool:
    """Whether every FREE rank of `passage` has a pitch at `bar` under `root`, by the slice's passage rules: a
    free bass enters, on its passage's first bar, on a member `departure_bass.member` admits, and stands on any
    member after (G8)."""
    members = realised_triad(key=key, root=root)
    if passage.figure == _FALL:
        entering = passage.bass is None and bar == passage.first_bar
        classes = bass_classes(members=members, member=rules.departure_member) if entering else members
        return voiced(members=members, bass=passage.bass, floor=floor, apex=apex, spacing=rules.spacing,
                      classes=classes, fall=rules.fall, entering=entering)
    return bool(other_pitches(members=members, passage=passage, bar=bar, floor=floor, apex=apex, other=rules.other))


def walker_holds(*, key: str, root: int, passage: Passage, bar: int) -> bool:
    """Condition (1): `root`'s chord holds the walker's note at `bar` of a pin passage."""
    return passage.walker[bar - passage.first_bar] % PITCH_CLASSES in realised_triad(key=key, root=root)


def frame_admits(*, keys: tuple[str, ...], passages: tuple[Passage, ...], anchors: dict[int, str], floor: int,
                 apex: int, rules: PassageRules) -> dict[int, frozenset[int]]:
    """Bar -> the roots it admits, for every bar a passage covers or an anchor fixes, under the slice's passage
    `rules`. `keys` is each bar's key (index 0 is bar 1); `anchors` maps each bar a section fixes -- its first by
    `anchor`, its last by `lands` (`solo_line_frame_keys.section_anchors`) -- to its degree numeral."""
    out: dict[int, frozenset[int]] = {}
    for bar, numeral in anchors.items():
        out[bar] = frozenset({natural_scale(parse_key(keys[bar - 1]))[NUMERALS.index(numeral)]})
    for passage in passages:
        for bar in range(passage.first_bar, passage.last_bar + 1):
            key = keys[bar - 1]
            roots = out.get(bar, frozenset(natural_scale(parse_key(key))))
            out[bar] = frozenset(r for r in roots if ranks_hold(
                key=key, root=r, passage=passage, bar=bar, floor=floor, apex=apex, rules=rules) and (
                passage.figure == _FALL or walker_holds(key=key, root=r, passage=passage, bar=bar)))
    return out


def guarded_bars(*, passages: tuple[Passage, ...]) -> frozenset[int]:
    """Every fall bar but each fall passage's first."""
    return frozenset(bar for p in passages if p.figure == _FALL for bar in range(p.first_bar + 1, p.last_bar + 1))


def plain_bars(*, bars: int, applied: Iterable[tuple[int, int]]) -> frozenset[int]:
    """Every bar outside the (first, last) spans that may carry an applied dominant."""
    return frozenset(range(1, bars + 1)) - {bar for first, last in applied for bar in range(first, last + 1)}
