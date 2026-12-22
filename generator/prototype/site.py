# Full clickable site v2: Blend landing + Bounce home + Arena + apparatus pages + remaining pages
import paths
import scope
import io, contextlib, re, os
M={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(paths.PROTO+'mockups/mock_app.py').read(),M)
T=M['T']; H=T['H']; ns=H['ns']
CSS=H['CSS']; FCSS=H['FCSS']; TCSS=T['TCSS']; ACSS=M['ACSS']; suf=H['suf']; HERO_PLAIN=H['HERO_PLAIN']; LOGO=H['LOGO']; HINT=H['HINT']; sec=H['sec']
icon=ns['icon']; MEMBERS=ns['MEMBERS']; bhtml=ns['html']; tag=ns['tag']
NAV=[('home','Home'),('roadmap','Vision & Roadmap'),('stats','Statistics'),('tra','TRA'),('dmt','DMT'),('tum','TUM'),('commission','Commission'),('news','News')]
navl=''.join(f'<a href="#{k}" data-r="{k}">{t}</a>' for k,t in NAV)
MOB=[('home','Home','Home'),('roadmap','Roadmap','Proposals'),('stats','Stats','Statistics'),('tra','Apparatus','Results'),('commission','Commission','Commission'),('news','News','Calendar')]
mob=''.join(f'<a href="#{k}" data-r="{k}"><span class="mi">{icon(ic,26)}</span><span>{t}</span></a>' for k,t,ic in MOB)
HEADER=f'''<header class="top clear"><div class="top-in"><a class="brand" href="#home"><span class="mark">{LOGO}</span><span class="bname">Athletes' Commission<small>Trampoline · DMT · Tumbling</small></span></a>
<nav class="nav">{navl}</nav><a class="btn red cta" href="#submit">Submit a proposal</a></div></header>'''
# ---- home + apparatus (fix links)
home=H['FINAL']
for a,b in [('href="#">Submit a proposal','href="#submit">Submit a proposal'),('href="#">See the roadmap','href="#roadmap">See the roadmap'),('href="#">How we work','href="#commission">How we work'),('href="#">All news','href="#news">All news'),
            ('href="#trampoline"','href="#tra"'),('href="#double-mini"','href="#dmt"'),('href="#tumbling"','href="#tum"'),('class="ncard" href="#news"','class="ncard" href="#news"')]:
    home=home.replace(a,b)
apps=''
for p in (M['TRA'],M['DMT'],M['TUM']):
    p=p.replace('class="var on"','class="var"').replace('href="#">All statistics','href="#stats">All statistics').replace('href="#">All news','href="#news">All news')
    apps+=p
def phero(pre,kick,title,intro,extra=''):
    return f'<div class="hero heroS">{suf(HERO_PLAIN,"_"+pre)}<div class="hero-in sin"><div class="htxt"><div class="lab">{kick}</div><h1>{title}</h1><p>{intro}</p></div>{extra}</div></div>'
# ---- roadmap
themes=ns['themes']
stations=''.join(f'<button class="st{" on" if i==0 else ""}" data-i="{i}"><span>0{i+1}</span>{t}</button>' for i,(t,d,ic) in enumerate(themes))
th=''.join(f'''<section class="theme" id="th-{i}"><div class="th-h"><div class="thn">0{i+1}</div><div><div class="kick">Theme {i+1}</div><h3>{t}</h3><p>{d}</p></div></div>
<div class="empty"><div class="trackstrip"></div><div><b>Proposals coming soon</b><span>The commission is preparing its first data-based proposals for this theme.</span></div><a class="btn ghost" href="#submit">Suggest one</a></div></section>''' for i,(t,d,ic) in enumerate(themes))
ROAD=f'''<div class="var" id="v-roadmap">{phero('rd','Vision & Roadmap','Where we want<br>the sport to go','Our proposals, grouped by theme and backed by data. Each one travels from the Commission to the Trampoline Committee and to the Executive Committee.')}
<div class="wrap"><section class="block" style="padding-top:44px"><div class="lab" style="color:#0f23a0;margin-bottom:10px">Three themes · run down the track</div>
<div class="tsel"><i class="cl"></i><i class="l1"></i><i class="l2"></i><i class="seams"></i><i class="runner2"></i>{stations}<span class="tend"></span></div></section>{th}</div></div>'''
# ---- stats: the charts are drawn by site/assets/js/numbers/page.js from site/data/sport_numbers.json
SPORT_KINDS=[{'id':k,'name':n} for k,n in (('worlds','Worlds'),('europeans','Europeans'),('olympics','Olympic Games'),
                                              ('world_cups','World Cups'),('all','All major'))]
def sport_choice():
    disciplines=(('TRA','Trampoline'),('SYN','Synchronised'),('DMT','Double mini'),('TUM','Tumbling'))
    chips=''.join(f'<button class="chip2{" on" if k=="TRA" else ""}" data-discipline="{k}"><i class="c{k.lower()}"></i>{n}</button>' for k,n in disciplines)
    return f'<div class="sn-choice"><div class="filt">{scope.buttons(SPORT_KINDS)}</div><div class="filt">{chips}</div></div>'
STATS=f'''<div class="var" id="v-stats">{phero('st','Statistics','The sport<br>in numbers','How trampoline, double mini-trampoline and tumbling are evolving, from the official results of the major competitions of the whole world.')}
<div class="wrap"><section class="block" style="padding-top:44px"><div class="lab" style="color:#0f23a0;margin-bottom:10px">Stretch the spring to change the view</div>
<div class="spring s2"><svg class="spsvg" viewBox="0 0 1000 80" preserveAspectRatio="none" style="overflow:visible" aria-hidden="true"><defs><linearGradient id="stl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b6170"/><stop offset=".35" stop-color="#ffffff"/><stop offset=".6" stop-color="#b9bfcc"/><stop offset="1" stop-color="#4a4f5c"/></linearGradient></defs><rect x="0" y="16" width="22" height="48" rx="4" fill="#1f4fd8"/><path id="coilB" fill="none" stroke="#5b6170" stroke-width="3.2" vector-effect="non-scaling-stroke"/><path id="hk" fill="none" stroke="#7d87a3" stroke-width="5" stroke-linecap="round" vector-effect="non-scaling-stroke"/><path id="coilE" fill="none" stroke="#39415a" stroke-width="7" stroke-linecap="round" vector-effect="non-scaling-stroke"/><path id="coil" fill="none" stroke="url(#stl)" stroke-width="5" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>
<div class="sph"><span data-t="ev">Evolution</span><span data-t="sc">Scores</span></div><button class="sknob" aria-label="Drag to change the view"><i></i></button></div>
{sport_choice()}
<div class="chart sn-grid on" id="t-ev"></div><div class="chart sn-grid" id="t-sc"></div>
<div class="disclaim"><i></i>Seniors, from the official result books. World Championships since 2003, Europeans since 2012, Olympic Games since 2000, World Cups and all the major competitions together since 2021. With several competitions in a year, each athlete counts once, with the best of the year, and the number of competitions changes from year to year. Red dotted lines mark a new Code of Points. When the mark of one of the best 8 is not known, that year is left out. The synchronised results of the 2018 Europeans are missing.</div></section></div></div>'''
# ---- commission
import math
SEATS=[('TRA',-120),('TRA',-60),('DMT',0),('DMT',60),('TUM',120),('TUM',180)]
APN={'TRA':'Trampoline','DMT':'Double mini-trampoline','TUM':'Tumbling'}
seats=''.join(f"""<button class="seat s{k.lower()}" data-i="{i}" data-k="{k}" data-app="{APN[k]}" style="left:{50+42*math.cos(math.radians(a)):.2f}%;top:{50+42*math.sin(math.radians(a)):.2f}%"><span class="chair" style="transform:translate(-50%,-50%) rotate({a+90}deg)"></span><span class="sring"><span class="sav"></span></span><span class="splate"><b>Member name</b><small>{k} · POR</small></span></button>""" for i,(k,a) in enumerate(SEATS))
places=''.join(f'<span class="place" style="transform:rotate({a+90}deg) translateY(-118%)"><i></i></span>' for k,a in SEATS)
TABLE=f"""<div class="room"><div class="rt"><div class="tbl"><span class="sec meshsoft sT"></span><span class="sec pad sD"></span><span class="sec sU"></span><span class="rim"></span>{places}
<div class="hub"><div class="hub0"><span class="mark">{LOGO}</span><b>6 athletes</b><small>3 apparatus · 1 voice</small></div><div class="hub1"><small class="hk"></small><b class="hn">Member name</b><small class="hc">Portugal</small><span class="hl">Bio and role to be added</span></div></div></div>{seats}</div>
<div class="rlegend"><span><i class="ctra"></i>Trampoline</span><span><i class="cdmt"></i>Double mini</span><span><i class="ctum"></i>Tumbling</span>{HINT("Pick a seat to meet the member")}</div></div>"""
COM=f"""<div class="var" id="v-commission">{phero('cm','The Commission','Who we are and<br>how we work','Six elected athletes, two per apparatus. We are independent, and we work inside the European Gymnastics structure to bring the athlete voice to every decision.')}
<div class="wrap"><section class="block" style="padding-top:50px"><div class="sh"><div><div class="kick">Who we are</div><h2 style="margin-top:8px">One round table, six athletes</h2></div></div>{TABLE}</section>
<section class="block"><div class="sh"><div><div class="kick">The path of a proposal</div><h2 style="margin-top:8px">From an athlete's idea to a decision</h2></div></div><div class="flow">{ns['flow_html']}</div></section></div></div>"""
# ---- submit
a=bhtml.index('<div class="formwrap">'); b=bhtml.index('</aside></div>',a)+len('</aside></div>')
form=bhtml[a:b]
SUB=f'''<div class="var" id="v-submit">{phero('sb','Submit a proposal','Your idea,<br>our agenda','Tell us what should change. The more data you bring, the stronger the proposal. You can stay anonymous.')}
<div class="wrap"><section class="block" style="padding-top:44px"><div class="lab" style="color:#0f23a0;margin-bottom:10px">Your pass · each answer takes you down the track</div>
<div class="tsel fprog"><i class="cl"></i><i class="l1"></i><i class="l2"></i><i class="seams"></i><i class="runner2" id="frun"></i><span class="tend"></span></div>
<div style="height:26px"></div>{form}</section></div></div>'''
# ---- news
a=bhtml.index('<a class="feat"'); b=bhtml.index('</main>',a); newsb=bhtml[a:b]
newsb=newsb[:newsb.rindex('</div></div>')].replace(tag('TRA'),tag('TUM'),1)
filt=''.join(f'<button class="chip2{" on" if k=="ALL" else ""}" data-k="{k.lower()}"><i class="c{k.lower()}"></i>{n}</button>' for k,n in [('ALL','All'),('TRA','Trampoline'),('DMT','Double mini'),('TUM','Tumbling')])
NEWS=f'''<div class="var" id="v-news">{phero('nw','News','News','What is happening in trampoline, double mini-trampoline and tumbling.')}
<div class="wrap"><section class="block" style="padding-top:44px"><div class="filt">{filt}</div>{newsb}</section></div></div>'''
SCSS=r'''
.room{position:relative;border-radius:30px;background:#0b1a6e;background-image:radial-gradient(circle at 50% 46%,rgba(80,120,255,.35),transparent 60%),linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:auto,40px 40px,40px 40px;padding:40px 20px 26px;box-shadow:0 30px 60px -30px rgba(0,5,30,.7);overflow:hidden}
.rt{position:relative;width:min(100%,760px);aspect-ratio:1;margin:0 auto}
.tbl{position:absolute;left:23%;top:23%;width:54%;height:54%;border-radius:50%;filter:drop-shadow(0 30px 30px rgba(0,0,20,.55))}
.tbl .sec{position:absolute;inset:0;border-radius:50%}
.sT{-webkit-mask:conic-gradient(from -60deg,#000 0 120deg,transparent 120deg);mask:conic-gradient(from -60deg,#000 0 120deg,transparent 120deg)}
.sD{-webkit-mask:conic-gradient(from 60deg,#000 0 120deg,transparent 120deg);mask:conic-gradient(from 60deg,#000 0 120deg,transparent 120deg);box-shadow:none!important}
.sU{background:repeating-conic-gradient(from 180deg,rgba(0,0,0,.10) 0 .6deg,transparent .6deg 20deg),#d81e3a;-webkit-mask:conic-gradient(from 180deg,#000 0 120deg,transparent 120deg);mask:conic-gradient(from 180deg,#000 0 120deg,transparent 120deg)}
.sU:after{content:"";position:absolute;inset:14%;border-radius:50%;border:3px solid rgba(255,255,255,.85)}
.sT:after{content:"";position:absolute;inset:14%;border-radius:50%;border:3px solid #e2283f}
.sD:after{content:"";position:absolute;inset:14%;border-radius:50%;border:3px solid rgba(255,255,255,.7)}
.rim{position:absolute;inset:-2.2%;border-radius:50%;border:10px solid transparent;background:conic-gradient(#5b6170,#fff,#9aa1b2,#4a4f5c,#e9edf5,#9aa1b2,#5b6170) border-box;-webkit-mask:linear-gradient(#000 0 0) padding-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask:linear-gradient(#000 0 0) padding-box exclude,linear-gradient(#000 0 0)}
.tbl:before{content:"";position:absolute;inset:0;border-radius:50%;background:conic-gradient(from -60deg,transparent 0 119.4deg,#0b1438 119.4deg 120.6deg,transparent 120.6deg 239.4deg,#0b1438 239.4deg 240.6deg,transparent 240.6deg 359.4deg,#0b1438 359.4deg);z-index:1}
.place{position:absolute;left:50%;top:50%;width:0;height:38%;transform-origin:0 0}.place i{position:absolute;left:-34px;top:0;width:68px;height:44px;border-radius:6px;background:#fff;box-shadow:0 4px 10px rgba(0,0,30,.35);background-image:linear-gradient(#c9d0e4,#c9d0e4),linear-gradient(#c9d0e4,#c9d0e4),linear-gradient(#e60046,#e60046);background-size:60% 3px,40% 3px,100% 4px;background-position:20% 40%,20% 62%,0 0;background-repeat:no-repeat}
.place{z-index:2}
.hub{position:absolute;inset:27%;border-radius:50%;background:#fff;z-index:3;display:grid;place-items:center;text-align:center;box-shadow:0 0 0 6px rgba(11,20,56,.9),0 10px 30px rgba(0,0,30,.4);color:#000f3c;padding:8%}
.hub b{display:block;font-family:'Barlow Condensed';font-weight:800;font-size:clamp(16px,2.6vw,30px);line-height:1}
.hub small{display:block;font-size:clamp(9px,1.1vw,12px);font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#1f4fd8;margin-top:4px}
.hub .mark{display:grid;margin:0 auto 8px;width:40px;height:40px}.hub .mark svg{width:26px;height:26px}
.hub1{display:none}.rt.sel .hub0{display:none}.rt.sel .hub1{display:block;animation:fade .3s}
.hl{display:block;font-size:clamp(10px,1.1vw,12px);color:#5a6490;margin-top:6px}
.hub .hk{color:#e60046;margin:0 0 4px}
.seat{position:absolute;transform:translate(-50%,-50%);width:19%;border:0;background:none;padding:0;cursor:pointer;font:inherit;color:#fff;display:grid;justify-items:center;gap:8px;z-index:4;transition:transform .35s cubic-bezier(.3,1.5,.5,1)}
.chair{position:absolute;left:50%;top:38%;width:96%;aspect-ratio:1.5;border-radius:40% 40% 18% 18%;background:linear-gradient(180deg,#1a2f9c,#0c1a66);box-shadow:inset 0 2px 0 rgba(255,255,255,.2),0 10px 20px rgba(0,0,30,.5);z-index:-1}
.sring{display:block;width:78%;aspect-ratio:1;border-radius:50%;padding:5px;box-shadow:0 12px 24px rgba(0,0,30,.5)}
.stra .sring{background:linear-gradient(#e60046,#e60046) 0 30%/100% 3px no-repeat,linear-gradient(#e60046,#e60046) 0 70%/100% 3px no-repeat,repeating-linear-gradient(0deg,#cfd6ea 0 1px,#fff 1px 4px),#fff;outline:4px solid #1f4fd8}
.sdmt .sring{background:linear-gradient(90deg,#1f4fd8 0 40%,#fff 40% 60%,#1f4fd8 60%)}
.stum .sring{background:linear-gradient(#fff,#fff) 0 50%/100% 4px no-repeat,#d81e3a}
.sav{display:block;width:100%;height:100%;border-radius:50%;background:#c9d3f2 url(DUOURL) center 12%/150% auto no-repeat}
.splate{background:rgba(255,255,255,.96);color:#000f3c;border-radius:10px;padding:5px 10px;white-space:nowrap;box-shadow:0 8px 18px rgba(0,0,30,.4)}
.splate b{display:block;font-family:'Barlow Condensed';font-size:17px;line-height:1.1}.splate small{font-size:10px;font-weight:700;letter-spacing:.08em;color:#5a6490}
.rt.sel .seat{opacity:.6}.rt.sel .seat.on{opacity:1;transform:translate(-50%,-50%) scale(1.12)}
.seat:focus-visible{outline:3px solid #ff3d73;outline-offset:6px;border-radius:14px}
.rlegend{display:flex;gap:18px;align-items:center;justify-content:center;flex-wrap:wrap;color:#dfe6ff;font-size:13px;font-weight:600;margin-top:16px}
.rlegend span{display:flex;align-items:center;gap:8px}.rlegend i{width:24px;height:16px;border-radius:3px;display:block}
/* tumbling figure on the scroll track */
.tprog{top:128px!important}.tprog .tm{display:none}
.tfig{position:absolute;left:0;top:-58px;width:62px;height:62px;overflow:visible;pointer-events:none;filter:drop-shadow(0 3px 3px rgba(0,0,30,.4))}
@media (max-width:680px){.splate b{font-size:12px}.splate{padding:3px 6px}.splate small{font-size:8px}.place i{transform:scale(.5);transform-origin:50% 0}.hub .mark{display:none}}

.heroS{height:520px}.sin{grid-template-columns:1fr;padding-top:120px}.heroS h1{font-size:76px}
.nav a{padding:8px 12px;font-size:16px}
.thn{font-family:'Barlow Condensed';font-weight:900;font-style:italic;font-size:64px;line-height:1;color:#e60046;min-width:70px}
.tsel{position:relative;height:96px;background:#d81e3a;box-shadow:inset 0 7px 0 #a8142c,inset 0 -7px 0 #a8142c;display:flex;align-items:center;gap:0;padding-right:150px}
.tsel>i{position:absolute;left:0;right:150px}
.tsel .cl{top:calc(50% - 3px);height:6px;background:#fff}.tsel .l1{top:20px;height:2px;background:rgba(255,255,255,.7)}.tsel .l2{bottom:20px;height:2px;background:rgba(255,255,255,.7)}
.tsel .seams{top:0;bottom:0;background:repeating-linear-gradient(90deg,transparent 0 118px,rgba(0,0,0,.10) 118px 120px)}
.tend{position:absolute;right:0;top:-10px;bottom:-10px;width:150px;background:linear-gradient(180deg,#3a5cf0,#1a36c4);border-radius:4px}.tend:after{content:"";position:absolute;inset:18px 22px;border:3px solid #fff}
.tsel>.runner2{left:40px;right:auto;top:calc(50% - 15px);width:30px;height:30px;border-radius:50%;background:#fff;border:6px solid #000f3c;z-index:3;transition:left .7s cubic-bezier(.3,1.3,.5,1),transform .7s;box-shadow:0 6px 12px rgba(0,0,0,.3)}
.st{position:relative;z-index:2;flex:1;margin:0 12px 0 60px;border:0;cursor:pointer;background:rgba(255,255,255,.94);border-radius:14px;padding:12px 16px;font-family:'Barlow Condensed';font-weight:800;font-size:22px;color:#000f3c;text-align:left;box-shadow:0 14px 30px -14px rgba(60,0,10,.6)}
.st span{color:#e60046;margin-right:10px}.st.on{background:#0f23a0;color:#fff}.st.on span{color:#ff3d73}
.fprog{height:64px}.fprog .l1{top:13px}.fprog .l2{bottom:13px}
.s2 .sph span{white-space:nowrap}
.filt{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:22px}
.chip2{display:flex;align-items:center;gap:9px;border:0;background:#fff;border-radius:12px;padding:10px 16px;font-family:'Barlow Condensed';font-weight:800;font-size:18px;color:#000f3c;cursor:pointer;box-shadow:0 10px 24px -18px rgba(0,15,60,.5)}
.chip2 i{width:24px;height:16px;border-radius:3px}.chip2.on{background:#0f23a0;color:#fff}
.call{background:linear-gradient(90deg,#1f4fd8 33%,#fff 33% 66%,#d81e3a 66%)}
.ctra{background:linear-gradient(#e60046,#e60046) 0 35%/100% 2px no-repeat,repeating-linear-gradient(0deg,#cfd6ea 0 1px,#fff 1px 3px);box-shadow:0 0 0 2px #1f4fd8}
.cdmt{background:linear-gradient(90deg,#1f4fd8 0 45%,#fff 45% 70%,#1f4fd8 70%)}
.ctum{background:linear-gradient(#fff,#fff) 0 50%/100% 2px no-repeat,#d81e3a}
.nrow.hide{display:none}
.switch{display:none}
@media (max-width:1240px){.heroS{height:auto;padding-bottom:170px}.heroS h1{font-size:54px}.tsel{flex-direction:column;height:auto;padding:16px 16px 70px;gap:10px}.st{margin:0;width:100%}.tend{top:auto;bottom:0;left:0;right:0;width:auto;height:56px}.tsel>i{display:none}}
'''
SCSS=SCSS.replace('DUOURL',H['DUO'])
JS=H['js']+r'''
/* tumbling figure doing tempos (whip backs) with the scroll */
(function(){const bar=document.querySelector('.tprog');const P=(id,c,w)=>`<path id="${id}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
bar.insertAdjacentHTML('beforeend','<svg class="tfig" viewBox="-30 -56 60 60" aria-hidden="true">'+P('fo','#000f3c',8.5)+'<circle id="ho" r="6.3" fill="#000f3c"/>'+P('fl','#fff',5)+P('fa','#fff',4)+P('ft','#e60046',5.6)+'<circle id="hi" r="4.4" fill="#fff"/></svg>');
const f=bar.querySelector('.tfig'),$=i=>f.querySelector('#'+i),N=8;
// phase: torso angle, arm angle, hip flexion, knee bend, hip height
const K=[[0,0,0,0,0,22],[.12,25,-25,-15,25,20],[.3,110,-20,-32,12,31],[.5,190,-8,-26,0,37],[.7,265,12,36,0,31],[.88,330,65,55,18,20],[1,360,0,0,0,22]];
function pose(ph){let i=0;while(i<K.length-2&&ph>K[i+1][0])i++;const a=K[i],b=K[i+1];let t=(ph-a[0])/(b[0]-a[0]);t=t*t*(3-2*t);return a.map((v,j)=>v+(b[j]-v)*t)}
const R=Math.PI/180,pt=(p,ang,l)=>[p[0]+Math.sin(ang*R)*l,p[1]-Math.cos(ang*R)*l],S=p=>p[0].toFixed(1)+' '+p[1].toFixed(1);
function u(){const H=document.documentElement.scrollHeight-innerHeight,q=/fig=([\d.]+)/.exec(location.search),p=q?+q[1]:(H>0?Math.max(0,Math.min(1,scrollY/H)):0),x=20+p*(innerWidth-96),ph=p>=1?0:(p*N)%1;
const [,T,A,Hp,Kn,hy]=pose(ph),hip=[0,-hy],sh=pt(hip,T,15),head=pt(sh,T,6.5),hand=pt(sh,T-A,15),th=T+180+Hp,knee=pt(hip,th,11),foot=pt(knee,th-Kn,11);
const legs=`M${S(hip)}L${S(knee)}L${S(foot)}`,arm=`M${S(sh)}L${S(hand)}`,tor=`M${S(hip)}L${S(sh)}`;
$('fo').setAttribute('d',legs+tor+arm);$('fl').setAttribute('d',legs);$('fa').setAttribute('d',arm);$('ft').setAttribute('d',tor);
['ho','hi'].forEach(i=>{$(i).setAttribute('cx',head[0]);$(i).setAttribute('cy',head[1])});f.style.left=(x-30)+'px'}
addEventListener('scroll',u,{passive:true});addEventListener('resize',u);addEventListener('hashchange',()=>setTimeout(u,0));u()})();
/* round table */
(function(){const rt=document.querySelector('.rt');if(!rt)return;const seats=[...rt.querySelectorAll('.seat')];function sel(s){rt.classList.add('sel');seats.forEach(x=>x.classList.toggle('on',x===s));rt.querySelector('.hk').textContent=s.dataset.app;rt.querySelector('.hn').textContent=s.querySelector('b').textContent}
seats.forEach(s=>{s.addEventListener('mouseenter',()=>sel(s));s.addEventListener('focus',()=>sel(s));s.addEventListener('click',()=>sel(s))});rt.addEventListener('mouseleave',()=>{rt.classList.remove('sel');seats.forEach(x=>x.classList.remove('on'))})})();

/* apparatus pages */
document.querySelectorAll('.zone').forEach(z=>z.addEventListener('click',e=>{e.preventDefault();document.querySelector(z.getAttribute('href')).scrollIntoView({behavior:RM?'auto':'smooth',block:'start'})}));
document.querySelectorAll('.var').forEach(v=>{const ns=[...v.querySelectorAll('.tn')],box=v.querySelector('.tline');if(!box)return;let i=0;function go(k){i=Math.max(0,Math.min(ns.length-1,k));ns.forEach((n,j)=>n.classList.toggle('on',j===i));box.scrollTo({left:ns[i].offsetLeft,behavior:RM?'auto':'smooth'})}
ns.forEach((n,j)=>n.onclick=()=>go(j));v.querySelectorAll('.ta').forEach(b=>b.onclick=()=>go(i+ +b.dataset.d))});
/* roadmap: stations on the track */
(function(){const ts=document.querySelector('#v-roadmap .tsel'),r=ts.querySelector('.runner2'),st=[...ts.querySelectorAll('.st')];function go(i,scroll){st.forEach((s,j)=>s.classList.toggle('on',j===i));r.style.left=(st[i].offsetLeft-46)+'px';r.style.transform='rotate('+(i*360)+'deg)';if(scroll)document.getElementById('th-'+i).scrollIntoView({behavior:RM?'auto':'smooth',block:'center'})}
st.forEach((s,i)=>s.onclick=()=>go(i,true));window._rd=()=>go(0,false)})();
/* stats: spring between two views */
(function(){const sp=document.querySelector('.s2'),kn=sp.querySelector('.sknob'),coil=sp.querySelector('#coil'),coilB=sp.querySelector('#coilB'),hk=sp.querySelector('#hk'),labs=[...sp.querySelectorAll('.sph span')];let sx=0,cur=0;
function snaps(){const w=sp.clientWidth-60;return [.38,.86].map(f=>30+w*f)}
function draw(x){const w=sp.clientWidth-60;if(!(w>0))return;const X=(x-30)/w*1000,n=Math.max(11,Math.round(w/28)),a0=52,a1=X-34,st=(a1-a0)/n;let back='',front='';for(let i=0;i<n;i++){const c=a0+st*(i+.2),e=c+st*.6;front+=`M${c} 60L${e} 20`;if(i<n-1)back+=`M${e} 20L${c+st} 60`}
coil.setAttribute('d',front);sp.querySelector('#coilE').setAttribute('d',front);coilB.setAttribute('d',back);hk.setAttribute('d',`M22 40H${a0} M${a1} 40H${X}`);kn.style.left=x+'px';const s=snaps();labs.forEach((l,i)=>l.style.left=s[i]+'px')}
function set(i){cur=i;const tx=snaps()[i],x0=sx,t0=performance.now();labs.forEach((l,j)=>l.classList.toggle('on',j===i));const k=labs[i].dataset.t;document.querySelectorAll('#v-stats .chart').forEach(c=>c.classList.toggle('on',c.id==='t-'+k));
(function f(t){const q=Math.min(1,(t-t0)/600),e=RM?1:1-Math.pow(1-q,3)*Math.cos(q*9);sx=x0+(tx-x0)*e;draw(sx);if(q<1)requestAnimationFrame(f);else{sx=tx;draw(sx)}})(t0)}
let drag=false;kn.addEventListener('pointerdown',e=>{drag=true;kn.setPointerCapture(e.pointerId)});
kn.addEventListener('pointermove',e=>{if(!drag)return;const r=sp.getBoundingClientRect(),s=snaps();sx=Math.max(s[0]-80,Math.min(s[1]+20,e.clientX-r.left));draw(sx)});
kn.addEventListener('pointerup',()=>{drag=false;const s=snaps();set(Math.abs(s[0]-sx)<Math.abs(s[1]-sx)?0:1)});
kn.addEventListener('keydown',e=>{if(e.key==='ArrowRight')set(1);if(e.key==='ArrowLeft')set(0)});
labs.forEach((l,i)=>l.onclick=()=>set(i));window._st=()=>{sx=snaps()[cur];draw(sx);labs.forEach((l,j)=>l.classList.toggle('on',j===cur))};addEventListener('resize',window._st)})();
/* submit: progress down the track */
(function(){const f=document.getElementById('pform'),r=document.getElementById('frun'),tr=r.parentElement;const fs=[...f.querySelectorAll('input,select,textarea')];
function u(done){const n=fs.filter(x=>x.tagName==='SELECT'?x.selectedIndex>0:x.value.trim()).length,w=tr.clientWidth-(innerWidth<=1240?110:150)-70;r.style.left=(done?tr.clientWidth-90:40+w*n/fs.length)+'px';r.style.transform='rotate('+(n*180)+'deg)'}
fs.forEach(x=>{x.addEventListener('input',()=>u());x.addEventListener('change',()=>u())});f.addEventListener('submit',()=>u(true));
const an=document.getElementById('anon');an.onclick=()=>{an.classList.toggle('on');document.querySelectorAll('.opt').forEach(o=>o.textContent=an.classList.contains('on')?'(hidden)':'(optional)')}})();
/* news filter */
document.querySelectorAll('.chip2').forEach(c=>c.onclick=()=>{document.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===c));const k=c.dataset.k;document.querySelectorAll('#v-news .nrow').forEach(r=>r.classList.toggle('hide',k!=='all'&&!r.querySelector('.tg.'+k)&&!r.querySelector('.tg.all')))});
/* router */
const R={home:'v-a',tra:'v-tra',dmt:'v-dmt',tum:'v-tum',roadmap:'v-roadmap',stats:'v-stats',commission:'v-commission',news:'v-news',submit:'v-submit'};
function route(){const h=(location.hash||'#home').slice(1);if(!R[h])return;document.querySelectorAll('.var').forEach(v=>v.classList.toggle('on',v.id===R[h]));document.querySelectorAll('[data-r]').forEach(a=>a.classList.toggle('on',a.dataset.r===h));scrollTo(0,0);tc();if(h==='stats')_st();if(h==='roadmap')_rd()}
addEventListener('hashchange',route);route();
'''
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Trampoline Athletes' Commission</title>
<meta name="claude:search" content="Clickable website prototype for an athletes' commission in trampoline, double mini-trampoline and tumbling. A blue trampoline-bed landing that bounces, a competition floor that opens a page for each apparatus, a themed roadmap on a tumbling track, statistics charts switched with a steel spring, the commission members and how proposals travel, a proposal form and news.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{FCSS}{TCSS}{ACSS}{SCSS}</style></head><body>
{HEADER}<main>{home}{apps}{ROAD}{STATS}{COM}{SUB}{NEWS}</main>
<footer><div class="fin"><div><b>Trampoline Athletes' Commission</b><br>An independent project by the athletes, for the athletes.<br><a class="flink" href="#why">Why we built this</a></div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Prototype · content to be confirmed</div></div></footer>
<nav class="mnav">{mob}</nav>
<script>{JS}</script></body></html>'''
os.makedirs(paths.WORK+'site2',exist_ok=True); open(paths.WORK+'site2/index.html','w').write(html); print('site',len(html))
