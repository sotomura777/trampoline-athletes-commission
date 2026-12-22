# Apparatus pages (model A: the apparatus seen from above is the menu): TRA, DMT, TUM
import paths
import io, contextlib, re, os
T={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(paths.PROTO+'mockups/mock_tra.py').read(),T)
H=T['H']; CSS=T['CSS']; XCSS=T['XCSS']; TCSS=T['TCSS']; HEADER=T['HEADER']; suf=T['suf']; HERO_PLAIN=T['HERO_PLAIN']; HINT=T['HINT']; sec=T['sec']
SIL=T['SIL']; tag=T['tag']; EV=T['EV']; SC=T['SC']; TRA_SVG=T['TRA_SVG']; DMT_SVG=H['DMT_SVG']; NOTE=T['NOTE']
TUM_SVG='''<svg viewBox="0 0 360 110" width="100%" height="100%" aria-hidden="true"><defs><linearGradient id="padU" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a64f2"/><stop offset="1" stop-color="#1b40c8"/></linearGradient><linearGradient id="trU" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3243f"/><stop offset="1" stop-color="#c4162f"/></linearGradient></defs>
<rect x="0" y="22" width="292" height="66" rx="2" fill="#a8142c"/><rect x="0" y="26" width="292" height="58" fill="url(#trU)"/>
<path d="M36 26v58M72 26v58M108 26v58M144 26v58M180 26v58M216 26v58M252 26v58" stroke="#000" stroke-opacity=".12"/>
<path d="M0 55H292" stroke="#fff" stroke-width="3"/><path d="M0 34H292M0 76H292" stroke="#fff" stroke-opacity=".75" stroke-width="1.2"/>
<rect x="292" y="6" width="68" height="98" rx="4" fill="url(#padU)"/><path d="M292 38h68M292 72h68" stroke="#000" stroke-opacity=".12"/>
<rect x="302" y="26" width="48" height="58" fill="#fff" fill-opacity=".1" stroke="#fff" stroke-width="2"/></svg>'''
def zones(zs,pre):
    return ''.join(f'<a class="zone" href="#{pre}-{h}"><rect x="{x}" y="{y}" width="{w}" height="{hh}"/><text x="{x+w/2}" y="{y+hh/2+3}">{n}</text></a>' for n,h,x,y,w,hh in zs)
def big(svg,vb,zs,pre,label):
    s=suf(svg,'_'+pre)
    s=re.sub(r'<svg viewBox="([^"]+)" width="100%" height="100%" aria-hidden="true">',lambda m:f'<svg class="bigtra big{pre}" viewBox="{m.group(1)}" role="img" aria-label="{label}">',s,1)
    return s.replace('</svg>',f'<g class="zones">{zones(zs,pre)}</g></svg>')
def page(pre,code,name,intro,facts,bigsvg,MS,title,charts,on=False):
    f=''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a,b in facts)
    tl=''.join(f'<button class="tn{" on" if i==0 else ""}" data-i="{i}"><span class="ty">{y}</span><span class="td"></span><b>{t}</b><span class="tx">{d}</span></button>' for i,(y,t,d) in enumerate(MS))
    rec=''.join(f'<div class="rec"><span class="rl">{a}</span><b>—</b><span class="rs">{c}</span></div>' for a,c in [('Highest difficulty (D)','Senior men · Europeans'),('Highest execution (E)','Senior women · Europeans'),('Highest total','Senior men · Europeans'),('Most European titles','Athlete · country')])
    sil=SIL.replace('id="sg"',f'id="sg{pre}"').replace('url(#sg)',f'url(#sg{pre})')
    refs=''.join(f'<div class="ref"><div class="rph">{sil}</div><b>Reference athlete</b><span>Country · main titles</span></div>' for _ in range(4))
    news=''.join(f'<a class="nrow" href="#"><span class="nd">Date</span>{tag(code)}<span class="nt">{name} news headline</span><span class="ns">Short summary line.</span><span class="arr">→</span></a>' for _ in range(3))
    return f'''<div class="var{" on" if on else ""}" id="v-{pre}"><div class="hero heroT">{suf(HERO_PLAIN,'_h'+pre)}
<div class="hero-in tin"><div class="htxt"><div class="lab">Apparatus · {code}</div><h1 class="h{pre}">{name}</h1><p>{intro}</p><div class="facts">{f}</div></div>
<div class="bedwrap">{bigsvg}{HINT("Every zone opens a section")}</div></div></div>
<div class="wrap"><section class="block" id="{pre}-hist" style="padding-top:50px"><div class="sh"><div><div class="kick">History</div><h2 style="margin-top:8px">{title}</h2></div><div class="tarr"><button class="ta" data-d="-1" aria-label="Previous">←</button><button class="ta" data-d="1" aria-label="Next">→</button></div></div>
<div class="tline"><div class="trail"><i class="rl"></i>{tl}</div></div></section>
<div id="{pre}-rec">{sec('Records','On the scoreboard',f'<div class="recs">{rec}</div>')}</div>
<div id="{pre}-ref">{sec('Reference athletes',f'The athletes who shaped {name.lower()}',f'<div class="refs">{refs}</div>')}</div>
<div id="{pre}-stat">{sec('Statistics',f'{name} in numbers',f'<div class="chart on">{charts}</div>','<a class="more" href="#">All statistics →</a>')}</div>
<div id="{pre}-news">{sec('News',f'{name} news',f'<div class="nlist">{news}</div>','<a class="more" href="#">All news →</a>')}</div>{NOTE}</div></div>'''
PH=[('Year','European milestone','Placeholder for a European record or historic moment.'),('Year','Code of Points change','Placeholder for a rule change that shaped the sport.')]
TRA=page('tra','TRA','Trampoline','Ten skills, one after the other, as high and as clean as possible. The history, the records, the reference athletes and the numbers of our sport.',
 [('101','seniors at the 2026 Europeans'),('20','nations'),('2000','Olympic since')],
 big(TRA_SVG,'',[('History','hist',113,52.5,94,45),('Records','rec',66,52.5,47,45),('Athletes','ref',207,52.5,47,45),('Statistics','stat',113,30,94,22.5),('News','news',113,97.5,94,22.5)],'tra','Trampoline seen from above. Each marked zone of the bed opens a section'),
 T['MS'],'From a frame in Iowa to the Olympic Games',SC[0]+SC[3],on=True)
DMT=page('dmt','DMT','Double mini','A sprint, a mount, a spotter or a dismount, and a landing that has to stick. Two skills, no second chance.',
 [('52','seniors at the 2026 Europeans'),('12','nations'),('1976','first World Championships')],
 big(DMT_SVG,'',[('History','hist',0,58,152,34),('Records','rec',160,56,42,38),('Athletes','ref',202,56,70,38),('Statistics','stat',292,10,68,65),('News','news',292,75,68,65)],'dmt','Double mini-trampoline seen from above. The run-up, the bed and the landing mat open the sections'),
 [('1976','First World Championships','Double mini-trampoline joins the World Championships programme.'),('1999','Part of the FIG','Trampoline gymnastics, with double mini, joins the International Gymnastics Federation.')]+PH+PH[:1],
 'Run-up, mount, spotter, landing',EV[0]+SC[1])
TUM=page('tum','TUM','Tumbling','Twenty-five metres of track, eight skills in a row, and all the speed and power you can carry to the landing.',
 [('59','seniors at the 2026 Europeans'),('10','nations'),('1976','first World Championships')],
 big(TUM_SVG,'',[('History','hist',0,26,73,58),('Records','rec',73,26,73,58),('Athletes','ref',146,26,73,58),('Statistics','stat',219,26,73,58),('News','news',292,6,68,98)],'tum','Tumbling track seen from above. Each part of the track opens a section'),
 [('1932','Olympic tumbling','Tumbling is contested at the Olympic Games in Los Angeles.'),('1976','First World Championships','Tumbling joins the World Championships programme.'),('1999','Part of the FIG','Trampoline gymnastics, with tumbling, joins the International Gymnastics Federation.')]+PH,
 'Speed and power down the red track',EV[0]+SC[2])
ACSS=r'''
.bigdmt .zone text,.bigtum .zone text{font-size:8.5px}
.bigdmt{margin-top:20px}.bigtum{margin-top:40px}
.hdmt{font-size:104px!important}
'''
JS=r'''
if(/shot/.test(location.search))document.documentElement.classList.add('shot');
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const V=['tra','dmt','tum'];function sv(){let h=(location.hash||'#tra').slice(1);if(!V.includes(h))return;document.querySelectorAll('.var').forEach(v=>v.classList.toggle('on',v.id==='v-'+h));document.querySelectorAll('.switch a').forEach(a=>a.classList.toggle('on',a.dataset.v===h));scrollTo(0,0)}
addEventListener('hashchange',sv);
const T=document.querySelector('.top');function tc(){T.classList.toggle('clear',scrollY<40)}addEventListener('scroll',tc);tc();
document.querySelectorAll('.zone').forEach(z=>z.addEventListener('click',e=>{e.preventDefault();document.querySelector(z.getAttribute('href')).scrollIntoView({behavior:RM?'auto':'smooth',block:'start'})}));
document.querySelectorAll('.var').forEach(v=>{const ns=[...v.querySelectorAll('.tn')],box=v.querySelector('.tline');let i=0;function go(k){i=Math.max(0,Math.min(ns.length-1,k));ns.forEach((n,j)=>n.classList.toggle('on',j===i));box.scrollTo({left:ns[i].offsetLeft,behavior:RM?'auto':'smooth'})}
ns.forEach((n,j)=>n.onclick=()=>go(j));v.querySelectorAll('.ta').forEach(b=>b.onclick=()=>go(i+ +b.dataset.d))});
sv();
'''
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Apparatus pages · Athletes' Commission</title>
<meta name="claude:search" content="Interactive mockups of the three apparatus pages of an athletes' commission website: trampoline, double mini-trampoline and tumbling. Each page shows the apparatus seen from above as a clickable menu that opens history, records, reference athletes, statistics and news, with a sliding history timeline and scoreboard-style records.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{XCSS}{TCSS}{ACSS}</style></head><body>
{HEADER}<main>{TRA}{DMT}{TUM}</main>
<footer><div class="fin"><div><b>Athletes' Commission</b><br>An independent project by the athletes, for the athletes.</div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Mockup · content to be confirmed</div></div></footer>
<nav class="switch" aria-label="Apparatus"><span class="sl">Apparatus</span><a href="#tra" data-v="tra">Trampoline</a><a href="#dmt" data-v="dmt">Double mini</a><a href="#tum" data-v="tum">Tumbling</a></nav>
<script>{JS}</script></body></html>'''
os.makedirs(paths.WORK+'app',exist_ok=True); open(paths.WORK+'app/index.html','w').write(html); print('app',len(html))
