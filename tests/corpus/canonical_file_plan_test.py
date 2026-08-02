"""E17's pure half: what one file becomes, and every rule that refuses it.

`plan_file` is the whole judgement of the merged load pass, so it is where the ENT
section 4 gates are falsifiable without a database -- which is the point of splitting it
from the writer, since the merged pass has no intermediate state to inspect (A008).

Each refusal below ships with the fixture it must reject (E008): a validator that has
never failed proves nothing.
"""
from __future__ import annotations

import os

from corpus.tools.canonical.canonical_constants import (FILE_MULTI_WORK,
                                                        FILE_UNIDENTIFIED,
                                                        FILE_UNPOSITIONED)
from corpus.tools.canonical.catalogue_parse import CatalogueMovement
from corpus.tools.canonical.file_plan import FilePlan, FileReject, plan_file
from corpus.tools.canonical.load_pass import _shift_groups
from corpus.tools.canonical.instrument_map import load_instrument_map
from corpus.tools.canonical.midi_load.load_rows import ChunkRows, NoteRow, SourceParse
from corpus.tools.canonical.source_names import parse_source_name
from corpus.tools.canonical.source_rules_load import load_movement_rules

_PKG = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "..", "src", "corpus", "tools", "canonical"))
_RULES = load_movement_rules(os.path.join(_PKG, "movement_rules.yaml"))
_INSTRUMENTS = load_instrument_map(os.path.join(_PKG, "gm_instruments.yaml"))


def _note(track: int, channel: int, tick: int) -> NoteRow:
    return NoteRow(number=track, midi_note=60, channel=channel, velocity=64,
                   onset_tick=tick, release_tick=tick + 48, junk_reason=None,
                   release_doubt=None)


def _parse(path: str, notes: tuple[NoteRow, ...], *, name: str = "") -> SourceParse:
    chunk = ChunkRows(number=0, name=name, junk_reason=None, end_tick=4096,
                      notes=notes, tempos=(), time_sigs=(), key_sigs=(), events=())
    return SourceParse(path=path, sha256="0" * 64, ppq=480, midi_format=1,
                       chunks=(chunk,))


def _plan(path: str, *, notes=None, work_id: int | None = 1, records=None,
          name: str = "", ordinal_shift: int = 0, work_genre: str | None = None):
    parsed = parse_source_name(path, rules=_RULES)
    return plan_file(parse=_parse(path, notes or (_note(0, 0, 0),), name=name),
                     name=parsed, work_id=work_id,
                     catalog_number=parsed.number + parsed.letter, rules=_RULES,
                     instruments=_INSTRUMENTS, catalogue_movements=records or {},
                     source_family="named", ordinal_shift=ordinal_shift,
                     work_genre=work_genre)


def check_an_anthology_is_refused_and_the_span_is_named() -> None:
    """E4 is a loader POLICY, not an observation. The two anthologies in this corpus are
    the WTC Book 1 and the 3-part Sinfonias, and refusing them costs nothing because
    every constituent work is already encoded individually -- but the refusal has to say
    WHICH works, or it reads as "we could not tell what this is"."""
    reject = _plan("Well_tempered Clavier, Book 1, BWV846-869.mid", work_id=None)
    assert isinstance(reject, FileReject)
    assert reject.kind == FILE_MULTI_WORK
    assert "BWV846-869" in reject.detail


def check_a_sub_movement_letter_is_refused_rather_than_given_ordinal_one() -> None:
    """REJECT, and the reason this gate exists. POP D3 rules sub-movement letters
    residue; under the old model they hid in the unsegmented report, which E10 abolished.
    Left alone they take ordinal 1, and then the catalogue titles four different English
    Suite movements 'Prelude' -- finding 0217's disease with a different vector."""
    reject = _plan("English Suite No.2 in A_BWV807 - 4a.Sarabande.mid")
    assert isinstance(reject, FileReject)
    assert reject.kind == FILE_UNPOSITIONED
    assert "4a" in reject.detail


def check_a_lettered_run_is_a_sub_movement_position_too() -> None:
    """REJECT, #0254: the St John Passion's turba complexes are written as '16abcde' and
    '21abcdef' -- five and six sub-movements in one file. `\\d+[a-z]\\b` cannot see them
    (the boundary fails between 'a' and 'b'), so both landed at ordinal 1.

    The pattern's second alternative is anchored to the segment's END rather than written
    `\\d+[a-z]+\\b`, because the loose form also matches ordinal words like '1er Menuet'
    and would refuse real music. Measured over every source path in the corpus, the tight
    form newly refuses exactly these two files."""
    for stem in ("16abcde", "21abcdef"):
        reject = _plan(f"Passion According to St. John_BWV245 - Part 2 - {stem}.mid")
        assert isinstance(reject, FileReject), stem
        assert reject.kind == FILE_UNPOSITIONED
        assert stem in reject.detail


def check_a_word_ordinal_is_not_read_as_a_sub_movement_letter() -> None:
    """MUST NOT REJECT -- the guard that stops the rule above eating real music. '1er
    Menuet' begins with a digit and letters and is a movement heading, not a position."""
    plan = _plan("Suite in G_BWV822 - 1er Menuet.mid")
    assert isinstance(plan, FilePlan)


def check_a_filename_naming_two_movements_is_refused() -> None:
    """REJECT, #0254: nine files name two movements ('30.Aria ...; 31.Recitative ...').
    `descriptive_ordinal` already withheld an ordinal from them -- correctly, since they
    state TWO positions -- but the withholding was silent, so they fell through to
    'single' at ordinal 1 and made ordinal 1 a dumping ground colliding with the work's
    real first movement. Measured: all nine are non-preferred today, so refusing them
    loses no music that any consumer reads."""
    reject = _plan("Partita No.1 in Bb_BWV825 - 1.Praeludium; 6.Gigue.mid")
    assert isinstance(reject, FileReject)
    assert reject.kind == FILE_UNPOSITIONED
    assert "SEVERAL movements" in reject.detail


def check_a_single_numbered_movement_is_still_accepted() -> None:
    """MUST NOT REJECT: the guard that stops the compound rule swallowing the ordinary
    ' - N.Title' form the corpus is mostly made of."""
    plan = _plan("Partita No.1 in Bb_BWV825 - 1.Praeludium.mid")
    assert isinstance(plan, FilePlan)
    assert plan.movements[0].ordinal == 1
    assert plan.movements[0].ordinal_authority == "filename"


def check_an_unidentified_file_is_refused() -> None:
    reject = _plan("Some Piece By Somebody Else.mid", work_id=None)
    assert isinstance(reject, FileReject)
    assert reject.kind == FILE_UNIDENTIFIED


def check_a_filename_ordinal_is_the_movements_position_in_the_work() -> None:
    plan = _plan("English Suite No.2 in A_BWV807 - 6.Gigue.mid")
    assert isinstance(plan, FilePlan)
    assert [m.ordinal for m in plan.movements] == [6]
    assert plan.movements[0].ordinal_authority == "filename"


def check_the_catalogue_outranks_the_filename_for_a_title() -> None:
    """Finding 0217 in one check. The file is named 6.Gigue; BWV 807/6 is the first
    Bourree, and the filename is the only source that makes no checkable claim about
    what it names (E15)."""
    records = {6: CatalogueMovement(ordinal=6, title="Bourree I", genre="bourree",
                                    movement_key=None, scoring=None, composed=None,
                                    time_sig=None)}
    plan = _plan("English Suite No.2 in A_BWV807 - 6.Gigue.mid", records=records)
    assert isinstance(plan, FilePlan)
    assert plan.movements[0].title == "Bourree I"
    assert plan.movements[0].title_authority == "catalogue"


def check_an_unattested_ordinal_never_reaches_the_catalogue() -> None:
    """REJECT of the join that would restore 0217. A file stating no position is
    movement 1 by default -- true of a one-movement work AND of a whole-work file the
    markers could not split, which are not the same claim. So a `single` ordinal may not
    fetch a catalogue title: the guess would land on 1 and name a whole suite 'Prelude'."""
    records = {1: CatalogueMovement(ordinal=1, title="Prelude", genre="prelude",
                                    movement_key=None, scoring=None, composed=None,
                                    time_sig=None)}
    plan = _plan("bwv0781.mid", records=records)
    assert isinstance(plan, FilePlan)
    assert plan.movements[0].ordinal_authority == "single"
    assert plan.movements[0].title == "" and plan.movements[0].title_authority == "none"


def check_an_unsegmented_file_is_one_movement_not_a_reject() -> None:
    """E10: once a movement belongs to its file, a file that could not be split is a
    file with ONE movement. 239 files and 982,861 notes rejoin the corpus at no cost."""
    plan = _plan("bwv0781.mid")
    assert isinstance(plan, FilePlan)
    assert len(plan.movements) == 1
    assert plan.movements[0].ordinal == 1


def check_actuator_identity_is_the_pair_not_the_channel() -> None:
    """E6. Two tracks on ONE channel are two actuators: a channel-only rule collapses 14
    movements whose several tracks share a channel, flattening the texture."""
    notes = (_note(0, 0, 0), _note(1, 0, 0), _note(0, 1, 0))
    plan = _plan("bwv0781.mid", notes=notes)
    assert isinstance(plan, FilePlan)
    assert [a.ordinal for a in plan.movements[0].actuators] == [1, 2, 3]


# --- #0252 rule 2: work-genre inheritance for a lone, unattested movement -------------
#
# `check_an_unattested_ordinal_never_reaches_the_catalogue` above stays true and is the
# reason these are separate rules: a `single` ordinal still may not fetch a catalogue
# RECORD, because that record is about a POSITION the file never stated. The work's genre
# is not about a position -- for a work the catalogue divides into no movements, encoded
# as a file that yields one window, the work's genre and its movement's genre are the same
# fact. 230 movements carried no genre and could not be reached by any catalogue edit;
# this rule reaches 189 of them.


def check_a_lone_unattested_movement_takes_its_works_genre() -> None:
    """The NO-OP direction, and it must come first: a rule that never fires cannot be
    proven to be safe. BWV 781 is Invention 15 -- one movement, one file, no catalogue
    record set, work genre 'invention'. Pre-fix this was '' for all 230 such movements."""
    plan = _plan("bwv0781.mid", work_genre="invention")
    assert isinstance(plan, FilePlan)
    assert plan.movements[0].ordinal_authority == "single"
    assert plan.movements[0].genre == "invention"


def check_an_attested_ordinal_never_inherits_the_work_genre() -> None:
    """REJECT fixture, and the one the finding did not name -- measured, not reasoned.
    Without this gate the rule fires on 73 further movements and every one is wrong: the
    French Overture's Courante, Gavotte, Passepied, Bourree and Gigue all become
    'overture', and BWV 910-916's toccata sections all become 'toccata' -- the family the
    catalogue header deliberately left empty. A `filename` ordinal SAYS 'I am movement N
    of something', which contradicts 'the work is one movement'."""
    plan = _plan("English Suite No.2 in A_BWV807 - 6.Gigue.mid", work_genre="suite")
    assert isinstance(plan, FilePlan)
    assert plan.movements[0].ordinal_authority == "filename"
    assert plan.movements[0].genre == ""


def check_a_lone_movement_of_an_enumerated_work_does_not_inherit() -> None:
    """REJECT fixture 1 of the finding: the whole-English-Suite case. The catalogue
    enumerates BWV 807's movements, so the work genre is about the whole and this file --
    which the markers could not split -- is not one of them."""
    records = {1: CatalogueMovement(ordinal=1, title="Prelude", genre="prelude",
                                    movement_key=None, scoring=None, composed=None,
                                    time_sig=None)}
    plan = _plan("bwv0781.mid", records=records, work_genre="suite")
    assert isinstance(plan, FilePlan)
    assert plan.movements[0].genre == ""


def check_a_lone_movement_of_a_container_work_does_not_inherit() -> None:
    """REJECT fixture 2 of the finding: BWV 551 and BWV 898 are exactly this -- one
    unsegmented file holding both halves of a prelude-and-fugue, which is neither a
    prelude nor a fugue. The container set is `canonical_constants.is_work_container`, the
    same predicate the occasion layer uses, so the two cannot drift apart."""
    for genre in ("prelude-and-fugue", "suite", "cantata", "concerto"):
        plan = _plan("bwv0781.mid", work_genre=genre)
        assert isinstance(plan, FilePlan)
        assert plan.movements[0].genre == "", (
            f"a lone movement of a {genre!r} work must withhold: the genre names the "
            f"work, and this rule writes the ADDRESSABLE column")


def check_a_movement_record_still_beats_the_work_genre() -> None:
    """MUST-NOT-REJECT: where the catalogue does state this movement's genre, that wins.
    A rule that let the work genre override an authored record would silently discard the
    2026-08-02 authoring pass."""
    records = {6: CatalogueMovement(ordinal=6, title="Gigue", genre="gigue",
                                    movement_key=None, scoring=None, composed=None,
                                    time_sig=None)}
    plan = _plan("English Suite No.2 in A_BWV807 - 6.Gigue.mid", records=records,
                 work_genre="suite")
    assert isinstance(plan, FilePlan)
    assert plan.movements[0].genre == "gigue"


def check_no_instrument_row_where_the_file_named_none() -> None:
    """"Nothing was assigned" must stay distinguishable from "assigned instrument 0"
    (E9), so an actuator with no program change carries no instrument at all."""
    plan = _plan("bwv0781.mid")
    assert isinstance(plan, FilePlan)
    assert plan.movements[0].actuators[0].instrument is None


# --- ordinal rules salvaged from the retired canonical_segment_test ------------------
#
# That battery tested `segment_all`, a separate phase 2 writing tEncoding tick windows,
# which E17 merged away. Its SUBJECT here survives untouched -- both rules are live, at
# file_plan._windows and load_pass._shift_groups -- and nothing else covered them, so
# they move rather than die with their old harness.

def check_ordinal_gaps_are_legal_and_never_renumbered() -> None:
    """BWV147 exists in the sources only as movement 10 (the ordinal is IDENTITY, not sequence -- the invariant that said so was renumbered away by the entity-model rewrite, so it is named rather than cited).
    A build that renumbered it to 1 would re-key everything the day a fuller source
    landed. Under E2 the ordinal is the movement's position in the WORK, which is what
    makes the gap meaningful rather than an index to be compacted."""
    plan = _plan("bwv0147_10.mid")
    assert isinstance(plan, FilePlan)
    assert [m.ordinal for m in plan.movements] == [10]


def check_zero_suffix_shifts_the_whole_series() -> None:
    """A `_00` filename numbers from zero, so the WHOLE work shifts +1: tMovement.ordinal
    is >= 1, and shifting only the offending file would renumber it into its neighbour.

    The decision is made ACROSS the roster and before the per-file loop, because the
    merged pass sees one file at a time and this is the one judgement that is not a
    property of the file in front of it (load_pass._shift_groups)."""
    names = [parse_source_name(f"bwv0988_{n}.mid", rules=_RULES) for n in ("00", "01")]
    assert _shift_groups(names), "the _00 series did not register as a shift group"
    shifted = [_plan(n.path, ordinal_shift=1) for n in names]
    assert [p.movements[0].ordinal for p in shifted] == [1, 2]
