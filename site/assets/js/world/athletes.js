// Athletes of the federations outside Europe. The page opens with the European ones (/data/athletes.js); this file, the list
// (/data/world/index.json) and the results of one athlete (/data/world_athletes/<wg_id>.json) are only downloaded when somebody asks.
// The page reads its athletes by position, so the new ones join the same lists in the same shape.
const RESULTS_SO_FAR = 7; // place of the number of results in an athlete: only the ones added here have it

async function read(address) {
  const answer = await fetch(address);
  // the hosting answers a missing file with the home page, not with an error
  if (!answer.ok || !answer.headers.get('content-type')?.includes('json')) throw new Error(`${address} did not open`);
  return answer.json();
}

let index = null;
let leaders = {};

function addAll(list, data, keys, plain) {
  leaders = list.leaders;
  list.athletes.forEach((athlete) => {
    data.A.push([athlete.id, athlete.name, athlete.country, athlete.gender, athlete.born || 0, athlete.retired || 0, athlete.first,
      athlete.results]);
    data.R.push([]);
    keys.push(plain(`${athlete.name} ${athlete.country}`));
  });
}

// adds everyone to the search, once. After a failed download the next call tries again.
export function addAthletes(data, keys, plain) {
  index ||= read('/data/world/index.json').then((list) => addAll(list, data, keys, plain)).catch((error) => {
    index = null;
    throw error;
  });
  return index;
}

function categoryNumber(data, category) {
  const known = data.K.indexOf(category);
  return known >= 0 ? known : data.K.push(category) - 1;
}

// the results of one athlete, and what else the page shows about them
export async function addResults(data, at) {
  const athlete = data.A[at];
  if (!athlete[RESULTS_SO_FAR] || data.R[at].length) return;
  const own = await read(`/data/world_athletes/${athlete[0]}.json`);
  data.R[at] = own.results.map((result) => [result.competition_id - 1, categoryNumber(data, result.category), result.final,
    result.final_score, result.qualification, result.qualification_score]);
  data.oneSource = { ...data.oneSource, [athlete[0]]: own.results.filter((result) => result.one_source) };
  Object.entries({ EF: 'completed_routines', WS: 'series_titles', QT: 'left_out', RF: 'form' }).forEach(([list, name]) => {
    if (own[name]) data[list][athlete[0]] = own[name];
  });
  data.best = { ...data.best, [athlete[0]]: own.best_results };
}

// the best athletes of the whole world in one discipline, as places in the list of athletes
export function leadersOf(data, discipline, gender, retired) {
  const group = leaders[`${discipline}-${gender === 'W' ? 'female' : 'male'}-${retired ? 'retired' : 'active'}`] || [];
  return group.map((wgId) => data.A.findIndex((athlete) => athlete[0] === wgId)).filter((place) => place >= 0);
}
