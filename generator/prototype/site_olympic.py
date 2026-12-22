# ROAD TO PARIS 2024, replayed round by round (20/12, Pedro's Formula 1 idea). Class prefix: oq. Data D.OQ.
# Olympic qualification ranking (best 3 of 5 qualifying World Cups, World Cup points) after every round, the quota places
# of the World Championships 2023, the cut line and the bubble duel (last athlete in against the first one out).
# Checked: with these five World Cups the ten World Cup places come out as the real ones for men (10 of 10) and women (9 of 10).
import paths
import read_rules
import sqlite3, json
DB=paths.DATABASE+'trampoline.sqlite'
_OQ=read_rules.rule_json('olympic_qualification_2024.json')
OQ_ROUNDS=_OQ['rounds']   # in date order
OQ_BEST=_OQ['results_that_count']            # results that count
OQ_WC_PLACES=_OQ['places_from_world_cups']      # places given by the World Cup ranking per gender (after the World Championships places)
OQ_WCH_FINAL=_OQ['places_from_world_championships']       # World Championships: finalists earn a place, one per country
# the top three of the ranking may earn a second place for a country that qualified at the Worlds
OQ_TOP_SECOND=_OQ['ranking_places_that_allow_a_second_athlete']
OQ_MAX_AIN=_OQ['neutral_athletes_at_most']
OQ_POINTS=read_rules.world_cup_points()
OQ_CATS=[('Women','Women Individual'),('Men','Men Individual')]
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

def _name(s):
    t=s.split(); k=0
    while k<len(t) and t[k]==t[k].upper() and not t[k].islower(): k+=1
    k=max(1,min(k,len(t)-1)) if len(t)>1 else 1
    return ' '.join(t[k:]+[w.title() if len(w)>2 or w.isalpha() else w for w in t[:k]]).strip()

def _rows(c,eid,cat):
    return c.execute("select wg_ids,gymnasts,country,rank_qualif,rank_semifinal,rank_final,start,city from event_results "
                     "where event_id=? and category=? and age_category='Trampoline Senior' and wg_ids is not null",(eid,cat)).fetchall()

def _places(rows):
    rows=sorted(rows,key=lambda r:(r[5] is None,r[5] or 0,r[4] is None,r[4] or 0,r[3] or 999))
    return {r[0]:int(r[5]) if r[5] else i for i,r in enumerate(rows,1)}

def _worlds(rows):
    """finalists in order of the qualification rank, one per country"""
    seen=set(); out=[]
    for r in sorted((r for r in rows if r[5]),key=lambda r:r[3]):
        if r[2] not in seen: seen.add(r[2]); out.append(r[0])
    return out[:OQ_WCH_FINAL]

def _total(pts): return sum(sorted(pts,reverse=True)[:OQ_BEST])

def _allocate(table,wq,cc_of):
    noc={}
    for k in wq: noc[cc_of[k]]=noc.get(cc_of[k],0)+1
    n=0
    for i,t in enumerate(table):
        if t['id'] in wq: t['st']='W'; continue
        cc=t['cc']; have=noc.get(cc,0)
        ok=have<OQ_MAX_AIN if cc=='AIN' else (have==0 or (have==1 and i<OQ_TOP_SECOND and any(cc_of[k]==cc for k in wq)))
        if not ok: t['st']='X'; continue
        if n<OQ_WC_PLACES: t['st']='in'; noc[cc]=have+1; n+=1
        else: t['st']='out'

def _need(pts_list,target):
    """worst place at the next World Cup that lifts this athlete above target points (0 = not possible)"""
    ok=[p for p in range(1,31) if _total(pts_list+[OQ_POINTS[p]])>target]
    return max(ok) if ok else 0

def olympic_data():
    c=sqlite3.connect(DB)
    out={'cats':{},'rounds':[],'last':_OQ['last_place_went_to']}
    for eid,kind in OQ_ROUNDS:
        s,city=c.execute('select min(start),city from event_results where event_id=?',(eid,)).fetchone()
        y,m,d=s.split('-'); out['rounds'].append({'city':city.title(),'date':f'{int(d)} {MON[int(m)-1]} {y}','kind':kind})
    for _,cat in OQ_CATS:
        pts={}; names={}; cc_of={}; wq=[]; after=[]; prev={}
        for ri,(eid,kind) in enumerate(OQ_ROUNDS):
            rows=_rows(c,eid,cat)
            for r in rows: names[r[0]]=_name(r[1]); cc_of[r[0]]=r[2]
            if kind=='wch': wq=_worlds(rows)
            else:
                for k,p in _places(rows).items(): pts.setdefault(k,[]).append(OQ_POINTS.get(p,0))
            table=[{'id':k,'n':names[k],'cc':cc_of[k],'pts':_total(v),'res':len(v)} for k,v in pts.items()]
            table.sort(key=lambda t:(-t['pts'],t['n']))
            _allocate(table,set(wq),cc_of)
            for i,t in enumerate(table): t['mv']=prev[t['id']]-i if t['id'] in prev else None
            prev={t['id']:i for i,t in enumerate(table)}
            nxt=next((j for j in range(ri+1,len(OQ_ROUNDS)) if OQ_ROUNDS[j][1]=='wc'),None)
            last_in=max((i for i,t in enumerate(table) if t['st']=='in'),default=None)
            first_out=next((i for i,t in enumerate(table) if t['st']=='out'),None)
            duel=None
            if last_in is not None and first_out is not None:
                a=table[last_in]; b=table[first_out]
                duel={'a':last_in,'b':first_out,'gap':a['pts']-b['pts'],'next':nxt}
                if nxt is not None:
                    duel['need']=_need(pts[b['id']],a['pts'])
                    bmax=_total(pts[b['id']]+[OQ_POINTS[1]])
                    duel['safe']=99 if a['pts']>bmax else _need(pts[a['id']],bmax)
            show=[t for t in table if t['st'] in ('in','W')]+[t for t in table if t['st']=='out'][:4]
            keep={t['id'] for t in show}
            rows_out=[[i+1,t['id'],t['n'],t['cc'],t['pts'],t['res'],t['st'],t['mv']] for i,t in enumerate(table) if t['id'] in keep or i<=max(first_out or 0,last_in or 0)]
            after.append({'rows':rows_out,'worlds':[[k,names[k],cc_of[k]] for k in wq],'duel':duel})
        out['cats'][cat]=after
    return out

def pane():
    gens='<div class="filt oq-gt">'+''.join(f'<button type="button" class="chip2{" on" if i==0 else ""}" data-c="{c}">{g}</button>' for i,(g,c) in enumerate(OQ_CATS))+'</div>'
    how=('<section class="block"><div class="sh"><div><div class="kick">How Paris 2024 was decided</div><h2 style="margin-top:8px">16 places, three ways in</h2></div></div>'
         '<p class="hm-src">The eight finalists of the World Championships 2023 earned a place for their country, one per country. '
         f'Five qualifying World Cups (Baku and Coimbra 2023, Palm Beach 2023, Baku and Cottbus 2024) made a ranking with the World Cup points, best {OQ_BEST} results. '
         f'Its {OQ_WC_PLACES} places went down the ranking with one place per country; athletes already qualified at the Worlds are skipped, and only the top {OQ_TOP_SECOND} could earn a second place for a country. '
         'The last place went to the continental championships. Before the Worlds the picture is provisional, because nobody knew yet which countries would qualify there.</p></section>')
    note=('Replay built from the official World Gymnastics results with the rules of the Paris 2024 qualification system. '
          'Checked against who actually went to Paris: the ten World Cup places come out the same for men and 9 of 10 for women '
          '(the last women\'s place went to Great Britain, not to Germany, after a change we cannot see in the results). Tie-breaks are simplified.')
    return ('<div class="wr-pane" data-p="pa">'+gens+'<div class="wr-rd oq-rd"></div><div id="oqbox"></div>'+how
            +f'<div class="disclaim"><i></i>{note}</div></div>')

CSS=r'''
.oq-gt{margin-bottom:10px}
.oq-rd button.wch{border-color:#f0c040}.oq-rd button.wch small{color:#b98512}
.oq-wq{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 18px;padding:14px 18px;border-radius:16px;background:linear-gradient(160deg,#fff1b8,#f0c040);color:#3a2703}
.oq-wq small{font:800 10.5px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;margin-right:6px}.oq-wq span{font:700 13.5px 'Inter Tight';padding:5px 10px;border-radius:8px;background:rgba(255,255,255,.55)}
.oq-grid{border-radius:22px;overflow:hidden;background:#000f3c;color:#fff;padding:10px 0 6px}
.oq-r{display:grid;grid-template-columns:46px 34px minmax(0,1fr) 80px 60px 118px;align-items:center;gap:10px;padding:9px 18px;border-bottom:1px solid rgba(255,255,255,.07)}
.oq-r .ps{font:italic 900 24px/1 'Barlow Condensed'}.oq-r .mv{font:800 12px 'Inter Tight';text-align:center}.oq-r .mv.up{color:#3ddc97}.oq-r .mv.dn{color:#ff4d82}.oq-r .mv.eq{opacity:.35}
.oq-r .nm{font:800 19px/1.1 'Barlow Condensed';text-transform:uppercase;display:flex;align-items:center;gap:8px;min-width:0}.oq-r .nm .hm-n{font:inherit;color:#fff;text-transform:inherit}
.oq-r .nm small{font:700 11.5px 'Inter Tight';letter-spacing:.08em;opacity:.7}
.oq-r .rs{font:600 12px 'Inter Tight';opacity:.6;text-align:right}.oq-r .pt{font:italic 900 26px/1 'Barlow Condensed';text-align:right}
.oq-r .st{justify-self:end;width:max-content;font:800 10px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;padding:5px 8px;border-radius:6px;white-space:nowrap}
.oq-r.in .st{background:#1f4fd8}.oq-r.W .st{background:#f0c040;color:#3a2703}.oq-r.X .st{background:rgba(255,255,255,.12);color:rgba(255,255,255,.75)}.oq-r.out .st{background:#e60046}
.oq-r.X,.oq-r.W{opacity:.62}.oq-r.out .nm{color:#ffb3c8}
.oq-r.bub{background:rgba(255,255,255,.07)}
.oq-cut{display:flex;align-items:center;gap:12px;padding:6px 18px;font:800 10.5px 'Inter Tight';letter-spacing:.2em;text-transform:uppercase;color:#ff4d82}
.oq-cut::before,.oq-cut::after{content:"";flex:1;height:2px;background:repeating-linear-gradient(90deg,#e60046 0 10px,transparent 10px 16px)}
.oq-du{margin-bottom:22px}
@media (max-width:900px){.oq-r{grid-template-columns:26px 26px minmax(0,1fr) 40px 78px;padding:8px 10px;gap:6px}.oq-r .rs{display:none}.oq-r .nm{font-size:16px;flex-wrap:wrap;gap:2px 6px}.oq-r .pt{font-size:21px}.oq-r .st{font-size:9px;padding:4px 5px}}
'''

JS=r"""
/* road to Paris 2024: replay drawn from D.OQ (all numbers arrive computed) */
{const O=D.OQ||{cats:{}},box=document.getElementById('oqbox'),ix=new Map(A.map((a,i)=>[String(a[0]),i]));let C='Women Individual',R=-1;
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th'),ST={in:'In',out:'Out',W:'Via Worlds',X:'Country full'};
const nm=r=>ix.has(r[1])?`<button type="button" class="hm-n" data-wg="${r[1]}">${esc(r[2])}</button>`:esc(r[2]);
function big(r){const ps=r[2].split(' ');return `<small>${esc(ps.slice(0,-1).join(' '))}</small><span>${esc(ps.slice(-1)[0])}</span>`}
function duel(d,S){if(!d)return '';const a=S.rows.find(r=>r[0]===d.a+1),b=S.rows.find(r=>r[0]===d.b+1);if(!a||!b)return '';const nx=d.next!=null?O.rounds[d.next]:null,sa=esc(a[2].split(' ').slice(-1)[0]),sb=esc(b[2].split(' ').slice(-1)[0]);
const cor=(r,side,lab)=>`<div class="wr-co ${side}"><em>${lab} · ${ord(r[0])} in the ranking</em><p class="wr-fl">${fl(r[3])}<b>${r[3]}</b></p><h4>${big(r)}</h4><strong>${r[4]}<small>pts</small></strong><p class="wr-lk">${nm(r)}</p></div>`;
let mv;const other=O.last[C];if(!nx&&other)mv=`<div class="wr-mv fin"><div><small>Final cut</small><b>${other.name} got the place</b>
<span>${sa} was last in by the ranking, ${d.gap} point${d.gap===1?'':'s'} ahead of ${sb}, but did not go to Paris</span></div></div>`;
else if(!nx)mv=`<div class="wr-mv fin"><div><small>Final cut</small><b>${sa} goes to Paris</b><span>${d.gap} point${d.gap===1?'':'s'} ahead of ${sb}</span></div></div>`;
else{const t=n=>n===1?'Win':'Top '+n,L=d.safe===99?['Safe','cannot be caught in '+esc(nx.city)]:d.safe>0?[t(d.safe),'keeps the place whatever '+sb+' does']:['Open duel','a win for '+sb+' changes it'],
Rr=d.need>0?[t(d.need),'jumps above '+sa+' if '+sa+' adds no points']:['Out of reach','not even a win is enough'];
mv=`<div class="wr-mv"><div><small>${sa} needs</small><b>${L[0]}</b><span>${L[1]}</span></div><p>Next World Cup<b>${esc(nx.city)}</b><span>${nx.date}</span></p><div><small>${sb} needs</small><b>${Rr[0]}</b><span>${Rr[1]}</span></div></div>`}
return `<article class="wr-vx tra oq-du"><header><span>The bubble · last place in against first place out</span><b>${nx?'Fight for the last ticket':'The last ticket'}</b></header>
<div class="wr-hp"><i style="--w:100%"></i><u>${d.gap}<small>pt${d.gap===1?'':'s'}</small></u><i class="r" style="--w:${a[4]?Math.round(100*b[4]/a[4]):0}%"></i></div>
<div class="wr-ring">${cor(a,'l','Last in')}<div class="wr-vsb"><b>VS</b></div>${cor(b,'r','First out')}</div>${mv}</article>`}
function draw(){if(!box)return;const A2=O.cats[C];if(!A2)return;if(R<0)R=A2.length-1;const S=A2[R];
document.querySelector('.oq-rd').innerHTML=O.rounds.map((r,i)=>`<button type="button" class="${i===R?'on ':''}${r.kind}" data-r="${i}"><small>${r.kind==='wch'?'World Championships':'World Cup'} · ${r.date}</small><b>${esc(r.city)}</b></button>`).join('');
const li=S.duel?S.duel.a+1:null,fo=S.duel?S.duel.b+1:null;let rows='';
S.rows.forEach(r=>{const m=r[7],mv=m==null?'<i class="mv eq">new</i>':m>0?`<i class="mv up">▲${m}</i>`:m<0?`<i class="mv dn">▼${-m}</i>`:'<i class="mv eq">–</i>';
rows+=`<div class="oq-r ${r[6]}${r[0]===li||r[0]===fo?' bub':''}"><span class="ps">${r[0]}</span>${mv}<span class="nm">${nm(r)}<small>${fl(r[3])}${r[3]}</small></span>
<span class="rs">${r[5]} result${r[5]===1?'':'s'}</span><span class="pt">${r[4]}</span>
<span class="st">${R===A2.length-1&&r[0]===li&&O.last[C]?'Place to '+O.last[C].country:ST[r[6]]}</span></div>`;
if(r[0]===li)rows+=`<div class="oq-cut">Cut line</div>`});
box.innerHTML=(S.worlds.length?`<div class="oq-wq"><small>Qualified at the Worlds</small>${S.worlds.map(w=>`<span>${fl(w[2])}${esc(w[1])}</span>`).join('')}</div>`:'')+duel(S.duel,S)+`<div class="oq-grid">${rows}</div>`}
const pg=document.getElementById('v-wr');
if(pg)pg.addEventListener('click',e=>{let b;
if(b=e.target.closest('.oq-gt .chip2')){C=b.dataset.c;R=-1;pg.querySelectorAll('.oq-gt .chip2').forEach(x=>x.classList.toggle('on',x===b));draw();return}
if(b=e.target.closest('.oq-rd button')){R=+b.dataset.r;draw()}});
draw()}
"""

def apply(SD):
    k='function find(q){'
    assert SD['JS'].count(k)==1
    SD['JS']=SD['JS'].replace(k,JS+k)
    assert SD['DATA'].count(',"EF":')==1
    SD['DATA']=SD['DATA'].replace(',"EF":',',"OQ":'+json.dumps(olympic_data(),separators=(',',':'),ensure_ascii=False)+',"EF":')
