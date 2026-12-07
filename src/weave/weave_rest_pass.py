# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The grammar-rest pass: register-graded fragmentation (design nvoice_weave_realizer, Step 4).

The woven structure already carries most of the rest grammar (entries and episodes breathe); this
pass only grades what is left -- chiefly the bass, which the mined corpus chops shortest. For each
voice it finds each continuous cell longer than its register-graded target and divides it EVENLY
into round(length / target) pieces by clipping a short breath (an eighth, else a sixteenth) off the
note nearest each division point -- keeping only clips the gate accepts. Dividing evenly (rather
than clipping greedily from the front) avoids the tiny remainder cells a front-loaded pass leaves,
so the median lands on the target rather than overshooting. The cell-length GRAMMAR proposes the
breath and CLEANLINESS disposes -- the gate AND the woven veto (``weave_veto``: a clip that leaves a vetoed pair
fused, colliding, struck or in moving octaves is refused, as the search refuses such a block; organ_trio G seed 1
bar 14 raised in ``weave_realise`` before this); a clip is never made because a fault named a note, and it only
ever shortens a tail. An interior cadence's own notes (``weave_stamp``, role "stamp") are context, never clipped: the
cadence stage sounds them as planned. Full subjects are likewise excluded to preserve their written rhythm. The gate's verdict on a clip is read on the clip's WINDOW, never the whole piece
(``weave_rest_window``, S8.13.20 C3): the parallels on the whole streams of the pairs holding the clipped voice, the
other hard kinds over the clipped voice and two bars of every other part either side of the clipped note -- the same
hard faults added as the whole-surface read, at a fraction of its cost; the veto stays whole-surface.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import Note
from common.domain_realisation import STAMP_ROLE, is_full_subject
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_rest_window import clip_faults
from weave.weave_parts import TESSITURA_ROLES, TESSITURA_ROLES_4, WeaveParts, tessitura_roles
from weave.weave_veto import veto_faults

# Mined cell-length medians in beats, register-graded (bass shortest) -- the fragmentation target,
# keyed by the mined weave grammar's tessitura roles, top to bottom (`weave_parts.TESSITURA_ROLES`).
_TARGET_BEATS: dict[str, float] = {"treble": 6.75, "inner": 5.75, "bass": 2.75}
assert tuple(_TARGET_BEATS) == TESSITURA_ROLES, (
    f"the rest pass's targets are keyed by the tessitura roles {TESSITURA_ROLES} top to bottom, "
    f"got {tuple(_TARGET_BEATS)}")
# A four-part weave's roles read the three-part targets by tessitura: the top part the treble's, the bottom the
# bass's, and BOTH inner parts the inner voice's. Stated, not mined: the 4-part corpus's notated durations are
# articulation-contaminated (tools/research/mine_weave_support_4v.py: 28% of the WTC members' rest gaps are under an eighth
# of a beat), so the sinfonias' clean measure is the only grounded one, and an inner part is an inner part.
_MINED_ROLE_OF: dict[str, str] = {"soprano": "treble", "alto": "inner", "tenor": "inner", "bass": "bass"}
assert tuple(_MINED_ROLE_OF) == TESSITURA_ROLES_4 and set(_MINED_ROLE_OF.values()) == set(TESSITURA_ROLES), (
    f"the 4-part roles {TESSITURA_ROLES_4} must each read one of the mined roles {TESSITURA_ROLES}")
_CLIPS: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 16))
_MIN_TAIL: Fraction = Fraction(1, 16)
_BEAT: Fraction = Fraction(1, 4)


def _cells(surface: list[Placed], voice: int) -> list[tuple[Fraction, Fraction, list[Placed]]]:
    ns: list[Placed] = sorted((p for p in surface if p.voice == voice), key=lambda p: p.onset)
    if not ns:
        return []
    out: list[tuple[Fraction, Fraction, list[Placed]]] = []
    start, prev, group = ns[0].onset, ns[0].off, [ns[0]]
    for p in ns[1:]:
        if p.onset > prev:
            out.append((start, prev, group))
            start, group = p.onset, []
        group.append(p)
        prev = max(prev, p.off)
    out.append((start, prev, group))
    return out


def _division_keys(surface: list[Placed], voice: int, target_wn: Fraction) -> list[tuple[int, Fraction]]:
    """The (voice, onset) keys of the notes to clip so every over-long cell divides evenly."""
    keys: list[tuple[int, Fraction]] = []
    for start, stop, notes in _cells(surface, voice):
        length: Fraction = stop - start
        pieces: int = round(length / target_wn)
        if pieces <= 1:
            continue
        clippable = [n for n in notes if n.off < stop and n.duration >= _MIN_TAIL + _MIN_TAIL and n.role != STAMP_ROLE and not is_full_subject(n.role)]
        for i in range(1, pieces):
            point: Fraction = start + length * i / pieces
            nearest = min(clippable, key=lambda n: abs(n.off - point), default=None)
            if nearest is not None and (voice, nearest.onset) not in keys:
                keys.append((voice, nearest.onset))
    return keys


def _covered(surface: list[Placed], voice: int, lo: Fraction, hi: Fraction) -> bool:
    """Whether some part other than *voice* sounds at every instant of [lo, hi): a breath clipped there leaves the
    texture sounding (toccata_implement.md S4cc: three-part D/1010 b65, every part breathing one eighth at once)."""
    reach: Fraction = lo
    for p in sorted((p for p in surface if p.voice != voice and p.off > lo and p.onset < hi), key=lambda p: p.onset):
        if p.onset > reach:
            return False
        reach = max(reach, p.off)
    return reach >= hi


def _clip(cx: WeaveComplex, surface: list[Placed], key: tuple[int, Fraction],
          live_notes: list[Note] | None = None) -> list[Placed]:
    """Try the first covered breath that adds no hard fault and passes the veto.

    The pass supplies the already sorted surface and its notes. Only the clipped note changes, so
    its trial reuses every other Note object. An accepted trial also updates the pass's note list.
    """
    ordered = surface_sorted(surface) if live_notes is None else surface
    index = next((i for i, p in enumerate(ordered) if (p.voice, p.onset) == key), None)
    if index is None:
        return surface
    held = ordered[index]
    span = held.onset, held.off
    standing = live_notes if live_notes is not None else to_notes(ordered, cx.key)
    prior = clip_faults(notes=standing, voice=held.voice, span=span, metre=cx.metre, compass=cx.compass)
    for clip in _CLIPS:
        if held.duration < clip + _MIN_TAIL or not _covered(ordered, held.voice, held.off - clip, held.off):
            continue
        shorter = replace(held, duration=held.duration - clip, prov=held.prov + "+clip")
        notes = standing.copy()
        notes[index] = to_notes([shorter], cx.key)[0]
        if (clip_faults(notes=notes, voice=held.voice, span=span, metre=cx.metre, compass=cx.compass) - prior
                or veto_faults(notes=notes, metre=cx.metre, veto=cx.veto)):
            continue
        trial = ordered.copy()
        trial[index] = shorter
        if live_notes is not None:
            live_notes[index] = notes[index]
        return trial
    return surface


def _graded(parts: WeaveParts) -> tuple[tuple[int, Fraction], ...]:
    """Each part with its cell-length target in whole notes, the BOTTOM part first: the part taking
    each tessitura role in the vertical order (``WeaveParts.tessitura``, which refuses a weave of
    a part count no grammar names); a four-part role reads its mined three-part role (`_MINED_ROLE_OF`)."""
    roles: tuple[str, ...] = tessitura_roles(len(parts.order))
    mined: tuple[str, ...] = roles if roles == TESSITURA_ROLES else tuple(_MINED_ROLE_OF[r] for r in roles)
    return tuple((part, Fraction(int(round(_TARGET_BEATS[role] * 4)), 4) * _BEAT)
                 for part, role in reversed(tuple(zip(parts.tessitura(), mined))))


def breath_share(parts: WeaveParts) -> dict[int, Fraction]:
    """Per part, the most of its sounding time this pass can remove: a cell of length L is divided into round(L /
    target) pieces, so it takes at most L / target clips, each at most the longest breath -- a share of the longest
    breath over the part's target. The home steer allows for it (`weave_home_steer`): the pass only shortens tails,
    so it moves a time-weighted median by removing at most this share of the part's time."""
    return {part: max(_CLIPS) / target for part, target in _graded(parts)}


def grammar_rest_pass(*, cx: WeaveComplex, placed: list[Placed]) -> list[Placed]:
    """Grade ``placed`` toward the mined register-graded cell lengths with clean, even breaths."""
    surface = surface_sorted(placed)
    live_notes = to_notes(surface, cx.key)
    for voice, target_wn in _graded(cx.parts):  # the bottom part first
        for key in _division_keys(surface, voice, target_wn):
            surface = _clip(cx, surface, key, live_notes)
    return surface
