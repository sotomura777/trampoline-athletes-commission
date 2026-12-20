"""Builds trampoline.sqlite from the collected CSV files. Run again whenever a CSV changes: the database is rebuilt from scratch.
Sources: World Gymnastics athlete profiles (data/), official European Championships result PDFs (stats/), acrobaticsports.com (partial)."""
import sqlite3, re, os, shutil, unicodedata, pandas as pd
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
idx=pd.read_csv(B+'data/worldgymnastics_tra_athletes_index.csv'); pro=pd.read_csv(B+'data/worldgymnastics_tra_athletes_profiles.csv')
ath=idx.rename(columns={'country':'country_code'}).merge(pro[['wg_id','country','year_of_birth']].rename(columns={'country':'country_name'}),on='wg_id',how='left')
ath['profile_downloaded']=ath.wg_id.isin(pro.wg_id).astype(int)
ath.to_sql('athletes',db,index=False)
# competitions + results
r=pd.read_csv(B+'data/worldgymnastics_tra_results.csv',dtype=str); r['year']=r.year.astype(int); r['wg_id']=r.wg_id.astype(int)
comp=r[['competition_family','year','event']].drop_duplicates().sort_values(['year','event']).reset_index(drop=True)
comp.insert(0,'competition_id',comp.index+1); comp['host_country_code']=comp.event.str.extract(r'\(([A-Z]{3})\)\s*$')[0]
comp=comp.rename(columns={'competition_family':'family','event':'name'})
LEVEL={'World Age Group Competitions':'age_group','Junior Continental Championships':'junior','Junior World Championships':'junior','Youth Olympic Games':'junior'}
comp['level']=comp.family.map(LEVEL).fillna('senior'); comp.to_sql('competitions',db,index=False)
r=r.merge(comp.rename(columns={'family':'competition_family','name':'event'})[['competition_id','competition_family','year','event']],on=['competition_family','year','event'])
dg=r.category.map(disc); r['discipline']=[d for d,_ in dg]; r['is_team']=[int(t) for _,t in dg]; r['gender']=r.category.map(gen)
for c in ('rank_final','score_final','rank_qualif','score_qualif'): r[c]=na(r[c])
r['is_olympic_event']=r.category.isin(['Men Individual','Women Individual']).astype(int)
r[['wg_id','competition_id','category','discipline','gender','is_team','is_olympic_event','rank_final','score_final','rank_qualif','score_qualif']].to_sql('results',db,index=False)
# European Championships: every qualification routine with its score components
e=pd.read_csv(B+'stats/europeans_seniors_qualification_2016-2026.csv')
a=ath[ath.profile_downloaded==1].copy(); a['k']=(a.lastname.map(key)+a.firstname.map(key)); a['g']=a.gender.map({'male':'Men','female':'Women'})
look=a.drop_duplicates(['k','g'],keep=False).set_index(['k','g']).wg_id
def match(row):
    p=row.athlete.split(' '); k=key(' '.join(w for w in p if w.isupper()))+key(' '.join(w for w in p if not w.isupper()))
    return look.get((k,row.gender))
e['wg_id']=e.apply(match,axis=1).astype('Int64')
e=e.rename(columns={'apparatus':'discipline','athlete':'athlete_name','noc':'country_code','routine':'routine_no','E':'execution','ToF':'time_of_flight','D':'difficulty','HD':'horizontal_displacement','routine_total':'total'})
e.to_sql('europeans_qualification_routines',db,index=False)
# champions tables from acrobaticsports.com (first page of each table only)
pd.read_csv(B+'data/acrobaticsports_champions_PARTIAL.csv').to_sql('acrobaticsports_champions_partial',db,index=False)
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
  FROM europeans_qualification_routines GROUP BY year,discipline,gender,athlete_name,country_code;
CREATE TABLE sources(table_name TEXT,source TEXT,coverage TEXT,notes TEXT);
INSERT INTO sources VALUES
 ('athletes','World Gymnastics athlete search and profiles (gymnastics.sport)','All 9,420 trampoline gymnastics athletes; year of birth only where profile_downloaded=1 (European federations and all retired)','Personal biography text not stored; see profile_url'),
 ('results, competitions','World Gymnastics athlete profiles, Results tab','2000-2026, athletes with profile_downloaded=1 only','Rank and total score only. European Championships 2016 and 2022 are almost absent; World Championships 2024 nearly empty'),
 ('europeans_qualification_routines','Official result PDFs, European Gymnastics','Seniors, qualification, 2016-2026, individual TRA/DMT/TUM','2021 has counts only. No synchro, no finals. Execution scale of DMT/TUM changed after 2018'),
 ('acrobaticsports_champions_partial','acrobaticsports.com','First 12 rows of each table only','Not verified');
''')
# context: changes in the code, apparatus, competition format and calendar that affect how results are read (edit context_changes.csv)
pd.read_csv(B+'context_changes.csv').to_sql('context_changes',db,index=False)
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
