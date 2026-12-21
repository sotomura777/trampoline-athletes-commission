# NBA-style pages: season awards (All-Europe teams, MVP...), stat leaders, athlete card, live streams
# Rule (Pedro, 19/12): bars are steel springs for trampoline, DMT and general data; the tumbling track for tumbling.
import paths
import io, contextlib, os
V={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(paths.PROTO+'mockups/mock_votes.py').read(),V)
CSS=V['CSS']; HCSS=V['HCSS']; XCSS=V['XCSS']; HINT=V['HINT']; phero=V['phero']; header=V['header']; spring=V['spring']; portrait=V['portrait']
AP={'tra':'Trampoline','dmt':'Double mini','tum':'Tumbling'}
def wrap(v,on,hero,kick,title,hint,body):
    return f'''<div class="var{" on" if on else ""}" id="v-{v}" data-head="-">{hero}<div class="wrap"><section class="block" style="padding-top:44px">
<div class="sh"><div><div class="kick">{kick}</div><h2 style="margin-top:8px">{title}</h2></div>{HINT(hint) if hint else ''}</div>{body}</section></div></div>'''
NOTE=lambda t:f'<div class="disclaim"><i></i>Prototype: {t}</div>'
bibs=lambda ys:'<div class="ytabs">'+''.join(f'<button class="ybib{" on" if i==0 else ""}"><small>Season</small><b>{y}</b></button>' for i,y in enumerate(ys))+'</div>'
# ---- awards
SLOTS=[('tra','TRA','Women'),('tra','TRA','Men'),('tra','SYN','Women'),('tra','SYN','Men'),('dmt','DMT','Women'),('dmt','DMT','Men'),('tum','TUM','Women'),('tum','TUM','Men')]
team=''.join(f'<div class="tm">{portrait(k)}<b>{"Pair names" if t=="SYN" else "Athlete name"}</b><small><span class="tg {t.lower()}">{t}</span>{g} · Country</small></div>' for k,t,g in SLOTS)
TEAM=f'''<div class="team"><div class="team-h"><div><small>Voted by the athletes</small><h3>All-Europe <em>1st Team</em></h3></div><div class="tabs2"><button class="on">1st Team</button><button>2nd Team</button></div></div><div class="tgrid">{team}</div></div>'''
def awc(name,how,k,sub,video=False):
    body=f'<div class="vid {k}"><i></i><span>Watch the routine</span></div>' if video else portrait(k)
    return f'<article class="awc"><div class="aw-h"><h4>{name}</h4><span class="how {"num" if how=="By the numbers" else ""}">{how}</span></div><div class="aw-b">{body}<div><b>Athlete name</b><small>{sub}</small></div></div></article>'
AW=''.join([awc('MVP · Women','Athletes\' vote','tra','Athlete of the Year'),awc('MVP · Men','Athletes\' vote','tum','Athlete of the Year'),awc('Rookie of the Year','Athletes\' vote','dmt','Best first senior season'),
 awc('Routine of the Year','Athletes\' vote','tum','Final · competition name',True),awc('Most Improved','By the numbers','tra','Biggest rise in score, season to season'),awc('Clutch Award','By the numbers','dmt','Biggest gain from qualification to final'),
 awc('Coach of the Year','Athletes\' vote','tra','Chosen by the athletes'),awc('Sportsmanship Award','Athletes\' vote','tum','Fair play, voted by rivals')])
AWARDS=wrap('aw',True,phero('haw','Season awards','The best<br>of the season','Voted by the athletes or decided by the numbers. One 1st Team, one MVP, one season to remember.'),'Season awards','The All-Europe teams','Pick a season',
 bibs(['2026','2025','2024'])+TEAM+f'<div class="sh" style="margin-top:54px"><div><div class="kick">Individual awards</div><h2 style="margin-top:8px">The trophies of the season</h2></div></div><div class="awgrid">{AW}</div>'+NOTE('awards, names and criteria to be decided by the commission.'))
# ---- leaders
# REAL DATA (20/12): leaders from the European Championships 2026, seniors, qualification (official result PDFs).
import pandas as _pd
_Q=_pd.read_csv(paths.DATABASE+'stats/europeans_seniors_qualification_2016-2026.csv'); _Q=_Q[_Q.year==2026]
def _nm(a):
    p=a.split(' '); sur=[w for w in p if w.isupper()]; giv=[w for w in p if not w.isupper()]
    return (' '.join(giv)+' '+' '.join(w.title() for w in sur)).strip()
def leaders(app,gen,col,n=5):
    d=_Q[(_Q.apparatus==app)&(_Q.gender==gen)].dropna(subset=[col])
    d=d.sort_values([col,'routine_total'],ascending=False).drop_duplicates('athlete')
    top=d.head(n); mx=top[col].max(); out=[]
    for _,r in top.iterrows():
        rank=int((d[col]>r[col]).sum())+1
        out.append((r[col],round(r[col]/mx*88,1),_nm(r.athlete),r.noc[:3],rank))
    more=int((d[col]==top[col].min()).sum()-(top[col]==top[col].min()).sum())
    return out,more
_FL=set(__import__('json').load(open(paths.PROTO+'flags/codes.json')))
def flag(c): return f'<svg class="flg" aria-hidden="true"><use href="#fl-{c}"/></svg>' if c in _FL else ''
def lead_spring(rows,unit,fmt):
    return ''.join(f'<div class="spo{" win" if rk==1 else ""}" style="--p:{p}%"><span class="sl"><i class="rk">{rk}</i>{nm} <small>{flag(noc)}{noc}</small></span><span class="sline"><i class="spad"></i><span class="sp">{spring()}</span><i class="knob"></i><em>{fmt%v}<small>{unit}</small></em></span></div>' for v,p,nm,noc,rk in rows)
def lead_track(rows,unit,fmt):
    return ''.join(f'<div class="lane{" win" if rk==1 else ""}" style="--n:{p}"><i class="fill"></i><span class="lb"><i class="rk">{rk}</i>{nm} <small>{flag(noc)}{noc}</small></span><em><b>{fmt%v}</b>{unit}</em></div>' for v,p,nm,noc,rk in rows)
STATS={'Total score':('routine_total','%.2f','','Best single routine'),'Difficulty':('D','%.1f','','Highest difficulty in one routine'),'Execution':('E','%.1f','','Best execution in one routine'),
 'Time of flight':('ToF','%.2f',' s','Longest time of flight in one routine'),'Horizontal displacement':('HD','%.1f','','Best horizontal displacement score')}
DISC=[('tra','Trampoline','TRA','routine',['Total score','Difficulty','Execution','Time of flight','Horizontal displacement']),
 ('syn','Synchronised',None,'routine',[]),
 ('dmt','Double mini','DMT','pass',['Total score','Difficulty','Execution']),
 ('tum','Tumbling','TUM','pass',['Total score','Difficulty','Execution'])]
def sboard(k,name,app,unitword,gen,stat):
    col,fmt,u,sub=STATS[stat]; rows,more=leaders(app,gen,col)
    if k!='tra': fmt='%.1f'
    inner=lead_track(rows,u,fmt) if k=='tum' else lead_spring(rows,u,fmt)
    tie=f'<div class="tie">+{more} more tied on {fmt%rows[-1][0]}</div>' if more>0 else ''
    return f'<article class="poll voted lead"><div class="phd"><span class="tg {k}">{k.upper()}</span><span class="stt">{gen} · Europeans 2026</span></div><h3>{stat}</h3><div class="psub">{sub.replace("routine",unitword)} · qualification</div><div class="opts">{inner}</div>{tie}</article>'
def soon(k,title,why): return f'<article class="poll lead soonb"><div class="phd"><span class="tg {k}">{k.upper()}</span><span class="stt">Data to come</span></div><h3>{title}</h3><div class="psub">{why}</div></article>'
dchips=''.join(f'<button class="chip2 dsel{" on" if i==0 else ""}" data-d="{k}"><i class="c{k}"></i>{n}</button>' for i,(k,n,*_) in enumerate(DISC))
gsel='<div class="tabs2 gsel"><button class="on" data-g="Women">Women</button><button data-g="Men">Men</button></div>'
def grid(i,k,n,app,uw,sts,gen):
    if app is None: body=soon(k,'Synchronised leaders','Synchronised results are not extracted yet. They are in the official result books.')
    else: body=''.join(sboard(k,n,app,uw,gen,st) for st in sts)+soon(k,('Routines' if uw=='routine' else 'Passes')+' completed','Needs the element-by-element results of every competition of the season.')
    return f'<div class="pgrid dgrid{" on" if i==0 and gen=="Women" else ""}" data-d="{k}" data-g="{gen}">{body}</div>'
grids=''.join(grid(i,k,n,app,uw,sts,g) for i,(k,n,app,uw,sts) in enumerate(DISC) for g in ('Women','Men'))
LEAD=wrap('ld',False,phero('hld','Stat leaders','Who leads<br>the season','The leaders in every part of the score. Always by discipline, women and men apart.'),'Stat leaders','Pick a discipline, then women or men','Four disciplines, never mixed',
 f'<div class="lsel"><div class="filt" style="margin:0">{dchips}</div>{gsel}</div>{grids}'+NOTE('real numbers from the official qualification results of the European Championships 2026 (seniors), one best routine or pass per athlete. Finals and the other competitions of the season are not included yet. To be confirmed by the commission before going live.'))
def stat(lbl,p,v): return f'<div class="spo" style="--p:{p}%"><span class="sl">{lbl}</span><span class="sline"><i class="spad"></i><span class="sp">{spring()}</span><i class="knob"></i><em>{v}</em></span></div>'
badges=''.join(f'<span class="bdg"><b>{n}</b>{t}</span>' for n,t in [('2×','All-Europe 1st Team'),('1×','MVP'),('1×','Difficulty Leader'),('’27','Hall of Fame nominee')])
highs=''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in [('Highest total','to be added'),('Highest difficulty','to be added'),('Longest time of flight','to be added'),('European medals','to be added'),('Finals reached','to be added')])
ATH=wrap('at',False,phero('hat','Athlete card','Every athlete,<br>every number','Season averages, career highs, medals and awards for each athlete.'),'Athlete card','One page per athlete','',
 f'''<div class="acard"><div class="a-left">{portrait('tra')}<div class="a-id"><span class="tg tra">TRA</span><h3>Athlete name</h3><small>Country · Trampoline · Senior since 20XX</small></div><div class="bdgs">{badges}</div></div>
<div class="a-mid poll voted"><div class="kick">Season averages · 2026</div>{stat('Routines completed',60,'00%')}{stat('Total score',58,'00.0')}{stat('Difficulty',52,'00.0')}{stat('Execution',55,'00.0')}{stat('Time of flight',60,'00.0 s')}{stat('Horizontal displacement',50,'0.0')}<div class="psub" style="margin-top:12px">The spring shows the athlete against the season best.</div></div>
<div class="a-right hfpanel"><div class="kick" style="color:#9fb2ff">Career highs</div><dl class="hfdl" style="margin-top:8px">{highs}</dl></div></div>'''+NOTE('layout only. For a tumbler the bars become the tumbling track.'))
# ---- live
def ev(mon,day,st,tags,btn,cls): return f'<div class="evrow {cls}"><span class="dbib"><small>{mon}</small><b>{day}</b></span><div class="ev-t"><b>Competition name</b><small>City, Country · {st}</small></div><div class="ev-g">{"".join(f"<span class=\"tg {t}\">{t.upper()}</span>" for t in tags)}</div>{btn}</div>'
up=ev('MON','00','Qualifications and finals',['tra','dmt','tum'],'<a class="btn red" href="#">Watch live</a>','now')+ev('MON','00','Starts in 12 days',['tra'],'<a class="btn ghost" href="#">Remind me</a>','')+ev('MON','00','Link to be announced',['tra','tum'],'<span class="soonl">Link soon</span>','')
past=ev('MON','00','Finals',['tra','dmt','tum'],'<a class="btn navy" href="#">Replay</a>','')+ev('MON','00','Finals',['dmt','tum'],'<a class="btn navy" href="#">Replay</a>','')
LIVE=wrap('lv',False,phero('hlv','Live','Watch every<br>competition','All the live streams of trampoline, double mini-trampoline and tumbling in one place.'),'On the Home page','A strip that lights up when a competition is on','',
 f'''<div class="livebar"><span class="ldot"></span><b class="lnow">Live now</b><div class="l-t"><b>Competition name · Finals</b><small>City, Country</small></div><div class="ev-g"><span class="tg tra">TRA</span><span class="tg dmt" style="background:#fff;color:#000f3c">DMT</span><span class="tg tum">TUM</span></div><a class="btn red" href="#">Watch live</a></div>
<div class="sh" style="margin-top:54px"><div><div class="kick">Live page</div><h2 style="margin-top:8px">Next up</h2></div></div><div class="evs">{up}</div>
<div class="sh" style="margin-top:44px"><div><div class="kick">Missed it?</div><h2 style="margin-top:8px">Replays</h2></div></div><div class="evs">{past}</div>'''+NOTE('competitions, dates and links are placeholders. Links point to the official broadcaster of each event.'))
ACSS=r'''
.tg.syn{background:#0f23a0}.chip2 .csyn{background:repeating-linear-gradient(90deg,#1f4fd8 0 10px,#fff 10px 12px)}
.lsel{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:22px}.tabs2.gsel{background:#000f3c}.tabs2.gsel button.on{color:#000f3c}
.lead .lane .lb small{margin-left:5px;font-weight:600;opacity:.7}.tie{font:600 12px 'Inter Tight';color:#5a6490;margin-top:10px}.soonb{opacity:.72}.soonb h3{color:#5a6490}.dgrid{display:none}.dgrid.on{display:grid}

.ybib small+b{font-size:40px}
/* team */
.team{background:radial-gradient(120% 120% at 50% 0,#2a4fe0 0,#0f23a0 50%,#000f3c 100%);border-radius:30px;padding:34px;color:#fff}
.team-h{display:flex;justify-content:space-between;align-items:end;margin-bottom:26px}
.team-h small{font:800 12px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;color:#9fb2ff}
.team-h h3{font:italic 900 64px/1 'Barlow Condensed';text-transform:uppercase;color:#fff;margin-top:6px}.team-h h3 em{color:#ff4d82;font-style:italic}
.tabs2{display:flex;gap:4px;background:rgba(255,255,255,.12);padding:5px;border-radius:14px}
.tabs2 button{border:0;background:none;color:#fff;font:800 17px 'Barlow Condensed';letter-spacing:.06em;text-transform:uppercase;padding:9px 16px;border-radius:10px;cursor:pointer}.tabs2 button.on{background:#fff;color:#0f23a0}
.tgrid{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:14px}.tm b{font-size:21px!important}
.tm .hfp{aspect-ratio:4/4.8;border-radius:14px;box-shadow:0 0 0 4px #fff,0 22px 30px -18px rgba(0,5,30,.9)}
.tm b{display:block;font:700 24px/1 'Barlow Condensed';margin-top:16px}
.tm small{display:flex;align-items:center;gap:6px;margin-top:6px;font-size:11px;font-weight:600;color:#c9d2ef}.tm .tg{font-size:9px;padding:2px 5px;box-shadow:0 0 0 1px rgba(255,255,255,.5)}
/* award cards */
.awgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
.awc{background:#fff;border-radius:22px;padding:20px;box-shadow:0 22px 44px -32px rgba(0,15,60,.55)}
.aw-h{display:flex;flex-direction:column;gap:8px;align-items:flex-start}
.aw-h h4{font:italic 900 28px/1 'Barlow Condensed';text-transform:uppercase;color:#000f3c}
.how{font:800 10px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#e60046;border:1.5px solid currentColor;border-radius:999px;padding:3px 8px}.how.num{color:#1f4fd8}
.aw-b{display:flex;gap:14px;align-items:center;margin-top:16px}
.aw-b .hfp{width:78px;height:94px;flex:none;border-radius:12px}
.aw-b b{display:block;font:700 22px/1 'Barlow Condensed'}.aw-b small{display:block;font-size:12px;font-weight:600;color:#5a6490;margin-top:5px;line-height:1.35}
.vid{position:relative;width:78px;height:94px;flex:none;border-radius:12px;background:linear-gradient(90deg,transparent 44%,#fff 44% 56%,transparent 56%),#d81e3a;display:grid;place-items:center}
.vid i{width:36px;height:36px;border-radius:50%;background:#000f3c;position:relative}.vid i:after{content:"";position:absolute;left:14px;top:10px;border:8px solid transparent;border-left:12px solid #fff}
.vid span{display:none}
/* leaders */
.rk{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:6px;background:#000f3c;color:#fff;font:800 12px 'Inter Tight';font-style:normal;margin-right:8px}
.win .rk{background:#e60046}
.lead .sl small{font-weight:600;color:#5a6490;margin-left:4px}
.lead .sline em small,.sline em small{font:700 12px 'Inter Tight';margin-left:2px}
.lead .sp{width:var(--p)}.sline em{white-space:nowrap}.lead .lane .lb{display:flex;align-items:center}
.lead .lane em{width:84px}
.more2{display:inline-block;margin-top:18px;font-weight:700;font-size:14px;color:#1f4fd8}
/* athlete */
.acard{display:grid;grid-template-columns:330px 1fr 340px;gap:22px;align-items:start}
.a-left{background:#fff;border-radius:26px;padding:16px;box-shadow:0 22px 44px -30px rgba(0,15,60,.55)}
.a-left>.hfp{aspect-ratio:4/4.4;border-radius:16px}
.a-id{padding:16px 8px 4px}.a-id h3{font-size:40px;margin:8px 0 4px}.a-id small{font-size:13px;font-weight:600;color:#5a6490}
.bdgs{display:flex;flex-wrap:wrap;gap:8px;padding:12px 8px 8px}
.bdg{display:inline-flex;align-items:center;gap:7px;border:2px solid #000f3c;border-radius:8px;padding:5px 10px;font:800 11px 'Inter Tight';letter-spacing:.08em;text-transform:uppercase;color:#000f3c}
.bdg b{font:italic 900 22px/1 'Barlow Condensed';color:#e60046}
.a-mid .spo{margin-top:14px}.a-mid .sp{width:calc(var(--p)*1.3)}
/* live */
.livebar{display:flex;align-items:center;gap:20px;background:#000f3c;color:#fff;border-radius:22px;padding:18px 22px;box-shadow:0 26px 50px -30px rgba(0,15,60,.9)}
.ldot{width:14px;height:14px;border-radius:50%;background:#e60046;box-shadow:0 0 0 6px rgba(230,0,70,.3);animation:lp 1.4s infinite}
@keyframes lp{50%{box-shadow:0 0 0 11px rgba(230,0,70,0)}}
.lnow{font:italic 900 26px/1 'Barlow Condensed';text-transform:uppercase;letter-spacing:.06em;color:#ff4d82}
.l-t{margin-right:auto}.l-t b{display:block;font:700 26px/1 'Barlow Condensed'}.l-t small{font-size:13px;color:#aab6e0;font-weight:600}
.ev-g{display:flex;gap:6px}
.livebar .btn{margin-left:0}
.evs{display:grid;gap:12px}
.evrow{display:flex;align-items:center;gap:20px;background:#fff;border-radius:20px;padding:14px 20px 14px 14px;box-shadow:0 18px 40px -32px rgba(0,15,60,.55)}
.evrow.now{box-shadow:0 0 0 3px #e60046,0 18px 40px -32px rgba(0,15,60,.55)}
.dbib{width:74px;border:2px solid #000f3c;border-radius:8px;text-align:center;padding:6px 0 4px;flex:none}
.dbib small{display:block;font:800 10px 'Inter Tight';letter-spacing:.16em}.dbib b{display:block;font:900 32px/1 'Barlow Condensed';color:#e60046}
.ev-t{margin-right:auto}.ev-t b{display:block;font:700 26px/1 'Barlow Condensed'}.ev-t small{font-size:13px;font-weight:600;color:#5a6490}
.evrow .btn{margin-left:0;min-width:128px;justify-content:center}
.soonl{min-width:128px;text-align:center;font:800 13px 'Inter Tight';letter-spacing:.1em;text-transform:uppercase;color:#8a93b5}
@media (max-width:1240px){.tgrid{grid-template-columns:repeat(4,minmax(0,1fr))}.awgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.acard{grid-template-columns:1fr}}
@media (max-width:680px){.team{padding:20px;border-radius:22px}.team-h{display:block}.team-h h3{font-size:44px}.tabs2{margin-top:14px;display:inline-flex}.tgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.awgrid{grid-template-columns:1fr}
.livebar,.evrow{flex-wrap:wrap;gap:12px}.l-t,.ev-t{flex:1 1 60%}.livebar .btn,.evrow .btn{width:100%}.soonl{width:100%}}
'''
JS=V['JS']+r'''
let LD='tra',LG='Women';const lshow=()=>{document.querySelectorAll('.dsel').forEach(x=>x.classList.toggle('on',x.dataset.d===LD));document.querySelectorAll('.gsel button').forEach(x=>x.classList.toggle('on',x.dataset.g===LG));document.querySelectorAll('.dgrid').forEach(g=>g.classList.toggle('on',g.dataset.d===LD&&g.dataset.g===LG))};document.querySelectorAll('.dsel').forEach(c=>c.onclick=()=>{LD=c.dataset.d;lshow()});document.querySelectorAll('.gsel button').forEach(b=>b.onclick=()=>{LG=b.dataset.g;lshow()});const gq=/[?&]g=(\w+)/.exec(location.search);if(gq){LG=gq[1];lshow()}
const dq=/[?&]d=(\w+)/.exec(location.search);if(dq)document.querySelector('.dsel[data-d="'+dq[1]+'"]').click();

document.querySelectorAll('.tabs2').forEach(t=>t.querySelectorAll('button').forEach(b=>b.onclick=()=>{t.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));t.closest('.team').querySelector('h3 em').textContent=b.textContent}));
document.querySelectorAll('.var').forEach(v=>{v.querySelectorAll('.ytabs .ybib:not([data-y])').forEach(b=>b.onclick=()=>v.querySelectorAll('.ybib').forEach(x=>x.classList.toggle('on',x===b)));v.querySelectorAll('.filt .chip2:not([data-t]):not(.dsel)').forEach(c=>c.onclick=()=>v.querySelectorAll('.filt .chip2').forEach(x=>x.classList.toggle('on',x===c)))});
'''
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Awards, stat leaders, athlete card and live · visual</title>
<meta name="claude:search" content="Visual mockups for an athletes' commission website in trampoline, double mini-trampoline and tumbling, inspired by basketball league pages: season awards with All-Europe first and second teams and MVP, stat leaders shown as steel springs and tumbling tracks, an athlete card with season averages and career highs, and a page with live stream links and replays.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{HCSS}{XCSS}{ACSS}</style></head><body>
{header('-')}<div class="vsw" role="tablist" aria-label="Pages"><button class="on" data-v="aw">Awards</button><button data-v="ld">Leaders</button><button data-v="at">Athlete</button><button data-v="lv">Live</button></div>
<main>{AWARDS}{LEAD}{ATH}{LIVE}</main>
<footer><div class="fin"><div><b>Trampoline Athletes' Commission</b><br>An independent project by the athletes, for the athletes.</div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Prototype · content to be confirmed</div></div></footer>
<script>{JS}</script></body></html>'''
os.makedirs(paths.WORK+'awards',exist_ok=True); open(paths.WORK+'awards/index.html','w').write(html); print('awards',len(html))
