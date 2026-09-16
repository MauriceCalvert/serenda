\version "2.24.0"
\header {
  title = "Sinfonia in C"
  composer = "Sérenda 26/09/16"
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
        \clef "treble" \stemDown g''8[ c''8 \set stemLeftBeamCount = #1 a''16 e''16
        f''16 g''16~] g''8.[ \set stemRightBeamCount = #1 f''16 e''8 \set stemLeftBeamCount = #1
        f''16 g''16] |
        \stemUp g'8[ \set stemLeftBeamCount = #1 a'16 \set stemRightBeamCount = #1
        c''16~ c''8. b'16] a'8[ \set stemLeftBeamCount = #1 b'16 \set stemRightBeamCount = #1
        c''16 \set stemLeftBeamCount = #1 d''16 \set stemRightBeamCount = #1 c''16
        b'8] |
        r8 a''8~[ a''8 \set stemLeftBeamCount = #1 a'16 g'16] f'8[ \set stemLeftBeamCount = #1
        e'16 \set stemRightBeamCount = #1 d'16~ \set stemLeftBeamCount = #1 d'16
        e'8 d'16] |
        b''8[ e''8 \set stemLeftBeamCount = #1 c'''16 g''16 a''16 b''16~] b''8.[
        \set stemRightBeamCount = #1 a''16 \set stemLeftBeamCount = #1 g''16 r16
        \set stemLeftBeamCount = #1 a''16 b''16] |
        a''16[ e''16 f''16 \set stemRightBeamCount = #1 g''16~ g''8. f''16] e''8[
        \set stemLeftBeamCount = #1 d''16 \set stemRightBeamCount = #1 c''16~ \set stemLeftBeamCount = #1
        c''16 d''8 c''16] |
        f''16[ c''16 d''16 \set stemRightBeamCount = #1 e''16~ e''8. d''16] c''16[
        r16 \set stemLeftBeamCount = #1 b'16 \set stemRightBeamCount = #1 a'16~ \set stemLeftBeamCount = #1
        a'16 b'8 a'16] |
        b''8[ a''8~ a''8 \set stemLeftBeamCount = #1 a'16 g'16] f'8[ \set stemLeftBeamCount = #1
        e'16 \set stemRightBeamCount = #1 d'16~ \set stemLeftBeamCount = #1 d'16
        e'8 d'16] |
        g''16[ \set stemRightBeamCount = #1 f''16 r16 \set stemLeftBeamCount = #1
        e''16 d''8 e''8] g''16[ d''16 e''16 \set stemRightBeamCount = #1 f''16~ f''8.
        e''16] |
        e''16[ d''8 \set stemRightBeamCount = #1 c''16 b'8 c''8] e''16[ b'16 c''16
        \set stemRightBeamCount = #1 d''16~ d''8. c''16] |
        r4 f'''8[ e'''8~] e'''8[ \set stemLeftBeamCount = #1 e''16 \set stemRightBeamCount = #1
        d''16 c''8 b'16] r16 |
        \stemDown c''4 \stemUp b'16[ a'8 b'16] g''16[ d''16 e''16 \set stemRightBeamCount = #1
        f''16~ f''8. e''16] |
        a'4 g'16[ \set stemRightBeamCount = #1 f'16 r16 \set stemLeftBeamCount = #1
        g'16] e''16[ b'16 c''16 \set stemRightBeamCount = #1 d''16~ d''8. c''16]
        |
        c''8[ f'8 \set stemLeftBeamCount = #1 d''16 a'16 b'16 c''16~] c''8.[ \set stemRightBeamCount = #1
        b'16 a'8 \set stemLeftBeamCount = #1 b'16 c''16] |
        g''16[ f''8 \set stemRightBeamCount = #1 e''16 \set stemLeftBeamCount = #1
        d''16 r16 e''8] e''16[ f''8.~ \set stemLeftBeamCount = #1 f''16 \set stemRightBeamCount = #1
        e''16 d''8] |
        e''16[ d''8 \set stemRightBeamCount = #1 c''16 b'8 c''8] c''16[ d''8.~ \set stemLeftBeamCount = #1
        d''16 \set stemRightBeamCount = #1 c''16 b'8] |
        r4 f'''8[ e'''8~] e'''8[ \set stemLeftBeamCount = #1 e''16 \set stemRightBeamCount = #1
        d''16 c''8 b'16] r16 |
        g'8[ \set stemLeftBeamCount = #1 a'16 \set stemRightBeamCount = #1 c''16~
        c''8. b'16] f''16[ e''8 \set stemRightBeamCount = #1 d''16 c''8 d''8] |
        e'8[ \set stemLeftBeamCount = #1 f'16 \set stemRightBeamCount = #1 a'16~
        a'8. g'16] d''16[ \set stemRightBeamCount = #1 c''16 r16 \set stemLeftBeamCount = #1
        b'16 a'8 b'8] |
        c'''8[ b''8~ b''8 \set stemLeftBeamCount = #1 b'16 a'16] g'8[ \set stemLeftBeamCount = #1
        f'16 \set stemRightBeamCount = #1 e'16~ \set stemLeftBeamCount = #1 e'16
        f'8 e'16] |
        g'8[ \set stemLeftBeamCount = #1 a'16 \set stemRightBeamCount = #1 c''16~
        \set stemLeftBeamCount = #1 c''16 r8 \set stemLeftBeamCount = #1 b'16] e''8[
        \set stemLeftBeamCount = #1 d''16 \set stemRightBeamCount = #1 c''16~ \set stemLeftBeamCount = #1
        c''16 d''8 c''16] |
        e'8[ \set stemLeftBeamCount = #1 f'16 \set stemRightBeamCount = #1 a'16~
        a'8. g'16] c''8[ \set stemLeftBeamCount = #1 b'16 \set stemRightBeamCount = #1
        a'16~ \set stemLeftBeamCount = #1 a'16 b'8 a'16] |
        r4 a''8[ d''8] b''16[ f''16 g''16 \set stemRightBeamCount = #1 a''16~ a''8.
        g''16] |
        a'8[ \set stemLeftBeamCount = #1 b'16 \set stemRightBeamCount = #1 c''16
        \set stemLeftBeamCount = #1 d''16 \set stemRightBeamCount = #1 c''16 b'8]
        e''8[ \set stemLeftBeamCount = #1 d''16 \set stemRightBeamCount = #1 c''16~
        \set stemLeftBeamCount = #1 c''16 d''8 c''16] |
        f'16[ r16 \set stemLeftBeamCount = #1 g'16 \set stemRightBeamCount = #1 a'16
        \set stemLeftBeamCount = #1 b'16 \set stemRightBeamCount = #1 a'16 g'8] c''8[
        \set stemLeftBeamCount = #1 b'16 \set stemRightBeamCount = #1 a'16~ \set stemLeftBeamCount = #1
        a'16 b'8 a'16] |
        b''8[ a''8~ a''8 \set stemLeftBeamCount = #1 a'16 g'16] \stemDown b'4 \stemUp
        a'16[ g'8 a'16] |
        r4 b''8[ a''8~] a''8[ \set stemLeftBeamCount = #1 a'16 \set stemRightBeamCount = #1
        g'16 f'8 e'16] r16 |
        r4 g''8[ c''8] a''16[ e''16 f''16 \set stemRightBeamCount = #1 g''16~ g''8.
        f''16] |
        g''16[ f''8 \set stemRightBeamCount = #1 e''16 d''8 e''16] r16 \stemDown
        b'4 \stemUp a'16[ g'8 a'16] |
        e''16[ d''8 \set stemRightBeamCount = #1 c''16 b'8 c''8] g'4 f'16[ e'8 f'16]
        |
        \stemDown c''4 b'4 c''2~ |
        c''1 |
      }
    >>
    \new Staff = "p1" <<
      \global
      \new Voice = "p1v0" {
        \autoBeamOff \set Staff.autoAccidentals = #'() \set Staff.autoCautionaries = #'()
        \clef "treble" R1 |
        \stemDown g'8[ c'8 \set stemLeftBeamCount = #1 a'16 e'16 f'16 g'16~] g'8.[
        \set stemRightBeamCount = #1 f'16 e'8 \set stemLeftBeamCount = #1 f'16 g'16]
        |
        g8[ \set stemLeftBeamCount = #1 a16 \set stemRightBeamCount = #1 c'16~ c'8.
        b16] a8[ \set stemLeftBeamCount = #1 b16 \set stemRightBeamCount = #1 c'16
        \set stemLeftBeamCount = #1 d'16 \set stemRightBeamCount = #1 c'16 b8] |
        r4 d''8[ c''8~] c''8[ \set stemLeftBeamCount = #1 c'16 \set stemRightBeamCount = #1
        b16 a8 g16] r16 |
        \stemUp a2 e'2 |
        f'2 c'2 |
        r4 \stemDown g'8[ c'8] a'16[ e'16 f'16 \set stemRightBeamCount = #1 g'16~
        g'8. f'16] |
        \stemUp e'4~ e'8 r8 c'2 |
        c'2 a2 |
        \stemDown d'16[ r16 \set stemLeftBeamCount = #1 e'16 \set stemRightBeamCount = #1
        g'16~ g'8. f'16] e'8[ \set stemLeftBeamCount = #1 f'16 \set stemRightBeamCount = #1
        g'16 \set stemLeftBeamCount = #1 a'16 \set stemRightBeamCount = #1 g'16 f'8]
        |
        \stemUp c'4~ c'8 r8 g2 |
        a2 e'4~ e'8 r8 |
        \stemDown e''8[ d''8~ d''8 \set stemLeftBeamCount = #1 d'16 c'16] b8[ \set stemLeftBeamCount = #1
        a16 \set stemRightBeamCount = #1 g16~ \set stemLeftBeamCount = #1 g16 a8
        g16] |
        \stemUp c'4~ c'8 r8 c'2 |
        a2 a4~ a8. r16 |
        \stemDown d'8[ g8 \set stemLeftBeamCount = #1 e'16 b16 c'16 d'16~] d'8.[
        \set stemRightBeamCount = #1 c'16 b8 \set stemLeftBeamCount = #1 c'16 d'16]
        |
        \stemUp b4~ b8 r8 a2 |
        g4~ g8 r8 f2 |
        \stemDown a8[ \set stemLeftBeamCount = #1 b16 \set stemRightBeamCount = #1
        d'16~ d'8. c'16] b8[ \set stemLeftBeamCount = #1 c'16 \set stemRightBeamCount = #1
        d'16 \set stemLeftBeamCount = #1 e'16 d'16 c'16] r16 |
        \stemUp c'2 c'2 |
        a4~ a8 r8 a2 |
        f'4~ f'4~ f'4~ f'8 r8 |
        a2 e'2 |
        a4~ a8. r16 c'2 |
        g4~ g8 r8 e'2 |
        \stemDown g'8[ c'8 \set stemLeftBeamCount = #1 a'16 e'16 f'16 g'16~] g'8.[
        \set stemRightBeamCount = #1 f'16 e'8 \set stemLeftBeamCount = #1 f'16 g'32]
        r32 |
        e'1 |
        \stemUp g4~ g8 r8 d'2 |
        c'2 b2 |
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
        \stemUp g8[ c8 \set stemLeftBeamCount = #1 a16 e16 f16 g16~] g16[ r8 \set stemLeftBeamCount = #1
        f16 e8 \set stemLeftBeamCount = #1 f16 g16] |
        b,8[ \set stemLeftBeamCount = #1 c16 \set stemRightBeamCount = #1 e16~ \set stemLeftBeamCount = #1
        e16 r8 \set stemLeftBeamCount = #1 d16] c8[ \set stemLeftBeamCount = #1 d16
        \set stemRightBeamCount = #1 e16 \set stemLeftBeamCount = #1 f16 \set stemRightBeamCount = #1
        e16 d8] |
        f16[ r16 \set stemLeftBeamCount = #1 e16 \set stemRightBeamCount = #1 d16~
        \set stemLeftBeamCount = #1 d16 e8 d16] g16[ d16 e16 \set stemRightBeamCount = #1
        f16~ \set stemLeftBeamCount = #1 f16 r8 \set stemLeftBeamCount = #1 e16]
        |
        d8[ \set stemLeftBeamCount = #1 c16 \set stemRightBeamCount = #1 b,16~ \set stemLeftBeamCount = #1
        b,16 \set stemRightBeamCount = #1 c16 r16 \set stemLeftBeamCount = #1 b,16]
        e16[ b,16 c16 \set stemRightBeamCount = #1 d16~ d8. c16] |
        g16[ r16 \set stemLeftBeamCount = #1 a16 \set stemRightBeamCount = #1 c'16~
        c'8. b16] a8[ \set stemLeftBeamCount = #1 b16 \set stemRightBeamCount = #1
        c'16 \set stemLeftBeamCount = #1 d'16 c'16 b16] r16 |
        a16[ e16 f16 \set stemRightBeamCount = #1 g16~ g8. f16] f16[ \set stemRightBeamCount = #1
        e16 r16 \set stemLeftBeamCount = #1 d16 c8 d8] |
        f16[ c16 d16 \set stemRightBeamCount = #1 e16~ \set stemLeftBeamCount = #1
        e16 r8 \set stemLeftBeamCount = #1 d16] d16[ c8 \set stemRightBeamCount = #1
        b,16 a,8 b,16] r16 |
        d8[ g,8 \set stemLeftBeamCount = #1 e16 b,16 c16 d16~] d16[ r8 \set stemLeftBeamCount = #1
        c16 b,8 \set stemLeftBeamCount = #1 c16 d16] |
        a16[ e16 f16 \set stemRightBeamCount = #1 g16~ \set stemLeftBeamCount = #1
        g16 r8 \set stemLeftBeamCount = #1 f16] b,4 a,16[ \set stemRightBeamCount = #1
        g,16 r16 \set stemLeftBeamCount = #1 a,16] |
        f16[ c16 d16 \set stemRightBeamCount = #1 e16~ e8. d16] g,8 r8 f,16[ e,8
        f,16] |
        c8[ \set stemLeftBeamCount = #1 d16 \set stemRightBeamCount = #1 f16~ \set stemLeftBeamCount = #1
        f16 r8 \set stemLeftBeamCount = #1 e16] d8[ \set stemLeftBeamCount = #1 e16
        \set stemRightBeamCount = #1 f16 \set stemLeftBeamCount = #1 g16 f16 e16]
        r16 |
        f16[ g8.~ \set stemLeftBeamCount = #1 g16 \set stemRightBeamCount = #1 f16
        e8] f16[ e8 \set stemRightBeamCount = #1 d16 \set stemLeftBeamCount = #1
        c16 r16 d8] |
        d16[ e8.~ \set stemLeftBeamCount = #1 e16 d16 c16] r16 d16[ c8 \set stemRightBeamCount = #1
        b,16 a,8 b,8] |
        d16[ r16 \set stemLeftBeamCount = #1 e16 \set stemRightBeamCount = #1 g16~
        g8. f16] e8[ \set stemLeftBeamCount = #1 f16 \set stemRightBeamCount = #1
        g16 \set stemLeftBeamCount = #1 a16 g16 f16] r16 |
        g16[ f8 \set stemRightBeamCount = #1 e16 d8 e8] f,16[ r16 \set stemLeftBeamCount = #1
        g,16 \set stemRightBeamCount = #1 b,16~ b,8. a,16] |
        e16[ d8 \set stemRightBeamCount = #1 c16 \set stemLeftBeamCount = #1 b,16
        r16 c8] d8[ \set stemLeftBeamCount = #1 e,16 \set stemRightBeamCount = #1
        g,16~ g,8. f,16] |
        r4 r4 r4 a8[ d8] |
        f8[ \set stemLeftBeamCount = #1 e16 \set stemRightBeamCount = #1 d16~ \set stemLeftBeamCount = #1
        d16 \set stemRightBeamCount = #1 e16 r16 \set stemLeftBeamCount = #1 d16]
        f,8[ \set stemLeftBeamCount = #1 g,16 \set stemRightBeamCount = #1 b,16~
        b,8. a,16] |
        d8[ \set stemLeftBeamCount = #1 c16 \set stemRightBeamCount = #1 b,16~ \set stemLeftBeamCount = #1
        b,16 c8 b,16] d,8[ \set stemLeftBeamCount = #1 e,16 \set stemRightBeamCount = #1
        g,16~ \set stemLeftBeamCount = #1 g,16 r8 \set stemLeftBeamCount = #1 f,16]
        |
        a8[ d8 \set stemLeftBeamCount = #1 b16 f16 g16 a16~] a8.[ \set stemRightBeamCount = #1
        g16 f8 \set stemLeftBeamCount = #1 g16 a16] |
        f16[ r16 \set stemLeftBeamCount = #1 e16 \set stemRightBeamCount = #1 d16~
        \set stemLeftBeamCount = #1 d16 e8 d16] g,8[ \set stemLeftBeamCount = #1
        a,16 \set stemRightBeamCount = #1 b,16 \set stemLeftBeamCount = #1 c16 b,16
        a,16] r16 |
        d8[ \set stemLeftBeamCount = #1 c16 \set stemRightBeamCount = #1 b,16~ \set stemLeftBeamCount = #1
        b,16 c8 b,16] e,16[ r16 \set stemLeftBeamCount = #1 f,16 \set stemRightBeamCount = #1
        g,16 \set stemLeftBeamCount = #1 a,16 \set stemRightBeamCount = #1 g,16 f,8]
        |
        c8 r8 b,16[ a,8 b,16] a8[ g8] r8 g,16[ f,16] |
        g8[ \set stemLeftBeamCount = #1 a16 \set stemRightBeamCount = #1 c'16~ c'8.
        b16] a16[ r16 \set stemLeftBeamCount = #1 b16 \set stemRightBeamCount = #1
        c'16 \set stemLeftBeamCount = #1 d'16 \set stemRightBeamCount = #1 c'16 b8]
        |
        g8[ c16] r16 a16[ e16 f16 g16~] g8.[ \set stemRightBeamCount = #1 f16 \set stemLeftBeamCount = #1
        e16 r16 \set stemLeftBeamCount = #1 f16 g16] |
        c4 b,16[ a,8 b,16] f16[ \set stemRightBeamCount = #1 e16 r16 \set stemLeftBeamCount = #1
        d16 c8 d8] |
        a,8 r8 g,16[ f,8 g,16] d16[ c8 \set stemRightBeamCount = #1 b,16 a,8 b,8]
        |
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
