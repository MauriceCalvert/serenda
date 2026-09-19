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

\header { title = "Double counterpoint on import_scarborough_00" subtitle = "invertible at 8ve / 10th / 12th, direct + mirror stretto" tagline = ##f }

\score {
  \new PianoStaff <<
    \new Staff = "top" {
      \clef treble \key a \minor \time 4/4
      \override Score.RehearsalMark.self-alignment-X = #LEFT
      \override Score.RehearsalMark.direction = #UP
      \override Score.NonMusicalPaperColumn.line-break-permission = ##f
      \mark \markup \left-column { \line { \bold "1. Subject" } } a'4 e''4 b'8 c''8 b'8 a'8 \bar "||"
      \mark \markup \left-column { \line { \bold "2. Countersubject" } } r1 \bar "||"
      \mark \markup \left-column { \line { \bold "3. Upright" } \vspace #0.35 \line { \italic \fontsize #-1 "S over CS" } } a'4 e''4 b'8 c''8 b'8 a'8 \bar "||" \break
      \mark \markup \left-column { \line { \bold "4. Invertible at the 8ve" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } f'16 fis'8.~ fis'16 gis'16 c''16 gis'16~ gis'16 g'16 f'16 e'16~ e'16 d'8 c'16 \bar "||"
      \mark \markup \left-column { \line { \bold "5. Invertible at the 10th" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } a'16 a'8.~ a'16 b'16 e''16 b'16~ b'16 b'16 a'16 g'16~ g'16 f'8 e'16 \bar "||"
      \mark \markup \left-column { \line { \bold "6. Invertible at the 12th" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } c''16 c''8.~ c''16 d''16 gis''16 d''16~ d''16 d''16 c''16 b'16~ b'16 a'8 gis'16 \bar "||" \break
      \mark \markup \left-column { \line { \bold "7. Mirror stretto" } \vspace #0.35 \line { \italic \fontsize #-1 "S vs its inversion  (1/4)" } } a'4 e''4 b'8 c''8 b'8 a'8 |
      r1 \bar "||" \break
      \mark \markup \left-column { \line { \bold "8. Subject inverted" } \vspace #0.35 \line { \italic \fontsize #-1 "the theme upside-down" } } a'4 d'4 g'8 fis'8 gis'8 a'8 \bar "|."
    }
    \new Staff = "bottom" { \clef bass \key a \minor \time 4/4
      r1 \bar "||"
      f16 fis8.~ fis16 gis16 c'16 gis16~ gis16 g16 f16 e16~ e16 d8 c16 \bar "||"
      f16 fis8.~ fis16 gis16 c'16 gis16~ gis16 g16 f16 e16~ e16 d8 c16 \bar "||"
      a,4 e4 b,8 c8 b,8 a,8 \bar "||"
      a,4 e4 b,8 c8 b,8 a,8 \bar "||"
      a,4 e4 b,8 c8 b,8 a,8 \bar "||"
      r4 a4 d4 g8 fis8 |
      gis8 a8 r4 r2 \bar "||"
      r1 \bar "|."
    }
  >>
  \layout { ragged-last = ##t
    \context { \Score \override BarNumber.stencil = ##f } }
}
