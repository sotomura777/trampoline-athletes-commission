# Trampoline apparatus page: mockups A (Bed menu) and B (Flight)
import paths
import io, contextlib, re, os
H={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(paths.PROTO+'mockups/mock_home.py').read(),H)
CSS=H['CSS']; XCSS=H['XCSS']; HEADER=H['HEADER'].replace(' class="on"',' class=""'); suf=H['suf']; HERO_PLAIN=H['HERO_PLAIN']
HINT=H['HINT']; sec=H['sec']; ns=H['ns']; SIL=ns['SIL']; tag=ns['tag']; EV=ns['EV']; SC=ns['SC']; TRA_SVG=H['TRA_SVG']; DUO=H['DUO']
HEADER=HEADER.replace('>History<','>History<')
MS=[('1936','The first modern trampoline','George Nissen and Larry Griswold build the first modern trampoline in Iowa, USA.'),
    ('1964','First World Championships','London hosts the first Trampoline World Championships.'),
    ('1999','Part of the FIG','Trampoline gymnastics joins the International Gymnastics Federation.'),
    ('2000','Olympic debut','Trampoline enters the Olympic Games in Sydney.'),
    ('Year','European milestone','Placeholder for a European record or historic moment.'),
    ('Year','Code of Points change','Placeholder for a rule change that shaped the sport.')]
REC=[('Highest difficulty (D)','—','Senior men · Europeans'),('Highest time of flight','—','Senior women · Europeans'),('Highest total','—','Senior men · Europeans'),('Most European titles','—','Athlete · country')]
refs=''.join(f'<div class="ref"><div class="rph">{SIL}</div><b>Reference athlete</b><span>Country · main titles</span></div>' for _ in range(4))
news=''.join(f'<a class="nrow" href="#"><span class="nd">Date</span>{tag("TRA")}<span class="nt">Trampoline news headline</span><span class="ns">Short summary line.</span><span class="arr">→</span></a>' for _ in range(3))
board=''.join(f'<div class="rec"><span class="rl">{a}</span><b>{v}</b><span class="rs">{c}</span></div>' for a,v,c in REC)
facts='<div class="facts"><div><b>101</b><span>seniors at the 2026 Europeans</span></div><div><b>20</b><span>nations</span></div><div><b>2000</b><span>Olympic since</span></div></div>'
NOTE='<div class="disclaim"><i></i>Mockup: history, records and athletes are placeholders to be confirmed by the commission.</div>'
STATS=sec('Statistics','Trampoline in numbers',f'<div class="chart on">{EV[0]}{SC[0]}</div>','<a class="more" href="#">All statistics →</a>')
REFS=sec('Reference athletes','The athletes who shaped trampoline',f'<div class="refs">{refs}</div>')
NEWS=sec('News','Trampoline news',f'<div class="nlist">{news}</div>','<a class="more" href="#">All news →</a>')
RECS=sec('Records','On the scoreboard',f'<div class="recs">{board}</div>')

# ---------- A: the bed is the menu ----------
zones=[('History','#t-hist',113,52.5,94,45),('Records','#t-rec',66,52.5,47,45),('Athletes','#t-ref',207,52.5,47,45),('Statistics','#t-stat',113,30,94,22.5),('News','#t-news',113,97.5,94,22.5)]
zs=''.join(f'<a class="zone" href="{h}"><rect x="{x}" y="{y}" width="{w}" height="{hh}"/><text x="{x+w/2}" y="{y+hh/2+3}">{n}</text></a>' for n,h,x,y,w,hh in zones)
BIGTRA=suf(TRA_SVG,'_ta').replace('<svg viewBox="0 0 320 150" width="100%" height="100%" aria-hidden="true">','<svg class="bigtra" viewBox="0 0 320 150" role="img" aria-label="Trampoline seen from above. Each marked zone of the bed opens a section">').replace('</svg>',f'<g class="zones">{zs}</g></svg>')
tl=''.join(f'<button class="tn{" on" if i==0 else ""}" data-i="{i}"><span class="ty">{y}</span><span class="td"></span><b>{t}</b><span class="tx">{d}</span></button>' for i,(y,t,d) in enumerate(MS))
A=f'''<div class="var" id="v-a"><div class="hero heroT">{suf(HERO_PLAIN,'_t1')}
<div class="hero-in tin"><div class="htxt"><div class="lab">Apparatus · TRA</div><h1>Trampoline</h1><p>Ten skills, one after the other, as high and as clean as possible. The history, the records, the reference athletes and the numbers of our sport.</p>{facts}</div>
<div class="bedwrap">{BIGTRA}{HINT("Every zone of the bed opens a section")}</div></div></div>
<div class="wrap"><section class="block" id="t-hist" style="padding-top:50px"><div class="sh"><div><div class="kick">History</div><h2 style="margin-top:8px">From a frame in Iowa to the Olympic Games</h2></div><div class="tarr"><button class="ta" data-d="-1" aria-label="Previous">←</button><button class="ta" data-d="1" aria-label="Next">→</button></div></div>
<div class="tline"><div class="trail"><i class="rl"></i>{tl}</div></div></section>
<div id="t-rec">{RECS}</div><div id="t-ref">{REFS}</div><div id="t-stat">{STATS}</div><div id="t-news">{NEWS}</div>{NOTE}</div></div>'''

# ---------- B: flight ----------
side='''<svg class="tside" viewBox="0 0 900 380" role="img" aria-label="Trampoline seen from the side. Click to jump higher">
<defs><linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9edf5"/><stop offset=".5" stop-color="#9aa1b2"/><stop offset="1" stop-color="#5b6170"/></linearGradient>
<linearGradient id="pd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4069f5"/><stop offset=".6" stop-color="#2148d6"/><stop offset="1" stop-color="#1636b0"/></linearGradient>
<linearGradient id="dk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a50e0"/><stop offset="1" stop-color="#132c9c"/></linearGradient>
<radialGradient id="sh2"><stop offset="0" stop-color="#000628" stop-opacity=".45"/><stop offset="1" stop-color="#000628" stop-opacity="0"/></radialGradient></defs>
<ellipse cx="450" cy="366" rx="360" ry="10" fill="url(#sh2)"/>
<rect x="20" y="330" width="180" height="34" rx="5" fill="url(#dk)"/><rect x="700" y="330" width="180" height="34" rx="5" fill="url(#dk)"/>
<path d="M20 331h180M700 331h180" stroke="#7f9bff" stroke-width="2"/>
<g stroke="url(#tb)" stroke-linecap="round" fill="none"><path d="M240 300 L300 364 M660 300 L600 364 M300 300 L240 364 M600 300 L660 364" stroke-width="7"/><path d="M226 300 H674" stroke-width="9"/></g>
<g fill="#3f4450"><rect x="226" y="361" width="28" height="6" rx="3"/><rect x="286" y="361" width="28" height="6" rx="3"/><rect x="586" y="361" width="28" height="6" rx="3"/><rect x="646" y="361" width="28" height="6" rx="3"/></g>
<path id="bedl" d="M250 290 Q450 290 650 290" stroke="#1b1f2e" stroke-width="3" fill="none"/>
<rect x="206" y="280" width="488" height="22" rx="8" fill="url(#pd)"/><path d="M212 281h476" stroke="#8aa4ff" stroke-width="1.5"/>
<g fill="#1430a8" opacity=".6"><rect x="250" y="297" width="18" height="8" rx="2"/><rect x="330" y="297" width="18" height="8" rx="2"/><rect x="410" y="297" width="18" height="8" rx="2"/><rect x="490" y="297" width="18" height="8" rx="2"/><rect x="570" y="297" width="18" height="8" rx="2"/><rect x="640" y="297" width="18" height="8" rx="2"/></g>
<path d="M450 280 V0" stroke="#fff" stroke-opacity=".12" stroke-dasharray="4 8"/>
<g class="hmarks" font-family="Barlow Condensed" font-weight="800" font-size="15" fill="#9fb2ff"></g>
<circle id="jp" cx="450" cy="262" r="16" fill="#e60046" stroke="#fff" stroke-width="4"/>
</svg>'''
vt=''.join(f'<li><span class="ty">{y}</span><span class="vd"></span><div><b>{t}</b><span>{d}</span></div></li>' for y,t,d in MS)
B=f'''<div class="var" id="v-b"><div class="hero heroF">{suf(HERO_PLAIN,'_t2')}
<div class="hero-in tin"><div class="htxt"><div class="lab">Apparatus · TRA</div><h1>Trampoline</h1><p>Ten skills, one after the other, as high and as clean as possible.</p>{facts}</div>
<div class="flight">{side}<div class="tof"><span>Time of flight · this jump</span><b id="tofv">0.00</b><small>Click the bed to jump higher</small></div></div></div></div>
<div class="wrap"><section class="block" style="padding-top:50px"><div class="sh"><div><div class="kick">History</div><h2 style="margin-top:8px">Every contact with the bed is a step in our history</h2></div></div>
<ol class="vtl">{vt}</ol></section>{RECS}{REFS.replace('id="sg"','id="sgb"').replace('url(#sg)','url(#sgb)')}{STATS}{NEWS}{NOTE}</div></div>'''

TCSS=r'''
.heroT,.heroF{height:740px}
.tin{grid-template-columns:.85fr 1.15fr;align-items:center;padding-top:110px}
.tin h1{font-size:110px}
.facts{display:flex;gap:10px;flex-wrap:wrap;margin-top:6px}.facts div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.25);border-radius:14px;padding:10px 14px;backdrop-filter:blur(8px)}
.facts b{display:block;font-family:'Barlow Condensed';font-size:32px;line-height:1;color:#fff}.facts span{font-size:12px;color:#c5d0ff}
.bedwrap{display:grid;gap:12px;justify-items:start}
.bigtra{width:100%;height:auto;filter:drop-shadow(0 30px 40px rgba(0,5,30,.55))}
.zone rect{fill:#fff;fill-opacity:0;transition:fill-opacity .2s;cursor:pointer}.zone text{paint-order:stroke;stroke:#fff;stroke-width:2.6px;stroke-linejoin:round;font-family:'Barlow Condensed';font-weight:800;font-size:8px;letter-spacing:.06em;text-transform:uppercase;fill:#0f23a0;text-anchor:middle;pointer-events:none;opacity:.95}
.zone:hover rect,.zone:focus rect{fill-opacity:.55}.zone:hover text{opacity:1}
.tline{overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:8px;scrollbar-width:none}.tline::-webkit-scrollbar{display:none}
.trail{position:relative;display:flex;gap:16px;width:max-content;padding-top:46px}
.trail .rl{position:absolute;left:0;right:0;top:26px;height:4px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='9' height='4'%3E%3Crect width='9' height='4' rx='2' fill='%23e2283f'/%3E%3C/svg%3E") repeat-x}
.tn{position:relative;scroll-snap-align:start;width:300px;text-align:left;border:0;background:#fff;border-radius:22px;padding:22px;cursor:pointer;font:inherit;color:#000f3c;box-shadow:0 18px 40px -28px rgba(0,15,60,.5);transition:transform .35s cubic-bezier(.3,1.6,.5,1),background .25s}
.tn .td{position:absolute;top:-28px;left:22px;width:16px;height:16px;border-radius:50%;background:#fff;border:4px solid #0f23a0}
.tn .ty{font-family:'Barlow Condensed';font-weight:800;font-size:40px;color:#e60046;display:block;line-height:1}
.tn b{display:block;font-family:'Barlow Condensed';font-size:24px;margin:8px 0 6px}.tn .tx{font-size:14px;color:#3b4570;line-height:1.5}
.tn.on{background:#0f23a0;color:#fff;transform:translateY(-12px)}.tn.on .tx{color:#c5d0ff}.tn.on .td{background:#e60046;border-color:#fff}
.tarr{display:flex;gap:8px}.ta{width:46px;height:46px;border-radius:12px;border:0;background:#fff;color:#0f23a0;font-size:20px;cursor:pointer;box-shadow:0 10px 20px -14px rgba(0,15,60,.5)}
.recs{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.rec{background:#0b1438;border-radius:20px;padding:18px 20px;color:#fff}
.rec .rl{display:block;font-family:'Barlow Condensed';font-weight:800;letter-spacing:.1em;text-transform:uppercase;font-size:13px;color:#9fb2ff}
.rec b{display:block;background:#101b4a;border-radius:12px;margin:10px 0;padding:8px 14px;font-family:'Barlow Condensed';font-size:56px;line-height:1;color:#ff3d63;text-shadow:0 0 14px rgba(255,61,99,.4)}
.rec .rs{font-size:12px;color:#c5d0ff}
.nlist{background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 18px 40px -28px rgba(0,15,60,.5)}
.flight{position:relative;margin-top:30px}.tside{width:100%;height:auto;cursor:pointer;overflow:visible}
.tof{position:absolute;right:0;top:-20px;background:#0b1438;border-radius:16px;padding:12px 16px;color:#fff;text-align:right}
.tof span{display:block;font-family:'Barlow Condensed';font-weight:800;letter-spacing:.1em;text-transform:uppercase;font-size:12px;color:#9fb2ff}
.tof b{font-family:'Barlow Condensed';font-size:46px;color:#ff3d63;line-height:1}.tof small{display:block;font-size:11px;color:#c5d0ff}
.vtl{list-style:none;margin:0;padding:0 0 0 0;position:relative}
.vtl:before{content:"";position:absolute;left:118px;top:10px;bottom:10px;width:4px;background:#e2283f;border-radius:2px}
.vtl li{display:grid;grid-template-columns:100px 40px 1fr;gap:0;align-items:start;padding:14px 0;opacity:.35;transform:translateX(-8px);transition:opacity .5s,transform .5s}
.vtl li.in{opacity:1;transform:none}
.vtl .ty{font-family:'Barlow Condensed';font-weight:800;font-size:36px;color:#0f23a0;text-align:right;padding-right:6px;line-height:1}
.vtl .vd{width:18px;height:18px;border-radius:50%;background:#fff;border:4px solid #0f23a0;margin:8px 0 0 11px;position:relative;z-index:1}
.vtl li.in .vd{background:#e60046;border-color:#fff;box-shadow:0 0 0 3px #e60046}
.vtl b{display:block;font-family:'Barlow Condensed';font-size:26px}.vtl li span{color:#3b4570;font-size:15px}
@media (max-width:1240px){.tin{grid-template-columns:1fr}.heroT,.heroF{height:auto;padding-bottom:170px}.tin h1{font-size:72px}.recs{grid-template-columns:1fr 1fr}}
'''
TJS=r'''
if(/shot/.test(location.search))document.documentElement.classList.add('shot');
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const V=['a','b'];function sv(){let h=(location.hash||'#a').slice(1);if(!V.includes(h))h='a';document.querySelectorAll('.var').forEach(v=>v.classList.toggle('on',v.id==='v-'+h));document.querySelectorAll('.switch a').forEach(a=>a.classList.toggle('on',a.dataset.v===h));scrollTo(0,0);obs()}
addEventListener('hashchange',e=>{if(['#a','#b'].includes(location.hash))sv()});
const T=document.querySelector('.top');function tc(){T.classList.toggle('clear',scrollY<40)}addEventListener('scroll',tc);tc();
document.querySelectorAll('.zone').forEach(z=>z.addEventListener('click',e=>{e.preventDefault();document.querySelector(z.getAttribute('href')).scrollIntoView({behavior:RM?'auto':'smooth',block:'start'})}));
/* A: timeline */
(function(){const ns=[...document.querySelectorAll('.tn')],box=document.querySelector('.tline');let i=0;function go(k){i=Math.max(0,Math.min(ns.length-1,k));ns.forEach((n,j)=>n.classList.toggle('on',j===i));box.scrollTo({left:ns[i].offsetLeft-0,behavior:RM?'auto':'smooth'})}
ns.forEach((n,j)=>n.onclick=()=>go(j));document.querySelectorAll('.ta').forEach(b=>b.onclick=()=>go(i+ +b.dataset.d))})();
/* B: jumping */
(function(){const svg=document.querySelector('.tside'),jp=svg.querySelector('#jp'),bed=svg.querySelector('#bedl'),tv=document.getElementById('tofv'),hm=svg.querySelector('.hmarks');
[64,128,192,256].forEach((h,i)=>hm.insertAdjacentHTML('beforeend',`<path d="M440 ${262-h}h20" stroke="#9fb2ff" stroke-opacity=".5"/><text x="470" y="${266-h}">${(i+1)*2} m</text>`));
let H=40,t0=performance.now(),dip=0;const g=1;function dur(h){return Math.sqrt(h)*90}
function loop(t){const D=dur(H),ph=((t-t0)%(D+160));let y,d=0;if(ph<D){const k=ph/D;y=262-H*4*k*(1-k)}else{const k=(ph-D)/160;d=Math.sin(k*Math.PI)*22*Math.min(1,H/120);y=262+d}
jp.setAttribute('cy',y);bed.setAttribute('d',`M250 290 Q450 ${290+d*2.6} 650 290`);if(!RM)requestAnimationFrame(loop)}
requestAnimationFrame(loop);
function upd(){tv.textContent=(2*Math.sqrt(2*(H/32)/9.81)).toFixed(2)+' s'}upd();
svg.addEventListener('click',()=>{H=Math.min(250,H+42);upd();t0=performance.now()-dur(H)});
setInterval(()=>{if(H>40){H=Math.max(40,H-6);upd()}},1200)})();
/* B: vertical timeline reveal */
let io;function obs(){const li=document.querySelectorAll('.vtl li');if(io)io.disconnect();io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)e.target.classList.add('in')}),{threshold:.6});li.forEach(l=>{if(/shot/.test(location.search))l.classList.add('in');io.observe(l)})}
sv();
'''
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Trampoline page mockups · Athletes' Commission</title>
<meta name="claude:search" content="Two interactive mockups of the trampoline page of an athletes' commission website: A uses a top-down trampoline bed whose marked zones open history, records, athletes, statistics and news, with a sliding history timeline; B shows a side-view trampoline where clicking makes the athlete jump higher and shows time of flight, with a vertical history timeline.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{XCSS}{TCSS}</style></head><body>
{HEADER}<main>{A}{B}</main>
<footer><div class="fin"><div><b>Athletes' Commission</b><br>An independent project by the athletes, for the athletes.</div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Mockup · content to be confirmed</div></div></footer>
<nav class="switch" aria-label="Mockup"><span class="sl">Trampoline</span><a href="#a" data-v="a">A · The bed</a><a href="#b" data-v="b">B · Flight</a></nav>
<script>{TJS}</script></body></html>'''
os.makedirs(paths.WORK+'tra',exist_ok=True); open(paths.WORK+'tra/index.html','w').write(html); print('tra',len(html))
