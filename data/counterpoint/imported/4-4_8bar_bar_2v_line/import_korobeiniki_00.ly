\version "2.24.0"
#(set-global-staff-size 15)

\paper {
  #(define fonts
    (set-global-fonts #:roman "TeX Gyre Heros" #:sans "TeX Gyre Heros"
     #:typewriter "TeX Gyre Heros" #:factor (/ staff-height pt 20)))
  system-system-spacing.basic-distance = #26
  system-system-spacing.padding = #6
  markup-system-spacing.basic-distance = #24
  markup-system-spacing.padding = #6
  top-markup-spacing.basic-distance = #14
}

\header { title = "Double counterpoint on import_korobeiniki_00" subtitle = "invertible at 8ve / 10th / 12th, direct + mirror stretto" tagline = ##f }

\score {
  \new PianoStaff <<
    \new Staff = "top" {
      \clef treble \key a \minor \time 4/4
      \override Score.RehearsalMark.self-alignment-X = #LEFT
      \override Score.RehearsalMark.direction = #UP
      \override Score.NonMusicalPaperColumn.line-break-permission = ##f
      \mark \markup \left-column { \line { \bold "1. Subject" } } e''4 b'8 c''8 d''4 c''8 b'8 |
      a'4 a'8 c''8 e''4 d''8 c''8 |
      b'4~ b'8 c''8 d''4 e''4 |
      c''4 a'4 a'2 |
      d''4~ d''8 f''8 a''4 g''8 f''8 |
      e''4~ e''8 c''8 e''4 d''8 c''8 |
      b'4 b'8 c''8 d''4 e''4 |
      c''4 a'4 a'2 \bar "||"
      \mark \markup \left-column { \line { \bold "2. Countersubject" } } r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 \bar "||"
      \mark \markup \left-column { \line { \bold "3. Upright" } \vspace #0.35 \line { \italic \fontsize #-1 "S over CS" } } e''4 b'8 c''8 d''4 c''8 b'8 |
      a'4 a'8 c''8 e''4 d''8 c''8 |
      b'4~ b'8 c''8 d''4 e''4 |
      c''4 a'4 a'2 |
      d''4~ d''8 f''8 a''4 g''8 f''8 |
      e''4~ e''8 c''8 e''4 d''8 c''8 |
      b'4 b'8 c''8 d''4 e''4 |
      c''4 a'4 a'2 \bar "||" \break
      \mark \markup \left-column { \line { \bold "4. Invertible at the 8ve" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } d''8 c''8 b'4 c''4 c''16 e''16 g''8~ |
      g''16 f''16 c''16 a'16 b'4 c''16 b'16 c''8~ c''8 b'8 |
      c''4 b'8 a'8 b'4~ b'8 c''16 e''16 |
      a'16 e''16 c''16 b'16 c''8 d''8 c''4 b'16 a'16 c''16 b'16 |
      b'16 d''16 e''16 f''16 g''8 f''8 g''16 f''16 e''8~ e''8 f''8 |
      g''4 fis''4 gis''16 a''16 g''16 fis''16 gis''16 a''16 b''16 a''16~ |
      a''16 g''16 f''16 g''16~ g''8 f''8 e''4~ e''16 d''16 e''16 c'''16 |
      a''4 f''8 c''8 f''2 \bar "||"
      \mark \markup \left-column { \line { \bold "5. Invertible at the 12th" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } a'8 g'8 fis'4 gis'4 gis'16 b'16 d''8~ |
      d''16 c''16 gis'16 e'16 f'4 g'16 f'16 g'8~ g'8 f'8 |
      g'4 f'8 e'8 fis'4~ fis'8 gis'16 b'16 |
      e'16 b'16 g'16 fis'16 gis'8 a'8 g'4 f'16 e'16 g'16 f'16 |
      f'16 a'16 b'16 c''16 d''8 c''8 d''16 c''16 b'8~ b'8 c''8 |
      d''4 c''4 d''16 e''16 d''16 c''16 d''16 e''16 f''16 e''16~ |
      e''16 d''16 c''16 d''16~ d''8 c''8 b'4~ b'16 a'16 b'16 gis''16 |
      e''4 c''8 gis'8 c''2 \bar "||" \break
      \mark \markup \left-column { \line { \bold "6. Subject inverted" } \vspace #0.35 \line { \italic \fontsize #-1 "the theme upside-down" } } e'4 a'8 g'8 fis'4 gis'8 a'8 |
      b'4 b'8 gis'8 e'4 fis'8 gis'8 |
      a'4~ a'8 g'8 f'4 e'4 |
      gis'4 b'4 b'2 |
      f'4~ f'8 d'8 b4 c'8 d'8 |
      e'4~ e'8 gis'8 e'4 fis'8 gis'8 |
      a'4 a'8 g'8 f'4 e'4 |
      gis'4 b'4 b'2 \bar "|."
    }
    \new Staff = "bottom" { \clef bass \key a \minor \time 4/4
      r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 \bar "||"
      d8 c8 b,4 c4 c16 e16 g8~ |
      g16 f16 c16 a,16 b,4 c16 b,16 c8~ c8 b,8 |
      c4 b,8 a,8 b,4~ b,8 c16 e16 |
      a,16 e16 c16 b,16 c8 d8 c4 b,16 a,16 c16 b,16 |
      b,16 d16 e16 f16 g8 f8 g16 f16 e8~ e8 f8 |
      g4 fis4 gis16 a16 g16 fis16 gis16 a16 b16 a16~ |
      a16 g16 f16 g16~ g8 f8 e4~ e16 d16 e16 c'16 |
      a4 f8 c8 f2 \bar "||"
      d8 c8 b,4 c4 c16 e16 g8~ |
      g16 f16 c16 a,16 b,4 c16 b,16 c8~ c8 b,8 |
      c4 b,8 a,8 b,4~ b,8 c16 e16 |
      a,16 e16 c16 b,16 c8 d8 c4 b,16 a,16 c16 b,16 |
      b,16 d16 e16 f16 g8 f8 g16 f16 e8~ e8 f8 |
      g4 fis4 gis16 a16 g16 fis16 gis16 a16 b16 a16~ |
      a16 g16 f16 g16~ g8 f8 e4~ e16 d16 e16 c'16 |
      a4 f8 c8 f2 \bar "||"
      e4 b,8 c8 d4 c8 b,8 |
      a,4 a,8 c8 e4 d8 c8 |
      b,4~ b,8 c8 d4 e4 |
      c4 a,4 a,2 |
      d4~ d8 f8 a4 g8 f8 |
      e4~ e8 c8 e4 d8 c8 |
      b,4 b,8 c8 d4 e4 |
      c4 a,4 a,2 \bar "||"
      e4 b,8 c8 d4 c8 b,8 |
      a,4 a,8 c8 e4 d8 c8 |
      b,4~ b,8 c8 d4 e4 |
      c4 a,4 a,2 |
      d4~ d8 f8 a4 g8 f8 |
      e4~ e8 c8 e4 d8 c8 |
      b,4 b,8 c8 d4 e4 |
      c4 a,4 a,2 \bar "||"
      r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 |
      r1 \bar "|."
    }
  >>
  \layout { ragged-last = ##t
    \context { \Score \override BarNumber.stencil = ##f } }
}
