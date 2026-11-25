"""Parse saved YAML briefs uploaded through Composer."""

from pathlib import Path
import tkinter
from tkinter import filedialog

import yaml

from brief.brief_genre_names import public_genre_name
from composer_inputs import genres
from mix.consort_layouts import canonical_consort_name


def load_brief(data: dict) -> dict:
    """Return a brief mapping with a supported genre and seed."""
    source = data.get("yaml")
    assert isinstance(source, str), "Choose a YAML brief."
    try:  # lawcheck: L001 malformed uploads must become a recoverable HTTP response
        brief = yaml.safe_load(source)
    except yaml.YAMLError:
        brief = None
    assert isinstance(brief, dict), "The file must contain a YAML brief mapping."
    genre = brief.get("genre")
    assert isinstance(genre, str) and public_genre_name(genre) in genres(), "Choose a brief with an enabled genre."
    brief["genre"] = public_genre_name(genre)
    if isinstance(brief.get("consort"), str):
        brief["consort"] = canonical_consort_name(brief["consort"])
    seed = brief.get("seed")
    assert type(seed) is int and 1000 <= seed <= 9999, "Brief seed must be between 1000 and 9999."
    return brief


def choose_brief(_: dict) -> dict | None:
    """Open the local file picker in Composer's run directory."""
    from composer_jobs import RUNS

    RUNS.mkdir(parents=True, exist_ok=True)
    window = tkinter.Tk()
    window.withdraw()
    window.attributes("-topmost", True)
    try:  # lawcheck: L001 destroy the dialog owner even when the picker fails
        name = filedialog.askopenfilename(
            parent=window, title="Load Composer brief", initialdir=str(RUNS),
            filetypes=[("Composer briefs", ("*.brief", "*.yaml", "*.yml")), ("All files", "*")],
        )
    finally:
        window.destroy()
    if not name:
        return None
    return load_brief({"yaml": Path(name).read_text(encoding="utf-8-sig")})
