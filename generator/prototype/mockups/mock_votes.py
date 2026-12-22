# Hall of Fame classes (K1, K2) and voting page (V1 tracks, V2 scoreboard, V3 springs): visual options
import paths
import io, contextlib, os
G={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(paths.PROTO+'mockups/mock_hof.py').read(),G)
S=G['S']; CSS=G['CSS']; HCSS=G['HCSS']; HINT=G['HINT']; phero=S['phero']; LOGO=S['LOGO']
portrait=G['portrait']; data=G['data']; panel=G['panel']; banner=G['banner']; APN=G['APN']
NAV=['Home','Vision & Roadmap','Statistics','TRA','DMT','TUM','Hall of Fame','Votes','Commission','News']
def header(on): return f'''<header class="top clear"><div class="top-in"><a class="brand" href="#"><span class="mark">{LOGO}</span><span class="bname">Athletes' Commission<small>Trampoline · DMT · Tumbling</small></span></a>
<nav class="nav hfnav">{''.join(f'<a href="#" class="{"on" if t==on else ""}">{t}</a>' for t in NAV)}</nav><a class="btn red cta" href="#">Submit a proposal</a></div></header>'''
FLOOR='<div class="hfloor"><i class="b-pad pad"></i><i class="meshsoft"></i><i class="redline"></i></div>'
HH=lambda pre:phero(pre,'Hall of Fame','The athletes who<br>raised the bar','The gymnasts who shaped trampoline, double mini-trampoline and tumbling in Europe. One new class every year, voted by the athletes.')
VH=lambda pre:phero(pre,'Votes','Your vote,<br>our mandate','The commission asks, the athletes answer. Every result goes with our proposals to the Trampoline Committee.')
KS=['tra','dmt','tum','tra']
def ghost(k): return f'''<span class="ban ghost {k}"><i class="rope"></i><i class="rope r"></i><span class="cloth"><span class="bhead">{'Double mini' if k=='dmt' else APN[k]}</span><span class="q">?</span><span class="bname2">To be voted</span><span class="bmeta">Nominees open</span></span></span>'''
def cls(year,i0,on=False): return ''.join(banner(i0+i,k,'Class of '+year).replace(' on"','"') if not(on and i==0) else banner(i0+i,k,'Class of '+year) for i,k in enumerate(KS))
def wrapK(v,on,kick,title,hint,body):
    return f'''<div class="var{" on" if on else ""}" id="v-{v}" data-hf data-head="Hall of Fame">{HH('h'+v)}<div class="wrap"><section class="block" style="padding-top:44px">
<div class="sh"><div><div class="kick">{kick}</div><h2 style="margin-top:8px">{title}</h2></div>{HINT(hint)}</div>{body}</section></div></div>'''
# K1: class picker (bibs), one class in the arena at a time
ytabs=''.join(f'<button class="ybib{" on" if i==0 else ""}" data-y="{y}"><small>Class of</small><b>{y}</b><em>{s}</em></button>' for i,(y,s) in enumerate([('2027','4 athletes'),('2028','Voting open'),('2029','Coming')]))
K1=wrapK('k1',True,'Classes · option 1','One class in the arena at a time','Pick a class, then a banner',
 f'''<div class="ytabs">{ytabs}</div><div class="hall kh"><div class="truss"></div><div class="lights"></div>
<div class="bans kb on" data-y="2027">{cls('2027',0,True)}</div><div class="bans kb" data-y="2028">{''.join(ghost(k) for k in KS)}<a class="votecta" href="#"><b>Voting is open</b><span>Choose who enters the Class of 2028</span><i class="btn red">Vote now</i></a></div>
<div class="bans kb" data-y="2029"><div class="soon"><b>Class of 2029</b><span>Nominations open after the 2028 class is announced.</span></div></div>{FLOOR}</div>{panel("wide").replace("1960s","Class of 2027")}''')
# K2: every class has its own row of rafters
def row(year,inner,note): return f'<div class="hall krow"><div class="truss"></div><div class="lights"></div><div class="yside"><small>Class of</small><b>{year}</b><span>{note}</span></div><div class="bans kb2">{inner}</div></div>'
K2=wrapK('k2',False,'Classes · option 2','Every class has its own row of rafters','Scroll down the years, pick a banner',
 row('2028',''.join(ghost(k) for k in KS),'Voting open · <a href="#">Vote now →</a>')+row('2027',cls('2027',0,True),'4 athletes')+panel("wide").replace("1960s","Class of 2027"))

# ---- votes
POLLS=[('hof','Hall of Fame','Who should enter the Class of 2028?','Trampoline nominees','voted',[('Athlete A',41),('Athlete B',27),('Athlete C',19),('Athlete D',13)],0,'Closes in 12 days'),
 ('comp','Competitions','Example question about the competition format','Example poll','open',[('Option one',48),('Option two',33),('No opinion',19)],None,'Closes in 5 days'),
 ('media','Visibility & media','What should we show more of?','Example poll','closed',[('Live streams',52),('Athlete stories',31),('Routine breakdowns',17)],0,'Closed · result sent to the commission')]
TG={'hof':'#e60046','comp':'#0f23a0','media':'#1f4fd8','ath':'#000f3c'}
def phead(t,tl,q,sub,st,foot):
    lab={'voted':'You voted','open':'Open','closed':'Closed'}[st]
    return f'<div class="phd"><span class="tg" style="background:{TG[t]}">{tl}</span><span class="stt {st}">{lab}</span></div><h3>{q}</h3><div class="psub">{sub}</div>'
def spring(n=13):
    a0,a1=30,985; st=(a1-a0)/n; rx=st*.5; back=front=''
    for i in range(n+1):
        c=a0+st*i; back+=f'M{c-rx:.1f} 20 A{rx:.1f} 15 0 0 1 {c+rx:.1f} 20 '; front+=f'M{c+rx:.1f} 20 A{rx:.1f} 15 0 0 1 {c-rx:.1f} 20 '
    return f'<svg viewBox="0 0 1000 40" preserveAspectRatio="none" aria-hidden="true"><path d="{back}" fill="none" stroke="#5b6170" stroke-width="2.6" vector-effect="non-scaling-stroke"/><path d="{front}" fill="none" stroke="#c9ced9" stroke-width="3.4" stroke-linecap="round" vector-effect="non-scaling-stroke"/><path d="{front}" fill="none" stroke="#fff" stroke-width="1.2" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>'
def opt(style,l,p,mine,win):
    c=(' mine' if mine else '')+(' win' if win else '')
    if style=='t': return f'<button class="lane{c}" style="--p:{p}%;--n:{p}"><i class="fill"></i><span class="lb">{l}</span><em><b>{p}</b>%</em></button>'
    if style=='s': return f'<button class="srow{c}" style="--p:{p}%;--n:{p}"><b>{l}</b><i class="bar"><i></i></i><em>{p}</em></button>'
    return f'<button class="spo{c}" style="--p:{p}%;--n:{p}"><span class="sl">{l}</span><span class="sline"><i class="spad"></i><span class="sp">{spring()}</span><i class="knob"></i><em>{p}%</em></span></button>'
def polls(style):
    out=''
    for t,tl,q,sub,st,ops,mine,foot in POLLS:
        o=''.join(opt(style,l,p,st=='voted' and i==mine,st=='closed' and i==0) for i,(l,p) in enumerate(ops))
        out+=f'<article class="poll p{style} {"" if st=="open" else "voted"} {st}" data-t="{t}">{phead(t,tl,q,sub,st,foot)}<div class="opts">{o}</div><div class="pfoot"><span>{foot}</span><span>Verified athletes only</span></div></article>'
    return out
tchips=''.join(f'<button class="chip2{" on" if k=="all" else ""}" data-t="{k}"><i style="background:{c}"></i>{n}</button>' for k,n,c in [('all','All themes','linear-gradient(90deg,#e60046 33%,#0f23a0 33% 66%,#1f4fd8 66%)'),('hof','Hall of Fame',TG['hof']),('comp','Competitions',TG['comp']),('media','Visibility & media',TG['media']),('ath','Athletes',TG['ath'])])
NOTE='<div class="disclaim"><i></i>Prototype: questions and percentages are examples. Real votes need a login so each athlete votes once.</div>'
def wrapV(v,kick,title,hint,style):
    return f'''<div class="var" id="v-{v}" data-head="Votes">{VH('h'+v)}<div class="wrap"><section class="block" style="padding-top:44px">
<div class="sh"><div><div class="kick">{kick}</div><h2 style="margin-top:8px">{title}</h2></div>{HINT(hint)}</div><div class="filt">{tchips}</div><div class="pgrid">{polls(style)}</div>{NOTE}</section></div></div>'''
V1=wrapV('v1','Votes · option 1','Every answer runs down the track','Pick an answer to vote','t')
V2=wrapV('v2','Votes · option 2','Results on the scoreboard','Pick an answer to vote','s')
V3=wrapV('v3','Votes · option 3','The more votes, the more the spring stretches','Pick an answer to vote','p')

# ---- V4 (Pedro, 19/12): springs for trampoline, DMT and general polls; the tumbling track for tumbling polls
POLLS4=[('hof','Hall of Fame','Class of 2028 · Trampoline','Who should enter?','voted',[('Athlete A',41),('Athlete B',27),('Athlete C',19),('Athlete D',13)],0,'Closes in 12 days','p','tra'),
 ('hof','Hall of Fame','Class of 2028 · Double mini','Who should enter?','open',[('Athlete A',38),('Athlete B',34),('Athlete C',28)],None,'Closes in 12 days','p','dmt'),
 ('hof','Hall of Fame','Class of 2028 · Tumbling','Who should enter?','voted',[('Athlete A',44),('Athlete B',31),('Athlete C',25)],1,'Closes in 12 days','t','tum'),
 ('comp','Competitions','Example question about the competition format','Example poll · all apparatus','open',[('Option one',48),('Option two',33),('No opinion',19)],None,'Closes in 5 days','p','all'),
 ('comp','Competitions','Example question for tumbling finals','Example poll','open',[('Option one',55),('Option two',45)],None,'Closes in 5 days','t','tum'),
 ('media','Visibility & media','What should we show more of?','Example poll · all apparatus','closed',[('Live streams',52),('Athlete stories',31),('Routine breakdowns',17)],0,'Closed · result sent to the commission','p','all')]
def polls4():
    out=''
    for t,tl,q,sub,st,ops,mine,foot,style,app in POLLS4:
        o=''.join(opt(style,l,p,st=='voted' and i==mine,st=='closed' and i==0) for i,(l,p) in enumerate(ops))
        at='' if app=='all' else f'<span class="tg {app}" style="margin-left:6px">{app.upper()}</span>'
        out+=f'<article class="poll p{style} {"" if st=="open" else "voted"} {st}" data-t="{t}">{phead(t,tl,q,sub,st,foot).replace("</span><span class=\"stt",at+"</span><span class=\"stt",1) if False else phead(t,tl,q,sub,st,foot).replace("<span class=\"stt",at+"<span class=\"stt",1)}<div class="opts">{o}</div><div class="pfoot"><span>{foot}</span><span>Verified athletes only</span></div></article>'
    return out
V4=f"""<div class="var" id="v-v4" data-head="Votes">{VH('hv4')}<div class="wrap"><section class="block" style="padding-top:44px">
<div class="sh"><div><div class="kick">Votes · springs and track</div><h2 style="margin-top:8px">Springs for trampoline and double mini, the track for tumbling</h2></div>{HINT('Pick an answer to vote')}</div><div class="filt">{tchips}</div><div class="pgrid">{polls4()}</div>{NOTE}</section></div></div>"""
XCSS=r'''
.hfnav a{padding:8px 9px;font-size:15px}
[data-head] .hint{color:#0f23a0;background:#fff;border-color:#dbe2f5;margin:0}
/* classes */
.ytabs{display:flex;gap:12px;margin-bottom:20px;flex-wrap:wrap}
.ybib{border:2px solid #000f3c;background:#fff;border-radius:10px;padding:10px 22px 8px;cursor:pointer;text-align:center;color:#000f3c;font:inherit;min-width:150px}
.ybib small{display:block;font:800 11px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase}
.ybib b{display:block;font:italic 900 46px/1 'Barlow Condensed';color:#e60046}
.ybib em{display:block;font:600 12px 'Inter Tight';font-style:normal;color:#5a6490;margin-top:2px}
.ybib.on{background:#000f3c;color:#fff}.ybib.on b{color:#fff}.ybib.on em{color:#aab6e0}
.kh .kb{display:none;justify-content:center;gap:30px}.kh .kb.on{display:flex}
.ban.ghost{cursor:default}.ban.ghost .cloth{background:rgba(255,255,255,.14);color:#fff;padding-bottom:60px}
.ban.ghost .bhead{opacity:.85}.ban.ghost .q{display:grid;place-items:center;height:150px;border-radius:8px;border:2px dashed rgba(255,255,255,.55);font:italic 900 90px 'Barlow Condensed';color:#fff}
.ban.ghost .bmeta{color:#c9d2ef}.ban.ghost:hover{transform:none}
.votecta{align-self:center;display:flex;flex-direction:column;gap:6px;max-width:230px;color:#fff;margin-left:10px}
.votecta b{font:italic 900 40px/1 'Barlow Condensed';text-transform:uppercase}.votecta span{font-size:14px;color:#c9d2ef}.votecta .btn{align-self:flex-start;margin:10px 0 0;font-style:normal}
.soon{margin:auto;text-align:center;color:#fff}.soon b{display:block;font:italic 900 70px/1 'Barlow Condensed';text-transform:uppercase}.soon span{color:#c9d2ef;font-size:15px}
.krow{height:470px;margin-bottom:22px}
.yside{position:absolute;left:40px;top:120px;color:#fff;width:230px}
.yside small{display:block;font:800 13px 'Inter Tight';letter-spacing:.18em;text-transform:uppercase;color:#9fb2ff}
.yside b{display:block;font:italic 900 130px/.9 'Barlow Condensed'}
.yside span{display:block;margin-top:10px;font-size:14px;font-weight:600;color:#c9d2ef}.yside a{color:#fff;text-decoration:underline}
.kb2{left:290px;bottom:0;gap:22px;padding:0 30px 0 0}
.kb2 .ban{zoom:.86}
/* votes: shared */
.pgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;align-items:start}
.poll{background:#fff;border-radius:26px;padding:26px;box-shadow:0 22px 44px -30px rgba(0,15,60,.55)}
.poll.hide{display:none}
.phd{display:flex;align-items:center}.phd .stt{margin-left:auto}
.stt{font:800 12px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#5a6490;display:flex;align-items:center;gap:7px}
.stt:before{content:"";width:8px;height:8px;border-radius:50%;background:#aab1c0}.stt.open:before{background:#18a957}.stt.voted:before{background:#e60046}
.poll h3{font-size:30px;margin:16px 0 4px;color:inherit}
.psub{font-size:13px;font-weight:600;color:#5a6490}
.opts{margin-top:18px;display:grid;gap:10px}
.opts button{font:inherit;color:inherit;cursor:pointer;border:0;text-align:left;width:100%}
.pfoot{display:flex;justify-content:space-between;gap:10px;margin-top:18px;padding-top:14px;border-top:1px solid rgba(0,15,60,.1);font-size:12px;font-weight:600;color:#5a6490}
/* V1 tracks */
.lane{position:relative;height:56px;border-radius:8px;background:#e6ebf7;overflow:hidden;display:flex;align-items:center;padding:0}
.lane .fill{position:absolute;left:0;top:0;bottom:0;width:calc((100% - 84px)*var(--n)/100);background:linear-gradient(180deg,transparent 46%,#fff 46% 54%,transparent 54%),repeating-linear-gradient(90deg,transparent 0 58px,rgba(90,0,20,.22) 58px 59px),linear-gradient(180deg,#a8142c 0 5px,#d81e3a 5px calc(100% - 5px),#a8142c calc(100% - 5px));transition:width .7s cubic-bezier(.2,.8,.2,1)}
.lane .lb{position:relative;margin-left:9px;background:#fff;padding:7px 12px;border-radius:7px;font-weight:700;font-size:14px;box-shadow:0 4px 10px -4px rgba(0,15,60,.4)}
.lane em{position:absolute;right:0;top:0;bottom:0;width:84px;display:grid;place-items:center;grid-auto-flow:column;justify-content:center;gap:2px;background:linear-gradient(180deg,#2c5cf0,#1a44c6);color:#fff;font:700 13px 'Inter Tight';font-style:normal}
.lane em b{font:italic 900 30px/1 'Barlow Condensed'}
.lane.mine{box-shadow:0 0 0 3px #000f3c}.lane.mine .lb:after{content:" ✓"}
.poll:not(.voted) .lane .fill{width:0}.poll:not(.voted) .lane em b{display:none}.poll:not(.voted) .lane em{font-size:0}.poll:not(.voted) .lane em:after{content:"Vote";font:800 16px 'Barlow Condensed';letter-spacing:.1em;text-transform:uppercase}
/* V2 scoreboard */
.poll.ps{background:#000f3c;color:#fff}.ps .psub,.ps .stt,.ps .pfoot{color:#aab6e0}.ps .pfoot{border-top-color:rgba(255,255,255,.14)}
.srow{display:grid;grid-template-columns:1fr 64px;gap:4px 12px;align-items:center;background:rgba(255,255,255,.06);border-radius:12px;padding:12px 14px}
.srow b{font:700 16px 'Inter Tight'}
.srow em{grid-row:1/3;grid-column:2;text-align:right;font:italic 900 46px/1 'Barlow Condensed';font-style:italic;color:#fff}
.srow .bar{display:block;height:8px;background:radial-gradient(circle,rgba(255,255,255,.22) 1.6px,transparent 2px) 0 0/8px 8px}
.srow .bar i{display:block;height:100%;width:var(--p);background:radial-gradient(circle,#fff 1.8px,transparent 2.2px) 0 0/8px 8px;transition:width .7s}
.srow.mine{box-shadow:inset 0 0 0 2px #e60046}.srow.mine em,.srow.win em{color:#ff4d82}.srow.mine .bar i,.srow.win .bar i{background-image:radial-gradient(circle,#ff4d82 1.8px,transparent 2.2px)}
.poll:not(.voted) .srow .bar i{width:0}.poll:not(.voted) .srow em{font-size:0}.poll:not(.voted) .srow em:after{content:"– –";font:italic 900 34px 'Barlow Condensed';color:#5a6aa8}
/* V3 springs */
.spo{background:none;padding:0}
.sl{display:block;font-weight:700;font-size:14px;margin-bottom:2px}
.sline{position:relative;display:flex;align-items:center;height:40px;padding-right:70px}
.spad{width:14px;height:34px;border-radius:4px;background:linear-gradient(180deg,#2c5cf0,#1a44c6);flex:none}
.sp{display:block;height:40px;width:calc(var(--p)*1.6);max-width:100%;min-width:40px;transition:width .8s cubic-bezier(.3,1.6,.5,1)}
.sp svg{width:100%;height:100%;display:block;overflow:visible}
.knob{width:26px;height:26px;border-radius:50%;background:#fff;border:3px solid #000f3c;flex:none;margin-left:-4px;box-shadow:0 6px 12px -5px rgba(0,15,60,.6)}
.sline em{margin-left:10px;font:italic 900 28px/1 'Barlow Condensed';font-style:italic;color:#000f3c}
.spo.mine .knob,.spo.win .knob{background:#e60046;border-color:#e60046}.spo.mine .sl:after{content:" · your vote";color:#e60046}
.poll:not(.voted) .sp{width:40px}.poll:not(.voted) .sline em{font-size:0}.poll:not(.voted) .sline em:after{content:"Pull to vote";font:800 14px 'Barlow Condensed';letter-spacing:.1em;text-transform:uppercase;color:#1f4fd8}
@media (max-width:1240px){.pgrid{grid-template-columns:1fr}.yside{position:relative;left:auto;top:auto;padding:90px 24px 0;width:auto}.yside b{font-size:80px}.krow{height:auto;padding-bottom:20px}.kb2{position:relative;left:auto;top:auto;bottom:auto;padding:10px 18px 0;margin-top:10px}.kh .kb.on{justify-content:flex-start}}
@media (max-width:680px){[data-head] .sh{display:block}[data-head] .sh .hint{margin-top:12px}.vsw button{padding:8px 9px;font-size:14px}.ybib{min-width:0;flex:1;padding:8px 6px}.ybib b{font-size:34px}.poll{padding:20px}.poll h3{font-size:26px}}
'''
JS=r'''
if(/shot/.test(location.search))document.documentElement.classList.add('shot');
const T=document.querySelector('.top');function tc(){T.classList.toggle('clear',scrollY<40)}addEventListener('scroll',tc);tc();
const sw=[...document.querySelectorAll('.vsw button')];function show(v){document.querySelectorAll('.var').forEach(x=>{const on=x.id==='v-'+v;x.classList.toggle('on',on);if(on)document.querySelectorAll('.hfnav a').forEach(a=>a.classList.toggle('on',a.textContent===x.dataset.head))});sw.forEach(b=>b.classList.toggle('on',b.dataset.v===v));scrollTo(0,0);tc()}
sw.forEach(b=>b.onclick=()=>show(b.dataset.v));const q=/[?&]v=(\w+)/.exec(location.search);if(q)show(q[1]);
/* hall of fame banners */
document.querySelectorAll('[data-hf]').forEach(root=>{const items=[...root.querySelectorAll('button[data-i]')],p=root.querySelector('.hfpanel');
function pick(el){items.forEach(x=>x.classList.toggle('on',x===el));const k=el.dataset.k;p.querySelector('.pk').className='tg pk '+k;p.querySelector('.pk').textContent=k.toUpperCase();p.querySelector('.papp').textContent=el.dataset.app;p.querySelector('.pera').textContent=el.dataset.era;p.querySelector('.hfp').outerHTML=el.querySelector('.hfp').outerHTML}
items.forEach(el=>el.addEventListener('click',()=>pick(el)));
root.querySelectorAll('.ybib').forEach(b=>b.onclick=()=>{root.querySelectorAll('.ybib').forEach(x=>x.classList.toggle('on',x===b));root.querySelectorAll('.kb').forEach(s=>s.classList.toggle('on',s.dataset.y===b.dataset.y));p.style.display=b.dataset.y==='2027'?'':'none'})});
const y=/[?&]y=(\d+)/.exec(location.search);if(y)document.querySelector('.ybib[data-y="'+y[1]+'"]').click();
/* votes */
document.querySelectorAll('.poll').forEach(p=>p.querySelectorAll('.opts button').forEach(b=>b.onclick=()=>{if(p.classList.contains('closed'))return;p.querySelectorAll('.opts button').forEach(x=>x.classList.toggle('mine',x===b));p.classList.add('voted');const s=p.querySelector('.stt');s.className='stt voted';s.textContent='You voted'}));
document.querySelectorAll('.var').forEach(v=>v.querySelectorAll('.chip2[data-t]').forEach(c=>c.onclick=()=>{v.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===c));v.querySelectorAll('.poll').forEach(p=>p.classList.toggle('hide',c.dataset.t!=='all'&&p.dataset.t!==c.dataset.t))}));
'''
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hall of Fame classes and votes · options</title>
<meta name="claude:search" content="Visual options for an athletes' commission website in trampoline, double mini-trampoline and tumbling: two ways to show Hall of Fame classes by year with banners in the arena roof, and three voting pages where results appear as tumbling tracks, a scoreboard or stretching steel springs.">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;0,900;1,800;1,900&family=Inter+Tight:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{HCSS}{XCSS}</style></head><body>
{header('Hall of Fame')}<div class="vsw" role="tablist" aria-label="Options"><button class="on" data-v="k1">Classes 1</button><button data-v="k2">Classes 2</button><button data-v="v1">Votes 1</button><button data-v="v2">Votes 2</button><button data-v="v3">Votes 3</button><button data-v="v4">Votes final</button></div>
<main>{K1}{K2}{V1}{V2}{V3}{V4}</main>
<footer><div class="fin"><div><b>Trampoline Athletes' Commission</b><br>An independent project by the athletes, for the athletes.</div><div>Trampoline · Double mini-trampoline · Tumbling</div><div>Prototype · content to be confirmed</div></div></footer>
<script>{JS}</script></body></html>'''
os.makedirs(paths.WORK+'votes',exist_ok=True); open(paths.WORK+'votes/index.html','w').write(html); print('votes',len(html))
