"""A span-mined slice's own device lengths reach the composer (2026-08-03).

`base_recipes.yaml` binds all eight devices a hand-authored `span_bars` shared by every
device-schedule genre. A slice that has been span-mined (`analysis.device.extract_span_bars`)
states its own MEASURED lengths in its own grammar and they win, per device -- so a length mined
from fifteen inventions re-sizes the inventions and nothing else. These fixtures hold the
override to reaching BOTH seams that read a span (the emergent length and the tiling), and hold
the tiling to covering its bars under the lopsided weights a mined slice actually produces.
"""
from driver import compose

from composition_model import get_model
from composition_model.device_schedule_geometry import (
    INTRO_BARS, plan_devices, recipes, span_bars_of, tile,
)

# The mined inventions slice, and the two devices whose measurement most contradicts the authored
# recipe: D.trade 19 against 4 (the ground the episodes are cut into) and D.solo 1 against 6 (the
# six that gave seven unaccompanied opening bars).
_GENRE: str = "invention_schedule"


def _brief(seed: int = 1000, home_key: str = "Am"):
    return compose(brief_dict={"genre": _GENRE, "seed": seed, "home_key": home_key},
                   output_dir=None, total_bars=None, trace=False, humanise_profile=None).brief


def check_the_mined_slice_span_overrides_the_base_recipe():
    """The slice's mine wins over the shared authored recipe, per device. Falsifiable: the shipped
    inventions grammar states lengths for six of the eight devices and declines the other two, so
    a resolver that read either file alone gives a different answer on both halves."""
    brief = _brief()
    bars_of = span_bars_of(brief=brief)
    assert bars_of("D.solo") == 1 and recipes().span_bars("D.solo") == 6, (
        "D.solo is the re-grounded device: mined 1 bar, authored 6")
    assert bars_of("D.close") == recipes().span_bars("D.close"), (
        "D.close is NOT mined (its detector reports a point) so the base recipe must stand")


def check_the_emergent_length_reads_the_mine_not_the_base_recipe():
    """The mine must reach the LENGTH as well as the tiling -- both read one resolver precisely so
    a piece's bar count and its blocks cannot disagree. Falsifiable: the authored sum over the same
    walked chain is a different number, and the model must not produce it."""
    brief = _brief()
    chain = plan_devices(brief=brief)
    bars_of = span_bars_of(brief=brief)
    mined = sum(bars_of(d) for d in chain) + INTRO_BARS
    authored = sum(recipes().span_bars(d) for d in chain) + INTRO_BARS
    assert mined != authored, (
        f"chain {chain} prices the same under both files, so this fixture proves nothing")
    assert get_model("device_schedule").resolve_total_bars(brief=brief, requested=None) == mined


def check_the_mined_lengths_put_the_piece_in_the_corpus_band():
    """The fifteen inventions run 21 to 62 bars (median 32, genre YAML). The authored spans put
    four of a twelve-piece sweep below that floor (9, 9, 17, 17 bars); the mined ones put every
    piece inside it. Falsifiable on two seeds here rather than a sweep, which is the slow half."""
    for seed in (1000, 1002):
        for key in ("Am", "C"):
            brief = _brief(seed=seed, home_key=key)
            bars = get_model("device_schedule").resolve_total_bars(brief=brief, requested=None)
            assert 21 <= bars <= 62, f"{key}/{seed}: {bars} bars is outside the corpus band 21-62"


def check_tile_covers_the_free_bars_whatever_the_weights():
    """Coverage is a property of the tiling, not of one weight set -- so a slice whose devices are
    lopsided cannot lose or duplicate a bar. Falsifiable: these are the inventions' own mined
    weights (D.trade 19 against D.solo 1), and a rounding tiler that did not repair its own
    residue drops or doubles a bar at some of these lengths."""
    weights = {"D.solo": 1, "D.trade": 19, "D.sequence.up": 3, "D.modulate": 2}
    for n in (7, 19, 25, 40):
        free = list(range(1, n + 1))
        placed = tile(free_bars=free, devices=list(weights), bars_of=weights.__getitem__)
        covered = [b for (s, m, _d) in placed for b in range(s, s + m)]
        assert covered == free, f"{n} free bars: tiling must cover each exactly once, got {covered}"
