"""Reproducible Composer brief samples, using the same menus and preflight as the UI."""
from random import Random
from traceback import format_exc

from composer_inputs import genres
from composer_preview import preview_controls, preview_subject
from composer_subject_import import subject_frame
from composer_subject_reference import reference_rows
from composer_inputs import _resolve, resolve_input
from subject_generator.subject_dcp_flat_library import flat_entries


def _pick(rng, values, default=None):
    return rng.choice(list(values)) if values else default


def _binding(rng, controls):
    voice_count = _pick(rng, controls.get("voice_counts"), controls.get("voice_count"))
    consorts = [name for name, counts in controls.get("consort_voice_counts", {}).items() if voice_count in counts]
    name = _pick(rng, consorts, controls.get("consort"))
    layouts = controls.get("consort_layouts", {}).get(name, ())
    return {"voice_count": voice_count, "consort": name, "consort_layout": _pick(rng, layouts)}


def _pin(rng, brief, controls):
    model = controls.get("subject_reference_model")
    if model:
        rows = reference_rows(model)
    elif controls["form"] == "imitative":
        point = _resolve(resolve_input(brief))
        frame = subject_frame(point)
        mode = "Min" if point.mode == "minor" else "Maj"
        rows = [row for row in flat_entries() if row["frame"] == frame and row["values"][0] == mode]
    else:
        return
    if row := _pick(rng, rows):
        brief["subject_choice"] = {"frame": row["frame"], "stem": row["stem"]}


def cases():
    """Cycle all enabled genres, exploring combinations instead of taking a Cartesian product."""
    rng = Random(20261130)
    names = genres()
    for round_index in range(9000):
        for genre in names:
            yield genre, round_index, rng.randrange(1000, 10000), rng.getrandbits(64)


def _tweaks(rng, brief, controls):
    brief.update({key: value for key, value in _binding(rng, controls).items() if value is not None})
    brief["playback_tempo_bpm"] = rng.choice((64, 80, 96, 120, 144, 174))
    brief["ornamentation"] = rng.choice(("plain", "ornate"))


def sample(genre, round_index, seed, sample_seed):
    rng = Random(sample_seed)
    brief = {"genre": genre, "seed": seed}
    controls = preview_controls(brief)
    if round_index:
        brief["variant"] = _pick(rng, controls["variants"], "standard")
        if controls.get("affekts"):
            brief["affect"] = _pick(rng, controls["affekts"])
        controls = preview_controls(brief)
    form = controls["form"]
    mode = _pick(rng, controls.get("modes"), controls["mode"]) if round_index else controls["mode"]
    key = _pick(rng, controls.get("keys"), controls["key"]) if round_index else controls["key"]
    brief["home_key"] = key + ("m" if mode == "minor" else "")
    if form == "assembly":
        return brief
    if round_index:
        _tweaks(rng, brief, controls)
    if form == "phrase_exchange" and round_index:
        brief["duration_seconds"] = rng.choice((60, 90, 120))
    if form == "cantus_variation" and controls.get("tunes"):
        brief["tune"] = _pick(rng, controls["tunes"])
    if form == "imitative" and round_index and controls.get("intricacy_choices"):
        brief["intricacy"] = rng.choice(controls["intricacy_choices"])
    preview = preview_subject(brief)
    if metre := _pick(rng, preview["metres"], preview["metre"]) if round_index else preview["metre"]:
        brief["metre"] = [int(value) for value in metre.split("/")]
    if round_index and round_index % 3 == 0:  # lawcheck: L028 choose pins by round index
        _pin(rng, brief, controls)
    return brief



def guarded_case(check, case, root, timeout):
    try:  # lawcheck: L001 the diagnostic runner must record and isolate a crashed case
        return check(case, root, timeout)
    except Exception as error:
        index, (genre, round_index, seed, sample_seed) = case
        return {"case": index, "genre": genre, "seed": seed, "round": round_index,
                "sample_seed": sample_seed, "status": "harness_error", "reason": str(error),
                "traceback": format_exc()}
