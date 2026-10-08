"""The head and the scalar spelling every mined artefact shares (never `yaml.dump`).

A mined artefact opens the same way everywhere: its own repo-relative path, a few lines of
purpose, the command that regenerates it, the corpus stamp its ids address, the population
it measured and the caveats a reader must weigh. Four emitters wrote that head four times
(`cadence_mine_report`, `journey_mine_report`, `mine_invention_journey`,
`break_grammar_report`) and three of them opened with `mined_dir(...)` -- the ABSOLUTE path
of the checkout that happened to write the file, which is why the committed artefacts name
`D:/projects/Barok/...`, a directory that exists on no machine here. The path is a POINTER,
and a pointer into someone else's filesystem points nowhere: `render_head` takes the
repo-relative path and refuses an absolute one.

The rendering rules are the repo's (S10.2): hand-rolled, ASCII, one fact per line, and a
value's spelling fixed HERE so two artefacts cannot disagree about how a Fraction is
written. Fractions are quoted `'n/d'` because unquoted `1/2` is a YAML string anyway and
quoting says so; a reader takes them back with `Fraction(text)`.
"""
from __future__ import annotations

from fractions import Fraction
from common.ticks import Ticks

from analysis.io.corpus_provenance import CorpusStamp

# A string is quoted unless it is a plain word: a leading non-letter or an embedded ': '
# would otherwise re-parse as something else (a number, a nested mapping).
_SAFE_LEAD = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
_UNSAFE_IN = (": ", "#", ",", "[", "]", "{", "}")
# Characters this emitter cannot spell: it escapes nothing by design, so a value
# carrying one is reworded at its source rather than mangled here.
_NO_ESCAPE = ('"', "\\", "\n")


def render_scalar(value: object) -> str:
    """One YAML scalar. Containers are NOT scalars -- `render_flow` takes those."""
    assert not isinstance(value, (list, tuple, dict)), (
        f"render_scalar got a {type(value).__name__}; a container is rendered by "
        f"render_flow, so a caller cannot invent a second spelling for it")
    if value is None:
        return "null"
    if isinstance(value, bool):                       # before int: bool IS an int
        return "true" if value else "false"
    if isinstance(value, (Fraction, Ticks)):
        return f'"{value.numerator}/{value.denominator}"'
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    assert isinstance(value, str), (
        f"render_scalar cannot spell a {type(value).__name__} ({value!r}); add the type "
        f"here rather than str()-ing it at a call site")
    assert not any(ch in value for ch in _NO_ESCAPE), (
        f"string {value!r} carries a quote, a backslash or a newline; this emitter does no "
        f"escaping by design (S10.2: hand-rolled, one fact per line) -- reword the text")
    return f'"{value}"' if _needs_quotes(value) else value


def _needs_quotes(text: str) -> bool:
    """A string that would re-parse as something else, or as nothing, is quoted."""
    if not text or text[0] not in _SAFE_LEAD:
        return True
    return any(token in text for token in _UNSAFE_IN)


def render_flow(value: object) -> str:
    """A scalar, or a container as a YAML FLOW form: `[a, b]`, `{k: v}`, nested."""
    if isinstance(value, dict):
        body = ", ".join(f"{_flow_key(k)}: {render_flow(v)}" for k, v in value.items())
        return "{" + body + "}"
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(render_flow(item) for item in value) + "]"
    return render_scalar(value)


def _flow_key(key: object) -> str:
    """A mapping key. Ints stay bare (`{1: 4, 2: 2}`); strings follow the scalar rule."""
    assert isinstance(key, (str, int)) and not isinstance(key, bool), (
        f"a mapping key must be a string or an int, got {type(key).__name__} ({key!r})")
    return render_scalar(key)


def render_mapping(mapping: dict, *, indent: int) -> list[str]:
    """Block-style `key: value` lines at *indent* spaces, values in flow form."""
    assert indent >= 0, f"indent must not be negative, got {indent}"
    pad = " " * indent
    return [f"{pad}{_flow_key(key)}: {render_flow(value)}" for key, value in mapping.items()]


def render_rows(rows: list, *, indent: int) -> list[str]:
    """One YAML flow sequence per row: `  - [1, IAC, 4, "i"]`. An empty list renders `[]`
    at the caller's key, never a bare `-`, so the absence is a stated fact."""
    assert indent >= 0, f"indent must not be negative, got {indent}"
    pad = " " * indent
    return [f"{pad}- {render_flow(list(row))}" for row in rows]


def render_head(*, rel_path: str, purpose: list[str], regenerate: str, stamp: CorpusStamp,
                population: dict, caveats: list[str]) -> list[str]:
    """The comment head plus the `corpus:`, `population:` and `caveats:` blocks."""
    assert rel_path and not rel_path.startswith(("/", "\\")) and ":" not in rel_path, (
        f"rel_path {rel_path!r} must be REPO-RELATIVE with forward slashes -- an absolute "
        f"path names the writing checkout, which is not where the reader is")
    assert purpose, f"{rel_path}: a mined artefact states what it is for"
    assert regenerate, f"{rel_path}: a mined artefact states the command that rebuilds it"
    assert population, f"{rel_path}: a mined artefact states the population it measured"
    return [
        f"# {rel_path}",
        *(f"# {line}" for line in purpose),
        "# Regenerable:",
        f"#   {regenerate}",
        "corpus:",
        f"  schema:      {stamp.schema}",
        f"  db_label:    {stamp.db_label}",
        "  derivations: " + render_flow(list(stamp.derivations)),
        "population:",
        *render_mapping(population, indent=2),
        "caveats:" + ("" if caveats else " []"),
        *(f"  - {render_scalar(line)}" for line in caveats),
    ]
