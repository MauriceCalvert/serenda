"""Build the brief dict from CLI args, and refuse the combinations that cannot mean anything.

The third `compose.py` sibling split off under M008, after `compose_run.py` (#0140) and
`compose_render_args.py` (#0168). `compose.py` stays the thin facade -- argument DECLARATION
plus `main` -- and this module owns the other half of the CLI's job: turning the parsed
namespace into the brief mapping the resolver consumes, and rejecting bad input at the entry
point with a message that names the fix.

Why the entry-point guards live here rather than in the resolver: each one closes a gap where
the resolver's own failure is unhelpful or absent. `_assert_home_key` exists because the
resolver silently tolerates a bad root; `_assert_affect` because its failure is a bare
`FileNotFoundError(<path>)`, which says a file is missing but not which names exist; and
`_assert_no_inline_only_flags` because there was no failure at all -- the flag was dropped in
silence. All three are the same principle: an input that looks accepted and does nothing is
worse than a refusal.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from common.constants import KEY_PC  # the accepted key roots
from driver_scoring import AFFECTS_DIR

# Flags that MODIFY an inline brief. They are meaningless beside a brief FILE -- the YAML is
# the complete statement of the piece -- and until 2026-08-16 they were dropped in SILENCE,
# which is the failure mode this project keeps rediscovering: an input that looks accepted and
# does nothing (the inert `idiom:` axis is the same disease one layer up). Operator ruling:
# refuse the combination.
#
# `genre`/`occasion` are deliberately ABSENT: they SELECT inline mode, and the source assert in
# `brief_dict_from_args` already refuses them beside a file, so listing them here would be a
# second guard on a case construction prevents (D010).
# `seed`/`tempo`/`bars`/`humanise`/`out` are absent for the opposite reason -- they are RUN
# parameters injected per seed by `compose_run`, never brief fields, and are legal with either
# brief source. A guard that reached them would break the ordinary brief-file-plus-seed-sweep.
# (argparse attribute, flag, the brief key that states it in a YAML file).
INLINE_ONLY_FLAGS: tuple[tuple[str, str, str], ...] = (
    ("variant", "--variant", "variant"), ("form", "--form", "form"), ("idiom", "--idiom", "idiom"),
    ("home_key", "--home-key", "home_key"), ("affect", "--affect", "affect"),
    ("realizer", "--realizer", "realizer"), ("borrow_mine", "--borrow-mine", "borrow_mine"),
    ("subject", "--subject", "subject_stem"), ("subject_library", "--subject-library", "subject_library"),
    ("intricacy", "--intricacy", "intricacy"), ("title", "--title", "title"),
    ("consort", "--consort", "consort"), ("consort_layout", "--consort-layout", "consort_layout"),
    ("voices", "--voices", "voice_count"),
)


def parse_metre(text: str) -> tuple[int, int]:
    numerator, separator, denominator = text.partition("/")
    if not separator or not numerator.isascii() or not denominator.isascii() or not (
        numerator.isdecimal() and denominator.isdecimal()
    ):
        raise argparse.ArgumentTypeError("expected a time signature N/D, for example 3/4")
    metre = (int(numerator), int(denominator))
    if min(metre) < 1:
        raise argparse.ArgumentTypeError("time signature values must be positive")
    return metre


def _assert_home_key(key: str) -> None:
    """Reject a malformed --home-key at the entry point, with a message that
    names the rule. The resolver silently tolerates a bad root, so catch it here:
    MAJOR is the bare note (C, Eb, F#), MINOR appends 'm' (Am, Ebm, F#m); 'auto'
    lets the seed draw one. Sharps and flats both resolve (KEY_PC carries both);
    only a non-note root (H, Xb, a bare 'm') is refused."""
    if key == "auto":
        return
    root: str = key[:-1] if (key.endswith("m") and len(key) > 1) else key
    assert root in KEY_PC, (
        f"--home-key {key!r} is not a key. MAJOR = the bare note (C, Eb, F#); "
        f"MINOR = append 'm' (Am, Ebm, F#m). Valid roots: "
        f"{', '.join(sorted(KEY_PC))}"
    )


def _assert_affect(affect: str) -> None:
    """Reject an unknown --affect at the entry point, naming the affects that exist.

    The resolver's own failure is a bare `FileNotFoundError(<path>)`
    (`brief_resolver_affect.load_affect_data`), which tells the operator a file is missing but
    not which names are available -- the same gap `_assert_home_key` exists to close, so
    the guard sits in the same place for the same reason. Matching is case-insensitive
    because the loader lowercases the name to find the file."""
    available: list[str] = sorted(p.stem for p in AFFECTS_DIR.glob("*.yaml"))
    assert affect.lower() in available, (
        f"--affect {affect!r} is not an affect. Available: "
        f"{', '.join(available)} (case-insensitive; the affect files live in "
        f"{AFFECTS_DIR})"
    )


def _assert_no_inline_only_flags(args: argparse.Namespace, brief_path: Path) -> None:
    """Refuse brief-shaping flags passed alongside a brief FILE, naming every offender.

    Reports ALL of them at once rather than the first: an operator who passed three gets one
    correction, not three runs."""
    supplied: list[str] = [
        flag for attr, flag, _key in INLINE_ONLY_FLAGS if getattr(args, attr, None) is not None
    ]
    assert not supplied, (
        f"{', '.join(supplied)} cannot be combined with the brief file {brief_path}: the "
        f"YAML is the complete statement of the piece, so these flags would be ignored. "
        f"Either set the corresponding key(s) in {brief_path.name} "
        f"({', '.join(key for _attr, flag, key in INLINE_ONLY_FLAGS if flag in supplied)}), "
        f"or drop the file and compose inline with --genre/--occasion."
    )


def brief_dict_from_args(args: argparse.Namespace) -> dict:
    """The brief to compose: EITHER a YAML file (positional ``brief``) OR an
    inline vector triple built from flags (``--genre`` and/or
    ``--occasion``/``--form``/``--idiom``) -- exactly one source. Both, or
    neither, is ambiguous and fails loud; a YAML that is not a mapping (a list, a
    scalar) is rejected before it reaches the resolver (external data is faulty
    until proven otherwise). Seed is not set here -- the per-seed loop injects
    it, so it stays the single owner of the seed.

    `--genre` is a preset (a named occasion/form/idiom point, genre_taxonomy.md
    S4); the explicit `--occasion/--form/--idiom` flags override the preset's
    triple (last writer wins). An omitted `--form` is inferred from the occasion's
    default and an omitted `--idiom` is seed-drawn, both in the vector resolver."""
    from_file: bool = args.brief is not None
    from_flags: bool = (
        args.genre is not None
        or getattr(args, "occasion", None) is not None
    )
    assert from_file != from_flags, (
        "provide EITHER a brief YAML path OR inline vectors (--genre and/or "
        "--occasion/--form/--idiom, with optional --home-key / --affect / --seed / "
        "--total-bars), not both and not neither"
    )
    if from_file:
        _assert_no_inline_only_flags(args, args.brief)
        assert args.brief.exists(), f"Brief not found: {args.brief}"
        with args.brief.open(encoding="utf-8") as fh:
            loaded: object = yaml.safe_load(fh)
        assert isinstance(loaded, dict), (
            f"brief {args.brief} must be a YAML mapping (genre: ...), "
            f"got {type(loaded).__name__}"
        )
        ornament = getattr(args, "ornament", None)
        return loaded if ornament is None else {**loaded, "ornamentation": ornament}
    brief: dict = {}
    for field in ("genre", "occasion", "form", "idiom", "variant"):
        value: object = getattr(args, field, None)
        if value is not None:
            brief[field] = value
    if args.home_key is not None:
        _assert_home_key(args.home_key)
        brief["home_key"] = args.home_key
    if getattr(args, "affect", None) is not None:
        # The rhetorical character, overriding the genre's `default_affect`. A per-RUN
        # choice, not a genre property: `prelude_fortspinnung` existed only because it
        # paired the prelude with Stolz, and a genre file per (genre x affect) pairing is
        # the roster growth M010 ruled against. `resolve` already reads this key
        # (`brief.get("affect", merged["default_affect"])`), so nothing downstream changes.
        _assert_affect(args.affect)
        brief["affect"] = args.affect
    if getattr(args, "borrow_mine", None):
        # A DECLARED loan of another slice's mined figures (#0292). CLI-only, never a genre
        # property: the flag names the LENDER, so the operator states whose numbers rather
        # than merely permitting the default.
        brief["borrow_mine"] = args.borrow_mine
    # Simple per-RUN pass-throughs (None = inherit the genre/default): the body-engine
    # knob (--realizer, legacy|vm, D016), a pinned committed DCP subject stem (--subject, one
    # exact row instead of the seed draw), the intricacy rung the subject draw filters to
    # (--intricacy, one of INTRICACY_LEVELS), the engraved --title, and the --consort
    # binding (who plays what; the retired `instrumentation:` key's successor, so it feeds the
    # scoring/compass and changes the engraved piece). Each overrides its genre-YAML counterpart, and each is in
    # INLINE_ONLY_FLAGS: a brief file returns above, so beside one it would do nothing.
    for arg_name, brief_key in (
        ("realizer", "realizer"), ("subject", "subject_stem"),
        ("subject_library", "subject_library"), ("intricacy", "intricacy"),
        ("title", "title"), ("consort", "consort"), ("consort_layout", "consort_layout"), ("voices", "voice_count"), ("ornament", "ornamentation"),
    ):
        value = getattr(args, arg_name, None)
        if value is not None:
            brief[brief_key] = value
    return brief
