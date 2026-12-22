// Shared by the eras pages of every discipline: the competitions, the documents each fact was read in, and small helpers.
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const KIND = {
  O: ['Olympic Games', 'Olympic'],
  G: ['World Games', 'World Games'],
  W: ['World Championships', 'World'],
  E: ['European Championships', 'European'],
};
// null = we do not know who won; '' = the winner is not from a European federation
const champions = text => (text === null ? null : text ? text.split(' & ') : []);
const T = (year, kind, women, men) => ({ year, kind, women: champions(women), men: champions(men) });
const FIG_FILES = 'https://www.gymnastics.sport/publicdir/rules/files/';
const NEWS = 'https://www.gymnastics.sport/site/news/displaynews.php?urlNews=';
const SOURCE = {
  code2013: ['FIG Code of Points 2013-2016', 'https://nsv-trampolin.de/images/infos/cop_2013-2016_endg_fassung_engl_stand_feb_2013.pdf'],
  code2017: ['FIG Code of Points 2017-2020', 'https://agf.az/ups/files/rules/en_tra_cop_2017_2020.pdf'],
  code2022: ['FIG Code of Points 2022-2024', FIG_FILES + 'en_TRA%20CoP%202022-2024.pdf'],
  code2025: ['FIG Code of Points 2025-2028', FIG_FILES + 'en_1.1%20-%20TRA%20Code%20of%20Points%202025-2028.pdf'],
  beds: ['Eurotramp, company history', 'https://www.eurotramp.com/en/company/history/'],
  history: ['World Gymnastics, history of trampoline', 'https://www.gymnastics.sport/site/pages/disciplines/tra-history.php'],
  kunze2014: ['World Gymnastics, interview with Horst Kunze, 2014', NEWS + '936714'],
  roundtable2014: ['World Gymnastics, meeting of coaches and judges, 2014', NEWS + '948224'],
  athletes2018: ['World Gymnastics, meeting of the athletes, 2018', NEWS + '2314857'],
  equipment: ['World Gymnastics, how the equipment evolved, 2021', NEWS + '3067723'],
  goals2020: ['World Gymnastics, the goals of the new code, 2020', NEWS + '279950'],
  lambert2022: ['World Gymnastics, interview with Christophe Lambert, 2022', NEWS + '3604923'],
  final2022: ['World Gymnastics, the first Worlds with two finals, 2022', NEWS + '3640697'],
  news2025: ['World Gymnastics, what changes in the code of 2025', NEWS + '4402168'],
  dmt2005: ['Double mini rules 2005-2006, British technical committee', 'https://www.bounce.tc/DMT%20Difficulty%2005-06.pdf'],
  fit1995: ['FIT News, December 1995', 'https://www.acrobaticsports.com/_files/ugd/626666_28b2c2e6652346299fc3159242d81115.pdf'],
  tables2005: ['British guide to the code of 2005', 'http://www.trampoline.f9.co.uk/Code%20of%20Points.htm'],
  timeline: ['Tramplanet, history of trampoline', 'https://tramplanet.de/index.php/Geschichte.html'],
  study2005: ['Alto Rendimiento, how the code changed', 'https://altorendimiento.com/'
    + 'analisis-y-evolucion-del-codigo-de-puntuacion-del-trampolin-gimnastico-como-deporte-olimpico/'],
  code2010: ['FIG Code of Points, 2010 edition', 'https://www.readkong.com/page/2010-code-of-points-trampoline-gymnastics-3083151'],
  fit1994: ['Press information of the World Championships 1994, copied by a British club', 'https://brentwoodtc.org/trampoline_faqs.htm'],
  norms: ['FIG Apparatus Norms', 'https://www.gymnastics.sport/site/rules/'],
  worldGames: ['Results of the World Games'],
  europeans: ['Results of the European Championships'],
  worlds: ['Results of the World Championships'],
  games: ['Results of the Olympic Games'],
};
