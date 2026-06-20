"""
usage:
    svg: str = render_svg(notes,scale=50)
    view, app = show_svg(svg,scale=50,wait=False)
    view.close()
"""
import re
import sys
import threading
import time
from dataclasses import dataclass
from itertools import count
from typing import Optional, Tuple
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtWidgets import QApplication
from verovio import toolkit
from source.datalayer.db import open_database
from source.datalayer.note import Note
from source.datalayer.piece import Piece
from source.utility.midinotename import midi_to_note, midi_to_octave
from source.utility.midiwriter import MidiWriter
from source.utility.notelength import NoteLength, note_length
from source.utility.pitchclass import pitch_class
from source.utility.midiplayer import MidiPlayer
_app: QApplication | None = None
MAX_NOTES: int = 50

class ScoreView(QWebEngineView):

    def __init__(self, midi_player: MidiPlayer):
        super().__init__()
        self.midi_player: MidiPlayer = midi_player

    def closeEvent(self, event):
        self.midi_player.stop()
        super().closeEvent(event)

@dataclass
class Playing:
    display_score: 'DisplayScore'
    midi_player: MidiPlayer

    def stop(self):
        self.midi_player.stop()
        self.display_score.view.close()
        if self.display_score.app:
            self.display_score.app.quit()

def play_score(
        piece: Piece,
        scale: int = 50,
        title: str = ""
) -> Playing:
    display_score: DisplayScore = DisplayScore(piece, scale, title)
    midi_player: MidiPlayer = MidiPlayer(piece, max_notes=MAX_NOTES)
    display_score.set_midi_player(midi_player)
    playing: Playing = Playing(display_score, midi_player)
    midi_player.play(wait=False)
    display_score.show_score()
    return playing

class DisplayScore:

    def __init__(
            self,
            piece: Piece,
            scale: int = 50,
            title: str = ""):
        self.piece: Piece = piece
        self.notes: list[Note] = piece.notes()
        self.scale: int = scale
        self.title: str = title
        self.view: QWebEngineView
        self.app: Optional[QApplication] = None
        notes: list[Note] = piece.notes()
        if len(self.notes) > MAX_NOTES:
            print(f"DisplayScore: Truncating to {MAX_NOTES} notes")
            self.notes = notes[:MAX_NOTES]
        self.svg: str = self._render_svg()
        global _app
        if _app is None:
            _app = QApplication.instance()
            if _app is None:
                _app = QApplication(sys.argv)
        self.app = _app
        self.midi_player: Optional[MidiPlayer] = None

    def set_midi_player(self, midi_player: MidiPlayer):
        self.midi_player = midi_player
        self.view = ScoreView(midi_player)
        html: str = f"<html><body>{self.svg}</body></html>"
        self.view.setHtml(html)
        self.view.setWindowTitle(self.title)
        w, h = self._extract_viewbox_dimensions(self.svg)
        w, h = w * 0.1 * self.scale / 100, h * 0.1 * self.scale / 100
        self.view.resize(int(w) + 20, int(h) + 20)

    def show_score(self):
        self.view.show()
        _app.exec_()

    def _extract_viewbox_dimensions(self, svg: str) -> tuple[int, int]:
        match = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
        if not match:
            return 1000, 500
        w, h = map(int, match.groups())
        return w, h

    def _render_svg(self) -> str:
        mei_template = """
            <?xml version="1.0" encoding="UTF-8"?>
            <mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.1">
            <meiHead>
            </meiHead>
              <music>
                <body>
                  <mdiv>
                    <score>
                        <scoreDef>
                          <staffGrp>
                            <staffDef n="1" lines="5" meter.count="4" meter.unit="4" key.sig="0" clef.shape="G" clef.line="2"/>
                          </staffGrp>
                        </scoreDef>
                      <section>
                        <measure n="1">
                          <staff n="1">
                            <layer n="1">
                              {}
                            </layer>
                          </staff>
                          {}
                        </measure>
                      </section>
                    </score>
                  </mdiv>
                </body>
              </music>
            </mei>
        """
        note_elements = []
        tie_elements = []
        bar_duration = 1.0
        flattened: list[Note] = []
        prev_note: Note = None
        note_counter = count(1)

        def add_note(note: Note):
            note.xml_id = next(note_counter)
            flattened.append(note)

        def add_element(note: Note | None, element: str):
            note_elements.append(element)
        for note in self.notes:
            note.is_rest = False
            note.tied = None
            if not note.Length:
                nl = note_length(note.Duration)
                note.Length = nl.duration
            if prev_note:
                prev_end = prev_note.Offset + prev_note.Length
                if prev_end < note.Offset:
                    rest: Note = prev_note.clone()
                    rest.is_rest = True
                    rest.Offset = prev_end
                    rest.Length = note.Offset - prev_end
                    add_note(rest)
            note_end = note.Offset + note.Length - 1e-6
            if int(note.Offset) != int(note_end):
                clone: Note = note.clone()
                clone.is_rest = False
                clone.tied = None
                add_note(clone)
                split: Note = note.clone()
                split.is_rest = False
                split.Length = bar_duration - note.Length
                clone.Length -= split.Length
                split.Offset += note.Length
                split.tied = clone.xml_id
                add_note(split)
                prev_note = split
            else:
                add_note(note)
            prev_note = note
        bar_offset: float = 0.0
        bar: int = 1
        for note in flattened:
            note_name: str = pitch_class(midi_to_note(note.midiNote), "flat")
            nl: NoteLength = note_length(note.Length)
            dotted: str = f' dots="{nl.dots}"' if nl.dots else ''
            if note.is_rest:
                add_element(note,
                            f'<rest xml:id="{note.xml_id}" dur="{nl.dur}"{dotted}{nl.tuplet}/>')
            else:
                pitch = note_name[0].lower()
                octave = midi_to_octave(note.midiNote)
                accidental = ""
                if len(note_name) == 2:
                    glyph = note_name[1]
                    accidental = ' accid="f"' if glyph == 'b' else ' accid="s"'
                add_element(note,
                            f'<note xml:id="{note.xml_id}" pname="{pitch}" oct="{octave}" '
                            f'dur="{nl.dur}"{accidental}{dotted}{nl.tuplet}/>')
                if note.tied:
                    tie_elements.append(f'<tie startid="#{note.tied}" endid="#{note.xml_id}"/>')
            bar_offset += note.Length
            if bar_offset >= bar_duration:
                add_element(None, '<barLine/>')
                bar += 1
                bar_offset = 0.0
        tie_section = "\n".join(tie_elements) if tie_elements else ""
        mei_data = mei_template.format(
            "\n".join(note_elements),
            tie_section
        )
        tk = toolkit()
        tk.setOptions({
            "scale": self.scale,
            "adjustPageHeight": True,
            "adjustPageWidth": True,
            "pageHeight": 100,
            "pageWidth": 100,
            "breaks": "none",
            "footer": "none"
        })
        tk.loadData(mei_data)
        result = tk.renderToSVG()
        return result

if __name__ == '__main__':
    open_database('pc', 'mozart')
    piece: Piece = Piece.get_by_id(9)
    playing: Playing = play_score(piece)
    mw: MidiWriter = MidiWriter()
    mw.write_notes("piece9",piece.notes())
    # time.sleep(2)
    # playing.stop()
