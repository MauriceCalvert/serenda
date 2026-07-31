"""A movement's title and the witness for its ordinal (E15, E2). Pure.

The title is taken in the order **catalogue -> MIDI track name -> filename**. No source
covers the corpus, so the ORDER is what matters, not a choice between them: over 1226
canonical movements the filename supplies 823 (67%), a `<...>` title in the track-0 name
288 (23%), a catalogue movement record 184 (15%), and 147 (12%) have none of the three.
An untitled movement is a real answer, which is why `none` is in the authority roster.

**The filename ranks last because it is the only source that makes no checkable claim
about what it is.** It is the one that mislabelled four movements (finding 0217), and it
carries ordinal prefixes (`6.Gigue`) and typos (`Passagio`).

**The track name outranks it because it states its own identity and can therefore be
audited**: a track-0 name reads `BWV.827/3  Partita #3 <Corrente>`, and of the 288 that
carry a `<...>` title, 238 assert a BWV and ordinal matching the movement they sit on.
That is also what makes it the best witness for the ORDINAL -- `BWV.812/6` states the
position outright, which no filename does.

Where the name's own claim contradicts the movement, the loader REPORTS rather than
silently preferring one. Most of the residue is not disagreement -- `BWV.812/6 <Gigue>`
on corpus ordinal 5 is the name giving the *published* ordinal where the file merged
Menuet I and II -- and genuine sloppiness is rare.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_CLAIM = re.compile(r"BWV\.?\s?(\d+[a-z]?)\s*/\s*(\d+)", re.IGNORECASE)
_ANGLED = re.compile(r"<([^>]*)>")


@dataclass(frozen=True)
class NameClaim:
    number: str | None      # the BWV the track name asserts
    ordinal: int | None     # the movement position it asserts
    title: str              # the <...> title, '' when the name carries none


@dataclass(frozen=True)
class TitlePlan:
    title: str
    authority: str          # 'catalogue' | 'track_name' | 'filename' | 'none'


def read_track_name(name: str) -> NameClaim:
    """What a MIDI track name asserts about itself."""
    claim = _CLAIM.search(name)
    angled = _ANGLED.search(name)
    return NameClaim(
        number=None if claim is None else claim.group(1),
        ordinal=None if claim is None else int(claim.group(2)),
        title="" if angled is None else angled.group(1).strip())


def plan_title(*, from_catalogue: str, from_track_name: str,
               from_filename: str) -> TitlePlan:
    """The first source that speaks, in E15's order."""
    for title, authority in ((from_catalogue.strip(), "catalogue"),
                             (from_track_name.strip(), "track_name"),
                             (from_filename.strip(), "filename")):
        if title:
            return TitlePlan(title=title, authority=authority)
    return TitlePlan(title="", authority="none")


def ordinal_disagreement(*, claim: NameClaim, number: str, ordinal: int) -> str:
    """'' when the track name does not contradict the movement, else the sentence.

    A name that asserts nothing cannot disagree, and a name asserting ANOTHER work's
    number is describing a different piece of music rather than contradicting this one.
    """
    if claim.number is None or claim.ordinal is None:
        return ""
    if claim.number.lower() != number.lower():
        return ""
    if claim.ordinal == ordinal:
        return ""
    return (f"track name claims BWV {claim.number}/{claim.ordinal}, movement is "
            f"ordinal {ordinal}")
