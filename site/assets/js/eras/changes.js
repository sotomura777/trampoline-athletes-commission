// What changed in each era of trampoline, told twice: `easy` is one sentence anyone understands,
// `detail` is for people inside the sport: what it was, what it became, how it works and where that was read.
// Marks with a name are real routines: they add up, and the test checks that they do.
const CHANGES = {
  pioneer: [
    {
      year: 1964,
      easy: 'London hosts the first World Championships.',
    },
    {
      year: 1965,
      easy: 'Beds are woven from much thinner bands.',
      detail: {
        before: 'Bands 45 mm wide, on the first Eurotramp trampoline of 1958.',
        after: 'Bands 13 mm wide, the competition standard of the time.',
        sources: ['beds'],
      },
    },
    {
      year: 1969,
      easy: 'Paris hosts the first European Championships.',
      detail: {
        notes: [
          'Three routines: a first one with special requirements, judged only on execution, and two free ones.',
          'The marks of the three were added up. Execution was out of 10 in each.',
          'Paul Luxon of Great Britain won with 8.60 + 17.10 + 17.20 = 42.90. His free routines had a difficulty of 9.1.',
        ],
        sources: ['europeans'],
      },
    },
    {
      year: 1974,
      easy: 'How cleanly you jump counts twice as much as before.',
      detail: {
        before: 'Execution out of 10 for each routine.',
        after: 'Execution out of 20 for each routine.',
        notes: ['The best first routine at the Europeans goes from 9.25 in 1973 to 19.0 in 1975.'],
        sources: ['europeans', 'worlds'],
      },
    },
    {
      year: 1981,
      easy: 'Clean jumping gains weight again. This balance will last until 2016.',
      detail: {
        before: 'Execution out of 20.',
        after: 'Execution out of 30.',
        notes: [
          'Three marks out of 10 are added. In the results that print every mark, from 1991, there are five judges'
            + ' and the highest and the lowest are left out.',
          'The title was still the sum of three routines: 107.3 points won the Worlds of 1982, against 79.7 in 1980.',
        ],
        sources: ['europeans', 'worlds'],
      },
    },
    {
      year: 1994,
      easy: 'The bed becomes a net of thin strings.',
      detail: {
        before: 'Bands 13 mm wide and, since 1976, 6 mm.',
        after: 'Strings of 6×4 mm.',
        sources: ['beds'],
      },
    },
    {
      year: 1999,
      easy: 'Trampoline joins the gymnastics federation, one year before its first Olympic Games.',
      detail: {
        before: 'Run by its own federation, the FIT.',
        after: 'A discipline of the FIG since 1 January 1999.',
        sources: ['history'],
      },
    },
  ],
  dawn: [
    {
      year: 2000,
      easy: 'Trampoline becomes an Olympic event in Sydney.',
      detail: {
        notes: ['Twelve women and twelve men. Two routines in qualification, then a final of eight.'],
        sources: ['games'],
      },
    },
    {
      year: 2000,
      easy: 'The final starts from zero. One routine decides everything.',
      detail: {
        before: 'The two qualification routines and the final were added up: 111.0 points won the Worlds of 1999.',
        after: 'Only the routine of the final counts: 41.7 won in Sydney and 43.5 at the Worlds of 2001.',
        notes: [
          'It had been tried in 1993 and 1994. In 1995 most people at a technical forum of the federation wanted it for good.',
          'The Europeans of 2000 still added three routines. From 2002 their final also starts from zero.',
        ],
        sources: ['games', 'worlds', 'europeans', 'fit1995'],
      },
    },
    {
      year: 2001,
      easy: 'Every somersault is worth more, so hard routines score higher.',
      why: { none: true },
      detail: {
        before: 'A somersault 0.4, a double 0.8, a piked double 1.0.',
        after: 'A somersault 0.5, a double 1.0, a piked double 1.2.',
        notes: ['The best difficulty of the men’s finals goes from 14.0 in Sydney 2000 to 16.3 in 2002.'],
        sources: ['tables2005', 'timeline', 'games', 'europeans'],
      },
    },
    {
      year: 2005,
      easy: 'Hard skills also count in the first routine.',
      why: { none: true },
      detail: {
        before: 'First routine judged only on execution: the best mark in Athens 2004 was 28.3, out of 30.',
        after: 'The difficulty of two skills is added: the best mark in Beijing 2008 was 31.2.',
        notes: ['From 2009 the results print it apart: usually close to 2.8 points, 4.2 at most.'],
        sources: ['study2005', 'games', 'worlds'],
      },
    },
    {
      year: 2009,
      easy: 'Triple somersaults are worth a little more.',
      why: { none: true },
      detail: {
        before: 'A triple 1.5, or 1.7 in pike or straight position.',
        after: 'A triple 1.6, or 1.9 in pike or straight position. A quadruple 2.2.',
        notes: ['These values stayed until 2024.'],
        sources: ['code2010', 'code2022'],
      },
    },
    {
      year: 2010,
      easy: 'The strings of the bed get even thinner and athletes fly higher.',
      detail: {
        before: 'Strings of 6×4 mm.',
        after: 'Strings of 4×4 mm.',
        sources: ['beds'],
      },
    },
  ],
  hangtime: [
    {
      year: 2011,
      easy: 'Time of flight now counts. The longer you stay in the air, the more points you get.',
      detail: {
        before: 'Score = difficulty + execution.',
        after: 'Score = difficulty + execution + time of flight.',
        notes: [
          'It is the sum of the time in the air of the ten skills. Contact with the bed is not counted.'
            + ' One second is one point.',
          'Measured electronically to a thousandth of a second and rounded down to the nearest 0.005.',
        ],
        examples: [
          ['Dmitrii Ushakov, World final 2010', { D: 16.4, E: 24.9 }, 41.3],
          ['Dmitrii Ushakov, European final 2012', { D: 17.1, E: 25.4, T: 17.805 }, 60.305],
        ],
        sources: ['code2013', 'worlds', 'europeans'],
      },
    },
    {
      year: 2013,
      easy: 'One judge who gets it wrong can no longer change the result so easily.',
      why: {
        text: 'To find judging mistakes and cheating, and to make one mistake weigh much less.',
        source: 'kunze2014',
      },
      detail: {
        before: 'Five judges: the highest and the lowest mark out, the other three added.',
        after: 'For each skill, the middle one of the five deductions counts, three times.',
        notes: ['Execution stays out of 30. The results show it: from 2013 to 2016 every execution mark divides by three.'],
        sources: ['kunze2014', 'worlds', 'europeans'],
      },
    },
    {
      year: 2013,
      easy: 'The World Championships get a semifinal.',
      why: {
        text: 'To take pressure off and give strong countries, with more than two good athletes, another chance to reach the final.',
        source: 'kunze2014',
      },
      detail: {
        before: 'The best eight of qualification went straight to the final.',
        after: 'The best 24 jump one more routine, and the best eight of those go to the final.',
        notes: [
          'At most three athletes of a country among the 24, and two in the final.',
          'The semifinal and the final both start from zero. The code calls the semifinal “Round 2”.',
        ],
        sources: ['code2013'],
      },
    },
  ],
  bullseye: [
    {
      year: 2017,
      easy: 'Where you land now counts. The closer to the cross, the more points.',
      why: {
        text: 'Drifting to the side is the most dangerous mistake for the athlete, and the hardest one for a judge to see.',
        source: 'kunze2014',
      },
      detail: {
        before: 'Score = difficulty + execution + time of flight.',
        after: 'Score = difficulty + execution + time of flight + horizontal displacement.',
        notes: [
          'Horizontal displacement starts at 10. Each of the ten landings can lose up to 0.3, depending on the zone of the bed.',
          'It is measured electronically. Without the device, judges decide from the video.',
        ],
        sources: ['code2017', 'code2022'],
      },
    },
    {
      year: 2017,
      easy: 'Clean jumping weighs less than before, because landing in the middle has its own mark.',
      detail: {
        before: 'Execution out of 30: five judges, the middle mark of each skill times three.',
        after: 'Execution out of 20: six judges, the two middle marks added.',
        examples: [
          ['Dmitrii Ushakov, World final 2015', { D: 17.1, E: 25.8, T: 18.325 }, 61.225],
          ['Dmitrii Ushakov, World final 2017', { D: 17.3, E: 17.4, T: 17.955, H: 9.35 }, 62.005],
        ],
        sources: ['code2013', 'code2017', 'worlds'],
      },
    },
    {
      year: 2017,
      easy: 'The first routine gets harder: four skills count for difficulty, not two.',
      detail: {
        before: 'Two skills counted. The highest difficulty we have on record is 4.3, in 2014.',
        after: 'Four skills count. The highest is 6.9.',
        notes: [
          'The code leaves the number to the technical committee. Two and four are what the results show.',
          'Athletes still chose a safer first routine to fly higher and cleaner. That is why its records are kept apart.',
        ],
        sources: ['code2017', 'worlds'],
      },
    },
  ],
  allout: [
    {
      year: 2022,
      easy: 'The easier first routine is gone. Athletes jump two full routines and only the better one counts.',
      detail: {
        before: 'A first routine with special requirements and a free one, added up.',
        after: 'Two free routines. The higher score counts.',
        notes: ['Juniors and the younger age groups keep the first routine with special requirements, and both routines count.'],
        sources: ['code2022'],
      },
    },
    {
      year: 2022,
      easy: 'The semifinal becomes a second qualification. The bigger the competition, the more athletes get in.',
      detail: {
        before: 'At the Worlds, always 24 athletes.',
        after: '24 athletes when 48 or more enter, 16 when 32 to 47 enter, and no second round below 32.',
        notes: [
          'One routine, starting from zero. At most three athletes of a country.',
          'The winner of each group goes to the final. The ranking of the round gives the other places.',
          'Final: eight athletes, at most two of a country, one routine from zero.',
        ],
        sources: ['code2022'],
      },
    },
  ],
  quad: [
    {
      year: 2025,
      easy: 'Harder jumps earn a bonus, above all quadruple somersaults and triples with many twists.',
      why: {
        text: 'Almost everyone was jumping the same routine. Skills that were worth too little are worth more, so there is more variety.',
        source: 'news2025',
      },
      detail: {
        before: 'Double 1.0, triple 1.6, quadruple 2.2, and 0.1 for every half twist.',
        after: 'The same values, plus a bonus for going backwards and for extra twists.',
        notes: [
          'Backward: +0.1 for a double, +0.2 for a triple, +0.3 for a quadruple.',
          'Double with more than two twists: +0.1 for each extra half twist.',
          'Triple with more than one twist: +0.2 for each extra half twist.',
          'Quadruple with twist: +0.2 for each half twist.',
          'A backward triple in pike position goes from 1.9 to 2.1.',
        ],
        sources: ['code2022', 'code2025'],
      },
    },
    {
      year: 2025,
      easy: 'A routine full of triple somersaults earns extra points.',
      detail: {
        before: 'No bonus for the routine as a whole.',
        after: '+0.3 for each different triple or quadruple beyond the second for women and beyond the fifth for men.',
        examples: [
          ['Ivan Litvinovich, Olympic final 2024', { D: 18.4, E: 16.7, T: 18.49, H: 9.5 }, 63.09],
          ['Ivan Litvinovich, World final 2026', { D: 21.2, E: 17.7, T: 17.9, H: 9.5 }, 66.3],
        ],
        sources: ['code2025', 'games', 'worlds'],
      },
    },
  ],
};
