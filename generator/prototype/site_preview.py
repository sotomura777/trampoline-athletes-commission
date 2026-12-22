# COMPETITION PREVIEW (20/12, approved by Pedro on a card). Class prefix: pv. Page #preview (v-pv)
# Who arrives in form: last five places, completed routines, scores and a form index, built ONLY with results of the
# 12 months before the competition. Example: World Championships 2026 (Nanjing), with the real result as a reveal.
# Individual trampoline only (the only discipline with routine data). Executed by site_full.py like site_race.py.
import paths
import read_rules
import sqlite3, json, html as _h
DB=paths.DATABASE+'trampoline.sqlite'
_PV=read_rules.rule_json('preview.json')
PV_EVENT=_PV['event_id']                     # event id of the competition previewed
PV_TITLE=_PV['title']; PV_PLACE=_PV['place']
PV_WINDOW_FROM=_PV['form_from']        # 12 months before the first day
PV_LAST=_PV['competitions_in_form_index']                          # competitions in the form index
PV_TOP=_PV['athletes_shown']                          # athletes shown
PV_MIN_ROUTINES=_PV['routines_needed_for_badges']                  # routines needed for the consistency and scoring badges
PV_POINTS=read_rules.world_cup_points()
PV_CATS=[('Women','Women Individual'),('Men','Men Individual')]

def _name(s):
    t=s.split(); k=0
    while k<len(t) and t[k]==t[k].upper() and not t[k].islower(): k+=1
    k=max(1,min(k,len(t)-1)) if len(t)>1 else 1
    return ' '.join(t[k:]+[w.title() if len(w)>2 or w.isalpha() else w for w in t[:k]]).strip()

def _places(rows):
    """rows of one event and category -> {wg_ids: place}; finalists by final rank, the others in order behind them."""
    rows=sorted(rows,key=lambda r:(r[3] is None,r[3] or 0,r[2] is None,r[2] or 0,r[1] or 999))
    return {r[0]:(int(r[3]) if r[3] else i) for i,r in enumerate(rows,1)}

def preview_data():
    c=sqlite3.connect(DB); q=lambda s,*a:c.execute(s,a).fetchall()
    cco=dict(q('select wg_id,country_code from athletes'))
    start=q('select min(start) from event_results where event_id=?',PV_EVENT)[0][0]
    out={'cats':{}}
    for _,cat in PV_CATS:
        sel="select wg_ids,rank_qualif,rank_semifinal,rank_final from event_results where event_id=? and category=? and age_category='Trampoline Senior' and wg_ids is not null"
        actual=_places(q(sel,PV_EVENT,cat))
        info={r[0]:(r[1],r[2]) for r in q("select wg_ids,gymnasts,country from event_results where event_id=? and category=?",PV_EVENT,cat)}
        evs=q("select distinct event_id,start from event_results where level='senior' and age_category='Trampoline Senior' and category=? and start<? and start>=? order by start",cat,start,PV_WINDOW_FROM)
        hist={}
        for eid,_ in evs:
            for k,p in _places(q(sel,eid,cat)).items(): hist.setdefault(k,[]).append(p)
        rows=[]
        for k,act in actual.items():
            h=hist.get(k,[]); last=h[-PV_LAST:]
            rt=q("select completed,compulsory,total from major_routines where discipline='TRA' and wg_id=? and date<? and date>=?",int(k),start,PV_WINDOW_FROM)
            ok=[t for cm,cp,t in rt if cm==1 and cp!=1 and t]
            nm,cc=info[k]
            if cc=='AIN': cc=cco.get(int(k),'AIN')
            rows.append({'id':k,'n':_name(nm),'cc':cc,'l5':last,'idx':round(sum(PV_POINTS.get(p,0) for p in last)/PV_LAST,1),
                         'done':sum(1 for cm,_,_ in rt if cm==1),'rt':len(rt),'avg':round(sum(ok)/len(ok),2) if ok else None,
                         'best':round(max(ok),2) if ok else None,'act':act})
        rows.sort(key=lambda r:(-r['idx'],r['n']))
        pick=[]; cnt={}
        for r in rows:                      # predicted final: best form index, two per federation like the real final
            if len(pick)<8 and cnt.get(r['cc'],0)<2: pick.append(r['id']); cnt[r['cc']]=cnt.get(r['cc'],0)+1
        top=rows[:PV_TOP]; el=[r for r in top if r['rt']>=PV_MIN_ROUTINES]
        bd={}
        if el:
            bd['Most consistent']=max(el,key=lambda r:(r['done']/r['rt'],r['rt']))['id']
            bd['Top scorer']=max(el,key=lambda r:r['avg'] or 0)['id']
        hot=[r for r in top if len(r['l5'])>=3]
        if hot: bd['Hot streak']=min(hot,key=lambda r:sum(r['l5'][-3:]))['id']
        out['cats'][cat]={'rows':top,'badges':bd,'called':sum(1 for i in pick if actual[i]<=8),'entries':len(rows),
                          'medals':[r['n'] for r in sorted(rows,key=lambda r:r['act'])[:3]],
                          'medalsIn':sum(1 for r in top[:8] if r['act']<=3)}
    return out

def build(wrap,phero,NOTE,flag):
    gens='<div class="filt pv-gt">'+''.join(f'<button type="button" class="chip2{" on" if i==0 else ""}" data-c="{c}">{g}</button>' for i,(g,c) in enumerate(PV_CATS))+'</div>'
    stage=(f'<div class="pv-st"><header><div><small>Preview · individual trampoline</small><h3>{PV_TITLE}<span>{PV_PLACE}</span></h3></div>'
           '<div class="pv-tg"><button type="button" class="on" data-m="pre">Before the event</button><button type="button" data-m="post">What happened</button></div></header>'
           '<div id="pvbox"></div></div>')
    how=('<section class="block"><div class="sh"><div><div class="kick">How to read it</div><h2 style="margin-top:8px">Form, not fortune telling</h2></div></div>'
         f'<p class="hm-src">Everything on the cards comes from the 12 months before the competition and nothing from the competition itself. <b>Last five</b> are the places in the last five individual competitions. '
         f'<b>Form</b> is the average of the World Cup points of those five places (60 for a win, 55, 50, 44 and so on). <b>Completed</b> counts routines finished out of routines started in semifinals, finals and the qualifications we have routine by routine, and it is an estimate. '
         '<b>Average</b> and <b>best</b> are scores of completed routines. Form shows who arrives well; it cannot tell who misses a routine on the day.</p></section>')
    return wrap('pv',False,phero('hpv','Preview','Who arrives in form','Before the big competitions: who has been consistent, who has been scoring and who can fight for what.'),
                'Before the competition','Preview','',gens+stage+how+NOTE('Example built on the World Championships 2026 to test the idea: the cards use only results from before the event, and "What happened" shows the real places. Completed routines are estimated. All federations are shown, because it is a world event.'))

CSS=r'''
.pv-gt{margin-bottom:16px}
.pv-st{border-radius:26px;padding:24px 28px 28px;color:#fff;background:radial-gradient(90% 60% at 50% 12%,#2f56e6 0,#0f23a0 46%,#000f3c 100%)}
.pv-st header{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:22px}
.pv-st header small{font:800 11.5px 'Inter Tight';letter-spacing:.2em;text-transform:uppercase;color:#9fb2ff}
.pv-st h3{margin:6px 0 0;font:italic 900 clamp(38px,5vw,64px)/.9 'Barlow Condensed';text-transform:uppercase}.pv-st h3 span{display:block;font-size:.5em;color:#ff4d82;margin-top:4px}
.pv-tg{display:flex;padding:4px;border-radius:12px;background:rgba(255,255,255,.12)}
.pv-tg button{border:0;background:none;color:#fff;cursor:pointer;padding:9px 16px;border-radius:9px;font:800 16px 'Barlow Condensed';text-transform:uppercase;letter-spacing:.04em}.pv-tg button.on{background:#fff;color:#000f3c}
.pv-sum{margin:0 0 18px;padding:14px 18px;border-radius:14px;background:linear-gradient(160deg,#fff1b8,#f0c040);color:#3a2703;font:600 15px/1.45 'Inter Tight'}.pv-sum b{font:italic 900 22px 'Barlow Condensed';margin-right:6px}
.pv-top{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.pv-c{position:relative;border-radius:18px;padding:18px 18px 16px;background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 1px rgba(255,255,255,.16);display:grid;gap:10px;align-content:start;overflow:hidden;animation:pvin .45s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--k)*60ms)}
.pv-c .pv-rk{position:absolute;right:10px;top:-8px;font:italic 900 96px/1 'Barlow Condensed';color:rgba(255,255,255,.1)}
.pv-c em{font:800 10.5px 'Inter Tight';font-style:normal;letter-spacing:.16em;text-transform:uppercase;color:#9fb2ff}
.pv-c h4{margin:0;font:italic 900 34px/.9 'Barlow Condensed';text-transform:uppercase}.pv-c h4 small{display:block;font-size:.5em;opacity:.8;margin-bottom:2px}.pv-c h4 .hm-n{font:inherit;text-transform:inherit;color:inherit}
.pv-cc{margin:0;font:800 12px 'Inter Tight';letter-spacing:.14em;display:flex;align-items:center}
.pv-bd{display:flex;gap:6px;flex-wrap:wrap;min-height:24px}.pv-bd span{font:800 10.5px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;padding:5px 9px;border-radius:6px;background:linear-gradient(160deg,#fff1b8,#f0c040);color:#3a2703}
.pv-l5{display:flex;gap:5px;align-items:center}.pv-l5 small,.pv-mt small{font:800 10px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#9fb2ff}.pv-l5 small{margin-right:4px}
.pv-l5 i{font:italic 900 18px/1 'Barlow Condensed';min-width:30px;padding:5px 0;text-align:center;border-radius:6px;background:rgba(255,255,255,.14)}.pv-l5 i.p{background:#f0c040;color:#3a2703}.pv-l5 i.f{background:#fff;color:#000f3c}
.pv-mt{display:grid;grid-template-columns:repeat(4,auto);justify-content:space-between;gap:8px;padding-top:10px;border-top:1px solid rgba(255,255,255,.16)}
.pv-mt b{display:block;font:italic 900 26px/1 'Barlow Condensed'}.pv-mt b u{text-decoration:none;font:700 11px 'Inter Tight';font-style:normal;opacity:.7;margin-left:2px}
.pv-pw{height:8px;border-radius:2px;background:rgba(255,255,255,.14);transform:skewX(-20deg);overflow:hidden}.pv-pw i{display:block;height:100%;width:var(--w);background:#ff4d82;animation:pvg .7s cubic-bezier(.2,.8,.2,1) both}
.pv-rs{display:none;align-items:center;gap:10px;padding:10px 12px;border-radius:10px;background:#fff;color:#000f3c;font:700 13px 'Inter Tight'}
.pv-rs b{font:italic 900 30px/1 'Barlow Condensed'}.pv-rs.md{background:linear-gradient(160deg,#fff1b8,#f0c040);color:#3a2703}.pv-rs.out{background:rgba(255,255,255,.16);color:#fff}
.pv-st.post .pv-rs{display:flex}.pv-st:not(.post) .pv-sum{display:none}
.pv-top .pv-c h4{font-size:46px}.pv-ls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:16px}.pv-ls .pv-c{padding:14px 14px 12px}.pv-ls .pv-c h4{font-size:26px}.pv-ls .pv-c .pv-rk{font-size:64px;top:-4px}.pv-ls .pv-mt b{font-size:21px}
@keyframes pvin{from{opacity:0;transform:translateY(18px)}}@keyframes pvg{from{width:0}}
@media (prefers-reduced-motion:reduce){.pv-c,.pv-pw i{animation:none}}
@media (max-width:1000px){.pv-top,.pv-ls{grid-template-columns:1fr}.pv-st{padding:18px 14px 18px;border-radius:20px}}
'''

JS=r"""
/* preview: cards drawn from D.PV (all numbers arrive computed) */
{const P=D.PV||{cats:{}},box=document.getElementById('pvbox'),st=document.querySelector('.pv-st'),ix=new Map(A.map((a,i)=>[String(a[0]),i]));let C=Object.keys(P.cats)[0];
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th'),ROLE=k=>k<3?'Title contender':k<8?'Final contender':'Outsider';
function card(r,k,S,mx){const ps=r.n.split(' '),ln=esc(ps.slice(-1)[0]),fn=esc(ps.slice(0,-1).join(' ')),bd=Object.keys(S.badges).filter(b=>S.badges[b]===r.id);
const nm=ix.has(r.id)?`<button type="button" class="hm-n" data-wg="${r.id}"><small>${fn}</small>${ln}</button>`:`<small>${fn}</small>${ln}`;
const res=r.act<=3?['md','Medal'] :r.act<=8?['','Final']:['out','No final'];
return `<article class="pv-c" style="--k:${k}"><span class="pv-rk">${k+1}</span><em>${ROLE(k)}</em><p class="pv-cc">${fl(r.cc)}${r.cc}</p><h4>${nm}</h4><div class="pv-bd">${bd.map(b=>`<span>${b}</span>`).join('')}</div>
<div class="pv-l5"><small>Last five</small>${r.l5.map(p=>`<i class="${p<=3?'p':p<=8?'f':''}">${p}</i>`).join('')||'<small>no results</small>'}</div>
<div class="pv-pw"><i style="--w:${Math.round(100*r.idx/mx)}%"></i></div>
<div class="pv-mt"><div><small>Form</small><b>${r.idx}</b></div><div><small>Completed</small><b>${r.rt?r.done+'<u>of '+r.rt+'</u>':'—'}</b></div><div><small>Average</small><b>${r.avg==null?'—':r.avg.toFixed(2)}</b></div><div><small>Best</small><b>${r.best==null?'—':r.best.toFixed(2)}</b></div></div>
<div class="pv-rs ${res[0]}"><b>${ord(r.act)}</b>${res[1]} in the real competition</div></article>`}
function draw(){if(!box)return;const S=P.cats[C];if(!S){box.innerHTML='';return}const mx=S.rows[0].idx||1;
box.innerHTML=`<p class="pv-sum"><b>${S.called} of 8</b>finalists were called by the form index, and ${S.medalsIn} of the 3 medallists were among the eight favourites. Podium: ${S.medals.map(esc).join(', ')}. ${S.entries} athletes took part.</p>
<div class="pv-top">${S.rows.slice(0,3).map((r,k)=>card(r,k,S,mx)).join('')}</div><div class="pv-ls">${S.rows.slice(3).map((r,k)=>card(r,k+3,S,mx)).join('')}</div>`}
const pg=document.getElementById('v-pv');
if(pg)pg.addEventListener('click',e=>{let b;
if(b=e.target.closest('.pv-gt .chip2')){C=b.dataset.c;pg.querySelectorAll('.pv-gt .chip2').forEach(x=>x.classList.toggle('on',x===b));draw();return}
if(b=e.target.closest('.pv-tg button')){pg.querySelectorAll('.pv-tg button').forEach(x=>x.classList.toggle('on',x===b));st.classList.toggle('post',b.dataset.m==='post')}});
draw()}
"""

def apply(SD):
    k='function find(q){'
    assert SD['JS'].count(k)==1
    SD['JS']=SD['JS'].replace(k,JS+k)
    assert SD['DATA'].count(',"EF":')==1
    SD['DATA']=SD['DATA'].replace(',"EF":',',"PV":'+json.dumps(preview_data(),separators=(',',':'),ensure_ascii=False)+',"EF":')
