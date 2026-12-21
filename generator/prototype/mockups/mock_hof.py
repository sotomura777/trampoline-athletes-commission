# Hall of Fame: three visual options (A wall on springs, B track of time, C banners in the rafters)
# Reuses the approved site shell (header, Blend page hero, styles) from prototype/site.py
import paths
import io, contextlib, os
S={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(paths.PROTO+'site.py').read(),S)
CSS=S['CSS']+S['FCSS']+S['TCSS']+S['ACSS']+S['SCSS']; phero=S['phero']; LOGO=S['LOGO']; HINT=S['HINT']; DUO=S['H']['DUO']
NAV=[('home','Home'),('roadmap','Vision & Roadmap'),('stats','Statistics'),('tra','TRA'),('dmt','DMT'),('tum','TUM'),('hof','Hall of Fame'),('commission','Commission'),('news','News')]
navl=''.join(f'<a href="#" class="{"on" if k=="hof" else ""}">{t}</a>' for k,t in NAV)
HEADER=f'''<header class="top clear"><div class="top-in"><a class="brand" href="#"><span class="mark">{LOGO}</span><span class="bname">Athletes' Commission<small>Trampoline · DMT · Tumbling</small></span></a>
<nav class="nav hfnav">{navl}</nav><a class="btn red cta" href="#">Submit a proposal</a></div></header>'''
APN={'tra':'Trampoline','dmt':'Double mini-trampoline','tum':'Tumbling'}
# placeholders only: names, countries, titles and years are decided later by the commission
IND=[('tra','1960s'),('tum','1970s'),('tra','1970s'),('dmt','1980s'),('tum','1980s'),('tra','1990s'),('dmt','1990s'),('tum','2000s'),('tra','2000s'),('dmt','2010s'),('tum','2010s'),('dmt','2020s')]
DEC=['1960s','1970s','1980s','1990s','2000s','2010s','2020s']

def bg(k):
    if k=='tra': return '<i class="b-pad"></i><i class="b-mesh meshsoft"></i><i class="b-r1 redline"></i><i class="b-r2 redline"></i>'
    if k=='dmt': return '<i class="b-mat"></i><i class="b-zone"></i><i class="b-bed meshsoft"></i>'
    return '<i class="b-mats"></i><i class="b-track"></i>'
def portrait(k): return f'<span class="hfp {k}">{bg(k)}<span class="hfd" role="img" aria-label="Athlete photo"></span></span>'
def vspring(h=44,n=7):
    s=(h-12)/n; pts=' '.join(f'{2 if i%2==0 else 12},{6+s*i:.1f}' for i in range(n+1))
    return f'<svg class="vsp" viewBox="0 0 14 {h}" preserveAspectRatio="none" aria-hidden="true"><path d="M7 0V6" stroke="#8b92a3" stroke-width="2.4" fill="none"/><polyline points="{pts}" fill="none" stroke="#3d4350" stroke-width="3.4" stroke-linejoin="round"/><polyline points="{pts}" fill="none" stroke="#dfe3ec" stroke-width="1.6" stroke-linejoin="round"/><path d="M7 {h-6}V{h}" stroke="#8b92a3" stroke-width="2.4" fill="none"/></svg>'
def data(i,k,era): return f'data-i="{i}" data-k="{k}" data-app="{APN[k]}" data-era="{era}"'
def panel(extra=''):
    return f'''<aside class="hfpanel {extra}"><div class="hfp-top">{portrait('tra')}<div><span class="tg tra pk">TRA</span><h3 class="pname">Athlete name</h3><div class="pmeta"><span class="papp">Trampoline</span> · <span class="pera">1960s</span> · Country</div></div></div>
<dl class="hfdl"><div><dt>European titles</dt><dd>to be added</dd></div><div><dt>World titles</dt><dd>to be added</dd></div><div><dt>Signature skill</dt><dd>to be added</dd></div><div><dt>Inducted</dt><dd>Class of 2027</dd></div></dl>
<p class="pstory">The story of this athlete, and why the commission chose them, goes here.</p></aside>'''
filt=lambda:''.join(f'<button class="chip2{" on" if k=="all" else ""}" data-k="{k}"><i class="c{k}"></i>{n}</button>' for k,n in [('all','All'),('tra','Trampoline'),('dmt','Double mini'),('tum','Tumbling')])
HERO=lambda pre:phero(pre,'Hall of Fame','The athletes who<br>raised the bar','The gymnasts who shaped trampoline, double mini-trampoline and tumbling in Europe. Chosen by the athletes, for the athletes.')
CRIT='''<section class="block"><div class="empty"><div class="trackstrip"></div><div><b>How an athlete enters the Hall of Fame</b><span>The criteria and the first class are being defined by the commission. You can already suggest a name.</span></div><a class="btn ghost" href="#">Nominate an athlete</a></div>
<div class="disclaim"><i></i>Prototype: names, photos and titles are placeholders until the commission confirms them.</div></section>'''

# ---- A: wall of frames hanging on springs
cardsA=''.join(f'''<button class="hang{" on" if i==0 else ""}" {data(i,k,era)}><span class="sprs">{vspring()}{vspring()}</span><span class="frame">{portrait(k)}<span class="fplate"><b>Athlete name</b><small><span class="tg {k}">{k.upper()}</span>{era} · Country</small></span></span></button>''' for i,(k,era) in enumerate(IND))
A=f'''<div class="var on" id="v-a" data-hf>{HERO('ha')}<div class="wrap"><section class="block" style="padding-top:44px">
<div class="sh"><div><div class="kick">Option A · The wall</div><h2 style="margin-top:8px">Every legend hangs on the springs</h2></div>{HINT("Pick a frame to read the story")}</div>
<div class="filt">{filt()}</div><div class="wallgrid"><div class="wall">{cardsA}</div>{panel('sticky')}</div></section>{CRIT}</div></div>'''

# ---- B: track of time
W=340
standB=''.join(f'''<button class="hfstand{" on" if i==0 else ""}{" up" if i%2 else ""}" {data(i,k,era)} style="left:{150+DEC.index(era)*W+(40 if i%2==0 else 190):.0f}px">{portrait(k)}<b>Athlete name</b><small><span class="tg {k}">{k.upper()}</span>Country</small><i class="hfstem"></i></button>''' for i,(k,era) in enumerate(IND))
decs=''.join(f'<span class="hfdec" style="left:{150+j*W}px">{d}</span>' for j,d in enumerate(DEC))
B=f'''<div class="var" id="v-b" data-hf>{HERO('hb')}<div class="wrap"><section class="block" style="padding-top:44px">
<div class="sh"><div><div class="kick">Option B · The track of time</div><h2 style="margin-top:8px">Run down the track, decade by decade</h2></div><div class="tarr"><button class="ta2" data-d="-1" aria-label="Earlier">←</button><button class="ta2" data-d="1" aria-label="Later">→</button></div></div></section></div>
<div class="hfscroll"><div class="hflane" style="width:{300+len(DEC)*W}px">{standB}<div class="hftrack"><i class="cl"></i><i class="l1"></i><i class="l2"></i><i class="seams"></i>{decs}</div><div class="hfmat"><i></i></div></div></div>
<div class="wrap"><section class="block" style="padding-top:26px">{HINT("Drag the track, then pick an athlete")}{panel('wide')}</section>{CRIT}</div></div>'''

# ---- C: banners hanging from the rafters
def banner(i,k,era): return f'''<button class="ban {k}{" on" if i==0 else ""}" {data(i,k,era)}><i class="rope"></i><i class="rope r"></i><span class="cloth"><span class="bhead">{APN[k].split()[0] if k!='dmt' else 'Double mini'}</span>{portrait(k)}<span class="bname2">Athlete name</span><span class="bmeta">Country · {era}</span><span class="bib">Class of<b>2027</b></span></span></button>'''
bansC=''.join(banner(i,k,era) for i,(k,era) in enumerate(IND))
C=f'''<div class="var" id="v-c" data-hf>{HERO('hc')}<div class="wrap"><section class="block" style="padding-top:44px">
<div class="sh"><div><div class="kick">Option C · The rafters</div><h2 style="margin-top:8px">Their banners hang over the arena</h2></div>{HINT("Pick a banner to lower it")}</div>
<div class="filt">{filt()}</div><div class="hall"><div class="truss"></div><div class="lights"></div><div class="bans">{bansC}</div><div class="hfloor"><i class="b-pad pad"></i><i class="meshsoft"></i><i class="redline"></i></div></div>
{panel('wide')}</section>{CRIT}</div></div>'''

HCSS=r'''
.hfnav a{padding:8px 11px;font-size:16px}
.vsw{position:fixed;right:18px;top:92px;z-index:70;display:flex;gap:4px;background:#000f3c;padding:5px;border-radius:14px;box-shadow:0 14px 30px -14px rgba(0,15,60,.8)}
.vsw button{border:0;background:transparent;color:#aab6e0;font:800 16px 'Barlow Condensed';letter-spacing:.06em;text-transform:uppercase;padding:8px 14px;border-radius:10px;cursor:pointer}
.vsw button.on{background:#fff;color:#000f3c}
[data-hf] .hint{color:#0f23a0;background:#fff;border-color:#dbe2f5;margin:0}
.chip2 .call{background:linear-gradient(90deg,#1f4fd8 33%,#000f3c 33% 66%,#d81e3a 66%)}.chip2 .ctra{background:#1f4fd8}.chip2 .cdmt{background:#000f3c}.chip2 .ctum{background:#d81e3a}
/* portrait on the apparatus */
.hfp{position:relative;display:block;overflow:hidden;border-radius:6px;background:#dfe6f6}
.hfp>i{position:absolute;display:block}
.hfp .b-pad{inset:0;background:linear-gradient(180deg,#2c5cf0,#1a44c6)}
.hfp .b-mesh{inset:9px;border-radius:3px}
.hfp .b-r1,.hfp .b-r2{left:9px;right:9px;height:3px}.hfp .b-r1{top:26%}.hfp .b-r2{top:62%}
.hfp .b-mat{inset:0;background:linear-gradient(180deg,#2c5cf0,#1a44c6)}
.hfp .b-zone{left:16%;right:16%;top:34%;bottom:-6%;border:3px solid #fff;box-shadow:inset 0 0 0 3px #d81e3a}
.hfp .b-bed{left:30%;right:30%;top:0;height:22%;border-radius:0 0 3px 3px}
.hfp .b-mats{inset:0;background:linear-gradient(180deg,#2c5cf0,#1a44c6)}
.hfp .b-track{left:18%;right:18%;top:0;bottom:0;background:linear-gradient(90deg,transparent 46%,#fff 46% 54%,transparent 54%),repeating-linear-gradient(0deg,transparent 0 30px,rgba(90,0,20,.22) 30px 31px),linear-gradient(90deg,#c4182f,#e0263f 50%,#c4182f)}
.hfd{position:absolute;left:50%;bottom:-6%;width:86%;aspect-ratio:330/453;transform:translateX(-50%);background:url(DUOURL) center bottom/100% auto no-repeat;filter:drop-shadow(0 6px 8px rgba(0,15,60,.35))}
/* detail panel */
.hfpanel{background:#000f3c;color:#fff;border-radius:26px;padding:26px;box-shadow:0 26px 50px -30px rgba(0,15,60,.8)}
.hfpanel.sticky{position:sticky;top:96px;align-self:start}
.hfp-top{display:flex;gap:18px;align-items:center}
.hfp-top .hfp{width:104px;height:128px;flex:none;border-radius:14px}
.pname{font-size:40px;margin:10px 0 6px;color:#fff}
.pmeta{font-size:13px;color:#aab6e0;font-weight:600}
.hfdl{margin:22px 0 0;display:grid;gap:0}
.hfdl div{display:flex;justify-content:space-between;gap:16px;padding:12px 0;border-top:1px solid rgba(255,255,255,.14)}
.hfdl dt{font:800 15px 'Barlow Condensed';letter-spacing:.1em;text-transform:uppercase;color:#9fb2ff}
.hfdl dd{margin:0;font-size:14px;font-weight:600;color:#fff;text-align:right}
.pstory{margin:14px 0 0;font-size:14px;line-height:1.55;color:#c9d2ef;border-top:1px solid rgba(255,255,255,.14);padding-top:14px}
.hfpanel.wide{margin-top:22px;display:grid;grid-template-columns:1.1fr 1.2fr 1fr;gap:34px;align-items:center}
.hfpanel.wide .hfdl{margin:0}.hfpanel.wide .hfdl div:first-child{border-top:0}
.hfpanel.wide .pstory{border-top:0;border-left:1px solid rgba(255,255,255,.14);padding:0 0 0 30px;margin:0}
/* A wall */
.wallgrid{display:grid;grid-template-columns:1fr 380px;gap:34px}
.wall{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:30px 22px}
.hang{position:relative;border:0;background:none;padding:10px 0 0;font:inherit;color:inherit;cursor:pointer;text-align:left;display:block}
.hang:before{content:"";position:absolute;left:-11px;right:-11px;top:4px;height:9px;border-radius:5px;background:linear-gradient(180deg,#f4f6fa,#aab1c0 45%,#6d7484 80%,#8f96a6);box-shadow:0 3px 5px -2px rgba(0,15,60,.45)}
.sprs{display:flex;justify-content:space-between;padding:0 22%;height:44px;transition:height .35s cubic-bezier(.3,1.6,.5,1)}
.vsp{width:17px;height:100%;display:block;position:relative}
.frame{display:block;background:#fff;border-radius:16px;padding:9px;box-shadow:0 22px 34px -22px rgba(0,15,60,.6),0 0 0 1px rgba(0,15,60,.06);transition:box-shadow .25s}
.frame .hfp{aspect-ratio:4/4.6;border-radius:10px}
.fplate{display:block;padding:11px 5px 5px}
.fplate b{display:block;font:700 23px/1 'Barlow Condensed';color:#000f3c}
.fplate small{display:flex;align-items:center;gap:7px;margin-top:6px;font-size:12px;font-weight:600;color:#5a6490}
.fplate .tg{font-size:10px;padding:3px 6px}
.hang:hover .sprs{height:56px}
.hang.on .sprs{height:60px}
.hang.on .frame{box-shadow:0 26px 40px -20px rgba(230,0,70,.55),0 0 0 3px #e60046}
.hang.hide,.ban.hide{display:none}
/* B track */
.tarr{display:flex;gap:8px}.ta2{width:48px;height:48px;border-radius:14px;border:0;background:#000f3c;color:#fff;font-size:20px;cursor:pointer}
.hfscroll{overflow-x:auto;overflow-y:hidden;cursor:grab;scrollbar-width:none;background:linear-gradient(180deg,#eef2fb 0,#dfe6f6 100%)}
.hfscroll::-webkit-scrollbar{display:none}
.hflane{position:relative;height:560px}
.hftrack{position:absolute;left:0;right:150px;bottom:60px;height:104px;background:#d81e3a;box-shadow:inset 0 7px 0 #a8142c,inset 0 -7px 0 #a8142c,0 20px 30px -18px rgba(0,15,60,.55)}
.hftrack>i{position:absolute;left:0;right:0}
.hftrack .cl{top:calc(50% - 3px);height:6px;background:#fff}.hftrack .l1{top:20px;height:2px;background:rgba(255,255,255,.7)}.hftrack .l2{bottom:20px;height:2px;background:rgba(255,255,255,.7)}
.hftrack .seams{top:0;bottom:0;background:repeating-linear-gradient(90deg,transparent 0 168px,rgba(0,0,0,.12) 168px 170px)}
.hfdec{position:absolute;top:50%;transform:translateY(-50%);font:italic 900 58px/1 'Barlow Condensed';color:#fff;background:#d81e3a;padding:0 12px;letter-spacing:.01em}
.hfmat{position:absolute;right:0;bottom:46px;width:150px;height:132px;border-radius:0 14px 14px 0;background:linear-gradient(180deg,#2c5cf0,#1a44c6);box-shadow:0 20px 30px -18px rgba(0,15,60,.55)}
.hfmat i{position:absolute;inset:22px 26px;border:3px solid #fff}
.hfstand{position:absolute;bottom:164px;width:132px;border:0;background:none;padding:0 0 46px;font:inherit;cursor:pointer;text-align:center;color:#000f3c;transition:transform .25s}
.hfstand.up{padding-bottom:190px}
.hfstand .hfp{width:132px;height:150px;border-radius:16px;box-shadow:0 18px 30px -18px rgba(0,15,60,.6),0 0 0 5px #fff}
.hfstand b{display:block;font:700 22px/1 'Barlow Condensed';margin-top:13px}
.hfstand small{display:flex;justify-content:center;align-items:center;gap:6px;font-size:11px;font-weight:600;color:#5a6490;margin-top:5px}
.hfstand small .tg{font-size:9px;padding:2px 5px}
.hfstem{position:absolute;left:50%;bottom:0;width:2px;height:38px;background:#000f3c;transform:translateX(-50%)}
.hfstand.up .hfstem{height:182px}
.hfstem:after{content:"";position:absolute;left:50%;bottom:-6px;width:12px;height:12px;border-radius:50%;background:#fff;border:3px solid #000f3c;transform:translateX(-50%)}
.hfstand:hover{transform:translateY(-5px)}
.hfstand.on .hfp{box-shadow:0 22px 34px -18px rgba(230,0,70,.6),0 0 0 5px #e60046}
/* C rafters */
.hall{position:relative;border-radius:30px;overflow:hidden;height:640px;background:radial-gradient(120% 90% at 50% 0,#2a4fe0 0,#0f23a0 55%,#000f3c 100%)}
.truss{position:absolute;left:0;right:0;top:26px;height:44px;background:linear-gradient(180deg,#eef1f6 0 6px,transparent 6px 38px,#c9ced9 38px 44px),repeating-linear-gradient(58deg,transparent 0 24px,#aab1c0 24px 28px,transparent 28px 52px),repeating-linear-gradient(-58deg,transparent 0 24px,#8f96a6 24px 28px,transparent 28px 52px);opacity:.95;box-shadow:0 14px 22px -10px rgba(0,5,30,.7)}
.lights{position:absolute;inset:0;background:radial-gradient(40% 55% at 20% 0,rgba(255,255,255,.16),transparent 70%),radial-gradient(40% 55% at 80% 0,rgba(255,255,255,.16),transparent 70%);pointer-events:none}
.bans{position:absolute;left:0;right:0;top:70px;bottom:92px;display:flex;gap:20px;padding:0 34px;overflow-x:auto;scrollbar-width:none}
.bans::-webkit-scrollbar{display:none}
.ban{position:relative;flex:none;width:170px;border:0;background:none;padding:34px 0 0;font:inherit;cursor:pointer;transform-origin:50% 0;transition:transform .5s cubic-bezier(.3,1.5,.5,1);align-self:flex-start}
.rope{position:absolute;top:0;left:22%;width:2px;height:36px;background:#dfe3ec}.rope.r{left:auto;right:22%}
.cloth{display:block;background:#fff;padding:0 12px 46px;clip-path:polygon(0 0,100% 0,100% 100%,50% calc(100% - 30px),0 100%);text-align:center;color:#000f3c}
.bhead{display:block;margin:0 -12px 12px;padding:9px 0 8px;font:italic 900 17px/1 'Barlow Condensed';letter-spacing:.1em;text-transform:uppercase;color:#fff;background:#1f4fd8}
.ban.dmt .bhead{background:#000f3c}.ban.tum .bhead{background:#d81e3a}
.cloth .hfp{height:150px;border-radius:8px}
.bname2{display:block;font:700 23px/1 'Barlow Condensed';margin-top:12px}
.bmeta{display:block;font-size:11px;font-weight:600;color:#5a6490;margin-top:5px}
.bib{display:block;margin:12px auto 0;width:96px;border:2px solid #000f3c;border-radius:6px;padding:6px 0 4px;font:800 10px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase}
.bib b{display:block;font:900 30px/1 'Barlow Condensed';letter-spacing:.02em;color:#e60046}
.ban:hover{transform:rotate(2.2deg)}
.ban.on{transform:translateY(44px)}
.ban.on .rope{height:80px;top:-44px}
.ban.on .cloth{box-shadow:inset 0 0 0 4px #e60046}
.hfloor{position:absolute;left:0;right:0;bottom:0;height:70px}
.hfloor i{position:absolute;display:block}
.hfloor .pad{left:0;right:0;top:0;height:26px}.hfloor .meshsoft{left:0;right:0;top:26px!important;bottom:0!important;inset:26px 0 0 0!important}.hfloor .redline{left:0;right:0;top:50px;height:4px}
@media (max-width:1240px){.wallgrid{grid-template-columns:1fr}.wall{grid-template-columns:repeat(3,minmax(0,1fr))}.hfpanel.sticky{position:static}.hfpanel.wide{grid-template-columns:1fr;gap:18px}.hfpanel.wide .pstory{border-left:0;padding:14px 0 0;border-top:1px solid rgba(255,255,255,.14)}.hfpanel.wide .hfdl div:first-child{border-top:1px solid rgba(255,255,255,.14)}}
@media (max-width:680px){[data-hf] .empty{flex-direction:column;align-items:flex-start}[data-hf] .empty .btn{margin-left:0}.wall{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 14px}.sprs,.hang:hover .sprs{height:30px}.hang.on .sprs{height:40px}.fplate b{font-size:19px}.pname{font-size:32px}[data-hf] .sh{display:block}[data-hf] .sh .hint{margin-top:12px}.tarr{margin-top:12px}.vsw{top:auto;bottom:96px;right:12px}.hall{height:600px;border-radius:22px}.ban{width:150px}.bans{padding:0 18px;gap:14px}.hflane{height:520px}.hfdec{font-size:44px}}
'''.replace('DUOURL',DUO)
JS=r'''
if(/shot/.test(location.search))document.documentElement.classList.add('shot');
const T=document.querySelector('.top');function tc(){T.classList.toggle('clear',scrollY<40)}addEventListener('scroll',tc);tc();
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
/* option switcher */
const sw=[...document.querySelectorAll('.vsw button')];function show(v){document.querySelectorAll('.var').forEach(x=>x.classList.toggle('on',x.id==='v-'+v));sw.forEach(b=>b.classList.toggle('on',b.dataset.v===v));scrollTo(0,0);tc()}
sw.forEach(b=>b.onclick=()=>show(b.dataset.v));const q=/[?&]v=([abc])/.exec(location.search);if(q)show(q[1]);
/* pick an athlete, filter by apparatus */
document.querySelectorAll('[data-hf]').forEach(root=>{const items=[...root.querySelectorAll('[data-i]')],p=root.querySelector('.hfpanel');
function pick(el){items.forEach(x=>x.classList.toggle('on',x===el));const k=el.dataset.k;p.querySelector('.pk').className='tg pk '+k;p.querySelector('.pk').textContent=k.toUpperCase();p.querySelector('.papp').textContent=el.dataset.app;p.querySelector('.pera').textContent=el.dataset.era;
const ph=p.querySelector('.hfp');ph.outerHTML=el.querySelector('.hfp').outerHTML}
items.forEach(el=>el.addEventListener('click',()=>pick(el)));
root.querySelectorAll('.chip2').forEach(c=>c.onclick=()=>{root.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===c));const k=c.dataset.k;let first=null;items.forEach(el=>{const h=k!=='all'&&el.dataset.k!==k;el.classList.toggle('hide',h);if(!h&&!first)first=el});if(first)pick(first)})});
/* track: drag and arrows */
(function(){const s=document.querySelector('.hfscroll');if(!s)return;let d=false,x0=0,l0=0,moved=0;
s.addEventListener('pointerdown',e=>{d=true;x0=e.clientX;l0=s.scrollLeft;moved=0});addEventListener('pointermove',e=>{if(!d)return;moved=Math.abs(e.clientX-x0);s.scrollLeft=l0-(e.clientX-x0)});addEventListener('pointerup',()=>{d=false});
s.addEventListener('click',e=>{if(moved>6){e.stopPropagation();e.preventDefault()}},true);
document.querySelectorAll('.ta2').forEach(b=>b.onclick=()=>s.scrollBy({left:b.dataset.d*340,behavior:RM?'auto':'smooth'}));
const m=/[?&]x=(\d+)/.exec(location.search);if(m)s.scrollLeft=+m[1]})();
'''
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hall of Fame · three options</title>
<meta name="claude:search" content="Three visual options for a Hall of Fame page of an athletes' commission website in trampoline, double mini-trampoline and tumbling: a wall of portraits hanging on steel springs, a tumbling track of time by decade, and banners hanging from the arena rafters.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{HCSS}</style></head><body>
{HEADER}<div class="vsw" role="tablist" aria-label="Options"><button class="on" data-v="a">A · Wall</button><button data-v="b">B · Track</button><button data-v="c">C · Rafters</button></div>
<main>{A}{B}{C}</main>
<footer><div class="fin"><div><b>Trampoline Athletes' Commission</b><br>An independent project by the athletes, for the athletes.</div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Prototype · content to be confirmed</div></div></footer>
<script>{JS}</script></body></html>'''
os.makedirs(paths.WORK+'hof',exist_ok=True); open(paths.WORK+'hof/index.html','w').write(html); print('hof',len(html))
