"""The peer-rhythm mine's DB reader and YAML emitter (split from the pure core for the M008 cap).

`mine_slice_peer_rhythm` reads the corpus into the plain rows `extract_peer_rhythm.mine_peer_rhythm`
consumes; `emit` writes the committed artefact. Both are IO around the pure core, kept apart from
it so each module stays within the size cap. See `extract_peer_rhythm` for the grammar.
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction

from analysis.device.extract_peer_rhythm import mine_peer_rhythm
from analysis.device.peer_rhythm_types import MetreProfile, NoteRow, PeerRhythm


def mine_slice_peer_rhythm(conn: sqlite3.Connection, movements: list[int]) -> PeerRhythm:
    """The thin DB reader over `vNoteStrict` + `vMovement` + `tMovementMetre`, feeding the pure
    mine. Junk notes and NULL-bar notes are excluded at the query. No key is read: the peer's
    rhythm is key-independent."""
    rows_by_movement: dict[int, list[NoteRow]] = {}
    meta_by_movement: dict[int, dict] = {}
    for mid in movements:
        meta = conn.execute(
            "SELECT catalog_number, ordinal, movement_title, time_num, time_den "
            "FROM vMovement WHERE ID = ?", (mid,)).fetchone()
        assert meta is not None, f"movement {mid} is not in vMovement; stale slice ids?"
        changes = conn.execute(
            "SELECT COUNT(*) FROM tMovementMetre WHERE movement = ?", (mid,)).fetchone()[0]
        meta_by_movement[mid] = {
            "catalog_number": meta[0], "ordinal": meta[1], "title": meta[2],
            "time_num": meta[3], "time_den": meta[4], "metre_changes": bool(changes),
        }
        rows_by_movement[mid] = [
            NoteRow(actuator=int(r[0]), bar=int(r[1]), beat=float(r[2]),
                    offset=Fraction(str(r[3])).limit_denominator(32))
            for r in conn.execute(
                "SELECT actuator, bar, beat, Offset FROM vNoteStrict "
                "WHERE movement = ? AND junk_reason IS NULL AND bar IS NOT NULL "
                "ORDER BY actuator, bar, Offset", (mid,))
        ]
    return mine_peer_rhythm(
        rows_by_movement=rows_by_movement, meta_by_movement=meta_by_movement)


def _yq(text: object) -> str:
    """A YAML single-quoted scalar: a literal single quote is doubled, per the spec. Corpus
    titles carry apostrophes and commas ("...('Les Bergeries', by F.Couperin)"), which break an
    unescaped flow scalar -- so every string field is emitted through here."""
    return "'" + str(text).replace("'", "''") + "'"


def emit(vocab: PeerRhythm, *, stamp_json: str) -> str:
    """The committed YAML: provenance first, the drawable density population, the shared per-metre
    weight profiles, the same split by the figure's currency, exclusions stated rather than smoothed
    over."""
    lines: list[str] = [
        "# Two-voice PEER RHYTHM grammar, mined by analysis.device.extract_peer_rhythm over the",
        "# two-actuator clavier corpus. `density_population` is one median peer:figure onset",
        "# ratio per movement (the planner draws a piece's density from it) plus that ratio's",
        "# POSITION CURVE -- its median in each of 8 equal position bins, same units, so the",
        "# movement's density SHAPE survives the median a swell needs; `metre_profiles`",
        "# is each metre's pooled per-16th-slot peer attack rate, and `currency_profiles` the same",
        "# rates split by the FIGURE's currency (its modal onset gap, common.figure_currency) --",
        "# measured, and not drawn from: the peer's rates stay the metre's by ruling (2026-09-23).",
        "# Density is metre-blind, so a metre-changing movement contributes a density but no",
        "# profile; a metre or (currency, metre) below the profiling floor is dropped and counted,",
        "# never authored. See peer_rhythm_grammar.md.",
        "# Regenerable: python tools/mine_peer_rhythm.py",
        "meta:",
        f"  corpus: {stamp_json}",
        f"  movements: {len(vocab.densities)}",
        f"  two_voice_bars: {vocab.total_two_voice_bars}",
        f"  excluded: {_flow(vocab.excluded)}",
        f"  profile_excluded: {_flow(vocab.profile_excluded)}",
        f"  currency_profile_excluded: {{{', '.join(f'{c!r}: {_flow(m)}' for c, m in sorted(vocab.currency_profile_excluded.items()))}}}",
        f"  single_onset_bars: {vocab.single_onset_bars}",
        "density_population:",
    ]
    for d in vocab.densities:
        lines.append(
            f"  - {{catalog_number: {_yq(d.catalog_number)}, ordinal: {d.ordinal}, "
            f"title: {_yq(d.title)}, metre: {_yq(d.metre)}, bars: {d.two_voice_bars}, "
            f"density: {d.density}, equal_rate: {d.equal_rate}, "
            f"curve: [{', '.join(str(c) for c in d.curve)}]}}")
    lines.append("metre_profiles:")
    lines.extend(f"  {_profile(p)}" for p in vocab.profiles)
    lines.append("currency_profiles:")
    for currency, profiles in sorted(vocab.currency_profiles.items()):
        lines.append(f"  '{currency}':")
        lines.extend(f"    {_profile(p)}" for p in profiles)
    return "\n".join(lines) + "\n"


def _profile(p: MetreProfile) -> str:
    """One profile as a flow-mapping entry, `metre_profiles` and `currency_profiles` alike."""
    return (f"'{p.metre}': {{slots: {p.slots}, bars: {p.bars}, "
            f"rates: [{', '.join(str(r) for r in p.rates)}]}}")


def _flow(counts: dict[str, int]) -> str:
    """A name -> count map as a YAML flow mapping, keys sorted -- every count map the header states."""
    return "{" + ", ".join(f"{k!r}: {v}" for k, v in sorted(counts.items())) + "}"
