"""One movement's verdict: clean, needs-repair (with the repair list), or open (what no rule can settle).

Part of `tools/corpus/solo_strings_audit.py` (violin_prelude.md S5.1-5.2). A REPAIR is a fault the
audit can name AND mend mechanically: the file changed on disk, the bar grid rotated against the
edition, a second pass entering off its twin's place in the bar (#0474), a repeat sign that replayed a
section (A A B A A B), a section heard three times, or one pass of a NOTATED repeat disagreeing with
the edition where its twin agrees (the twin is the repair: the #0461/#0474 committed-table pattern).

OPEN is everything that needs a reading of the scan: a bar where the source disagrees with the edition
in both passes or in an unrepeated bar, a repeat the source writes out and the edition does not sign
(or the reverse), a metre or bar count the two disagree on, a final bass that is not the tonic (a
half close, or a wrong key: #0475), a note never released, and a movement with no edition at all --
without one a pass difference is only a candidate (`volta_candidate` in the last bars of a section,
`playback_error_candidate` in its body).

A repeat is NOTATED when its lag equals, in order, the notated span of one of the edition's repeat
signs. Only a notated repeat's passes are judged against the edition: a literal repetition the edition
does not sign (an echo, a restated variation) is not a written-out repeat, and its twin is not a repair.

The verdict is `open` while anything is open, else `needs-repair` while anything needs repair, else
`clean`.
"""
from __future__ import annotations

from fractions import Fraction

_PLAYBACK = ("playback_error_pass1", "playback_error_pass2")
_UNSETTLED = ("open", "volta_candidate", "playback_error_candidate")


def notated(repeats: dict, comparator: dict | None, ppq: int) -> tuple[list[bool], list[str]]:
    """Which source repeats the edition signs (matched in order), and the signs left unmatched."""
    if comparator is None:
        return [False] * len(repeats["passes"]), []
    signs = list(comparator["edition_repeat_spans_quarters"])
    flags = []
    for tandem in repeats["passes"]:
        hit = bool(signs) and str(Fraction(tandem["lag_ticks"], ppq)) == signs[0]
        flags.append(hit)
        signs = signs[1:] if hit else signs
    return flags, signs


def _pass_class(diff: dict, disagree: dict[int, dict] | None, signed: bool) -> str:
    if disagree is None:
        return "volta_candidate" if diff["where"] == "tail" else "playback_error_candidate"
    if not signed:
        return "unsigned_repeat"
    first, second = diff["bar"] in disagree, diff["twin_bar"] in disagree
    if first == second:
        return "open" if first else "volta"
    return "playback_error_pass1" if first else "playback_error_pass2"


def _pass_items(repeats: dict, disagree: dict[int, dict] | None, signed: list[bool]) -> tuple[list, list, set]:
    repairs, unsettled, explained = [], [], set()
    for tandem, is_signed in zip(repeats["passes"], signed):
        for diff in tandem["differences"]:
            diff["class"] = _pass_class(diff, disagree, is_signed)
            if diff["class"] in _PLAYBACK:
                wrong, right = ((diff["bar"], diff["twin_bar"]) if diff["class"] == _PLAYBACK[0]
                                else (diff["twin_bar"], diff["bar"]))
                explained.add(wrong)
                repairs.append({"kind": "playback_error", "bar": wrong, "at": diff["at"], "repair": (
                    f"bar {wrong} must read as its twin bar {right}, which the edition confirms "
                    f"(pass 1 {diff['pass1']}, pass 2 {diff['pass2']})")})
            if diff["class"] in _UNSETTLED:
                unsettled.append({"kind": f"repeat_{diff['class']}", "bar": diff["bar"], "at": diff["at"],
                                  "twin_bar": diff["twin_bar"], "pass1": diff["pass1"], "pass2": diff["pass2"]})
    return repairs, unsettled, explained


def _section_items(repeats: dict) -> list[dict]:
    repairs = []
    for s in (s for s in repeats["sections"] if s["passes"] > 1):
        where = f"section {s['label']} (bar {s['first_bar']}, {s['bars']} bars)"
        replayed = [n for n in s["nested"] if n["at_pass_start"]]
        if not s["on_grid"]:
            repairs.append({"kind": "off_grid_entry", "bar": s["first_bar"], "repair": (
                f"{where}: its second pass enters {s['entry_drift_ticks']} ticks off its twin's place "
                "in the bar; move that entry and everything after it by the opposite (#0474 seam)")})
        if replayed:
            repairs.append({"kind": "replayed_section", "bar": s["first_bar"], "repair": (
                f"{where} opens a pass with a repeat of its own ({replayed}): a repeat sign that jumped "
                "back to the wrong section; cut the replayed span")})
        if s["passes"] > 2:
            repairs.append({"kind": "extra_pass", "bar": s["first_bar"],
                            "repair": f"{where} is heard {s['passes']} times; cut the extra passes"})
    return repairs


def _edition_items(repeats: dict, comparator: dict, signed: list[bool], unmatched: list[str],
                   ppq: int) -> list[dict]:
    items = [{"kind": "repeat_not_in_edition", "bar": p["bar"], "lag_quarters": str(Fraction(p["lag_ticks"], ppq))}
             for p, hit in zip(repeats["passes"], signed) if not hit]
    items += [{"kind": "edition_repeat_not_in_source", "span_quarters": span} for span in unmatched]
    if comparator["source_bars"] != comparator["edition_bars"]:
        items.append({"kind": "bar_count", "source_bars": comparator["source_bars"],
                      "edition_bars": comparator["edition_bars"]})
    if comparator["edition_first_bar_quarters"] != comparator["source_bar1_quarters"]:
        items.append({"kind": "bar_length", "edition": comparator["edition_first_bar_quarters"],
                      "source": comparator["source_bar1_quarters"]})
    return items


def _source_items(source: dict) -> tuple[list, list]:
    repairs, unsettled = [], []
    if not source["sha_matches"]:
        repairs.append({"kind": "source_changed", "repair": (
            f"the file on disk (sha {source['sha256_on_disk']}) is not the file the corpus was built "
            f"from (sha {source['sha256_corpus']}): restore it, or rebuild and re-audit")})
    checks = (("actuators_match_streams", "actuators_differ_from_streams"),
              ("corpus_bars_agree", "bar_count_differs_from_corpus"),
              ("metre_agrees", "metre_differs"), ("tonic_is_final_bass", "final_bass_not_tonic"))
    unsettled += [{"kind": kind} for flag, kind in checks if not source[flag]]
    unsettled += [{"kind": "unreleased_note", "note": n} for n in source["unreleased_notes"]]
    return repairs, unsettled


def _comparator_items(repeats: dict, comparator: dict | None, ppq: int) -> tuple[list, list, set, list]:
    """(repairs, open, bars explained by a playback repair, the edition's disagreeing bars)."""
    signed, unmatched = notated(repeats, comparator, ppq)
    disagree = None if comparator is None else {
        row["bar"]: row for row in comparator["disagreeing_bars"] if row["class"] != "ornament"}
    repairs, unsettled, explained = _pass_items(repeats, disagree, signed)
    if comparator is None:
        return repairs, unsettled + [{"kind": "no_comparator", "why": "no edition is mapped"}], explained, []
    if not comparator["grid_agrees"]:
        repairs.append({"kind": "bar_grid_rotated", "repair": (
            f"the edition lands {comparator['shift_quarters']} quarters into the source where the "
            f"padded-bar convention puts it at {comparator['expected_shift_quarters']}: re-pad bar 1")})
    unsettled += _edition_items(repeats, comparator, signed, unmatched, ppq)
    return repairs, unsettled, explained, [row for bar, row in sorted(disagree.items())]


def verdict(source: dict, repeats: dict, comparator: dict | None, ppq: int) -> dict:
    repairs, unsettled = _source_items(source)
    more_repairs, more_open, explained, disagreeing = _comparator_items(repeats, comparator, ppq)
    repairs += _section_items(repeats) + more_repairs
    unsettled += more_open
    unsettled += [{"kind": "edition_disagrees"} | row for row in disagreeing if row["bar"] not in explained]
    state = "open" if unsettled else ("needs-repair" if repairs else "clean")
    return {"verdict": state, "repairs": repairs, "open": unsettled}
