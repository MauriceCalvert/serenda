"""Serenda lab YAML editor — structure-inferred editing of any config *.yaml.

The lab's knob panel exposes a CURATED set of numeric leaves; this module
backs the editor tab, which builds a typed widget model from ANY editable
*.yaml in the repo and supports two fates for an edit:

  * SHADOW — apply the edit to a throwaway shadow tree and compose a
    preview (reusing lab_core.compose_batch); the real file is never
    touched. A pure value edit rides the existing override pipeline; a
    structural edit overwrites the one file inside the shadow.

  * COMMIT — write the edit back to the REAL repo file. A pure value edit
    is patched SURGICALLY into the original bytes (every comment, column
    alignment, flow-spacing and explicit ``null`` survives byte-for-byte,
    located via ruamel's line/col data); a structural edit is reconciled
    into a ruamel round-trip tree (comments on surviving nodes preserved)
    and reserialised. BOTH paths pass a re-parse proof gate before any
    write, and the surgical path falls back to the ruamel path if its
    proof fails — so a reconcile bug aborts or degrades rather than
    corrupts tracked source.

ruamel.yaml (round-trip mode) is the one third-party import the lab uses;
it is confined to this module — lab_core and serve stay stdlib-faithful.

Why surgical at all (not just ruamel): a ruamel load->dump is byte-identical
on most files but cosmetically normalises ~43% of the corpus (column
alignment, flow-collection inner spacing, explicit ``null`` -> empty). That
is semantically safe but produces a noisy reformatting diff for a single
value edit. Surgical patching keeps a value commit byte-clean everywhere.
"""

from __future__ import annotations

import difflib
import hashlib
import io
import os
import tempfile
from pathlib import Path

import yaml
from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.scalarstring import (
    DoubleQuotedScalarString,
    FoldedScalarString,
    LiteralScalarString,
    SingleQuotedScalarString,
)

import lab_core

# ---------------------------------------------------------------------------
# Editable-file scope
# ---------------------------------------------------------------------------
#
# The editable set must equal the writable set: one predicate gates listing
# AND read/preview/diff/commit, so a file the tree refuses to list can never
# be written (no hidden write surface).

EXCLUDE_SEGMENTS: frozenset[str] = frozenset(
    {".git", "__pycache__", ".pytest_cache", "node_modules", "fluidsynth"}
)
# Generated / non-config trees, matched as ROOT-relative forward-slash
# prefixes. ``output/`` covers output/lab, its _shadow builds, runs and
# auditions; ``src/output/`` covers the pipeline's scratch outputs.
EXCLUDE_PREFIXES: tuple[str, ...] = (
    "output/",
    "gestures/out/",
    "tools/lab/output/",
    "src/output/",
)


def is_editable_rel(rel: str) -> bool:
    """Pure include/exclude predicate over a forward-slash ROOT-relative path.

    True iff the suffix is ``.yaml`` AND no path segment is an excluded
    directory name AND the path starts with no excluded prefix. No I/O; the
    single source of truth shared by listing and every read/write route."""
    if not rel.lower().endswith(".yaml"):
        return False
    if any(seg in EXCLUDE_SEGMENTS for seg in rel.split("/")):
        return False
    return not any(rel.startswith(prefix) for prefix in EXCLUDE_PREFIXES)


def _excluded_dir(rel_dir: str, name: str) -> bool:
    child: str = name if rel_dir == "." else f"{rel_dir}/{name}"
    if name in EXCLUDE_SEGMENTS:
        return True
    return any(
        child == prefix.rstrip("/") or child.startswith(prefix)
        for prefix in EXCLUDE_PREFIXES
    )


def list_editable_files(root: Path | None = None) -> list[str]:
    """Every editable *.yaml under *root* as sorted forward-slash relpaths.

    Walks with in-place pruning of excluded directories (never descends one)
    and never parses a file, so a single malformed doc cannot break the
    listing. Deterministic (sorted). *root* defaults to the repo root, bound
    at call time so a relocated tree (or a test) is honoured."""
    root = lab_core.ROOT if root is None else root
    root_resolved: Path = root.resolve()
    out: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir: str = Path(dirpath).resolve().relative_to(root_resolved).as_posix()
        dirnames[:] = [d for d in dirnames if not _excluded_dir(rel_dir, d)]
        for name in filenames:
            rel: str = name if rel_dir == "." else f"{rel_dir}/{name}"
            if is_editable_rel(rel):
                out.append(rel)
    return sorted(out)


def resolve_editable(rel: str, root: Path | None = None) -> Path:
    """The ONLY client-string -> path gateway. Rejects anything not a real
    editable yaml inside the repo with a message naming the offender. *root*
    is bound at call time so a relocated tree (or a test root) is honoured."""
    root = lab_core.ROOT if root is None else root
    assert rel, "yaml path must not be empty"
    norm: str = rel.replace("\\", "/")
    assert ".." not in Path(norm).parts, f"path escape in yaml path {rel!r}"
    assert is_editable_rel(norm), (
        f"not an editable yaml path: {rel!r} (must end .yaml and lie outside "
        f"output/generated/vcs dirs)"
    )
    target: Path = (root / norm).resolve()
    assert target.is_relative_to(root.resolve()), (
        f"yaml path escapes repo root: {rel!r}"
    )
    assert target.is_file(), f"yaml file not found: {rel!r}"
    return target


# ---------------------------------------------------------------------------
# ruamel round-trip engine (deterministic config)
# ---------------------------------------------------------------------------


def _make_yaml() -> YAML:
    y: YAML = YAML()  # round-trip mode
    y.preserve_quotes = True
    y.width = 4096  # never reflow long flow lists or aligned values
    y.map_indent = 2
    y.sequence_indent = 4
    y.sequence_dash_offset = 2
    return y


# One reused instance: deterministic emission across calls and processes.
_YAML: YAML = _make_yaml()


def _rt_load(text: str) -> object:
    return _YAML.load(text)


def _rt_dump(tree: object) -> str:
    buf: io.StringIO = io.StringIO()
    _YAML.dump(tree, buf)
    return buf.getvalue()


def _safe_load_or_none(text: str) -> object:
    """yaml.safe_load that returns a sentinel object on a parse error instead
    of raising — the proof gate must be able to REJECT unparseable surgical
    output and fall back, which is exactly the 'absolutely necessary' case for
    a guarded parse (mirrors serve.py's one deliberate try/except)."""
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError:
        return _PARSE_FAILED


_PARSE_FAILED: object = object()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Widget model — structure inferred from the value, no cross-file knowledge
# ---------------------------------------------------------------------------
#
# A node is {kind, path, ...}. kind in
# {int, float, bool, str, blockstr, null, list, map}. A map child carries its
# 'key'; a list child carries its origin index 'oid' (the load-bearing handle
# for comment-safe reorder). Scalars carry 'value'; numbers carry
# min/max/step (reusing lab_core.default_range); block scalars carry
# style/chomp; containers carry 'flow' and 'children'.


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _keykind(key: object) -> str:
    """The type of a map key, so edited_to_plain can reproduce it exactly. YAML
    keys are usually strings but may be ints (e.g. the scale-degree tables in
    data/harmony keyed 1..7); a stringified key would fail the proof-gate
    comparison against the re-parsed file."""
    if isinstance(key, bool):
        return "bool"
    if isinstance(key, int):
        return "int"
    if isinstance(key, float):
        return "float"
    if key is None:
        return "null"
    return "str"


def _plain_key(child: dict) -> object:
    """Reconstruct a map child's original key from its display string and the
    captured keykind. New keys added in the UI are strings (keykind absent)."""
    keykind: str = child.get("keykind", "str")
    key: str = child["key"]
    if keykind == "int":
        return int(key)
    if keykind == "float":
        return float(key)
    if keykind == "bool":
        return key.strip().lower() in ("true", "yes", "on")
    if keykind == "null":
        return None
    return key


def _flow_of(node: object) -> bool:
    fa = getattr(node, "fa", None)
    return bool(fa is not None and fa.flow_style())


def _block_indicator(text_lines: list[str], pos: tuple[int, int]) -> tuple[str, str]:
    """(style, chomp) of a block scalar, read from its header in the source
    text at *pos*. style in {literal, folded}; chomp in {clip, strip, keep}.
    Reading from the bytes is robust where ruamel exposes no chomp accessor."""
    line, col = pos
    head: str = text_lines[line][col:] if line < len(text_lines) else ""
    assert head[:1] in ("|", ">"), (
        f"expected a block-scalar header at line {line + 1}, found {head[:8]!r}"
    )
    style: str = "literal" if head[0] == "|" else "folded"
    rest: str = head[1:].strip()
    if rest.startswith("-"):
        return style, "strip"
    if rest.startswith("+"):
        return style, "keep"
    return style, "clip"


def to_widget_model(
    node: object,
    dotted: str,
    text_lines: list[str],
    parent: object = None,
    accessor: object = None,
    key: str | None = None,
    oid: int | None = None,
) -> dict:
    """Classify *node* into a recursive widget node by TYPE/shape only."""
    base: dict = {"path": dotted}
    if key is not None:
        base["key"] = key
    if oid is not None:
        base["oid"] = oid

    if isinstance(node, bool):  # before int: bool is an int subclass
        return {**base, "kind": "bool", "value": bool(node)}
    if isinstance(node, (LiteralScalarString, FoldedScalarString)):
        style, chomp = _block_indicator(text_lines, _value_pos(parent, accessor))
        return {**base, "kind": "blockstr", "value": str(node),
                "style": style, "chomp": chomp}
    if isinstance(node, int):
        lo, hi, step = lab_core.default_range(value=float(node))
        return {**base, "kind": "int", "value": int(node),
                "min": lo, "max": hi, "step": 1}
    if isinstance(node, float):
        lo, hi, step = lab_core.default_range(value=float(node))
        return {**base, "kind": "float", "value": float(node),
                "min": lo, "max": hi, "step": step}
    if node is None:
        return {**base, "kind": "null", "value": None}
    if isinstance(node, str):
        return {**base, "kind": "str", "value": str(node)}
    if isinstance(node, dict):
        children: list[dict] = []
        for k, v in node.items():
            seg: str = f"{dotted}.{k}" if dotted else str(k)
            child: dict = to_widget_model(
                node=v, dotted=seg, text_lines=text_lines,
                parent=node, accessor=k, key=str(k),
            )
            child["keykind"] = _keykind(key=k)
            children.append(child)
        return {**base, "kind": "map", "flow": _flow_of(node), "children": children}
    if isinstance(node, list):
        kids: list[dict] = []
        for i, v in enumerate(node):
            seg = f"{dotted}.{i}" if dotted else str(i)
            kids.append(to_widget_model(
                node=v, dotted=seg, text_lines=text_lines,
                parent=node, accessor=i, oid=i,
            ))
        return {**base, "kind": "list", "flow": _flow_of(node), "children": kids}
    assert False, f"unrepresentable yaml value at {dotted!r}: {type(node).__name__}"


def build_model(rel: str) -> dict:
    """Read *rel* into {path, sha256, raw, model}. The top doc must be a map
    or list — a bare scalar / empty file has no editable structure."""
    path: Path = resolve_editable(rel=rel)
    text: str = path.read_text(encoding="utf-8")
    tree: object = _rt_load(text)
    assert isinstance(tree, (dict, list)), (
        f"{rel} has no editable structure — it is "
        + ("empty or contains only comments"
           if tree is None
           else f"a top-level {type(tree).__name__}, not a mapping or list")
        + ". Open a file with key/value structure to edit it."
    )
    model: dict = to_widget_model(
        node=tree, dotted="", text_lines=text.splitlines(keepends=True),
    )
    return {"path": rel, "sha256": sha256_text(text), "raw": text, "model": model}


def edited_to_plain(node: dict) -> object:
    """Project the widget model back to a plain Python value for the proof
    gate. kind is the int/float source of truth (JSON sends 5 for 5 and 5.0)."""
    assert isinstance(node, dict) and "kind" in node, f"malformed model node: {node!r}"
    kind: str = node["kind"]
    if kind == "map":
        return {
            _plain_key(child=child): edited_to_plain(node=child)
            for child in node["children"]
        }
    if kind == "list":
        return [edited_to_plain(node=child) for child in node["children"]]
    if kind == "int":
        assert float(node["value"]) == int(node["value"]), (
            f"int widget {node['path']!r} holds fractional {node['value']!r}"
        )
        return int(node["value"])
    if kind == "float":
        return float(node["value"])
    if kind == "bool":
        return bool(node["value"])
    if kind == "null":
        return None
    if kind in ("str", "blockstr"):
        return str(node["value"])
    assert False, f"unknown widget kind {kind!r} at {node.get('path')!r}"


# ---------------------------------------------------------------------------
# Edit planning: surgical value-patch vs structural reconcile
# ---------------------------------------------------------------------------


def _value_pos(parent: object, accessor: object) -> tuple[int, int]:
    """0-based (line, col) where the value addressed by *accessor* begins in
    its parent container, from ruamel's line-col data."""
    assert parent is not None, "value position requested for a top-level node"
    data = parent.lc.data
    assert accessor in data, (
        f"no line-col for {accessor!r}; the file's formatting is not surgically "
        f"addressable here"
    )
    entry = data[accessor]
    if isinstance(parent, dict):
        return int(entry[2]), int(entry[3])  # value line, value col
    return int(entry[0]), int(entry[1])      # seq item line, col


def plan_edit(edited: dict, rt_tree: object) -> tuple[dict, bool]:
    """Walk *edited* against the round-trip parse *rt_tree*.

    Returns (changes, structural). When structural is False, *changes* maps a
    dotted path -> (parent_rt, accessor, new_value, kind, in_flow) for every
    SAME-KIND scalar value that changed and is surgically patchable. When
    structural is True the edit needs a full reconcile+reserialise and
    *changes* is empty (it is not used)."""
    changes: dict[str, tuple] = {}
    structural: bool = not _plan(edited=edited, rt=rt_tree, changes=changes)
    if structural:
        changes.clear()
    return changes, structural


def _plan(edited: dict, rt: object, changes: dict) -> bool:
    """True iff the whole subtree is reachable by surgical scalar patches.
    Records each changed scalar in *changes*. False => structural."""
    kind: str = edited["kind"]
    if kind == "map":
        if not isinstance(rt, dict):
            return False
        items: list = list(rt.items())
        if len(items) != len(edited["children"]):
            return False
        for child, (rk, rv) in zip(edited["children"], items):
            if child.get("key") != str(rk):
                return False  # add/remove/reorder/rename
            if not _plan_child(child=child, rt=rv, parent=rt, accessor=rk,
                               in_flow=_flow_of(rt), changes=changes):
                return False
        return True
    if kind == "list":
        if not isinstance(rt, list):
            return False
        oids: list = [child.get("oid") for child in edited["children"]]
        if oids != list(range(len(rt))):
            return False  # add/remove/reorder
        for i, child in enumerate(edited["children"]):
            if not _plan_child(child=child, rt=rt[i], parent=rt, accessor=i,
                               in_flow=_flow_of(rt), changes=changes):
                return False
        return True
    # A bare scalar top-level never reaches here (build_model forbids it).
    return False


def _plan_child(child: dict, rt: object, parent: object, accessor: object,
                in_flow: bool, changes: dict) -> bool:
    kind: str = child["kind"]
    if kind in ("map", "list"):
        return _plan(edited=child, rt=rt, changes=changes)
    # scalar of some kind; the on-disk node must be the SAME kind for a
    # surgical swap. A kind change (e.g. null -> str) is structural.
    if not _same_scalar_kind(kind=kind, rt=rt):
        return False
    if kind == "blockstr":
        # Block-scalar text edits go through the ruamel path; an UNCHANGED
        # block scalar stays surgical (nothing recorded).
        return str(child["value"]) == str(rt)
    new_value: object = edited_to_plain(node=child)
    if new_value == _scalar_plain(rt) and type(new_value) is type(_scalar_plain(rt)):
        return True  # unchanged
    changes[child["path"]] = (parent, accessor, new_value, kind, in_flow)
    return True


def _same_scalar_kind(kind: str, rt: object) -> bool:
    if kind == "bool":
        return isinstance(rt, bool)
    if kind == "int":
        return isinstance(rt, int) and not isinstance(rt, bool)
    if kind == "float":
        return isinstance(rt, float)
    if kind == "null":
        return rt is None
    if kind == "blockstr":
        return isinstance(rt, (LiteralScalarString, FoldedScalarString))
    if kind == "str":
        return isinstance(rt, str) and not isinstance(
            rt, (LiteralScalarString, FoldedScalarString)
        )
    return False


def _scalar_plain(rt: object) -> object:
    if isinstance(rt, bool):
        return bool(rt)
    if isinstance(rt, int):
        return int(rt)
    if isinstance(rt, float):
        return float(rt)
    if rt is None:
        return None
    return str(rt)


# ---------------------------------------------------------------------------
# Surgical patch (byte-perfect value edits)
# ---------------------------------------------------------------------------


def _scalar_end(line: str, col: int, in_flow: bool) -> int:
    """Exclusive end index of the scalar TOKEN starting at *col* in *line*,
    excluding any trailing whitespace and the optional ` #` comment. In flow
    context the token also ends at a , ] } delimiter."""
    s: str = line[col:]
    quote: str = s[:1]
    if quote in ('"', "'"):
        i: int = 1
        while i < len(s):
            ch: str = s[i]
            if ch == quote:
                if quote == "'" and s[i + 1: i + 2] == "'":  # '' escape
                    i += 2
                    continue
                return col + i + 1
            if quote == '"' and ch == "\\":
                i += 2
                continue
            i += 1
        return col + len(s.rstrip("\n"))  # unterminated: to EOL (gate will reject)
    # plain scalar
    end: int = len(s)
    hash_at: int = s.find(" #")
    if hash_at >= 0:
        end = hash_at
    if in_flow:
        for delim in (",", "]", "}"):
            d: int = s.find(delim)
            if 0 <= d < end:
                end = d
    token: str = s[:end].rstrip()
    return col + len(token)


def _fmt_float(value: float) -> str:
    """Render a float so an integral value keeps its '.0' (0.0 never becomes
    0). repr round-trips the float exactly."""
    return repr(float(value))


def _render_scalar(new_value: object, kind: str, old_render: str) -> str:
    if kind == "int":
        return str(int(new_value))
    if kind == "float":
        return _fmt_float(value=float(new_value))
    if kind == "bool":
        return "true" if new_value else "false"
    if kind == "str":
        return _render_string(text=str(new_value), old_render=old_render)
    assert False, f"surgical render does not handle kind {kind!r}"


def _render_string(text: str, old_render: str) -> str:
    """Render *text* preserving the old quote style where possible; quote when
    a plain scalar would be unsafe. The proof gate is the backstop — an
    unsafe render that re-parses wrong forces the ruamel fallback."""
    lead: str = old_render[:1]
    if lead == '"' or (lead != "'" and _needs_quote(text=text)):
        escaped: str = text.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    if lead == "'":
        return "'" + text.replace("'", "''") + "'"
    return text


_UNSAFE_PLAIN: frozenset[str] = frozenset({
    "", "null", "Null", "NULL", "~", "true", "True", "TRUE",
    "false", "False", "FALSE", "yes", "Yes", "no", "No", "on", "On",
    "off", "Off",
})


def _needs_quote(text: str) -> bool:
    if text in _UNSAFE_PLAIN:
        return True
    if text != text.strip():
        return True
    if text[:1] in "!&*?|>%@`\"'#,[]{}":
        return True
    if ": " in text or " #" in text or text.endswith(":"):
        return True
    # a bare number-looking string must be quoted to stay a string
    stripped: str = text.lstrip("+-")
    if stripped.replace(".", "", 1).isdigit():
        return True
    return False


def surgical_text(text: str, changes: dict) -> str | None:
    """Patch every change into *text*, returning the new text, or None if a
    position is not addressable. Patches are applied right-to-left within a
    line so multiple edits on one line (a flow map) do not shift each other."""
    if not changes:
        return text
    lines: list[str] = text.splitlines(keepends=True)
    patches: list[tuple[int, int, int, str]] = []
    for parent, accessor, new_value, kind, in_flow in changes.values():
        line_no, col = _value_pos(parent=parent, accessor=accessor)
        if line_no >= len(lines):
            return None
        end: int = _scalar_end(line=lines[line_no], col=col, in_flow=in_flow)
        rendered: str = _render_scalar(
            new_value=new_value, kind=kind, old_render=lines[line_no][col:end],
        )
        patches.append((line_no, col, end, rendered))
    patches.sort(key=lambda p: (p[0], p[1]), reverse=True)
    for line_no, col, end, rendered in patches:
        lines[line_no] = lines[line_no][:col] + rendered + lines[line_no][end:]
    return "".join(lines)


# ---------------------------------------------------------------------------
# Structural reconcile (comment-preserving, for add/remove/reorder)
# ---------------------------------------------------------------------------


def reconcile(rt_node: object, edited: dict) -> None:
    """Mutate the ruamel round-trip parse *rt_node* IN PLACE to match
    *edited*, never replacing a surviving container (so its comments survive
    by construction). Side-effect only."""
    kind: str = edited["kind"]
    if kind == "map":
        _reconcile_map(node=rt_node, edited=edited)
        return
    if kind == "list":
        _reconcile_seq(node=rt_node, edited=edited)
        return
    assert False, "reconcile entered on a scalar; scalars are set by the parent"


def _reconcile_map(node: object, edited: dict) -> None:
    assert isinstance(node, dict), (
        f"shape drift: file has {type(node).__name__} where the model expects a "
        f"map at {edited['path']!r}; reload the file"
    )
    want_keys: list[str] = [child["key"] for child in edited["children"]]
    by_key: dict[str, dict] = {child["key"]: child for child in edited["children"]}
    # 1. delete removed keys (ruamel re-associates trailing comments)
    for existing in [k for k in list(node.keys()) if str(k) not in by_key]:
        del node[existing]
    # 2. survivors mutated in place / recursed; new keys appended in model order
    str_to_orig: dict[str, object] = {str(k): k for k in node.keys()}
    survivor_order: list[str] = [k for k in want_keys if k in str_to_orig]
    on_disk_survivors: list[str] = [str(k) for k in node.keys() if str(k) in by_key]
    assert on_disk_survivors == survivor_order, (
        f"map-key reorder is not supported in v1 at {edited['path']!r}; edit the "
        f"file directly to reorder keys"
    )
    for key in want_keys:
        child: dict = by_key[key]
        if key in str_to_orig:
            orig_key: object = str_to_orig[key]
            if child["kind"] in ("map", "list"):
                reconcile(rt_node=node[orig_key], edited=child)
            else:
                node[orig_key] = _coerce_scalar(old=node[orig_key], child=child)
        else:
            node[key] = _build_plain(child=child)


def _reconcile_seq(node: object, edited: dict) -> None:
    assert isinstance(node, list), (
        f"shape drift: file has {type(node).__name__} where the model expects a "
        f"list at {edited['path']!r}; reload the file"
    )
    orig_len: int = len(node)
    prepared: list[tuple[str, int | None, object]] = []
    for child in edited["children"]:
        oid: int | None = child.get("oid")
        if oid is not None:
            assert 0 <= oid < orig_len, (
                f"stale oid {oid} for list at {edited['path']!r}; reload the file"
            )
            if child["kind"] in ("map", "list"):
                reconcile(rt_node=node[oid], edited=child)
                prepared.append(("keep", oid, node[oid]))
            else:
                prepared.append(("keep", oid, _coerce_scalar(old=node[oid], child=child)))
        else:
            prepared.append(("new", None, _build_plain(child=child)))
    identity: bool = (
        len(prepared) == orig_len
        and all(tag == "keep" for tag, _, _ in prepared)
        and [oid for _, oid, _ in prepared] == list(range(orig_len))
    )
    if identity:
        for idx, (_, _, obj) in enumerate(prepared):
            if not isinstance(obj, (dict, list)):
                node[idx] = obj  # in-place; ca.items[idx] (the comment) untouched
        return
    # Structural: snapshot index-attached comments by oid, rebuild, re-seat at
    # the NEW index so a survivor's comment moves WITH the survivor. (ruamel
    # CommentedSeq comments are index-keyed; a positional shuffle mis-associates.)
    ca_by_oid: dict[int, object] = {
        oid: node.ca.items.get(oid)
        for tag, oid, _ in prepared if tag == "keep"
    } if isinstance(node, CommentedSeq) else {}
    del node[:]
    if isinstance(node, CommentedSeq):
        node.ca.items.clear()
    for new_index, (tag, oid, obj) in enumerate(prepared):
        node.append(obj)
        if tag == "keep" and ca_by_oid.get(oid) is not None:
            node.ca.items[new_index] = ca_by_oid[oid]


def _coerce_scalar(old: object, child: dict) -> object:
    kind: str = child["kind"]
    if kind == "bool":
        return bool(child["value"])
    if kind == "null":
        return None
    if kind == "int":
        assert float(child["value"]) == int(child["value"]), (
            f"int widget {child['path']!r} got fractional {child['value']!r}"
        )
        return int(child["value"])
    if kind == "float":
        return float(child["value"])
    if kind == "str":
        return _restyle_string(old=old, text=str(child["value"]))
    if kind == "blockstr":
        return _rewrap_block(child=child)
    assert False, f"_coerce_scalar on non-scalar kind {kind!r}"


def _restyle_string(old: object, text: str) -> object:
    if isinstance(old, DoubleQuotedScalarString):
        return DoubleQuotedScalarString(text)
    if isinstance(old, SingleQuotedScalarString):
        return SingleQuotedScalarString(text)
    return text


def _rewrap_block(child: dict) -> object:
    style: str = child.get("style", "literal")
    chomp: str = child.get("chomp", "clip")
    body: str = str(child["value"])
    if chomp == "strip":
        body = body.rstrip("\n")
    elif chomp == "clip":
        body = body.rstrip("\n") + "\n"
    cls = LiteralScalarString if style == "literal" else FoldedScalarString
    return cls(body)


def _build_plain(child: dict) -> object:
    """Construct a fresh ruamel-friendly value for a genuinely NEW slot (no
    comment to preserve)."""
    kind: str = child["kind"]
    if kind == "map":
        out: CommentedMap = CommentedMap()
        for sub in child["children"]:
            out[sub["key"]] = _build_plain(child=sub)
        out.fa.set_flow_style() if child.get("flow") else out.fa.set_block_style()
        return out
    if kind == "list":
        seq: CommentedSeq = CommentedSeq()
        for sub in child["children"]:
            seq.append(_build_plain(child=sub))
        seq.fa.set_flow_style() if child.get("flow") else seq.fa.set_block_style()
        return seq
    if kind == "blockstr":
        return _rewrap_block(child=child)
    return edited_to_plain(node=child)


def serialise(rt_tree: object) -> str:
    return _rt_dump(tree=rt_tree)


# ---------------------------------------------------------------------------
# Shared diff/preview/commit core, with the proof gate
# ---------------------------------------------------------------------------


def unified_diff_text(old_text: str, new_text: str, rel: str) -> str:
    if old_text == new_text:
        return ""
    return "".join(difflib.unified_diff(
        old_text.splitlines(keepends=True),
        new_text.splitlines(keepends=True),
        fromfile=f"a/{rel}", tofile=f"b/{rel}",
    ))


def reconciled_text(rel: str, edited: dict, expect_sha: str) -> tuple[str, str, str]:
    """Shared core of diff/preview/commit. Re-reads the live file, enforces the
    optimistic-concurrency sha gate, produces the new text (surgical when the
    edit is pure same-kind value changes, else a ruamel reconcile), and runs
    the proof gate: the bytes about to be written must re-parse to exactly the
    approved model. Returns (old_text, new_text, new_sha256)."""
    path: Path = resolve_editable(rel=rel)
    old_text: str = path.read_text(encoding="utf-8")
    assert sha256_text(old_text) == expect_sha, (
        f"{rel} changed on disk since you loaded it; reload the file before "
        f"saving (your edits would otherwise clobber the newer version)"
    )
    expected: object = edited_to_plain(node=edited)
    tree: object = _rt_load(old_text)
    changes, structural = plan_edit(edited=edited, rt_tree=tree)

    new_text: str | None = None
    if not structural:
        candidate: str | None = surgical_text(text=old_text, changes=changes)
        if candidate is not None and _safe_load_or_none(candidate) == expected:
            new_text = candidate
    if new_text is None:
        # Structural edit, or surgical could not prove out: reconcile into the
        # round-trip tree and reserialise (comments on survivors preserved).
        tree = _rt_load(old_text)  # fresh tree (plan may have touched scalars)
        reconcile(rt_node=tree, edited=edited)
        new_text = serialise(rt_tree=tree)
        reparsed: object = _safe_load_or_none(new_text)
        assert reparsed == expected, (
            f"reconcile produced YAML that does not re-parse to the edited model "
            f"for {rel}; refusing to write (this is a reconcile defect, not your "
            f"edit)"
        )
    return old_text, new_text, sha256_text(new_text)


def diff_only(rel: str, edited: dict, expect_sha: str) -> dict:
    old_text, new_text, new_sha = reconciled_text(
        rel=rel, edited=edited, expect_sha=expect_sha,
    )
    return {
        "path": rel,
        "diff": unified_diff_text(old_text=old_text, new_text=new_text, rel=rel),
        "changed": new_text != old_text,
        "base_sha256": expect_sha,
        "new_sha256": new_sha,
    }


def _atomic_write(path: Path, text: str) -> None:
    """Byte-stable atomic write: temp file in the target's own directory, then
    os.replace (atomic on the same volume). A crash mid-write leaves the
    original intact. No RNG/timestamp/pid in the content."""
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), suffix=".yaml.tmp")
    tmp: Path = Path(tmp_name)
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.replace(str(tmp), str(path))


def commit_to_source(rel: str, edited: dict, expect_sha: str) -> dict:
    old_text, new_text, new_sha = reconciled_text(
        rel=rel, edited=edited, expect_sha=expect_sha,
    )
    if new_text == old_text:
        return {"path": rel, "written": False, "changed": False, "diff": "",
                "new_sha256": new_sha}
    path: Path = resolve_editable(rel=rel)
    _atomic_write(path=path, text=new_text)
    written: str = path.read_text(encoding="utf-8")
    assert sha256_text(written) == new_sha, (
        f"post-write verify failed for {rel}: the file on disk does not match "
        f"the intended bytes (a partial or encoding-corrupted write)"
    )
    return {
        "path": rel,
        "written": True,
        "changed": True,
        "diff": unified_diff_text(old_text=old_text, new_text=new_text, rel=rel),
        "new_sha256": new_sha,
    }


# ---------------------------------------------------------------------------
# Shadow preview (compose with the edit applied, source untouched)
# ---------------------------------------------------------------------------


def shadow_preview(rel: str, edited: dict, base_sha: str, brief: dict,
                   tempo_bpm: int, total_bars: int | None,
                   seeds: list[int]) -> list[dict]:
    """Compose a preview of *edited* without touching source.

    The whole reconciled file (surgical for a value edit, ruamel for a
    structural one — both proof-gated by reconciled_text) is written into the
    throwaway shadow via lab_core's file_patch, and the brief is composed
    there. A single path: it sidesteps the leaf-override projection, which
    cannot address a non-string map key (the data/harmony scale-degree tables)
    and would silently mis-resolve it. The real file is never written."""
    _old, new_text, _sha = reconciled_text(
        rel=rel, edited=edited, expect_sha=base_sha,
    )
    records: list[dict] = lab_core.compose_batch(
        brief=brief, tempo_bpm=tempo_bpm, total_bars=total_bars,
        overrides={}, seeds=seeds, file_patch=(rel, new_text),
    )
    for record in records:
        record.setdefault("overrides", {})
        record["_yaml_file"] = rel
    return records
