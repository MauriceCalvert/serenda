"""Compose pieces from a brief YAML, or inline from --genre.

Usage:
    python tools/compose.py briefs/v1_freude_c.yaml [--seed N ...]
        [--out output/v1] [--tempo 96] [--bars N]

    # inline -- no brief file, the fields come from flags:
    python tools/compose.py --genre prelude --home-key C \
        --seed 42 --publish

    # compose, then render each seed's .human.mid to <stem>.flac beside it (no publish):
    python tools/compose.py --genre prelude --home-key C \
        --seed 42 --out output/v1 --render

    # inline vectors (genre_taxonomy.md S4) -- a genre is shorthand for an
    # occasion/form/idiom point; the explicit flags override the preset:
    python tools/compose.py --occasion minuet --form periodic \
        --idiom broken_chord --home-key C --seed 42
    # an omitted --form is inferred from the occasion's default form; an omitted
    # --idiom is seed-drawn from the (occasion, form) legal set.

    # a MINOR home key -- append 'm' (sharps or flats both work):
    python tools/compose.py --genre prelude --home-key Ebm --publish

    # publish with the score video (<stem>.mp4, synced to the .flac; --video needs --publish):
    python tools/compose.py --genre prelude --home-key C --seed 42 --publish --video

The brief is EITHER a YAML file (positional) OR an inline --genre (with optional
--home-key / --seed / --affect / --total-bars); a minimal genre+home_key+seed
triple resolves fully against the genre file. --home-key takes a MAJOR key as the
bare letter (C, Eb, F#) and a MINOR key with a trailing 'm' (Am, Ebm, F#m); sharp
or flat spellings both resolve. --affect overrides the genre's `default_affect`,
so one genre can be composed in any rhetorical character without a genre file per
pairing. The brief-shaping flags (--form/--idiom/--home-key/--affect/--realizer/--consort/
--borrow-mine) are INLINE ONLY and are REFUSED beside a brief file, which is the
complete statement of its piece; --seed/--tempo/--bars/--humanise are run
parameters and work with either source. --bars (alias --total-bars) requests the
piece length; see its help. One piece per seed; with no --seed the brief's own seed
is used (42 inline).

Exit code is a STATUS, never a count (finding #0287): 0 = every requested piece
was produced, 1 = at least one was not. A counterpoint fault is NOT a failure --
D015 logs it and generation continues -- so fault counts stay on the summary line
and the dashboard, where a reader can see which seed carries them.

This module is the thin CLI facade: argument parsing + the brief-source builder.
The per-seed compose orchestration (batch / publish / assembly) lives in the
compose_run.py sibling (finding #0140, M008).
"""

import argparse
import logging
import sys
from pathlib import Path


from brief.brief_genre_variants import describe_genre_variants
from brief.vector_resolver import assert_not_shelved, resolve_vectors
from common.constants import INTRICACY_LEVELS, SUBJECT_LIBRARIES
from driver_scoring import GENRES_DIR
from compose_brief_args import brief_dict_from_args, parse_metre
from compose_flac import assert_render_request, assert_video_request, render_batch
from compose_render_args import add_render_publish_args
from compose_run import (
    _SeedResult, _resolve_annotate, _run_assembly, _run_publish,
    batch_exit_code, run_batch_held,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("compose")


def _build_parser() -> argparse.ArgumentParser:
    """The CLI parser (split from main for M008: the argument wall is not the
    control flow). The brief-source and genre-vector flags are declared here;
    the render/publish/notation flags are registered from the compose_render_args
    sibling (finding #0168, M008) -- last, so the --help order is unchanged."""
    parser = argparse.ArgumentParser(description="Serenda composition driver")
    parser.add_argument(
        "brief", type=Path, nargs="?", default=None,
        help="brief YAML path; omit it and pass --genre to compose inline",
    )
    parser.add_argument(
        "--genre", default=None,
        help="compose inline from this genre preset instead of a brief file "
             "(e.g. prelude, invention, minuet: a data/genres/ file stem); a genre is "
             "shorthand for an occasion/form/idiom point. Mutually exclusive with a brief file",
    )
    parser.add_argument(
        "--occasion", default=None,
        help="the Occasion vector (genre_taxonomy.md S3): the piece's title / "
             "function (prelude, minuet, invention, ...). Use in place of or "
             "alongside --genre; combines with --form/--idiom",
    )
    parser.add_argument(
        "--form", default=None,
        help="the Form vector (the composition_model spine-grammar): one of the `forms:` in "
             "data/taxonomy/legality.yaml (e.g. imitative, periodic, device_schedule). Omit to "
             "infer the occasion's default form; an occasion x form pair outside the legality "
             "matrix throws",
    )
    parser.add_argument(
        "--idiom", default=None,
        help="the Idiom vector (surface manner), legal per Form in data/taxonomy/legality.yaml "
             "(e.g. dialogue, chordal, broken_chord). Omit to seed-draw from the "
             "(occasion, form) legal set; an idiom illegal for the form throws",
    )
    parser.add_argument(
        "--home-key", "--home", dest="home_key", default=None, metavar="KEY",
        help="home key for --genre. MAJOR = the bare letter (C, Eb, F#); "
             "MINOR = append 'm' (Am, Ebm, F#m). Sharps or flats both work. "
             "Default: seed-drawn from the affect's key set",
    )
    parser.add_argument(
        "--affect", default=None, metavar="NAME",
        help="rhetorical character (Stolz, Freude, Klage, ...), overriding the genre's "
             "`default_affect`. Case-insensitive. The affect owns mode, key set, density "
             "and tempo TERM -- the bpm is still derived from term + metre + density "
             "(#0065), so this is not a tempo dial. Inline only, like --home-key: a brief "
             "YAML sets `affect:` directly",
    )
    parser.add_argument("--metre", type=parse_metre, metavar="N/D",
                        help="pin the composing time signature")
    parser.add_argument("--seed", type=int, action="append", default=None)
    parser.add_argument("--out", type=Path, default=Path("output") / "v1")
    parser.add_argument(
        "--borrow-mine", dest="borrow_mine", default=None, metavar="SLICE",
        help="compose an UNMINED genre on SLICE's mined figures, declaring the loan. Names "
             "the lender, not a permission: the borrow is recorded in the .trace and the "
             "piece header, so a borrowed piece is identifiable from its own output (#0292). "
             "Not settable from a genre YAML -- a borrow is a development act.",
    )
    parser.add_argument(
        "--subject", default=None, metavar="STEM",
        help="pin a NAMED committed DCP subject by its `stem` (a row of "
             "data/counterpoint/subjects/<frame>/subject_prizes.yaml): DcpSubjectSource "
             "returns exactly that row instead of the "
             "seed-indexed draw. The stem is matched ignoring case (prize_c_42_09 names "
             "prize_C_42_09). It must exist in the frame the brief resolves to, and "
             "must be answer-clean when the genre's exposition sounds the countersubject "
             "against the answer (refused at selection otherwise). Inline only, like --home-key.",
    )
    parser.add_argument(
        "--subject-library", choices=SUBJECT_LIBRARIES, default=None,
        help="WHICH library --subject pins from: 'committed' (the default, the swept library "
             "under data/counterpoint/subjects/ that every genre also draws blind) or 'imported' "
             "(data/counterpoint/imported/, the PIN-ONLY tree of subjects read from your own "
             "monophonic .mid by tools/dcp/dcp_subject_import.py). An imported subject is reachable "
             "only by --subject, so a blind seed draw never lands on one. Inline only, like "
             "--subject.",
    )
    parser.add_argument(
        "--title", default=None, metavar="NAME",
        help="the piece's NAME engraved on the score (PDF and MusicXML) in place of the "
             "genre id -- the score reads '<NAME> in <Key>', the ' in <Key>' tail always "
             "appended; underscores read as spaces. Also names the --publish bundle. "
             "Overrides the genre YAML `title:`. Inline only (a brief file states the piece "
             "in full, so set `title:` in the YAML instead).",
    )
    parser.add_argument(
        "--intricacy", choices=INTRICACY_LEVELS, default=None,
        help="the intricacy RUNG the subject draw filters to (ascending): 'solo' composes a "
             "bare subject on demand, no library (the canon presets' rung); 'ordinary' "
             "(default) draws any legal library subject; 'rich' requires double counterpoint "
             "at the tenth AND twelfth; 'tour_de_force' requires that AND a viable stretto "
             "(the prize); 'grail' requires tenth- and twelfth-invertibility AND self- and "
             "mirror-stretto (the duetto's rung). Overrides the genre YAML `intricacy:`. Inert "
             "beside --subject (a pin names one exact row). Inline only (a brief file states "
             "the piece in full, so set `intricacy:` in the YAML instead).",
    )
    parser.add_argument(
        "--realizer", choices=("legacy", "vm"), default=None,
        help="the body engine of the device_schedule and prelude_arch Forms: 'vm' = the "
             "mined-grammar realizer (src/realizer/), the only engine they compose under since "
             "the budget figure engine was excised (T10); the default 'legacy' is refused there. "
             "Overrides the genre YAML `realizer:`.",
    )
    parser.add_argument(
        "--consort", default=None, metavar="NAME",
        help="who plays what: a data/consorts/<NAME>.yaml binding (harpsichord, organ, "
             "recorder_duo, ...), overriding the genre YAML `consort:`. It is the retired "
             "`instrumentation:` key's successor and feeds the scoring/compass, so it CHANGES "
             "the engraved piece (not a render-only dial) -- audition a genre on a different "
             "instrument body. Inline only, like --home-key. The humanisation follows automatically: the consort "
             "IS who plays, so the humanise INSTRUMENT is derived from it -- --humanise then "
             "only chooses the STYLE (baroque/cantabile), and no --humanise is needed at all.",
    )
    parser.add_argument("--consort-layout", help="Explicit layout from the chosen consort file.")
    parser.add_argument("--voices", type=int, choices=(1, 2, 3, 4), help="Number of musical parts.")
    parser.add_argument(
        "--tempo", type=int, default=None,
        help="override playback tempo (BPM); default uses the genre's tempo",
    )
    parser.add_argument(
        "--bars", "--total-bars", dest="bars", type=int, default=None,
        help="total bars for the bar-planned genres (default: the genre's "
             "seed-drawn length). A device_schedule genre (e.g. prelude) runs a "
             "LENGTH-TARGETED walk here, so any seed yields exactly this many bars; "
             "the other models do not walk to a target",
    )
    parser.add_argument(
        "--workers", type=int, default=0,
        help="parallel compose workers (0 = one per seed, capped at cpu count)",
    )
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument("--variant", help="named genre variant (default: standard)")
    variant.add_argument("--list-variants", action="store_true", help="list variants for --genre")
    parser.add_argument("--ornament", choices=("plain", "moderate", "ornate"),
                        help="optional ornamentation per phrase (overrides the brief)")
    add_render_publish_args(parser)   # the render/publish/notation flags (M008 split)
    return parser


def _write_dashboard(*, results: list[_SeedResult], out: Path | None) -> None:
    dashboard: list[str] = [
        "seed  bars  notes  errors  warns  smooth  stepw0  stepw1  "
        "mean_iv  harm_q  key_corr",
    ]
    for r in results:
        dashboard.append(r.row)
        if r.ok:
            _logger.info(
                "seed %d: %d bars, %d notes, %d error(s), %d warning(s) -> %s",
                r.seed, r.bars, r.notes, r.errors, r.warnings, r.note_path,
            )
        else:
            _logger.warning("seed %d: %s", r.seed, r.row)
    summary: str = "\n".join(dashboard) + "\n"
    print(summary, file=sys.stdout)   # deliberate CLI stdout (L016-exempt)
    if out is not None:
        # Every seed may have FAILED (e.g. an infeasible length), in which case no
        # piece was written and the out dir does not exist yet. The batch summary
        # records the failed rows, so write it regardless -- otherwise the missing
        # dir raises FileNotFoundError here and MASKS the real per-seed message.
        out.mkdir(parents=True, exist_ok=True)
        (out / "batch_summary.txt").write_text(summary, encoding="ascii")

def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()
    if args.list_variants:
        if args.genre is None or args.brief is not None or args.occasion is not None:
            parser.error("--list-variants requires --genre without a brief or --occasion")
        print("\n".join(describe_genre_variants(preset=args.genre, genres_dir=GENRES_DIR)))
        return 0
    # Mode-dependent annotate default: ON for a plain compose (self-describing),
    # OFF for --publish (clean urtext). Resolve the tri-state flag once, up front,
    # so the batch and publish paths both see a concrete bool (operator 2026-07-21).
    args.annotate = _resolve_annotate(annotate=args.annotate, publish=args.publish)
    humanise: str | None = None if args.mechanical else args.humanise

    brief_dict: dict = brief_dict_from_args(args)

    if args.metre is not None:
        brief_dict["metre"] = list(args.metre)

    seeds: list[int] = args.seed if args.seed else [int(brief_dict.get("seed", 42))]

    # An assembly occasion (suite / partita) is a container of movements, not a
    # single piece: route it to the suite composer (genre_taxonomy.md Phase 5). The
    # vector resolver reports the Form; a `--publish` suite is out of scope for now.
    vectors = resolve_vectors(
        brief={**brief_dict, "seed": seeds[0]}, genres_dir=GENRES_DIR,
    )
    # SHELVED genres stop HERE, at the session's hands (operator 2026-09-21: *"dances keep being a
    # nuisance. find a way to shelve the genres we're not working on"*). This is the CLI every
    # runbook recipe, sweep and confirming compose goes through, and the guard reads the RESOLVED
    # preset, so `--genre bourree` and a bare `--occasion bourree` are caught alike. Why it is not
    # in the engine is stated where the guard is defined.
    assert_not_shelved(preset=vectors.preset)
    assert_render_request(
        render=args.render, publish=args.publish, mechanical=args.mechanical,
    )
    assert_video_request(video=args.video is True, publish=args.publish)
    if vectors.form == "assembly":
        assert args.out is not None or not args.render, "An assembly render needs --out."
        assert "metre" not in brief_dict and "duration_seconds" not in brief_dict, (
            "an assembly has movement-specific metres and durations; compose an individual movement")
        assert not args.publish, (
            "--publish is not yet supported for an assembly (suite/partita) here; "
            "compose the movements without --publish (a capriccio work publishes through "
            "tools/capriccio_fugue.py --publish, runbook section 4)"
        )
        return _run_assembly(
            occasion=vectors.occasion, brief_dict=brief_dict, seeds=seeds,
            args=args, humanise=humanise,
        )

    if args.publish:
        return _run_publish(brief_dict=brief_dict, seeds=seeds, args=args)
    # A batch of more than one worker holds the machine lock for its pool (compose_run.run_batch_held).
    results: list[_SeedResult] = run_batch_held(
        brief_dict=brief_dict, seeds=seeds, args=args, humanise=humanise,
    )

    _write_dashboard(results=results, out=args.out)
    # After the summary is on disk, so a render that throws still leaves the dashboard behind.
    if args.render:
        render_batch(results=results, reverb=args.reverb)
    return batch_exit_code(results)


if __name__ == "__main__":
    sys.exit(main())
