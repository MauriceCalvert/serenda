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

\header { title = "Double counterpoint on import_scarborough8_00" subtitle = "invertible at 8ve / 10th / 12th, direct + mirror stretto" tagline = ##f }

\score {
  \new PianoStaff <<
    \new Staff = "top" {
      \clef treble \key a \minor \time 3/4
      \override Score.RehearsalMark.self-alignment-X = #LEFT
      \override Score.RehearsalMark.direction = #UP
      \override Score.NonMusicalPaperColumn.line-break-permission = ##f
      \mark \markup \left-column { \line { \bold "1. Subject" } } a'2 a'4 |
      e''2 e''4 |
      b'4~ b'8 c''8 b'4 |
      a'2.~ |
      a'4 e''4 gis''4 |
      a''2 gis''4 |
      e''4 f''4 d''4 |
      e''2. \bar "||"
      \mark \markup \left-column { \line { \bold "2. Countersubject" } } r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. \bar "||"
      \mark \markup \left-column { \line { \bold "3. Upright" } \vspace #0.35 \line { \italic \fontsize #-1 "S over CS" } } a'2 a'4 |
      e''2 e''4 |
      b'4~ b'8 c''8 b'4 |
      a'2.~ |
      a'4 e''4 gis''4 |
      a''2 gis''4 |
      e''4 f''4 d''4 |
      e''2. \bar "||" \break
      \mark \markup \left-column { \line { \bold "4. Invertible at the 8ve" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } c''16 b'16 c''16 d''16 e''16 f''16 e''16 f''16 f''8 c''8 |
      d''16 c''16 d''16 e''16 c''8 b'16 c''16 b'16 c''16 d''8~ |
      d''8 e''8 d''16 c''16 b'16 a'16 b'4 |
      c''8 d''16 e''16 f''16 g''16 f''16 e''16~ e''8 e''16 d''16 |
      c''8 f''8 g''16 f''16 g''16 f''16 e''4 |
      f''8 a''8 g''16 f''16 e''16 d''16 e''16 d''16 c''16 d''16 |
      e''16 f''16 e''16 f''16 e''16 d''16 c''8 d''4 |
      c''2. \bar "||" \break
      \mark \markup \left-column { \line { \bold "5. Subject inverted" } \vspace #0.35 \line { \italic \fontsize #-1 "the theme upside-down" } } a''2 a''4 |
      d''2 d''4 |
      g''4~ g''8 fis''8 gis''4 |
      a''2.~ |
      a''4 d''4 b'4 |
      a'2 b'4 |
      d''4 c''4 e''4 |
      d''2. \bar "|."
    }
    \new Staff = "bottom" { \clef bass \key a \minor \time 3/4
      r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. \bar "||"
      c16 b,16 c16 d16 e16 f16 e16 f16 f8 c8 |
      d16 c16 d16 e16 c8 b,16 c16 b,16 c16 d8~ |
      d8 e8 d16 c16 b,16 a,16 b,4 |
      c8 d16 e16 f16 g16 f16 e16~ e8 e16 d16 |
      c8 f8 g16 f16 g16 f16 e4 |
      f8 a8 g16 f16 e16 d16 e16 d16 c16 d16 |
      e16 f16 e16 f16 e16 d16 c8 d4 |
      c2. \bar "||"
      c16 b,16 c16 d16 e16 f16 e16 f16 f8 c8 |
      d16 c16 d16 e16 c8 b,16 c16 b,16 c16 d8~ |
      d8 e8 d16 c16 b,16 a,16 b,4 |
      c8 d16 e16 f16 g16 f16 e16~ e8 e16 d16 |
      c8 f8 g16 f16 g16 f16 e4 |
      f8 a8 g16 f16 e16 d16 e16 d16 c16 d16 |
      e16 f16 e16 f16 e16 d16 c8 d4 |
      c2. \bar "||"
      a,2 a,4 |
      e2 e4 |
      b,4~ b,8 c8 b,4 |
      a,2.~ |
      a,4 e4 gis4 |
      a2 gis4 |
      e4 f4 d4 |
      e2. \bar "||"
      r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. |
      r2. \bar "|."
    }
  >>
  \layout { ragged-last = ##t
    \context { \Score \override BarNumber.stencil = ##f } }
}
