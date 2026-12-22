# Home mockups A/B/C on the approved Blend landing, with interactive apparatus elements.
import paths
import re, os, sys, io, contextlib
B=paths.PROTO+'build.py'
ns={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(B).read(),ns)
CSS=ns['CSS']; LOGO=ns['LOGO']; MEMBERS=ns['MEMBERS']; home_news=ns['home_news']; DUO=ns['DUO']; TUM=ns['TUM']
member=ns['member']; NAV=ns['NAV']; icon=ns['icon']
_b=ns['_b']
svg0=re.search(r'<svg aria-hidden="true" width="1440" height="640".*?</svg>',_b,re.S).group(0)
sp=''.join(f'<ellipse cx="{x}" cy="551" rx="7" ry="5" fill="none" stroke="url(#steelX)" stroke-width="2.6"></ellipse><rect x="{x-8}" y="555" width="16" height="56" rx="6" fill="url(#steelX)"></rect><rect x="{x-8}" y="555" width="16" height="56" rx="6" fill="url(#coilV)"></rect>' for x in range(14,1440,40))
svg0=re.sub(r'<sc-for.*?</sc-for>','<g class="springs">'+sp+'</g>',svg0,flags=re.S)
svg0=svg0.replace('width="1440" height="640"','class="hsvg" preserveAspectRatio="xMidYMax slice"',1)
MARK=re.compile(r'<rect x="780".*?</rect>|<path d="M1040 0 V540 M600 281 H1440".*?</path>|<path d="M1010 281 H1070 M1040 251 V311".*?</path>',re.S)
def suf(svg,t):
    for i in set(re.findall(r'id="([^"]+)"',svg)):
        svg=svg.replace(f'id="{i}"',f'id="{i}{t}"').replace(f'url(#{i})',f'url(#{i}{t})').replace(f'href="#{i}"',f'href="#{i}{t}"')
    return svg
HERO_MARKED=suf(svg0,'_b')
HERO_PLAIN=MARK.sub('',svg0)
HERO_A=suf(HERO_PLAIN,'_a'); HERO_C=suf(HERO_PLAIN,'_c')
navl=''.join(f'<a href="#" class="{"on" if k=="home" else ""}">{t}</a>' for k,t,ic in NAV)
HEADER=f'''<header class="top clear"><div class="top-in"><a class="brand" href="#"><span class="mark">{LOGO}</span><span class="bname">Athletes' Commission<small>Trampoline · DMT · Tumbling</small></span></a>
<nav class="nav">{navl}</nav><a class="btn red cta" href="#">Submit a proposal</a></div></header>'''
HTXT='''<div class="lab">Trampoline · Double mini · Tumbling</div>
<h1>Every jump<br>counts. <span>So does<br>every voice.</span></h1>
<p>The independent voice of European trampoline, double mini-trampoline and tumbling athletes. We listen, look at the data and bring your ideas to the people who decide.</p>
<div class="btns"><a class="btn red" href="#">Submit a proposal</a><a class="btn glassb" href="#">See the roadmap</a></div>'''
SEARCH='''<form class="tsearch" onsubmit="event.preventDefault()"><div class="trk"><i class="cl"></i><i class="l1"></i><i class="l2"></i><i class="seams"></i><i class="runner"></i>
<label class="glw sbox"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24"><path fill="#0f23a0" fill-rule="evenodd" d="M10 1.5a8.5 8.5 0 0 1 6.8 13.6l5.2 5.2-2 2-5.2-5.2A8.5 8.5 0 1 1 10 1.5Zm0 3.5a5 5 0 1 0 0 10a5 5 0 1 0 0-10Z"></path></svg><input class="sq" placeholder="Search athletes, nations, proposals" aria-label="Search"></label></div>
<button class="mat" type="submit"><span>Search</span></button></form>'''
def sec(kick,title,body,more=''):
    return f'<section class="block"><div class="sh"><div><div class="kick">{kick}</div><h2 style="margin-top:8px">{title}</h2></div>{more}</div>{body}</section>'
MEMSEC=sec('The Commission','Six athletes, two per apparatus',f'<div class="members">{MEMBERS}</div>','<a class="more" href="#">How we work →</a>')
NEWSSEC=sec('News','Latest news',f'<div class="ngrid">{home_news}</div>','<a class="more" href="#">All news →</a>')
HINT=lambda t:f'<div class="hint"><span class="hdot"></span>{t}</div>'

# ---------- A: Bounce ----------
dmt_svg='''<svg class="dmtsvg" viewBox="0 0 1200 300" role="img" aria-label="Double mini-trampoline seen from the side, with the path of a proposal">
<defs><linearGradient id="rw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a5cf0"/><stop offset="1" stop-color="#1a36c4"/></linearGradient>
<linearGradient id="padg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d64f2"/><stop offset=".55" stop-color="#2148d6"/><stop offset="1" stop-color="#1636b0"/></linearGradient>
<linearGradient id="tube" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9edf5"/><stop offset=".5" stop-color="#9aa1b2"/><stop offset="1" stop-color="#5b6170"/></linearGradient>
<linearGradient id="matT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4069f5"/><stop offset="1" stop-color="#2148d6"/></linearGradient>
<linearGradient id="matB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f42c8"/><stop offset="1" stop-color="#132c9c"/></linearGradient>
<radialGradient id="shd"><stop offset="0" stop-color="#000f3c" stop-opacity=".18"/><stop offset="1" stop-color="#000f3c" stop-opacity="0"/></radialGradient></defs>
<rect x="0" y="244" width="1200" height="1.5" fill="#c9d2ee"/>
<ellipse cx="690" cy="246" rx="170" ry="7" fill="url(#shd)"/><ellipse cx="1040" cy="246" rx="160" ry="7" fill="url(#shd)"/>
<!-- run-up -->
<rect x="20" y="234" width="510" height="10" rx="2" fill="url(#rw)"/><rect x="20" y="234" width="510" height="2" fill="#6f8bff"/>
<!-- frame -->
<g stroke="url(#tube)" stroke-linecap="round" fill="none">
<path d="M560 240 L640 204 L826 204" stroke-width="7"/>
<path d="M600 222 L600 243 M660 204 L652 243 M808 204 L816 243" stroke-width="6"/>
<path d="M660 214 L808 214" stroke-width="4"/><path d="M664 216 L740 240 M804 216 L736 240" stroke-width="3"/>
</g>
<g fill="#3f4450"><rect x="590" y="241" width="20" height="4" rx="2"/><rect x="642" y="241" width="20" height="4" rx="2"/><rect x="806" y="241" width="20" height="4" rx="2"/></g>
<!-- bed edge (seen edge-on) -->
<path d="M556 222 L640 186 L828 186" stroke="#1b1f2e" stroke-width="2.5" fill="none"/>
<!-- side pad covering springs -->
<path d="M552 228 Q548 222 556 219 L640 183 L828 183 Q834 183 834 189 L834 200 Q834 204 828 204 L644 204 L566 238 Q558 241 554 234 Z" fill="url(#padg)"/>
<path d="M556 219 L640 183 L828 183" stroke="#7f9bff" stroke-width="1.6" fill="none"/>
<g fill="#1430a8" opacity=".55"><rect x="668" y="200" width="16" height="7" rx="2"/><rect x="718" y="200" width="16" height="7" rx="2"/><rect x="768" y="200" width="16" height="7" rx="2"/><rect x="600" y="214" width="14" height="7" rx="2" transform="rotate(-23 607 217)"/></g>
<!-- landing mats -->
<rect x="900" y="218" width="280" height="26" rx="4" fill="url(#matB)"/>
<rect x="904" y="196" width="272" height="24" rx="5" fill="url(#matT)"/>
<rect x="904" y="196" width="272" height="3" rx="1.5" fill="#7f9bff"/>
<rect x="985" y="196" width="110" height="3" fill="#fff"/>
<path d="M985 199 V220 M1095 199 V220" stroke="#fff" stroke-opacity=".25"/>
<path id="fp" d="M110 228 L530 228 C556 228 574 218 596 206 C622 194 650 186 690 186 C740 50 950 40 1040 194" fill="none" stroke="#e60046" stroke-width="2.5" stroke-dasharray="3 7" stroke-linecap="round"/>
<g class="stops"></g>
<circle id="ath" r="11" fill="#e60046" stroke="#fff" stroke-width="4"/>
</svg>'''
STEPS=[("Athletes","Every athlete can raise an idea or a concern.",110),("Athletes' Commission","Six athletes collect the input and check it against data.",596),("Trampoline Committee","The technical committee discusses the proposal with us.",690),("Executive Committee","The executive committee takes the final decision.",1040)]
steps_html=''.join(f'<button class="dstep{" on" if i==0 else ""}" data-i="{i}"><span class="dn">0{i+1}</span><b>{t}</b><span>{d}</span></button>' for i,(t,d,_) in enumerate(STEPS))
A=f'''<div class="var" id="v-a">
<div class="tprog" aria-hidden="true"><i class="tl"></i><i class="tm"></i><i class="tmat"></i></div>
<div class="hero heroA">{HERO_A}
<svg class="hsvg dent" preserveAspectRatio="xMidYMax slice" viewBox="0 0 1440 640" aria-hidden="true"><defs><radialGradient id="dg"><stop offset="0" stop-color="#000628" stop-opacity=".55"/><stop offset="1" stop-color="#000628" stop-opacity="0"/></radialGradient></defs>
<circle id="dshade" r="160" fill="url(#dg)" opacity="0"/><path id="mk" fill="none" stroke="#e60046" stroke-width="5" opacity=".95"/><path id="mk2" fill="none" stroke="#e60046" stroke-width="2" opacity=".55"/><path id="mk3" fill="none" stroke="#e60046" stroke-width="6"/></svg>
<div class="hero-in"><div class="htxt">{HTXT}</div>
<div class="hcardA">{HINT("Press the bed, it bounces back")}</div></div></div>
<div class="wrap">
<section class="block" style="padding-top:44px"><div class="sh" style="margin-bottom:10px"><div class="lab" style="color:#0f23a0">Search · the tumbling track</div></div>{SEARCH}</section>
{sec("The path of a proposal","Run-up, mount, flight, landing",f'<div class="dmtbox">{dmt_svg}<div class="dsteps">{steps_html}</div></div>')}
{MEMSEC}{NEWSSEC}</div></div>'''

# ---------- B: Scoreboard ----------
DATA={'TRA':(101,20,'Trampoline'),'DMT':(52,12,'Double mini-trampoline'),'TUM':(59,10,'Tumbling')}
chips=''.join(f'<button class="chip c{k.lower()}{" on" if k=="TRA" else ""}" data-k="{k}"><i></i>{k}</button>' for k in DATA)
apps_blocks=''.join(f'<div class="appb{" on" if k=="TRA" else ""}" data-k="{k}"><div class="members m2">{member(k)}{member(k)}</div><div class="appinfo"><div class="kick">{k}</div><h3>{DATA[k][2]}</h3><p>Two athletes represent {DATA[k][2].lower()} in the commission. {DATA[k][0]} seniors from {DATA[k][1]} nations competed at the 2026 Europeans.</p><a class="btn navy" href="#">History of {k}</a></div></div>' for k in DATA)
judge=''.join(f'''<a class="jcard" href="#"><div class="jin"><div class="jf"><div class="jscore">{s}</div><div class="jt">{n[1]}</div><div class="jd">Date · placeholder</div></div>
<div class="jb"><div class="kick" style="color:#9fb2ff">{n[3]}</div><div class="jt" style="color:#fff">{n[1]}</div><p>{n[2]}</p><span class="more" style="color:#fff">Read →</span></div></div></a>''' for n,s in zip(ns['news'][:3],['9.8','9.6','9.7']))
Bv=f'''<div class="var" id="v-b">
<div class="hero heroB">{HERO_MARKED}
<div class="hero-in"><div class="htxt">{HTXT}</div>
<div class="board"><div class="bl">European Championships 2026 · Seniors</div>
<div class="bdisp"><div class="roll" id="bnum"></div><div class="bunit">athletes</div></div>
<div class="brow"><div><span>Nations</span><b id="bnat">20</b></div><div><span>Apparatus</span><b id="bapp">TRA</b></div><div><span>Code</span><b>2025</b></div></div>
<div class="chips">{chips}</div></div></div></div>
<div class="wrap">
<section class="block" style="padding-top:44px"><div class="sh" style="margin-bottom:10px"><div class="lab" style="color:#0f23a0">Search · type and run down the track</div></div>{SEARCH}</section>
<section class="block"><div class="sh"><div><div class="kick">The Commission</div><h2 style="margin-top:8px">Stretch the spring, pick your apparatus</h2></div></div>
<div class="spring"><div class="sph">{"".join(f'<span data-k="{k}">{k}</span>' for k in DATA)}</div><svg class="spsvg" viewBox="0 0 1000 80" preserveAspectRatio="none" style="overflow:visible" aria-hidden="true"><defs><linearGradient id="stl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b6170"/><stop offset=".35" stop-color="#ffffff"/><stop offset=".6" stop-color="#b9bfcc"/><stop offset="1" stop-color="#4a4f5c"/></linearGradient></defs><rect x="0" y="16" width="22" height="48" rx="4" fill="#1f4fd8"/><path id="coilB" fill="none" stroke="#5b6170" stroke-width="3.2"/><path id="hk" fill="none" stroke="url(#stl)" stroke-width="5" stroke-linecap="round"/><path id="coil" fill="none" stroke="url(#stl)" stroke-width="4.2" stroke-linecap="round"/></svg>
<button class="sknob" aria-label="Drag to choose apparatus"><i></i></button></div>
{apps_blocks}</section>
{sec("News","Latest news, scored by the judges",f'<div class="ngrid">{judge}</div>','<a class="more" href="#">All news →</a>')}</div></div>'''

# ---------- C: Arena ----------
TRA_SVG='<svg viewBox="0 0 320 150" width="100%" height="100%" aria-hidden="true"><defs><pattern id="netT" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="#59617a"/><rect width="4" height="1.3" fill="#f4f6fb"/><rect width="1.3" height="4" fill="#e6eaf3"/></pattern>\n<linearGradient id="padT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a64f2"/><stop offset="1" stop-color="#1b40c8"/></linearGradient></defs><rect x="0" y="34" width="44" height="82" rx="3" fill="#1a36c4"/><rect x="276" y="34" width="44" height="82" rx="3" fill="#1a36c4"/><path d="M14 34v82M30 34v82M290 34v82M306 34v82" stroke="#fff" stroke-opacity=".12"/><rect x="40" y="6" width="240" height="138" rx="10" fill="url(#padT)"/><rect x="66" y="8" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="92" y="8" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="118" y="8" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="144" y="8" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="170" y="8" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="196" y="8" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="222" y="8" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="248" y="8" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="66" y="138" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="92" y="138" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="118" y="138" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="144" y="138" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="170" y="138" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="196" y="138" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="222" y="138" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="248" y="138" width="8" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="58" y="22" width="204" height="106" rx="3" fill="#30364a"/><path d="M61.0 22v6M61.0 122v6M65.5 22v6M65.5 122v6M70.0 22v6M70.0 122v6M74.5 22v6M74.5 122v6M79.0 22v6M79.0 122v6M83.5 22v6M83.5 122v6M88.0 22v6M88.0 122v6M92.5 22v6M92.5 122v6M97.0 22v6M97.0 122v6M101.5 22v6M101.5 122v6M106.0 22v6M106.0 122v6M110.5 22v6M110.5 122v6M115.0 22v6M115.0 122v6M119.5 22v6M119.5 122v6M124.0 22v6M124.0 122v6M128.5 22v6M128.5 122v6M133.0 22v6M133.0 122v6M137.5 22v6M137.5 122v6M142.0 22v6M142.0 122v6M146.5 22v6M146.5 122v6M151.0 22v6M151.0 122v6M155.5 22v6M155.5 122v6M160.0 22v6M160.0 122v6M164.5 22v6M164.5 122v6M169.0 22v6M169.0 122v6M173.5 22v6M173.5 122v6M178.0 22v6M178.0 122v6M182.5 22v6M182.5 122v6M187.0 22v6M187.0 122v6M191.5 22v6M191.5 122v6M196.0 22v6M196.0 122v6M200.5 22v6M200.5 122v6M205.0 22v6M205.0 122v6M209.5 22v6M209.5 122v6M214.0 22v6M214.0 122v6M218.5 22v6M218.5 122v6M223.0 22v6M223.0 122v6M227.5 22v6M227.5 122v6M232.0 22v6M232.0 122v6M236.5 22v6M236.5 122v6M241.0 22v6M241.0 122v6M245.5 22v6M245.5 122v6M250.0 22v6M250.0 122v6M254.5 22v6M254.5 122v6M259.0 22v6M259.0 122v6M58 25.0h6M256 25.0h6M58 29.5h6M256 29.5h6M58 34.0h6M256 34.0h6M58 38.5h6M256 38.5h6M58 43.0h6M256 43.0h6M58 47.5h6M256 47.5h6M58 52.0h6M256 52.0h6M58 56.5h6M256 56.5h6M58 61.0h6M256 61.0h6M58 65.5h6M256 65.5h6M58 70.0h6M256 70.0h6M58 74.5h6M256 74.5h6M58 79.0h6M256 79.0h6M58 83.5h6M256 83.5h6M58 88.0h6M256 88.0h6M58 92.5h6M256 92.5h6M58 97.0h6M256 97.0h6M58 101.5h6M256 101.5h6M58 106.0h6M256 106.0h6M58 110.5h6M256 110.5h6M58 115.0h6M256 115.0h6M58 119.5h6M256 119.5h6M58 124.0h6M256 124.0h6" stroke="#c3c8d4" stroke-width="1.3"/><rect x="66" y="30" width="188" height="90" fill="url(#netT)"/><path d="M154 75h12M160 69v12M66 52.5h188M66 97.5h188M113 30v90M207 30v90" stroke="#e2283f" stroke-width="1.6"/><rect x="40" y="6" width="240" height="138" rx="10" fill="none" stroke="#7f9bff" stroke-opacity=".5"/></svg>'
DMT_SVG='<svg viewBox="0 0 360 150" width="100%" height="100%" aria-hidden="true"><defs><pattern id="netD" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="#59617a"/><rect width="4" height="1.3" fill="#f4f6fb"/><rect width="1.3" height="4" fill="#e6eaf3"/></pattern><linearGradient id="padD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a64f2"/><stop offset="1" stop-color="#1b40c8"/></linearGradient></defs><rect x="0" y="64" width="152" height="22" rx="2" fill="#2148d6"/><path d="M4 75H148" stroke="#fff" stroke-opacity=".35" stroke-dasharray="6 6"/><path d="M158 48 H272 V102 H158 Q150 102 150 94 V56 Q150 48 158 48Z" fill="url(#padD)"/><rect x="172" y="50" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="190" y="50" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="208" y="50" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="226" y="50" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="244" y="50" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="262" y="50" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="172" y="96" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="190" y="96" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="208" y="96" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="226" y="96" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="244" y="96" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="262" y="96" width="9" height="4" rx="1" fill="#1530a6" opacity=".6"/><rect x="158" y="56" width="114" height="38" fill="#30364a"/><path d="M162 56v4M162 90v4M166 56v4M166 90v4M170 56v4M170 90v4M174 56v4M174 90v4M178 56v4M178 90v4M182 56v4M182 90v4M186 56v4M186 90v4M190 56v4M190 90v4M194 56v4M194 90v4M198 56v4M198 90v4M202 56v4M202 90v4M206 56v4M206 90v4M210 56v4M210 90v4M214 56v4M214 90v4M218 56v4M218 90v4M222 56v4M222 90v4M226 56v4M226 90v4M230 56v4M230 90v4M234 56v4M234 90v4M238 56v4M238 90v4M242 56v4M242 90v4M246 56v4M246 90v4M250 56v4M250 90v4M254 56v4M254 90v4M258 56v4M258 90v4M262 56v4M262 90v4M266 56v4M266 90v4M270 56v4M270 90v4M158 60h4M158 64h4M158 68h4M158 72h4M158 76h4M158 80h4M158 84h4M158 88h4" stroke="#c3c8d4" stroke-width="1.2"/><rect x="162" y="60" width="110" height="30" fill="url(#netD)"/><path d="M202 60v30" stroke="#e2283f" stroke-width="1.6"/><rect x="222" y="64" width="40" height="22" fill="none" stroke="#e2283f" stroke-width="1.6"/><rect x="292" y="10" width="68" height="130" rx="4" fill="url(#padD)"/><path d="M292 52h68M292 98h68" stroke="#000" stroke-opacity=".12"/><rect x="304" y="40" width="46" height="70" fill="#fff" fill-opacity=".1" stroke="#fff" stroke-width="2"/></svg>'
arena=f'''<div class="arena" role="group" aria-label="Competition floor">
<button class="ap apTRA on" data-k="TRA">{TRA_SVG}<span class="aname">Trampoline</span></button>
<button class="ap apDMT" data-k="DMT">{DMT_SVG}<span class="aname">Double mini</span></button>
<button class="ap apTUM" data-k="TUM"><span class="ttrack"></span><span class="tmat2"></span><span class="aname">Tumbling</span></button>
</div>'''
info=''.join(f'''<div class="ainfo{" on" if k=="TRA" else ""}" data-k="{k}"><div class="lab" style="color:#9fb2ff">{k}</div><h3>{DATA[k][2]}</h3>
<div class="avs"><span class="av duoav"></span><span class="av duoav"></span><span class="avt">2 members<br><small>Member names</small></span></div>
<div class="arow"><div><b>{DATA[k][0]}</b><span>seniors 2026</span></div><div><b>{DATA[k][1]}</b><span>nations</span></div></div>
<a class="more" href="#" style="color:#fff">History & references →</a></div>''' for k in DATA)
C=f'''<div class="var" id="v-c">
<div class="hero heroC">{HERO_C}
<div class="hero-in cin"><div class="htxt">{HTXT}</div>
<div class="cpanel">{arena}<div class="gl ainfos">{info}</div>{HINT("Choose an apparatus on the floor")}</div></div></div>
<div class="wrap">
<section class="block" style="padding-top:44px"><div class="sh" style="margin-bottom:10px"><div class="lab" style="color:#0f23a0">Search · the tumbling track</div></div>{SEARCH}</section>
{MEMSEC}{NEWSSEC}</div></div>'''

XCSS=r'''
.shot *,.shot *:before{animation:none!important;transition:none!important}
.hero{height:720px}
.var{display:none}.var.on{display:block}
.hint{display:inline-flex;align-items:center;gap:10px;font-size:13px;font-weight:600;color:#dfe6ff;background:rgba(0,10,50,.35);border:1px solid rgba(255,255,255,.25);padding:8px 14px;border-radius:999px;backdrop-filter:blur(8px)}
.hdot{width:8px;height:8px;border-radius:50%;background:#ff3d73;box-shadow:0 0 0 0 rgba(255,61,115,.6);animation:pulse 1.6s infinite}
@keyframes pulse{70%{box-shadow:0 0 0 10px rgba(255,61,115,0)}100%{box-shadow:0 0 0 0 rgba(255,61,115,0)}}
.switch{position:fixed;left:50%;transform:translateX(-50%);bottom:18px;z-index:80;display:flex;gap:4px;align-items:center;background:#000f3c;color:#fff;padding:6px;border-radius:16px;box-shadow:0 18px 40px -12px rgba(0,15,60,.6)}
.switch .sl{font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#9fb2ff;padding:0 10px}
.switch a{padding:9px 14px;border-radius:11px;font-family:'Barlow Condensed';font-weight:800;font-size:16px;text-transform:uppercase;letter-spacing:.04em}
.switch a.on{background:#fff;color:#0f23a0}
.springs{transform-box:fill-box;transform-origin:50% 0}
.boing .springs{animation:boing .7s cubic-bezier(.3,1.8,.5,1)}
@keyframes boing{0%{transform:scaleY(1)}25%{transform:scaleY(1.35)}100%{transform:scaleY(1)}}
.hop{animation:hop .7s cubic-bezier(.3,1.6,.5,1)}
@keyframes hop{0%{transform:none}30%{transform:translateY(10px) scaleY(.97)}60%{transform:translateY(-16px)}100%{transform:none}}
.heroA{cursor:pointer}.dent{pointer-events:none}
.hcardA{align-self:end;justify-self:end;margin-bottom:200px}
/* scroll progress: tumbling track */
.tprog{position:fixed;left:0;right:0;top:76px;height:10px;z-index:49;background:#d81e3a;box-shadow:inset 0 2px 0 #a8142c,inset 0 -2px 0 #a8142c}
.tprog .tl{position:absolute;left:0;right:0;top:4px;height:2px;background:#fff}
.tprog .tmat{position:absolute;right:0;top:-3px;width:46px;height:16px;background:linear-gradient(180deg,#3a5cf0,#1a36c4);border-radius:2px}
.tprog .tm{position:absolute;top:-5px;left:0;width:20px;height:20px;border-radius:50%;background:#fff;border:4px solid #000f3c;transform:translateX(-50%);transition:left .1s linear}
/* DMT path */
.dmtbox{background:#fff;border-radius:28px;padding:26px 26px 20px;box-shadow:0 18px 40px -26px rgba(0,15,60,.5)}
.dmtsvg{width:100%;height:auto;display:block}
.dsteps{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:10px}
.dstep{text-align:left;border:0;background:#eef2fb;border-radius:16px;padding:14px 16px;cursor:pointer;font:inherit;color:#000f3c;transition:background .25s,color .25s}
.dstep b{display:block;font-family:'Barlow Condensed';font-size:22px;margin:4px 0}.dstep span{font-size:13px;color:#3b4570}
.dstep .dn{font-family:'Barlow Condensed';font-weight:800;color:#e60046;font-size:15px}
.dstep.on{background:#0f23a0;color:#fff}.dstep.on span{color:#c5d0ff}.dstep.on .dn{color:#ff3d73}
/* runner on the search track */
.trk .runner{left:30px;right:auto;top:calc(50% - 9px);width:18px;height:18px;border-radius:50%;background:#fff;border:4px solid #000f3c;z-index:2;transition:left .25s cubic-bezier(.3,1.5,.5,1),transform .25s}
#v-a .runner,#v-c .runner{display:none}
#v-b .sbox{width:min(380px,60%);margin-left:auto}
/* B: board */
.board{align-self:center;background:#0b1438;border-radius:22px;padding:20px 22px;color:#fff;box-shadow:0 30px 60px -20px rgba(0,5,30,.7),inset 0 0 0 1px rgba(255,255,255,.08);margin-top:-40px}
.bl{font-family:'Barlow Condensed';font-weight:800;letter-spacing:.14em;text-transform:uppercase;font-size:13px;color:#9fb2ff}
.bdisp{display:flex;align-items:flex-end;gap:12px;background:#101b4a;border-radius:14px;padding:12px 18px;margin-top:12px;box-shadow:inset 0 2px 10px rgba(0,0,0,.5)}
.roll{font-family:'Barlow Condensed';font-weight:800;font-size:92px;line-height:1;color:#ff3d63;text-shadow:0 0 18px rgba(255,61,99,.45);font-variant-numeric:tabular-nums;min-width:1.6em}
.roll .dg{display:flex;flex-direction:column;transition:transform .9s cubic-bezier(.2,.9,.2,1)}
.roll .dg span{height:92px;width:.5em;text-align:center}.roll .dg{width:.5em;overflow:hidden;transition:transform .9s cubic-bezier(.2,.9,.2,1),width .4s}
.bunit{font-size:14px;color:#c5d0ff;font-weight:600;padding-bottom:12px}
.brow{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}
.brow div{background:#101b4a;border-radius:10px;padding:8px 12px}.brow span{display:block;font-size:11px;color:#9fb2ff;font-weight:600;text-transform:uppercase;letter-spacing:.08em}.brow b{font-family:'Barlow Condensed';font-size:26px;color:#5b8cff}
.chips{display:flex;gap:8px;margin-top:14px}
.chip{flex:1;display:flex;align-items:center;gap:8px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.06);color:#fff;border-radius:11px;padding:8px 10px;font-family:'Barlow Condensed';font-weight:800;font-size:17px;cursor:pointer}
.chip i{width:22px;height:16px;border-radius:3px;flex:none}
.ctra i{background:linear-gradient(#e60046,#e60046) 0 35%/100% 2px no-repeat,repeating-linear-gradient(0deg,#cfd6ea 0 1px,#fff 1px 3px);box-shadow:0 0 0 2px #1f4fd8}
.cdmt i{background:linear-gradient(90deg,#1f4fd8 0 45%,#fff 45% 70%,#1f4fd8 70%)}
.ctum i{background:linear-gradient(#fff,#fff) 0 50%/100% 2px no-repeat,#d81e3a}
.chip.on{background:#fff;color:#0f23a0}
/* B: spring slider */
.spring{position:relative;height:118px;background:#fff;border-radius:24px;box-shadow:0 18px 40px -26px rgba(0,15,60,.5);padding:0 30px;margin-bottom:22px;touch-action:none}
.spsvg{position:absolute;left:30px;right:30px;top:28px;height:56px;width:calc(100% - 60px)}
.sph{position:absolute;inset:0;font-family:'Barlow Condensed';font-weight:800;font-size:16px;color:#9aa1b2;pointer-events:none}
.sph span{position:absolute;top:84px;transform:translateX(-50%);pointer-events:auto;cursor:pointer;letter-spacing:.08em}.sph span.on{color:#e60046}
.sknob{position:absolute;top:32px;width:46px;height:48px;border-radius:10px;border:0;background:linear-gradient(180deg,#3a5cf0,#1a36c4);box-shadow:0 10px 20px -8px rgba(15,35,160,.7);cursor:grab;transform:translateX(-50%)}
.sknob i{position:absolute;inset:10px 14px;border-left:3px solid rgba(255,255,255,.6);border-right:3px solid rgba(255,255,255,.6)}
.sknob:active{cursor:grabbing}
.appb{display:none;grid-template-columns:2fr 1fr;gap:26px;align-items:center}.appb.on{display:grid;animation:fade .4s}
.m2{grid-template-columns:1fr 1fr}
.appinfo h3{font-size:44px;margin:6px 0 10px}.appinfo p{color:#3b4570;line-height:1.55;margin:0 0 18px}
/* B: judge cards */
.jcard{perspective:1000px;height:260px}
.jin{position:relative;height:100%;transition:transform .6s;transform-style:preserve-3d}
.jcard:hover .jin,.jcard:focus .jin{transform:rotateY(180deg)}
.jf,.jb{position:absolute;inset:0;border-radius:22px;padding:22px;backface-visibility:hidden;-webkit-backface-visibility:hidden}
.jf{background:#fff;box-shadow:0 18px 40px -26px rgba(0,15,60,.5);border:1px solid #e3e8f5}
.jb{background:#0f23a0;transform:rotateY(180deg);color:#c5d0ff;font-size:14px;line-height:1.5}
.jscore{font-family:'Barlow Condensed';font-weight:800;font-size:72px;line-height:1;color:#0b1b6e}
.jt{font-family:'Barlow Condensed';font-weight:700;font-size:26px;line-height:1.05;margin-top:12px;color:#000f3c}
.jd{font-size:13px;color:#5a6490;margin-top:8px}
/* C: arena */
.cin{grid-template-columns:.8fr 1.2fr;gap:30px}
.cpanel{display:grid;grid-template-columns:1fr 230px;gap:14px;align-items:start;margin-top:-10px}
.cpanel .hint{grid-column:1/-1;justify-self:start}
.arena{position:relative;height:380px;border-radius:22px;background:#0b1a6e;box-shadow:inset 0 0 0 1px rgba(255,255,255,.12),0 30px 60px -24px rgba(0,5,30,.7);background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:40px 40px}
.ap{position:absolute;border:0;padding:0;background:none;cursor:pointer;transition:transform .35s cubic-bezier(.3,1.5,.5,1),filter .3s,opacity .3s;filter:drop-shadow(0 6px 8px rgba(0,0,0,.35))}
.arena.sel .ap{opacity:.55}.arena.sel .ap.on{opacity:1;transform:translateY(-6px) scale(1.04);filter:drop-shadow(0 18px 18px rgba(0,0,0,.5))}
.ap:focus-visible{outline:3px solid #ff3d73;outline-offset:4px}
.aname{position:absolute;left:0;bottom:-24px;font-family:'Barlow Condensed';font-weight:800;font-size:15px;letter-spacing:.06em;text-transform:uppercase;color:#c5d0ff;white-space:nowrap}
.ap.on .aname{color:#fff}
.apTRA{left:4%;top:26px;width:46%;height:160px}
.apad{position:absolute;inset:0;border-radius:16px}.amesh{position:absolute;inset:18px;border-radius:2px}
.apDMT{left:52%;top:26px;width:44%;height:160px}
.drun{position:absolute;left:0;top:64px;width:40%;height:22px;background:linear-gradient(180deg,#3a5cf0,#1a36c4);border-radius:3px}
.dpad{position:absolute;left:40%;top:52px;width:34%;height:46px;border-radius:8px 0 0 8px}
.dbed{position:absolute;left:calc(40% + 10px);top:61px;width:calc(34% - 10px);height:28px;border-radius:2px 0 0 2px}
.dbed i{position:absolute;top:0;bottom:0;width:2px;background:#e2414f}.dbed .rl1{left:38%}.dbed .rl2{left:72%}
.dmat{position:absolute;right:0;top:15px;width:22%;height:120px;background:linear-gradient(180deg,#3a5cf0,#1a36c4);border-radius:4px}
.dmat i{position:absolute;left:22%;right:14%;top:30%;bottom:30%;border:2px solid #fff;background:rgba(255,255,255,.12)}
.apTUM{left:5%;top:225px;width:90%;height:110px}
.ttrack{position:absolute;left:0;top:22%;width:84%;height:56%;border-radius:3px;background:linear-gradient(#fff,#fff) 0 calc(50% - 2px)/100% 4px no-repeat,linear-gradient(rgba(255,255,255,.75),rgba(255,255,255,.75)) 0 18%/100% 2px no-repeat,linear-gradient(rgba(255,255,255,.75),rgba(255,255,255,.75)) 0 82%/100% 2px no-repeat,repeating-linear-gradient(90deg,transparent 0 58px,rgba(0,0,0,.12) 58px 60px),#d81e3a;box-shadow:inset 0 4px 0 #a8142c,inset 0 -4px 0 #a8142c}
.tmat2{position:absolute;left:84%;top:0;width:16%;height:100%;background:linear-gradient(180deg,#3a5cf0,#1a36c4);border-radius:4px}
.ainfos{border-radius:20px;padding:20px;color:#fff;min-height:300px}
.ainfo{display:none}.ainfo.on{display:block;animation:fade .35s}
.ainfo h3{font-size:34px;margin:6px 0 14px;color:#fff}
.avs{display:flex;align-items:center;gap:6px}.av{width:48px;height:48px;border-radius:50%;border:3px solid #fff;background:#c9d3f2 url(DUOURL) center 12%/150% auto no-repeat}.av+.av{margin-left:-16px}
.avt{font-size:13px;font-weight:700;margin-left:8px;line-height:1.2}.avt small{font-weight:500;color:#c5d0ff}
.arow{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:16px 0}.arow div{background:rgba(0,10,50,.3);border-radius:12px;padding:10px 12px}
.arow b{display:block;font-family:'Barlow Condensed';font-size:34px;line-height:1}.arow span{font-size:12px;color:#c5d0ff}
.heroC h1{font-size:68px}
@media (max-width:1240px){.dsteps{grid-template-columns:1fr 1fr}.cin{grid-template-columns:1fr}.heroC{height:auto;padding-bottom:180px}.heroB{height:auto;padding-bottom:180px}.board{margin-top:20px}.appb{grid-template-columns:1fr}.hcardA{display:none}.cpanel{grid-template-columns:1fr}.tprog{top:76px}}
@media (max-width:680px){.arena{height:auto;display:grid;gap:40px;padding:20px 20px 46px}.ap{position:relative;left:0!important;top:0!important;width:100%!important;height:120px!important}.ttrack{width:80%}.tmat2{left:80%;width:20%}.drun{width:50%}.dbed{left:50%}.dmat{left:auto;right:0}.m2{grid-template-columns:1fr}.dsteps{grid-template-columns:1fr}.roll{font-size:70px;height:70px}.roll .dg span{height:70px}}
'''.replace('DUOURL',DUO)

JS=r'''
if(/shot/.test(location.search))document.documentElement.classList.add('shot');
const V=['a','b','c'];
function sv(){let h=(location.hash||'#a').slice(1);if(!V.includes(h))h='a';document.querySelectorAll('.var').forEach(v=>v.classList.toggle('on',v.id==='v-'+h));document.querySelectorAll('.switch a').forEach(a=>a.classList.toggle('on',a.dataset.v===h));scrollTo(0,0);if(h==='b')setBoard(curK,true);if(h==='b')layoutSpring()}
addEventListener('hashchange',sv);
const T=document.querySelector('.top');function tc(){T.classList.toggle('clear',scrollY<40)}addEventListener('scroll',tc);tc();
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
/* A: bed that dents */
(function(){const hero=document.querySelector('.heroA'),svg=hero.querySelector('.dent'),sh=svg.querySelector('#dshade'),mk=svg.querySelector('#mk'),mk2=svg.querySelector('#mk2'),mk3=svg.querySelector('#mk3'),htxt=hero.querySelector('.htxt'),bg=hero.querySelector('.hsvg');
function seg(x1,y1,x2,y2){const n=Math.max(2,Math.ceil(Math.hypot(x2-x1,y2-y1)/8)),p=[];for(let i=0;i<=n;i++)p.push([x1+(x2-x1)*i/n,y1+(y2-y1)*i/n]);return p}
const L1=[seg(780,150,1300,150),seg(1300,150,1300,412),seg(1300,412,780,412),seg(780,412,780,150)],L2=[seg(1040,0,1040,540),seg(600,281,1440,281)],L3=[seg(1010,281,1070,281),seg(1040,251,1040,311)];
let mx=1040,my=281,d=0,v=0,tgt=0,inside=false;
function draw(){const s=110;function P(L){return L.map(pts=>'M'+pts.map(([x,y])=>{const dx=mx-x,dy=my-y,r2=dx*dx+dy*dy,k=d*Math.exp(-r2/(2*s*s))/100;return (x+dx*k).toFixed(1)+' '+(y+dy*k+d*.25*Math.exp(-r2/(2*s*s))).toFixed(1)}).join('L')).join('')}
mk.setAttribute('d',P(L1));mk2.setAttribute('d',P(L2));mk3.setAttribute('d',P(L3));sh.setAttribute('cx',mx);sh.setAttribute('cy',my);sh.setAttribute('opacity',Math.min(1,d/40));sh.setAttribute('r',120+d)}
let raf=0;function loop(){if(!raf)raf=requestAnimationFrame(step)}
function step(){raf=0;const a=(tgt-d)*.12-v*.18;v+=a;d+=v;draw();if(Math.abs(v)>.01||Math.abs(tgt-d)>.05)loop();else{d=tgt;draw()}}
function pt(e){const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;const q=p.matrixTransform(svg.getScreenCTM().inverse());mx=q.x;my=Math.min(q.y,520)}
hero.addEventListener('pointermove',e=>{if(e.target.closest('a,button'))return;pt(e);tgt=24;loop()});
hero.addEventListener('pointerleave',()=>{tgt=0;loop()});
hero.addEventListener('pointerdown',e=>{if(e.target.closest('a,button'))return;pt(e);if(!RM){v+=14;loop();bg.classList.remove('boing');void bg.offsetWidth;bg.classList.add('boing');htxt.classList.remove('hop');void htxt.offsetWidth;htxt.classList.add('hop')}});
if(/dent/.test(location.search)){mx=1160;my=300;d=60;draw()}else draw()})();
/* A: tumbling progress */
(function(){const m=document.querySelector('.tprog .tm');function u(){const h=document.documentElement.scrollHeight-innerHeight;m.style.left=(Math.max(0,Math.min(1,scrollY/h))*(innerWidth-56)+10)+'px'}addEventListener('scroll',u);addEventListener('resize',u);u()})();
/* A: DMT path */
(function(){const svg=document.querySelector('.dmtsvg'),fp=svg.querySelector('#fp'),ath=svg.querySelector('#ath'),g=svg.querySelector('.stops'),bt=[...document.querySelectorAll('.dstep')];const XS=[110,596,690,1040];const L=fp.getTotalLength();
const LS=XS.map(x=>{let lo=0,hi=L;for(let i=0;i<30;i++){const m=(lo+hi)/2;fp.getPointAtLength(m).x<x?lo=m:hi=m}return lo});
LS.forEach((l,i)=>{const p=fp.getPointAtLength(l);g.insertAdjacentHTML('beforeend',`<circle cx="${p.x}" cy="${p.y}" r="6" fill="#fff" stroke="#0f23a0" stroke-width="3"/><text x="${p.x}" y="${i==3?p.y-18:p.y-16}" text-anchor="middle" font-family="Barlow Condensed" font-weight="800" font-size="16" fill="#0f23a0">0${i+1}</text>`)});
let cur=0,pos=LS[0];function place(l){const p=fp.getPointAtLength(l);ath.setAttribute('cx',p.x);ath.setAttribute('cy',p.y)}place(pos);
function go(i){const a=pos,b=LS[i],t0=performance.now(),D=RM?1:900;cur=i;bt.forEach((x,j)=>x.classList.toggle('on',j===i));(function f(t){const k=Math.min(1,(t-t0)/D),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;pos=a+(b-a)*e;place(pos);if(k<1)requestAnimationFrame(f)})(t0)}
bt.forEach((b,i)=>b.onclick=()=>go(i));
let auto=setInterval(()=>{const box=svg.getBoundingClientRect();if(box.top<innerHeight&&box.bottom>0&&document.getElementById('v-a').classList.contains('on'))go((cur+1)%4)},2600);bt.forEach(b=>b.addEventListener('click',()=>clearInterval(auto)))})();
/* B: scoreboard */
const DATA={TRA:[101,20],DMT:[52,12],TUM:[59,10]};let curK='TRA';
const bn=document.getElementById('bnum');let shown=0;
function setBoard(k,force){curK=k;const to=DATA[k][0],from=shown,t0=performance.now(),D=(force||RM)?1:900;(function f(t){const q=Math.min(1,(t-t0)/D),e=1-Math.pow(1-q,3);shown=Math.round(from+(to-from)*e);bn.textContent=shown;if(q<1)requestAnimationFrame(f)})(t0);if(force){shown=to;bn.textContent=to}
document.getElementById('bnat').textContent=DATA[k][1];document.getElementById('bapp').textContent=k;document.querySelectorAll('.chip').forEach(c=>c.classList.toggle('on',c.dataset.k===k))}
document.querySelectorAll('.chip').forEach(c=>c.onclick=()=>{setBoard(c.dataset.k);setSpring(['TRA','DMT','TUM'].indexOf(c.dataset.k))});
/* B: spring slider */
const sp=document.querySelector('.spring'),kn=sp.querySelector('.sknob'),coil=sp.querySelector('#coil'),coilB=sp.querySelector('#coilB'),hk=sp.querySelector('#hk'),labs=[...sp.querySelectorAll('.sph span')];let sx=0;
function snaps(){const w=sp.clientWidth-60;return [.42,.66,.9].map(f=>30+w*f)}
function drawCoil(x){const w=sp.clientWidth-60,X=(x-30)/w*1000,n=13,a0=60,a1=X-40,st=(a1-a0)/n,sx2=w/1000;let back='',front='';const rx=Math.max(3,st*.5);
for(let i=0;i<=n;i++){const c=a0+st*i;back+=`M${c-rx} 40 A${rx} 24 0 0 1 ${c+rx} 40 `;front+=`M${c+rx} 40 A${rx} 24 0 0 1 ${c-rx} 40 `}
coil.setAttribute('d',front);coilB.setAttribute('d',back);hk.setAttribute('d',`M22 40 H${a0-rx} M${a1+rx} 40 H${X}`);kn.style.left=x+'px';
const s=snaps();labs.forEach((l,i)=>l.style.left=s[i]+'px')}
function setSpring(i,anim=true){const tx=snaps()[i],x0=sx,t0=performance.now();labs.forEach((l,j)=>l.classList.toggle('on',j===i));const k=['TRA','DMT','TUM'][i];document.querySelectorAll('.appb').forEach(b=>b.classList.toggle('on',b.dataset.k===k));if(curK!==k)setBoard(k);
(function f(t){const q=Math.min(1,(t-t0)/600),e=RM?1:1-Math.pow(1-q,3)*Math.cos(q*9);sx=x0+(tx-x0)*e;drawCoil(sx);if(q<1&&anim)requestAnimationFrame(f);else{sx=tx;drawCoil(sx)}})(t0)}
function layoutSpring(){sx=snaps()[['TRA','DMT','TUM'].indexOf(curK)];drawCoil(sx)}
let drag=false;kn.addEventListener('pointerdown',e=>{drag=true;kn.setPointerCapture(e.pointerId)});
kn.addEventListener('pointermove',e=>{if(!drag)return;const r=sp.getBoundingClientRect(),s=snaps();sx=Math.max(s[0]-80,Math.min(s[2]+20,e.clientX-r.left));drawCoil(sx)});
kn.addEventListener('pointerup',()=>{drag=false;const s=snaps();let b=0;s.forEach((v,i)=>{if(Math.abs(v-sx)<Math.abs(s[b]-sx))b=i});setSpring(b)});
kn.addEventListener('keydown',e=>{const i=['TRA','DMT','TUM'].indexOf(curK);if(e.key==='ArrowRight')setSpring(Math.min(2,i+1));if(e.key==='ArrowLeft')setSpring(Math.max(0,i-1))});
labs.forEach((l,i)=>l.onclick=()=>setSpring(i));addEventListener('resize',layoutSpring);
/* B: runner on track */
document.querySelectorAll('#v-b .sq').forEach(q=>{const r=q.closest('.trk').querySelector('.runner');q.addEventListener('input',()=>{const n=q.value.length;r.style.left=(30+Math.min(n,24)*16)+'px';r.style.transform='rotate('+(n*180)+'deg)'})});
/* C: arena */
(function(){const ar=document.querySelector('.arena'),aps=[...ar.querySelectorAll('.ap')],inf=[...document.querySelectorAll('.ainfo')];let i=0,user=false;
function sel(k){ar.classList.add('sel');aps.forEach(a=>a.classList.toggle('on',a.dataset.k===k));inf.forEach(a=>a.classList.toggle('on',a.dataset.k===k))}
aps.forEach(a=>{a.addEventListener('mouseenter',()=>{user=true;sel(a.dataset.k)});a.addEventListener('click',()=>{user=true;sel(a.dataset.k)});a.addEventListener('focus',()=>{user=true;sel(a.dataset.k)})});
sel('TRA');setInterval(()=>{if(user||RM)return;i=(i+1)%3;sel(['TRA','DMT','TUM'][i])},3200)})();
setBoard('TRA',true);sv();layoutSpring();
'''
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Home mockups · Athletes' Commission</title>
<meta name="claude:search" content="Three interactive home page mockups for a trampoline athletes' commission website, built on a blue trampoline-bed landing. A: the bed dents and bounces under the cursor, a tumbling-track scroll bar and a double mini-trampoline proposal path. B: a score display with rolling numbers, a steel spring slider to choose the apparatus and judge score news cards. C: a top-down competition floor where each apparatus can be selected.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{XCSS}</style></head><body>
{HEADER}<main>{A}{Bv}{C}</main>
<footer><div class="fin"><div><b>Athletes' Commission</b><br>An independent project by the athletes, for the athletes.</div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Mockup · content to be confirmed</div></div></footer>
<nav class="switch" aria-label="Mockup"><span class="sl">Home</span><a href="#a" data-v="a">A · Bounce</a><a href="#b" data-v="b">B · Scoreboard</a><a href="#c" data-v="c">C · Arena</a></nav>
<script>{JS}</script></body></html>'''
os.makedirs(paths.WORK+'mock',exist_ok=True)
open(paths.WORK+'mock/index.html','w').write(html)
print(len(html))

# ---------- FINAL: A (Bounce) + Arena section ----------
SLUG={'TRA':'trampoline','DMT':'double-mini','TUM':'tumbling'}
arena_nav=(arena.replace('<button class="ap apTRA on" data-k="TRA">','<a class="ap apTRA on" data-k="TRA" href="#trampoline" aria-label="Open the trampoline page">')
 .replace('<button class="ap apDMT" data-k="DMT">','<a class="ap apDMT" data-k="DMT" href="#double-mini" aria-label="Open the double mini-trampoline page">')
 .replace('<button class="ap apTUM" data-k="TUM">','<a class="ap apTUM" data-k="TUM" href="#tumbling" aria-label="Open the tumbling page">')
 .replace('</button>','</a>'))
ainf=''.join(f"""<div class="appb{" on" if k=="TRA" else ""}" data-k="{k}"><div class="kick">{k}</div><h3>{DATA[k][2]}</h3>
<p>History, records, reference athletes, statistics and news for {DATA[k][2].lower()}.</p>
<div class="arow2"><div><b>{DATA[k][0]}</b><span>seniors 2026</span></div><div><b>{DATA[k][1]}</b><span>nations</span></div></div>
<a class="btn navy" href="#{SLUG[k]}" style="margin-top:18px">Enter the {DATA[k][2].lower()} page →</a></div>""" for k in DATA)
ARSEC=f"""<section class="block"><div class="sh"><div><div class="kick">Explore by apparatus</div><h2 style="margin-top:8px">Step onto the floor</h2></div></div>
<div class="arsec"><div class="arleft">{arena_nav}{HINT("Click an apparatus to open its page")}</div><div class="arright glw">{ainf}</div></div></section>"""
APPC={'TRA':'tra','DMT':'dmt','TUM':'tum'}
mini=''.join(f'<a class="mini" href="#"><span class="mav m{APPC[k]}"><span class="av2"></span></span><span><b>Member name</b><small>{k} · POR</small></span></a>' for k in ['TRA','TRA','DMT','DMT','TUM','TUM'])
COMSEC=f"""<section class="block"><div class="comsmall"><div class="chead"><div><div class="kick">The Commission</div><h3>Six athletes, two per apparatus</h3></div><a class="more" href="#">How we work →</a></div><div class="minis">{''.join(member(k) for k in ['TRA','TRA','DMT','DMT','TUM','TUM'])}</div></div></section>"""
FINAL=A.replace(MEMSEC+NEWSSEC,ARSEC+NEWSSEC+COMSEC).replace('<div class="var" id="v-a">','<div class="var on" id="v-a">')
FCSS=XCSS+r'''
.arsec{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:28px;align-items:start}
.arleft{position:sticky;top:110px;display:grid;gap:14px}
.arleft .hint{color:#0f23a0;background:#fff;border-color:#dbe2f5;justify-self:start}
.arsec{grid-template-columns:minmax(0,1.5fr) minmax(0,1fr)!important}
.arright{border-radius:24px;padding:26px}.arright h3{font-size:40px;margin-top:6px}
.dbed{background-size:6px 6px!important}.arright p{color:#3b4570;line-height:1.5;margin:10px 0 16px}
.ap{text-decoration:none}
.comsmall{display:grid;grid-template-columns:1fr;gap:18px;background:#fff;border-radius:24px;padding:22px 26px;box-shadow:0 18px 40px -30px rgba(0,15,60,.5)}
.comsmall h3{font-size:28px;margin:6px 0 8px}
.chead{display:flex;justify-content:space-between;align-items:end}
.minis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px}.minis .mcard{zoom:.5}
.mini{display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px;font-size:13px}
.mini b{display:block;font-weight:700}.mini small{color:#5a6490;font-size:11px;font-weight:600;letter-spacing:.06em}
.mav{width:64px;height:64px;border-radius:50%;padding:4px;display:block}
.mtra{background:linear-gradient(#e60046,#e60046) 0 30%/100% 2px no-repeat,linear-gradient(#e60046,#e60046) 0 70%/100% 2px no-repeat,repeating-linear-gradient(0deg,#cfd6ea 0 1px,#fff 1px 4px),#fff;box-shadow:0 0 0 3px #1f4fd8}
.mdmt{background:linear-gradient(90deg,#1f4fd8 0 40%,#fff 40% 60%,#1f4fd8 60%)}
.mtum{background:linear-gradient(#fff,#fff) 0 50%/100% 3px no-repeat,#d81e3a}
.av2{display:block;width:100%;height:100%;border-radius:50%;background:#c9d3f2 url(DUOURL) center 12%/150% auto no-repeat}
@media (max-width:1240px){.minis{grid-template-columns:repeat(3,minmax(0,1fr))}}@media (max-width:680px){.minis{grid-template-columns:repeat(2,minmax(0,1fr))}}
.arena{height:400px}
.apphead{display:flex;justify-content:space-between;align-items:end;gap:20px;margin-bottom:16px}
.apphead h3{font-size:44px;margin-top:6px}
.arow2{display:flex;gap:10px}.arow2 div{background:#fff;border-radius:14px;padding:10px 14px;box-shadow:0 10px 24px -18px rgba(0,15,60,.5)}
.arow2 b{display:block;font-family:'Barlow Condensed';font-size:32px;line-height:1;color:#0f23a0}.arow2 span{font-size:12px;color:#5a6490}
.appb.on{display:block}
@media (max-width:1240px){.arsec{grid-template-columns:1fr}.arleft{position:static}}
'''
FCSS=FCSS.replace('DUOURL',DUO)
js=JS
a=js.index('/* B: scoreboard */'); b=js.index('/* C: arena */'); js=js[:a]+js[b:]
js=js.replace("inf=[...document.querySelectorAll('.ainfo')]","inf=[...document.querySelectorAll('.appb')]")
js=js.replace("setBoard('TRA',true);sv();layoutSpring();","")
js=re.sub(r"const V=\['a','b','c'\];\nfunction sv\(\)\{.*?\}\naddEventListener\('hashchange',sv\);\n","",js,flags=re.S)
fh=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Home · Athletes' Commission</title>
<meta name="claude:search" content="Interactive home page mockup for a trampoline athletes' commission website: a blue trampoline-bed hero that dents and bounces under the cursor, a tumbling-track scroll bar and search, a double mini-trampoline path for proposals, and a top-down competition floor to pick an apparatus and see its two members.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{FCSS}</style></head><body>
{HEADER}<main>{FINAL}</main>
<footer><div class="fin"><div><b>Athletes' Commission</b><br>An independent project by the athletes, for the athletes.</div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Mockup · content to be confirmed</div></div></footer>
<script>{js}</script></body></html>'''
os.makedirs(paths.WORK+'homefinal',exist_ok=True)
open(paths.WORK+'homefinal/index.html','w').write(fh)
print('final',len(fh))
