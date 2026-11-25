# Duration convention: whole-note units.

"""The PHRASED span schedule (canon_engine.md section 11.14): a long strict body planned as
phrases rather than drawn span by span.

Bach's canon leaders close a phrase every 4-8 bars on a thinned bar of 1-3 notes, restate their
head exactly at a section start, and move their register by phrase (section 11.14's corpus
table). The drawn schedule (`canon_span_plan.span_schedule`) has none of the three, which suits
the 8-bar body it was built for; over thirty bars the subject is unheard past bar 2. So each key
station is tiled into phrases, and each phrase into ROLE spans the solver fills from a fixed
domain (`canon_span_lines`):

  * a station arrival after the first restates the whole SUBJECT in the new key;
  * a phrase opening on neither a station nor the opening ENTERS on a `head` role span, and the span
    after any phrase head is `seq`, so the head is spun at once;
  * every phrase but the last closes on a CADENCE bar, a held arrival (the appended close is the
    final phrase's cadence);
  * the remaining spans keep the drawn family, as before.

Each span also carries its register target by formal ROLE: home in the first and last stations,
away in the middle ones, climax in the middle's last phrase. Nothing is interpolated over the
piece (L028). The RNG is the drawn schedule's own, seeded from the brief (A005). Pure.
"""

from fractions import Fraction

from rng import RngSource

from canon.canon_schedule import SpanSlot
from canon.canon_span_plan import draw_length, grid_lengths, span_schedule
from canon.canon_vocab import cell_family
from common.domain_canon import CanonSpec
from common.domain_canon_phrasing import CanonPhrasing
from weave.weave_line import WeaveLine

_SEQ: str = "seq"
_HEAD: str = "head"


def phrase_lengths(*, bars: int, phrase_bars: int) -> tuple[int, ...]:
    """A station of `bars` bars as `round(bars / phrase_bars)` phrases (at least one), longest
    first and as even as the bar count allows."""
    count: int = max(1, round(bars / phrase_bars))   # lawcheck: L028 bars over bars, one unit
    short, extra = divmod(bars, count)   # lawcheck: L028 bars split into a count of bar runs
    return tuple(short + 1 if i < extra else short for i in range(count))


def _target(*, phrasing: CanonPhrasing, station: int, stations: int, last_phrase: bool) -> int:
    """The register target of a phrase, by its station's formal role."""
    if station == 0 or station == stations - 1:
        return phrasing.register_home
    if last_phrase and station == stations - 2:
        return phrasing.register_climax
    return phrasing.register_away


def _phrase(
    *, start: Fraction, end: Fraction, key: str, target: int, lead: str, final: bool,
    subject_total: Fraction, bar_length: Fraction, families: tuple[str, ...], rng: RngSource,
) -> list[SpanSlot]:
    """One phrase's spans. `lead` is "opening" (the subject already sounds from `start`),
    "subject" (a station arrival restates it) or "head" (an interior phrase)."""
    out: list[SpanSlot] = []
    cursor: Fraction = start + subject_total if lead != _HEAD else start
    if lead == "subject":
        out.append(SpanSlot(start=start, end=cursor, key=key, family=_HEAD, role="subject",
                            target_pl=target))
    close: Fraction = end if final else end - bar_length
    assert cursor <= close, (
        f"a {lead} phrase of {end - start} whole notes cannot hold its subject and its cadence "
        f"bar; raise phrasing.phrase_bars or shorten the subject")
    lengths = grid_lengths(bar_length=bar_length)
    pending: list[str] = [_HEAD, _SEQ] if lead == _HEAD else [_SEQ]
    entry: str = _HEAD if lead == _HEAD else ""
    while cursor < close:
        step: Fraction = draw_length(room=close - cursor, lengths=lengths, rng=rng)
        family: str = pending.pop(0) if pending else rng.choice(families)
        out.append(SpanSlot(start=cursor, end=cursor + step, key=key, family=family,
                            role=entry, target_pl=target))
        entry = ""
        cursor += step
    if not final:
        out.append(SpanSlot(start=close, end=end, key=key, role="cadence", target_pl=target))
    return out


def phrase_schedule(
    *, keys: tuple[SpanSlot, ...], phrasing: CanonPhrasing, subject_total: Fraction,
    body_end: Fraction, bar_length: Fraction, families: tuple[str, ...], rng: RngSource,
) -> tuple[SpanSlot, ...]:
    """Tile `[subject_total, body_end)` with every station's phrases, the opening subject
    standing as the first phrase's head. Asserts the tiling."""
    out: list[SpanSlot] = []
    for index, station in enumerate(keys):
        span: Fraction = (station.end - station.start) / bar_length  # lawcheck: L028 same unit
        assert span.denominator == 1, (
            f"key station {station.key} spans {span} bars; a phrased canon tiles whole bars")
        bars: int = int(span)
        lengths = phrase_lengths(bars=bars, phrase_bars=phrasing.phrase_bars)
        start: Fraction = station.start
        for k, n in enumerate(lengths):
            end: Fraction = start + n * bar_length
            out += _phrase(
                start=start, end=end, key=station.key, final=end == body_end,
                target=_target(phrasing=phrasing, station=index, stations=len(keys),
                               last_phrase=k == len(lengths) - 1),
                lead="opening" if index == 0 and k == 0 else "subject" if k == 0 else _HEAD,
                subject_total=subject_total, bar_length=bar_length, families=families, rng=rng)
            start = end
    assert out and out[0].start == subject_total and out[-1].end == body_end and all(
        a.end == b.start for a, b in zip(out, out[1:])), (
        f"the phrase schedule must tile [{subject_total}, {body_end}) without a gap")
    return tuple(out)


def material_schedule(
    *, spec: CanonSpec, keys: tuple[SpanSlot, ...], subject: WeaveLine,
    vocab: tuple[WeaveLine, ...], body_end: Fraction, bar_length: Fraction,
    families: tuple[str, ...], rng: RngSource,
) -> tuple[SpanSlot, ...]:
    """The schedule the solver walks: phrased when the preset declares `phrasing:`, drawn
    otherwise (byte-unchanged). The drawn octave canon opens on its head sequences (section
    11.8's Fortspinnung entry, `70be82cd0`), which an inverted or unaccompanied canon does not."""
    if spec.phrasing is not None:
        return phrase_schedule(keys=keys, phrasing=spec.phrasing, subject_total=subject.total,
                               body_end=body_end, bar_length=bar_length, families=families,
                               rng=rng)
    opening = (any(v.kind == "free" for v in spec.voices)
               and not any(v.map.inversion for v in spec.voices if v.kind == "image"))
    return span_schedule(
        keys=keys, opening_end=subject.total, body_end=body_end, bar_length=bar_length,
        families=families, rng=rng,
        opening_sequences=tuple(c.total for c in vocab if cell_family(c.name) == _SEQ)
        if opening else ())
