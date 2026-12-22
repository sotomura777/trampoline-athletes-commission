// What changed in each era of double mini, and why. The easy sentence and the reason come first, `detail` is for people inside the sport.
// `why` is the reason the federation gave, with its source; `none` says that no official reason was found.
const CHANGES = {
  'dmt-oldschool': [
    {
      year: 1976,
      easy: 'Double mini becomes a World Championships event, in Tulsa.',
      detail: {
        notes: [
          'Bob Bollinger and George Nissen made the first one in 1970, with two small trampolines and a block between them.',
          'By 1976 it was one piece, about 4.30 m long, with the front tilted up to give height to the first skill.',
        ],
        sources: ['equipment', 'worlds'],
      },
    },
    {
      year: 1993,
      easy: 'Fewer passes. For a short time the final starts from zero.',
      why: { none: true },
      detail: {
        before: 'Five passes added up: three in qualification and two in the final.',
        after: 'In 1993 and 1994 the two passes of the final count alone. From 1995 to 2000 four passes are added up.',
        notes: ['Read from the results: the rule books of these years are not in our sources.'],
        sources: ['europeans', 'worlds'],
      },
    },
    {
      year: 1995,
      easy: 'The bed gets wider, so athletes can risk more.',
      why: {
        text: 'Horst Kunze, president of the technical committee, asked for a wider and still stable frame.'
          + ' He said it “gave a real boost to the discipline”.',
        source: 'equipment',
      },
      detail: {
        before: 'A bed 72 cm wide and 2.85 m long, still in use at the World Championships of 1994, in Porto.',
        after: 'A bed 92 cm wide, 20 cm more, made by Eurotramp. It became the international standard in the next years.',
        notes: ['The source says “mid-1990s”, so the year is approximate.'],
        sources: ['equipment', 'fit1994'],
      },
    },
  ],
  'dmt-clean': [
    {
      year: 2001,
      easy: 'Execution jumps from 4 points to 30. Clean jumping decides almost everything.',
      why: {
        none: 'Our reading: trampoline already added three marks out of 10, and double mini had just joined the same federation, in 1999.',
      },
      detail: {
        before: 'Out of 4: each judge up to 2, the average of the three middle marks times 2.',
        after: 'Out of 30: each judge up to 10, the three middle marks added.',
        notes: ['The difficulty table stayed the same. Read from the results, first seen at the World Championships of 2001.'],
        examples: [
          ['Radostin Rachev, Worlds 1998', { D: 3.1, E: 3.6 }, 6.7],
          ['Radostin Rachev, European final 2004', { D: 3.1, E: 29.2 }, 32.3],
        ],
        sources: ['worlds', 'europeans', 'history'],
      },
    },
    {
      year: 2001,
      easy: 'The final starts from zero again.',
      why: { none: true },
      detail: {
        before: 'Four passes added up: two in qualification and two in the final.',
        after: 'Only the two passes of the final count.',
        notes: ['Seen in the totals that won the Worlds: 25.00 in 1999 and 63.90 in 2001.'],
        sources: ['worlds', 'europeans'],
      },
    },
  ],
  'dmt-bigbang': [
    {
      year: 2005,
      easy: 'A double somersault now counts twice, and a triple three times.',
      why: { text: 'To make the difficulty of double mini work like the difficulty of tumbling.', source: 'dmt2005' },
      detail: {
        before: 'The highest difficulty we have for one pass is 3.7.',
        after: 'Double tucked 2.0, piked 2.4, straight 2.8. Triple tucked 4.5, piked 5.3, straight 6.1.',
        notes: [
          'A somersault is worth 0.5 and a half twist 0.2. A double tucked is 1.0 times 2. A triple tucked is 1.5 times 3.',
          'The highest difficulty of a pass went from 3.7 to 13.1.',
        ],
        sources: ['dmt2005', 'code2022', 'europeans', 'worlds'],
      },
    },
    {
      year: 2012,
      easy: 'The bed becomes springier.',
      detail: {
        notes: [
          'Some makers changed to thinner strings, almost the same as on the big trampoline.',
          'Horst Kunze said it became safer, not more dangerous, and that athletes liked it.',
          'He said in 2014 that it was “two years ago”.',
        ],
        sources: ['kunze2014'],
      },
    },
    {
      year: 2013,
      easy: 'One judge who gets it wrong can no longer change the result so easily.',
      why: { text: 'To find judging mistakes and cheating, and to make one mistake weigh much less.', source: 'kunze2014' },
      detail: {
        before: 'Five judges: the highest and the lowest mark out, the other three added.',
        after: 'The middle one of the five deductions counts, three times.',
        notes: ['Execution stays out of 30. It lasted until 2016: from 2017 the three middle marks are added again.'],
        sources: ['kunze2014', 'code2017', 'worlds'],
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
  'dmt-showdown': [
    {
      year: 2022,
      easy: 'A second final. The best eight jump once, then the best four jump once more for the medals.',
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
        examples: [
          ['Mikhail Zalomin, Worlds 2021', { D: 10.8, E: 28.5 }, 39.3],
          ['Mikhail Zalomin, Worlds 2025', { D: 10.8, E: 19 }, 29.8],
        ],
        sources: ['code2017', 'code2022', 'worlds'],
      },
    },
    {
      year: 2022,
      easy: 'A landing outside the best zone costs less than before.',
      why: { none: 'Execution as a whole is worth a third less, and these penalties went down by the same third.' },
      detail: {
        before: 'Zone B costs 0.9 and zone C 1.5.',
        after: 'Zone B costs 0.6 and zone C 1.0.',
        notes: ['The landing mat is 6 by 3 m. Zone A, in the middle, is 2.5 by 1 m. Zone B is 4 by 2 m. The rest is zone C.'],
        sources: ['code2017', 'code2022', 'norms'],
      },
    },
    {
      year: 2026,
      easy: 'Athletes get five more metres to run.',
      why: { none: true },
      detail: { before: 'A run-up of 20 m.', after: 'A run-up of 25 m, since 1 April 2026.', sources: ['norms'] },
    },
  ],
};
