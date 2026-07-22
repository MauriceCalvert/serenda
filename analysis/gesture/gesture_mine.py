"""Mine a composer's gesture GRAMMAR from a corpus DB (finding #118, D2).

Reads every two-voice piece of a per-composer corpus DB (the sanctioned analysis
source, bulk-loaded like the ruler), reduces each to melody + bass, and accumulates
the bar-level GENERATOR figures into the frozen grammar: per-voice marginals +
succession bigrams, the conversation table P(bass_rhythm | melody_rhythm), and the
imitation degree P(bass 'run' | melody 'run') + bass-sustain fraction. The mining is
the ONLY corpus read; deployment (D3) is deterministic off the frozen YAML.

    python -m analysis.gesture.gesture_mine <corpus.db> <composer> <out.yaml>
"""

import sys
from collections import Counter, defaultdict

import yaml

from analysis.io.corpus_reader import open_ro
from analysis.gesture.gesture_features import melody_bass
from analysis.gesture.gesture_grammar_figures import bar_figures
from analysis.gesture.gesture_regions import piece_notes, piece_tonics


def _counts(counter: Counter) -> dict[str, int]:
    return {figure: int(n) for figure, n in counter.items()}


def _bigrams(table: dict) -> dict[str, dict[str, int]]:
    return {frm: _counts(tos) for frm, tos in table.items()}


def _fresh() -> tuple[dict, dict]:
    """A voice's empty (marginals, succession) accumulators."""
    return ({"tonal": Counter(), "rhythm": Counter()},
            {"tonal": defaultdict(Counter), "rhythm": defaultdict(Counter)})


def _tally(marginals: dict, succession: dict, bars: dict[int, tuple[str, str]]) -> None:
    """Fold one voice's per-bar figures into its marginals + succession bigrams."""
    order = sorted(bars)
    for plane, idx in (("tonal", 0), ("rhythm", 1)):
        seq = [bars[b][idx] for b in order]
        marginals[plane].update(seq)
        for a, b in zip(seq, seq[1:]):
            succession[plane][a][b] += 1


def mine_composer(db_path: str, composer: str) -> dict:
    """The frozen grammar MAPPING of every clean two-voice piece in ``db_path`` -- the
    plain data (analysis produces data/, A009) the loader ``gesture_stream.grammar``
    reads back and validates."""
    conn = open_ro(db_path)
    tonics, notes = piece_tonics(conn), piece_notes(conn)
    conn.close()
    m_marg, m_succ = _fresh()
    b_marg, b_succ = _fresh()
    conversation: dict = defaultdict(Counter)
    pieces = 0
    for pid in tonics:
        lines = melody_bass(notes.get(pid, []))
        if lines is None:
            continue
        pieces += 1
        mbars, bbars = bar_figures(lines[0]), bar_figures(lines[1])
        _tally(m_marg, m_succ, mbars)
        _tally(b_marg, b_succ, bbars)
        for bar in set(mbars) & set(bbars):
            conversation[mbars[bar][1]][bbars[bar][1]] += 1
    assert pieces >= 1, f"{composer}: no clean two-voice pieces in {db_path}"
    run = conversation.get("run", Counter())
    b_rhythm = b_marg["rhythm"]
    return {
        "composer": composer, "pieces": pieces,
        "marginals": {"melody": {k: _counts(v) for k, v in m_marg.items()},
                      "bass": {k: _counts(v) for k, v in b_marg.items()}},
        "succession": {"melody": {k: _bigrams(v) for k, v in m_succ.items()},
                       "bass": {k: _bigrams(v) for k, v in b_succ.items()}},
        "conversation": _bigrams(conversation),
        "imitation": {"degree": run.get("run", 0) / (sum(run.values()) or 1),
                      "bass_sustain": b_rhythm.get("sustain", 0) / (sum(b_rhythm.values()) or 1)}}


def save_grammar(doc: dict, path: str) -> None:
    """Serialise a mined grammar mapping to YAML (block style, stable key order) -- the
    WRITE side; the loader lives in ``gesture_stream.grammar`` (src/, A009)."""
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(doc, handle, sort_keys=False, default_flow_style=False,
                       allow_unicode=False)


def main() -> None:
    assert len(sys.argv) == 4, "usage: gesture_mine.py <corpus.db> <composer> <out.yaml>"
    save_grammar(mine_composer(sys.argv[1], sys.argv[2]), sys.argv[3])


if __name__ == "__main__":
    main()
