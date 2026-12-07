#!/usr/bin/env python
"""Assemble the Serenda composer's guide from hand-authored fragments + digest tables.

Fragments live in tools/composition_guide/frag/*.html (numeric-prefixed, concatenated in order).
Directives inside a fragment:
    @@TABLE <sid>@@   -> the alphabetical reference table for that section (from digests.json)
    @@GLOSS <sid>@@   -> a linked strip of that section's musical_terms
Genres get a special multi-column table; everything else is Name | What it does.
Emits docs/Tier5_Guides/composition_guide.html (glossary links point into its music4dummies/
subfolder) and writes the linked-but-missing glossary slugs to missing_slugs.txt beside this script.
"""
import json, os, re, glob, html, sys

# This script lives at <repo>/tools/composition_guide/ alongside its inputs
# (frag/*.html and digests.json). All paths are derived from its own location so
# it is portable within the repo -- no hardcoded machine paths.
HERE = os.path.dirname(os.path.abspath(__file__))          # tools/composition_guide
REPO = os.path.dirname(os.path.dirname(HERE))              # repo root
FRAG = os.path.join(HERE, "frag")
# Output layout: the guide sits in docs/Tier5_Guides, the glossary in a
# music4dummies/ subfolder beside it; guide -> glossary links carry that prefix.
TIER5 = os.path.join(REPO, "docs", "Tier5_Guides")
M4D = os.path.join(TIER5, "music4dummies")
OUT = os.path.join(TIER5, "composition_guide.html")
GLOSSARY_PREFIX = "music4dummies/"
digests = json.load(open(os.path.join(HERE, "digests.json"), encoding="utf-8"))
# authoritative existing-slug set: scan the real glossary directory.
# NTFS is case-insensitive, and several files use CamelCase proper-noun names
# (Picardy_third.html, Krumhansl...). Compare case-insensitively so we (a) don't
# over-report and (b) NEVER author a lowercase file that would clobber a
# case-varied existing one.
_existing_raw = {os.path.basename(p)[:-5] for p in glob.glob(M4D + "/*.html")}
_existing_raw.discard("composition_guide")
existing = {s.lower() for s in _existing_raw}

used_slugs = set()      # every glossary slug the guide links to
missing_slugs = set()   # linked but no file yet

# ---- term -> slug -------------------------------------------------------------
# aliases: engine/plain term -> the glossary slug that actually holds it
ALIAS = {
    "metre": "meter", "affect": "affection", "affekt": "affection",
    "diminutions": "diminution", "minuet": "menuet", "appoggiatura": "appogiatura",
    "broken chord": "broken_chord", "brise": "style_brise", "bris\u00e9": "style_brise",
    "walking bass": "walking_bass", "scalar passaggi": "passaggio", "passaggi": "passaggio",
    "homophony": "homophonic", "homophonic texture": "homophonic",
    "carrier swap": None, "device schedule": None, "line engine": None,
    "spun gesture": None, "figure family": None, "lead/duck": None,
    "surface algebra": None, "figure trading": None, "seam": None, "vm": None,
    "trace": None, "checker": None, "reprise": "repetition",
    "answer (tonal vs real)": "answer", "answer (real / tonal / octave)": "answer",
    "answer (tonal / real)": "answer", "tonal answer": "tonal_answer",
    "real answer": "real_answer", "subject / countersubject": "subject",
    "head-motif (kopfmotiv)": "kopfmotiv", "head motif (kopfmotiv)": "kopfmotiv",
    "head-motif": "kopfmotiv", "head motif": "kopfmotiv", "kopfmotiv (head-motif)": "kopfmotiv",
    "picardy third": "picardy_third", "rule of the octave": "rule_of_the_octave",
    "perfect authentic cadence": "perfect_authentic_cadence",
    "half cadence": "half_cadence", "plagal cadence": "plagal_cadence",
    "deceptive cadence": "deceptive_cadence", "phrygian cadence": "phrygian_cadence",
    "ground bass": "ground_bass", "basso continuo": "basso_continuo",
    "figured bass": "figured_bass", "thorough bass": "thorough_bass",
    "pedal point": "pedal_point", "circle of fifths": "circle_of_fifths",
    "voice leading": "voice_leading", "voice crossing": "voice_crossing",
    "parallel fifths": "parallel_fifths", "parallel octaves": "parallel_octaves",
    "passing tone": "passing_tone", "neighbour tone": "neighbor_tone",
    "neighbor tone": "neighbor_tone", "lombardic rhythm": "lombardic_rhythm",
    "scotch snap": "scotch_snap", "moto perpetuo": "moto_perpetuo",
    "perpetuum mobile": "moto_perpetuo", "french overture": "french_overture",
    "invertible counterpoint": "invertible_counterpoint",
    "double counterpoint": "double_counterpoint",
    "da capo": "da_capo", "da capo (aba)": "da_capo", "da-capo": "da_capo",
    "suspension chain": "suspension_chain", "durezze e ligature": "suspension_chain",
    "broken-octave hammering": "batterie", "passus duriusculus": "passus_duriusculus",
    "lament tetrachord": "lament_bass", "lament bass": "lament_bass",
    "false entry": "false_entry", "gap-fill": "gap_fill", "gap fill": "gap_fill",
    "tonic-dominant polarity": "polarity", "harmonic rhythm": "harmonic_rhythm",
    "scale run": "scale", "chromatic inflection": "chromaticism",
    "affect (affekt)": "affection", "affections": "affection",
    "doctrine of affections": "affection",
    "answer": "answer", "vordersatz": "fortspinnung", "epilog": "fortspinnung",
}
ALIAS.update({
    # mojibake / accented duplicates and folds to files that already exist or
    # to the single canonical slug we will author
    "bourr\u00e9e": "bourree", "bourree": "bourree", "bourr\u00e9e (broken chord)": "bourree",
    "bris\u00e9": "style_brise", "brise": "style_brise", "style bris\u00e9": "style_brise",
    "broken chord (bris\u00e9)": "broken_chord",
    "siciliana": "siciliano", "sicilienne": "siciliano",
    "voice-leading": "voice_leading",
    "parallel perfect": "parallel_fifths", "parallel perfects": "parallel_fifths",
    "parallel fifths and octaves": "parallel_fifths", "parallel thirds": "parallel_thirds",
    "ground": "ground_bass", "figured-bass realization": "figured_bass",
    "picardy": "picardy_third", "tonicisation": "tonicization",
    "werckmeister iii": "well_temperament", "werckmeister": "well_temperament",
    "2-3 suspension": "suspension", "4-3 suspension": "suspension",
    "7-6 suspension": "suspension", "9-8 suspension": "suspension",
    "suspension (4-3 / 7-6 / 9-8)": "suspension",
    "consonance and dissonance": "consonance", "voice overlap": "voice_overlap",
    "lombardic snap": "lombardic_rhythm", "scotch snap": "lombardic_rhythm",
    "affekt": "affection", "doctrine of the affections": "affection",
    "tension arc": "tension_curve", "tension curve": "tension_curve",
    "arpeggiation": "arpeggio", "scalar passage": "passaggio", "scalar run": "passaggio",
    "scale run": "passaggio", "non-chord tone": "non_chord_tones",
    "non chord tone": "non_chord_tones", "predominant": "predominant",
    "melodic inversion": "inversion", "subject and answer": "subject",
    "figured-bass realization ": "figured_bass",
})
# words that are NOT glossary material -- never link, never create (render plain)
SKIP = {
    "n/a", "picardy (mode) \u2014 n/a", "", "cc1", "midi cc", "keyswitch region",
    "full",                                   # an affect NAME, not a term
    "occasion", "form", "idiom",              # Serenda taxonomy, defined inline in section 3
    "cascade", "axis tone", "axis_tone", "broken third", "broken_third",
    "scalar_run", "spun gesture", "spun dialogue", "spun thread",
    "cadenza_semplice", "cadenza_composta", "cadenza_doppia", "cadenza_grande",
    "cadenza_piana", "cadenza_trillata", "cadenza_finale", "head_descent",
    "figure family", "figure_family", "carrier swap", "device schedule",
    "line engine", "lead/duck", "surface algebra", "figure trading",
    "seam", "vm", "trace", "checker", "voicer", "companion",
}

import unicodedata
def slugify(term):
    t = term.strip().lower()
    # cut a trailing parenthetical or slash-qualifier
    t = re.split(r"\s*[\(/]", t)[0].strip()
    t = t.strip(" .,:;")
    # strip diacritics (accented -> plain) so no mojibake slug is ever produced
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    return t.replace(" ", "_")

# applied to the FINAL slug, to catch messy compound gloss atoms
SLUG_ALIAS = {
    "affect": "affection", "brise": "style_brise", "picardy": "picardy_third",
    "tonicisation": "tonicization", "affekt": "affection",
    "answer_real": "answer", "answer_tonal": "answer",
}
SLUG_SKIP = {
    "cadenza_semplice", "cadenza_composta", "cadenza_doppia", "cadenza_grande",
    "cadenza_piana", "cadenza_trillata", "cadenza_finale", "tension_arc",
    "tension_curve",
    "head_descent", "spun_gesture", "spun_dialogue", "spun_thread",
}
def term_to_slug(term):
    key = term.strip().lower().strip(" .,:;")
    if key in ALIAS:
        return ALIAS[key]      # may be None (skip)
    if key in SKIP:
        return None
    slug = slugify(term)
    if slug in SLUG_SKIP:
        return None
    return SLUG_ALIAS.get(slug, slug)

def link_term(term):
    """Return an <a> to the glossary for a musical term, or plain text if not linkable."""
    slug = term_to_slug(term)
    label = html.escape(term)
    if not slug:
        return label
    used_slugs.add(slug)
    if slug not in existing:
        missing_slugs.add(slug)
    return f'<a class="glosslink" href="{slug}.html">{label}</a>'

# ---- table renderers ----------------------------------------------------------
def esc(s):
    return html.escape(s or "")

def mdcode(s):
    """Escape, then render markdown `backtick` spans as <code>."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(s or ""))

def render_generic_table(sid):
    rows = digests[sid]["table"]
    rows = sorted(rows, key=lambda r: r["name"].lower())
    out = ['<div class="tablewrap"><table class="ref2"><thead><tr><th>Name</th><th>What it does</th></tr></thead><tbody>']
    for r in rows:
        name = esc(r["name"])
        cell = mdcode(r.get("gloss", ""))
        if r.get("detail"):
            cell += f' <span class="kv">{mdcode(r["detail"])}</span>'
        gl = r.get("m4d_term")
        namehtml = f'<code>{name}</code>'
        out.append(f'<tr><td class="term">{namehtml}</td><td>{cell}</td></tr>')
    out.append("</tbody></table></div>")
    return "\n".join(out)

_GEN_RE = {
    "occasion": re.compile(r"occasion\s+([A-Za-z_]+)"),
    "form": re.compile(r"form\s+([A-Za-z_]+)"),
    # `seed-drawn` first: the word alternative would otherwise match its `seed` prefix.
    "idiom": re.compile(r"idiom\s+(seed-drawn|[A-Za-z_]+)"),
    "metre": re.compile(r"metre\s+\[(\d+),\s*(\d+)\]"),
}
def render_genres_table(sid):
    rows = sorted(digests[sid]["table"], key=lambda r: r["name"].lower())
    out = ['<div class="tablewrap"><table><thead><tr>'
           '<th>Genre</th><th>Occasion</th><th>Form</th><th>Idiom</th><th>Metre</th><th>Character</th>'
           '</tr></thead><tbody>']
    for r in rows:
        det = r.get("detail", "") or ""
        occ = _GEN_RE["occasion"].search(det)
        frm = _GEN_RE["form"].search(det)
        idm = _GEN_RE["idiom"].search(det)
        met = _GEN_RE["metre"].search(det)
        occ = occ.group(1) if occ else "\u2014"
        frm = frm.group(1) if frm else "\u2014"
        idm = idm.group(1) if idm else "\u2014"
        met = f'{met.group(1)}/{met.group(2)}' if met else "\u2014"
        out.append(
            f'<tr><td class="term"><code>{esc(r["name"])}</code></td>'
            f'<td>{esc(occ)}</td><td>{esc(frm)}</td><td>{esc(idm)}</td>'
            f'<td>{esc(met)}</td><td>{mdcode(r.get("gloss",""))}</td></tr>')
    out.append("</tbody></table></div>")
    return "\n".join(out)

def render_table(sid):
    if sid == "genres":
        return render_genres_table(sid)
    return render_generic_table(sid)

def render_gloss(sid):
    terms = digests[sid].get("musical_terms") or []
    # atomize on separators
    atoms = []
    for t in terms:
        for part in re.split(r"\s*(?:/|,| or )\s*", t):
            part = part.strip()
            if part and part.lower() not in SKIP and len(part) > 1:
                atoms.append(part)
    # dedupe preserving order
    seen = set(); uniq = []
    for a in atoms:
        k = a.lower()
        if k not in seen:
            seen.add(k); uniq.append(a)
    chips = " \u00b7 ".join(link_term(a) for a in uniq)
    return (f'<p class="kv" style="margin-top:14px;"><strong>Glossary:</strong> {chips}</p>')

# ---- assemble -----------------------------------------------------------------
def expand(text):
    def rep(m):
        kind, sid = m.group(1), m.group(2)
        if sid not in digests and kind in ("TABLE", "GLOSS"):
            return f"<!-- no digest for {sid} -->"
        return render_table(sid) if kind == "TABLE" else render_gloss(sid)
    return re.sub(r"@@(TABLE|GLOSS)\s+([a-z\-]+)@@", rep, text)

parts = []
for f in sorted(glob.glob(os.path.join(FRAG, "*.html"))):
    parts.append(expand(open(f, encoding="utf-8").read()))
footer = "\n</main>\n</div>\n</body>\n</html>\n"
html_out = "\n".join(parts) + footer
# prefix every bare <slug>.html link with the glossary subfolder (leaves #anchors and
# any already-prefixed path untouched; matches only a whole bare-filename href value)
html_out = re.sub(r'href="([A-Za-z0-9_\-]+\.html)"', rf'href="{GLOSSARY_PREFIX}\1"', html_out)
open(OUT, "w", encoding="utf-8").write(html_out)

print("WROTE", OUT, os.path.getsize(OUT), "bytes", file=sys.stdout)
print("fragments:", len(parts), file=sys.stdout)
print("glossary slugs linked:", len(used_slugs), file=sys.stdout)
print("MISSING (need creating):", len(missing_slugs), file=sys.stdout)
open(os.path.join(HERE, "missing_slugs.txt"), "w", encoding="utf-8").write("\n".join(sorted(missing_slugs)))
print(", ".join(sorted(missing_slugs)), file=sys.stdout)
