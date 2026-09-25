"""nvoice_s1_5b_seams -- S1.5b's seam reporter, the ROWS layer: one plan composed as production composes it (A,
`nvoice_s1_5a_render.render`) read seam by seam (prelude_voices.md sec 10 S1.5b; the S1.5b build plan, "Commit M").

A SEAM is every consecutive pair of the plan's figuration spans in bar order -- the pairs the span-render loop hands
its carry across (`span_render_loop.render_spans`, which checks no adjacency). Every seam has its CLASS
(`plan_census_candidates.seam_class`: spun or pedal on each side) and whether it is ADJACENT (the previous span ends
at the bar before this one starts). A PEDAL-ENTERED seam (spun_pedal, pedal_pedal) is read further, off A alone:

  holder_classes    the span's planned holder per bar (`texture.holder_by_bar`);
  on_pedal          A's first holder note sounds the pedal degree's pitch class in the span's key -- through
                    `key_pos_midi`, the map `register.skeleton.pedal_midi` places the pedal with -- the plan fact the
                    walk is seeded from (`realize_span`: its `low_seat` starts on the planned pedal pitch);
  seam_parallel     the PURE seam read: `seam_carry.seam_parallels` of the previous span's rendered close
                    (`span_close`) into this span's notes, runner against holder (the texture's runner and principal);
  checker_parallel  A's own checker faults of the D013 kind on that pair;
  agree             the two reads equal as sets of (onset, voices, detail): L017's one authority, read twice.

Both reads are taken in the span's FIRST BAR only. A holder is static inside its bar (the walk writes one note per
bar, the drone re-strikes one pitch), so D013 -- both voices moving -- lets the entry vertical alone ADD a parallel
there; a parallel inside the previous span is that span's own, never this seam's.

  acts              a parallel at the entry under a WALK: a veto there would move the holder (it drops the planned
                    pedal at the entry, and `low_seat` carries the move through the span);
  refusal           a parallel at the entry under a DRONE, whose one candidate a veto could only refuse (L030);
  downstream        the previous span is pedal-entered and acts or is itself downstream, so its close may change
                    under a veto and this seam's verdict is unknown; a drone here is a `possible_refusal`;
  ceiling           where it acts or is downstream, every holder note of the span: the most a veto moves here (D7);
  loose_ceiling     the ceiling plus the span's runner notes, a bound that does not rest on the runner staying put.

THE STOPS per seam, in `SEAM_STOPS` order: disagree (the two reads differ, in either direction), off_pedal (a walk
entry not on the planned pedal: there HEAD's walk does not sit on it), gap (not adjacent), refusal,
possible_refusal. The census cross-check is the reporter's. The runner must lie ABOVE the holder: the checker names a
pair top voice first, its detail too, so the two reads compare only in that order. Every pedal span is soprano-led
at HEAD, so a bass-led one is the instrument's own defect -- ASSERTED, as the render layer's body equality is.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Mapping, Sequence

from checker.piece_checker_faults import PieceFault
from common.domain import FigurationSpec
from common.domain_model_parts import PITCH_CLASSES
from nvoice_s1_5a_render import Piece
from plan_census_candidates import PEDAL_ENTRY, seam_class
from realizer.realize_companion_draw import HOLDER_DRONE, HOLDER_WALK
from realizer.seam_carry import seam_parallels, span_close
from register.skeleton import key_pos_midi

PARALLEL = "parallel_perfect"   # the D013 fault kind both reads report (checker.piece_checker_parallels)
STOP_DISAGREE, STOP_OFF_PEDAL, STOP_GAP, STOP_REFUSAL, STOP_POSSIBLE_REFUSAL = (
    "disagree", "off_pedal", "gap", "refusal", "possible_refusal")
SEAM_STOPS = (STOP_DISAGREE, STOP_OFF_PEDAL, STOP_GAP, STOP_REFUSAL, STOP_POSSIBLE_REFUSAL)
FaultKey = tuple[str, tuple[int, ...], str]   # (onset, voices, detail): a D013 fault as the two reads compare it


def entry_faults(*, faults: Sequence[PieceFault], spec: FigurationSpec, bar_length: Fraction,
                 voices: set[int]) -> set[FaultKey]:
    """The D013 faults on *voices* whose onset lies in *spec*'s first bar, keyed as the two reads compare them."""
    start = (spec.start_bar - 1) * bar_length
    return {(str(f.onset), tuple(f.voices), f.detail) for f in faults
            if f.kind == PARALLEL and set(f.voices) == voices and start <= f.onset < start + bar_length}


def entry_row(*, piece: Piece, prev: FigurationSpec, spec: FigurationSpec, downstream: bool) -> dict[str, object]:
    """A pedal-entered seam's columns (module docstring); *downstream* is the previous seam's verdict."""
    assert piece.plan is not None and spec.texture is not None, "a refused piece, or a span with no texture"
    runner, holder, entry = spec.texture.runner, spec.texture.principal, spec.texture.holder_by_bar[0]
    assert runner < holder, (
        f"S1.5b seams: the pedal span at bar {spec.start_bar} runs v{runner} BELOW its holder v{holder}; the checker "
        f"names a pair top voice first, so the seam read would not compare with it -- teach this tool the order")
    notes, bar_length = list(piece.spans[spec.start_bar]), piece.plan.bar_length
    held = sorted((n for n in notes if n.voice == holder), key=lambda n: n.onset)
    assert held and held[0].onset < spec.start_bar * bar_length, (
        f"S1.5b seams: the pedal span at bar {spec.start_bar} sounds no holder note in its first bar")
    close = span_close(notes=list(piece.spans[prev.start_bar]), spec=prev, voice_count=piece.plan.voice_count)
    seam, checker = (entry_faults(faults=faults, spec=spec, bar_length=bar_length, voices={runner, holder}) for faults
                     in (seam_parallels(close=close, notes=notes, runner_voice=runner, holder_voice=holder),
                         piece.faults))
    pedal = key_pos_midi(key=spec.from_key)(spec.pedal_degree - 1)   # the degree as pedal_midi places it
    acts = bool(checker) and entry == HOLDER_WALK
    reach = acts or downstream   # the holder a veto could move here (D7)
    return {"holder_classes": list(spec.texture.holder_by_bar),
            "on_pedal": held[0].pitch % PITCH_CLASSES == pedal % PITCH_CLASSES,  # lawcheck: L028 midi -> pitch class
            "seam_parallel": sorted([o, list(v), d] for o, v, d in seam),
            "checker_parallel": sorted([o, list(v), d] for o, v, d in checker), "agree": seam == checker,
            "acts": acts, "refusal": bool(checker) and entry == HOLDER_DRONE, "downstream": downstream,
            "possible_refusal": downstream and entry == HOLDER_DRONE, "ceiling": len(held) if reach else 0,
            "loose_ceiling": sum(1 for n in notes if n.voice in (runner, holder)) if reach else 0}


def seam_stops(*, row: Mapping[str, object]) -> list[str]:
    """The stops a seam row fires, in `SEAM_STOPS` order: `gap` on any seam, the rest on a pedal-entered one."""
    entry = row["class"] in PEDAL_ENTRY
    fired = {STOP_GAP: not row["adjacent"], STOP_DISAGREE: entry and not row["agree"],
             STOP_OFF_PEDAL: entry and row["holder_classes"][0] == HOLDER_WALK and not row["on_pedal"],
             STOP_REFUSAL: entry and row["refusal"], STOP_POSSIBLE_REFUSAL: entry and row["possible_refusal"]}
    return [name for name in SEAM_STOPS if fired[name]]


def seam_rows(*, piece: Piece) -> list[dict[str, object]]:
    """One row per seam of the composed plan, in bar order (module docstring)."""
    assert piece.plan is not None, "a refused piece has no seams"
    specs = sorted(piece.plan.figurations, key=lambda f: f.start_bar)
    rows: list[dict[str, object]] = []
    upstream = False   # the span before this seam is pedal-entered and may move under a veto
    for prev, spec in zip(specs, specs[1:]):
        klass = seam_class(prev=prev, spec=spec)
        row: dict[str, object] = {"prev_start": prev.start_bar, "bar": spec.start_bar, "class": klass,
                                  "adjacent": prev.start_bar + prev.bars == spec.start_bar}
        if klass in PEDAL_ENTRY:
            row.update(entry_row(piece=piece, prev=prev, spec=spec, downstream=upstream))
        upstream = klass in PEDAL_ENTRY and bool(row["acts"] or row["downstream"])
        rows.append({**row, "stops": seam_stops(row=row)})
    return rows


def plan_rows(*, piece: Piece) -> dict[str, object]:
    """One plan's seams and its E011 columns: A's note count, whether a pedal-entered seam REACHES it, whether a
    refusal would refuse it, and the ceiling sums. A plan production refused to compose has its refusal alone."""
    if piece.refusal is not None:
        return {"a_refusal": piece.refusal, "notes": 0, "seams": [], "reachable": False, "refused": False,
                "ceiling": 0, "loose_ceiling": 0}
    seams = seam_rows(piece=piece)
    entries = [s for s in seams if s["class"] in PEDAL_ENTRY]
    return {"a_refusal": None, "notes": len(piece.notes), "seams": seams, "reachable": bool(entries),
            "refused": any(s["refusal"] for s in entries), "ceiling": sum(int(s["ceiling"]) for s in entries),
            "loose_ceiling": sum(int(s["loose_ceiling"]) for s in entries)}
