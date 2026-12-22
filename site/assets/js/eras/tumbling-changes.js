// What changed in each era of tumbling, and why. The easy sentence and the reason come first, `detail` is for people inside the sport.
// `why` is the reason the federation gave, with its source; `none` says that no official reason was found.
const CHANGES = {
  'tum-oldschool': [
    {
      year: 1965,
      easy: 'Tumbling is part of the second World Championships, in London.',
      detail: {
        notes: [
          'It was there in 1965 and 1966, and came back for good in Tulsa in 1976.',
          'Athletes tumbled on ordinary mats, 5 cm thick. All the power came from their legs.',
        ],
        sources: ['worlds', 'equipment'],
      },
    },
    {
      year: 1982,
      easy: 'The first tumbling track is used at a World Championships, in Bozeman. Until then it was gym mats.',
      why: {
        text: 'An elastic floor gives the push back to the athlete, so there is much more time in the air for big skills.',
        source: 'equipment',
      },
      detail: {
        before: 'Mats 5 cm thick.',
        after: 'A track of its own. Today it has layers of springs, foam and flexible boards.',
        notes: ['The first spring floors were built in the 1960s, partly with fibreglass skis.'],
        sources: ['equipment'],
      },
    },
    {
      year: 1986,
      easy: 'How cleanly you tumble counts twice as much as before.',
      why: { none: true },
      detail: {
        before: 'Out of 10: the average of the three middle marks.',
        after: 'Out of 20: the same average, times 2.',
        notes: ['Seen in the totals that won the Worlds with five passes: 61.75 in 1984 and 117.18 in 1986.'],
        sources: ['europeans', 'worlds'],
      },
    },
    {
      year: 1993,
      easy: 'Three passes instead of five.',
      why: { none: true },
      detail: {
        before: 'Five passes added up: three in qualification and two in the final.',
        after: 'Two passes in qualification and one in the final.',
        notes: [
          'In 1994 each pass had eight skills, on a sprung track 26 m long.',
          'The first pass had no difficulty mark until 1991. The final started from zero only in 1993 and 1994.',
        ],
        sources: ['europeans', 'worlds', 'fit1994'],
      },
    },
  ],
  'tum-thirty': [
    {
      year: 2001,
      easy: 'Execution goes from 20 to 30 points, so clean tumbling weighs more.',
      why: {
        none: 'Our reading: trampoline already added three marks out of 10, and tumbling had just joined the same federation, in 1999.',
      },
      detail: {
        before: 'Out of 20: the average of the three middle marks, times 2.',
        after: 'Out of 30: the three middle marks added.',
        notes: ['The difficulty stayed the same. Read from the results, first seen at the World Championships of 2001.'],
        examples: [
          ['Robert Small, European final 1998', { D: 9.8, E: 17.8 }, 27.6],
          ['Andrey Dukhno, Europeans 2002', { D: 10.5, E: 27.5 }, 38],
        ],
        sources: ['worlds', 'europeans', 'history'],
      },
    },
    {
      year: 2001,
      easy: 'The final starts from zero.',
      why: { none: true },
      detail: {
        before: 'Three passes added up: two in qualification and one in the final.',
        after: 'Only the two passes of the final count.',
        sources: ['worlds', 'europeans'],
      },
    },
    {
      year: 2013,
      easy: 'One judge who gets it wrong can no longer change the result so easily.',
      why: { text: 'To find judging mistakes and cheating, and to make one mistake weigh much less.', source: 'kunze2014' },
      detail: {
        before: 'Five judges: the highest and the lowest mark out, the other three added.',
        after: 'For each skill, the middle one of the five deductions counts, three times.',
        notes: ['Execution stays out of 30. It lasted until 2016: from 2017 the three middle marks are added again.'],
        sources: ['kunze2014', 'code2017', 'worlds'],
      },
    },
  ],
  'tum-heavy': [
    {
      year: 2017,
      easy: 'The skills that link a pass are worth less. The big somersaults have to make the difference.',
      why: {
        text: 'Women’s passes had become alike, full of flics and whipbacks, because the code paid well for playing it safe.'
          + ' Coaches and judges discussed in 2014 how to change that: new values, or a bonus.',
        source: 'roundtable2014',
      },
      detail: {
        before: 'Flic and round-off 0.2 each, whipback 0.3.',
        after: 'Flic and round-off 0.1 each, whipback 0.2.',
        sources: ['code2013', 'code2017', 'roundtable2014'],
      },
    },
    {
      year: 2017,
      easy: 'Women win a bonus for a second double somersault.',
      why: {
        text: 'To see more variety and bigger skills. On a 25 m track, tumbling should be more spectacular than the floor of artistic'
          + ' gymnastics. Most of the coaches and judges who met in 2014 wanted this bonus.',
        source: 'roundtable2014',
      },
      detail: {
        before: 'No bonus.',
        after: '+1.0 from the second skill worth 2.0 or more in the same pass. A double tucked is worth exactly 2.0.',
        notes: ['The best difficulty of a women’s pass went from 7.9 to 9.8 in one year.'],
        examples: [
          ['Anna Korobeynikova, Europeans 2016', { D: 7.9, E: 27.3 }, 35.2],
          ['Anna Korobeynikova, Worlds 2017', { D: 9.8, E: 27 }, 36.8],
        ],
        sources: ['code2017', 'europeans', 'worlds'],
      },
    },
    {
      year: 2018,
      easy: 'A new team event at the World Championships joins trampoline, synchronised, double mini and tumbling.',
      why: { text: 'The athletes asked for it, at the World Championships of 2017.', source: 'athletes2018' },
      detail: {
        notes: ['One team competition across all eight events. It was used for the first time in Saint Petersburg.'],
        sources: ['athletes2018', 'worlds'],
      },
    },
  ],
  'tum-showdown': [
    {
      year: 2022,
      easy: 'A second final. The best eight tumble once, then the best four tumble once more for the medals.',
      why: {
        text: 'For strategy and drama: each athlete has to choose which pass to use first and which one to save.',
        source: 'final2022',
      },
      detail: {
        before: 'One final of eight, two passes added up.',
        after: 'Final 1: eight athletes, one pass. Final 2: the best four, one pass from zero and different from the first.',
        notes: [
          'Before the finals: two passes added up, then one pass for the best 24, or 16 when fewer than 48 enter.',
          'At most three athletes of a country in that second round, and two in Final 1.',
        ],
        sources: ['code2022', 'lambert2022', 'final2022'],
      },
    },
    {
      year: 2022,
      easy: 'Execution goes from 30 to 20 points, so difficulty weighs more.',
      why: { text: 'To bring the rules of trampoline, double mini and tumbling closer together.', source: 'goals2020' },
      detail: {
        before: 'Out of 30: three marks out of 10 added.',
        after: 'Out of 20: six judges, and the two middle deductions are taken from 20. Trampoline did it since 2017.',
        notes: ['Landing outside the zone costs 1.0. It was 1.5.'],
        examples: [
          ['Mikhail Malkin, 2021', { D: 10.1, E: 28.4 }, 38.5],
          ['Mikhail Malkin, 2022', { D: 12.1, E: 19.1 }, 31.2],
        ],
        sources: ['code2017', 'code2022', 'worlds'],
      },
    },
  ],
  'tum-double': [
    {
      year: 2025,
      easy: 'Men win a bonus for a second huge somersault in the same pass.',
      why: { none: 'The federation announced it without saying why. Women have a bonus of this kind since 2017.' },
      detail: {
        before: 'No bonus for men.',
        after: '+1.0 from the second skill worth 4.4 or more in the same pass. For women nothing changes.',
        examples: [['Mikhail Malkin, World Cup 2026', { D: 13.7, E: 18.6 }, 32.3]],
        sources: ['code2025', 'news2025'],
      },
    },
    {
      year: 2025,
      easy: 'Straight double somersaults with the legs apart are allowed.',
      why: { text: 'The federation expects them to bring “a new visual dimension” to the passes.', source: 'news2025' },
      detail: {
        before: 'Forbidden.',
        after: 'Allowed. It counts as a different skill from the straight double, with the same value: 2.4.',
        notes: ['The angle between the legs must be at least 90 degrees.'],
        sources: ['code2025', 'news2025'],
      },
    },
  ],
};
