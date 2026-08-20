"""ScoreHeader.display_title(): the engraved-title derivation the LilyPond and
MusicXML backends now share (score_types.ScoreHeader).

The engraved title is always "<name> in <Home key>": <name> is the explicit
`title` (underscores read as spaces) when set, else the genre name. The " in
<Key>" tail is ALWAYS appended, so a genre that names a clean title still reads
"<name> in <Key>" and follows a transposition (operator 2026-08-20).

Falsifiable. Each case rejects a specific wrong implementation:
  * ignoring `title` and always deriving           -> check_explicit_title_overrides_the_derived_default
  * engraving the raw token with its underscores    -> check_display_title_reads_underscores_as_spaces
  * dropping the "in <Key>" tail from a set title   -> check_explicit_title_still_carries_the_key
  * hard-coding the key instead of tracking it      -> check_explicit_title_tracks_the_home_key
  * a title-less score changing from the old string -> check_display_title_derives_from_genre_and_key_when_unset
"""
from fractions import Fraction

from common.testing.dto_builders import a_scoring
from output.score_types import KeyRegion, ScoreHeader


def _header(*, genre: str = "prelude", home_key: str = "D",
            title: str | None = None) -> ScoreHeader:
    return ScoreHeader(
        home_key=home_key, metre=(4, 4), total_bars=8, anacrusis=Fraction(0),
        scoring=a_scoring(), genre=genre, tempo_term=None, tempo_bpm=120,
        composer="Serenda 26/08/19",
        key_regions=(KeyRegion(start_bar=1, end_bar=8, key=home_key),),
        span_marks=(),
        title=title,
    )


def check_display_title_derives_from_genre_and_key_when_unset() -> None:
    # The historical default is preserved exactly, so every title-less score is
    # byte-identical: "<Genre.title()> in <home_key>".
    assert _header(genre="prelude", home_key="D", title=None).display_title() == "Prelude in D"


def check_explicit_title_still_carries_the_key() -> None:
    header = _header(genre="prelude", home_key="D", title="La_Ronde_des_Lutins")
    # The operator's human name, with the " in <Key>" tail always appended.
    assert header.display_title() == "La Ronde des Lutins in D"


def check_explicit_title_tracks_the_home_key() -> None:
    # The key tail is NOT hard-coded: the same title in G reads "in G".
    assert _header(genre="prelude", home_key="G", title="Moto_Perpetuo").display_title() == "Moto Perpetuo in G"


def check_display_title_reads_underscores_as_spaces() -> None:
    # The house convention (publisher.naming.piece_title uses the same rule):
    # the stem-friendly underscore token engraves as spaces.
    assert "_" not in _header(title="Moto_Perpetuo").display_title()
    assert _header(title="Moto_Perpetuo").display_title() == "Moto Perpetuo in D"


def check_explicit_title_overrides_the_derived_default() -> None:
    # A backend still deriving from genre/key would return "Prelude in D".
    assert _header(genre="prelude", title="Moto Perpetuo").display_title() == "Moto Perpetuo in D"
