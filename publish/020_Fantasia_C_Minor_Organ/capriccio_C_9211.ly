\version "2.24.0"
\header {
  title = "Fantasia in C"
  composer = "Sérenda 26/12/08"
  instrument = "Organ_Two_Manual"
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
  oddHeaderMarkup = \markup \fill-line {
    ""
    \unless \on-first-page-of-part \fromproperty #'header:title
    \if \should-print-page-number \fromproperty #'page:page-number-string
  }
  evenHeaderMarkup = \markup \fill-line {
    \if \should-print-page-number \fromproperty #'page:page-number-string
    \unless \on-first-page-of-part \fromproperty #'header:title
    ""
  }
}

global = {
  \key c \major
  \time 4/4
  \tempo "Presto" 4 = 64
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  s1 |
  \bar "|."
}

\score {
  \new PianoStaff <<
    \new Staff = "up" <<
      \global
      \new Voice = "upv0" {
        \autoBeamOff \set Staff.autoAccidentals = #'() \set Staff.autoCautionaries = #'()
        \clef "treble" \voiceOne R1 |
        r4 r4 r4 \stemUp a32[ b32 d'32 \set stemRightBeamCount = #2 f'32 \set stemLeftBeamCount = #2
        a'32 b'32 d''32 f''32] |
        d''32[ b'32 g'32 \set stemRightBeamCount = #2 d'32 \set stemLeftBeamCount = #2
        b32 d'32 g'32 \set stemRightBeamCount = #1 d''32 \set stemLeftBeamCount = #1
        b'32 g'32 d'32 \set stemRightBeamCount = #2 b32 \set stemLeftBeamCount = #2
        g32 b32 d'32 g'32] d''32[ g''32 d''32 \set stemRightBeamCount = #2 b'32 \set stemLeftBeamCount = #2
        g'32 d'32 b32 \set stemRightBeamCount = #1 g32 \set stemLeftBeamCount = #1
        b32 d'32 g'32 \set stemRightBeamCount = #2 d'32 \set stemLeftBeamCount = #2
        b32 g32] r16 |
        g16[ a16 b16 \set stemRightBeamCount = #1 d'16 \set stemLeftBeamCount = #1
        c'16 b16 d'16 e'16] f'16[ e'16 f'16 \set stemRightBeamCount = #1 g'16 \set stemLeftBeamCount = #1
        a'16 g'16 f'16 d'16] |
        b16[ d'16 e'16 \set stemRightBeamCount = #1 f'16 \set stemLeftBeamCount = #1
        g'16 e'16 f'16 g'16] a'16[ g'16 a'16 \set stemRightBeamCount = #1 b'16 \set stemLeftBeamCount = #1
        c''16 b'16 a'16 g'16] |
        fis'!16[ g'16 a'16 \set stemRightBeamCount = #1 b'16 \set stemLeftBeamCount = #1
        a'16 g'16 b'16 c''16] d''16[ b'16 a'16 \set stemRightBeamCount = #1 g'16
        \set stemLeftBeamCount = #1 fis'16 g'16 a'16 c''16] |
        b'16[ a'16 g'16 \set stemRightBeamCount = #1 f'16 \set stemLeftBeamCount = #1
        g'16 a'16 f'16 e'16] d'16[ f'16 g'16 \set stemRightBeamCount = #1 a'16 \set stemLeftBeamCount = #1
        b'16 g'16 a'16 b'16] |
        e''16[ f''16 g''16 \set stemRightBeamCount = #1 a''16 \set stemLeftBeamCount = #1
        f''16 \set stemRightBeamCount = #1 g''16 e''8] g''16[ a''16 b''16 \set stemRightBeamCount = #1
        c'''16 \set stemLeftBeamCount = #1 a''16 \set stemRightBeamCount = #1 b''16
        g''8] |
        g''8[ \set stemLeftBeamCount = #1 a''32 g''32 a''32 g''32] f''4 f''8[ \set stemLeftBeamCount = #1
        g''32 f''32 g''32 f''32] e''4 |
        e''8[ \set stemLeftBeamCount = #1 f''32 e''32 f''32 e''32] d''4 d''8[ \set stemLeftBeamCount = #1
        e''32 d''32 e''32 d''32] c''4~ |
        c''4 b'4~ b'2 |
        d''4 c''4 b'4 a'4 |
        b'2 d''2 |
        f''1 |
        e''4 e''2 d''4 |
        f''8.[ \set stemRightBeamCount = #1 a''16 \set stemLeftBeamCount = #1 g''16
        \set stemLeftBeamCount = #2 a''32 \set stemRightBeamCount = #2 g''32 \set stemLeftBeamCount = #2
        a''32 \set stemRightBeamCount = #2 g''32 f''16] e''8.[ \set stemRightBeamCount = #1
        g''16 \set stemLeftBeamCount = #1 f''16 \set stemLeftBeamCount = #2 g''32
        \set stemRightBeamCount = #2 f''32 \set stemLeftBeamCount = #2 g''32 \set stemRightBeamCount = #2
        f''32 e''16] |
        a''8[ \set stemLeftBeamCount = #1 b''32 a''32 b''32 a''32] g''4 f''8[ \set stemLeftBeamCount = #1
        g''32 f''32 g''32 f''32] e''4 |
        d''2 b'2 |
        c''2 a'2 |
        c''4 b'4 d''4 c''4 |
        e''4 d''4 c''4 b'4 |
        b'2 c''2 |
        a'2 d''2 |
        e''8[ f''8 g''8 f''8] d''8[ e''8 f''8 e''8] |
        g''8[ b''8 c'''8 g''8] e''8[ f''8 g''8 g''8] |
        d''16[ c''16 b'16 a'16] g'4~ g'16[ c'16 e'16 g'16] c''4~ |
        c''16[ b'16 c''16 \set stemRightBeamCount = #1 d''16 c''8. b'16] c''16[ b'16
        c''16 b'16] c''4 |
      }
      \new Voice = "upv1" {
        \autoBeamOff \set Staff.autoAccidentals = #'() \set Staff.autoCautionaries = #'()
        \clef "treble" \voiceTwo R1 |
        R1 |
        R1 |
        \stemDown e'2 a'2 |
        g'2 c''2 |
        d''1 |
        b'1 |
        c''4 c''4~ c''2 |
        c''4 c''4~ c''2 |
        b'4 b'2 a'4 |
        e'8[ gis'!8 f'8 e'8~] e'2 |
        e'4 e'4 f'2 |
        d'4 d'4 a'2 |
        d''4 d''2 c''4 |
        g'16[ a'16 b'16 \set stemRightBeamCount = #1 c''16 \set stemLeftBeamCount = #1
        a'16 \set stemRightBeamCount = #1 b'16 g'8] f'2 |
        d''4 d''4 c''2 |
        b'4 b'4~ b'2 |
        d'16[ e'16 f'16 \set stemRightBeamCount = #1 g'16 \set stemLeftBeamCount = #1
        e'16 \set stemRightBeamCount = #1 f'16 d'8~] d'2 |
        c'16[ d'16 e'16 \set stemRightBeamCount = #1 f'16 \set stemLeftBeamCount = #1
        d'16 \set stemRightBeamCount = #1 e'16 c'8] f'2 |
        d'4 d'4 e'2 |
        f'4 f'4 d'2 |
        g'4 g'2 g'4~ |
        g'4 f'4~ f'16[ g'16 a'16 \set stemRightBeamCount = #1 b'16 \set stemLeftBeamCount = #1
        g'16 \set stemRightBeamCount = #1 a'16 f'8] |
        g'2 a'2 |
        c''1 |
        e'4~ e'16[ f'16 e'16 d'16] e'4~ e'16[ f'16 g'16 a'16] |
        d'2 e'2 |
      }
    >>
    \new Staff = "down" <<
      \global
      \new Voice = "downv0" {
        \autoBeamOff \set Staff.autoAccidentals = #'() \set Staff.autoCautionaries = #'()
        \clef "bass" \voiceOne R1 |
        R1 |
        R1 |
        \stemUp c'8[ b8 a8 b8] c'8[ b8 c'8 d'8] |
        e'8[ d'8 c'8 b8] a8[ g8 f8 g8] |
        a8[ b8 c'8 d'8] c'8[ b8 a8 fis!8] |
        g1 |
        g2 e4 e4 |
        a4 a2 g4 |
        d2 fis!4 fis4 |
        gis!4~ gis4~ gis8[ b8 a8 gis8] |
        a2 c'4 c'4 |
        g2 f'4 f'4 |
        f'2 a'4 a'4 |
        e'2 a16[ b16 c'16 \set stemRightBeamCount = #1 d'16 \set stemLeftBeamCount = #1
        b16 \set stemRightBeamCount = #1 c'16 a8] |
        f2 a4 a4 |
        d2 g4 g4~ |
        g4 f4 d16[ e16 f16 \set stemRightBeamCount = #1 g16 \set stemLeftBeamCount = #1
        e16 \set stemRightBeamCount = #1 f16 d8] |
        e2 f16[ g16 a16 \set stemRightBeamCount = #1 b16 \set stemLeftBeamCount = #1
        g16 \set stemRightBeamCount = #1 a16 f8] |
        g2. g4 |
        f2. f4 |
        e'2. e'4 |
        c'16[ d'16 e'16 \set stemRightBeamCount = #1 f'16 \set stemLeftBeamCount = #1
        d'16 \set stemRightBeamCount = #1 e'16 c'8] d'2 |
        e'2 f'2 |
        e1 |
        c8[ d8 e8 f8] e8[ d8 \set stemLeftBeamCount = #1 c16 d16 e16 f16] |
        g2 g2 |
      }
      \new Voice = "downv1" {
        \autoBeamOff \set Staff.autoAccidentals = #'() \set Staff.autoCautionaries = #'()
        \clef "bass" \voiceTwo \stemUp c32[ e32 g32 \set stemRightBeamCount = #2
        c'32 \set stemLeftBeamCount = #2 g32 e32 c32 \set stemRightBeamCount = #1
        g,32 \set stemLeftBeamCount = #1 e,32 g,32 c32 \set stemRightBeamCount = #2
        g,32 \set stemLeftBeamCount = #2 e,32 c,32 g,32 e,32] g,32[ c32 e32 \set stemRightBeamCount = #2
        g32 \set stemLeftBeamCount = #2 c'32 g32 e32 \set stemRightBeamCount = #1
        c32 \set stemLeftBeamCount = #1 g,32 c32 e32 \set stemRightBeamCount = #2
        c32 \set stemLeftBeamCount = #2 g,32 e,32 c,32 g,32] |
        \stemDown a,32[ b,32 d32 \set stemRightBeamCount = #2 f32 \set stemLeftBeamCount = #2
        a32 f32 d32 \set stemRightBeamCount = #1 a,32 \set stemLeftBeamCount = #1
        b,32 d32 f32 \set stemRightBeamCount = #2 a32 \set stemLeftBeamCount = #2
        b32 a32 f32 d32] b,32[ a,32 b,32 \set stemRightBeamCount = #2 d32 \set stemLeftBeamCount = #2
        f32 a32 b32 d'32] r4 |
        r4 r4 r4 r8 r16 d'32[ b32] |
        c2 f2 |
        e2 a,2 |
        d1 |
        g,1 |
        c2 c2 |
        f2 c2 |
        gis,!2 fis,!2 |
        e2 e2 |
        a,2 f,2 |
        g,8[ \set stemLeftBeamCount = #1 c32 b,32 c32 \set stemRightBeamCount = #1
        b,32 a,8 g,8] d8[ \set stemLeftBeamCount = #1 g32 f32 g32 \set stemRightBeamCount = #1
        f32 e8 d8] |
        b,8[ \set stemLeftBeamCount = #1 e32 d32 e32 \set stemRightBeamCount = #1
        d32 c8 b,8] f,8[ \set stemLeftBeamCount = #1 b,32 a,32 b,32 \set stemRightBeamCount = #1
        a,32 g,8 f,8] |
        c2 d2 |
        b,2 a,2 |
        g,2 e2 |
        b,2 g,2 |
        c2 d2 |
        g,2 c2 |
        b,2 b,2 |
        e16[ g16 \set stemLeftBeamCount = #2 a32 g32 a32 \set stemRightBeamCount = #1
        g32 \set stemLeftBeamCount = #1 f16 e8.] c16[ e16 \set stemLeftBeamCount = #2
        f32 e32 f32 \set stemRightBeamCount = #1 e32 \set stemLeftBeamCount = #1
        d16 c8.] |
        f2 b,2 |
        e2 d2 |
        c1 |
        g,1~ |
        g,2 c2 |
      }
    >>
  >>
  \layout {
    \context {
      \Score
      \override SpacingSpanner.common-shortest-duration = #(ly:make-moment 1/16)
      \override SpacingSpanner.uniform-stretching = ##t
      \override SpacingSpanner.shortest-duration-space = #2.6
    }
  }
}
