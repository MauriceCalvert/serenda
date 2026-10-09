"""The genre's `texture:` key (prelude_voices.md S4.3, S10 S1.0 C4; brief_resolver_texture).

A spun-path Form (`CompositionModel.requires_texture`) composes only with a texture preset, and every
other Form takes none. Every genre here is chosen BY ITS FORM from `data/genres/*.yaml` (the shelved
presets skipped), never named (M010), and every preset by what its own YAML states (voice count,
contract), never by a name literal.

Pinned: the live roster resolves (a non-empty texture agreeing with the brief on voice count and
contract on a spun-path Form, '' elsewhere) and the Forms that require a texture are exactly the two
spun-path Forms. REJECTS (E007), each a modified genre copy resolved from `tmp_path` and matched on its
message: a spun-path genre with no texture; one naming the OTHER contract's preset; a texture on a Form
that takes none; a texture that is a path (`../x`, `a/b`, `a\\b`, `.`, `..`); a preset for another voice
count; a preset naming the other Form's device table; a preset listing measured clock rows (S1.0 C21).
ROUND TRIP (#0506): a resolved brief's `.brief` mapping re-resolves to the same texture, its
recorded fields agreeing.

DATA (prelude_voices.md S10 S1.1a): every spun-path genre declares `register_slice:`. There is one spun
path -- the walk voice seated off the register plan's lanes, the staff homes off its frame -- and the
slice is what draws that frame; the seat, the peer and the engraver refuse a texture genre without it at
compose. The data check catches it at the genre file: a spun-path genre copy with the key removed is named.
"""
from __future__ import annotations

import re
import shutil
from collections.abc import Mapping
from pathlib import Path

import pytest
import yaml

from mix.consort import load_consort_binding

import planner.texture_preset_load as texture_preset_load
from brief.brief_dump import brief_mapping
from brief.brief_recorded import assert_recorded_agree
from brief.brief_resolver import resolve
from common.constants_taxonomy import SHELVED_PRESETS
from common.constants_texture import DEVICE_TABLE_REFERENCES
from common.domain import ResolvedBrief
from common.domain_texture_preset import TexturePreset
from composition_model import MODELS
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.prelude_arch import PreludeArchModel
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from planner.texture_preset_load import load_texture_preset

_SEED: int = 1000
# The path-shaped values `brief_slice.slice_name` must refuse (CLAUDE.md, Coding: `/` and `\` and
# `.`/`..` explicitly, never `os.sep` alone).
_PATH_VALUES: tuple[str, ...] = ("../x", "a/b", "a\\b", ".", "..")


def _genre_file(stem: str) -> dict:
    data: object = yaml.safe_load((GENRES_DIR / f"{stem}.yaml").read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{stem}.yaml is not a YAML mapping"
    return data


def _spun_forms() -> frozenset[str]:
    """The Forms that compose only with a texture preset, read off the registry."""
    return frozenset(name for name, model in MODELS.items() if model.requires_texture)


def _live_genres() -> list[str]:
    """Every genre file the roster offers today, compound stems included, shelved presets skipped."""
    return sorted(p.stem for p in GENRES_DIR.glob("*.yaml") if p.stem not in SHELVED_PRESETS)


def _genres_on(*, spun: bool) -> list[str]:
    """The live genres on a spun-path Form (`spun`) or on any other Form; refuses an empty sweep."""
    genres: list[str] = [
        stem for stem in _live_genres() if (str(_genre_file(stem).get("form")) in _spun_forms()) == spun]
    assert genres, f"no live genre is {'on' if spun else 'off'} a spun-path Form -- the sweep tests nothing"
    return genres


def _shipped_presets() -> list[TexturePreset]:
    """Every shipped texture preset, loaded (so its voice count and contract are what its YAML states)."""
    stems: list[str] = sorted(p.stem for p in texture_preset_load._TEXTURES_DIR.glob("*.yaml"))
    assert stems, f"no texture preset under {texture_preset_load._TEXTURES_DIR}"
    return [load_texture_preset(name=stem) for stem in stems]


def _resolve(*, genres_dir: Path, brief: dict) -> ResolvedBrief:
    return resolve(genres_dir=genres_dir, affects_dir=AFFECTS_DIR, brief=brief)


def _shipped(stem: str) -> ResolvedBrief:
    return _resolve(genres_dir=GENRES_DIR, brief={"genre": stem, "seed": _SEED})


def _genre_copy(*, genres_dir: Path, stem: str, drop: tuple[str, ...] = (), **changes: object) -> str:
    """The shipped genre `stem` written into `genres_dir` with `drop` removed and `changes` set; the
    copy is read back so a YAML re-typing of a changed value cannot pass for the fixture."""
    data: dict = _genre_file(stem)
    for key in drop:
        assert key in data, f"{stem}.yaml has no `{key}` to remove -- the fixture proves nothing"
        del data[key]
    # A key the genre writes PER FORMATION (KB3.4: the prelude's texture) takes the fixture's plain value at every
    # formation row, so the copy keeps the genre's shape and the refusal under test is the value's.
    applied: dict = {k: ({f: v for f in data[k]} if isinstance(data.get(k), dict) and not isinstance(v, dict) else v)
                     for k, v in changes.items()}
    data.update(applied)
    genres_dir.mkdir(parents=True, exist_ok=True)
    path: Path = genres_dir / f"{stem}.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    written: dict = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert all(written[k] == v for k, v in applied.items()) and not set(drop) & set(written), (
        f"the copy of {stem}.yaml did not keep the fixture's edit: {written}")
    return stem


def _a_non_spun_genre(*, voice_count: int) -> str:
    """The first live genre off every spun-path Form at `voice_count`, and without a `canon:` block
    (that block reads its presets beside the genres dir, which a tmp copy does not carry)."""
    genres: list[str] = [
        stem for stem in _genres_on(spun=False)
        if _genre_file(stem).get("voice_count") == voice_count and "canon" not in _genre_file(stem)]
    assert genres, f"no live non-spun {voice_count}-voice genre without a canon block"
    return genres[0]


# --- The live roster --------------------------------------------------------------------------------


def check_the_forms_that_require_a_texture_are_exactly_the_spun_path_forms() -> None:
    """The flag sits on the two spun-path Forms and nowhere else, and each has a live genre, so the
    sweep below reaches both."""
    assert _spun_forms() == {DeviceScheduleModel.name, PreludeArchModel.name}, sorted(_spun_forms())
    covered: set[str] = {str(_genre_file(stem)["form"]) for stem in _genres_on(spun=True)}
    assert covered == _spun_forms(), f"no live genre on {sorted(_spun_forms() - covered)}"


@pytest.mark.parametrize("stem", _genres_on(spun=True))
def check_a_spun_path_genre_resolves_a_preset_that_agrees(stem: str) -> None:
    """The resolved texture is the file's -- its entry for the consort's formation where the file writes it per
    formation (KB3.4) -- and the preset it names is for this voice count, contract and formation."""
    resolved: ResolvedBrief = _shipped(stem)
    written: object = _genre_file(stem)["texture"]
    expected: object = (written[load_consort_binding(resolved.consort, voice_count=resolved.voice_count).formation.name]
                        if isinstance(written, dict) else written)
    assert resolved.texture and resolved.texture == expected, resolved.texture
    preset: TexturePreset = load_texture_preset(name=resolved.texture)
    assert preset.voice_count == resolved.voice_count, (preset.voice_count, resolved.voice_count)
    assert preset.contract == resolved.contract, (preset.contract, resolved.contract)


@pytest.mark.parametrize("stem", _genres_on(spun=False))
def check_every_other_genre_resolves_no_texture(stem: str) -> None:
    assert _shipped(stem).texture == ""


def _undeclared_slices(genre_files: Mapping[str, dict]) -> list[str]:
    """The genres, of *genre_files* (stem -> its YAML), that are on a spun-path Form and declare no
    `register_slice:` -- sorted, so a failure names every one."""
    return sorted(stem for stem, data in genre_files.items()
                  if str(data.get("form")) in _spun_forms() and not data.get("register_slice"))


def check_every_spun_path_genre_declares_a_register_slice() -> None:
    """S1.1a: one spun path, on the register plan. A spun-path genre without a slice would draw no frame, and
    its first spun window would refuse at the seat -- the data states it first."""
    assert _undeclared_slices({stem: _genre_file(stem) for stem in _genres_on(spun=True)}) == []


@pytest.mark.parametrize("stem", _genres_on(spun=True))
def check_a_spun_path_genre_copy_without_a_register_slice_is_named(stem: str, tmp_path: Path) -> None:
    """Must-reject (E007): the shipped genre with its `register_slice:` removed, written and read back, is named
    by the data check -- falsifiable: a check that read the key off another genre, or never looked, passes it."""
    _genre_copy(genres_dir=tmp_path, stem=stem, drop=("register_slice",))
    copy: dict = yaml.safe_load((tmp_path / f"{stem}.yaml").read_text(encoding="utf-8"))
    assert _undeclared_slices({stem: copy}) == [stem]


# --- REJECTS (E007) ---------------------------------------------------------------------------------


@pytest.mark.parametrize("stem", _genres_on(spun=True))
def check_a_spun_path_genre_without_a_texture_is_refused(stem: str, tmp_path: Path) -> None:
    form: str = str(_genre_file(stem)["form"])
    _genre_copy(genres_dir=tmp_path, stem=stem, drop=("texture",))
    with pytest.raises(AssertionError, match=re.escape(f"the {form} Form composes only with a texture preset")):
        _resolve(genres_dir=tmp_path, brief={"genre": stem, "seed": _SEED})


@pytest.mark.parametrize("stem", _genres_on(spun=True))
def check_a_spun_path_genre_naming_another_contracts_preset_is_refused(stem: str, tmp_path: Path) -> None:
    """Every shipped preset for this voice count but another contract is refused, naming both contracts."""
    shipped: ResolvedBrief = _shipped(stem)
    foreign: list[TexturePreset] = [
        p for p in _shipped_presets()
        if p.voice_count == shipped.voice_count and p.contract != shipped.contract]
    assert foreign, f"no shipped {shipped.voice_count}-voice preset outside {shipped.contract!r}"
    for preset in foreign:
        _genre_copy(genres_dir=tmp_path, stem=stem, texture=preset.name)
        expected: str = (f"texture preset {preset.name!r} is the {preset.contract!r} contract's texture; "
                         f"the genre states `contract: {shipped.contract}`")
        with pytest.raises(AssertionError, match=re.escape(expected)):
            _resolve(genres_dir=tmp_path, brief={"genre": stem, "seed": _SEED})


@pytest.mark.parametrize("stem", _genres_on(spun=True))
def check_a_spun_path_genre_naming_another_forms_preset_is_refused(stem: str, tmp_path: Path) -> None:
    """A preset that agrees on voice count AND contract but runs another Form's tenure law is refused at
    the brief, naming both laws. Where no shipped preset is such a one for this genre, there is nothing to
    refuse (the device walk's capriccio has no even_split twin); the sweep must find at least one overall."""
    shipped: ResolvedBrief = _shipped(stem)
    laws: frozenset[str] = MODELS[shipped.composition_model].tenure_laws
    foreign: list[TexturePreset] = [
        p for p in _shipped_presets() if p.voice_count == shipped.voice_count
        and p.contract == shipped.contract and p.clock.law not in laws]
    for preset in foreign:
        _genre_copy(genres_dir=tmp_path, stem=stem, texture=preset.name)
        expected: str = (f"texture preset {preset.name!r} runs the {preset.clock.law!r} tenure law; the "
                         f"{shipped.composition_model} Form runs {sorted(laws)}")
        with pytest.raises(AssertionError, match=re.escape(expected)):
            _resolve(genres_dir=tmp_path, brief={"genre": stem, "seed": _SEED})


def check_some_shipped_preset_is_another_forms_twin() -> None:
    """The law check above must bite somewhere: some spun-path genre has a same-voice, same-contract preset
    of the other law (today the prelude and the arch, both swap dialogue)."""
    assert any(
        p.voice_count == _shipped(stem).voice_count and p.contract == _shipped(stem).contract
        and p.clock.law not in MODELS[_shipped(stem).composition_model].tenure_laws
        for stem in _genres_on(spun=True) for p in _shipped_presets())


def check_both_spun_path_forms_assert_their_tenure_law_where_they_plan() -> None:
    """Each Form runs the law it declares, asserting it in `build_spans` against the brief's preset (a brief
    built without `resolve` still cannot hand a Form another Form's preset). Read structurally."""
    import ast
    import inspect
    for name in sorted(_spun_forms()):
        model = MODELS[name]
        tree = ast.parse(inspect.getsource(type(model)))
        calls = [c for c in ast.walk(tree) if isinstance(c, ast.Call)
                 and getattr(c.func, "id", getattr(c.func, "attr", "")) == "assert_tenure_law"]
        assert calls, f"{name}: build_spans never asserts its tenure law"
        law_args = [kw.value for c in calls for kw in c.keywords if kw.arg == "laws"]
        assert law_args and all(isinstance(v, ast.Attribute) and v.attr == "tenure_laws" for v in law_args), (
            f"{name}: assert_tenure_law must be handed the Form's own `self.tenure_laws`")


def check_a_texture_on_a_form_that_takes_none_is_refused(tmp_path: Path) -> None:
    """A preset that agrees with the genre on voice count and contract is still refused: only the Form
    disagrees."""
    stem: str = _a_non_spun_genre(voice_count=_shipped(_genres_on(spun=True)[0]).voice_count)
    shipped: ResolvedBrief = _shipped(stem)
    agreeing: list[TexturePreset] = [
        p for p in _shipped_presets() if p.voice_count == shipped.voice_count and p.contract == shipped.contract]
    assert agreeing, f"no shipped preset for {shipped.voice_count} voices and {shipped.contract!r}"
    name: str = agreeing[0].name
    _genre_copy(genres_dir=tmp_path, stem=stem, texture=name)
    expected: str = f"`texture: {name}` is set on the {shipped.composition_model} Form, which takes no texture preset"
    with pytest.raises(AssertionError, match=re.escape(expected)):
        _resolve(genres_dir=tmp_path, brief={"genre": stem, "seed": _SEED})


@pytest.mark.parametrize("value", _PATH_VALUES)
def check_a_texture_that_is_a_path_is_refused(value: str, tmp_path: Path) -> None:
    stem: str = _genre_copy(genres_dir=tmp_path, stem=_genres_on(spun=True)[0], texture=value)
    with pytest.raises(AssertionError, match=re.escape(f"genre key `texture: {value!r}` must name ONE texture preset file")):
        _resolve(genres_dir=tmp_path, brief={"genre": stem, "seed": _SEED})


def check_a_preset_for_another_voice_count_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A copy of the genre's own preset, one voice up, beside the shipped presets: it loads (so the
    refusal is the resolver's voice-count check, not the loader's), and the genre naming it is refused."""
    stem: str = _genres_on(spun=True)[0]
    shipped: ResolvedBrief = _shipped(stem)
    textures: Path = tmp_path / "textures"
    shutil.copytree(texture_preset_load._TEXTURES_DIR, textures)
    raw: dict = yaml.safe_load((textures / f"{shipped.texture}.yaml").read_text(encoding="utf-8"))
    voices: int = shipped.voice_count + 1
    name: str = f"{shipped.texture}_{voices}v_fixture"
    raw.update(name=name, voice_count=voices)
    (textures / f"{name}.yaml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    monkeypatch.setattr(texture_preset_load, "_TEXTURES_DIR", textures)
    monkeypatch.setattr(texture_preset_load, "_CACHE", {})
    assert load_texture_preset(name=name).voice_count == voices
    genres: Path = tmp_path / "genres"
    _genre_copy(genres_dir=genres, stem=stem, texture=name)
    expected: str = f"texture preset {name!r} is for {voices} voices; the genre composes {shipped.voice_count}"
    with pytest.raises(AssertionError, match=re.escape(expected)):
        _resolve(genres_dir=genres, brief={"genre": stem, "seed": _SEED})


def _preset_twin(*, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stem: str, **changes: object) -> str:
    """A copy of *stem*'s own preset with *changes*, beside the shipped presets, loaded (so a refusal is the
    resolver's, not the loader's); the genre copy naming it is written into `tmp_path/genres`."""
    shipped: ResolvedBrief = _shipped(stem)
    textures: Path = tmp_path / "textures"
    shutil.copytree(texture_preset_load._TEXTURES_DIR, textures)
    raw: dict = yaml.safe_load((textures / f"{shipped.texture}.yaml").read_text(encoding="utf-8"))
    name: str = f"{shipped.texture}_twin_fixture"
    raw.update(name=name, **changes)
    (textures / f"{name}.yaml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    monkeypatch.setattr(texture_preset_load, "_TEXTURES_DIR", textures)
    monkeypatch.setattr(texture_preset_load, "_CACHE", {})
    load_texture_preset(name=name)
    _genre_copy(genres_dir=tmp_path / "genres", stem=stem, texture=name)
    return name


@pytest.mark.parametrize("stem", _genres_on(spun=True))
def check_a_preset_naming_another_forms_device_table_is_refused(
        stem: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """S1.0 C21: the Form reads ONE device table; a preset naming the other is refused, not carried unread."""
    table: str = MODELS[str(_genre_file(stem)["form"])].device_table
    other: str = next(t for t in DEVICE_TABLE_REFERENCES if t != table)
    name: str = _preset_twin(tmp_path=tmp_path, monkeypatch=monkeypatch, stem=stem, devices=other)
    with pytest.raises(AssertionError, match=re.escape(f"texture preset {name!r} names device table {other!r}")):
        _resolve(genres_dir=tmp_path / "genres", brief={"genre": stem, "seed": _SEED})


def check_a_preset_listing_measured_clock_rows_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """S1.0 C21: no owner schedule reads measured rows before S2's N=3 clock, so a preset listing them (valid to
    the loader, a floor ruling stamped) is refused rather than composed on the N=2 clock unannounced."""
    stem: str = _genres_on(spun=True)[0]
    law: str = load_texture_preset(name=_shipped(stem).texture).clock.law
    name: str = _preset_twin(tmp_path=tmp_path, monkeypatch=monkeypatch, stem=stem, clock={
        "law": law, "population": {"rows": [2.0, 4.0], "floor_exception": "fixture ruling"}})
    with pytest.raises(AssertionError, match=re.escape(f"texture preset {name!r} lists measured clock rows")):
        _resolve(genres_dir=tmp_path / "genres", brief={"genre": stem, "seed": _SEED})


# --- ROUND TRIP (#0506) -----------------------------------------------------------------------------


@pytest.mark.parametrize("stem", [*_genres_on(spun=True), _genres_on(spun=False)[0]])
def check_a_written_brief_re_resolves_to_the_same_texture(stem: str) -> None:
    """The `.brief` mapping carries the texture as input; re-resolving it agrees on every recorded field
    and on the texture."""
    first: ResolvedBrief = _shipped(stem)
    mapping: dict = brief_mapping(first)
    assert mapping["texture"] == first.texture, (mapping["texture"], first.texture)
    second: ResolvedBrief = _resolve(genres_dir=GENRES_DIR, brief=mapping)
    assert_recorded_agree(brief=mapping, resolved=second)
    assert second.texture == first.texture, (second.texture, first.texture)
