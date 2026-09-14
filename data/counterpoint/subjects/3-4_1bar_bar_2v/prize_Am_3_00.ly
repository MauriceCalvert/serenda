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

\header { title = "Double counterpoint on prize_Am_3_00" subtitle = "invertible at 8ve / 10th / 12th, direct + mirror stretto" tagline = ##f }

\score {
  \new PianoStaff <<
    \new Staff = "top" {
      \clef treble \key a \minor \time 4/4
      \override Score.RehearsalMark.self-alignment-X = #LEFT
      \override Score.RehearsalMark.direction = #UP
      \override Score.NonMusicalPaperColumn.line-break-permission = ##f
      \mark \markup \left-column { \line { \bold "1. Subject" } } e''8 g''16 c''16 f''8 e''16 d''16~ d''16 r8 r16 r4 \bar "||"
      \mark \markup \left-column { \line { \bold "2. Countersubject" } } r1 \bar "||"
      \mark \markup \left-column { \line { \bold "3. Upright" } \vspace #0.35 \line { \italic \fontsize #-1 "S over CS" } } e''8 g''16 c''16 f''8 e''16 d''16~ d''16 r8 r16 r4 \bar "||" \break
      \mark \markup \left-column { \line { \bold "4. Invertible at the 8ve" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } c''16 d''8 e''16~ e''16 f''16 g''16 a''16~ a''8. r16 r4 \bar "||"
      \mark \markup \left-column { \line { \bold "5. Invertible at the 10th" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } e'16 f'8 g'16~ g'16 a'16 b'16 c''16~ c''8. r16 r4 \bar "||"
      \mark \markup \left-column { \line { \bold "6. Invertible at the 12th" } \vspace #0.35 \line { \italic \fontsize #-1 "CS over S" } } g'16 a'8 b'16~ b'16 c''16 d''16 e''16~ e''8. r16 r4 \bar "||" \break
      \mark \markup \left-column { \line { \bold "7. Direct stretto" } \vspace #0.35 \line { \italic \fontsize #-1 "S vs delayed S  (1/8)" } } e''8 g''16 c''16 f''8 e''16 d''16~ d''16 c''16 r8 r4 \bar "||"
      \mark \markup \left-column { \line { \bold "8. Direct stretto" } \vspace #0.35 \line { \italic \fontsize #-1 "S vs delayed S  (3/16)" } } e''8 g''16 c''16 f''8 e''16 d''16~ d''16 c''16 d''16 r16 r4 \bar "||"
      \mark \markup \left-column { \line { \bold "9. Mirror stretto" } \vspace #0.35 \line { \italic \fontsize #-1 "S vs its inversion  (1/8)" } } r8 e''8 c''16 g''16 d''8 e''16 f''8 r16 r4 \bar "||"
      \mark \markup \left-column { \line { \bold "10. Mirror stretto" } \vspace #0.35 \line { \italic \fontsize #-1 "S vs its inversion  (3/16)" } } r8 r16 e''16~ e''16 c''16 g''16 d''16~ d''16 e''16 f''8 r4 \bar "||" \break
      \mark \markup \left-column { \line { \bold "11. Subject inverted" } \vspace #0.35 \line { \italic \fontsize #-1 "the theme upside-down" } } e''8 c''16 g''16 d''8 e''16 f''16~ f''16 r8 r16 r4 \bar "|."
    }
    \new Staff = "bottom" { \clef bass \key a \minor \time 4/4
      r1 \bar "||"
      c16 d8 e16~ e16 f16 g16 a16~ a8. r16 r4 \bar "||"
      c16 d8 e16~ e16 f16 g16 a16~ a8. r16 r4 \bar "||"
      e8 g16 c16 f8 e16 d16~ d16 r8 r16 r4 \bar "||"
      e8 g16 c16 f8 e16 d16~ d16 r8 r16 r4 \bar "||"
      e8 g16 c16 f8 e16 d16~ d16 r8 r16 r4 \bar "||"
      r8 e8 g16 c16 f8 e16 d8 r16 r4 \bar "||"
      r8 r16 e16~ e16 g16 c16 f16~ f16 e16 d8 r4 \bar "||"
      e8 g16 c16 f8 e16 d16~ d16 c16 r8 r4 \bar "||"
      e8 g16 c16 f8 e16 d16~ d16 c16 d16 r16 r4 \bar "||"
      r1 \bar "|."
    }
  >>
  \layout { ragged-last = ##t
    \context { \Score \override BarNumber.stencil = ##f } }
}
