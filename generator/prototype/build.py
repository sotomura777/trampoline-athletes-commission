import paths
import re, base64, os, sys
P=paths.INPUTS+'directions/'+'IconsFinal.dc.html'
src=open(P).read()
css_kit=re.search(r'<style>(.*?)</style>',src,re.S).group(1)
css_kit=re.sub(r'body\{[^}]*\}','',css_kit)
icons={}
for m in re.finditer(r'<svg role="img" aria-label="([^"]+)".*?</svg>',src,re.S):
    icons.setdefault(m.group(1),m.group(0))
def icon(name,size=34):
    s=icons[name]
    s=re.sub(r'width="\d+" height="\d+"',f'width="{size}" height="{size}"',s,1)
    return s
def b64(p,mime): return f'data:{mime};base64,'+base64.b64encode(open(p,'rb').read()).decode()
DUO=b64(paths.INPUTS+'images/'+'duo.webp','image/webp'); TUM=b64(paths.INPUTS+'images/'+'tum.jpg','image/jpeg')
LOGO='<svg viewBox="0 0 120 120" width="32" height="32" style="transform:skewX(10deg)"><path d="M27 90 A44 44 0 1 1 93 90" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round"/><circle cx="60" cy="40" r="11" fill="#fff"/><path d="M31 96 H89" stroke="#fff" stroke-width="11" stroke-linecap="round"/></svg>'
# --- Blend hero (approved landing)
_b=open(paths.INPUTS+'directions/'+'Blend.dc.html').read()
_svg=re.search(r'<svg aria-hidden="true" width="1440" height="640".*?</svg>',_b,re.S).group(0)
_sp=''.join(f'<ellipse cx="{x}" cy="551" rx="7" ry="5" fill="none" stroke="url(#steelX)" stroke-width="2.6"></ellipse><rect x="{x-8}" y="555" width="16" height="56" rx="6" fill="url(#steelX)"></rect><rect x="{x-8}" y="555" width="16" height="56" rx="6" fill="url(#coilV)"></rect>' for x in range(14,1440,40))
_svg=re.sub(r'<sc-for.*?</sc-for>',_sp,_svg,flags=re.S)
HERO_SVG=_svg.replace('width="1440" height="640"','class="hsvg" preserveAspectRatio="xMidYMax slice"',1)
# --- DMT 3D world from gen6
ns={}; sys.argv=['gen6.py','58','-32','0.9','0px','-10px']
exec(open(paths.INPUTS+'cards/'+'gen6.py').read(),ns)
DMT_WORLD=ns['world']
# --- charts
nm={}; exec(open(paths.INPUTS+'charts/'+'mk.py').read(),nm)
ns2={}; exec(open(paths.INPUTS+'charts/'+'sc.py').read(),ns2)
EV=[nm['c1'],nm['c2']]; SC=ns2['cards']
chart_css=re.search(r'<style>(.*?)</style>',open(paths.WORK+'ev.html').read(),re.S).group(1).replace('{{','{').replace('}}','}')
chart_css=re.sub(r'body\{[^}]*\}|\.wrap\{[^}]*\}|\.h\{[^}]*\}|\.k\{[^}]*\}|\.row\{[^}]*\}','',chart_css)
chart_css=chart_css.replace('.card{','.chart .card{')
FLAG='<svg width="22" height="15" viewBox="0 0 22 15"><rect width="9" height="15" fill="#046a38"/><rect x="9" width="13" height="15" fill="#da291c"/><circle cx="9" cy="7.5" r="3" fill="#ffe900"/></svg>'
SIL='<svg class="sil" viewBox="0 0 200 240"><defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a4a86"/><stop offset="1" stop-color="#0b1a4f"/></linearGradient></defs><circle cx="100" cy="78" r="42" fill="url(#sg)"/><path d="M18 240 C22 160 58 132 100 132 C142 132 178 160 182 240Z" fill="url(#sg)"/></svg>'
def bg(app):
    if app=='TRA':
        return ('<div class="pad" style="position:absolute;inset:0"></div><div class="tab" style="left:16%;width:14%"></div><div class="tab" style="right:16%;width:14%"></div>'
                '<div class="meshsoft" style="position:absolute;inset:20px;border-radius:4px"></div>'
                '<div class="redline" style="position:absolute;left:20px;right:20px;top:86px;height:4px"></div>'
                '<div class="redline" style="position:absolute;left:20px;right:20px;bottom:118px;height:4px"></div>')
    if app=='TUM': return f'<div style="position:absolute;inset:0;background:url({TUM}) 0 0/100% 100%"></div>'
    return DMT_WORLD
APPN={'TRA':'Trampoline','DMT':'Double mini-trampoline','TUM':'Tumbling'}
def member(app,photo=True,name='Member name'):
    ph=('<div class="duo" role="img" aria-label="Member photo"></div>' if photo
        else '<div style="position:absolute;left:50%;bottom:-10px;width:250px;transform:translateX(-50%);opacity:.92;filter:drop-shadow(0 8px 10px rgba(0,15,60,.35))">'+SIL+'</div>')
    return (f'<article class="mcard"><div class="mc-in">{bg(app)}<div class="mc-ph">{ph}</div>'
            f'<div class="plate"><div><div class="pn">{name}</div><div class="pd">{APPN[app]}</div></div><div class="pf">{FLAG}POR</div></div></div></article>')
MEMBERS=''.join([member(a,True) for a in ['TRA','TRA','DMT','DMT','TUM','TUM']])
def tile(name,size=30,cls=''):
    return (f'<span class="itile {cls}"><span class="tab" style="left:16%;width:14%"></span><span class="tab" style="right:16%;width:14%"></span>'
            f'<span class="meshsoft" style="position:absolute;inset:5px;border-radius:2px"></span><span class="ic">{icon(name,size)}</span></span>')
NAV=[('home','Home','Home'),('roadmap','Vision & Roadmap','Proposals'),('stats','Statistics','Statistics'),('history','History','Results'),('commission','The Commission','Commission'),('news','News','Calendar')]
navlinks=''.join(f'<a href="#{k}" data-r="{k}">{t}</a>' for k,t,ic in NAV)
mobnav=''.join(f'<a href="#{k}" data-r="{k}"><span class="mi">{icon(ic,26)}</span><span>{t.split(" ")[0] if k!="commission" else "Commission"}</span></a>' for k,t,ic in NAV)
news=[('Featured','Headline of the latest news story goes here','A short summary of the story, one or two lines long, so athletes know what it is about before opening it.','TRA'),
      ('News','Second news headline','Short summary line.','DMT'),('News','Third news headline','Short summary line.','TUM'),('News','Fourth news headline','Short summary line.','TRA'),('News','Fifth news headline','Short summary line.','ALL')]
NIMG={'TRA':'','DMT':'background:linear-gradient(180deg,#2c5cf0,#1a44c6)','TUM':f'background:url({TUM}) center/cover','ALL':''}
NOVER={'TRA':'<div class="pad" style="position:absolute;inset:0"></div><div class="meshsoft" style="position:absolute;inset:14px"></div><div class="redline" style="position:absolute;left:14px;right:14px;top:40%;height:4px"></div>','DMT':'<div class="meshsoft" style="position:absolute;left:30%;right:30%;top:0;bottom:30px"></div><div class="redline" style="position:absolute;left:30%;right:30%;top:45%;height:4px"></div>','TUM':'','ALL':''}
def tag(a): return {'TRA':'<span class="tg tra">TRA</span>','DMT':'<span class="tg dmt">DMT</span>','TUM':'<span class="tg tum">TUM</span>','ALL':'<span class="tg all">All</span>'}[a]
def newsrow(n,d): return f'<a class="nrow" href="#news"><span class="nd">{d}</span>{tag(n[3])}<span class="nt">{n[1]}</span><span class="ns">{n[2]}</span><span class="arr">→</span></a>'
dates=['Date','Date','Date','Date','Date']
home_news=''.join(f'<a class="ncard" href="#news"><div class="nimg" style="{NIMG[n[3]]}">{NOVER[n[3]]}</div><div class="nb">{tag(n[3])}<div class="nt2">{n[1]}</div><div class="nd2">Date · placeholder</div></div></a>' for n in news[:3])
themes=[('Visibility & media','How trampoline, double mini and tumbling reach more people: broadcast, social media and event experience.','Ideas'),
        ('Competitions','Formats, calendar and rules that make competitions fairer and better for athletes.','Results'),
        ('Athletes','Wellbeing, safety, careers and the athlete voice inside the federation.','Commission')]
theme_html=''.join(f'''<section class="theme"><div class="th-h">{tile(ic,34,'big')}<div><div class="kick">Theme {i+1}</div><h3>{t}</h3><p>{d}</p></div></div>
<div class="empty"><div class="trackstrip"></div><div><b>Proposals coming soon</b><span>The commission is preparing its first data-based proposals for this theme.</span></div><a class="btn ghost" href="#submit">Suggest one</a></div></section>''' for i,(t,d,ic) in enumerate(themes))
def hist(app,title,intro):
    ms=''.join(f'<li><span class="yr">Year</span><span class="dot"></span><div><b>Milestone title</b><span>Short description of the milestone, record or historic moment.</span></div></li>' for _ in range(4))
    refs=''.join(f'<div class="ref"><div class="rph">{SIL}</div><b>Reference athlete</b><span>Country · main titles</span></div>' for _ in range(4))
    return f'''<section class="hsec" id="h-{app}"><div class="hhead"><div class="happ {app.lower()}">{app}</div><div><h3>{title}</h3><p>{intro}</p></div></div>
<div class="hgrid"><div><div class="kick">Milestones & records</div><ul class="tl">{ms}</ul></div><div><div class="kick">Reference athletes</div><div class="refs">{refs}</div></div></div></section>'''
HIST=hist('TRA','Trampoline','From the first frames to the Olympic Games.')+hist('DMT','Double mini-trampoline','Run-up, mount, spotting bed and landing.')+hist('TUM','Tumbling','Speed and power down the red track.')
flow=[('Athletes','Every European trampoline, DMT and tumbling athlete can raise an idea or a concern.','Ideas'),
      ("Athletes' Commission",'Six athletes, two per apparatus, collect the input, check it against data and turn it into proposals.','Commission'),
      ('Trampoline Committee','The technical committee receives the proposals and discusses them with the commission.','Proposals'),
      ('Executive Committee','The federation\'s executive committee takes the final decision.','Results')]
flow_html=''.join(f'<div class="fstep">{tile(ic,30,"big")}<div class="fn">Step {i+1}</div><h4>{t}</h4><p>{d}</p></div>'+('<div class="farr"><svg width="54" height="20" viewBox="0 0 54 20"><path d="M2 10 H46" stroke="#e60046" stroke-width="2.5" stroke-dasharray="2 5" stroke-linecap="round"/><path d="M42 4 L50 10 L42 16" fill="none" stroke="#e60046" stroke-width="2.5" stroke-linecap="round"/></svg></div>' if i<3 else '') for i,(t,d,ic) in enumerate(flow))
CSS=css_kit+chart_css+r'''
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:'Inter Tight',system-ui,sans-serif;color:#000f3c;background:#eef2fb;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.c,h1,h2,h3,h4{font-family:'Barlow Condensed',sans-serif;font-weight:700;letter-spacing:-.005em;margin:0;line-height:1}
.top{position:sticky;top:0;z-index:50;height:76px;background:rgba(15,35,160,.82);backdrop-filter:blur(18px) saturate(1.4);-webkit-backdrop-filter:blur(18px) saturate(1.4);color:#fff;transition:background .3s}
.top.clear{background:transparent;backdrop-filter:none;-webkit-backdrop-filter:none}
.top-in{max-width:1400px;margin:0 auto;display:flex;align-items:center;gap:22px;padding:14px 64px;height:76px}
.brand{display:flex;align-items:center;gap:12px;margin-right:auto}
.mark{width:46px;height:46px;background:#e60046;display:grid;place-items:center;transform:skewX(-10deg);border-radius:3px}
.bname{font-family:'Barlow Condensed';font-weight:900;font-style:italic;text-transform:uppercase;letter-spacing:.02em;font-size:24px;line-height:.95;white-space:nowrap}
.bname small{display:block;font-family:'Inter Tight';font-style:normal;font-size:10.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#9fb2ff;margin-top:3px}
.nav{display:flex;gap:2px;padding:6px;border-radius:14px;background:linear-gradient(150deg,rgba(255,255,255,.22),rgba(255,255,255,.06));border:1px solid rgba(255,255,255,.35);box-shadow:inset 0 1px 0 rgba(255,255,255,.5)}
.nav a{padding:8px 14px;border-radius:9px;font-family:'Barlow Condensed';font-size:17px;font-weight:800;text-transform:uppercase;letter-spacing:.05em;white-space:nowrap;color:#fff;transition:background .2s,color .2s}
.nav a:hover{background:rgba(255,255,255,.14)}
.nav a.on{background:#fff;color:#0f23a0}
.itile{position:relative;display:inline-grid;place-items:center;width:34px;height:34px;border-radius:9px;overflow:hidden;flex:none}
.itile{background:linear-gradient(180deg,#2c5cf0,#1a44c6)}
.itile .tab{display:none}
.itile .ic{position:relative;z-index:2;display:grid;place-items:center}
.itile.big{width:68px;height:68px;border-radius:18px}
.itile.big .meshsoft{inset:8px!important}
.btn{display:inline-flex;align-items:center;gap:10px;padding:14px 22px;border-radius:14px;font-weight:700;font-size:15px;border:0;cursor:pointer;font-family:inherit;transition:transform .15s,box-shadow .2s}
.btn.red{background:#e60046;color:#fff;box-shadow:0 10px 24px -10px rgba(230,0,70,.7)}
.btn.navy{background:#000f3c;color:#fff}
.btn.light{background:#fff;color:#000f3c;box-shadow:0 8px 20px -12px rgba(0,15,60,.4)}
.btn.ghost{background:transparent;color:#1f4fd8;border:1.5px solid rgba(31,79,216,.35);padding:10px 16px;font-size:14px}
.btn:hover{transform:translateY(-1px)}
.cta{margin-left:8px}
main{min-height:70vh}
.page{display:none;animation:fade .35s ease}
.page.on{display:block}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.wrap{max-width:1280px;margin:0 auto;padding:0 28px}
.kick{font-size:12px;letter-spacing:.16em;text-transform:uppercase;font-weight:700;color:#1f4fd8}
.ph{padding:56px 0 26px}
.ph h1{font-size:68px;margin-top:10px}
.ph p{font-size:18px;color:#3b4570;max-width:640px;line-height:1.5;margin:14px 0 0}
section.block{padding:34px 0}
.sh{display:flex;align-items:end;justify-content:space-between;margin-bottom:20px}
.sh h2{font-size:42px}
.more{font-weight:700;color:#1f4fd8;font-size:14px}
/* hero (Blend) */
.lab{font-family:'Barlow Condensed',sans-serif;font-size:15px;letter-spacing:.14em;text-transform:uppercase;font-weight:800}
.gl{background:linear-gradient(150deg,rgba(255,255,255,.22),rgba(255,255,255,.06));backdrop-filter:blur(18px) saturate(170%);-webkit-backdrop-filter:blur(18px) saturate(170%);border:1px solid rgba(255,255,255,.35);box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 20px 50px rgba(0,8,40,.35)}
.glw{background:rgba(255,255,255,.94);border:1px solid #fff;box-shadow:inset 0 1px 0 #fff,0 14px 34px rgba(0,15,60,.14)}
.hero{position:relative;overflow:hidden;background:#0f23a0;height:700px;margin-top:-76px}
.hsvg{position:absolute;left:0;bottom:0;width:100%;height:100%}
.hero-in{position:relative;max-width:1400px;margin:0 auto;padding:128px 64px 0;display:grid;grid-template-columns:1fr 330px;gap:40px;align-items:start;color:#fff}
.htxt .lab{color:#9fb2ff}
.hero h1{margin:14px 0 0;font-size:82px;line-height:.86;font-weight:900;font-style:italic;text-transform:uppercase;color:#fff}
.hero h1 span{color:#ff3d73}
.hero p{margin:22px 0 28px;font-size:18px;line-height:1.55;color:#d7defc;max-width:520px}
.hero .btns{display:flex;gap:12px;flex-wrap:wrap}
.btn.glassb{background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.4);backdrop-filter:blur(10px)}
.hcard{border-radius:20px;padding:20px 22px;margin-top:70px}
.hc-t{font-size:20px;font-weight:700;line-height:1.3;margin-top:8px}
.hbar{height:8px;border-radius:4px;background:rgba(255,255,255,.18);margin-top:16px;overflow:hidden}.hbar div{width:50%;height:100%;background:#ff3d73}
.hsteps{display:flex;justify-content:space-between;font-size:12px;color:#c5d0ff;margin-top:6px;font-weight:600}
.hc-l{display:inline-block;margin-top:14px;font-weight:700;font-size:14px}
.tsearch{display:flex;height:96px;margin:0}
.trk{flex:1;position:relative;background:#d81e3a;box-shadow:inset 0 7px 0 #a8142c,inset 0 -7px 0 #a8142c;display:flex;align-items:center;padding:0 30px}
.trk i{position:absolute;left:0;right:0}
.trk .cl{top:calc(50% - 3px);height:6px;background:#fff}.trk .l1{top:20px;height:2px;background:rgba(255,255,255,.7)}.trk .l2{bottom:20px;height:2px;background:rgba(255,255,255,.7)}
.trk .seams{inset:0;background:repeating-linear-gradient(90deg,transparent 0 118px,rgba(0,0,0,.10) 118px 120px)}
.sbox{position:relative;display:flex;align-items:center;gap:12px;padding:14px 22px;border-radius:14px;width:min(440px,100%)}
.sbox input{border:0;outline:0;background:none;font:inherit;font-size:17px;color:#000f3c;width:100%}
.mat{width:230px;border:0;cursor:pointer;background:linear-gradient(180deg,#3a5cf0,#1a36c4);position:relative;display:flex;align-items:center;justify-content:center;color:#fff}
.mat:before{content:"";position:absolute;inset:14px 20px;border:3px solid #fff}
.mat span{position:relative;font-family:'Barlow Condensed';font-size:28px;font-weight:900;font-style:italic;text-transform:uppercase}
.glass{background:rgba(255,255,255,.72);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,.7);border-radius:26px;box-shadow:0 24px 60px -24px rgba(0,15,60,.45)}
.hero-panel{padding:26px}
.hero-panel .row3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:14px}
.stat{background:#fff;border-radius:16px;padding:14px}
.stat b{font-family:'Barlow Condensed';font-size:40px;display:block;line-height:1}
.stat span{font-size:12px;color:#5a6490;font-weight:600}
.stat.tra b{color:#1f4fd8}.stat.dmt b{color:#000f3c}.stat.tum b{color:#d81e3a}
/* member cards */
.members{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.mcard{position:relative}
.mc-in{position:relative;height:430px;border-radius:34px;overflow:hidden;box-shadow:0 22px 44px -24px rgba(0,15,60,.5);background:#dfe6f6;transition:transform .3s}
.mcard:hover .mc-in{transform:translateY(-4px)}
.mc-ph{position:absolute;left:20px;right:20px;top:20px;bottom:20px;overflow:hidden;border-radius:4px}
.sil{width:100%;display:block}
.duo{position:absolute;left:50%;bottom:-40px;width:330px;height:453px;transform:translateX(-50%);background:url(DUOURL) center bottom/100% auto no-repeat;filter:drop-shadow(0 8px 10px rgba(0,15,60,.35))}
.plate{position:absolute;left:34px;right:34px;bottom:34px;background:rgba(255,255,255,.95);border-radius:14px;padding:12px 16px;box-shadow:0 10px 24px -8px rgba(0,15,60,.35);display:flex;align-items:center;justify-content:space-between}
.pn{font-family:'Barlow Condensed';font-size:26px;font-weight:700;line-height:1}
.pd{font-size:12px;color:#3b4570;margin-top:3px;font-weight:500}
.pf{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:600;color:#3b4570}
/* news */
.ngrid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.ncard{background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 18px 40px -26px rgba(0,15,60,.5);transition:transform .25s}
.ncard:hover{transform:translateY(-3px)}
.nimg{height:170px;position:relative}
.nimg.tra{background:linear-gradient(rgba(255,255,255,.5),rgba(255,255,255,.5)),#b9c4e6}
.nimg.tra,.nimg.tum,.nimg.dmt,.nimg.all{background-size:cover}
.nb{padding:18px 20px 22px}
.nt2{font-family:'Barlow Condensed';font-size:26px;font-weight:700;line-height:1.05;margin-top:10px}
.nd2{font-size:13px;color:#5a6490;margin-top:8px}
.tg{display:inline-block;font-size:11px;font-weight:800;letter-spacing:.12em;padding:4px 8px;border-radius:6px;color:#fff}
.tg.tra{background:#1f4fd8}.tg.dmt{background:#000f3c}.tg.tum{background:#d81e3a}.tg.all{background:#e60046}
.feat{display:grid;grid-template-columns:1.25fr 1fr;border-radius:30px;overflow:hidden;background:#fff;box-shadow:0 24px 50px -28px rgba(0,15,60,.5)}
.feat .fimg{min-height:380px;position:relative}
.feat .fb{padding:44px}
.feat h2{font-size:52px;margin:14px 0}
.feat p{font-size:17px;line-height:1.55;color:#3b4570}
.nlist{margin-top:26px;background:#fff;border-radius:24px;overflow:hidden;box-shadow:0 18px 40px -30px rgba(0,15,60,.5)}
.nrow{display:grid;grid-template-columns:110px 64px 1fr 1.4fr 30px;align-items:center;gap:14px;padding:20px 26px;border-bottom:1px solid #eef1f8;transition:background .2s}
.nrow:hover{background:#f6f8fe}
.nrow:last-child{border-bottom:0}
.nd{font-size:13px;color:#5a6490;font-weight:600}.nt{font-weight:700}.ns{color:#5a6490;font-size:14px}.arr{color:#1f4fd8;font-weight:700}
/* roadmap */
.theme{background:#fff;border-radius:28px;padding:30px;margin-bottom:22px;box-shadow:0 18px 40px -30px rgba(0,15,60,.5)}
.th-h{display:flex;gap:22px;align-items:center}
.theme h3{font-size:40px;margin-top:6px}
.theme p{color:#3b4570;margin:8px 0 0;line-height:1.5;max-width:720px}
.empty{margin-top:24px;display:flex;align-items:center;gap:20px;padding:20px 22px;border-radius:18px;background:#f4f6fc;border:1.5px dashed rgba(31,79,216,.25)}
.empty b{display:block;font-size:16px}.empty span{font-size:14px;color:#5a6490}
.empty .btn{margin-left:auto}
.trackstrip{width:64px;height:44px;border-radius:8px;flex:none;background:linear-gradient(90deg,transparent 47%,#fff 47% 53%,transparent 53%),repeating-linear-gradient(0deg,transparent 0 10px,rgba(90,0,20,.25) 10px 11px),linear-gradient(#e0263f,#c4182f)}
/* stats */
.tabs{display:inline-flex;gap:4px;background:#fff;padding:6px;border-radius:14px;box-shadow:0 10px 24px -18px rgba(0,15,60,.5)}
.tabs button{border:0;background:transparent;font:inherit;font-weight:700;padding:10px 20px;border-radius:10px;cursor:pointer;color:#3b4570}
.tabs button.on{background:#000f3c;color:#fff}
.chart{display:none;flex-wrap:wrap;gap:24px;margin-top:22px}
.chart.on{display:flex}
.chart .card{flex:1 1 520px;min-width:0;padding:22px 20px 16px}.chart .card svg{width:100%;height:auto}
.legend{display:flex;gap:18px;font-size:14px;font-weight:600}.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:7px;vertical-align:-1px}
.disclaim{margin-top:18px;font-size:13px;color:#5a6490;display:flex;gap:10px;align-items:center}
.disclaim i{width:10px;height:10px;border-radius:50%;background:#e60046;display:inline-block}
/* history */
.hnav{display:flex;gap:10px;margin:4px 0 26px}
.hnav a{padding:10px 18px;border-radius:12px;background:#fff;font-weight:700;box-shadow:0 10px 24px -18px rgba(0,15,60,.5)}
.hsec{background:#fff;border-radius:28px;padding:32px;margin-bottom:24px;box-shadow:0 18px 40px -30px rgba(0,15,60,.5);scroll-margin-top:90px}
.hhead{display:flex;gap:20px;align-items:center}
.happ{width:84px;height:84px;border-radius:20px;display:grid;place-items:center;color:#fff;font-family:'Barlow Condensed';font-size:30px;font-weight:700}
.happ.tra{background:#1f4fd8}.happ.dmt{background:#000f3c}.happ.tum{background:#d81e3a}
.hsec h3{font-size:44px}.hsec p{color:#3b4570;margin:6px 0 0}
.hgrid{display:grid;grid-template-columns:1fr 1.1fr;gap:34px;margin-top:26px}
.tl{list-style:none;padding:0;margin:14px 0 0;position:relative}
.tl:before{content:'';position:absolute;left:66px;top:8px;bottom:8px;width:2px;background:repeating-linear-gradient(180deg,#e60046 0 4px,transparent 4px 9px)}
.tl li{display:grid;grid-template-columns:52px 28px 1fr;align-items:start;padding:10px 0}
.yr{font-family:'Barlow Condensed';font-size:20px;font-weight:700;color:#1f4fd8}
.dot{width:12px;height:12px;border-radius:50%;background:#fff;border:3px solid #e60046;margin:5px 0 0 9px;position:relative;z-index:1}
.tl b{display:block}.tl span{font-size:14px;color:#5a6490}
.refs{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:14px}
.ref{background:#f4f6fc;border-radius:18px;padding:12px;text-align:center}
.rph{height:110px;border-radius:12px;background:linear-gradient(180deg,#dfe6f8,#c9d4f2);overflow:hidden;display:flex;align-items:end;justify-content:center;margin-bottom:10px}
.rph .sil{width:80%}
.ref b{display:block;font-size:14px}.ref span{font-size:12px;color:#5a6490}
/* commission */
.flow{display:flex;align-items:stretch;gap:0;margin-top:8px}
.fstep{flex:1;background:#fff;border-radius:24px;padding:24px;box-shadow:0 18px 40px -30px rgba(0,15,60,.5)}
.fstep h4{font-size:28px;margin:10px 0 6px}.fstep p{margin:0;font-size:14px;color:#3b4570;line-height:1.5}
.fn{font-size:12px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:#e60046;margin-top:16px}
.farr{display:grid;place-items:center;width:64px;flex:none}
/* form */
.formwrap{display:grid;grid-template-columns:1fr 360px;gap:30px;align-items:start}
form.pf2{background:#fff;border-radius:28px;padding:34px;box-shadow:0 18px 40px -30px rgba(0,15,60,.5)}
.fg{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.f{display:flex;flex-direction:column;gap:8px}.f.full{grid-column:1/-1}
.f label{font-size:13px;font-weight:700}.f label i{font-style:normal;color:#5a6490;font-weight:500}
.f input,.f select,.f textarea{font:inherit;font-size:15px;padding:13px 14px;border-radius:12px;border:1.5px solid #dbe2f2;background:#f8faff;color:#000f3c;outline:none;transition:border .2s,background .2s}
.f input:focus,.f select:focus,.f textarea:focus{border-color:#1f4fd8;background:#fff}
.f textarea{min-height:150px;resize:vertical}
.anon{display:flex;align-items:center;gap:14px;padding:16px 18px;border-radius:16px;background:#f4f6fc;margin-bottom:22px;cursor:pointer}
.sw{width:46px;height:26px;border-radius:20px;background:#c9d2ea;position:relative;transition:background .2s;flex:none}
.sw:after{content:'';position:absolute;left:3px;top:3px;width:20px;height:20px;border-radius:50%;background:#fff;transition:left .2s;box-shadow:0 1px 3px rgba(0,0,0,.25)}
.anon.on .sw{background:#e60046}.anon.on .sw:after{left:23px}
.anon b{display:block}.anon span{font-size:13px;color:#5a6490}
.drop{border:1.5px dashed #b9c4e6;border-radius:14px;padding:18px;text-align:center;color:#5a6490;font-size:14px;background:#f8faff}
.side{padding:26px}
.side h4{font-size:28px;margin:10px 0}.side ol{padding-left:18px;color:#3b4570;line-height:1.7;font-size:14px;margin:0}
.done{display:none;text-align:center;padding:60px 30px}
.done h3{font-size:48px;margin:16px 0 8px}
form.sent .fields{display:none}form.sent .done{display:block}
.hide-anon{transition:opacity .2s}
/* footer + mobile nav */
footer{margin-top:60px;background:#000f3c;color:#c9d2ef;padding:44px 0 110px}
.fin{max-width:1280px;margin:0 auto;padding:0 28px;display:flex;justify-content:space-between;gap:30px;flex-wrap:wrap;font-size:14px}
footer b{color:#fff}
.mnav{display:none;position:fixed;left:12px;right:12px;bottom:12px;z-index:60;background:#000f3c;border-radius:22px;padding:8px;justify-content:space-between;box-shadow:0 18px 40px -14px rgba(0,15,60,.7)}
.mnav a{flex:1;display:flex;flex-direction:column;align-items:center;gap:3px;padding:7px 2px;border-radius:14px;color:#aab6e0;font-size:10px;font-weight:700}
.mnav a.on{background:#fff;color:#000f3c}
.mi{display:grid;place-items:center;height:28px}
@media (max-width:1240px){.nav{display:none}.cta{display:none}.mnav{display:flex}.hero-in{grid-template-columns:1fr;padding:120px 22px 0}.hero{height:820px}.hcard{display:none}.top-in{padding:14px 22px}.hero h1{font-size:66px}.members,.ngrid{grid-template-columns:1fr 1fr}.flow{flex-direction:column}.farr{transform:rotate(90deg);height:50px;width:auto}.formwrap,.hgrid,.feat{grid-template-columns:1fr}.refs{grid-template-columns:repeat(2,1fr)}.nrow{grid-template-columns:1fr;gap:6px}.ph h1{font-size:48px}.chart .card{max-width:100%;overflow:auto}}
@media (max-width:680px){.members,.ngrid{grid-template-columns:1fr}.mcard{max-width:360px;margin:0 auto;width:100%}.fg{grid-template-columns:1fr}.hero h1{font-size:50px}.hero{height:760px}.mat{width:110px}.mat span{font-size:20px}.mat:before{inset:12px}.trk{padding:0 12px}}
'''
TUMSTRIP=f'background:url({TUM}) center/cover'
CSS=CSS.replace('DUOURL',DUO)
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Trampoline Athletes' Commission</title>
<meta name="claude:search" content="Clickable website prototype for an athletes' commission in trampoline, double mini-trampoline and tumbling. Visitors browse a home page with member cards, a themed roadmap, statistics charts, history by apparatus, how the commission works, a proposal form and news. Light, blue and red sporty design built from trampoline bed, springs and tumbling track textures.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="top"><div class="top-in"><a class="brand" href="#home"><span class="mark">{LOGO}</span><span class="bname">Athletes' Commission<small>Trampoline · DMT · Tumbling</small></span></a>
<nav class="nav">{navlinks}</nav><a class="btn red cta" href="#submit">Submit a proposal</a></div></header>
<main>
<div class="page" id="p-home">
<div class="hero">{HERO_SVG}
<div class="hero-in"><div class="htxt"><div class="lab">Trampoline · Double mini · Tumbling</div>
<h1>Every jump<br>counts. <span>So does<br>every voice.</span></h1>
<p>The independent voice of European trampoline, double mini-trampoline and tumbling athletes. We listen, look at the data and bring your ideas to the people who decide.</p>
<div class="btns"><a class="btn red" href="#submit">Submit a proposal</a><a class="btn glassb" href="#roadmap">See the roadmap</a></div></div>
<div class="gl hcard"><div class="lab" style="color:#c5d0ff;font-size:13px">How a proposal travels</div>
<div class="hc-t">From an athlete's idea to the Executive Committee</div>
<div class="hbar"><div></div></div><div class="hsteps"><span>Athletes</span><span>Commission</span><span>TC</span><span>Executive</span></div>
<a href="#commission" class="hc-l">How we work →</a></div></div></div>
<div class="wrap"><section class="block" style="padding-top:44px"><div class="sh" style="margin-bottom:10px"><div class="lab" style="color:#0f23a0">Search · the tumbling track</div></div>
<form class="tsearch" onsubmit="event.preventDefault()"><div class="trk"><i class="cl"></i><i class="l1"></i><i class="l2"></i><i class="seams"></i>
<label class="glw sbox"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24"><path fill="#0f23a0" fill-rule="evenodd" d="M10 1.5a8.5 8.5 0 0 1 6.8 13.6l5.2 5.2-2 2-5.2-5.2A8.5 8.5 0 1 1 10 1.5Zm0 3.5a5 5 0 1 0 0 10a5 5 0 1 0 0-10Z"></path></svg><input placeholder="Search athletes, nations, proposals" aria-label="Search"></label></div>
<button class="mat" type="submit"><span>Search</span></button></form></section></div>
<div class="wrap"><section class="block"><div class="sh"><div><div class="kick">The Commission</div><h2 style="margin-top:8px">Six athletes, two per apparatus</h2></div><a class="more" href="#commission">How we work →</a></div><div class="members">{MEMBERS}</div></section>
<section class="block"><div class="sh"><div><div class="kick">News</div><h2 style="margin-top:8px">Latest news</h2></div><a class="more" href="#news">All news →</a></div><div class="ngrid">{home_news}</div></section></div>
</div>
<div class="page" id="p-roadmap"><div class="wrap"><div class="ph"><div class="kick">Vision & Roadmap</div><h1>Where we want the sport to go</h1><p>Our proposals, grouped by theme and backed by data. Each proposal follows the path Commission → Trampoline Committee → Executive Committee.</p></div>{theme_html}</div></div>
<div class="page" id="p-stats"><div class="wrap"><div class="ph"><div class="kick">Statistics</div><h1>The sport in numbers</h1><p>How trampoline, double mini-trampoline and tumbling are evolving, from the official results of the European Championships.</p></div>
<div style="display:flex;align-items:center;gap:26px;flex-wrap:wrap"><div class="tabs"><button class="on" data-t="ev">Evolution</button><button data-t="sc">Scores</button></div><div class="legend"><span><i style="background:#1f4fd8"></i>Trampoline</span><span><i style="background:#000f3c"></i>Double mini</span><span><i style="background:#d81e3a"></i>Tumbling</span></div></div>
<div class="chart on" id="t-ev">{''.join(EV)}</div><div class="chart" id="t-sc">{''.join(SC)}</div>
<div class="disclaim"><i></i>Prototype: figures to be confirmed by the commission before publication. Red dotted lines mark a new FIG Code of Points.</div></div></div>
<div class="page" id="p-history"><div class="wrap"><div class="ph"><div class="kick">History & references</div><h1>Where our sport comes from</h1><p>The story of each apparatus, its milestones and records, and the athletes who shaped it.</p></div>
<div class="hnav"><a href="#history" data-h="TRA">Trampoline</a><a href="#history" data-h="DMT">Double mini</a><a href="#history" data-h="TUM">Tumbling</a></div>{HIST}</div></div>
<div class="page" id="p-commission"><div class="wrap"><div class="ph"><div class="kick">The Commission</div><h1>Who we are and how we work</h1><p>Six elected athletes, two per apparatus. We are independent, and we work inside the European Gymnastics structure to bring the athlete voice to every decision.</p></div>
<section class="block" style="padding-top:0"><div class="members">{MEMBERS}</div></section>
<section class="block"><div class="sh"><div><div class="kick">The path of a proposal</div><h2 style="margin-top:8px">From an athlete's idea to a decision</h2></div></div><div class="flow">{flow_html}</div></section></div></div>
<div class="page" id="p-submit"><div class="wrap"><div class="ph"><div class="kick">Submit a proposal</div><h1>Your idea, our agenda</h1><p>Tell us what should change. The more data you bring, the stronger the proposal. You can stay anonymous.</p></div>
<div class="formwrap"><form class="pf2" id="pform" onsubmit="event.preventDefault();this.classList.add('sent');window.scrollTo({{top:0,behavior:'smooth'}})"><div class="fields">
<div class="anon" id="anon"><span class="sw"></span><div><b>Send anonymously</b><span>Your name and email become optional and are not shared.</span></div></div>
<div class="fg"><div class="f"><label>Name <i class="opt">(optional)</i></label><input placeholder="First and last name"></div>
<div class="f"><label>Email <i class="opt">(optional)</i></label><input type="email" placeholder="So we can reply"></div>
<div class="f"><label>Country</label><select><option>Choose a country</option><option>Portugal</option><option>Spain</option><option>France</option><option>Great Britain</option><option>Other</option></select></div>
<div class="f"><label>Apparatus</label><select><option>Choose</option><option>Trampoline</option><option>Double mini-trampoline</option><option>Tumbling</option><option>All</option></select></div>
<div class="f full"><label>Theme</label><select><option>Choose a theme</option><option>Visibility & media</option><option>Competitions</option><option>Athletes</option></select></div>
<div class="f full"><label>Your proposal</label><textarea placeholder="What should change, and why?"></textarea></div>
<div class="f full"><label>Supporting data <i>(link or file)</i></label><input placeholder="Paste a link"><div class="drop">Drop a file here or <b style="color:#1f4fd8">browse</b></div></div></div>
<div style="margin-top:24px;display:flex;justify-content:flex-end"><button class="btn red" type="submit">Send proposal</button></div></div>
<div class="done">{tile('Proposals',34,'big')}<h3>Thank you!</h3><p style="color:#3b4570">Your proposal reached the commission. We review every proposal at our next meeting.</p><a class="btn navy" href="#roadmap" style="margin-top:18px">See the roadmap</a></div></form>
<aside class="glass side"><div class="kick">What happens next</div><h4>The path of your proposal</h4><ol><li>The commission reads every proposal.</li><li>We check it against data.</li><li>Strong proposals go to the Trampoline Committee.</li><li>The Executive Committee decides.</li></ol></aside></div></div></div>
<div class="page" id="p-news"><div class="wrap"><div class="ph"><div class="kick">News</div><h1>News</h1></div>
<a class="feat" href="#news"><div class="fimg" style="{TUMSTRIP}"></div><div class="fb">{tag('TRA')}<h2>{news[0][1]}</h2><p>{news[0][2]}</p><div class="nd2">Date · placeholder</div><span class="btn navy" style="margin-top:22px">Read more</span></div></a>
<div class="nlist">{''.join(newsrow(n,'Date') for n in news[1:])}</div></div></div>
</main>
<footer><div class="fin"><div><b>Trampoline Athletes' Commission</b><br>An independent project by the athletes, for the athletes.</div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Prototype · content to be confirmed</div></div></footer>
<nav class="mnav">{mobnav}</nav>
<script>
const R=['home','roadmap','stats','history','commission','news','submit'];
function go(){{let h=(location.hash||'#home').slice(1);if(!R.includes(h))h='home';
document.querySelectorAll('.page').forEach(p=>p.classList.toggle('on',p.id==='p-'+h));
document.querySelectorAll('[data-r]').forEach(a=>a.classList.toggle('on',a.dataset.r===h));window.scrollTo(0,0)}}
addEventListener('hashchange',go);go();
const T=document.querySelector('.top');function tc(){{T.classList.toggle('clear',document.getElementById('p-home').classList.contains('on')&&scrollY<40)}}addEventListener('scroll',tc);addEventListener('hashchange',tc);tc();
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.chart').forEach(c=>c.classList.toggle('on',c.id==='t-'+b.dataset.t))}});
document.querySelectorAll('[data-h]').forEach(a=>a.onclick=e=>{{e.preventDefault();document.getElementById('h-'+a.dataset.h).scrollIntoView({{behavior:'smooth'}})}});
const an=document.getElementById('anon');an.onclick=()=>{{an.classList.toggle('on');document.querySelectorAll('.opt').forEach(o=>o.textContent=an.classList.contains('on')?'(hidden)':'(optional)')}};
</script></body></html>'''
open(paths.WORK+'index.html','w').write(html)
print(len(html))
