"""check_layout's voice / glyph / anacrusis rules (S11.1, M008 split)."""

from fractions import Fraction

from common.constants import NOTATION_POLICY_GRAND_STAFF, NOTATION_POLICY_SINGLE_STAFF
from output.bar_geometry import BarGeometry
from output.key_notation import key_signature_alters
from output.layout_types import LayoutConfig, LayoutTag
from output.pitch_letters import staff_step
from output.score_types import NotatedNote, ScoreHeader
from output.staff_geometry import default_clef, ledger_lines


def check_staff_and_stem_rules(
    *, notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    config: LayoutConfig,
) -> None:
    """REJECT 1 (flicker staff) and 2 (shared-staff stem opposition)."""
    if config.policy not in (NOTATION_POLICY_GRAND_STAFF, NOTATION_POLICY_SINGLE_STAFF):
        return  # one staff per voice: no migrations, no shared staves
    # single_staff has no migrations (REJECT 1 is vacuous: every note on staff 1),
    # but its voices DO share that staff -- REJECT 2 still guards their opposition.
    for voice in sorted({n.voice for n in notes}):
        idx = [i for i, n in enumerate(notes) if n.voice == voice and not n.is_rest]
        for a, b, c in zip(idx, idx[1:], idx[2:]):
            s_a, s_b, s_c = (tags[i].staff_index for i in (a, b, c))
            if s_a != s_b and s_b != s_c and s_a == s_c and not tags[b].cross_staff:
                home_clef = default_clef(s_a)
                ledgers = ledger_lines(
                    home_clef, staff_step(notes[b].letter, notes[b].octave),
                )
                assert ledgers > config.ledger_limit, (
                    f"REJECT flicker staff: single note at onset "
                    f"{notes[b].onset} (voice {voice}) migrated with only "
                    f"{ledgers} ledger lines -- one note is never a passage, "
                    f"whatever its duration"
                )
    by_attack: dict[tuple, dict[int, list[int]]] = {}
    for i, n in enumerate(notes):
        if not n.is_rest and tags[i].stem in ("up", "down") and not tags[i].cross_staff:
            by_attack.setdefault((n.onset, tags[i].staff_index), {}).setdefault(
                n.voice, [],
            ).append(i)
    for (onset, staff), voices in by_attack.items():
        if len(voices) < 2:
            continue
        tops = {
            v: max(notes[i].midi for i in members) for v, members in voices.items()
        }
        stems = {v: tags[members[0]].stem for v, members in voices.items()}
        (va, vb) = sorted(tops, key=tops.get, reverse=True)[:2]
        assert stems[va] != stems[vb], (
            f"REJECT shared-staff stems: voices {va}/{vb} both stem "
            f"{stems[va]} on staff {staff} at onset {onset}"
        )
        # A beamed run sharing a staff with another voice opposes it by engraving
        # voice number, not per-onset position (stem_assign._by_number): a beam
        # takes ONE direction, so where the run CROSSES the other voice within
        # its span (starts below it, rises above -- or vice-versa) the physically
        # higher voice may stem down. Opposition (asserted above) still holds and
        # keeps the two voices legible; the higher-stems-up refinement is a
        # physical-position rule that no longer applies once a beam has fixed the
        # direction (finding 0154). It stands for two free (unbeamed) voices.
        beamed = any(
            tags[i].beam_group is not None
            for v in (va, vb) for i in voices[v]
        )
        if tops[va] != tops[vb] and not beamed:
            assert stems[va] == "up" and stems[vb] == "down", (
                f"REJECT inverted stems at onset {onset}: the physically "
                f"higher voice ({va}) must stem up (identity never decides)"
            )


def check_chord_grouping(
    *, notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
) -> None:
    """REJECT 11: simultaneous same-voice notes left ungrouped."""
    seen: dict[tuple, int] = {}
    for i, n in enumerate(notes):
        if n.is_rest:
            continue
        key = (n.onset, n.voice, n.duration)
        if key in seen:
            j = seen[key]
            grouped = (tags[i].chord_head or tags[i].chord_member) and (
                tags[j].chord_head or tags[j].chord_member
            )
            assert grouped, (
                f"REJECT ungrouped same-voice chord at onset {n.onset} "
                f"(voice {n.voice})"
            )
        seen[key] = i


def check_accidental_rules(
    *, notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    header: ScoreHeader,
) -> None:
    """REJECT 8 (twice-printed), 9 (suppressed cross-relation), 10 (carpet)."""
    by_bar: dict[int, list[int]] = {}
    for i, n in enumerate(notes):
        if not n.is_rest:
            by_bar.setdefault(n.bar, []).append(i)
    altered_prev: set[tuple[int, str, int]] = set()
    for bar in sorted(by_bar):
        sig = key_signature_alters(header.key_at_bar(bar))
        state: dict[tuple[int, str, int], int] = {}
        letters_printed: set[str] = set()
        altered_now: set[tuple[int, str, int]] = set()
        for i in by_bar[bar]:
            n, t = notes[i], tags[i]
            key = (n.voice, n.letter, n.octave)
            if t.accidental is not None and not t.courtesy:
                assert state.get(key) != n.alter, (
                    f"REJECT twice-printed accidental on {n.letter}{n.octave} "
                    f"(voice {n.voice}, bar {bar})"
                )
                state[key] = n.alter
                letters_printed.add(n.letter)
                if n.alter != sig.get(n.letter, 0):
                    altered_now.add(key)
            elif t.accidental is None and not n.tie_stop:
                expected = state.get(key, sig.get(n.letter, 0))
                assert n.alter == expected, (
                    f"REJECT suppressed accidental on {n.letter}{n.octave} "
                    f"(voice {n.voice}, bar {bar}): alter {n.alter} differs "
                    f"from the state {expected} -- a per-staff map dropped a "
                    f"cross-relation glyph"
                )
            if t.courtesy:
                justified = (
                    key in altered_prev
                    or n.letter in letters_printed
                    or any(r.start_bar == bar for r in header.key_regions[1:])
                )
                assert justified, (
                    f"REJECT carpet-bombed courtesy on {n.letter}{n.octave} "
                    f"at bar {bar}: no alteration nearby justifies it"
                )
        altered_prev = altered_now


def check_no_courtesy(*, tags: tuple[LayoutTag, ...]) -> None:
    """L027: engraved output carries NO courtesy accidentals. Production never
    sets ``courtesy_on``, so no tag is cautionary; a tag carrying ``courtesy``
    True is the forbidden state -- the courtesy sub-pass is kept only to produce
    this reject fixture."""
    for i, t in enumerate(tags):
        assert not t.courtesy, (
            f"REJECT courtesy accidental (L027): tag {i} carries a cautionary "
            f"glyph -- courtesy accidentals are forbidden in engraved output"
        )


def check_anacrusis_shape(
    *, notes: tuple[NotatedNote, ...], header: ScoreHeader,
    geometry: BarGeometry,
) -> None:
    """REJECT 12: an upbeat piece whose pickup was padded to a full bar."""
    if header.anacrusis == 0:
        return
    for voice in sorted({n.voice for n in notes}):
        covered: Fraction = sum(
            (n.duration for n in notes if n.voice == voice and n.bar == 0),
            Fraction(0),
        )
        assert covered == header.anacrusis, (
            f"REJECT padded anacrusis: voice {voice} covers {covered} in the "
            f"pickup, not the implicit partial measure of {header.anacrusis}"
        )
