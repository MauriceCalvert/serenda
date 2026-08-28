"""Feature extraction over a work-set (analysis_harness.md move B).

The generic successor to the Telemann pass's extract_features.py: the DB layer is
now corpus_reader (quantised Offset/Duration ordered by the rawOffset tuple), the
slice selection is selection.select_movements, and the voice split is slice-declared
(S10.3). Emits one Feat per piece + an optional JSON dump.

    PYTHONPATH=src python -m analysis.features.features --workset X [--limit 0] [--json out.json]

`src` must be on the path: since the import-root collapse the harness lives under
src/ and only pytest.ini's `pythonpath` puts it there, so a bare `python -m` fails.
"""
from __future__ import annotations

import json
import sqlite3
from collections import Counter

from analysis.io.corpus_key import StatedKey, stated_key
from analysis.io.corpus_reader import Row, dur_name, open_ro, voices
from analysis.io.reader import load_any
from common.constants import PITCH_CLASS_NAMES
from analysis.features.feature_calc import (axis_recurrence, bass_step_profile, homorhythm,
                                   imitation_lag, max_pedal_run)
from analysis.features.feature_calc_inner import (inner_notes, register_bands,
                                   running_currency, tacet_profile)
from analysis.features.feature_types import Feat
from analysis.io.selection import (DEFAULT_DB, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)


def _num(value: str | None) -> int:
    """Parse a header value as int, defaulting to 0 (vPiece may hold '' / 'missing')."""
    text = str(value or "").strip()
    return int(text) if text.lstrip("-").isdigit() else 0


# What the key/mode/authority fields hold where the corpus states no key. `WITHHELD` is
# not a key and must never read as one: 52 canonical movements genuinely state none, and
# `''` for the authority is what `form.js`'s anchor tests to decide whether to speak.
WITHHELD = "?"


def _key_fields(conn: sqlite3.Connection, pid: int, header: dict[str, str]) -> dict[str, str]:
    """`key`/`mode`/`key_auth` for one movement -- READ, never defaulted (#0255).

    The canonical corpus states a key for 1,178 of 1,230 prepared movements and the harness
    never selected it: `header.get("inferpitch", "?")` names a LEGACY `vPiece` column that
    the canonical path cannot ever carry, so the default was the only branch that ever ran
    and every movement reached the agent as `?` (L021). `stated_key` already implements the
    precedence #0232 ruled -- catalogue, then the Tier-2 opening area, never a guess.

    The legacy path is unchanged and must stay so: a `vPiece` corpus really does carry
    `inferpitch`, and `stated_key` returns None there, so the header still answers. That is
    the reject fixture's second direction -- a fix that DEMANDS a stated key breaks the
    legacy reader.
    """
    stated: StatedKey | None = stated_key(conn, pid)
    if stated is None:
        return {"key": header.get("inferpitch", WITHHELD),
                "mode": header.get("infermode", WITHHELD), "key_auth": ""}
    return {"key": PITCH_CLASS_NAMES[stated.tonic], "mode": stated.mode,
            "key_auth": stated.authority}


def mean_pitch(voice: list[Row]) -> float:
    """A stream's mean MIDI pitch -- the ONE criterion the treble/bass split uses."""
    assert voice, "mean_pitch: an empty stream has no mean; the caller must gate on it"
    return sum(r.midi for r in voice) / len(voice)


def _treble_bass(vs: dict[str, list[Row]]) -> tuple[list[Row], list[Row]]:
    """The window's HIGHEST-mean and LOWEST-mean streams (#0256).

    It used to take the two BUSIEST and then order that pair by pitch -- so busyness CHOSE
    the pair and pitch only labelled it. On a keyboard texture the bass is the sparsest
    stream by construction, so busyness selects against exactly the line the `bass_*` fields
    are named for: measured over the 77 prelude-and-fugue openings, 33 (42.9%) excluded the
    lowest-mean actuator, every movement with five or more actuators dropped its bass, and
    BWV 852's emitted bass profile (step 0.81 / leap 0.14) was the OPPOSITE of its real
    lowest stream (0.00 / 1.00).

    The fields are `bass_*` and not `lh_*` now, and the rename is the honest half of the
    fix rather than cosmetics: on a three-actuator prelude the streams are soprano/alto/bass
    and the left HAND plays alto+bass, so neither "lowest" nor "two busiest" is a hand. The
    corpus gives actuators, not hands, and the digest may only name what it has.

    This is NOT voice separation, which was built, measured to degrade gait, contour and
    imitation, and excised @8e9d0d7. Nothing here splits a stream: the corpus GIVES the
    actuators (E5/E6) and the defect was purely in choosing and labelling among them.
    """
    assert len(vs) >= 2, (
        f"the window holds {len(vs)} stream(s), so it has no treble/bass pair to measure "
        f"(L021). The old code returned an empty bass here and `bass_step_profile([])` then "
        f"emitted step/leap/static = 0.0/0.0/0.0 and a pedal run of 1 -- four fabricated "
        f"numbers with no flag beside them, on 42 movements corpus-wide. A wrong number at "
        f"least has a plausible magnitude; an invented one does not. Widen the opening "
        f"window, or select a slice whose movements carry more than one actuator.")
    ranked = sorted(vs.values(), key=mean_pitch)
    return ranked[-1], ranked[0]


# Declarative voice-role table (A001): slice-declared, no silent fallback (S10.3). The name
# `keyboard_2hand` is kept because it is the only value any entry point can produce and
# renaming it would be a schema change for no gain -- but what it now selects is a
# treble/bass split over GIVEN streams, not a model of two hands.
_HAND_SPLITTERS = {"keyboard_2hand": _treble_bass}

# The running currency reported when a movement yields no notes at all to measure one
# from: a 16th (whole-note units), the baroque default finest value.
_DEFAULT_FASTEST_CURRENCY: float = 0.0625


def _split(vs: dict[str, list[Row]], roles: str) -> tuple[list[Row], list[Row]]:
    fn = _HAND_SPLITTERS.get(roles)
    assert fn, f"voice_roles {roles!r} has no splitter; built: {sorted(_HAND_SPLITTERS)}"
    return fn(vs)


def features(conn: sqlite3.Connection, num: int, pid: int, *, limit: int = 128,
            roles: str = "keyboard_2hand") -> Feat:
    piece = load_any(conn, pid, limit=limit if limit and limit > 0 else None)
    rows, header = piece.rows, piece.header
    vs = voices(rows)
    treble, bass = _split(vs, roles)
    total = len(rows)
    durs = Counter(dur_name(r.duration) for r in rows)
    fastest = min((r.duration for r in rows), default=_DEFAULT_FASTEST_CURRENCY)
    head = treble[:6]
    axis_pitch, axis_share = axis_recurrence(treble)
    # R3.1 inner-voice characterisation: the streams between the outer pair (feature_calc_inner).
    inner = inner_notes(vs, treble, bass)
    inner_mean, inner_range, inner_tov, inner_bov = register_bands(inner, treble, bass)
    inner_share, inner_min = running_currency(inner, fastest)
    inner_entry, inner_exit, inner_tacet = tacet_profile(inner)
    return Feat(
        num=num, piece_id=pid, **_key_fields(conn, pid, header),
        metre=f'{header.get("timenum", "?")}/{header.get("timeden", "?")}',
        tempo=_num(header.get("tempo")), polyphony=_num(header.get("polyphony")),
        tracks=_num(header.get("tracks")), total_notes=total,
        bars_covered=max((r.bar for r in rows), default=0), voices=len(vs),
        # The notes in NEITHER named stream. A three-actuator prelude has an inner voice and
        # the pair does not cover it; `features.json` used to leave that shortfall to be
        # computed by subtraction, and `args.json` dropped even the operands (D003).
        unnamed_onsets=total - len(treble) - len(bass),
        treble_onsets=len(treble), bass_onsets=len(bass),
        dur_profile={k: round(v / total, 3) for k, v in durs.most_common()},
        fastest_currency=dur_name(fastest),
        running_share=round(sum(1 for r in rows if abs(r.duration - fastest) < 1e-4) / total, 3),
        homorhythm=homorhythm(vs), imitation_lag=imitation_lag(vs),
        treble_axis_pitch=axis_pitch, treble_axis_share=round(axis_share, 3),
        treble_max_pedal_run=max_pedal_run(treble), bass_max_pedal_run=max_pedal_run(bass),
        treble_range=max(r.midi for r in treble) - min(r.midi for r in treble),
        bass_range=max(r.midi for r in bass) - min(r.midi for r in bass),
        head_pitches=" ".join(r.pitch for r in head),
        head_intervals=" ".join(str(head[i + 1].midi - head[i].midi) for i in range(len(head) - 1)),
        inner_streams=max(0, len(vs) - 2),
        inner_mean=inner_mean, inner_range=inner_range,
        inner_treble_overlap=inner_tov, inner_bass_overlap=inner_bov,
        inner_running_share=inner_share,
        inner_fastest_currency=dur_name(inner_min) if inner else "",
        inner_entry_bar=inner_entry, inner_exit_bar=inner_exit, inner_tacet_bars=inner_tacet,
        **{f"bass_{k}": v for k, v in bass_step_profile(bass).items()},
    )
