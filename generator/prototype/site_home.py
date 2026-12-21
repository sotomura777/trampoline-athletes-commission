# HOME "what's on" band + REIGNING CHAMPIONS page (20/12, asked by Pedro). Class prefix: hm
# - Home: live now / next competitions (official World Gymnastics calendar, data/wg_events/calendar.json), vote-open notice, strip with the reigning individual trampoline champions
# - #champions (v-ch): current world, European and World Cup series champions, by discipline and gender, read from the database
# Executed by site_full.py: HM['build'](wrap,phero,NOTE,flag) -> dict(HOME, PAGE); HM['CSS']; HM['apply'](SD) adds the JS next to the athlete code.
import paths
import sqlite3, json, re, html as _h, datetime as _dt
DB=paths.DATABASE+'trampoline.sqlite'
CALF=paths.DATA+'wg_events/calendar.json'
WG_EV='https://www.gymnastics.sport/site/events/detail.php?id='
# votes that are open right now: (title, is_example). Empty list = no notice on the Home.
VOTES_OPEN=[('Votes are open', True)]
WORLD='39th Trampoline & Tumbling World Championships'; EURO='2026 Senior European Championships'
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def _dates(a,b):
    x=_dt.date.fromisoformat(a); y=_dt.date.fromisoformat(b)
    if x.month==y.month: return f'{x.day}–{y.day} {MON[x.month-1]} {x.year}' if x!=y else f'{x.day} {MON[x.month-1]} {x.year}'
    return f'{x.day} {MON[x.month-1]} – {y.day} {MON[y.month-1]} {y.year}'
def _name(s):
    t=s.split(); k=0
    while k<len(t) and t[k]==t[k].upper() and not t[k].islower(): k+=1
    k=max(1,min(k,len(t)-1)) if len(t)>1 else 1
    return ' '.join(t[k:]+[w.title() if len(w)>2 or w.isalpha() else w for w in t[:k]]).strip()
def build(wrap,phero,NOTE,flag,lead_spring=None,lead_track=None):
    c=sqlite3.connect(DB); q=lambda s,*a: c.execute(s,a).fetchall()
    EU=json.load(open(paths.PROTO+'europe.json'))['codes']
    known={w for (w,) in q('select distinct r.wg_id from results r join athletes a on a.wg_id=r.wg_id where a.country_code in (%s)'%','.join('?'*len(EU)),*EU)}
    # ---------- calendar
    evs=sorted(json.load(open(CALF))['data'],key=lambda e:e['startevent'])
    def ev(e):
        ds=[d['code'] for d in e['disciplines']]; cc=e['city']['country']['code']; t=e['title']
        oq='Qualifying OG' in t; t=re.sub(r'\s*\(Qualifying OG[^)]*\)','',t)
        tags=''.join(f'<span class="tg {d.lower()}">{d}</span>' for d in ('TRA','DMT','TUM') if d in ds)
        return (f'<a class="hm-ev" href="{WG_EV}{e["id"]}" target="_blank" rel="noopener" data-s="{e["startevent"]}" data-e="{e["endevent"]}">'
                f'<span class="hm-st"><i></i><b></b></span><span class="hm-dt">{_dates(e["startevent"],e["endevent"])}</span>'
                f'<span class="hm-tt">{_h.escape(t)}</span><span class="hm-ci">{flag(cc)}{_h.escape(e["city"]["name"].title())} · {cc}</span>'
                f'<span class="hm-tg">{tags}{"<em>Olympic qualifier</em>" if oq else ""}</span></a>')
    # ---------- champions
    def champs(event):
        return q("select age_category,category,gymnasts,country,wg_ids,score_final from event_results where event=? and level='senior' and rank_final=1",event)
    def series():
        s=q("select max(season) from world_cup_series_top3")[0][0]
        return s,q("select category,gymnast,noc,points from world_cup_series_top3 where season=? and rank=1",s)
    GROUPS=[('Individual trampoline','Olympic event',('Women Individual','Men Individual'),'tra oly'),
            ('Trampoline teams','',('Women Team Trampoline','Men Team Trampoline'),'tra'),
            ('Synchronised trampoline','Pairs',('Women Synchro','Men Synchro','Mixed Synchro'),'tra'),
            ('Double mini','',('Women Double-Mini','Men Double-Mini','Women Team Double-Mini','Men Team Double-Mini'),'dmt'),
            ('Tumbling','',('Women Tumbling','Men Tumbling','Women Team Tumbling','Men Team Tumbling'),'tum'),
            ('Team all-around','',('Team All-Around',),'tra')]
    def lab(cat):
        g='Women' if cat.startswith('Women') else 'Men' if cat.startswith('Men') else 'Mixed' if cat.startswith('Mixed') else ''
        return (g+(' · team' if 'Team' in cat and g else '')) or 'Mixed team'
    def card(cat,names,cc,ids,val,unit):
        ns=[n.strip() for n in names.split(' / ')]; team='Team' in cat
        ids=[int(x) for x in str(ids).split('|')] if ids else []
        def one(n,i):
            w=ids[i] if i<len(ids) else None
            t=_h.escape(_name(n))
            return f'<button type="button" class="hm-n" data-wg="{w}">{t}</button>' if w in known else f'<span class="hm-n">{t}</span>'
        if team: body=f'<b class="hm-tm">{flag(cc)}{cc}</b><small>{", ".join(_h.escape(_name(n)) for n in ns)}</small>'
        else: body=f'<b>{"<i>&amp;</i>".join(one(n,i) for i,n in enumerate(ns))}</b><small>{flag(cc)}{cc}</small>'
        v=f'<span class="hm-v">{val:g}<i>{unit}</i></span>' if val is not None else ''
        return f'<div class="hm-c{" team" if team else ""}"><span class="hm-g">{lab(cat)}</span>{body}{v}</div>'
    def panel(key,rows,unit,on=False):
        by={}
        for cat,names,cc,ids,val in rows: by.setdefault(cat,[]).append((cat,names,cc,ids,val,unit))
        out=''
        for title,sub,cats,cls in GROUPS:
            cs=''.join(card(*r) for k in cats for r in by.get(k,[]))
            if cs: out+=f'<div class="hm-grp {cls}"><h3>{title}{f"<small>{sub}</small>" if sub else ""}</h3><div class="hm-cs">{cs}</div></div>'
        return f'<div class="hm-p{" on" if on else ""}" data-t="{key}">{out}</div>'
    W=[(r[1],r[2],r[3],r[4],r[5]) for r in champs(WORLD)]; E=[(r[1],r[2],r[3],r[4],r[5]) for r in champs(EURO)]
    season,S=series(); sy=season[:4]
    S=[(cat,g,noc,None,pts) for cat,g,noc,pts in S]
    tabs=('<div class="ytabs hm-tabs">'
          f'<button class="ybib on" data-t="w"><small>Nanjing 2026</small><b>World</b></button>'
          f'<button class="ybib" data-t="e"><small>Portimão 2026</small><b>European</b></button>'
          f'<button class="ybib" data-t="s"><small>Season {sy}</small><b>World Cup series</b></button></div>')
    body=(tabs+panel('w',W,'pts',True)+panel('e',E,'pts')+panel('s',S,'series pts')
          +'<p class="hm-src">Winners of the final at the last World Championships and European Championships, and first place in the official World Ranking of the World Cup series. Source: World Gymnastics results. Team scores are ranking points as published.</p>')
    PAGE=wrap('ch',False,phero('hch','Reigning champions','The ones to beat','Who holds each title right now: world, European and World Cup series, discipline by discipline.'),
              'Current title holders','Reigning champions','',body)
    # ---------- home strip: reigning individual trampoline champions (Olympic event)
    def ind(rows,cat):
        r=[x for x in rows if x[0]==cat]
        return f'{flag(r[0][2])}{_h.escape(_name(r[0][1]))}' if r else '—'
    strip=''.join(f'<span><small>{t}</small><b>{ind(rows,"Women Individual")}</b><b>{ind(rows,"Men Individual")}</b></span>' for t,rows in (('World',W),('European',E),('World Cup series',S)))
    votes=''.join(f'<a class="hm-al vote" href="#votes"><i></i><b>{_h.escape(t)}</b><span>Have your say{" · example" if ex else ""} →</span></a>' for t,ex in VOTES_OPEN)
    HOME=('<section class="block hm-now" style="padding-top:40px"><div class="hm-als"><a class="hm-al live" href="#live" hidden><i></i><b>Live now</b><span></span></a>'+votes+'</div>'
          '<div class="sh"><div><div class="kick">Events</div><h2 style="margin-top:8px">Next competitions</h2></div><a class="more" href="#calendar">Full calendar →</a></div>'
          '<div class="hm-evs">'+''.join(ev(e) for e in evs)+'</div>'
          '<a class="hm-rc" href="#champions"><em>Reigning champions<small>Individual trampoline</small></em>'+strip+'<u>All champions →</u></a></section>')
    PKP,PKH=power(wrap,phero,NOTE,flag,lead_spring,lead_track,known)
    HOME=HOME.replace('</section>',PKH+'</section>')
    return dict(HOME=HOME,PAGE=PAGE+PKP)
# ---------- POWER RANKING of the year (Pedro 20/12): points per place, by discipline and gender, individual events (synchro = pairs), Europeans only
PR_YEAR=2026
PR_YEARS=[2022,2023,2024,2025,2026]   # seasons shown on the page (results by event with semifinals are reliable from 2022)
# base value of each competition. Olympic discipline (individual trampoline) and the others have their own ladder.
PR_BASE_OLY={'OG':1500,'W':1000,'OQ':600,'E':500,'G':400,'WC':300,'C':150}
PR_BASE_NON={'WG':1200,'W':1000,'E':600,'G':400,'WC':300,'C':150}
PR_EURO_CHAMPION=650      # individual trampoline: European champion sits above gold at an Olympic-qualifying World Cup
PR_FINAL={1:100,2:80,3:70,4:60,5:55,6:50,7:45,8:40}   # % of the base, final
PR_SEMI=(25,10)           # % for places 9 and 24 (step down between them): a jump below the final
PR_QUAL=(5,2)             # % for places 25 and 30: a jump below the semifinal
# athletes who earned the next phase but were left out by the country quota (3 per country in the semifinal, 2 in the final, 1 pair in synchro):
# 'last' = points of the last place of the phase they earned (24th / 8th); 'phase' = best place of the phase they stayed in (25th / 9th); 'merit' = the place they earned
PR_QUOTA='last'
PR_LEVELS=[('Olympic Games','OG'),('World Games','WG'),('World Championships','W'),('Olympic-qualifying World Cup','OQ'),('European Championships','E'),('European Games and Asian Games','G'),('Other World Cups','WC'),('Other continental championships','C')]
def _lvl(e):
    if 'World Championships' in e: return 'W'
    if 'European Championships' in e: return 'E'
    if 'World Cup' in e: return 'OQ' if 'Qualifying OG' in e else 'WC'
    if 'World Games' in e: return 'WG'
    if 'European Games' in e or 'Asian Games' in e: return 'G'
    if 'Olympiad' in e: return 'OG'
    if 'Championships' in e: return 'C'
def _pct(place):
    if place<=8: return PR_FINAL[place]
    if place<=24: return PR_SEMI[0]-(PR_SEMI[0]-PR_SEMI[1])*(place-9)/15
    if place<=30: return PR_QUAL[0]-(PR_QUAL[0]-PR_QUAL[1])*(place-25)/5
    return 0
def power_rows(year=None):
    import pandas as pd
    c=sqlite3.connect(DB); EU=set(json.load(open(paths.PROTO+'europe.json'))['codes'])
    d=pd.read_sql("select * from event_results where level='senior' and year=?",c,params=(year or PR_YEAR,))
    d['lv']=d.event.map(_lvl); d=d[d.lv.notna()&~d.category.str.contains('Team')&d.wg_ids.notna()].copy()
    out=[]
    for (eid,cat),g in d.groupby(['event_id','category']):
        oly=cat in ('Men Individual','Women Individual'); base=(PR_BASE_OLY if oly else PR_BASE_NON).get(g.lv.iloc[0])
        if not base: continue
        nf=int(g.rank_final.notna().sum()); ns=int(g.rank_semifinal.notna().sum())
        for r in g.itertuples():
            f,s,q=r.rank_final,r.rank_semifinal,r.rank_qualif
            if f==f: place=int(f)
            elif s==s:
                place=max(int(s),nf+1 if nf else 9)
                if nf and int(s)<=nf: place={'last':nf,'phase':nf+1,'merit':int(s)}[PR_QUOTA]   # earned the final, out by quota
            elif q==q:
                place=int(q)
                if ns:
                    place=max(place,ns+1)
                    if int(q)<=ns: place={'last':ns,'phase':ns+1,'merit':max(int(q),nf+1)}[PR_QUOTA]   # earned the semifinal, out by quota
                elif nf: place=max(place,nf+1)
            else: continue
            p=_pct(place)*base/100
            if oly and r.lv=='E' and place==1: p=PR_EURO_CHAMPION
            if p>0: out.append((cat,r.wg_ids,r.gymnasts,r.country,round(p)))
    x=pd.DataFrame(out,columns=['cat','ids','names','cc','pts'])
    res={}
    for cat,g in x.groupby('cat'):
        t=g.groupby('ids').agg(names=('names','last'),cc=('cc',lambda s:([k for k in s if k!='AIN'] or ['AIN'])[-1]),pts=('pts','sum'),n=('pts','size')).reset_index()
        cco={r.wg_id:r.country_code for r in pd.read_sql('select wg_id,country_code from athletes',c).itertuples()}
        t['cc']=[cco.get(int(str(i).split('|')[0]),k) if k=='AIN' else k for i,k in zip(t.ids,t.cc)]
        t=t[t.cc.isin(EU)].sort_values(['pts','names'],ascending=[False,True]).reset_index(drop=True)
        res[cat]=[(r.ids,r.names,r.cc,int(r.pts),int(r.n)) for r in t.itertuples()]
    return res
PR_TABS=[('tra','Trampoline','Individual · Olympic event',[('Women','Women Individual'),('Men','Men Individual')]),
         ('syn','Synchronised','Pairs',[('Women','Women Synchro'),('Men','Men Synchro'),('Mixed','Mixed Synchro')]),
         ('dmt','Double mini','',[('Women','Women Double-Mini'),('Men','Men Double-Mini')]),
         ('tum','Tumbling','',[('Women','Women Tumbling'),('Men','Men Tumbling')])]
def power(wrap,phero,NOTE,flag,lead_spring,lead_track,known):
    R=power_rows()
    def nm(ids,names):
        ns=[_name(n.strip()) for n in names.split(' / ')]; ii=str(ids).split('|')
        return ' <i class="amp">&amp;</i> '.join((f'<button type="button" class="hm-n" data-wg="{ii[k]}">{_h.escape(n)}</button>' if k<len(ii) and int(ii[k]) in known else _h.escape(n)) for k,n in enumerate(ns))
    def board(k,gen,cat,top=10):
        rows=R.get(cat,[])[:top]
        if not rows: return ''
        mx=rows[0][3]; data=[(v,round(100*v/mx),nm(i,n),cc,rk+1) for rk,(i,n,cc,v,_) in enumerate(rows)]
        inner=(lead_track if k=='tum' else lead_spring)(data,' pts','%d')
        return f'<article class="poll voted lead hm-pk"><div class="phd"><span class="tg {"tra" if k=="syn" else k}">{("TRA" if k=="syn" else k.upper())}</span><span class="stt">{gen} · {PR_YEAR}</span></div><h3>{gen}</h3><div class="opts">{inner}</div></article>'
    years='<div class="ytabs hm-py">'+''.join(f'<button class="ybib{" on" if y==PR_YEAR else ""}" data-y="{y}"><small>Season</small><b>{y}</b></button>' for y in PR_YEARS)+'</div>'
    tabs=years+'<div class="filt hm-pt">'+''.join(f'<button type="button" class="chip2{" on" if i==0 else ""}" data-t="{k}">{t}</button>' for i,(k,t,_,_) in enumerate(PR_TABS))+'</div>'
    tabs+='<div class="filt hm-pv"><button type="button" class="chip2 on" data-v="ath">Athletes</button><button type="button" class="chip2" data-v="nat">Countries</button></div>'
    panels='<div id="hmpk"></div>'
    pl=[1,2,3,4,5,6,7,8,9,16,24,25,30]
    pt=('<table class="hm-tb"><thead><tr><th>Competition</th><th>Individual trampoline</th><th>Synchronised, double mini, tumbling</th></tr></thead><tbody>'
        +''.join(f'<tr><td>{n}</td><td>{("%d"%PR_BASE_OLY[k]+(" · champion %d"%PR_EURO_CHAMPION if k=="E" else "")) if k in PR_BASE_OLY else "—"}</td><td>{PR_BASE_NON.get(k,"—")}</td></tr>' for n,k in PR_LEVELS)+'</tbody></table>'
        '<table class="hm-tb"><thead><tr><th>Place</th>'+''.join(f'<th>{p}</th>' for p in pl)+'</tr></thead><tbody><tr><td>% of the value</td>'+''.join(f'<td>{_pct(p):g}</td>' for p in pl)+'</tr></tbody></table>')
    how=('<section class="block"><div class="sh"><div><div class="kick">How it is counted</div><h2 style="margin-top:8px">Points for every place</h2></div></div>'
         '<p class="hm-src">Each competition has a value and each place takes a share of it: finalists first to eighth, then a step down for semifinalists (9th to 24th) and another for places 25 to 30. '
         'Everything an athlete did in the season is added up. Individual events only; in synchronised a pair is ranked as a pair. The country ranking adds up the points of all the athletes of each federation in that event. An athlete who earned the next phase but was left out by the limit per country takes the points of the last place of that phase.</p>'+pt+'</section>')
    PAGE=wrap('pk',False,phero('hpk','Power ranking','Who had the best season','Every final, semifinal and place of the season, weighed by how much each competition matters.'),
              'Season by season','Power ranking','',tabs+panels+how+NOTE('European federations only. Results from the official World Gymnastics event pages; points and values set by the commission and open to tuning.'))
    def top1(cat):
        r=R.get(cat,[]); 
        return f'{flag(r[0][2])}{_h.escape(" & ".join(_name(n.strip()) for n in r[0][1].split(" / ")))}<i>{r[0][3]}</i>' if r else '—'
    HOME=('<a class="hm-rc hm-pr" href="#ranking"><em>Power ranking<small>Season '+str(PR_YEAR)+' leaders</small></em>'
          +''.join(f'<span><small>{t}</small><b>{top1(g[0][1])}</b><b>{top1(g[1][1])}</b></span>' for k,t,_,g in PR_TABS if k!='syn')+'<u>Full ranking →</u></a>')
    return PAGE,HOME
PCSS=r'''
.hm-pt{margin-bottom:10px}.hm-pv{margin-bottom:18px}.hm-pv .chip2{font-size:15px;padding:6px 14px}.hm-pp{display:none}.hm-pp.on{display:block}.hm-ps{font:700 11px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#b98512;margin:0 0 14px}
.hm-pk .hm-n{font:inherit}.hm-pk .amp{font-style:normal;opacity:.55}
.hm-tb{width:100%;border-collapse:collapse;margin:18px 0 6px;font:500 14px 'Inter Tight';color:#000f3c}.hm-tb th{text-align:left;font:700 10.5px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#4a5578;padding:8px 10px;border-bottom:2px solid #000f3c}
.hm-tb td{padding:9px 10px;border-bottom:1px solid rgba(0,15,60,.12)}.hm-tb td:first-child{font-weight:700}
.hm-pr{margin-top:12px}.hm-pr span b i{font:800 13px 'Barlow Condensed';font-style:normal;color:#0f23a0;margin-left:7px}
@media (max-width:900px){.hm-tb{display:block;overflow-x:auto;white-space:nowrap}}
'''
CSS=r'''
.hm-als{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:22px}.hm-als:empty{display:none}
.hm-al{display:flex;align-items:center;gap:10px;padding:10px 16px 10px 14px;border-radius:999px;background:#000f3c;color:#fff;font:600 14px 'Inter Tight'}
.hm-al[hidden]{display:none}.hm-al b{font:800 17px 'Barlow Condensed';letter-spacing:.06em;text-transform:uppercase}.hm-al span{opacity:.8}
.hm-al i{width:9px;height:9px;border-radius:50%;background:#e60046;flex:none}.hm-al.live{background:#e60046}.hm-al.live i{background:#fff;animation:hmp 1.4s ease-in-out infinite}
.hm-al.vote{background:#fff;color:#000f3c;box-shadow:0 0 0 1px rgba(0,15,60,.14)}.hm-al.vote i{background:#1f4fd8}
@keyframes hmp{50%{opacity:.25}}
.hm-evs{display:grid;grid-template-columns:1.15fr 1fr;gap:0 28px;align-items:start}
.hm-ev{display:grid;grid-template-columns:150px 1fr auto;grid-template-areas:"dt tt tg" "dt ci tg";gap:2px 16px;align-items:center;padding:15px 4px;border-bottom:1px solid rgba(0,15,60,.12);color:#000f3c;grid-column:2}
.hm-ev.past,.hm-ev.off{display:none}
.hm-dt{grid-area:dt;font:800 19px 'Barlow Condensed';letter-spacing:.03em;text-transform:uppercase;color:#0f23a0}
.hm-tt{grid-area:tt;font:800 22px/1.1 'Barlow Condensed';text-transform:uppercase;letter-spacing:.02em}
.hm-ci{grid-area:ci;font:500 13.5px 'Inter Tight';color:#4a5578}.hm-tg{grid-area:tg;display:flex;gap:5px;align-items:center;flex-wrap:wrap;justify-content:flex-end}
.hm-tg em{font:700 10.5px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#e60046;font-style:normal;flex-basis:100%;text-align:right}
.hm-st{display:none}
.hm-ev:hover .hm-tt{color:#0f23a0}
.hm-ev.first{grid-column:1;grid-row:1 / span 6;display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding:30px 32px 32px;border:0;border-radius:22px;background:#0f23a0;color:#fff;position:relative;overflow:hidden;min-height:300px}
.hm-ev.first::before{content:"";position:absolute;left:0;right:0;bottom:0;height:9px;background:#d81e3a;box-shadow:inset 0 4px 0 -3px #fff}
.hm-ev.first::after{content:"";position:absolute;right:-70px;top:-70px;width:260px;height:260px;border-radius:50%;border:1px solid rgba(255,255,255,.16);box-shadow:0 0 0 46px rgba(255,255,255,.045),0 0 0 92px rgba(255,255,255,.03)}
.hm-ev.first .hm-st{display:flex;align-items:center;gap:8px;font:700 12px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;color:#c9d4ff}
.hm-ev.first .hm-st i{width:8px;height:8px;border-radius:50%;background:#fff}.hm-ev.first.live .hm-st{color:#fff}.hm-ev.first.live .hm-st i{background:#e60046;animation:hmp 1.4s ease-in-out infinite}
.hm-ev.first .hm-st b{font-weight:700}
.hm-ev.first .hm-dt{color:#fff;font-size:26px;margin-top:auto}.hm-ev.first .hm-tt{font-size:46px;line-height:.98;max-width:13em}.hm-ev.first:hover .hm-tt{color:#fff}
.hm-ev.first .hm-ci{color:#dbe3ff;font-size:15px}.hm-ev.first .hm-tg{justify-content:flex-start}.hm-ev.first .hm-tg em{color:#fff;flex-basis:auto;margin-left:6px}
.hm-rc{display:flex;align-items:center;gap:8px 34px;flex-wrap:wrap;margin-top:30px;padding:18px 24px;border-radius:18px;background:#f3f5fc;color:#000f3c}
.hm-rc em{font:800 21px/1 'Barlow Condensed';text-transform:uppercase;letter-spacing:.04em;font-style:normal}.hm-rc em small{display:block;margin-top:5px;font:700 10.5px 'Inter Tight';letter-spacing:.14em;color:#b98512}
.hm-rc>span{display:grid;gap:3px}.hm-rc span small{font:700 10.5px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#1f4fd8}.hm-rc span b{font:600 14.5px 'Inter Tight';white-space:nowrap}
.hm-rc u{margin-left:auto;text-decoration:none;font:700 14px 'Inter Tight';color:#0f23a0}
/* champions page */
.hm-tabs{margin-bottom:26px}.hm-p{display:none}.hm-p.on{display:block}
.hm-grp{padding:22px 0 26px;border-top:1px solid rgba(0,15,60,.12)}.hm-grp h3{display:flex;align-items:baseline;gap:12px;font:800 28px 'Barlow Condensed';text-transform:uppercase;letter-spacing:.03em;color:#000f3c;margin:0 0 14px}
.hm-grp h3 small{font:700 11px 'Inter Tight';letter-spacing:.14em;color:#1f4fd8}.hm-grp.oly h3 small{color:#b98512}
.hm-cs{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.hm-c{position:relative;display:grid;gap:5px;align-content:start;padding:18px 20px 18px 22px;border-radius:16px;background:#fff;box-shadow:0 0 0 1px rgba(0,15,60,.1);color:#000f3c}
.hm-c::before{content:"";position:absolute;left:0;top:16px;bottom:16px;width:3px;border-radius:2px;background:#1f4fd8}.hm-grp.tum .hm-c::before{background:#d81e3a}.hm-grp.dmt .hm-c::before{background:#000f3c}
.hm-grp.oly .hm-c{background:linear-gradient(135deg,#fffdf3,#fff6d6);box-shadow:0 0 0 1px #e9cf7a}.hm-grp.oly .hm-c::before{background:#d9a520}
.hm-g{font:700 10.5px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#4a5578}
.hm-c>b{font:800 27px/1.05 'Barlow Condensed';text-transform:uppercase;letter-spacing:.02em}.hm-grp.oly .hm-c>b{font-size:34px}
.hm-c>b i{font-style:normal;font-weight:600;color:#8a93b0;margin:0 .3em}.hm-n{font:inherit;color:inherit;letter-spacing:inherit;text-transform:inherit;background:none;border:0;padding:0;text-align:left}
button.hm-n{cursor:pointer}button.hm-n:hover{color:#0f23a0;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}
.hm-c small{font:500 13px/1.4 'Inter Tight';color:#4a5578}.hm-c.team>b{font-size:24px}
.hm-v{font:800 17px 'Barlow Condensed';color:#0f23a0;margin-top:4px}.hm-v i{font:600 11px 'Inter Tight';font-style:normal;letter-spacing:.08em;text-transform:uppercase;color:#4a5578;margin-left:5px}
.hm-src{margin-top:8px;font:500 13px/1.5 'Inter Tight';color:#4a5578;max-width:70ch}
@media (max-width:900px){.hm-evs{grid-template-columns:1fr}.hm-ev,.hm-ev.first{grid-column:1}.hm-ev.first{grid-row:auto;min-height:240px;padding:24px 22px 28px;margin-bottom:6px}.hm-ev.first .hm-tt{font-size:36px}
.hm-ev{grid-template-columns:1fr auto;grid-template-areas:"dt tg" "tt tt" "ci ci"}.hm-rc u{margin-left:0}.hm-grp.oly .hm-c>b{font-size:29px}}
'''
JS=r'''
/* home: next competitions, live now; champions page */
{const D0=new Date(),T=new Date(D0.getFullYear(),D0.getMonth(),D0.getDate()).getTime(),day=864e5,P=s=>{const a=s.split('-');return new Date(+a[0],a[1]-1,+a[2]).getTime()};
const es=[...document.querySelectorAll('.hm-ev')];let n=0,lv=[];
es.forEach(e=>{const s=P(e.dataset.s),x=P(e.dataset.e);if(x<T){e.classList.add('past');return}
const live=s<=T,d=Math.round((s-T)/day),st=e.querySelector('.hm-st b');if(live)lv.push(e);
if(n===0){e.classList.add('first');if(live)e.classList.add('live');st.textContent=live?'Live now':d===1?'Next up · tomorrow':'Next up · in '+d+' days'}
if(n>5)e.classList.add('off');n++});
const al=document.querySelector('.hm-al.live');if(al&&lv.length){al.hidden=false;al.querySelector('span').textContent=lv.map(e=>e.querySelector('.hm-tt').textContent+' · '+e.querySelector('.hm-ci').textContent).join('  |  ')+' →'}
if(!n){const b=document.querySelector('.hm-evs');if(b)b.innerHTML='<p class="hm-src">No competitions announced yet. See the full calendar.</p>'}
const tb=document.querySelector('.hm-tabs');if(tb)tb.addEventListener('click',e=>{const b=e.target.closest('.ybib');if(!b)return;tb.querySelectorAll('.ybib').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.hm-p').forEach(p=>p.classList.toggle('on',p.dataset.t===b.dataset.t))});
document.addEventListener('click',e=>{const t=e.target.closest('button.hm-n');if(!t)return;const i=A.findIndex(a=>a[0]==t.dataset.wg);if(i>=0){show(i);location.hash='#athlete';scrollTo(0,0)}});}
'''
def apply(SD):
    k='function find(q){'
    assert SD['JS'].count(k)==1
    SD['JS']=SD['JS'].replace(k,JS+PJS+k)
    assert SD['DATA'].count(',"EF":')==1
    SD['DATA']=SD['DATA'].replace(',"EF":',',"PK":'+json.dumps(power_data(),separators=(',',':'))+',"EF":')

def power_data():
    out={}
    for y in PR_YEARS:
        R=power_rows(y)
        out[y]={cat:[[str(i),' & '.join(_name(n.strip()) for n in names.split(' / ')),cc,pts] for i,names,cc,pts,_ in R.get(cat,[])[:10]] for _,_,_,gens in PR_TABS for _,cat in gens}
        nat={}
        for _,_,_,gens in PR_TABS:
            for _,cat in gens:
                t={}
                for i,names,cc,pts,_ in R.get(cat,[]): t[cc]=t.get(cc,0)+pts
                nat[cat]=sorted(([cc,p] for cc,p in t.items()),key=lambda x:-x[1])[:10]
        out[y]['NAT']=nat
    return out
PJS=r"""
/* power ranking: boards drawn from D.PK */
{const box=document.getElementById('hmpk'),TABS="""+json.dumps([[k,sub,gens] for k,_,sub,gens in PR_TABS])+r""",ix=new Map(A.map((a,i)=>[String(a[0]),i]));let V='ath',Y='"""+str(PR_YEAR)+r"""',T='tra';
const nm=r=>{const ids=r[0].split('|'),ns=r[1].split(' & ');return ns.map((n,k)=>ix.has(ids[k])?`<button type="button" class="hm-n" data-wg="${ids[k]}">${esc(n)}</button>`:esc(n)).join(' <i class="amp">&amp;</i> ')};
function draw(){if(!box)return;const t=TABS.find(x=>x[0]===T),P0=(D.PK||{})[Y]||{},P=V==='nat'?(P0.NAT||{}):P0;
box.innerHTML=(t[1]?`<p class="hm-ps">${t[1]}</p>`:'')+'<div class="pgrid">'+t[2].map(g=>{const rows=P[g[1]]||[];if(!rows.length)return `<article class="poll lead soonb hm-pk"><div class="phd"><span class="stt">${g[0]} · ${Y}</span></div><h3>${g[0]}</h3><div class="psub">No results for this season in our data yet.</div></article>`;const mx=V==='nat'?rows[0][1]:rows[0][3];
return `<article class="poll voted lead hm-pk"><div class="phd"><span class="tg ${T==='syn'?'tra':T}">${T==='syn'?'TRA':T.toUpperCase()}</span><span class="stt">${g[0]} · ${Y}</span></div><h3>${g[0]}</h3><div class="opts">`+rows.map((r,k)=>{if(V==='nat')r=['',D.CN[r[0]]||r[0],r[0],r[1]];const p=Math.round(100*r[3]/mx),who=`<i class="rk">${k+1}</i>${V==='nat'?esc(r[1]):nm(r)} <small>${fl(r[2])}${r[2]}</small>`;
return T==='tum'?`<div class="lane${k?'':' win'}" style="--n:${p}"><i class="fill"></i><span class="lb">${who}</span><em><b>${r[3]}</b> pts</em></div>`:`<div class="spo${k?'':' win'}" style="--p:${p}%"><span class="sl">${who}</span><span class="sline"><i class="spad"></i><span class="sp">${sp}</span><i class="knob"></i><em>${r[3]}<small> pts</small></em></span></div>`}).join('')+'</div></article>'}).join('')+'</div>'}
const py=document.querySelector('.hm-py'),pt=document.querySelector('.hm-pt');
if(py)py.addEventListener('click',e=>{const b=e.target.closest('.ybib');if(!b)return;Y=b.dataset.y;py.querySelectorAll('.ybib').forEach(x=>x.classList.toggle('on',x===b));draw()});
if(pt)pt.addEventListener('click',e=>{const b=e.target.closest('.chip2');if(!b)return;T=b.dataset.t;pt.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===b));draw()});
const pv=document.querySelector('.hm-pv');if(pv)pv.addEventListener('click',e=>{const b=e.target.closest('.chip2');if(!b)return;V=b.dataset.v;pv.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===b));draw()});
draw()}
"""
