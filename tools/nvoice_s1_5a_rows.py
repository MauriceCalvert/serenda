"""nvoice_s1_5a_rows -- S1.5a's dark reporter, the ROWS layer: one plan's two composed pieces (A unthreaded, B threaded;
`nvoice_s1_5a_render`) read into the build plan's three tables and R-data's stops (prelude_voices.md sec 10 S1.5a; the
S1.5a build plan, "Commit R" step 12 and "R-data stops").

The two pieces are ONE PLAN: the thread acts at render only (`render_spans`), so A's and B's plans and scorings are
asserted equal before anything is read -- the rows read A's plan beside B's tallies and spans, and a planned field
(the close's body floor, #0417) is the same on both sides by construction. A mismatch is the instrument's defect, not
a measurement: it aborts the run, as the render layer's body equality does (R-data stop 3).

MOVED CELLS (`moved_cells`) are the nvoice reporters' shared cell arithmetic (`nvoice_cells`) over each piece's whole
surface: the per-cell changed count the stage's listed file predicts. PER SPAN of the body (`span_rows`): B's seed
decision (A's is NONE throughout), whether the seed or the incoming spun carry changed (the tail each voice's
`seam_carry.span_close` builds from the previous span's rendered notes, read as a spun span reads it, `spun_prior`; the
voices whose tail changed), its moved notes, and its SWAP JOINS -- the notes moved at its last bar where that is a
hand-over bar (`span_frame.handover_bars`, #0333) and at its first where it enters after one (the A2 entry), each
counted apart. PER START B took a decision other than NONE at (`start_rows`): its identity, the notes moved in its
span, whether its first principal note moved, whether that note lies inside the span's first lane
(`companion_state.in_first_lane`, the seed's own admission) and the octave of the root it states where the plan pins
the principal's root on that window (`spun_request.window_root_pin`), before and after, and the lean B strikes there
with its preparation. PER PLAN (`plan_row`): the
moved notes and their share of A's, the `.trace` delta per line prefix (`nvoice_note_delta.prefix_delta`, the R3
lines among them), the fault INSTANCES (kind, onset, voices) each side alone has, per kind, and the E010 errors and
S13.8 2b kinds B alone has; the lean count of each side and the preparation of every lean B alone strikes -- a lean
is B's alone where A strikes none at its (onset, voice) or strikes another pitch there; the planned body floor; the
notes moved outside every spun span (the close, a pedal span).

THE STOPS (`stops`) are R-data's, named per plan: a refusal; a span that moved with neither its seed nor its incoming
carry changed (determinism); any moved note at a swap join; a lean B alone strikes whose preparation is dissonant, no
chord tone or re-spelled, or that respells the runner; a SEEDED start whose first principal note leaves a lane A's
stayed inside, or -- where B did not lean there -- whose pinned root takes another octave than A's; a new E010 error
or a new parallel_perfect / exposed_second instance; a move in the close or a pedal span. A start where B LEANS is
exempt from the octave half by decision under delegation (the build plan's D4/D5): the suspension OWNS the window's
pinned onset when it fires (`spun_suspension.spin_bar_suspension`), re-striking the seed -- inside the lane by the
seed's admission -- so no root is stated there by design, and the lean stop judges it, not the seat stop. The census
set equality is the reporter's; the body equality (stop 3) and the plan identity are asserted, never staged.
"""
from __future__ import annotations

from collections import Counter
from typing import Mapping, Sequence

from checker.audition_gate import error_faults
from common.domain_model_parts import PITCH_CLASSES
from nvoice_cells import cells, changed
from nvoice_note_delta import prefix_delta, text_lines
from nvoice_s1_5a_render import LeanKey, Piece, leans, prep
from realizer.companion_state import NONE, SEEDED, in_first_lane
from realizer.seam_carry import empty_carry, span_close, spun_prior
from realizer.spun_request import window_root_pin
from register.span_frame import handover_bars
from theory.grid_harmony import slot_at

WATCHED_KINDS = ("parallel_perfect", "exposed_second")    # the S13.8 2b signal: never one introduced
PREP_COLUMNS = ("prep_consonant", "prep_chord_tone", "prep_same_pitch", "runner_respelled")
STOP_REFUSAL, STOP_DETERMINISM, STOP_SWAP_JOIN, STOP_LEAN, STOP_SEAT, STOP_FAULT, STOP_OUTSIDE = (
    "refusal", "determinism", "swap_join", "lean_preparation", "seat_choice", "new_fault", "close_or_pedal_move")
STOPS = (STOP_REFUSAL, STOP_DETERMINISM, STOP_SWAP_JOIN, STOP_LEAN, STOP_SEAT, STOP_FAULT, STOP_OUTSIDE)
Moved = Mapping[tuple[int, int], int]     # (bar, voice) -> notes changed
_EMPTY: Counter = Counter()


def moved_cells(*, a: Piece, b: Piece) -> dict[tuple[int, int], int]:
    """Every (bar, voice) cell the two pieces differ in, in cell order, with its changed count."""
    assert a.plan is not None, "a refused piece has no cells"
    was, now = (cells(notes=p.notes, bar_length=a.plan.bar_length) for p in (a, b))
    return {key: count for key in sorted({*was, *now})
            if (count := changed(before=was.get(key, _EMPTY), after=now.get(key, _EMPTY)))}


def _moved_in(*, moved: Moved, first: int, last: int) -> int:
    """The notes moved in bars *first* to *last*, every voice."""
    return sum(n for (bar, _voice), n in moved.items() if first <= bar <= last)


def span_rows(*, a: Piece, b: Piece, moved: Moved) -> list[dict[str, object]]:
    """One row per span of the body (module docstring)."""
    assert a.plan is not None and a.scoring is not None, "a refused piece has no spans"
    specs = sorted(a.plan.figurations, key=lambda f: f.start_bar)
    hand = handover_bars(figurations=specs, scoring=a.scoring)
    out: list[dict[str, object]] = []
    for k, fg in enumerate(specs):
        start, last = fg.start_bar, fg.start_bar + fg.bars - 1
        carry = [spun_prior(carry=span_close(notes=list(p.spans[specs[k - 1].start_bar]), spec=specs[k - 1],
                                             voice_count=a.plan.voice_count)) if k else
                 empty_carry(voice_count=a.plan.voice_count) for p in (a, b)]
        out.append({"bar": start, "family": fg.figure_family, "decision": b.tally[start].seed.decision,
                    "seed_changed": a.tally[start].seed.pos != b.tally[start].seed.pos,
                    "carry_changed": [v for v, (x, y) in enumerate(zip(carry[0].voices, carry[1].voices)) if x != y],
                    "notes_changed": _moved_in(moved=moved, first=start, last=last),
                    "swap_join": {
                        **({"handover": _moved_in(moved=moved, first=last, last=last)} if last in hand else {}),
                        **({"entry": _moved_in(moved=moved, first=start, last=start)} if start - 1 in hand else {})}})
    return out


def start_rows(*, a: Piece, b: Piece, moved: Moved,
               b_only: Mapping[LeanKey, Mapping[str, object]]) -> list[dict[str, object]]:
    """One row per span start B took a decision other than NONE at (module docstring); *b_only* holds the
    preparation of every lean B alone strikes."""
    assert a.plan is not None and a.metre is not None and a.scoring is not None and a.scoring.formation is not None, (
        "a refused piece has no starts; a composed one is scored from its formation")
    by_end = {fg.start_bar + fg.bars - 1: fg for fg in a.plan.figurations}
    out: list[dict[str, object]] = []
    for fg in sorted(a.plan.figurations, key=lambda f: f.start_bar):
        seed = b.tally[fg.start_bar].seed
        if seed.decision == NONE:
            continue
        assert fg.texture is not None, f"S1.5a rows: the decided start at bar {fg.start_bar} carries no texture"
        prev, voice, onset = by_end[fg.start_bar - 1], fg.texture.principal, (fg.start_bar - 1) * a.plan.bar_length
        first = [min((n for n in p.spans[fg.start_bar] if n.voice == voice), key=lambda n: n.onset) for p in (a, b)]
        pin = window_root_pin(rule=fg.root_pin, slot=slot_at(grid=a.plan.harmonic_grid, onset=onset),
                              second_voice=voice, win_start=onset, bar_start=onset, metre=a.metre)
        octave = [None if pin is None or n.pitch % PITCH_CLASSES != pin.root_pc  # lawcheck: L028 midi -> pitch class
                  else n.pitch // PITCH_CLASSES for n in first]  # lawcheck: L028 midi -> octave, one unit
        lean = b_only.get((onset, voice))
        out.append({"bar": fg.start_bar, "prev_span_start": prev.start_bar, "family": fg.figure_family,
                    "prev_family": prev.figure_family, "lead": a.scoring.formation.label_of(fg.lead_part),
                    "key_prev": prev.from_key,
                    "key": fg.from_key, "decision": seed.decision,
                    "span_notes_changed": _moved_in(moved=moved, first=fg.start_bar, last=fg.start_bar + fg.bars - 1),
                    "first_note_moved": (first[0].onset, first[0].pitch, first[0].duration) != (
                        first[1].onset, first[1].pitch, first[1].duration),
                    "first_in_lane_before": in_first_lane(spec=fg, voice=voice, midi=first[0].pitch),
                    "first_in_lane_after": in_first_lane(spec=fg, voice=voice, midi=first[1].pitch),
                    "pinned_root_octave_before": octave[0], "pinned_root_octave_after": octave[1],
                    "lean_fired": lean is not None, **(dict(lean) if lean is not None else dict.fromkeys(PREP_COLUMNS))})
    return out


def plan_row(*, a: Piece, b: Piece, moved: Moved) -> tuple[dict[str, object], dict[LeanKey, dict[str, object]]]:
    """The plan's own columns (module docstring), and the preparation of every lean B alone strikes."""
    assert a.plan is not None and b.plan is not None, "a refused piece has no plan row"
    spun = {bar for f in a.plan.figurations if f.spun_cell is not None for bar in range(f.start_bar, f.start_bar + f.bars)}
    was, now = (Counter((f.kind, f.onset, f.voices) for f in p.faults) for p in (a, b))
    errors = {(f.kind, f.onset, f.voices) for f in error_faults(faults=list(b.faults))}
    lean_a, lean_b = leans(piece=a), leans(piece=b)
    b_only = {key: prep(piece=b, other=a, lean=lean_b[key][0], runner=lean_b[key][1]) for key in sorted(lean_b)
              if key not in lean_a or lean_a[key][0].pitch != lean_b[key][0].pitch}
    return {"notes_before": len(a.notes), "notes_changed": sum(moved.values()),
            "share": round(sum(moved.values()) / len(a.notes), 4),
            "trace": prefix_delta(was=text_lines(text=a.trace), now=text_lines(text=b.trace)),
            "faults": {kind: {"removed": sum(n for k, n in (was - now).items() if k[0] == kind),
                              "added": sum(n for k, n in (now - was).items() if k[0] == kind)}
                       for kind in sorted({k[0] for k in (was - now) + (now - was)})},
            "errors_added": [[k[0], str(k[1]), list(k[2])] for k in sorted(now - was, key=str) if k in errors],
            "watched_added": [[k[0], str(k[1]), list(k[2])] for k in sorted(now - was, key=str) if k[0] in WATCHED_KINDS],
            "leans_a": len(lean_a), "leans_b": len(lean_b),
            "b_only_leans": [{"onset": str(onset), "voice": voice, **cols} for (onset, voice), cols in b_only.items()],
            "body_floor": max(a.plan.cadences, key=lambda c: c.bar).body_floor,
            "outside_spun_changed": sum(n for (bar, _voice), n in moved.items() if bar not in spun)}, b_only


def stops(*, plan: Mapping[str, object], spans: Sequence[Mapping[str, object]],
          starts: Sequence[Mapping[str, object]]) -> list[str]:
    """The R-data stops the plan fires, in `STOPS` order (module docstring)."""
    if plan["a_refusal"] is not None or plan["b_refusal"] is not None:
        return [STOP_REFUSAL]
    fired = {
        STOP_DETERMINISM: any(s["notes_changed"] and not s["seed_changed"] and not s["carry_changed"] for s in spans),
        STOP_SWAP_JOIN: any(count for s in spans for count in s["swap_join"].values()),
        STOP_LEAN: any(not (lean["prep_consonant"] and lean["prep_chord_tone"] and lean["prep_same_pitch"])
                       or lean["runner_respelled"] for lean in plan["b_only_leans"]),
        STOP_SEAT: any(r["decision"] == SEEDED and (
            (r["first_in_lane_before"] and not r["first_in_lane_after"])
            or (not r["lean_fired"] and r["pinned_root_octave_after"] != r["pinned_root_octave_before"]))
            for r in starts),
        STOP_FAULT: bool(plan["errors_added"] or plan["watched_added"]),
        STOP_OUTSIDE: bool(plan["outside_spun_changed"])}
    return [name for name in STOPS if fired.get(name)]


def measure(*, a: Piece, b: Piece) -> dict[str, object]:
    """The plan's tables, its moved cells and its stops from its two pieces; a refused piece yields its refusals."""
    refusals = {"a_refusal": a.refusal, "b_refusal": b.refusal}
    if a.refusal is not None or b.refusal is not None:
        return {"plan": refusals, "spans": [], "starts": [], "cells": [], "stops": stops(plan=refusals, spans=[],
                                                                                          starts=[])}
    assert (a.plan, a.scoring) == (b.plan, b.scoring), (
        "S1.5a rows: A and B composed different plans or scorings from one brief -- the thread acts at render only, "
        "so the two must be one plan, and the rows read A's beside B's tallies: fix the threaded model, never the rows")
    moved = moved_cells(a=a, b=b)
    row, b_only = plan_row(a=a, b=b, moved=moved)
    plan, spans = {**refusals, **row}, span_rows(a=a, b=b, moved=moved)
    starts = start_rows(a=a, b=b, moved=moved, b_only=b_only)
    return {"plan": plan, "spans": spans, "starts": starts,
            "cells": [[bar, voice, count] for (bar, voice), count in moved.items()],
            "stops": stops(plan=plan, spans=spans, starts=starts)}
