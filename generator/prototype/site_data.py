# Real-data pages for the full site: athlete search + athlete card (from database/trampoline.sqlite) and the rule-changes timeline
# (from database/context_changes.csv). Exec'd by site_full.py, which provides `spring` (svg markup) and `phero`, `wrap`, `NOTE`.
import paths
import read_rules
from record_periods import compulsory_names, in_words, period_of
import sqlite3, json, re, html as _h, pandas as pd
_DB=sqlite3.connect(paths.DATABASE+'trampoline.sqlite'); _q=lambda s: pd.read_sql(s,_DB)
def _name(f,l): return (str(f)+' '+' '.join(w.capitalize() if w.isupper() else w for w in re.split(r'(?<=[ \-])',str(l)))).replace('  ',' ').strip()
def _n(x,d=2): return None if pd.isna(x) else (int(x) if d==0 else round(float(x),d))
_a=_q("select * from athletes where wg_id in (select wg_id from results)").sort_values('wg_id').reset_index(drop=True)
_EU=read_rules.european_federations()  # only athletes of European federations for now (Pedro 20/12)
_a=_a[_a.country_code.isin(_EU)].reset_index(drop=True)
_c=_q("select * from competitions order by competition_id"); _fam=sorted(_c.family.unique()); _r=_q("select * from results"); _r=_r[_r.wg_id.isin(set(_a.wg_id))]; _cat=sorted(_r.category.unique())
_ai={w:i for i,w in enumerate(_a.wg_id)}
R=[[] for _ in range(len(_a))]
for t in _r.itertuples(): R[_ai[t.wg_id]].append([t.competition_id-1,_cat.index(t.category),_n(t.rank_final,0),_n(t.score_final),_n(t.rank_qualif,0),_n(t.score_qualif)])
_e=_q("select * from v_europeans_best where wg_id is not null"); E={}
for t in _e.itertuples(): E.setdefault(int(t.wg_id),[]).append([t.year,t.discipline,_n(t.best_total),_n(t.best_difficulty,1),_n(t.best_execution,1),_n(t.best_time_of_flight),_n(t.best_horizontal_displacement,1)])
_m=_q("select year,discipline,gender,max(best_total) t,max(best_difficulty) d,max(best_execution) e,max(best_time_of_flight) f,max(best_horizontal_displacement) h from v_europeans_best group by 1,2,3")
M={f'{t.year}{t.discipline}{t.gender[0]}':[_n(t.t),_n(t.d,1),_n(t.e,1),_n(t.f),_n(t.h,1)] for t in _m.itertuples()}
_eb=pd.concat([_q("select *,0 sp from v_europeans_best"),_q("select *,1 sp from v_europeans_best_special")])
def _compulsory(t): return compulsory_names()[period_of('TRA',t.gender,'total',int(t.year),compulsory=True)] if t.sp else 0
EB=[[t.year,t.discipline,t.gender[0],_name(*reversed(t.athlete_name.split(' ',1))) if False else ' '.join([w for w in t.athlete_name.split(' ') if not w.isupper()]+[w.capitalize() for w in t.athlete_name.split(' ') if w.isupper()]),t.country_code[:3],_n(t.best_total),_n(t.best_difficulty,1),_n(t.best_execution,1),_n(t.best_time_of_flight),_n(t.best_horizontal_displacement,1),_n(t.wg_id,0),_compulsory(t),in_words(period_of(t.discipline,t.gender,'total',int(t.year)))] for t in _eb.itertuples() if not pd.isna(t.best_total)]
_cn=_q("select country_code,country_name n from (select country_code,country_name,count(*) k from athletes where country_name is not null group by 1,2 order by k) group by country_code having k=max(k)"); CN={t.country_code:t.n for t in _cn.itertuples()}
DATA=json.dumps({'EB':EB,'CN':CN,'A':[[int(t.wg_id),_name(t.firstname,t.lastname),t.country_code,'W' if t.gender=='female' else 'M',_n(t.year_of_birth,0) or 0,1 if t.status=='retired' else 0,len(str(t.firstname))] for t in _a.itertuples()],
 'C':[[int(t.year),_fam.index(t.family),t.name]+([] if t.level=='senior' else [2] if t.level=='regional' else [1]) for t in _c.itertuples()],'F':_fam,'K':_cat,'R':R,'E':E,'M':M},separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
def build(spring,phero,wrap,NOTE,tsearch):
    ATH=wrap('at',False,phero('hat','Athlete card','Every athlete,<br>every number','Search any athlete and see the results, medals and best scores, from the official records.'),'Athlete card','Find an athlete','',
     f'''{tsearch}<div class="axres" id="axres"></div><div class="axsug" id="axsug"></div><div id="axcard"></div><template id="axspring">{spring()}</template>'''
     +'<details class="sx-how sx-how-page"><summary>Learn more about the data</summary>'
     +NOTE('senior results are always shown apart from junior and age-group results. Results come from the official World Gymnastics athlete profiles (2000 to 2026), with the World Championships from 1964 to 2007, the World Games from 1981 on and the European Championships until 2014 and of 2022 added from result books and published medal lists, and component scores from the official European Championships qualification results (2016 to 2026). Some competitions are still missing. To be confirmed by the commission before going live.')+'</details>')
    ch=pd.read_csv(paths.DATABASE+'context_changes.csv').fillna('')
    TY={'code':'Code of Points','apparatus':'Apparatus','format':'Competition format','calendar':'Calendar'}; DN={'ALL':'All disciplines','TRA':'Trampoline','SYN':'Synchronised','DMT':'Double mini','TUM':'Tumbling'}
    ST={'verified':'Checked in the official document','stated by Pedro':'From the commission','observed in data':'Seen in the results','to confirm':'To be confirmed'}
    def item(t):
        url=re.search(r'https?://[^\s)]+',t.source); src=f'<a class="rlsrc" href="{url.group(0)}" target="_blank" rel="noopener">Source →</a>' if url else ''
        k=t.discipline.lower() if t.discipline!='ALL' else 'all'
        fx=f'<p class="rlfx"><b>For analysis</b>{_h.escape(t.effect_on_analysis)}</p>' if t.effect_on_analysis else ''
        return f'<article class="rlit" data-t="{t.change_type}"><div class="rlh"><span class="tg {k}">{t.discipline}</span><span class="rlty">{TY[t.change_type]}</span><span class="rlst s-{t.status.split()[0]}">{ST[t.status]}</span></div><h3>{_h.escape(t.title)}</h3><p>{_h.escape(t.description)}</p>{fx}{src}</article>'
    yrs=[]; 
    for y,g in ch.groupby('valid_from_year',sort=True):
        lab=str(int(y)) if y!='' else 'Year?'
        yrs.append(f'<div class="rlyr"><div class="rlbib"><small>From</small><b>{lab}</b></div><div class="rlits">{"".join(item(t) for t in g.itertuples())}</div></div>')
    chips='<button class="chip2 on" data-rt="all">All changes</button>'+''.join(f'<button class="chip2" data-rt="{k}">{v}</button>' for k,v in TY.items())
    RULES=wrap('rl',False,phero('hrl','Rule changes','Same sport,<br>different rules','Codes, apparatus and formats change. Every chart on this site has to be read with these dates in mind.'),'Timeline','What changed, and when','Filter by kind of change',
     f'<div class="filt">{chips}</div><div class="rltl">{"".join(yrs)}</div>'+NOTE('first list, built from the official Codes of Points and from the results. More changes (apparatus, earlier codes) are being added.'))
    dch=''.join(f'<button class="chip2{" on" if i==0 else ""}" data-rd="{k}"><i class="c{k.lower()}"></i>{n}</button>' for i,(k,n) in enumerate([('TRA','Trampoline'),('DMT','Double mini'),('TUM','Tumbling')]))
    RECORDS=wrap('rc',False,phero('hrc','Record book','The best of<br>every championships','The highest total, difficulty, execution, time of flight and horizontal displacement at each European Championships.'),'Record book','Pick a discipline, then women or men','Championships by championships',
     f'<div class="lsel"><div class="filt" style="margin:0">{dch}</div><div class="tabs2 rcg"><button class="on" data-rg="W">Women</button><button data-rg="M">Men</button></div></div><div id="rcbody"></div>'
     +NOTE('senior European Championships, qualification, best single routine or pass, grouped by the rules that decide the total score: different rules are never compared. In trampoline until 2021 the first qualification routine was compulsory: only 2 elements counted for difficulty until 2016, then 4. Its bests are on their own grey line, never mixed with the voluntary routine. Years are shown apart because the rules changed between them: see <a href="#rules" style="color:#0f23a0;font-weight:700">Rule changes</a>. 2021 has no detailed scores yet.'))
    COUNTRIES=wrap('co',False,phero('hco','Countries','Every federation,<br>one page','Athletes, finals and medals of each country, by discipline, women and men apart.'),'Countries','Pick a country','',
     '<div class="filt" id="cochips"></div><div id="cobody"></div>'+NOTE('all senior medals count: final ranks 1 to 3 in individual, synchronised and team events (a pair or a team counts once for the country) at the Olympic Games, World Championships, continental championships, World Cups and World Games, from the official athlete profiles. A medal counts for the country the athlete represented on that day. Medals won as a neutral athlete count for the country of the athlete, and medals of the Soviet Union for the Soviet Union. Some competitions are still missing.'))
    return ATH,RULES,RECORDS,COUNTRIES
CSS=r'''
.cmpf{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:22px auto 4px;max-width:860px;position:relative;z-index:2}.cmpf button{font:800 12px 'Inter Tight';letter-spacing:.06em;text-transform:uppercase;padding:8px 14px;border-radius:999px;border:1px solid rgba(255,255,255,.35);background:transparent;color:#cfd8ff;cursor:pointer}.cmpf button.on{background:#fff;color:#0f23a0;border-color:#fff}.wr-tp li.cmpe{justify-content:center;color:#cfd8ff;font-weight:600}
.rct tr.era td{background:#000f3c;color:#fff;font:800 11px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;padding:7px 12px}.rct tr.xsp td{background:#f3f5fb;color:#5b6b8f}.rct tr.xsp td b{color:#5b6b8f;font-size:.85em}.rct td.y small{display:block;font:600 10.5px 'Inter Tight';color:#5b6b8f;white-space:nowrap}
.axres{position:relative;z-index:5}.axres .axl{position:absolute;left:0;right:16%;top:6px;background:#fff;border-radius:16px;box-shadow:0 26px 50px -22px rgba(0,15,60,.6),0 0 0 1px rgba(0,15,60,.08);padding:6px;display:none}
.axres .axl.on{display:block}.axl button{display:flex;width:100%;align-items:center;gap:10px;padding:10px 12px;border:0;background:none;border-radius:10px;cursor:pointer;text-align:left;font:700 15px 'Inter Tight';color:#000f3c}
.axl button:hover,.axl button.hl{background:#eef1fb}.axl button small{font-weight:600;color:#5a6490}.axl .cc{font:800 12px 'Inter Tight';letter-spacing:.08em;background:#000f3c;color:#fff;border-radius:6px;padding:3px 6px}
.axl .none{padding:12px;font:600 14px 'Inter Tight';color:#5a6490}
.axsug{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:16px 0 26px;font:600 13px 'Inter Tight';color:#5a6490}
.axsug button{border:0;background:#fff;border-radius:999px;padding:7px 13px;font:700 13px 'Inter Tight';color:#0f23a0;cursor:pointer;box-shadow:0 0 0 1px rgba(15,35,160,.14)}
.axbib{aspect-ratio:4/2.6;border-radius:16px;background:#fff;border:3px solid #000f3c;display:grid;place-items:center;position:relative;overflow:hidden}
.axbib::before{content:"";position:absolute;left:0;right:0;top:0;height:22%;background:#e60046}.axbib::after{content:"";position:absolute;left:0;right:0;bottom:0;height:9%;background:#0f23a0}
.axbib{grid-auto-flow:column;gap:16px;justify-content:center}.axbib b{font:italic 900 88px/1 'Barlow Condensed';color:#000f3c;letter-spacing:.02em;margin-top:10%}.axbib .bf{margin-top:10%;font-size:44px;line-height:0}.axbib .bf .flg{margin:0;border-radius:5px;box-shadow:0 0 0 1px rgba(0,15,60,.25),0 8px 14px -8px rgba(0,15,60,.5)}.axbib .bf:empty{display:none}
.axbib i{position:absolute;top:12px;width:9px;height:9px;border-radius:50%;background:#fff;box-shadow:0 0 0 2px rgba(0,15,60,.25)}.axbib i:first-of-type{left:12px}.axbib i:last-of-type{right:12px}
.a-id .axtg{display:flex;gap:6px;flex-wrap:wrap}.axlink{display:inline-block;margin:6px 8px 8px;font:700 13px 'Inter Tight';color:#0f23a0}
.bdg.g b{color:#c99400}.bdg.s b{color:#7d879c}.bdg.b b{color:#b0622c}
.axy{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 2px}.axy button{border:0;border-radius:8px;padding:5px 10px;font:800 12px 'Inter Tight';letter-spacing:.06em;background:#eef1fb;color:#000f3c;cursor:pointer}.axy button.on{background:#000f3c;color:#fff}
.a-mid .lane{margin-top:10px}.a-mid .lane .lb{display:flex;align-items:center}.a-mid .sline em small{font:700 12px 'Inter Tight';margin-left:2px}
.axage{margin:0 8px 6px;font:600 13px/1.5 'Inter Tight';color:#5a6490}.axage b{display:block;font:700 11px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#0f23a0}.axage.oly b{color:#e60046}.olyrow td{background:#fff7e0}.olyrow em{font:700 11px 'Inter Tight';font-style:normal;letter-spacing:.1em;text-transform:uppercase;color:#e60046;margin-left:8px}.axth{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}.axy button:disabled{opacity:.4;cursor:default}
.axnone{font:600 14px/1.5 'Inter Tight';color:#5a6490;margin-top:14px}
.axtb{margin-top:22px;background:#fff;border-radius:26px;padding:22px 24px;box-shadow:0 22px 44px -30px rgba(0,15,60,.55)}
.axtb h3{font-size:30px;margin:0 0 4px}.axtb table{width:100%;border-collapse:collapse;font:500 14px 'Inter Tight';color:#000f3c}
.axtb th{text-align:left;font:700 11px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#5a6490;padding:12px 8px 8px;border-bottom:2px solid #000f3c}
.axtb td{padding:9px 8px;border-bottom:1px solid #e3e7f5;vertical-align:top}.axtb td.n,.axtb th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.axtb td.y{font:italic 900 22px/1 'Barlow Condensed';color:#0f23a0;white-space:nowrap}.axtb td small{display:block;color:#5a6490;font-weight:600;font-size:12px}
.axtb .pod{display:inline-grid;place-items:center;min-width:24px;height:24px;border-radius:7px;font-weight:800;padding:0 6px}.axtb .p1{background:#f6d04a}.axtb .p2{background:#d5dae6}.axtb .p3{background:#e3a56f}
.axscroll{overflow-x:auto}
.rltl{position:relative;margin-top:26px}.rltl::before{content:"";position:absolute;left:52px;top:0;bottom:0;width:14px;border-radius:7px;background:linear-gradient(90deg,#d81e3a 0 5px,#fff 5px 9px,#d81e3a 9px)}
.rlyr{position:relative;display:grid;grid-template-columns:120px 1fr;gap:26px;margin-bottom:26px;align-items:start}
.rlbib{position:relative;z-index:1;background:#fff;border:3px solid #000f3c;border-radius:12px;text-align:center;padding:8px 6px 6px;box-shadow:0 12px 24px -16px rgba(0,15,60,.6)}
.rlbib small{display:block;font:700 10px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#e60046}.rlbib b{font:italic 900 40px/1 'Barlow Condensed';color:#000f3c}
.rlits{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.rlit{background:#fff;border-radius:20px;padding:18px 20px;box-shadow:0 22px 44px -32px rgba(0,15,60,.55)}.rlit.hide{display:none}
.rlh{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.rlty{font:700 11px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#5a6490}
.rlst{margin-left:auto;font:700 11px 'Inter Tight';color:#5a6490}.rlst::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#9aa3c0;margin-right:6px}
.rlst.s-verified::before{background:#16a36a}.rlst.s-to::before{background:#e60046}.rlst.s-stated::before,.rlst.s-observed::before{background:#1f4fd8}
.rlit h3{font-size:25px;margin:10px 0 6px}.rlit p{font:500 14px/1.5 'Inter Tight';color:#27325e;margin:0}
.rlit .rlfx{margin-top:10px;padding-top:10px;border-top:1px solid #e3e7f5}.rlfx b{display:block;font:700 11px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#0f23a0;margin-bottom:3px}
.rlsrc{display:inline-block;margin-top:10px;font:700 13px 'Inter Tight';color:#0f23a0}.tg.all{background:#000f3c;color:#fff}.tg.syn{background:#1f4fd8;color:#fff}
.axcmp .cmpin{position:relative;max-width:420px;margin-top:10px}.cmpin input{width:100%;border:2px solid #000f3c;border-radius:12px;padding:11px 14px;font:600 15px 'Inter Tight';color:#000f3c;background:#fff}
#cmpl{position:absolute;left:0;right:0;top:100%;z-index:4;background:#fff;border-radius:12px;box-shadow:0 20px 40px -18px rgba(0,15,60,.6)}#cmpl button{display:flex;gap:10px;align-items:center;width:100%;border:0;background:none;padding:9px 12px;font:700 14px 'Inter Tight';color:#000f3c;cursor:pointer;text-align:left}#cmpl button:hover{background:#eef1fb}#cmpl .cc{font:800 11px 'Inter Tight';background:#000f3c;color:#fff;border-radius:6px;padding:3px 6px}
.cmpt{margin-top:16px}.cmpt th small{font-weight:700;color:#e60046}.axtb td.win{font-weight:800;color:#0f23a0}.axtb td.win::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#e60046;margin-right:7px;vertical-align:2px}
.rct td b{display:block;font:italic 900 30px/1 'Barlow Condensed';color:#000f3c}.rct td small a,.axtb td a{color:#0f23a0}.rct td{min-width:150px}
.tabs2.rcg{display:inline-flex;background:#000f3c;border-radius:12px;padding:4px}.tabs2.rcg button{border:0;background:none;color:#fff;padding:8px 16px;border-radius:9px;font:800 16px 'Barlow Condensed';text-transform:uppercase;letter-spacing:.05em;cursor:pointer}.tabs2.rcg button.on{background:#fff;color:#000f3c}
#cochips{align-items:center}#cosel{margin-left:6px;border:2px solid #000f3c;border-radius:12px;padding:9px 12px;font:700 14px 'Inter Tight';color:#000f3c;background:#fff;max-width:260px}
.cogrid{display:grid;grid-template-columns:330px 1fr;gap:22px;align-items:start;margin-top:22px}.cogrid .tg{margin-right:6px}
@media (max-width:1240px){.cogrid{grid-template-columns:1fr}.rlits{grid-template-columns:1fr}}
@media (max-width:680px){.rlyr{grid-template-columns:1fr;gap:12px}.rltl::before{display:none}.rlbib{display:inline-flex;gap:8px;align-items:baseline;width:max-content;padding:6px 12px}.rlbib b{font-size:30px}.axres .axl{right:0}.axbib b{font-size:72px}.axtb{padding:16px 14px;border-radius:20px}.axtb table{font-size:13px;min-width:560px}}
'''
JS=r'''
/* athlete search + card (real data) */
{const D=JSON.parse(document.getElementById('axdata').textContent),A=D.A,root=document.getElementById('v-at'),inp=root.querySelector('.sq'),box=document.getElementById('axres'),card=document.getElementById('axcard'),sp=document.getElementById('axspring').innerHTML;
const nz=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(),KEY=A.map(a=>nz(a[1]+' '+a[2])),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
/* athletes from outside Europe: downloaded only when somebody searches or opens one (site/assets/js/world/athletes.js) */
let WJS=null;const isW=i=>!!A[i][7],NR=i=>D.R[i].length||A[i][7]||0,
WORLD=()=>import('/assets/js/world/athletes.js').then(m=>{WJS=m;return m.addAthletes(D,KEY,nz)}),
soon=p=>p.catch(()=>{}),
openId=id=>{const at=()=>A.findIndex(a=>a[0]==id),i=at();if(i>=0)return show(i).then(()=>true);return WORLD().then(()=>{const k=at();return k>=0&&show(k).then(()=>true)}).catch(()=>false)};
const DISC=k=>{const c=D.K[k];return /Double-Mini/.test(c)?'DMT':/Tumbling/.test(c)?'TUM':/Synchro/.test(c)?'SYN':/Individual|Team Trampoline/.test(c)?'TRA':''};
/* the level of a competition: nothing = senior, 1 = junior or age group, 2 = regional, whose medals do not count */
const isSen=r=>D.C[r[0]][3]!==1,isMed=(r,p)=>r[2]===p&&D.C[r[0]][3]!==2,isOly=r=>/^(Men|Women) Individual$/.test(D.K[r[1]]);let lvl='s';
const FL=new Set(["ALG", "ANG", "ARG", "ARM", "AUS", "AUT", "AZE", "BEL", "BEN", "BLR", "BOL", "BRA", "BUL", "CAN", "CHI", "CHN", "COL", "CUB", "CZE", "DEN", "DOM", "ECU", "EGY", "ESA", "ESP", "EST", "FIN", "FRA", "GBR", "GEO", "GER", "GRE", "GUA", "HKG", "HUN", "INA", "IND", "IRI", "IRL", "ISL", "ISR", "ITA", "JOR", "JPN", "KAZ", "KGZ", "LAT", "LTU", "MAR", "MDA", "MEX", "MOZ", "NAM", "NED", "NGR", "NZL", "PAN", "PAR", "PER", "PHI", "POL", "POR", "PRK", "PUR", "QAT", "ROU", "RSA", "RUS", "SGP", "SLO", "SRB", "SUI", "SVK", "SWE", "TJK", "TUN", "TUR", "UKR", "USA", "UZB", "VEN", "VIE"]),fl=c=>FL.has(c)?`<svg class="flg" aria-hidden="true"><use href="#fl-${c}"/></svg>`:'';
const DN={TRA:'Trampoline',SYN:'Synchronised',DMT:'Double mini',TUM:'Tumbling'};
function find(q){const t=nz(q).split(/\s+/).filter(Boolean);if(!t.length)return[];const o=[];for(let i=0;i<A.length;i++){if(t.every(x=>KEY[i].includes(x)))o.push(i)}return o.sort((a,b)=>NR(b)-NR(a)).slice(0,8)}
function list(q){const r=find(q);box.innerHTML='<div class="axl on">'+(r.length?r.map(i=>`<button type="button" data-i="${i}">${fl(A[i][2])}<span class="cc">${esc(A[i][2])}</span>${esc(A[i][1])}<small>${A[i][3]==='W'?'Women':'Men'}${A[i][4]?' · born '+A[i][4]:''} · ${NR(i)} results</small></button>`).join(''):'<div class="none">No athlete found. Try a surname or a country code, like POR.</div>')+'</div>';box.querySelectorAll('button').forEach(b=>b.onclick=()=>{show(+b.dataset.i);inp.value='';box.innerHTML=''})}
inp.placeholder='Search an athlete by name or country';const type=()=>inp.value.trim().length>1?list(inp.value):box.innerHTML='';
inp.addEventListener('focus',()=>soon(WORLD()));inp.addEventListener('input',()=>{type();soon(WORLD().then(type))});
root.querySelector('.tsearch').onsubmit=e=>{e.preventDefault();soon(WORLD()).then(()=>{const r=find(inp.value);if(r.length){show(r[0]);inp.value='';box.innerHTML=''}})};
addEventListener('click',e=>{if(!e.target.closest('#axres,.tsearch'))box.innerHTML=''});
const bar=(tum,lbl,v,max,unit)=>{const p=Math.max(8,Math.round(v/max*100));return tum?`<div class="lane" style="--n:${Math.min(p,100)}"><i class="fill"></i><span class="lb">${lbl}</span><em><b>${v}</b>${unit}</em></div>`:`<div class="spo" style="--p:${Math.min(p,100)*.6}%"><span class="sl">${lbl}</span><span class="sline"><i class="spad"></i><span class="sp">${sp}</span><i class="knob"></i><em>${v}<small>${unit}</small></em></span></div>`};
function euro(a,e){const tum=e[1]==='TUM',m=D.M[e[0]+e[1]+a[3]]||[],L=[['Total score',2,''],['Difficulty',3,''],['Execution',4,''],['Time of flight',5,' s'],['Horizontal displacement',6,'']];
return L.filter(x=>e[x[1]]!=null).map(x=>bar(tum,x[0],e[x[1]],m[x[1]-2]||e[x[1]],x[2])).join('')+`<div class="psub" style="margin-top:12px">Best ${e[1]==='TRA'?'routine':'pass'} in qualification. The ${tum?'track':'spring'} shows the athlete against the best of that championships.</div>`}
let want=0;
function show(i,ei){const mine=++want;if(!isW(i)||D.R[i].length){drawAthlete(i,ei);return Promise.resolve()}
return WJS.addResults(D,i).then(()=>{if(mine===want)drawAthlete(i,ei)}).catch(()=>{card.innerHTML='<p class="axnone">This athlete could not be loaded. Check the connection and try again.</p>'})}
function drawAthlete(i,ei){const a=A[i],all=D.R[i].slice().sort((x,y)=>D.C[y[0]][0]-D.C[x[0]][0]||x[0]-y[0]),rs=all.filter(isSen),ag=all.filter(r=>!isSen(r)),tb=(lvl==='a'&&ag.length)||!rs.length?ag:rs,amed=[1,2,3].map(p=>ag.filter(r=>r[2]===p).length),oly=rs.filter(isOly),omed=[1,2,3].map(p=>oly.filter(r=>isMed(r,p)).length),es=(D.E[a[0]]||[]).slice().sort((x,y)=>y[0]-x[0]);
const ds=[...new Set(all.map(r=>DISC(r[1])).filter(Boolean))],med=[1,2,3].map(p=>rs.filter(r=>isMed(r,p)).length),yrs=(rs.length?rs:all).map(r=>D.C[r[0]][0]);
const best=f=>{const v=rs.filter(r=>D.F[D.C[r[0]][1]]===f).map(r=>r[2]||r[4]).filter(Boolean);return v.length?Math.min(...v):null},ord=n=>n==null?'—':n+(['th','st','nd','rd'][n%100>10&&n%100<14?0:n%10]||'th');
const e=es[ei||0];
card.innerHTML=`<div class="acard"><div class="a-left"><div class="axbib"><i></i><i></i><span class="bf">${fl(a[2])}</span><b>${esc(a[2])}</b></div><div class="a-id"><div class="axtg">${ds.map(d=>`<span class="tg ${d.toLowerCase()}">${d}</span>`).join('')}</div><h3>${esc(a[1])}</h3><small>${a[3]==='W'?'Women':'Men'} · ${ds.map(d=>DN[d]).join(', ')}${a[4]?' · Born '+a[4]:''}</small></div>
<div class="bdgs">${[['g','Gold'],['s','Silver'],['b','Bronze']].map((x,k)=>med[k]?`<span class="bdg ${x[0]}"><b>${med[k]}×</b>${x[1]}</span>`:'').join('')||'<span class="bdg"><b>'+rs.filter(r=>r[2]).length+'</b>Senior finals</span>'}</div>${oly.some(r=>r[2])?`<p class="axage oly"><b>Individual trampoline · Olympic event</b>${omed[0]} gold · ${omed[1]} silver · ${omed[2]} bronze · ${oly.filter(r=>r[2]).length} finals</p>`:''}${ag.length?`<p class="axage"><b>Juniors and age groups</b>${amed[0]} gold · ${amed[1]} silver · ${amed[2]} bronze · ${ag.filter(r=>r[2]).length} finals</p>`:''}<a class="axlink" href="https://www.gymnastics.sport/site/athletes/bio_detail.php?id=${a[0]}" target="_blank" rel="noopener">Official World Gymnastics profile →</a></div>
<div class="a-mid poll voted lead"><div class="kick">European Championships · best scores</div>${e?`<div class="axy">${es.map((x,k)=>`<button type="button" data-e="${k}" class="${x===e?'on':''}">${x[0]} · ${x[1]}</button>`).join('')}</div><div class="opts">${euro(a,e)}</div>`:'<p class="axnone">No component scores for this athlete yet. Difficulty, execution, time of flight and horizontal displacement are only loaded for the senior European Championships 2016 to 2026.</p>'}</div>
<div class="a-right hfpanel"><div class="kick" style="color:#9fb2ff">Senior career</div><dl class="hfdl" style="margin-top:8px">${[['Seasons',yrs.length?Math.min(...yrs)+' – '+Math.max(...yrs):'—'],['Competitions',new Set(rs.map(r=>r[0])).size],['Finals reached',rs.filter(r=>r[2]).length],['Best at the Olympic Games',ord(best('Olympic Games'))],['Best at World Championships',ord(best('World Championships'))],['Best at European Championships',ord(best('Continental Championships'))]].map(x=>`<div><dt>${x[0]}</dt><dd>${x[1]}</dd></div>`).join('')}</dl></div></div>
<div class="axtb"><div class="axth"><h3>Results</h3><div class="axy" style="margin:0"><button type="button" data-l="s" class="${tb===rs?'on':''}"${rs.length?'':' disabled'}>Senior · ${rs.length}</button><button type="button" data-l="a" class="${tb===ag?'on':''}"${ag.length?'':' disabled'}>Juniors and age groups · ${ag.length}</button></div></div><div class="axscroll"><table><thead><tr><th>Year</th><th>Competition</th><th>Event</th><th class="n">Qualif.</th><th class="n">Score</th><th class="n">Final</th><th class="n">Score</th></tr></thead><tbody>${tb.map((r,k)=>{const c=D.C[r[0]],ny=k===0||D.C[tb[k-1][0]][0]!==c[0],f=v=>v==null?'—':v.toFixed(2),pod=r[2]&&r[2]<4?`<span class="pod p${r[2]}">${r[2]}</span>`:(r[2]||'—');return `<tr data-athlete="${a[0]}" data-competition="${r[0]+1}" data-category="${esc(D.K[r[1]])}"><td class="y">${ny?c[0]:''}</td><td>${esc(c[2])}<small>${esc(D.F[c[1]])}</small></td><td>${esc(D.K[r[1]])}</td><td class="n">${r[4]||'—'}</td><td class="n">${f(r[5])}</td><td class="n">${pod}</td><td class="n">${f(r[3])}</td></tr>`}).join('')}</tbody></table></div></div>`;
card.insertAdjacentHTML('beforeend',`<div class="axtb axcmp"><h3>Compare with another athlete</h3><div class="cmpin"><input id="cmpq" placeholder="Type a name" aria-label="Compare with"><div id="cmpl"></div></div><div id="cmpout"></div></div>`);
const cq=card.querySelector('#cmpq'),cl=card.querySelector('#cmpl');cq.onfocus=()=>soon(WORLD());const ctype=()=>{const r=cq.value.trim().length>1?find(cq.value).filter(j=>j!==i):[];cl.innerHTML=r.map(j=>`<button type="button" data-j="${j}">${fl(A[j][2])}<span class="cc">${esc(A[j][2])}</span>${esc(A[j][1])}</button>`).join('');cl.querySelectorAll('button').forEach(b=>b.onclick=()=>{const j=+b.dataset.j;(isW(j)?WJS.addResults(D,j):Promise.resolve()).then(()=>{if(cur===i)cmp(i,j)}).catch(()=>{});cq.value='';cl.innerHTML=''})};cq.oninput=()=>{ctype();soon(WORLD().then(ctype))};
card.querySelectorAll('.axy button[data-e]').forEach(b=>b.onclick=()=>show(i,+b.dataset.e));card.querySelectorAll('.axy button[data-l]').forEach(b=>b.onclick=()=>{lvl=b.dataset.l;show(i,ei);card.querySelector('.axth').scrollIntoView({block:'nearest'})});cur=i}
let cur=0;
function facts(i){const a=A[i],rs=D.R[i].filter(isSen),yrs=rs.map(r=>D.C[r[0]][0]),best=f=>{const v=rs.filter(r=>D.F[D.C[r[0]][1]]===f&&/^(Men|Women) (Individual|Double-Mini|Tumbling)$/.test(D.K[r[1]])).map(r=>r[2]||r[4]).filter(Boolean);return v.length?Math.min(...v):null};
return {a,seasons:yrs.length?Math.max(...yrs)-Math.min(...yrs)+1:0,comps:new Set(rs.map(r=>r[0])).size,finals:rs.filter(r=>r[2]).length,g:rs.filter(r=>isMed(r,1)).length,s:rs.filter(r=>isMed(r,2)).length,b:rs.filter(r=>isMed(r,3)).length,om:rs.filter(r=>isOly(r)&&[1,2,3].some(p=>isMed(r,p))).length,og:best('Olympic Games'),wc:best('World Championships'),ec:best('Continental Championships'),es:(D.E[a[0]]||[])}}
let cmpNow='',cmpG=new Set(['career','medals','best','pb','routines','form','euro']);
const CMPG=[['career','Career'],['medals','Medals'],['best','Best results'],['pb','Personal bests'],['routines','Completed routines'],['form','Recent form'],['euro','Europeans in common']];
function cmp(i,j){const x=facts(i),y=facts(j),rows=[['Senior seasons','seasons',1,'career'],['Competitions','comps',1,'career'],['Finals reached','finals',1,'career'],['Gold','g',1,'medals'],['Silver','s',1,'medals'],['Bronze','b',1,'medals'],['Olympic event medals','om',1,'medals'],['Best at the Olympic Games · individual','og',-1,'best'],['Best at World Championships · individual','wc',-1,'best'],[(isW(i)||isW(j)?'Best at continental championships':'Best at European Championships')+' · individual','ec',-1,'best']].map(r=>[r[0],x[r[1]],y[r[1]],r[2],r[3]]);
{const now=cmpNow=i+'|'+j,found=window.TACBests?TACBests.compare(x.a[0],y.a[0],()=>{if(cmpNow===now&&card.querySelector('#cmpout'))cmp(i,j)}):[];
found.forEach(r=>rows.push([r.label,r.first,r.second,1,'pb']))}
{const fx=((D.EF||{})[x.a[0]]||[]).find(q=>q[0]==='a'),fy=((D.EF||{})[y.a[0]]||[]).find(q=>q[0]==='a');if(fx&&fy){rows.push(['Completed routines, % · trampoline, estimate',fx[4],fy[4],1,'routines'],['Completed routines · trampoline',fx[3],fy[3],1,'routines']);D.EF[x.a[0]].filter(q=>q[0]==='p').forEach(q=>{const r=D.EF[y.a[0]].find(z=>z[0]==='p'&&z[1]===q[1]);if(r)rows.push(['Average score of completed routines, '+q[1],+q[3].toFixed(2),+r[3].toFixed(2),1,'routines'])})}}
{const av=w=>{const r=((D.RF||{})[w]||[]).filter(q=>q[3]);return r.length?+(r.reduce((t,q)=>t+q[3],0)/r.length).toFixed(1):null},ax=av(x.a[0]),ay=av(y.a[0]);if(ax!=null&&ay!=null)rows.push(['Average place · last 5 competitions',ax,ay,-2,'form'])}
const com=x.es.filter(e=>y.es.some(f=>f[0]===e[0]&&f[1]===e[1])).sort((p,q)=>q[0]-p[0])[0];if(com){const f=y.es.find(f=>f[0]===com[0]&&f[1]===com[1]);[['Total score',2],['Difficulty',3],['Execution',4],['Time of flight',5],['Horizontal displacement',6]].forEach(t=>{if(com[t[1]]!=null&&f[t[1]]!=null)rows.push([t[0]+' · Europeans '+com[0]+' '+com[1],com[t[1]],f[t[1]],1,'euro'])})}
const c=(v,o,d)=>v!=null&&(o==null||(d>0?v>o:v<o))?' class="n win"':' class="n"',sh=v=>v==null?'—':v;
const IND=/^(Men|Women) (Individual|Double-Mini|Tumbling)$/,key=r=>r[0]+'|'+r[1],my=new Map(D.R[i].filter(r=>isSen(r)&&IND.test(D.K[r[1]])).map(r=>[key(r),r]));let hw=0,hl=0,hn=0;
D.R[j].filter(r=>isSen(r)&&my.has(key(r))).forEach(r=>{const m=my.get(key(r)),p=m[2]&&r[2]?[m[2],r[2]]:m[2]?[0,1]:r[2]?[1,0]:[m[4],r[4]];if(p[0]==null||p[1]==null)return;hn++;if(p[0]<p[1])hw++;else if(p[1]<p[0])hl++});
const big=a=>{const ps=a[1].split(' ');return `<small>${esc(ps.slice(0,a[6]?1:-1).join(' ')||ps[0])}</small><span>${esc(ps.slice(a[6]?1:-1).join(' '))}</span>`},
cor=(f,side,n)=>`<div class="wr-co ${side}"><em>${f.g+f.s+f.b} senior medal${f.g+f.s+f.b===1?'':'s'}</em><p class="wr-fl">${fl(f.a[2])}<b>${esc(f.a[2])}</b></p><h4>${big(f.a)}</h4><strong>${n}<small>ahead</small></strong></div>`,
wn=(v,o,d)=>v!=null&&(o==null||(d>0?v>o:v<o))?'w':'',od=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th'),fm=(v,d)=>v==null?'—':d===-1?od(v):v,tot=Math.max(1,hw+hl);
card.querySelector('#cmpout').innerHTML=`<article class="wr-vx cmpvx"><header><span>${hn?hn+' competition'+(hn===1?'':'s')+' against each other':'Never in the same individual event'}</span><b>Head to head</b></header>
<div class="wr-hp"><i style="--w:${hn?Math.round(100*hw/tot):0}%"></i><u>${hw}–${hl}</u><i class="r" style="--w:${hn?Math.round(100*hl/tot):0}%"></i></div>
<div class="wr-ring">${cor(x,'l',hw)}<div class="wr-vsb"><b>VS</b></div>${cor(y,'r',hl)}</div>
<div class="cmpf" role="group" aria-label="Metrics to compare">${CMPG.filter(g=>rows.some(r=>r[4]===g[0])).map(g=>`<button type="button" data-g="${g[0]}" class="${cmpG.has(g[0])?'on':''}" aria-pressed="${cmpG.has(g[0])}">${g[1]}</button>`).join('')}</div><ul class="wr-tp"></ul>
<p class="cmpnt">Pick the metrics to compare. Personal bests are compared only inside the latest era of the rules both athletes competed in. Head to head counts senior competitions where both were in the same individual event: the better place in the final, or in the qualification when neither reached it.${com?'':' No European Championships in common with component scores.'}</p></article>`;
const out=card.querySelector('#cmpout'),tp=out.querySelector('.wr-tp'),draw=()=>{const sh=rows.filter(r=>cmpG.has(r[4]));tp.innerHTML=sh.length?sh.map(r=>`<li><b class="${wn(r[1],r[2],r[3])}">${fm(r[1],r[3])}</b><span>${r[0]}</span><b class="${wn(r[2],r[1],r[3])}">${fm(r[2],r[3])}</b></li>`).join(''):'<li class="cmpe">Pick at least one group of metrics</li>'};
out.querySelectorAll('.cmpf button').forEach(b=>b.onclick=()=>{const g=b.dataset.g;cmpG.has(g)?cmpG.delete(g):cmpG.add(g);b.classList.toggle('on');b.setAttribute('aria-pressed',cmpG.has(g));draw()});draw()}
window.axShow=q=>soon(WORLD()).then(()=>{const r=find(q);if(r.length)return show(r[0])});
const sug=['Gabriel Albuquerque','Bryony Page','Kirsty Way','Vasco Peso','Lea Labrousse','Fabian Vogel'].map(n=>find(n)[0]).filter(i=>i!=null);
document.getElementById('axsug').innerHTML='Try: '+sug.map(i=>`<button type="button" data-i="${i}">${esc(A[i][1])}</button>`).join('');document.querySelectorAll('#axsug button').forEach(b=>b.onclick=()=>show(+b.dataset.i));
const aq=/[?&]a=([^&#]+)/.exec(location.search);if(aq)axShow(decodeURIComponent(aq[1]));else if(sug.length)show(sug[0]);
/* home search goes to the athlete card */
const hs=document.querySelector('#v-a .tsearch');if(hs){hs.querySelector('.sq').placeholder='Search an athlete by name or country';hs.onsubmit=e=>{e.preventDefault();const v=hs.querySelector('.sq').value;if(v.trim())axShow(v).then(()=>{location.hash='#athlete'})}}
/* record book */
{const ST=[['Total score',5,''],['Difficulty',6,''],['Execution',7,''],['Time of flight',8,' s'],['Horizontal displacement',9,'']];let rd='TRA',rg='W';
function rec(){const rows=D.EB.filter(r=>r[1]===rd&&r[2]===rg),ys=[...new Set(rows.map(r=>r[0]))].sort((a,b)=>b-a),st=ST.filter(s=>rows.some(r=>r[s[1]]!=null));
const cell=(y,sp,s)=>{const v=rows.filter(r=>r[0]===y&&!!r[11]===sp&&r[s[1]]!=null);if(!v.length)return '<td>—</td>';const m=Math.max(...v.map(r=>r[s[1]])),h=v.filter(r=>r[s[1]]===m);return `<td><b>${m.toFixed(s[1]===5||s[1]===8?2:1)}${s[2]}</b><small>${h.slice(0,2).map(r=>`${r[10]?`<a href="#athlete" data-w="${r[10]}">`:''}${esc(r[3])}${r[10]?'</a>':''} ${fl(r[4])}${r[4]}`).join('<br>')}${h.length>2?'<br>+'+(h.length-2)+' more':''}</small></td>`};
let era='';const tr=y=>{const e=(rows.find(r=>r[0]===y)||[])[12],head=e!==era?`<tr class="era"><td colspan="${st.length+1}">Total scores under the rules ${e}</td></tr>`:'';era=e;
return head+`<tr><td class="y">${y}</td>${st.map(s=>cell(y,false,s)).join('')}</tr>`+(compulsory=>compulsory?`<tr class="xsp"><td class="y">${y}<small>Compulsory routine, ${compulsory[11]}</small></td>${st.map(s=>cell(y,true,s)).join('')}</tr>`:'')(rows.find(r=>r[0]===y&&r[11]))};
document.getElementById('rcbody').innerHTML=`<div class="axtb"><div class="axscroll"><table class="rct"><thead><tr><th>Europeans</th>${st.map(s=>`<th>${s[0]}</th>`).join('')}</tr></thead><tbody>${ys.map(tr).join('')}</tbody></table></div></div>`;
document.querySelectorAll('#rcbody a[data-w]').forEach(a=>a.onclick=()=>{const i=A.findIndex(x=>x[0]==a.dataset.w);if(i>=0)show(i)})}
document.querySelectorAll('#v-rc [data-rd]').forEach(c=>c.onclick=()=>{rd=c.dataset.rd;document.querySelectorAll('#v-rc [data-rd]').forEach(x=>x.classList.toggle('on',x===c));rec()});
document.querySelectorAll('#v-rc [data-rg]').forEach(c=>c.onclick=()=>{rg=c.dataset.rg;document.querySelectorAll('#v-rc [data-rg]').forEach(x=>x.classList.toggle('on',x===c));rec()});rec()}
/* countries */
{const byC={};A.forEach((a,i)=>(byC[a[2]]=byC[a[2]]||[]).push(i));
const top=Object.keys(byC).sort((p,q)=>byC[q].reduce((n,i)=>n+D.R[i].length,0)-byC[p].reduce((n,i)=>n+D.R[i].length,0));
const sel=`<select id="cosel" aria-label="All countries">${Object.keys(byC).sort().map(c=>`<option value="${c}">${c}${D.CN[c]?' · '+esc(D.CN[c]):''}</option>`).join('')}</select>`;
document.getElementById('cochips').innerHTML=top.slice(0,10).map(c=>`<button class="chip2" data-cc="${c}">${fl(c)}${c}</button>`).join('')+sel;
function country(cc){document.querySelectorAll('#cochips .chip2').forEach(x=>x.classList.toggle('on',x.dataset.cc===cc));document.getElementById('cosel').value=cc;
/* the medals and the athletes are drawn by assets/js/country-medals.js from data/country_medals.json */
document.getElementById('cobody').innerHTML=`<div id="comedals" data-country="${cc}"></div><div id="corecords" data-country="${cc}"></div><div id="coathletes"></div>`;
document.querySelectorAll('#cobody a[data-i]').forEach(a=>a.onclick=()=>show(+a.dataset.i))}
document.querySelectorAll('#cochips .chip2').forEach(c=>c.onclick=()=>country(c.dataset.cc));document.getElementById('cosel').onchange=e=>country(e.target.value);
country(/[?&]cc=(\w+)/.exec(location.search)?.[1]||'POR')}
/* rule changes filter */
document.querySelectorAll('#v-rl .chip2').forEach(c=>c.onclick=()=>{document.querySelectorAll('#v-rl .chip2').forEach(x=>x.classList.toggle('on',x===c));document.querySelectorAll('#v-rl .rlit').forEach(p=>p.classList.toggle('hide',c.dataset.rt!=='all'&&p.dataset.t!==c.dataset.rt));document.querySelectorAll('#v-rl .rlyr').forEach(y=>y.style.display=y.querySelector('.rlit:not(.hide)')?'':'none')});
}
'''
