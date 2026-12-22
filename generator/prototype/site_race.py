# WORLD CUP RACE + ROAD TO LA 2028 (20/12, asked by Pedro). Class prefix: wr. Page #race (v-wr)
# - World Cup series standings after every round of the season, computed from event_results with the official points per place
#   (World Cup Rules 2025-2028, art. 16), best results counted per discipline, and the duels for the title and for the podium
#   with what each one needs at the next round.
# - Road to Los Angeles 2028: how the qualification works and the qualifying World Cups already on the calendar.
# Executed by site_full.py: WR['apply'](SD) adds data D.WR and the JS; WR['build'](wrap,phero,NOTE,flag) -> PAGE; WR['CSS'].
import paths
import read_rules
import sqlite3, json, html as _h
DB=paths.DATABASE+'trampoline.sqlite'
CALF=paths.DATA+'wg_events/calendar.json'
_SERIES=read_rules.rule_json('world_cup.json')['series']
WR_SEASON=_SERIES['season']
WR_EVENTS=_SERIES['event_ids']     # World Cups of the season, by event id (several share the same title)
WR_POINTS=read_rules.world_cup_points()
WR_BEST=_SERIES['results_that_count']            # results that count for the series
WR_TOP=_SERIES['athletes_shown']
WR_TABS=[('tra','Trampoline',[('Women','Women Individual'),('Men','Men Individual')]),
         ('syn','Synchronised',[('Women','Women Synchro'),('Men','Men Synchro'),('Mixed','Mixed Synchro')]),
         ('dmt','Double mini',[('Women','Women Double-Mini'),('Men','Men Double-Mini')]),
         ('tum','Tumbling',[('Women','Women Tumbling'),('Men','Men Tumbling')])]
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

def _name(s):
    t=s.split(); k=0
    while k<len(t) and t[k]==t[k].upper() and not t[k].islower(): k+=1
    k=max(1,min(k,len(t)-1)) if len(t)>1 else 1
    return ' '.join(t[k:]+[w.title() if len(w)>2 or w.isalpha() else w for w in t[:k]]).strip()

def _total(pts,best):
    return sum(sorted(pts,reverse=True)[:best])

def _duel(kind,a,b,best,more):
    """a leads b. What happens at the next round."""
    def tape(t):
        pl=[p for p in t['p'] if p is not None]
        return [sum(p==1 for p in pl),sum(p<=3 for p in pl),sum(p<=8 for p in pl),min(pl),len(pl)]
    d={'k':kind,'a':a['i'],'b':b['i'],'gap':a['pts']-b['pts'],'ta':tape(a),'tb':tape(b)}
    if not more: return d
    pa=[p for p in a['p'] if p is not None]; pb=[p for p in b['p'] if p is not None]
    sa=[WR_POINTS.get(p,0) for p in pa]; sb=[WR_POINTS.get(p,0) for p in pb]
    bmax=_total(sb+[WR_POINTS[1]],best)
    # worst place of b that still passes a if a does not improve
    need=[p for p in range(1,31) if _total(sb+[WR_POINTS[p]],best)>a['pts']]
    d['need']=max(need) if need else 0
    # worst place of a that keeps a ahead even if b wins
    safe=[p for p in range(1,31) if _total(sa+[WR_POINTS[p]],best)>bmax]
    d['safe']=99 if a['pts']>bmax else (max(safe) if safe else 0)
    return d

def race_data():
    c=sqlite3.connect(DB)
    cco=dict(c.execute('select wg_id,country_code from athletes').fetchall())
    out={'season':WR_SEASON,'cats':{}}
    for key,_,gens in WR_TABS:
        for _,cat in gens:
            rounds=[]; ath={}
            for eid in WR_EVENTS:
                rows=c.execute("select wg_ids,gymnasts,country,rank_qualif,rank_semifinal,rank_final,start,city from event_results "
                               "where event_id=? and category=? and age_category like '% Senior' and wg_ids is not null",(eid,cat)).fetchall()
                if not rows: continue
                rows.sort(key=lambda r:(r[5] is None,r[5] or 0,r[4] is None,r[4] or 0,r[3] or 999))
                ri=len(rounds); y,m,dd=rows[0][6].split('-'); rounds.append([rows[0][7].title(),f'{int(dd)} {MON[int(m)-1]}'])
                for i,r in enumerate(rows,1):
                    place=int(r[5]) if r[5] else i
                    k='|'.join(sorted(str(r[0]).split('|'),key=int))
                    a=ath.setdefault(k,{'ids':k,'names':{},'cc':[],'pl':{}})
                    for wid,n in zip(str(r[0]).split('|'),r[1].split(' / ')): a['names'][wid]=_name(n.strip())
                    a['cc'].append(r[2]); a['pl'][ri]=place
            if not rounds: continue
            best=WR_BEST[key]; after=[]
            for ri in range(len(rounds)):
                tb=[]
                for a in ath.values():
                    pl=[a['pl'].get(j) for j in range(ri+1)]
                    got=[(WR_POINTS.get(p,0),j) for j,p in enumerate(pl) if p is not None]
                    if not got: continue
                    cnt=sorted(got,reverse=True)[:best]
                    cc=([x for x in a['cc'] if x!='AIN'] or ['AIN'])[-1]
                    if cc=='AIN': cc=cco.get(int(a['ids'].split('|')[0]),'AIN')
                    ids=a['ids'].split('|')
                    tb.append({'ids':a['ids'],'n':' & '.join(a['names'][w] for w in ids),'cc':cc,'pts':sum(x for x,_ in cnt),
                               'p':pl,'c':sorted(j for _,j in cnt),'bp':min(p for p in pl if p is not None)})
                tb.sort(key=lambda t:(-t['pts'],t['bp'],t['n']))
                for i,t in enumerate(tb): t['i']=i
                more=ri<len(rounds)-1; duels=[]
                if len(tb)>1: duels.append(_duel('title',tb[0],tb[1],best,more))
                if len(tb)>3: duels.append(_duel('podium',tb[2],tb[3],best,more))
                after.append({'rows':[[t['ids'],t['n'],t['cc'],t['pts'],t['p'],t['c']] for t in tb[:WR_TOP]],'duels':duels})
            out['cats'][cat]={'rounds':rounds,'best':best,'after':after}
    return out

def _dates(a,b):
    ya,ma,da=a.split('-'); yb,mb,db=b.split('-')
    return f'{int(da)}–{int(db)} {MON[int(ma)-1]} {ya}' if ma==mb else f'{int(da)} {MON[int(ma)-1]} – {int(db)} {MON[int(mb)-1]} {ya}'

def build(wrap,phero,NOTE,flag):
    view='<div class="filt wr-vw"><button type="button" class="chip2 on" data-v="wc">World Cup series</button><button type="button" class="chip2" data-v="pa">Road to Paris 2024 · replay</button><button type="button" class="chip2" data-v="la">Road to Los Angeles 2028</button></div>'
    tabs='<div class="filt wr-dt">'+''.join(f'<button type="button" class="chip2{" on" if i==0 else ""}" data-t="{k}">{t}</button>' for i,(k,t,_) in enumerate(WR_TABS))+'</div>'
    wc=('<div class="wr-pane on" data-p="wc">'+tabs+'<div class="filt wr-gt"></div><div class="wr-rd"></div><div id="wrbox"></div>'
        '<section class="block"><div class="sh"><div><div class="kick">How it is counted</div><h2 style="margin-top:8px">Official points, round by round</h2></div></div>'
        '<p class="hm-src">Every World Cup gives points for the final place: 60 for the win, 55, 50, 44, 38, 32, 28 and 25 for the other finalists, then 22 for ninth down to 1 for thirtieth. '
        f'In individual trampoline and synchronised the best {WR_BEST["tra"]} results of the season count; in double mini and tumbling the best {WR_BEST["dmt"]}. '
        'The winner of the series is the leader after the last round. A result that does not count for an athlete is shown faded.</p></section>'
        +NOTE(f'Season {WR_SEASON}. Places from the official World Gymnastics event pages; points added up by us with the rule of the World Cup regulations 2025–2028. '
              'Checked against the official ranking: 26 of the 28 top-three totals are identical and two differ by one point, where athletes tied for a place. All federations are shown here, because the series is a world ranking.')+'</div>')
    evs=sorted((e for e in json.load(open(CALF))['data'] if 'Qualifying OG' in e['title']),key=lambda e:e['startevent'])
    worlds=next(e for e in json.load(open(CALF))['data'] if 'World Championships' in e['title'] and 'Junior' not in e['title'])
    first=evs[0]
    li=''.join(f'<li data-s="{e["startevent"]}"><b>{_dates(e["startevent"],e["endevent"])}</b><span>{flag(e["city"]["country"]["code"])}{_h.escape(e["city"]["name"].title())}</span><em>Qualifying World Cup</em></li>' for e in evs)
    steps=[('1',f'World Championships {worlds["startevent"][:4]}',f'{worlds["city"]["name"].title()}, {_dates(worlds["startevent"],worlds["endevent"])}. The eight finalists earn a place for their country, one per country.'),
           ('2','Six qualifying World Cups','Three in 2027 and three in 2028. Each athlete keeps the best three results, at most two of them from 2027, with the World Cup points. One place per country, and the top three of the ranking can earn a second place for a country.'),
           ('3','Continental championships 2028','The last places are decided at the continental championships of 2028.')]
    la=('<div class="wr-pane" data-p="la"><div class="wr-la"><div class="wr-cnt"><small>The race starts in</small>'
        f'<b id="wrcd" data-day="{first["startevent"]}">—</b><span>{first["city"]["name"].title()}, {_dates(first["startevent"],first["endevent"])}</span></div>'
        '<div class="wr-fa"><p><b>16 women and 16 men</b> will jump in Los Angeles, at most two per country.</p>'
        '<p>When the first qualifying World Cup is over, this page will show the live ranking with the <b>cut line</b>: who is in, who is out, and the duel between the last athlete inside and the first one outside, with what each one needs at the next World Cup.</p></div></div>'
        '<div class="wr-st">'+''.join(f'<div><i>{n}</i><h3>{t}</h3><p>{d}</p></div>' for n,t,d in steps)+'</div>'
        '<section class="block"><div class="sh"><div><div class="kick">On the calendar</div><h2 style="margin-top:8px">Qualifying World Cups announced so far</h2></div></div><ul class="wr-ev">'+li+'</ul></section>'
        +NOTE('Summary of the Olympic qualification system for Los Angeles 2028 published by World Gymnastics. The official document decides in case of doubt. The calendar does not say yet which World Cups of 2028 count for it.')+'</div>')
    return wrap('wr',False,phero('hwr','World Cup race','Who is ahead, who is chasing','The World Cup series after every round, the duels for the title and the podium, and the road to Los Angeles 2028.'),
                'Round by round','The race','',view+wc+'<!--OQPANE-->'+la)

CSS=r'''
.wr-vw{margin-bottom:22px}.wr-dt{margin-bottom:10px}.wr-gt{margin-bottom:10px}.wr-gt .chip2{font-size:15px;padding:6px 14px}
.wr-pane{display:none}.wr-pane.on{display:block}
.wr-rd{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 26px}
.wr-rd button{border:2px solid rgba(0,15,60,.16);background:#fff;border-radius:10px;padding:8px 14px 7px;cursor:pointer;color:#000f3c;font:inherit;text-align:left}
.wr-rd button small{display:block;font:800 10px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#4a5578}
.wr-rd button b{display:block;font:800 19px/1.1 'Barlow Condensed';text-transform:uppercase}.wr-rd button.on{border-color:#000f3c;background:#000f3c;color:#fff}.wr-rd button.on small{color:#9fb0e8}
.wr-du{display:grid;gap:22px;margin-bottom:28px}
.wr-vx{position:relative;overflow:hidden;border-radius:26px;padding:22px 28px 24px;color:#fff;background:radial-gradient(90% 80% at 50% 30%,#2f56e6 0,#0f23a0 48%,#000f3c 100%);--l:#fff;--r:#ff4d82}
.wr-vx.tum{background:radial-gradient(90% 80% at 50% 30%,#e23a55 0,#a3142b 48%,#3d0612 100%);--r:#ffd166}
.wr-vx::before{content:"";position:absolute;left:50%;top:0;bottom:0;width:46%;transform:translateX(-50%) skewX(-14deg);background:linear-gradient(rgba(255,255,255,.1),transparent 70%);pointer-events:none}
.wr-vx>*{position:relative}
.wr-vx header{display:flex;justify-content:space-between;align-items:baseline;gap:12px;font:800 11.5px 'Inter Tight';letter-spacing:.2em;text-transform:uppercase;color:rgba(255,255,255,.7)}
.wr-vx header b{font:italic 900 24px/1 'Barlow Condensed';letter-spacing:.06em;color:#fff}
.wr-hp{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:center;margin:16px 0 6px}
.wr-hp i{height:16px;transform:skewX(-20deg);background:rgba(255,255,255,.14);position:relative;overflow:hidden;border-radius:3px}
.wr-hp i::after{content:"";position:absolute;inset:0;width:var(--w);margin-left:auto;background:var(--l);animation:wrg .7s cubic-bezier(.2,.8,.2,1) both;transform-origin:right}
.wr-hp i.r::after{margin:0;background:var(--r);transform-origin:left}
.wr-hp u{text-decoration:none;font:italic 900 30px/1 'Barlow Condensed';padding:6px 14px;border-radius:8px;background:#fff;color:#000f3c;transform:skewX(-8deg)}
.wr-hp u small{font:800 10px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;margin-left:4px}
.wr-ring{display:grid;grid-template-columns:1fr auto 1fr;gap:18px;align-items:center;margin-top:10px}
.wr-co{display:grid;gap:6px;min-width:0;animation:wrl .5s cubic-bezier(.2,.8,.2,1) both}.wr-co.r{text-align:right;justify-items:end;animation-name:wrr}
.wr-co em{font:800 11px 'Inter Tight';font-style:normal;letter-spacing:.18em;text-transform:uppercase;color:rgba(255,255,255,.7)}
.wr-fl{margin:0;display:flex;align-items:center;gap:2px;font:800 13px 'Inter Tight';letter-spacing:.14em}.wr-fl .flg{width:2.4em;height:1.6em}
.wr-co h4{margin:2px 0 0;font:italic 900 clamp(40px,6vw,84px)/.86 'Barlow Condensed';text-transform:uppercase;color:var(--l);overflow-wrap:anywhere}
.wr-co.r h4{color:var(--r)}.wr-co h4 small{display:block;font-size:.36em;line-height:1.1;color:#fff;opacity:.85}.wr-co h4 span{display:block}.wr-co h4 i{display:block;font-size:.4em;font-style:normal;opacity:.6}
.wr-co strong{font:italic 900 clamp(44px,5.4vw,72px)/1 'Barlow Condensed';color:#fff}.wr-co strong small{font:800 12px 'Inter Tight';font-style:normal;letter-spacing:.16em;text-transform:uppercase;margin-left:6px;opacity:.7}
.wr-lk{margin:0;font:600 12.5px 'Inter Tight';color:rgba(255,255,255,.75)}.wr-lk .hm-n{font:inherit;color:#fff;text-decoration:underline;text-underline-offset:3px}
.wr-vsb{display:grid;place-items:center;width:92px;height:92px;transform:rotate(45deg);border:3px solid #fff;background:#e60046;box-shadow:0 0 0 8px rgba(255,255,255,.12);animation:wrp .45s .25s cubic-bezier(.3,1.6,.5,1) both}
.wr-vx.tum .wr-vsb{background:#000f3c}
.wr-vsb b{transform:rotate(-45deg);font:italic 900 42px/1 'Barlow Condensed';letter-spacing:.02em}
.wr-tp{list-style:none;margin:22px auto 0;padding:0;max-width:560px;display:grid;gap:5px}
.wr-tp li{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:12px;padding:7px 14px;background:rgba(255,255,255,.07);transform:skewX(-10deg)}
.wr-tp li>*{transform:skewX(10deg)}.wr-tp span{font:800 10.5px 'Inter Tight';letter-spacing:.18em;text-transform:uppercase;color:rgba(255,255,255,.7);min-width:120px;text-align:center}
.wr-tp b{font:italic 900 24px/1 'Barlow Condensed';opacity:.6}.wr-tp b:last-child{text-align:right}.wr-tp b.w{opacity:1;color:#f0c040}
.wr-mv{display:grid;grid-template-columns:1fr auto 1fr;gap:14px;align-items:stretch;margin-top:20px}
.wr-mv>div{background:#fff;color:#000f3c;border-radius:14px;padding:14px 18px;display:grid;gap:3px;align-content:start;border-left:6px solid #0f23a0}
.wr-mv>div:last-child{border-left:0;border-right:6px solid #e60046;text-align:right}
.wr-mv small{font:800 10.5px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;color:#4a5578}
.wr-mv div b{font:italic 900 40px/1 'Barlow Condensed';text-transform:uppercase}.wr-mv div span{font:500 13.5px/1.4 'Inter Tight';color:#333d5c}
.wr-mv>p{margin:0;display:grid;align-content:center;justify-items:center;gap:2px;font:800 10px 'Inter Tight';letter-spacing:.18em;text-transform:uppercase;color:rgba(255,255,255,.7);padding:0 6px}
.wr-mv>p b{font:italic 900 24px/1 'Barlow Condensed';color:#fff;letter-spacing:.04em}.wr-mv>p span{letter-spacing:.1em}
.wr-mv.fin{grid-template-columns:1fr}.wr-mv.fin>div{border:0;text-align:center;justify-items:center;background:linear-gradient(160deg,#fff1b8,#f0c040);color:#3a2703}.wr-mv.fin small,.wr-mv.fin span{color:#3a2703}
@keyframes wrg{from{transform:scaleX(0)}}@keyframes wrl{from{opacity:0;transform:translateX(-40px)}}@keyframes wrr{from{opacity:0;transform:translateX(40px)}}@keyframes wrp{from{opacity:0;transform:rotate(45deg) scale(.3)}}
@media (prefers-reduced-motion:reduce){.wr-hp i::after,.wr-co,.wr-vsb{animation:none}}
.cmpvx{margin-top:18px}.cmpvx .wr-tp{max-width:720px}.cmpvx .wr-tp span{min-width:200px;max-width:300px}.cmpnt{margin:16px auto 0;max-width:720px;font:500 12.5px/1.5 'Inter Tight';color:rgba(255,255,255,.75);text-align:center}
.wr-tb{width:100%;border-collapse:collapse;background:#fff;border-radius:18px;overflow:hidden;font:500 14.5px 'Inter Tight';color:#000f3c}
.wr-tb th{font:700 10.5px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#4a5578;padding:12px 10px;text-align:center;border-bottom:2px solid #000f3c}
.wr-tb th:nth-child(2){text-align:left}.wr-tb td{padding:10px;border-bottom:1px solid rgba(0,15,60,.1);text-align:center}
.wr-tb td:first-child{font:900 20px 'Barlow Condensed';width:44px}.wr-tb td:nth-child(2){text-align:left;font-weight:700}.wr-tb td:nth-child(2) small{font-weight:500;color:#4a5578;margin-left:8px}
.wr-tb td.pts{font:900 22px 'Barlow Condensed';color:#0f23a0}.wr-tb td.pl i{font-style:normal;display:inline-block;min-width:30px;padding:3px 0;border-radius:7px;background:#eef1fb;font-weight:700}
.wr-tb td.pl i.g{background:#f0c040}.wr-tb td.pl i.off{background:none;opacity:.4;font-weight:500}.wr-tb tr.cut td{border-bottom:2px solid #e60046}
.wr-tb .hm-n{font:inherit}.wr-sc{overflow-x:auto}
.wr-la{display:grid;grid-template-columns:auto 1fr;gap:28px;align-items:center;background:#0f23a0;color:#fff;border-radius:22px;padding:28px 32px;margin-bottom:22px}
.wr-cnt{display:grid;gap:4px}.wr-cnt small{font:700 11px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;opacity:.75}.wr-cnt b{font:italic 900 64px/1 'Barlow Condensed'}.wr-cnt span{font:600 14px 'Inter Tight';opacity:.85}
.wr-fa p{margin:0 0 10px;font:500 16px/1.5 'Inter Tight'}.wr-fa p:last-child{margin:0}
.wr-st{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.wr-st>div{background:#fff;border-radius:18px;padding:20px 22px;color:#000f3c}
.wr-st i{font:italic 900 38px/1 'Barlow Condensed';color:#e60046}.wr-st h3{font:800 21px 'Barlow Condensed';text-transform:uppercase;margin:6px 0 8px}.wr-st p{margin:0;font:500 14.5px/1.5 'Inter Tight';color:#333d5c}
.wr-ev{list-style:none;margin:0;padding:0;display:grid;gap:8px}.wr-ev li{display:grid;grid-template-columns:210px 1fr auto;gap:14px;align-items:center;background:#fff;border-radius:14px;padding:14px 18px;color:#000f3c;font:500 15px 'Inter Tight'}
.wr-ev b{font:800 19px 'Barlow Condensed';text-transform:uppercase}.wr-ev em{font:700 10.5px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#b98512;font-style:normal}
@media (max-width:900px){.wr-rd button{flex:1 1 40%}.wr-st,.wr-la{grid-template-columns:1fr}.wr-vx{padding:18px 14px 18px;border-radius:20px}.wr-vx header{flex-direction:column-reverse;gap:6px}.wr-ring{gap:8px}.wr-vsb{width:54px;height:54px;border-width:2px}.wr-vsb b{font-size:24px}.wr-co h4{font-size:25px}.wr-co strong{font-size:38px}.wr-tp span{min-width:86px}.cmpvx .wr-tp span{min-width:110px;letter-spacing:.08em}.wr-mv{grid-template-columns:1fr}.wr-mv>p{grid-auto-flow:column;gap:8px;padding:2px 0}.wr-mv div b{font-size:32px}.wr-ev li{grid-template-columns:1fr}.wr-tb{font-size:13px}.wr-tb td,.wr-tb th{padding:8px 5px}.wr-cnt b{font-size:48px}}
'''

JS=r"""
/* world cup race: standings and duels drawn from D.WR (all numbers arrive computed) */
{const W=D.WR||{cats:{}},box=document.getElementById('wrbox'),TABS="""+json.dumps([[k,g] for k,_,g in WR_TABS])+r""",ix={has:id=>/^\d+$/.test(id)};
let T='tra',G=0,R=-1;
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th');
const nm=r=>{const ids=r[0].split('|'),ns=r[1].split(' & ');return ns.map((n,k)=>ix.has(ids[k])?`<button type="button" class="hm-n" data-wg="${ids[k]}">${esc(n)}</button>`:esc(n)).join(' <i class="amp">&amp;</i> ')};
const cat=()=>{const t=TABS.find(x=>x[0]===T);return t[1][Math.min(G,t[1].length-1)]};
function duel(d,S,C,last){const a=S.rows[d.a],b=S.rows[d.b];if(!a||!b)return '';const nx=C.rounds[R+1],sh=x=>esc(x[1].split(' & ').map(n=>n.split(' ').slice(-1)[0]).join(' & '));
const big=x=>{const ps=x[1].split(' & ');return ps.length>1?ps.map(n=>`<span>${esc(n.split(' ').slice(-1)[0])}</span>`).join('<i>&amp;</i>'):`<small>${esc(ps[0].split(' ').slice(0,-1).join(' '))}</small><span>${esc(ps[0].split(' ').slice(-1)[0])}</span>`};
const cor=(x,i,side)=>`<div class="wr-co ${side}"><em>${ord(i+1)} place</em><p class="wr-fl">${fl(x[2])}<b>${x[2]}</b></p><h4>${big(x)}</h4><strong>${x[3]}<small>pts</small></strong><p class="wr-lk">${nm(x)}</p></div>`;
const LB=['Wins','Podiums','Finals','Best place','World Cups'],tape=LB.map((l,k)=>{const x=d.ta[k],y=d.tb[k],w=k===3?(x<y?1:y<x?2:0):k===4?0:(x>y?1:y>x?2:0),f=v=>k===3?ord(v):v;
return `<li><b class="${w===1?'w':''}">${f(x)}</b><span>${l}</span><b class="${w===2?'w':''}">${f(y)}</b></li>`}).join('');
const tgt=n=>n===1?'Win':'Top '+n;let mv;
if(last)mv=`<div class="wr-mv fin"><div><small>${d.k==='title'?'Series winner':'On the podium'}</small><b>${sh(a)}</b><span>by ${d.gap} point${d.gap===1?'':'s'} after ${C.rounds.length} round${C.rounds.length===1?'':'s'}</span></div></div>`;
else{const L=d.safe===99?['Safe','cannot be passed in '+esc(nx[0])]:d.safe>0?[tgt(d.safe),'keeps the place whatever '+sh(b)+' does']:['Open duel','a win for '+sh(b)+' changes the order'];
const Rr=d.safe===99?['Out of reach','not even a win is enough in '+esc(nx[0])]:d.need>0?[tgt(d.need),'goes ahead if '+sh(a)+' adds no points']:['Needs help','a win is not enough alone'];
mv=`<div class="wr-mv"><div><small>${sh(a)} needs</small><b>${L[0]}</b><span>${L[1]}</span></div><p>Next round<b>${esc(nx[0])}</b><span>${nx[1]}</span></p><div><small>${sh(b)} needs</small><b>${Rr[0]}</b><span>${Rr[1]}</span></div></div>`}
return `<article class="wr-vx ${T}"><header><span>Round ${R+1} of ${C.rounds.length} · ${esc(C.rounds[R][0])}</span><b>${d.k==='title'?(last?'The title':'Fight for the title'):(last?'The podium':'Fight for the podium')}</b></header>
<div class="wr-hp"><i style="--w:100%"></i><u>${d.gap}<small>pt${d.gap===1?'':'s'}</small></u><i class="r" style="--w:${Math.round(100*b[3]/a[3])}%"></i></div>
<div class="wr-ring">${cor(a,d.a,'l')}<div class="wr-vsb"><b>VS</b></div>${cor(b,d.b,'r')}</div><ul class="wr-tp">${tape}</ul>${mv}</article>`}
function draw(){if(!box)return;const t=TABS.find(x=>x[0]===T),g=cat(),C=W.cats[g[1]];
document.querySelector('.wr-gt').innerHTML=t[1].map((x,i)=>`<button type="button" class="chip2${i===Math.min(G,t[1].length-1)?' on':''}" data-g="${i}">${x[0]}</button>`).join('');
const rd=document.querySelector('.wr-rd');if(!C){rd.innerHTML='';box.innerHTML='<p class="hm-src">No World Cup results for this event in the season.</p>';return}
if(R<0||R>=C.rounds.length)R=C.rounds.length-1;const last=R===C.rounds.length-1,S=C.after[R];
rd.innerHTML=C.rounds.map((r,i)=>`<button type="button" class="${i===R?'on':''}" data-r="${i}"><small>After round ${i+1} · ${r[1]}</small><b>${esc(r[0])}</b></button>`).join('');
box.innerHTML='<div class="wr-du">'+S.duels.map(d=>duel(d,S,C,last)).join('')+'</div><div class="wr-sc"><table class="wr-tb"><thead><tr><th></th><th>'+(T==='syn'?'Pair':'Athlete')+'</th>'
+C.rounds.slice(0,R+1).map(r=>`<th>${esc(r[0])}</th>`).join('')+'<th>Points</th></tr></thead><tbody>'
+S.rows.map((r,k)=>`<tr class="${k===2?'cut':''}"><td>${k+1}</td><td>${nm(r)}<small>${fl(r[2])}${r[2]}</small></td>`+r[4].map((p,j)=>`<td class="pl">${p==null?'':`<i class="${r[5].includes(j)?(p===1?'g':''):'off'}">${p}</i>`}</td>`).join('')+`<td class="pts">${r[3]}</td></tr>`).join('')+'</tbody></table></div>'}
const pg=document.getElementById('v-wr');
if(pg)pg.addEventListener('click',e=>{let b;
if(b=e.target.closest('.wr-vw .chip2')){pg.querySelectorAll('.wr-vw .chip2').forEach(x=>x.classList.toggle('on',x===b));pg.querySelectorAll('.wr-pane').forEach(x=>x.classList.toggle('on',x.dataset.p===b.dataset.v));return}
if(b=e.target.closest('.wr-dt .chip2')){T=b.dataset.t;G=0;R=-1;pg.querySelectorAll('.wr-dt .chip2').forEach(x=>x.classList.toggle('on',x===b));draw();return}
if(b=e.target.closest('.wr-gt .chip2')){G=+b.dataset.g;R=-1;draw();return}
if(b=e.target.closest('.wr-rd button')){R=+b.dataset.r;draw()}});
const cd=document.getElementById('wrcd');if(cd){const n=Math.ceil((new Date(cd.dataset.day+'T00:00:00')-new Date())/864e5);cd.textContent=n>1?n+' days':n===1?'1 day':'Under way'}
draw()}
"""

def apply(SD):
    k='function find(q){'
    assert SD['JS'].count(k)==1
    SD['JS']=SD['JS'].replace(k,JS+k)
    assert SD['DATA'].count(',"EF":')==1
    SD['DATA']=SD['DATA'].replace(',"EF":',',"WR":'+json.dumps(race_data(),separators=(',',':'),ensure_ascii=False)+',"EF":')
