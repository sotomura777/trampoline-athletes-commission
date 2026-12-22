// The fixed page of each era: how a routine was scored, the records, who won most and every European champion.
// What changed in each era is in changes.js. Individual trampoline, athletes of European federations.
// Champions: published lists of the Games, Worlds and Europeans.
// Records: free routines of any round of the Games, Worlds, Europeans and World Cups, read in the official result books.
const ERAS_PATH = '/eras';
const DATA = {
  pioneer: {
    score: [
      ['D', 'Difficulty'],
      ['E', 'Execution, out of 30'],
    ],
    records: [
      ['score', '39.8', 'Irina Karavaeva, Porto 1994', '41.0', 'Alexander Moskalenko, Porto 1994'],
    ],
    recordsNote: 'Final of the World Championships of 1994, which started from zero. The results of the older years are not all complete.',
    titles: [
      T(1969, 'E', 'Ute Czech, FRG', 'Paul Luxon, GBR'),
      T(1971, 'E', 'Margarete Duell, FRG', 'Paul Luxon, GBR'),
      T(1972, 'W', '', 'Paul Luxon, GBR'),
      T(1973, 'E', 'Olga Starikova, URS', 'Richard Tison, FRA'),
      T(1974, 'W', '', 'Richard Tison, FRA'),
      T(1975, 'E', 'Svetlana Levina, URS', 'Evgeni Jakovenko, URS'),
      T(1976, 'W', 'Svetlana Levina, URS', 'Eugeni Janes, URS & Richard Tison, FRA'),
      T(1977, 'E', 'Victoria Belyayeva, URS', 'Eugeni Janes, URS'),
      T(1978, 'W', 'Tatiana Anismova, URS', 'Eugeni Janes, URS'),
      T(1979, 'E', 'Ludmilla Karpova, URS', 'Stewart Matthews, GBR'),
      T(1980, 'W', 'Ruth Keller, SUI', 'Stewart Matthews, GBR'),
      T(1981, 'E', 'Ruth Keller, SUI', 'Carl Furrer, GBR'),
      T(1982, 'W', 'Ruth Keller, SUI', 'Carl Furrer, GBR'),
      T(1983, 'E', 'Andrea Holmes, GBR & Susan Shotton, GBR', 'Igor Bogachev, URS'),
      T(1984, 'W', 'Susan Shotton, GBR', 'Lionel Pioline, FRA'),
      T(1985, 'E', 'Andrea Holmes, GBR', 'Vadim Krasnochapka, URS'),
      T(1986, 'W', 'Tatiana Lushina, URS', 'Lionel Pioline, FRA'),
      T(1987, 'E', 'Elena Kolomeets, URS', 'Vadim Krasnochapka, URS'),
      T(1988, 'W', 'Rusudan Khoperia, URS', 'Vadim Krasnochapka, URS'),
      T(1989, 'E', 'Tatiana Lushina, URS', 'Alexander Moskalenko, URS'),
      T(1990, 'W', 'Yelena Merkulova, URS', 'Alexander Moskalenko, URS'),
      T(1991, 'E', 'Andrea Holmes, GBR', 'Alexander Moskalenko, URS'),
      T(1992, 'W', 'Yelena Merkulova, RUS', 'Alexander Moskalenko, RUS'),
      T(1993, 'E', 'Susan Challis, GBR', 'Fabrice Schwertz, FRA'),
      T(1994, 'W', 'Irina Karavaeva, RUS', 'Alexander Moskalenko, RUS'),
      T(1995, 'E', 'Irina Karavaeva, RUS', 'Dimitri Polyarush, BLR'),
      T(1996, 'W', 'Tatyana Kovaleva, RUS', 'Dimitri Polyarush, BLR'),
      T(1997, 'E', 'Galina Lebedeva, BLR', 'David Martin, FRA'),
      T(1998, 'W', 'Irina Karavaeva, RUS', 'German Khnytchev, RUS'),
      T(1998, 'E', 'Anna Dogonadze, GER', 'German Khnytchev, RUS'),
      T(1999, 'W', 'Irina Karavaeva, RUS', 'Alexander Moskalenko, RUS'),
    ],
  },
  dawn: {
    score: [
      ['D', 'Difficulty'],
      ['E', 'Execution, out of 30'],
    ],
    records: [
      ['score', '41.3', 'Irina Karavaeva, Hannover 2003', '43.5', 'Alexander Moskalenko, Odense 2001'],
    ],
    recordsNote: 'Any round of the big events. Some competitions of these years only have the final printed.',
    titles: [
      T(2000, 'O', 'Irina Karavaeva, RUS', 'Alexander Moskalenko, RUS'),
      T(2000, 'E', 'Irina Karavaeva, RUS', 'German Khnytchev, RUS'),
      T(2001, 'W', 'Anna Dogonadze, GER', 'Alexander Moskalenko, RUS'),
      T(2002, 'E', 'Natalia Chernova, RUS', 'Alexander Moskalenko, RUS'),
      T(2003, 'W', '', 'Henrik Stehlik, GER'),
      T(2004, 'O', 'Anna Dogonadze, GER', 'Yuriy Nikitin, UKR'),
      T(2004, 'E', 'Irina Karavaeva, RUS', 'Yuriy Nikitin, UKR'),
      T(2005, 'W', 'Irina Karavaeva, RUS', 'Alexander Rusakov, RUS'),
      T(2006, 'E', 'Irina Karavaeva, RUS', 'Alexander Rusakov, RUS'),
      T(2007, 'W', 'Irina Karavaeva, RUS', ''),
      T(2008, 'E', 'Irina Karavaeva, RUS', 'Yuriy Nikitin, UKR'),
      T(2010, 'E', 'Irina Karavaeva, RUS', 'Grégoire Pennes, FRA'),
    ],
  },
  hangtime: {
    score: [
      ['D', 'Difficulty'],
      ['E', 'Execution, out of 30'],
      ['T', 'Time of flight, in seconds', 1],
    ],
    records: [
      ['score', '56.675', 'Tatsiana Piatrenia, Odense 2015', '61.9', 'Dmitrii Ushakov, London 2012'],
      ['D', '15.2', 'Pamela Clark, Odense 2015', '17.8', 'Dmitrii Ushakov, Valladolid 2016'],
      ['E', '25.8', 'Tatsiana Piatrenia, Odense 2015', '26.7', 'Uladzislau Hancharou, Odense 2015'],
      ['T', '16.875', 'Susana Kochesok, Valladolid 2016', '18.405', 'Andrey Yudin, Odense 2015'],
    ],
    recordsNote: 'Full routines only. In much easier ones, with a difficulty below 10, Artsiom Zhuk flew for 18.785 seconds'
      + ' and Nana Gogashvili had 26.1 for execution, both in Valladolid 2016.',
    titles: [
      T(2012, 'E', 'Tatsiana Piatrenia, BLR', 'Dmitrii Ushakov, RUS'),
      T(2014, 'E', 'Hanna Harchonak, BLR', 'Uladzislau Hancharou, BLR'),
      T(2016, 'E', 'Yana Pavlova, RUS', 'Uladzislau Hancharou, BLR'),
      T(2016, 'O', '', 'Uladzislau Hancharou, BLR'),
    ],
  },
  bullseye: {
    score: [
      ['D', 'Difficulty'],
      ['E', 'Execution, now out of 20', 1],
      ['H', 'Horizontal displacement, out of 10', 1],
      ['T', 'Time of flight, in seconds'],
    ],
    records: [
      ['score', '57.635', 'Yana Pavlova, Loulé 2017', '62.945', 'Ivan Litvinovich, Sochi 2021'],
      ['D', '15.4', 'Yana Pavlova, Baku 2018', '18.2', 'Andrey Yudin, St Petersburg 2018, and Ivan Litvinovich, Tokyo 2021'],
      ['E', '17.1', 'Maryia Makharynskaya, Baku 2018', '17.4', 'Dmitrii Ushakov, Sofia 2017'],
      ['T', '16.57', 'Anhelina Khatsian, Sofia 2017', '18.285', 'Ivan Litvinovich, Sochi 2021'],
      ['H', '9.9', 'Anna Kornetskaia, Brescia 2021, and Luba Golovina, Baku 2021', '9.9', 'Allan Morante, St Petersburg 2018'],
    ],
    recordsNote: 'Full routines only. In a much easier one, with a difficulty of 8.6, Nana Gogashvili had 17.2 for execution'
      + ' in Sochi 2021.',
    titles: [
      T(2017, 'W', 'Tatsiana Piatrenia, BLR', ''),
      T(2018, 'E', 'Yana Pavlova, RUS', 'Diogo Ganchinho, POR'),
      T(2021, 'E', 'Iana Lebedeva, RUS', 'Aleh Rabtsau, BLR'),
      T(2021, 'O', '', 'Ivan Litvinovich, BLR'),
      T(2021, 'W', 'Bryony Page, GBR', ''),
    ],
  },
  allout: {
    score: [
      ['D', 'Difficulty'],
      ['E', 'Execution, out of 20'],
      ['H', 'Horizontal displacement, out of 10'],
      ['T', 'Time of flight, in seconds'],
    ],
    records: [
      ['score', '57.21', 'Bryony Page, Birmingham 2023', '63.42', 'Ivan Litvinovich, Paris 2024'],
      ['D', '15.8', 'Bryony Page, Birmingham 2023', '18.5', 'Zak Perzamanos, Paris 2024'],
      ['E', '17.4', 'Iana Lebedeva, Coimbra 2024', '17.0', 'Mihael Mitev, Arosa 2022'],
      ['T', '16.56', 'Viyaleta Bardzilouskaya, Paris 2024', '18.64', 'Stanislau Yaskevich, Arosa 2024, and Ivan Litvinovich, Coimbra 2024'],
      ['H', '10.0', 'Bryony Page, Sofia 2022', '9.8', 'Andrew Stamp, Sofia 2022, and eight more'],
    ],
    recordsNote: 'Full routines only. In a much easier one, with a difficulty of 8.1, Luba Golovina had 18.0 for execution'
      + ' in Rimini 2022.',
    titles: [
      T(2022, 'E', 'Bryony Page, GBR', 'Allan Morante, FRA'),
      T(2023, 'W', 'Bryony Page, GBR', ''),
      T(2024, 'E', 'Bryony Page, GBR', 'Pedro Ferreira, POR'),
      T(2024, 'O', 'Bryony Page, GBR', 'Ivan Litvinovich, BLR'),
    ],
  },
  quad: {
    score: [
      ['D', 'Difficulty, with new values', 1],
      ['E', 'Execution, out of 20'],
      ['H', 'Horizontal displacement, out of 10'],
      ['T', 'Time of flight, in seconds'],
    ],
    records: [
      ['score', '59.35', 'Iana Lebedeva, Nanjing 2026', '67.29', 'Ivan Litvinovich, Pamplona 2025'],
      ['D', '16.3', 'Seljan Mahsudova, Coimbra 2025', '24.3', 'Gabriel Albuquerque, Nanjing 2026'],
      ['E', '18.3', 'Iana Lebedeva, Nanjing 2026', '18.2', 'Ivan Litvinovich, Coimbra 2025, and Stanislau Yaskevich, Portimão 2026'],
      ['T', '16.74', 'Mariia Mikhailova, Arosa 2026', '18.51', 'Stanislau Yaskevich, Coimbra 2026'],
      ['H', '9.9', 'Silvia Coluzzi, Coimbra 2025, and Michaela Jurickova, Arosa 2026', '10.0', 'Andrei Builou, Nanjing 2026'],
    ],
    titles: [T(2026, 'E', 'Anzhela Bladtseva, RUS', 'Ivan Litvinovich, BLR'), T(2026, 'W', '', 'Ivan Litvinovich, BLR')],
    open: 1,
  },
};
