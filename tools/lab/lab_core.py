"""Sérenda lab core — knob manifest, shadow data builds, run records.

The lab never mutates the real tree: each compose copies src/ + tools/
+ data/ into a shadow directory under output/lab/ (gitignored), patches
the changed YAML values into the shadow copies, and runs the composition
there via shadow_runner.py in a subprocess. Knob identity is
"<relpath>::<dotted.path>", e.g.
"data/episode/solver_config.yaml::suspension_reward".
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import yaml

LAB_DIR: Path = Path(__file__).resolve().parent
ROOT: Path = LAB_DIR.parent.parent
MANIFEST_PATH: Path = LAB_DIR / "manifest.yaml"
MANUAL_PATH: Path = LAB_DIR / "MANUAL.md"
PRESETS_DIR: Path = LAB_DIR / "presets"
SUBJECTS_DIR: Path = LAB_DIR / "subjects"
LAB_OUTPUT_DIR: Path = ROOT / "output" / "lab"
SHADOW_PARENT: Path = LAB_OUTPUT_DIR / "_shadow"
SHADOW_TREES: tuple[str, ...] = ("src", "tools", "data")
SHADOW_IGNORE = shutil.ignore_patterns(
    "__pycache__", "*.pyc", ".pytest_cache", "presets", "_shadow",
)
COMPOSE_TIMEOUT_S: int = 600

# Server-side HQ rendering (portable FluidSynth lives in the repo at
# fluidsynth/, gitignored; browser soundfonts were judged inadequate,
# operator verdict 2026-06-11). Every *.sf2 in the folder is offered
# in the UI. Overridable via environment.
FLUIDSYNTH_DIR: Path = Path(os.environ.get(
    "SERENDA_FLUIDSYNTH_DIR", str(ROOT / "fluidsynth"),
))
FLUIDSYNTH_EXE: Path = FLUIDSYNTH_DIR / "bin" / "fluidsynth.exe"
# The pipeline composes for harpsichord, so the harpsichord bank is the
# default HQ timbre when present (installable via
# tools/lab/setup_soundfonts.py). Falls back to alphabetical first when
# absent, so no soundfont is required.
SF2_PREFERRED_DEFAULT: str = "Harpsichord_Zell"
AUDITIONS_DIR: Path = LAB_OUTPUT_DIR / "auditions"

NOTE_COLUMNS: tuple[str, ...] = (
    "offset", "midi", "duration", "track", "bar", "beat", "pitch",
)


# ---------------------------------------------------------------------------
# YAML access by dotted path
# ---------------------------------------------------------------------------


def load_yaml(path: Path) -> object:
    assert path.exists(), f"YAML file not found: {path}"
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def scan_numeric_leaves(doc: object, prefix: str = "") -> list[tuple[str, float]]:
    """All numeric scalar leaves of *doc* as (dotted path, value), in
    document order. Bools are not numbers; strings like "1/8" are not
    leaves."""
    out: list[tuple[str, float]] = []
    if isinstance(doc, dict):
        for key, value in doc.items():
            sub: str = f"{prefix}.{key}" if prefix else str(key)
            out.extend(scan_numeric_leaves(doc=value, prefix=sub))
        return out
    if isinstance(doc, list):
        for i, value in enumerate(doc):
            sub = f"{prefix}.{i}" if prefix else str(i)
            out.extend(scan_numeric_leaves(doc=value, prefix=sub))
        return out
    if _is_number(doc):
        out.append((prefix, doc))
    return out


def get_at(doc: object, dotted: str) -> object:
    node: object = doc
    for seg in dotted.split("."):
        if isinstance(node, list):
            node = node[int(seg)]
            continue
        assert isinstance(node, dict), (
            f"Path {dotted!r}: segment {seg!r} reached non-container {type(node).__name__}"
        )
        assert seg in node, f"Path {dotted!r}: key {seg!r} not found"
        node = node[seg]
    return node


def has_at(doc: object, dotted: str) -> bool:
    """Non-asserting sibling of get_at: True when the dotted path resolves,
    False if any segment is missing or out of range. For optional curated
    knobs whose key is genre-specific by design — e.g. subject_length_bars is
    absent from figuration/variation genres (data/genres/prelude.genre.yaml
    documents this), so the genre widget must simply omit the knob there
    rather than aborting the whole manifest."""
    node: object = doc
    for seg in dotted.split("."):
        if isinstance(node, list):
            if not seg.lstrip("-").isdigit():
                return False
            idx: int = int(seg)
            if not -len(node) <= idx < len(node):
                return False
            node = node[idx]
            continue
        if not isinstance(node, dict) or seg not in node:
            return False
        node = node[seg]
    return True


def set_at(doc: object, dotted: str, value: object) -> None:
    """Set the leaf at *dotted*, preserving the original's int-ness so
    YAML round-trips cleanly (beam_width stays an int)."""
    segs: list[str] = dotted.split(".")
    parent: object = get_at(doc=doc, dotted=".".join(segs[:-1])) if len(segs) > 1 else doc
    leaf: str = segs[-1]
    if isinstance(parent, list):
        original: object = parent[int(leaf)]
        parent[int(leaf)] = _coerce_like(original=original, value=value)
        return
    assert isinstance(parent, dict), (
        f"Path {dotted!r}: parent is {type(parent).__name__}, not a dict"
    )
    assert leaf in parent, f"Path {dotted!r}: key {leaf!r} not found"
    original = parent[leaf]
    parent[leaf] = _coerce_like(original=original, value=value)


def _coerce_like(original: object, value: object) -> object:
    if isinstance(value, list):
        return value
    assert _is_number(value), f"Override value must be numeric or a list, got {value!r}"
    if isinstance(original, int) and not isinstance(original, bool):
        assert float(value) == int(value), (
            f"Integer knob cannot take fractional value {value!r}"
        )
        return int(value)
    return float(value)


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------


def default_range(value: float) -> tuple[float, float, float]:
    """(min, max, step) heuristic for an uncurated numeric knob."""
    if isinstance(value, float) and -1.0 <= value <= 1.0:
        if value < 0:
            return (-1.0, 0.0, 0.05)
        return (0.0, 1.0, 0.05)
    if value < 0:
        return (4.0 * value, 0.0, _step_for(span=abs(4.0 * value)))
    hi: float = max(4.0 * value, 10.0)
    return (0.0, hi, _step_for(span=hi))


def _step_for(span: float) -> float:
    if span <= 20:
        return 0.5
    if span <= 100:
        return 1.0
    return 5.0


def _knob_id(rel_file: str, key: str) -> str:
    return f"{rel_file}::{key}"


def _label_for(group: dict, doc: object, key: str) -> str:
    """Human label for an uncurated knob; transforms.N.weight style paths
    take the sibling name field when the group asks for it."""
    sibling: str | None = group.get("label_from_sibling")
    segs: list[str] = key.split(".")
    if sibling is not None and len(segs) >= 2:
        parent: object = get_at(doc=doc, dotted=".".join(segs[:-1]))
        if isinstance(parent, dict) and sibling in parent:
            return f"{parent[sibling]} {segs[-1]}"
    return key.replace("_", " ").replace(".", " · ")


# ---------------------------------------------------------------------------
# Knob help, derived from MANUAL.md (the single source of truth, #0068)
# ---------------------------------------------------------------------------
#
# MANUAL.md is the musician-facing reference. Each knob's paragraph is
# preceded by one or more invisible anchors carrying its knob id:
#
#     <!-- knob: data/episode/solver_config.yaml::leap_no_recovery -->
#
# Anchors render to nothing so the manual reads cleanly. build_manifest
# sets every emitted knob's `desc` from the paragraph its id anchors to —
# manifest.yaml no longer carries prose. Editing the manual is the only
# edit needed to change a popup.

_ANCHOR_RE: re.Pattern[str] = re.compile(
    r"^<!--\s*knob:\s*(?P<id>\S+?)\s*-->\s*$",
)
# A knob paragraph leads with a bold label block, an optional italic
# qualifier, then an em dash, then the prose: this strips that lead-in so
# the tooltip carries pure prose (the UI re-appends "— {id} · default
# {value}", so repeating the label/default here would be noise). The
# qualifier may itself contain em dashes, hence it is matched explicitly
# before the separating dash.
_LEAD_IN_RE: re.Pattern[str] = re.compile(
    r"^\*\*.+?\*\*"            # **label `(default)`**
    r"(?:\s*\*\(.*?\)\*)?"     # optional  *(qualifier — may hold dashes)*
    r"\s*[—-]\s*",        # the separating em dash (or hyphen)
    re.DOTALL,
)


def _strip_markdown(text: str) -> str:
    """Plain-text the tooltip prose: drop the leading bold-label/default
    block and any italic qualifier, then remove residual emphasis markers
    and code ticks, and collapse whitespace to single spaces."""
    body: str = _LEAD_IN_RE.sub("", text.strip())
    body = body.replace("**", "").replace("`", "")
    # Italic markers: strip lone asterisks used for emphasis (the lead-in
    # already removed any qualifier span).
    body = body.replace("*", "")
    return re.sub(r"\s+", " ", body).strip()


def parse_manual(path: Path = MANUAL_PATH) -> dict[str, str]:
    """Parse MANUAL.md into {knob_id: plain-text paragraph}.

    A run of one or more anchor lines binds every named id to the prose
    block that immediately follows (up to the next blank line, anchor, or
    heading). Templated affect/genre ids keep their `{affect}`/`{genre}`
    form here; resolve_desc normalises a concrete id before lookup. Throws
    on a duplicate id so two paragraphs can never claim the same knob."""
    assert path.exists(), (
        f"MANUAL.md not found at {path}; knob help is derived from it (#0068)"
    )
    lines: list[str] = path.read_text(encoding="utf-8").splitlines()
    out: dict[str, str] = {}
    i: int = 0
    n: int = len(lines)
    while i < n:
        m: re.Match[str] | None = _ANCHOR_RE.match(lines[i].strip())
        if m is None:
            i += 1
            continue
        ids: list[str] = []
        while i < n:
            am: re.Match[str] | None = _ANCHOR_RE.match(lines[i].strip())
            if am is None:
                break
            ids.append(am.group("id"))
            i += 1
        # Skip blank lines between the anchors and their paragraph.
        while i < n and not lines[i].strip():
            i += 1
        body_lines: list[str] = []
        while i < n:
            stripped: str = lines[i].strip()
            if not stripped:
                break
            if _ANCHOR_RE.match(stripped) or stripped.startswith("#"):
                break
            body_lines.append(lines[i])
            i += 1
        paragraph: str = _strip_markdown("\n".join(body_lines))
        assert paragraph, (
            f"MANUAL.md anchor(s) {ids} precede an empty paragraph; "
            f"every knob anchor must back real prose"
        )
        for knob_id in ids:
            assert knob_id not in out, (
                f"MANUAL.md anchors knob id {knob_id!r} more than once; "
                f"each knob must have exactly one paragraph"
            )
            out[knob_id] = paragraph
    return out


def _template_id(knob_id: str) -> str:
    """Normalise a concrete affect/genre knob id back to the templated
    form the manual anchors use, so one paragraph serves every affect and
    genre (e.g. .../freude.yaml::x -> .../{affect}.yaml::x)."""
    out: str = re.sub(
        r"data/rhetoric/affects/[^/]+\.yaml",
        "data/rhetoric/affects/{affect}.yaml",
        knob_id,
    )
    return re.sub(
        r"data/genres/[^/]+\.genre\.yaml",
        "data/genres/{genre}.genre.yaml",
        out,
    )


def resolve_desc(knob_id: str, manual: dict[str, str]) -> str:
    """The tooltip prose for *knob_id*, looked up in the parsed manual via
    its templated form. Throws if the manual documents no such knob — a
    missing paragraph is a defect, not a silent blank (#0068)."""
    tid: str = _template_id(knob_id)
    assert tid in manual, (
        f"No MANUAL.md paragraph for knob {knob_id!r} (template {tid!r}); "
        f"add an anchor `<!-- knob: {tid} -->` before its paragraph"
    )
    return manual[tid]


def build_manifest(affect: str, genre: str) -> dict:
    """The UI manifest: groups of knobs with current defaults read from
    the live data files. Curated knobs first, then (if the group scans)
    every remaining numeric leaf as uncurated 'show all' entries. Every
    knob's `desc` is derived from MANUAL.md (#0068)."""
    manual: dict[str, str] = parse_manual()
    raw: object = load_yaml(path=MANIFEST_PATH)
    assert isinstance(raw, dict) and "groups" in raw, (
        f"{MANIFEST_PATH} must be a dict with a 'groups' list"
    )
    # A curated entry may source its value from a file OTHER than the
    # group's own (entry "file:"), so one widget can gather knobs that
    # physically live in several YAML files — the knob id carries the
    # file, and the override pipeline already splits by file.
    def _entry_file(group: dict, entry: dict) -> str:
        return entry.get("file", group["file"]).format(
            affect=affect.lower(), genre=genre,
        )

    # Curated keys per file across ALL groups, so a scan_rest group does
    # not re-emit knobs a sibling group of the same file curates (this
    # also keeps a knob moved into another widget out of its origin
    # file's "show all"). Knob help no longer lives here — it is derived
    # from MANUAL.md per knob id (#0068).
    curated_by_file: dict[str, set[str]] = {}
    for group in raw["groups"]:
        for entry in group.get("curated", []):
            curated_by_file.setdefault(
                _entry_file(group=group, entry=entry), set(),
            ).add(entry["key"])
    doc_cache: dict[str, object] = {}

    def _doc_for(rel: str) -> object:
        if rel not in doc_cache:
            p: Path = ROOT / rel
            assert p.exists(), f"Manifest curated file not found: {p}"
            doc_cache[rel] = load_yaml(path=p)
        return doc_cache[rel]

    groups_out: list[dict] = []
    for group in raw["groups"]:
        rel_file: str = group["file"].format(affect=affect.lower(), genre=genre)
        path: Path = ROOT / rel_file
        assert path.exists(), f"Manifest group {group['id']!r}: file not found: {path}"
        doc: object = _doc_for(rel_file)
        knobs: list[dict] = []
        seen: set[str] = set(curated_by_file.get(rel_file, set()))
        if group.get("type") == "curves":
            assert isinstance(doc, dict), f"{rel_file} must map curve names to points"
            for name, spec in doc.items():
                cid: str = _knob_id(rel_file=rel_file, key=f"{name}.points")
                knobs.append({
                    "id": cid,
                    "key": f"{name}.points",
                    "label": str(name),
                    "type": "curve",
                    "value": spec["points"],
                    "curated": True,
                    "desc": resolve_desc(knob_id=cid, manual=manual),
                })
            knobs.sort(key=lambda k: k["label"].lower())
            groups_out.append({**_group_head(group=group, affect=affect, genre=genre), "knobs": knobs})
            continue
        for entry in group.get("curated", []):
            key: str = entry["key"]
            erel: str = _entry_file(group=group, entry=entry)
            edoc: object = doc if erel == rel_file else _doc_for(erel)
            # An optional curated knob names a key that only some genres/
            # affects carry. Absent → omit the knob, don't abort the manifest.
            # A required knob with a missing key still throws (typo safety).
            if entry.get("optional", False) and not has_at(doc=edoc, dotted=key):
                continue
            value: object = get_at(doc=edoc, dotted=key)
            assert _is_number(value), (
                f"Curated knob {key!r} in {erel} is not numeric: {value!r}"
            )
            seen.add(key)
            eid: str = _knob_id(rel_file=erel, key=key)
            knobs.append({
                "id": eid,
                "key": key,
                "label": entry.get("label", key.replace("_", " ")),
                "type": "number",
                "value": value,
                "min": entry["min"],
                "max": entry["max"],
                "step": entry["step"],
                "curated": True,
                "desc": resolve_desc(knob_id=eid, manual=manual),
            })
        scan_keys: list[str] | None = group.get("scan_keys")
        if group.get("scan_rest", False) or scan_keys is not None:
            for key, value in scan_numeric_leaves(doc=doc):
                if key in seen:
                    continue
                if scan_keys is not None and key.split(".")[-1] not in scan_keys:
                    continue
                lo, hi, step = default_range(value=value)
                sid: str = _knob_id(rel_file=rel_file, key=key)
                knobs.append({
                    "id": sid,
                    "key": key,
                    "label": _label_for(group=group, doc=doc, key=key),
                    "type": "number",
                    "value": value,
                    "min": lo,
                    "max": hi,
                    "step": step,
                    "curated": False,
                    "desc": resolve_desc(knob_id=sid, manual=manual),
                })
        # Alphabetical within the widget (the UI shows curated and
        # show-all sections separately; each comes out sorted).
        knobs.sort(key=lambda k: k["label"].lower())
        groups_out.append({**_group_head(group=group, affect=affect, genre=genre), "knobs": knobs})
    # The toolbar "Family" (archetype) control steers the SUBJECT, which only
    # the imitative Form model builds; figuration/periodic/variation fix
    # archetype_bias=["scalar"] and ignore the pin (#0101). Surface the
    # applicability so the UI can grey the control where it is genuinely inert,
    # rather than offer a knob that no-ops (L021).
    return {
        "groups": groups_out,
        "archetype_applicable": _archetype_applicable(genre=genre),
        **_genre_ensemble_meta(genre=genre),
    }


def _genre_ensemble_meta(genre: str) -> dict:
    """The genre facts the toolbar's ensemble selector needs (genre-aware, so it
    reloads with the manifest on every genre change).

    ``genre_voice_count`` filters the ensemble list to the consorts that fit
    (an ensemble binds one instrument per voice). ``genre_ensemble`` is the
    genre's OWN default consort (or None = keyboard), shown on the "default"
    entry. ``genre_has_forces`` flags a genre that pins an inline ``forces:``
    list: the resolver forbids naming both forces and an ensemble, so an
    override is impossible there and the control greys out. Defensive: external
    YAML."""
    path: Path = ROOT / "data" / "genres" / f"{genre}.genre.yaml"
    assert path.exists(), f"Genre file not found for manifest: {path}"
    doc: object = load_yaml(path=path)
    assert isinstance(doc, dict), f"Genre file must be a mapping: {path}"
    voice_count: object = doc.get("voice_count")
    assert voice_count in {2, 3}, (
        f"genre {genre!r} voice_count must be 2 or 3, got {voice_count!r}"
    )
    ensemble: object = doc.get("ensemble")
    assert ensemble is None or (isinstance(ensemble, str) and ensemble), (
        f"genre {genre!r} ensemble must be a non-empty string or absent, "
        f"got {ensemble!r}"
    )
    return {
        "genre_voice_count": voice_count,
        "genre_ensemble": ensemble,
        "genre_has_forces": "forces" in doc,
    }


def _archetype_applicable(genre: str) -> bool:
    """True iff the genre's Form model honours the archetype pin (#0101).

    Only the imitative model builds a subject the kopfmotiv archetype steer can
    shape; figuration/periodic/variation fix the subject archetype to scalar and
    consume the pin nowhere. Reads the genre's Form (`form:`, the field renamed
    from `composition_model:` in genre_taxonomy.md Phase 0) from data so a new
    imitative genre is covered automatically. Defensive: external YAML."""
    path: Path = ROOT / "data" / "genres" / f"{genre}.genre.yaml"
    assert path.exists(), f"Genre file not found for manifest: {path}"
    doc: object = load_yaml(path=path)
    assert isinstance(doc, dict), f"Genre file must be a mapping: {path}"
    model: object = doc.get("form", "imitative")
    assert isinstance(model, str), (
        f"form must be a string in {path}, got {model!r}"
    )
    return model == "imitative"


def _group_head(group: dict, affect: str, genre: str) -> dict:
    return {
        "id": group["id"],
        "title": group["title"].format(affect=affect, genre=genre),
        "file": group["file"].format(affect=affect.lower(), genre=genre),
        "note": group.get("note", ""),
    }


# ---------------------------------------------------------------------------
# Shadow build + compose subprocess
# ---------------------------------------------------------------------------


def split_overrides(overrides: dict[str, object]) -> dict[str, dict[str, object]]:
    """Group {knob_id: value} by relative file path."""
    by_file: dict[str, dict[str, object]] = {}
    for knob_id, value in overrides.items():
        assert "::" in knob_id, f"Malformed knob id (need file::path): {knob_id!r}"
        rel_file, key = knob_id.split("::", 1)
        by_file.setdefault(rel_file, {})[key] = value
    return by_file


_shadow_seq: int = 0


def build_shadow(overrides: dict[str, object]) -> Path:
    """Fresh shadow copy of src/tools/data with *overrides* patched into
    the shadow YAML files. The real tree is never written.

    Each build gets a UNIQUE directory (multiple lab server processes
    and the live tree's own activity make a shared one a race); callers
    must drop_shadow() it when the run is done. Leftovers from crashed
    runs are swept opportunistically."""
    global _shadow_seq
    _shadow_seq += 1
    shadow: Path = SHADOW_PARENT / f"s-{os.getpid()}-{_shadow_seq}"
    if SHADOW_PARENT.exists():
        for stale in SHADOW_PARENT.iterdir():
            # Sweep only builds old enough that no live run can still
            # own them (compose timeout bounds a run's lifetime); the
            # best-effort except covers Windows in-use refusals.
            if time.time() - stale.stat().st_mtime < COMPOSE_TIMEOUT_S:
                continue
            try:
                shutil.rmtree(stale)
            except OSError:
                pass
    shadow.mkdir(parents=True)
    for tree in SHADOW_TREES:
        src: Path = ROOT / tree
        assert src.exists(), f"Cannot shadow missing tree: {src}"
        shutil.copytree(src, shadow / tree, ignore=SHADOW_IGNORE)
    for rel_file, patch in split_overrides(overrides=overrides).items():
        target: Path = shadow / rel_file
        assert target.exists(), f"Override targets unknown file: {rel_file}"
        assert ".." not in Path(rel_file).parts, f"Path escape in {rel_file!r}"
        doc: object = load_yaml(path=target)
        for key, value in patch.items():
            set_at(doc=doc, dotted=key, value=value)
        with target.open("w", encoding="utf-8") as fh:
            yaml.safe_dump(doc, fh, sort_keys=False)
    return shadow


def drop_shadow(shadow: Path) -> None:
    """Remove a finished shadow build (best effort — see build_shadow)."""
    assert shadow.parent == SHADOW_PARENT, f"Not a shadow dir: {shadow}"
    try:
        shutil.rmtree(shadow)
    except OSError:
        pass


def apply_yaml_file_to_shadow(shadow: Path, rel: str, text: str) -> None:
    """Overwrite one YAML file inside a shadow build with *text*.

    The leaf-override pipeline (split_overrides/set_at) can express a value
    change but not a STRUCTURAL edit (a list add/remove/reorder, a new key);
    the yaml-editor preview hands the whole reconciled file here instead. The
    write is scoped strictly under SHADOW_PARENT — the real tree is never
    touched — and the patched file is parsed before the compose reads it, so a
    malformed patch fails loudly here rather than deep in the pipeline."""
    assert shadow.parent == SHADOW_PARENT, f"Not a shadow dir: {shadow}"
    norm: str = rel.replace("\\", "/")
    assert ".." not in Path(norm).parts, f"Path escape in shadow patch: {rel!r}"
    target: Path = shadow / norm
    assert target.exists(), f"Shadow patch targets unknown file: {rel}"
    with target.open("w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    parsed: object = load_yaml(path=target)
    assert isinstance(parsed, (dict, list)), (
        f"Shadow patch for {rel} did not parse to a mapping or list"
    )


def next_run_id() -> int:
    LAB_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    taken: list[int] = [
        int(p.name.split("-")[1])
        for p in LAB_OUTPUT_DIR.glob("run-*")
        if p.is_dir() and p.name.split("-")[1].isdigit()
    ]
    return max(taken, default=0) + 1


def compose_args(
    brief: dict,
    tempo_bpm: int,
    total_bars: int | None,
    overrides: dict[str, object],
    run_dir: Path,
    result_path: Path,
) -> dict:
    """The complete, reproducible record of one compose's inputs.

    Written to args.json BEFORE the subprocess runs, so a run that FAILS
    (and therefore writes no run.json) is still fully reproducible from
    disk. Every setting that shapes the piece must be here: the brief
    (genre/affect/seed/tension_curve/...), the tempo and bar count, AND
    the knob overrides patched into the shadow data -- the last were the
    one missing piece, which made failed runs un-reproducible.
    """
    return {
        "brief": brief,
        "tempo_bpm": tempo_bpm,
        "total_bars": total_bars,
        "overrides": overrides,
        "out_dir": str(run_dir),
        "result_path": str(result_path),
    }


def run_compose(
    brief: dict,
    tempo_bpm: int,
    total_bars: int | None,
    overrides: dict[str, object],
    run_id: int,
    shadow: Path,
) -> dict:
    """One compose in the prepared *shadow*; returns the run record
    (also persisted as run.json in the run directory)."""
    run_dir: Path = LAB_OUTPUT_DIR / f"run-{run_id:04d}"
    run_dir.mkdir(parents=True, exist_ok=False)
    args_path: Path = run_dir / "args.json"
    result_path: Path = run_dir / "result.json"
    args_path.write_text(json.dumps(compose_args(
        brief=brief,
        tempo_bpm=tempo_bpm,
        total_bars=total_bars,
        overrides=overrides,
        run_dir=run_dir,
        result_path=result_path,
    )), encoding="utf-8")
    runner: Path = shadow / "tools" / "lab" / "shadow_runner.py"
    assert runner.exists(), f"shadow_runner missing from shadow copy: {runner}"
    env: dict[str, str] = dict(os.environ)
    env["PYTHON_COLORS"] = "0"  # no ANSI codes in captured tracebacks
    env["NO_COLOR"] = "1"
    t0: float = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, str(runner), str(args_path)],
        cwd=str(shadow),
        capture_output=True,
        text=True,
        timeout=COMPOSE_TIMEOUT_S,
        env=env,
    )
    (run_dir / "compose.log").write_text(
        proc.stdout + "\n--- stderr ---\n" + proc.stderr, encoding="utf-8",
    )
    stderr_tail: str = next(
        (l for l in reversed(proc.stderr.splitlines()) if l.strip()), "",
    )
    assert proc.returncode == 0, (
        f"compose failed: {stderr_tail}  "
        f"(full log: {run_dir / 'compose.log'})"
    )
    result: dict = json.loads(result_path.read_text(encoding="utf-8"))
    record: dict = {
        "id": run_id,
        "name": Path(result["note_path"]).stem,
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "wall_s": round(time.perf_counter() - t0, 2),
        "brief": brief,
        "tempo_bpm": tempo_bpm,
        "total_bars_requested": total_bars,
        "overrides": overrides,
        **result,
    }
    (run_dir / "run.json").write_text(
        json.dumps(record, indent=1), encoding="utf-8",
    )
    return record


def compose_batch(
    brief: dict,
    tempo_bpm: int,
    total_bars: int | None,
    overrides: dict[str, object],
    seeds: list[int],
    file_patch: tuple[str, str] | None = None,
) -> list[dict]:
    """Build one shadow, run one compose per seed.

    *file_patch* (rel, text), when given, overwrites one whole YAML file in
    the shadow AFTER the leaf overrides are patched — the yaml-editor's path
    for a structural edit the leaf-override keys cannot express. Default None
    leaves every existing caller byte-unaffected."""
    assert seeds, "compose_batch needs at least one seed"
    shadow: Path = build_shadow(overrides=overrides)
    if file_patch is not None:
        apply_yaml_file_to_shadow(
            shadow=shadow, rel=file_patch[0], text=file_patch[1],
        )
    try:
        records: list[dict] = []
        run_id: int = next_run_id()
        for seed in seeds:
            seed_brief: dict = dict(brief)
            seed_brief["seed"] = int(seed)
            records.append(run_compose(
                brief=seed_brief,
                tempo_bpm=tempo_bpm,
                total_bars=total_bars,
                overrides=overrides,
                run_id=run_id,
                shadow=shadow,
            ))
            run_id += 1
        return records
    finally:
        drop_shadow(shadow=shadow)


# ---------------------------------------------------------------------------
# HQ rendering (FluidSynth -> WAV)
# ---------------------------------------------------------------------------


def list_soundfonts() -> list[str]:
    """Stems of every *.sf2 in the FluidSynth folder, preferred default
    first, then alphabetical."""
    if not FLUIDSYNTH_DIR.exists():
        return []
    stems: list[str] = sorted(
        p.stem for p in FLUIDSYNTH_DIR.glob("*.sf2")
    )
    if SF2_PREFERRED_DEFAULT in stems:
        stems.remove(SF2_PREFERRED_DEFAULT)
        stems.insert(0, SF2_PREFERRED_DEFAULT)
    return stems


def fluidsynth_available() -> bool:
    return FLUIDSYNTH_EXE.exists() and bool(list_soundfonts())


def render_wav(mid_path: Path, sf2_name: str = "") -> Path:
    """Render a .mid through FluidSynth with the named soundfont;
    cached per (mid, soundfont) next to the source file."""
    assert mid_path.exists(), f"No such midi file: {mid_path}"
    fonts: list[str] = list_soundfonts()
    assert FLUIDSYNTH_EXE.exists() and fonts, (
        f"FluidSynth not available (exe: {FLUIDSYNTH_EXE}, fonts: {fonts}); "
        f"set SERENDA_FLUIDSYNTH_DIR or restore the fluidsynth/ folder"
    )
    name: str = sf2_name if sf2_name in fonts else fonts[0]
    sf2: Path = FLUIDSYNTH_DIR / f"{name}.sf2"
    wav: Path = mid_path.with_suffix(f".{name}.wav")
    if wav.exists() and wav.stat().st_mtime >= mid_path.stat().st_mtime:
        return wav
    _fluidsynth(sf2=sf2, mid=mid_path, wav=wav)
    if _wav_is_silent(path=wav):
        # Single-instrument fonts (e.g. a sampled harpsichord) keep
        # their preset at program 0; sérenda .mids select program 6.
        # A silent render means the program landed on no preset —
        # remap every program_change to 0 and render again.
        import mido
        remapped: Path = mid_path.with_suffix(".p0.mid")
        mid = mido.MidiFile(str(mid_path))
        for track in mid.tracks:
            for msg in track:
                if msg.type == "program_change":
                    msg.program = 0
        mid.save(str(remapped))
        _fluidsynth(sf2=sf2, mid=remapped, wav=wav)
        remapped.unlink()
    return wav


def rehumanise_wav(run_id: int, intensity: float, sf2_name: str = "") -> Path:
    """Re-render a run's MIDI at a new humanisation intensity WITHOUT
    recomposing: replay the persisted humanise sidecar through the
    humanisation pass, write a per-intensity .mid, and render it. This is
    the listen-loop behind the lab's intensity slider — the expensive
    compose ran once; only the deterministic performance pass and the
    FluidSynth render repeat (both cached per (mid, soundfont))."""
    assert 0.0 <= intensity <= 1.0, (
        f"intensity must lie in [0, 1], got {intensity}"
    )
    run_dir: Path = run_dir_for(run_id=run_id)
    sidecars: list[Path] = sorted(run_dir.glob("*.humanise.json"))
    assert sidecars, (
        f"run {run_id} has no humanise sidecar; recompose to enable the "
        f"intensity slider (the run predates this feature, or was rendered "
        f"mechanically)"
    )
    sidecar: dict = json.loads(sidecars[0].read_text(encoding="utf-8"))

    src_dir: str = str(ROOT / "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    from driver import humanise_events_from_sidecar, programs_from_sidecar
    from exordium.exordium_writer import _write_mid

    events = humanise_events_from_sidecar(sidecar, float(intensity))
    stem: str = sidecars[0].name[: -len(".humanise.json")]
    mid: Path = run_dir / f"{stem}.i{intensity:.2f}.mid"
    # Carry the scored per-voice timbre into the re-render (#0104): without it
    # a consort played back as a harpsichord (program 6). A sidecar predating
    # the field yields None -> the harpsichord default, unchanged for old runs.
    _write_mid(
        events=events,
        metre=tuple(sidecar["metre"]),
        home_key=sidecar["home_key"],
        path=mid,
        tempo_bpm=int(sidecar["tempo_bpm"]),
        programs=programs_from_sidecar(sidecar),
    )
    return render_wav(mid_path=mid, sf2_name=sf2_name)


def _fluidsynth(sf2: Path, mid: Path, wav: Path) -> None:
    proc = subprocess.run(
        [str(FLUIDSYNTH_EXE), "-ni", "-g", "0.7", "-r", "44100",
         "-F", str(wav), str(sf2), str(mid)],
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert proc.returncode == 0 and wav.exists(), (
        f"fluidsynth render failed (exit {proc.returncode}): "
        f"{proc.stderr[-500:]}"
    )


def _wav_is_silent(path: Path) -> bool:
    """Peak-amplitude check on a 16-bit PCM wav (no audioop in 3.13)."""
    import struct
    import wave

    with wave.open(str(path), "rb") as wf:
        assert wf.getsampwidth() == 2, "expected 16-bit PCM from fluidsynth"
        peak: int = 0
        remaining: int = wf.getnframes()
        while remaining > 0:
            chunk: bytes = wf.readframes(min(remaining, 65536))
            remaining -= 65536
            if not chunk:
                break
            samples = struct.unpack(f"<{len(chunk) // 2}h", chunk)
            peak = max(peak, max(abs(s) for s in samples))
            if peak > 100:
                return False
    return peak <= 100


# ---------------------------------------------------------------------------
# Subject audition + library
# ---------------------------------------------------------------------------


def pair_hash(pair: dict) -> str:
    """Content hash of a pair payload — drift detector for replays."""
    canon: str = json.dumps(pair, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


AUDITION_TIMEOUT_S: int = 180


def audition_batch(
    brief: dict,
    overrides: dict[str, object],
    seeds: list[int],
    tempo_bpm: int = 96,
) -> list[dict]:
    """Generate subject-pair candidates for *seeds* in one shadow.

    Returns one record per seed (ok or error); ok records carry the
    pair payload, its hash, scorer breakdown, gate verdict, and
    statement-alignment audition notes. A batch exceeding
    AUDITION_TIMEOUT_S returns timeout records instead of hanging —
    twiddled generator knobs can legitimately make seeds explode."""
    assert seeds, "audition_batch needs at least one seed"
    shadow: Path = build_shadow(overrides=overrides)
    try:
        args_path: Path = shadow / "_audition_args.json"
        result_path: Path = shadow / "_audition_result.json"
        AUDITIONS_DIR.mkdir(parents=True, exist_ok=True)
        args_path.write_text(json.dumps({
            "brief": brief,
            "seeds": [int(s) for s in seeds],
            "result_path": str(result_path),
            "mid_dir": str(AUDITIONS_DIR),
            "tempo_bpm": int(tempo_bpm),
        }), encoding="utf-8")
        runner: Path = shadow / "tools" / "lab" / "subject_runner.py"
        assert runner.exists(), f"subject_runner missing from shadow copy: {runner}"
        env: dict[str, str] = dict(os.environ)
        env["PYTHON_COLORS"] = "0"
        env["NO_COLOR"] = "1"
        # Timeout is an expected outcome here (knob-exploded search
        # space), so it must become a per-seed record, not a 500.
        try:
            proc = subprocess.run(
                [sys.executable, str(runner), str(args_path)],
                cwd=str(shadow),
                capture_output=True,
                text=True,
                timeout=AUDITION_TIMEOUT_S,
                env=env,
            )
        except subprocess.TimeoutExpired:
            return [
                {"seed": int(s), "ok": False,
                 "error": f"generation exceeded {AUDITION_TIMEOUT_S}s "
                          f"(knobs may make the search space explode)"}
                for s in seeds
            ]
        stderr_tail: str = next(
            (l for l in reversed(proc.stderr.splitlines()) if l.strip()), "",
        )
        assert proc.returncode == 0, f"subject_runner failed: {stderr_tail}"
        candidates: list[dict] = json.loads(
            result_path.read_text(encoding="utf-8"),
        )["candidates"]
        for c in candidates:
            if c["ok"]:
                c["pair_hash"] = pair_hash(pair=c["pair"])
                # Stable, content-addressed audition .mids (HQ render input).
                tmp_name: str = c.pop("mid_tmp", "")
                if tmp_name:
                    final: Path = AUDITIONS_DIR / f"{c['pair_hash'][:16]}.mid"
                    (AUDITIONS_DIR / tmp_name).replace(final)
                    c["mid_name"] = final.stem
                subj_name: str = c.pop("mid_tmp_subject", "")
                if subj_name:
                    finals: Path = AUDITIONS_DIR / f"{c['pair_hash'][:16]}s.mid"
                    (AUDITIONS_DIR / subj_name).replace(finals)
                    c["mid_name_subject"] = finals.stem
        return candidates
    finally:
        drop_shadow(shadow=shadow)


def _subject_path(name: str) -> Path:
    safe: str = "".join(c for c in name if c.isalnum() or c in "-_ ").strip()
    assert safe, f"Subject name unusable after sanitising: {name!r}"
    return SUBJECTS_DIR / f"{safe}.subject.yaml"


def save_subject(name: str, payload: dict) -> Path:
    """Persist a gate-audited candidate with full provenance."""
    for key in ("brief", "overrides", "seed", "pair", "pair_hash", "scores",
                "gate", "audition_notes"):
        assert key in payload, f"save_subject payload missing {key!r}"
    assert payload["pair_hash"] == pair_hash(pair=payload["pair"]), (
        "save_subject: pair_hash does not match pair payload"
    )
    SUBJECTS_DIR.mkdir(parents=True, exist_ok=True)
    path: Path = _subject_path(name=name)
    record: dict = {
        "name": path.stem.removesuffix(".subject"),
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        **payload,
    }
    with path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(record, fh, sort_keys=False)
    return path


def list_subjects() -> list[dict]:
    if not SUBJECTS_DIR.exists():
        return []
    out: list[dict] = []
    for p in sorted(SUBJECTS_DIR.glob("*.subject.yaml")):
        doc: object = load_yaml(path=p)
        assert isinstance(doc, dict), f"Malformed subject file: {p}"
        out.append(doc)
    return out


def delete_subject(name: str) -> None:
    path: Path = _subject_path(name=name)
    assert path.exists(), f"No such subject: {name}"
    path.unlink()


def verify_subject(name: str) -> dict:
    """Replay the stored generation inputs and hash-compare the pair.

    A mismatch means generator code or upstream data changed since the
    subject was saved — compose-from would use a DIFFERENT subject."""
    path: Path = _subject_path(name=name)
    assert path.exists(), f"No such subject: {name}"
    stored: dict = load_yaml(path=path)
    candidates: list[dict] = audition_batch(
        brief=stored["brief"],
        overrides=stored.get("overrides", {}),
        seeds=[int(stored["seed"])],
    )
    current: dict = candidates[0]
    if not current["ok"]:
        return {"match": False, "error": current["error"]}
    return {
        "match": current["pair_hash"] == stored["pair_hash"],
        "stored_hash": stored["pair_hash"],
        "current_hash": current["pair_hash"],
        "gate": current["gate"],
    }


# ---------------------------------------------------------------------------
# Run records + .note parsing
# ---------------------------------------------------------------------------


def list_runs() -> list[dict]:
    """All persisted run records, newest first."""
    if not LAB_OUTPUT_DIR.exists():
        return []
    records: list[dict] = []
    for run_json in sorted(LAB_OUTPUT_DIR.glob("run-*/run.json")):
        records.append(json.loads(run_json.read_text(encoding="utf-8")))
    records.sort(key=lambda r: r["id"], reverse=True)
    return records


def run_dir_for(run_id: int) -> Path:
    run_dir: Path = LAB_OUTPUT_DIR / f"run-{run_id:04d}"
    assert run_dir.exists(), f"No such run: {run_id}"
    return run_dir


def parse_note_file(path: Path) -> list[dict]:
    """Parse a .note CSV (offset,midi,duration,track,bar,beat,pitch)
    into JSON-ready dicts. Offsets/durations are in whole-note units."""
    lines: list[str] = path.read_text(encoding="ascii").splitlines()
    assert lines and lines[0] == ",".join(NOTE_COLUMNS), (
        f"Unexpected .note header in {path}: {lines[0] if lines else '(empty)'!r}"
    )
    notes: list[dict] = []
    for line in lines[1:]:
        if not line.strip():
            continue
        parts: list[str] = line.split(",")
        assert len(parts) == len(NOTE_COLUMNS), f"Bad .note row: {line!r}"
        notes.append({
            "offset": float(parts[0]),
            "midi": int(parts[1]),
            "duration": float(parts[2]),
            "track": int(parts[3]),
            "bar": int(parts[4]),
            "beat": float(parts[5]),
            "pitch": parts[6],
        })
    return notes


# ---------------------------------------------------------------------------
# Briefs + presets
# ---------------------------------------------------------------------------


def meta() -> dict:
    """Choices for the UI toolbar, scanned live from data/."""
    genres: list[str] = sorted(
        p.name.removesuffix(".genre.yaml")
        for p in (ROOT / "data" / "genres").glob("*.genre.yaml")
    )
    affects: dict[str, dict] = {}
    for p in sorted((ROOT / "data" / "rhetoric" / "affects").glob("*.yaml")):
        doc: object = load_yaml(path=p)
        assert isinstance(doc, dict) and "name" in doc, f"Malformed affect file: {p}"
        affects[doc["name"]] = {
            "keys": [str(k) for k in doc.get("key_set", [])],
            "default_tension_curve": doc.get("default_tension_curve", ""),
        }
    # The ensemble (consort) registry: each data/ensembles/<name>.yaml bound to
    # its voice count (the length of its `voices` list). The toolbar offers an
    # ensemble only for a genre whose voice_count matches, because an ensemble
    # binds exactly one instrument per voice (src/mix/ensemble.py load_ensemble).
    ensembles: dict[str, int] = {}
    ens_dir: Path = ROOT / "data" / "ensembles"
    if ens_dir.exists():
        for p in sorted(ens_dir.glob("*.yaml")):
            doc = load_yaml(path=p)
            voices: object = doc.get("voices") if isinstance(doc, dict) else None
            assert isinstance(voices, list) and voices, (
                f"Malformed ensemble file (need a non-empty 'voices' list): {p}"
            )
            ensembles[p.stem] = len(voices)
    curves_doc: object = load_yaml(
        path=ROOT / "data" / "rhetoric" / "tension_curves.yaml",
    )
    assert isinstance(curves_doc, dict), "tension_curves.yaml must be a mapping"
    return {
        "genres": genres,
        "affects": affects,
        "curves": sorted(curves_doc.keys()),
        "archetypes": ["scalar", "triadic", "chromatic", "compound", "sequence"],
        "ensembles": ensembles,
        "default_tempo_bpm": 96,
    }


def save_preset(name: str, payload: dict) -> Path:
    safe: str = "".join(c for c in name if c.isalnum() or c in "-_ ").strip()
    assert safe, f"Preset name unusable after sanitising: {name!r}"
    PRESETS_DIR.mkdir(parents=True, exist_ok=True)
    path: Path = PRESETS_DIR / f"{safe}.yaml"
    with path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(payload, fh, sort_keys=False)
    return path


def list_presets() -> dict[str, dict]:
    if not PRESETS_DIR.exists():
        return {}
    out: dict[str, dict] = {}
    for p in sorted(PRESETS_DIR.glob("*.yaml")):
        doc: object = load_yaml(path=p)
        assert isinstance(doc, dict), f"Malformed preset: {p}"
        out[p.stem] = doc
    return out
