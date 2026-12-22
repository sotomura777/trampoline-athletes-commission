// The story of each era as beats. One beat = one jump of the athlete on screen.
// kind: open (title of the era), feat (a moment), rule (who ruled it and the records of the era)
// who: the athletes on screen {id: World Gymnastics id (for the photo), name, trick, top: leotard colour, hair, woman}
const RED = '#e60046',
  BLUE = '#2348ff',
  SKY = '#58b6ff',
  GREEN = '#13a870',
  GOLD = '#ffb800',
  NAVY = '#0a0f3c';
const ERAS = [
  {
    id: 'pioneer',
    name: 'Pioneer Era',
    from: 1964,
    to: 1999,
    beats: [
      {
        kind: 'open',
        line: 'A woven bed, a handful of nations and no Olympic dream yet.',
        who: [{ trick: 'straight', top: NAVY, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 1964,
        title: 'It starts at the Royal Albert Hall',
        text: 'London hosts the first World Championships. A routine is judged on two things only: how hard it is, and how clean.',
        who: [{ trick: 'pike', top: NAVY, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 1972,
        title: 'Europe gets its first world champion',
        text: 'The Americans had won every men’s title so far. Then Paul Luxon, of Great Britain, takes it.',
        who: [{ name: 'Paul Luxon', trick: 'tuck', top: '#8b93c9', hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 1994,
        title: 'Three in a row, then he walks away',
        text: 'Alexander Moskalenko wins the Worlds in 1990, 1992 and 1994 and retires. When trampoline is promised a place at the Olympic Games, he comes back, and in 1999 he is world champion again.',
        who: [{ name: 'Alexander Moskalenko', trick: 'straight', top: '#8b93c9', hair: 'short' }],
      },
      {
        kind: 'rule',
        who: [
          {
            id: 697, name: 'Irina Karavaeva',
            note: '3 world titles and 1 European',
            trick: 'up',
            top: '#8b93c9',
            hair: 'bun',
            woman: 1,
          },
          {
            name: 'Alexander Moskalenko',
            note: '4 world titles and 2 European',
            trick: 'up',
            top: NAVY,
            hair: 'short',
          },
        ],
        records: [],
        foot: 'Scores from before 2000 are not in our database yet.',
      },
    ],
  },
  {
    id: 'dawn',
    name: 'Olympic Dawn',
    from: 2000,
    to: 2010,
    beats: [
      {
        kind: 'open',
        line: 'The whole world is finally watching.',
        who: [{ trick: 'straight', top: RED, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2000,
        title: 'The first Olympic champions',
        text: 'Sydney. Irina Karavaeva and Alexander Moskalenko become the first two people ever to win Olympic gold on a trampoline.',
        who: [
          { id: 697, name: 'Irina Karavaeva', trick: 'pike', top: RED, hair: 'bun', woman: 1 },
          { name: 'Alexander Moskalenko', trick: 'pike', top: RED, hair: 'short' },
        ],
      },
      {
        kind: 'feat',
        year: 2001,
        title: 'The gold she gave back',
        text: 'Karavaeva is named world champion because of a judging mistake. She hands the medal to Anna Dogonadze, the rightful winner, and receives the International Fair Play award.',
        who: [
          { id: 697, name: 'Irina Karavaeva', trick: 'up', top: RED, hair: 'bun', woman: 1 },
          { id: 18489, name: 'Anna Dogonadze', trick: 'up', top: NAVY, hair: 'tail', woman: 1 },
        ],
      },
      {
        kind: 'feat',
        year: 2004,
        title: 'The master is beaten',
        text: 'Athens. Yuriy Nikitin wins with 41.5 and Moskalenko, in his last Games, takes silver. Dogonadze becomes Olympic champion.',
        who: [{ name: 'Yuriy Nikitin', trick: 'tuck', top: BLUE, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2010,
        title: 'A new bed, a higher sky',
        text: 'The 4×4 mm string bed becomes the competition standard. It throws athletes higher, and the rules will soon have to answer.',
        who: [{ trick: 'straight', top: NAVY, hair: 'tail', woman: 1 }],
      },
      {
        kind: 'rule',
        who: [
          {
            id: 697, name: 'Irina Karavaeva',
            note: '1 Olympic, 2 world and 5 European titles',
            trick: 'up',
            top: RED,
            hair: 'bun',
            woman: 1,
          },
          {
            name: 'Alexander Moskalenko',
            note: '1 Olympic, 1 world and 1 European title',
            trick: 'up',
            top: RED,
            hair: 'short',
          },
        ],
        records: [['Best score', '41.3', 'Irina Karavaeva, 2003', '43.5', 'Alexander Moskalenko, 2001']],
      },
    ],
  },
  {
    id: 'hangtime',
    name: 'Hang Time Era',
    from: 2011,
    to: 2016,
    beats: [
      {
        kind: 'open',
        line: 'The clock joins the judges. Every tenth of a second in the air is worth points.',
        who: [{ trick: 'straight', top: BLUE, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2012,
        title: 'Second in London, first in Europe',
        text: 'Dmitrii Ushakov scores 61.769 in the Olympic final and takes silver. No European beats that score for the rest of the era.',
        who: [{ name: 'Dmitrii Ushakov', trick: 'pike', top: RED, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2015,
        title: '18.4 seconds in the air',
        text: 'Ten jumps in the World final in Odense. Andrey Yudin spends more than eighteen seconds of them flying, the longest full routine of the era.',
        who: [{ name: 'Andrey Yudin', trick: 'straight', top: RED, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2016,
        title: 'The streak ends in Rio',
        text: 'China had not lost an Olympic or world men’s title for nine years. Uladzislau Hancharou, twenty years old, ends it, only months after his second European title.',
        who: [{ id: 27967, name: 'Uladzislau Hancharou', trick: 'tuck', top: GREEN, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2016,
        title: 'Britain’s first Olympic medal',
        text: 'On the day before, Bryony Page wins silver, the first Olympic trampoline medal for Great Britain. It is not the last we hear of her.',
        who: [{ id: 30152, name: 'Bryony Page', trick: 'pike', top: BLUE, hair: 'tail', woman: 1 }],
      },
      {
        kind: 'rule',
        who: [
          { name: 'Yana Pavlova', note: 'European champion 2016', trick: 'up', top: RED, hair: 'bun', woman: 1 },
          {
            id: 27967, name: 'Uladzislau Hancharou',
            note: '1 Olympic and 2 European titles',
            trick: 'up',
            top: GREEN,
            hair: 'short',
          },
        ],
        records: [
          ['Best score', '56.675', 'Tatsiana Piatrenia, 2015', '61.9', 'Dmitrii Ushakov, 2012'],
          ['Highest difficulty', '15.2', 'Pamela Clark, 2015', '17.8', 'Dmitrii Ushakov, 2016'],
          ['Time of flight', '16.875', 'Susana Kochesok, 2016', '18.405', 'Andrey Yudin, 2015'],
        ],
      },
    ],
  },
  {
    id: 'bullseye',
    name: 'Bullseye Era',
    from: 2017,
    to: 2021,
    beats: [
      {
        kind: 'open',
        line: 'High is not enough any more. Now you have to land on the cross.',
        who: [{ trick: 'straight', top: RED, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2017,
        title: 'Ten years later, a European again',
        text: 'Sofia. Tatsiana Piatrenia becomes world champion, the first European woman to do it since 2007.',
        who: [{ name: 'Tatsiana Piatrenia', trick: 'pike', top: GREEN, hair: 'bun', woman: 1 }],
      },
      {
        kind: 'feat',
        year: 2018,
        title: 'Ganchinho takes Europe',
        text: 'Baku. Diogo Ganchinho, of Portugal, wins the European title with 60.13.',
        who: [{ name: 'Diogo Ganchinho', trick: 'tuck', top: RED, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2021,
        title: '9.9 out of 10',
        text: 'Ten landings, almost all of them on the cross. At the Worlds in Baku, Luba Golovina and Allan Morante get as close to perfect as anyone in this era.',
        who: [
          { name: 'Luba Golovina', trick: 'straight', top: '#fff', hair: 'bun', woman: 1 },
          { name: 'Allan Morante', trick: 'straight', top: NAVY, hair: 'short' },
        ],
      },
      {
        kind: 'feat',
        year: 2021,
        title: 'Tokyo crowns a new king',
        text: 'Ivan Litvinovich wins the Olympic title with 61.715. Belarus has won it twice in a row, with two different men.',
        who: [{ id: 67041, name: 'Ivan Litvinovich', trick: 'tuck', top: GREEN, hair: 'short' }],
      },
      {
        kind: 'rule',
        who: [
          { id: 30152, name: 'Bryony Page', note: 'World champion 2021', trick: 'up', top: '#fff', hair: 'tail', woman: 1 },
          { id: 67041, name: 'Ivan Litvinovich', note: 'Olympic champion, Tokyo', trick: 'up', top: GREEN, hair: 'short' },
        ],
        records: [
          ['Best score', '57.635', 'Yana Pavlova, 2017', '62.945', 'Ivan Litvinovich, 2021'],
          ['Highest difficulty', '15.4', 'Yana Pavlova, 2018', '18.2', 'Andrey Yudin, 2018, and Ivan Litvinovich, 2021'],
          ['Closest to the cross', '9.9', 'Anna Kornetskaia, 2021, and Luba Golovina, 2021', '9.9', 'Allan Morante, 2018'],
        ],
      },
    ],
  },
  {
    id: 'allout',
    name: 'All-Out Era',
    from: 2022,
    to: 2024,
    beats: [
      {
        kind: 'open',
        line: 'No more easy first routine. Two routines, both at full power.',
        who: [{ photo: 'double' }],
      },
      {
        kind: 'feat',
        year: 2024,
        title: 'Champion of Europe, at home',
        text: 'Guimarães. In front of a Portuguese crowd, Pedro Ferreira wins the European title with 59.160 and the longest time of flight of the final. Diogo Abreu joins him on the podium.',
        who: [{ name: 'Pedro Ferreira', photo: 'portrait' }],
      },
      {
        kind: 'feat',
        year: 2024,
        title: 'The full set',
        text: 'Silver in Rio, bronze in Tokyo and now gold in Paris. Bryony Page is Olympic champion, one year after winning the Worlds at home in Birmingham.',
        who: [{ id: 30152, name: 'Bryony Page', trick: 'pike', top: NAVY, hair: 'tail', woman: 1 }],
      },
      {
        kind: 'feat',
        year: 2024,
        title: 'No man had ever done it twice',
        text: 'Ivan Litvinovich keeps his Olympic title with 63.090, the first man to win trampoline gold at two Games.',
        who: [{ id: 67041, name: 'Ivan Litvinovich', trick: 'tuck', top: NAVY, hair: 'short' }],
      },
      {
        kind: 'rule',
        who: [
          {
            id: 30152, name: 'Bryony Page',
            note: '1 Olympic, 1 world and 2 European titles',
            trick: 'up',
            top: NAVY,
            hair: 'tail',
            woman: 1,
          },
          { id: 67041, name: 'Ivan Litvinovich', note: 'Olympic champion, Paris', trick: 'up', top: NAVY, hair: 'short' },
        ],
        records: [
          ['Best score', '57.21', 'Bryony Page, 2023', '63.42', 'Ivan Litvinovich, 2024'],
          ['Highest difficulty', '15.8', 'Bryony Page, 2023', '18.5', 'Zak Perzamanos, 2024'],
          ['Time of flight', '16.56', 'Viyaleta Bardzilouskaya, 2024', '18.64', 'Stanislau Yaskevich, 2024, and Ivan Litvinovich, 2024'],
        ],
      },
    ],
  },
  {
    id: 'quad',
    name: 'Quad Era',
    from: 2025,
    to: 2028,
    beats: [
      {
        kind: 'open',
        line: 'Doubles, triples and quadruples are worth more than ever. This era is still being written.',
        who: [{ trick: 'tuck', top: RED, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2026,
        title: '24.3, a world record',
        text: 'At the World Championships in Nanjing, Gabriel Albuquerque, of Portugal, performs the most difficult routine ever scored under the new values.',
        who: [{ name: 'Gabriel Albuquerque', trick: 'tuck', top: RED, hair: 'short' }],
      },
      {
        kind: 'feat',
        year: 2026,
        title: 'Bladtseva flies past 58',
        text: 'Portimão. Anzhela Bladtseva is European champion with 58.68, the first to win the title under the new difficulty rules.',
        who: [{ name: 'Anzhela Bladtseva', trick: 'pike', top: '#fff', hair: 'bun', woman: 1 }],
      },
      {
        kind: 'feat',
        year: 2026,
        title: 'Twenty-one years of waiting',
        text: 'No European man had been world champion since 2005. Ivan Litvinovich wins in Nanjing with 66.30, the only title he was missing.',
        who: [{ id: 67041, name: 'Ivan Litvinovich', trick: 'tuck', top: GREEN, hair: 'short' }],
      },
      {
        kind: 'rule',
        who: [
          {
            name: 'Anzhela Bladtseva',
            note: 'European champion 2026',
            trick: 'up',
            top: '#fff',
            hair: 'bun',
            woman: 1,
          },
          {
            id: 67041, name: 'Ivan Litvinovich',
            note: 'World and European champion 2026',
            trick: 'up',
            top: GREEN,
            hair: 'short',
          },
        ],
        records: [
          ['Best score', '59.35', 'Iana Lebedeva, 2026', '67.29', 'Ivan Litvinovich, 2025'],
          ['Highest difficulty', '16.3', 'Seljan Mahsudova, 2025', '24.3', 'Gabriel Albuquerque, 2026'],
          ['Time of flight', '16.74', 'Mariia Mikhailova, 2026', '18.51', 'Stanislau Yaskevich, 2026'],
        ],
      },
    ],
  },
];
