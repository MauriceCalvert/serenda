\version "2.24.0"
\header {
  title = "Sinfonia in C"
  composer = "Sérenda 26/09/15"
  instrument = "Bassoon, Flute_Concert, Recorder_Bass"
  tagline = ##f
}
\paper {
  ragged-right = ##f
  ragged-last = ##t
  markup-system-spacing.basic-distance = #16
  markup-system-spacing.padding = #4
  top-system-spacing.basic-distance = #16
  top-system-spacing.padding = #5
  system-system-spacing.basic-distance = #18
  system-system-spacing.padding = #3
  ragged-bottom = ##t
  #(define fonts
    (set-global-fonts
     #:roman "Optima nova LT Pro Light"
     #:factor (/ staff-height pt 20)))
  % Normal-weight titling (the stock markup sets the title bold).
  bookTitleMarkup = \markup \column {
    \fill-line { \fontsize #5 \fromproperty #'header:title }
    \vspace #0.6
    \fill-line {
      \null
      \fontsize #1.5 \fromproperty #'header:instrument
      \fromproperty #'header:composer
    }
  }
}

global = {
  \key c \major
  \time 4/4
  \tempo "Allegro" 4 = 81
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  \mark \markup \small "Mod G (V/V)"
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  \mark \markup \small "Mod Dm (V/v)"
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  \mark \markup \small "Mod C"
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  \mark \markup \small "PAC (final)"
  s1 |
  \bar "|."
}

\score {
  \new StaffGroup <<
    \new Staff = "p0" <<
      \global
      \new Voice = "p0v0" {
        \autoBeamOff \set Staff.autoAccidentals = #'() \set Staff.autoCautionaries = #'()
        \clef "treble" \stemDown g'16[ \set stemRightBeamCount = #1 e''16 b'8 d''8
        \set stemLeftBeamCount = #1 e''16 f''16] g''16[ a''16 g''16 \set stemRightBeamCount = #1
        f''16 e''8 \set stemLeftBeamCount = #1 d''16 c''16] |
        g''4 f''8 r8 \stemUp e''8[ f''8] \stemDown g''4 |
        e'''4 \stemUp d'''16[ \set stemRightBeamCount = #1 b''16 a''8] \stemDown
        b''4 b'8 r8 |
        \stemUp g'16[ \set stemRightBeamCount = #1 e''16 b'8 d''8 \set stemLeftBeamCount = #1
        e''16 f''16] g''16[ a''16 g''16 \set stemRightBeamCount = #1 f''16 e''8 \set stemLeftBeamCount = #1
        d''16 c''16] |
        d''8[ \set stemLeftBeamCount = #1 e''16 \set stemRightBeamCount = #1 f''16
        \set stemLeftBeamCount = #1 g''16 a''16 g''16 f''16] \stemDown e''8 r8 \stemUp
        d''8[ e''8] |
        b'8[ \set stemLeftBeamCount = #1 c''16 \set stemRightBeamCount = #1 d''16
        \set stemLeftBeamCount = #1 e''16 f''16 e''16 d''16] \stemDown c''4 \stemUp
        b'8[ c''8] |
        r2 \stemDown g''4 f''4 |
        \stemUp g''16[ a''16 g''16 \set stemRightBeamCount = #1 f''16 e''8 \set stemLeftBeamCount = #1
        d''16 c''16] d''8[ e''8 f''8] r8 |
        e''16[ f''16 e''16 \set stemRightBeamCount = #1 d''16 c''8 \set stemLeftBeamCount = #1
        b'16 a'16] b'8[ c''8] \stemDown d''4 |
        c'''4 \stemUp b''16[ \set stemRightBeamCount = #1 g''16 f''8] \stemDown g''8
        r8 \stemUp g'4 |
        d''8[ \set stemLeftBeamCount = #1 e''16 \set stemRightBeamCount = #1 f''16
        \set stemLeftBeamCount = #1 g''16 a''16 g''16 f''16] \stemDown d''4 \stemUp
        c''16[ \set stemRightBeamCount = #1 a'16 g'8] |
        b'16[ r16 \set stemLeftBeamCount = #1 c''16 \set stemRightBeamCount = #1
        d''16 \set stemLeftBeamCount = #1 e''16 f''16 e''16 d''16] \stemDown b'4
        \stemUp a'16[ \set stemRightBeamCount = #1 f'16 e'8] |
        e'16[ \set stemRightBeamCount = #1 c''16 g'8 b'8 \set stemLeftBeamCount = #1
        c''16 d''16] e''16[ f''16 e''16 \set stemRightBeamCount = #1 d''16 \set stemLeftBeamCount = #1
        c''16 r16 \set stemLeftBeamCount = #1 b'16 a'16] |
        d''16[ \set stemRightBeamCount = #1 b'16 a'8] \stemDown b'4 \stemUp e''16[
        f''16 g''16 \set stemRightBeamCount = #1 f''16 \set stemLeftBeamCount = #1
        e''16 d''8 c''16] |
        b'16[ \set stemRightBeamCount = #1 g'16 f'8 g'8] r8 c''16[ d''16 e''16 \set stemRightBeamCount = #1
        d''16 \set stemLeftBeamCount = #1 c''16 b'8 a'16] |
        \stemDown c'''4 b''4 \stemUp aes''!8[ b''8] \stemDown c'''4 |
        g''8 r8 f''4 \stemUp d''16[ e''16 f''16 \set stemRightBeamCount = #1 g''16
        \set stemLeftBeamCount = #1 f''16 \set stemRightBeamCount = #1 e''16 d''8]
        |
        \stemDown e''4 d''4 \stemUp b'16[ c''16 d''16 \set stemRightBeamCount = #1
        e''16 \set stemLeftBeamCount = #1 d''16 c''16 b'16] r16 |
        \stemDown f''4 \stemUp e''16[ \set stemRightBeamCount = #1 c''16 b'8] \stemDown
        c''4 \stemUp c'4 |
        \stemDown f''4 \stemUp e''16[ r16 f''8] e''16[ f''16 g''16 \set stemRightBeamCount = #1
        f''16 \set stemLeftBeamCount = #1 e''16 d''8 c''16] |
        \stemDown d''4 \stemUp c''8[ d''8] c''16[ d''16 e''16 \set stemRightBeamCount = #1
        d''16 \set stemLeftBeamCount = #1 c''16 b'8 a'16] |
        r4 a'16[ \set stemRightBeamCount = #1 f''16 c''8] e''8[ \set stemLeftBeamCount = #1
        f''16 \set stemRightBeamCount = #1 g''16 \set stemLeftBeamCount = #1 a''16
        b''16 a''16 g''16] |
        \stemDown e''4 \stemUp d''16[ \set stemRightBeamCount = #1 b'16 a'8] c''8[
        \set stemLeftBeamCount = #1 d''16 \set stemRightBeamCount = #1 e''16 \set stemLeftBeamCount = #1
        f''16 g''16 f''16 e''16] |
        \stemDown c''8 r8 \stemUp b'16[ \set stemRightBeamCount = #1 g'16 f'8] a'8[
        \set stemLeftBeamCount = #1 b'16 \set stemRightBeamCount = #1 c''16 \set stemLeftBeamCount = #1
        d''16 e''16 d''16 c''16] |
        \stemDown g''4 f''4 d''4 \stemUp c''16[ \set stemRightBeamCount = #1 a'16
        g'8] |
        r4 r4 r4 \stemDown g''4 |
        r4 \stemUp g'16[ \set stemRightBeamCount = #1 e''16 b'8] d''8[ \set stemLeftBeamCount = #1
        e''16 \set stemRightBeamCount = #1 f''16 \set stemLeftBeamCount = #1 g''16
        a''16 g''16 f''16] |
        \stemDown g''4 f''8 r8 \stemUp c''16[ \set stemRightBeamCount = #1 a'16 g'8]
        a'4 |
        \stemDown e''4 d''4 \stemUp a'16[ \set stemRightBeamCount = #1 f'16 e'8]
        f'4 |
        \stemDown c''4 b'4 c''2~ |
        c''1 |
      }
    >>
    \new Staff = "p1" <<
      \global
      \new Voice = "p1v0" {
        \autoBeamOff \set Staff.autoAccidentals = #'() \set Staff.autoCautionaries = #'()
        \clef "treble" R1 |
        \stemDown g16[ \set stemRightBeamCount = #1 e'16 b8 d'8 \set stemLeftBeamCount = #1
        e'16 f'16] g'16[ a'16 g'16 \set stemRightBeamCount = #1 f'16 e'8 \set stemLeftBeamCount = #1
        d'16 c'16] |
        \stemUp g'4 f'8 r8 \stemDown e'8[ f'8] \stemUp g'4 |
        g'4 f'4 \stemDown e'8[ f'8 g'8] r8 |
        \stemUp d'2 e'2 |
        \stemDown b'4~ b'8 r8 c''2 |
        g16[ \set stemRightBeamCount = #1 e'16 b8 d'8 \set stemLeftBeamCount = #1
        e'16 f'16] g'16[ a'16 g'16 \set stemRightBeamCount = #1 f'16 \set stemLeftBeamCount = #1
        e'16 r16 \set stemLeftBeamCount = #1 d'16 c'16] |
        \stemUp g2 d'2 |
        e'4~ e'8 r8 b2 |
        e'4 d'4 \stemDown c'8[ d'16] r16 \stemUp e'4 |
        g2 g2 |
        g4~ g8 r8 e'2 |
        e'4 d'4 \stemDown ces'!8[ d'16] r16 \stemUp e'4 |
        d'2 e'4~ e'8 r8 |
        b2 c'2 |
        \stemDown c'16[ \set stemRightBeamCount = #1 a'16 e'8 g'8 \set stemLeftBeamCount = #1
        a'16 b'16] c''16[ d''16 c''16 \set stemRightBeamCount = #1 b'16 \set stemLeftBeamCount = #1
        a'16 r16 \set stemLeftBeamCount = #1 g'16 f'16] |
        \stemUp g2 d'4~ d'8 r8 |
        a2 b2 |
        a'4 g'4 \stemDown f'16[ r16 g'8] \stemUp a'4 |
        a2 g4~ g8 r8 |
        f2 a2 |
        f4~ f4~ f4~ f8 r8 |
        a2 a2 |
        r2 d'2 |
        g4~ g8 r8 d'2 |
        \stemDown g16[ \set stemRightBeamCount = #1 e'16 b8 d'8 \set stemLeftBeamCount = #1
        e'16 f'16] g'16[ a'16 g'16 \set stemRightBeamCount = #1 f'16 e'8 \set stemLeftBeamCount = #1
        d'16 c'16] |
        R1 |
        \stemUp b2 c'2 |
        g2 f4~ f8 r8 |
        \stemDown f'16[ g'16 f'16 \set stemRightBeamCount = #1 e'16 \set stemLeftBeamCount = #1
        f'16 d'16 e'16 f'16] \stemUp e'2~ |
        e'1 |
      }
    >>
    \new Staff = "p2" <<
      \global
      \new Voice = "p2v0" {
        \autoBeamOff \set Staff.autoAccidentals = #'() \set Staff.autoCautionaries = #'()
        \clef "bass" R1 |
        R1 |
        \stemUp g,16[ \set stemRightBeamCount = #1 e16 b,8 d8 \set stemLeftBeamCount = #1
        e16 f16] g16[ a16 g16 \set stemRightBeamCount = #1 f16 \set stemLeftBeamCount = #1
        e16 r16 \set stemLeftBeamCount = #1 d16 c16] |
        \stemDown e4 \stemUp d16[ b,16 a,16] r16 b,4 b,8 r8 |
        \stemDown f4 \stemUp e8[ f8] c16[ r16 \set stemLeftBeamCount = #1 d16 \set stemRightBeamCount = #1
        e16 \set stemLeftBeamCount = #1 f16 g16 f16 e16] |
        \stemDown d4 \stemUp c8[ d16] r16 a,8[ \set stemLeftBeamCount = #1 b,16 \set stemRightBeamCount = #1
        c16 \set stemLeftBeamCount = #1 d16 e16 d16 c16] |
        \stemDown e8. r16 \stemUp d16[ \set stemRightBeamCount = #1 b,16 a,8] b,8
        r8 b,4 |
        e8[ f8 g8] r8 f16[ g16 f16 \set stemRightBeamCount = #1 e16 d8 \set stemLeftBeamCount = #1
        c16 b,16] |
        c8[ d16] r16 \stemDown e4 \stemUp d16[ e16 d16 \set stemRightBeamCount = #1
        c16 \set stemLeftBeamCount = #1 b,16 r16 \set stemLeftBeamCount = #1 a,16
        g,16] |
        e16[ \set stemRightBeamCount = #1 g,16 c8 \set stemLeftBeamCount = #1 a,16
        r16 \set stemLeftBeamCount = #1 g,16 f,16] e,16[ d16 e,16 \set stemRightBeamCount = #1
        f,16 g,8 \set stemLeftBeamCount = #1 a,16 b,16] |
        \stemDown e4 \stemUp d16[ \set stemRightBeamCount = #1 b,16 a,8] c8[ \set stemLeftBeamCount = #1
        d16 \set stemRightBeamCount = #1 e16 \set stemLeftBeamCount = #1 f16 g16
        f16 e16] |
        c4 b,16[ \set stemRightBeamCount = #1 g,32 r32 f,8] a,16[ r16 \set stemLeftBeamCount = #1
        b,16 \set stemRightBeamCount = #1 c16 \set stemLeftBeamCount = #1 d16 e16
        d16 c16] |
        \stemDown c'4 \stemUp b16[ g16 f16] r16 \stemDown g4 \stemUp g,8 r8 |
        f16[ g16 a16 \set stemRightBeamCount = #1 g16 \set stemLeftBeamCount = #1
        f16 e8 d16] c16[ a,16 g,16] r16 a,4 |
        d16[ e16 f16 \set stemRightBeamCount = #1 e16 \set stemLeftBeamCount = #1
        d16 \set stemRightBeamCount = #1 c16 r16 \set stemLeftBeamCount = #1 b,16]
        a,16[ \set stemRightBeamCount = #1 f,16 e,8] f,4 |
        \stemDown a8. r16 \stemUp g16[ \set stemRightBeamCount = #1 e16 d8] \stemDown
        e8 r8 \stemUp e,4 |
        e16[ f16 g16 \set stemRightBeamCount = #1 a16 \set stemLeftBeamCount = #1
        g16 f16 e16] r16 \stemDown f4 e8 r8 |
        \stemUp c16[ d16 e16 \set stemRightBeamCount = #1 f16 \set stemLeftBeamCount = #1
        e16 \set stemRightBeamCount = #1 d16 c8] \stemDown d4 \stemUp c8 r8 |
        a16[ \set stemRightBeamCount = #1 c16 f8 \set stemLeftBeamCount = #1 d16
        r16 \set stemLeftBeamCount = #1 c16 b,16] a,16[ g,16 a,16 \set stemRightBeamCount = #1
        b,16 c8 \set stemLeftBeamCount = #1 d16 e16] |
        f16[ g16 a16 \set stemRightBeamCount = #1 g16 \set stemLeftBeamCount = #1
        f16 \set stemRightBeamCount = #1 e16 r16 \set stemLeftBeamCount = #1 d16]
        \stemDown e4 \stemUp d8[ e16] r16 |
        d16[ e16 f16 \set stemRightBeamCount = #1 e16 \set stemLeftBeamCount = #1
        d16 c8 b,16] c8 r8 b,8[ c8] |
        a,16[ \set stemRightBeamCount = #1 f16 c8 e8 \set stemLeftBeamCount = #1
        f16 g16] a16[ b16 a16 \set stemRightBeamCount = #1 g16 f8 \set stemLeftBeamCount = #1
        e16 d16] |
        d16[ r16 \set stemLeftBeamCount = #1 e16 \set stemRightBeamCount = #1 f16
        \set stemLeftBeamCount = #1 g16 a16 g16 f16] \stemDown d4 \stemUp c16[ \set stemRightBeamCount = #1
        a,16 g,8] |
        b,8[ \set stemLeftBeamCount = #1 c16 \set stemRightBeamCount = #1 d16 \set stemLeftBeamCount = #1
        e16 f16 e16 d16] b,4 a,16[ \set stemRightBeamCount = #1 f,16 e,8] |
        \stemDown e8 r8 \stemUp d16[ \set stemRightBeamCount = #1 b,16 a,8] \stemDown
        f8 r8 e4 |
        e4 \stemUp d16[ b,16 a,16] r16 b,4 b,4 |
        g,16[ e16 b,16] r16 d8[ \set stemLeftBeamCount = #1 e16 f16] g16[ a16 g16
        \set stemRightBeamCount = #1 f16 \set stemLeftBeamCount = #1 e16 r16 \set stemLeftBeamCount = #1
        d16 c16] |
        d16[ \set stemRightBeamCount = #1 b,16 a,8 b,8] r8 \stemDown f4 e4 |
        \stemUp b,16[ g,16 f,16] r16 g,4 \stemDown d4 \stemUp c4 |
        d8[ \set stemLeftBeamCount = #1 e16 \set stemRightBeamCount = #1 f16 g8 g,8]
        c2~ |
        c1 |
      }
    >>
  >>
  \layout {
    \context {
      \Score
      \override SpacingSpanner.common-shortest-duration = #(ly:make-moment 1/16)
      \override SpacingSpanner.uniform-stretching = ##t
      \override SpacingSpanner.shortest-duration-space = #2.6
      \override RehearsalMark.self-alignment-X = #LEFT
    }
  }
}
