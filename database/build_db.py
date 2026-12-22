"""Builds trampoline.sqlite from the collected CSV files. Run again whenever a CSV changes: the database is rebuilt from scratch.
Sources: World Gymnastics athlete profiles (data/), official European Championships result PDFs (stats/), acrobaticsports.com (partial)."""
import sqlite3, re, os, shutil, unicodedata, pandas as pd
from pathlib import Path
from build.average_by_period import save_average_by_period
from build.book_places import add_missing
from build.entries import save_entries, with_new_results
from build.exercises import save_exercises
from build.history import save_history, save_world_cup_titles
from build.junior_results import separate_juniors
from build.performances import save_performances
from build.represented import save_represented
from build.retired import mark_retired
from build.second_finals import use_second_finals
from build.same_athlete import join_second_profiles
from read_rules import european_federations, is_regional, rule_json, rule_rows
B=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=B+'trampoline.sqlite'; TMP=OUT+'.tmp'
if os.path.exists(TMP): os.remove(TMP)
db=sqlite3.connect(TMP)
na=lambda s: pd.to_numeric(s.replace('-',pd.NA),errors='coerce')
DISC={'Individual':'TRA','Synchro':'SYN','Double-Mini':'DMT','Tumbling':'TUM'}
def disc(c):
    team='Team' in c
    for k,v in DISC.items():
        if k in c or (k=='Individual' and 'Team Trampoline' in c): return v,team
    return None,team
def gen(c): return 'Women' if c.startswith('Women') else 'Men' if c.startswith('Men') else 'Mixed' if c.startswith('Mixed') else None
key=lambda s: re.sub(r'[^a-z]','',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower())
# athletes
idx=pd.read_csv(B+'data/worldgymnastics_tra_athletes_index.csv'); EU=european_federations()
# profiles and results of the athletes: the European federations and the retired in one file, everyone else in another
def both(name,**how): return pd.concat([pd.read_csv(f'{B}data/{name}{end}.csv',**how) for end in ('','_outside_europe')],ignore_index=True)
pro=both('worldgymnastics_tra_athletes_profiles')
ath=idx.rename(columns={'country':'country_code'}).merge(pro[['wg_id','country','year_of_birth']].rename(columns={'country':'country_name'}),on='wg_id',how='left')
ath['profile_downloaded']=ath.wg_id.isin(pro.wg_id).astype(int)
for row in rule_rows('represented_career.csv'): ath.loc[ath.wg_id==int(row['wg_id']),['country_code','profile_downloaded']]=row['country_code'],1
ath.to_sql('athletes',db,index=False)
# competitions + results
r=both('worldgymnastics_tra_results',dtype=str); r['year']=r.year.astype(int); r['wg_id']=r.wg_id.astype(int)
comp=r[['competition_family','year','event']].drop_duplicates().sort_values(['year','event']).reset_index(drop=True)
comp.insert(0,'competition_id',comp.index+1); comp['host_country_code']=comp.event.str.extract(r'\(([A-Z]{3})\)\s*$')[0]
comp=comp.rename(columns={'competition_family':'family','event':'name'})
LEVEL={row['family']:row['level'] for row in rule_rows('competition_levels.csv')}
comp['level']=comp.family.map(LEVEL).fillna('senior').where(~comp.name.str.contains('^Junior '),'junior')
comp.loc[(comp.level=='senior')&comp.name.map(is_regional),'level']='regional'
r=r.merge(comp.rename(columns={'family':'competition_family','name':'event'})[['competition_id','competition_family','year','event']],on=['competition_family','year','event'])
dg=r.category.map(disc); r['discipline']=[d for d,_ in dg]; r['is_team']=[int(t) for _,t in dg]; r['gender']=r.category.map(gen)
for c in ('rank_final','score_final','rank_qualif','score_qualif'): r[c]=na(r[c])
# results by event tell seniors from juniors where the profiles put both under one competition
SOURCES=Path(B)/'sources'
event_results=with_new_results(pd.read_csv(B+'data/worldgymnastics_event_results.csv'),SOURCES)
event_results['level']=event_results.age_category.map(lambda a:'senior' if 'Senior' in a else 'junior' if 'Junior' in a else 'age_group')
event_results['year']=event_results.start.str[:4].astype(int)
r,comp=separate_juniors(r,comp,event_results); comp.to_sql('competitions',db,index=False)
r['is_olympic_event']=r.category.isin(['Men Individual','Women Individual']).astype(int)
r[['wg_id','competition_id','category','discipline','gender','is_team','is_olympic_event','rank_final','score_final','rank_qualif','score_qualif']].to_sql('results',db,index=False)
# European Championships: every qualification routine with its score components
e=pd.read_csv(B+'stats/europeans_seniors_qualification_2016-2026.csv')
a=ath[ath.country_code.isin(EU)|(ath.status=='retired')].copy(); a['k']=(a.lastname.map(key)+a.firstname.map(key)); a['g']=a.gender.map({'male':'Men','female':'Women'})
look=a.drop_duplicates(['k','g'],keep=False).set_index(['k','g']).wg_id
def match(row):
    p=row.athlete.split(' '); k=key(' '.join(w for w in p if w.isupper()))+key(' '.join(w for w in p if not w.isupper()))
    return look.get((k,row.gender))
e['wg_id']=e.apply(match,axis=1).astype('Int64')
# Names shared by two athletes, settled by hand: (name, country) -> wg_id. Pedro Ferreira born 1997 (30376); the one born 2004 (82953) has no senior Europeans.
EUROPEANS_ALIAS={('FERREIRA Pedro','POR'):30376}
for (_n,_c),_w in EUROPEANS_ALIAS.items(): e.loc[(e.athlete==_n)&(e.noc==_c),'wg_id']=_w
e=e.rename(columns={'apparatus':'discipline','athlete':'athlete_name','noc':'country_code','routine':'routine_no','E':'execution','ToF':'time_of_flight','D':'difficulty','HD':'horizontal_displacement','routine_total':'total'})
# Completed routine (Pedro, 20/12): the files have no element count, so for TRAMPOLINE it is ESTIMATED from time of flight:
# complete when ToF >= 85% of the median ToF of the full routines (ToF > 10 s) of that championships and gender AND horizontal displacement > 8.0
# (HD cannot exceed the number of elements; no HD in 2016). Rule tightened 20/12 after Pedro spotted an 8-element routine counted as complete. Still an estimate: a 9-element routine can pass.
# Double mini and tumbling stay NULL until the result books give the elements of each pass.
COMPLETED=rule_json('completed_routine.json'); FULL_TOF,MEDIAN_TOF,MIN_HD=(COMPLETED[k] for k in ('time_of_flight_of_a_full_routine_above','share_of_median_time_of_flight','horizontal_displacement_above'))
_t=e.discipline=='TRA'; _med=e[_t&(e.time_of_flight>FULL_TOF)].groupby(['year','gender']).time_of_flight.median().rename('_m')
e=e.join(_med,on=['year','gender']); e['completed']=(((e.time_of_flight>=MEDIAN_TOF*e._m)&~(e.horizontal_displacement<=MIN_HD)).astype('Int64')).where(_t); e['completed_source']=pd.Series('estimated from time of flight and horizontal displacement',index=e.index).where(_t); e=e.drop(columns='_m')
CYCLES=rule_rows('olympic_cycles.csv')
def cycle_of_year(year): return next(f"{c['first_full_year']}-{c['last_year']}" for c in CYCLES if year<=int(c['last_year']))
e['olympic_cycle']=e.year.map(cycle_of_year)
# Until 2021 the FIRST trampoline qualification routine had special requirements (only some elements counted for difficulty): a simpler routine,
# with more time of flight, execution and HD. Flagged (compulsory=1) so it is kept apart from the free routines in averages, bests and records.
e['compulsory']=((e.discipline=='TRA')&(e.year<=COMPLETED['special_first_routine_until'])&(e.routine_no==1)).astype(int)
e.to_sql('europeans_qualification_routines',db,index=False)
# champions tables from acrobaticsports.com (first page of each table only)
pd.read_csv(B+'data/acrobaticsports_champions_PARTIAL.csv').to_sql('acrobaticsports_champions_partial',db,index=False)
# World Cup series: top 3 of each season and category from the official World Gymnastics World Ranking lists (rank 1 = series champion; a title shown apart, outside the importance ladder)
pd.read_csv(B+'data/world_cup_series_top3.csv').to_sql('world_cup_series_top3',db,index=False)
# results by event from the official World Gymnastics results pages (api/sportevents/<id>/results): qualification, SEMIFINAL and final rank and total score; one row per entry (a synchro pair or a team is one row, wg_ids joined by |)
event_results.to_sql('event_results',db,index=False)
save_entries(db,SOURCES)
use_second_finals(db,SOURCES)
save_history(db,SOURCES/'history',ath,comp)
add_missing(db,save_exercises(db,SOURCES/'exercises'),SOURCES/'competitions.csv')
join_second_profiles(db)
save_world_cup_titles(db)
save_represented(db)
mark_retired(db)
db.executescript('''
CREATE INDEX i_res_ath ON results(wg_id); CREATE INDEX i_res_comp ON results(competition_id); CREATE INDEX i_res_disc ON results(discipline,gender);
CREATE INDEX i_eur ON europeans_qualification_routines(year,discipline,gender); CREATE UNIQUE INDEX i_ath ON athletes(wg_id);
CREATE VIEW v_results AS SELECT a.lastname,a.firstname,a.country_code,a.year_of_birth,c.family,c.level,c.year,c.name AS competition,c.host_country_code,
  r.category,r.discipline,r.gender,r.is_team,r.is_olympic_event,r.rank_final,r.score_final,r.rank_qualif,r.score_qualif,r.wg_id,r.competition_id
  FROM results r JOIN athletes a USING(wg_id) JOIN competitions c USING(competition_id);
CREATE VIEW v_medals AS SELECT * FROM v_results WHERE rank_final BETWEEN 1 AND 3;
CREATE VIEW v_medals_senior AS SELECT * FROM v_medals WHERE level='senior';
CREATE VIEW v_europeans_best AS SELECT year,discipline,gender,athlete_name,country_code,wg_id,MAX(total) AS best_total,MAX(difficulty) AS best_difficulty,
  MAX(execution) AS best_execution,MAX(time_of_flight) AS best_time_of_flight,MAX(horizontal_displacement) AS best_horizontal_displacement,COUNT(*) AS routines
  FROM europeans_qualification_routines WHERE compulsory=0 GROUP BY year,discipline,gender,athlete_name,country_code;
CREATE VIEW v_europeans_best_special AS SELECT year,discipline,gender,athlete_name,country_code,wg_id,MAX(total) AS best_total,MAX(difficulty) AS best_difficulty,
  MAX(execution) AS best_execution,MAX(time_of_flight) AS best_time_of_flight,MAX(horizontal_displacement) AS best_horizontal_displacement,COUNT(*) AS routines
  FROM europeans_qualification_routines WHERE compulsory=1 GROUP BY year,discipline,gender,athlete_name,country_code;
CREATE TABLE sources(table_name TEXT,source TEXT,coverage TEXT,notes TEXT);
INSERT INTO sources VALUES
 ('athletes','World Gymnastics athlete search and profiles (gymnastics.sport)','All 9,420 trampoline gymnastics athletes; year of birth where the profile has it (European federations and all retired)','Personal biography text not stored; see profile_url'),
 ('results, competitions','World Gymnastics athlete profiles, Results tab','2000-2026, athletes with profile_downloaded=1 only','Rank and total score only. European Championships 2016 and 2022 are almost absent; World Championships 2024 nearly empty'),
 ('europeans_qualification_routines','Official result PDFs, European Gymnastics','Seniors, qualification, 2016-2026, individual TRA/DMT/TUM','2021 has counts only. No synchro, no finals. Execution scale of DMT/TUM changed after 2018'),
 ('acrobaticsports_champions_partial','acrobaticsports.com','First 12 rows of each table only','Not verified');
''')
# context: changes in the code, apparatus, competition format and calendar that affect how results are read (edit context_changes.csv)
pd.read_csv(B+'context_changes.csv').to_sql('context_changes',db,index=False)
# Efficiency and average score (trampoline, Europeans qualification): hit rate = completed routines / routines performed;
# the average counts completed routines only. period_type = year | cycle | all time.
_EFF="SELECT '{pt}' AS period_type,{pv} AS period,discipline,gender,athlete_name,country_code,wg_id,COUNT(*) AS routines,SUM(completed) AS completed_routines,ROUND(100.0*SUM(completed)/COUNT(*),1) AS hit_rate_pct,ROUND(AVG(CASE WHEN completed=1 THEN total END),3) AS avg_total_completed,MAX(completed_source) AS completed_source FROM europeans_qualification_routines WHERE completed IS NOT NULL GROUP BY {pv},discipline,gender,athlete_name,country_code"
db.executescript('CREATE VIEW v_efficiency AS '+' UNION ALL '.join(_EFF.format(pt=a,pv=b) for a,b in (('year','CAST(year AS TEXT)'),('cycle','olympic_cycle'),('all time',"'all time'")))+';')
# Efficiency over ALL major competitions (Pedro, 20/12: not only the Europeans qualification). TRAMPOLINE INDIVIDUAL, seniors.
# A routine = one exercise with its own score: every SEMIFINAL (Q2) and FINAL score of event_results (one exercise each), plus the Europeans qualification routines we have one by one.
# Qualification scores of other events are left out: they are the best of two exercises (2022+) or the sum of two (before), so a missed routine cannot be seen.
# Completed (ESTIMATED from the score): score >= 88% of the median of the better half of that event, category and phase. Scores of 0 or missing = not performed, not counted.
_mr=pd.read_sql("select event_id,year,event,category,wg_ids,gymnasts,country,score_semifinal,score_final from event_results where level='senior' and category in ('Men Individual','Women Individual') and wg_ids not like '%|%'",db)
_mr=_mr[_mr.event.str.contains('Olympiad|World Championships|World Cup|World Games|European Games|Asian Games|Championships')&~_mr.event.str.contains('Youth')]
_ph=[]
for _p in ('semifinal','final'):
    _x=_mr[_mr['score_'+_p]>0].rename(columns={'score_'+_p:'total'})[['event_id','year','event','category','wg_ids','gymnasts','country','total']].copy(); _x['phase']=_p
    _x['_m']=_x.groupby(['event_id','category']).total.transform(lambda v:v[v>=v.median()].median()); _x['completed']=(_x.total>=COMPLETED['share_of_median_score']*_x._m).astype(int); _x['completed_source']='estimated from the score of the phase'
    _ph.append(_x.drop(columns='_m'))
_x=pd.concat(_ph); _x['wg_id']=_x.wg_ids.astype(int); _x['gender']=_x.category.str.split().str[0]; _x=_x.rename(columns={'gymnasts':'athlete_name','country':'country_code'})
_q=pd.read_sql("select year,athlete_name,country_code,gender,wg_id,total,completed,completed_source,compulsory,difficulty,execution,time_of_flight,horizontal_displacement from europeans_qualification_routines where discipline='TRA' and completed is not null and wg_id is not null",db)
_q['phase']='qualification'; _q['event']='European Championships'; _q['event_id']=None
_K=['wg_id','athlete_name','country_code','gender','year','event_id','event','phase','total','completed','completed_source']
# Qualification exercises one by one from the result books (World Championships 2018-2026 so far; data/wg_events/parse_books.py): D, E, T (time of flight), H, total.
# Completed (ESTIMATED): time-of-flight score >= 85% of the median of the full exercises of that event and gender AND H score > 8.0 (same rule as the Europeans). Not performed exercises are not counted.
# Compulsory first exercises (until 2021) count for the hit rate but not for the average score (different scale).
_b=pd.read_csv(B+'data/worldgymnastics_qualification_exercises.csv'); _b=_b[(_b.performed==1)&(_b.n_values>=5)].copy()
_v=_b['values'].str.split(' ',expand=True).astype(float); _b['T']=_v[2]; _b['H']=_v[3]; _b['difficulty']=_v[0]; _b['execution']=_v[1]; _b['time_of_flight']=_v[2]; _b['horizontal_displacement']=_v[3]; _b['total']=_b.exercise_score
_b['_m']=_b[_b['T']>FULL_TOF].groupby(['event_id','gender'])['T'].median().reindex(pd.MultiIndex.from_frame(_b[['event_id','gender']])).values
_b['completed']=((_b['T']>=MEDIAN_TOF*_b._m)&(_b['H']>MIN_HD)).astype(int); _b['completed_source']='estimated from time of flight and horizontal displacement'
_ids=pd.read_sql("select event_id,upper(gymnasts) k,wg_ids from event_results where level='senior' and category in ('Men Individual','Women Individual')",db).drop_duplicates(['event_id','k'])
_b['k']=_b.athlete.str.upper(); _b=_b.merge(_ids,on=['event_id','k'],how='left'); _b=_b[_b.wg_ids.notna()].copy(); _b['wg_id']=_b.wg_ids.astype(int)
_b['phase']='qualification'; _b=_b.rename(columns={'athlete':'athlete_name','noc':'country_code'}); _b['compulsory']=((_b.year<=COMPLETED['special_first_routine_until'])&(_b.exercise==1)).astype(int)
_x['compulsory']=0; _K=_K+['compulsory','difficulty','execution','time_of_flight','horizontal_displacement']
for _c in _K[-4:]: _x[_c]=None
_q=pd.concat([_q[_K],_b[_K]])
_all=pd.concat([_x[_K],_q[_K]]); _all['discipline']='TRA'
# OLYMPIC CYCLE (Pedro, 20/12): a cycle ends with its Olympic Games. In an Olympic year, everything up to the closing day of the Games belongs to the
# cycle that ends there; everything after it already belongs to the next cycle (e.g. the World Championships of November 2021 are in the Paris cycle).
OLYMPIC_GAMES_END=[(c['last_day'],c['cycle']) for c in CYCLES]  # Los Angeles 2028: planned closing day
def _cycle(d):
    for end,lab in OLYMPIC_GAMES_END:
        if d<=end: return lab
    return 'after 2028'
_st=dict(db.execute("select event_id,min(start) from event_results group by 1").fetchall())
_all['date']=[_st.get(i) if i==i and i is not None else None for i in _all.event_id]
_all['date']=_all['date'].fillna(_all.year.astype(int).astype(str)+'-05-01')   # Europeans qualification rows have no event id: the Europeans are always held in spring, before the Games
_all['olympic_cycle']=_all['date'].map(_cycle)
_all.to_sql('major_routines',db,index=False)
save_average_by_period(db)
save_performances(db)
# One average only inside one year: a cycle or a career mixes scores under different rules (see average_by_period)
_AVG='ROUND(AVG(CASE WHEN completed=1 AND compulsory=0 THEN total END),3)'
_EFM="SELECT '{pt}' AS period_type,{pv} AS period,discipline,wg_id,COUNT(*) AS routines,SUM(completed) AS completed_routines,ROUND(100.0*SUM(completed)/COUNT(*),1) AS hit_rate_pct,{av} AS avg_total_completed,SUM(phase='final') AS finals,SUM(phase='semifinal') AS semifinals,SUM(phase='qualification') AS qualification_routines FROM major_routines GROUP BY {pv},discipline,wg_id"
db.executescript('CREATE VIEW v_efficiency_major AS '+' UNION ALL '.join(_EFM.format(pt=a,pv=b,av=_AVG if a=='year' else 'NULL') for a,b in (('year','CAST(year AS TEXT)'),('cycle','olympic_cycle'),('all time',"'all time'")))+';')
# Left out by the limit per country (Code of Points 1.2.6 and 1.2.9: 3 gymnasts / 2 pairs per federation in Q2, 2 gymnasts / 1 pair in the final).
# Detected in the results: the entry ranked better than the last one who went through, did not go through itself, and its federation already filled its places.
LIMIT=rule_json('country_limit.json')
_er2=pd.read_sql("select event_id,year,start,event,category,wg_ids,gymnasts,country,rank_qualif,rank_semifinal,rank_final from event_results where level='senior' and category not like '%Team%'",db)
_lo=[]
for (_e,_c),_g in _er2.groupby(['event_id','category']):
    _limit=LIMIT['pairs' if 'Synchro' in _c else 'individual']
    for _from,_to,_lim,_name in (('rank_qualif','rank_semifinal',_limit['semifinal'],'semifinal'),('rank_semifinal','rank_final',_limit['final'],'final'),('rank_qualif','rank_final',_limit['final'],'final')):
        if _name=='final' and _from=='rank_qualif' and _g.rank_semifinal.notna().any(): continue
        _in=_g[_g[_to].notna()&_g[_from].notna()]
        if len(_in)<4: continue
        _cut=_in[_from].max(); _n=_in.groupby('country').size()
        for _r in _g[_g[_to].isna()&(_g[_from]<_cut)].itertuples():
            if _n.get(_r.country,0)>=_lim: _lo.append((_r.event_id,_r.year,_r.start,_r.event,_r.category,_name,_r.wg_ids,_r.gymnasts,_r.country,int(getattr(_r,_from))))
pd.DataFrame(_lo,columns=['event_id','year','date','event','category','phase_missed','wg_ids','gymnasts','country','rank_before']).to_sql('left_out_by_country_limit',db,index=False)
db.executescript('''CREATE VIEW v_season_calendar AS SELECT year,family,COUNT(*) AS competitions,GROUP_CONCAT(name,' | ') AS names FROM competitions GROUP BY year,family;
CREATE VIEW v_season_size AS SELECT c.year,r.discipline,r.gender,COUNT(DISTINCT c.competition_id) AS competitions,COUNT(DISTINCT r.wg_id) AS athletes
  FROM results r JOIN competitions c USING(competition_id) WHERE r.discipline IS NOT NULL AND r.is_team=0 GROUP BY 1,2,3;''')
# corrections: every fix to the data is one line in corrections.csv, applied on every build and kept as a log in the database
cor=pd.read_csv(B+'corrections.csv',dtype=str).fillna('')
db.execute('CREATE TABLE corrections(date TEXT,table_name TEXT,where_sql TEXT,column_name TEXT,new_value TEXT,reason TEXT,rows_changed INTEGER)')
for c in cor.itertuples():
    n=db.execute(f'UPDATE {c.table_name} SET {c.column_name}=? WHERE {c.where_sql}',(None if c.new_value=='' else c.new_value,)).rowcount
    assert n>0, f'correction matched no rows: {c.table_name} WHERE {c.where_sql}'
    db.execute('INSERT INTO corrections VALUES(?,?,?,?,?,?,?)',(c.date,c.table_name,c.where_sql,c.column_name,c.new_value,c.reason,n))
db.commit(); db.close(); shutil.move(TMP,OUT)
print('ok',os.path.getsize(OUT))
