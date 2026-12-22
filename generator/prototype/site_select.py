# Athlete card as a SELECT SCREEN (Pedro, 20/12): character-select style for EVERY athlete; retired athletes ("legends") get the golden card.
# Rule: the stage is the apparatus of the athlete's own discipline (trampoline / double mini / tumbling track). Class prefix: sx.
# apply(SD) patches the JS/CSS strings of site_data.py. site_full.py runs it right after site_data.py.
import paths
import read_rules
from record_periods import compulsory_names, period_of
FIG='''<svg class="sx-fig" viewBox="0 0 200 520" aria-hidden="true"><g fill="currentColor"><circle cx="100" cy="62" r="27"/><path d="M78 100Q100 90 122 100L132 214Q134 262 122 286L78 286Q66 262 68 214Z"/>
<path d="M80 104Q60 86 54 40Q52 18 60 10Q70 14 70 40Q74 76 94 96Z"/><path d="M120 104Q140 86 146 40Q148 18 140 10Q130 14 130 40Q126 76 106 96Z"/>
<path d="M78 280L100 280L98 390Q97 450 94 500L74 500Q72 446 74 390Z"/><path d="M100 280L122 280L126 390Q128 446 126 500L106 500Q103 450 102 390Z"/>
<path d="M70 498L96 498L98 512L62 512Z"/><path d="M104 498L130 498L138 512L102 512Z"/></g></svg>'''
_SV='<svg class="sx-stage" viewBox="0 0 800 150" preserveAspectRatio="xMidYMax meet" aria-hidden="true"><ellipse cx="400" cy="140" rx="380" ry="9" fill="rgba(0,10,50,.35)"/>'
_spr=lambda x:f'<path d="M{x} 34h6l2 -5 4 10 4 -10 4 10 4 -10 2 5h6"/>'
# trampoline from the front: frame, springs, bed with red markings, blue pads
TRA=_SV+'''<g stroke="url(#sxst)" stroke-width="8" stroke-linecap="round" fill="none"><path d="M70 40V132M730 40V132M40 134H130M670 134H760M70 96H730"/></g>
<path d="M150 34H650" stroke="url(#sxmesh)" stroke-width="14"/><path d="M330 27V41M470 27V41" stroke="#e60046" stroke-width="3"/>
<g stroke="#c9cfdf" stroke-width="2.4" fill="none">'''+''.join(_spr(x) for x in (92,112,650,670))+'''</g>
<rect x="56" y="22" width="96" height="16" rx="5" fill="#1f4fd8"/><rect x="648" y="22" width="96" height="16" rx="5" fill="#1f4fd8"/></svg>'''
# double mini from the side: mount ramp + flat bed, side pad, legs, OPEN end, landing mat with white zone
DMT=_SV+'''<g stroke="url(#sxst)" stroke-width="7" stroke-linecap="round" fill="none"><path d="M196 84L318 44H520M214 82V132M330 46V132M508 46V132M190 134H240M306 134H356M484 134H534M214 108H508"/></g>
<path d="M204 76L320 37H514" stroke="url(#sxmesh)" stroke-width="11" fill="none" stroke-linejoin="round"/><path d="M392 31V43M440 31V43" stroke="#e60046" stroke-width="3"/>
<path d="M200 90L320 51H516" stroke="#1f4fd8" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="540" y="104" width="240" height="32" rx="5" fill="#1f4fd8"/><rect x="590" y="104" width="120" height="7" fill="#fff"/><rect x="540" y="118" width="240" height="2" fill="rgba(0,15,60,.35)"/></svg>'''
# tumbling track from the side: red track with white line, blue landing mat at the end
TUM=_SV+'''<rect x="30" y="34" width="560" height="16" rx="3" fill="#d81e3a"/><rect x="30" y="34" width="560" height="3" fill="#fff"/><rect x="30" y="50" width="560" height="6" fill="#8f0f24"/>
<g stroke="url(#sxst)" stroke-width="5" stroke-linecap="round">'''+''.join(f'<path d="M{x} 58V132"/>' for x in range(50,600,90))+'''</g><path d="M30 132H590" stroke="url(#sxst)" stroke-width="5"/>
<rect x="596" y="20" width="184" height="36" rx="6" fill="#1f4fd8"/><rect x="596" y="36" width="184" height="2" fill="rgba(0,15,60,.35)"/><rect x="596" y="56" width="184" height="78" rx="4" fill="#173fb4"/></svg>'''
DEFS='<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><pattern id="sxmesh" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#f3f5fc"/><path d="M0 0H8M0 0V8" stroke="#aab4d6" stroke-width="1.2"/></pattern><linearGradient id="sxst" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2e6f2"/><stop offset="1" stop-color="#7f88a6"/></linearGradient></defs></svg>'
CSS='''
.sx-pbe{flex-direction:column;gap:22px}.sx-pbe .grp.xsp{padding-top:14px;border-top:1px dashed rgba(255,255,255,.25)}
.nrh{margin:20px 0 8px;font:800 13px 'Inter Tight';color:#000f3c}.nrh .tg{margin-right:4px}
.nrt td small{display:block;font:500 11px/1.35 'Inter Tight';color:#5b6b8f;margin-top:2px}.nrt td small a{color:#0f23a0;font-weight:700}.nrt tr.xsp td{background:#f3f5fb;color:#5b6b8f}.nrt tr.xsp td b{color:#5b6b8f}.nrt td:first-child{font-weight:700;min-width:150px}
.axtb h3 small{font:600 12px 'Inter Tight';color:#5b6b8f;margin-left:6px;text-transform:none;letter-spacing:0}

/* athlete select screen (sx) */
.sx{position:relative;border-radius:30px;overflow:hidden;background:radial-gradient(90% 70% at 50% 38%,#2f56e6 0,#0f23a0 46%,#000f3c 100%);color:#fff;padding:28px 32px 24px;margin-top:18px;--g1:#fff1b8;--g2:#f0c040;--g3:#b98512}
.sx-hd{display:flex;justify-content:space-between;gap:12px;font:800 12px 'Inter Tight';letter-spacing:.2em;text-transform:uppercase;color:#9fb2ff}
.sx-mid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,380px) minmax(0,1fr);gap:22px;align-items:end;min-height:520px;margin-top:18px}
.sx-nm small{font:800 13px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#9fb2ff}
.sx-nm h3{font:italic 900 clamp(48px,6.2vw,88px)/.86 'Barlow Condensed';text-transform:uppercase;margin:8px 0 14px;color:#fff;font-size:min(var(--fs,88px),13vw)}.sx-nm h3 span{display:block;font-size:.6em;color:#ff4d82;margin-top:4px}
.sx-tags{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:16px}.sx-tag{font:800 11px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;padding:5px 9px;border-radius:6px;background:#1f4fd8;color:#fff}.sx-tag.gh{background:rgba(255,255,255,.16)}.sx-tag.lg{background:linear-gradient(160deg,var(--g1),var(--g2));color:#3a2703}
.sx-md{display:flex;gap:10px;align-items:center}.sx-md span{display:grid;place-items:center;width:52px;height:52px;border-radius:50%;font:italic 900 25px 'Barlow Condensed';color:#000f3c}.sx-md .g{background:linear-gradient(135deg,#ffe08a,#e2a400)}.sx-md .s{background:linear-gradient(135deg,#f1f3f8,#a9b1c6)}.sx-md .b{background:linear-gradient(135deg,#f0bf94,#b86a2c)}.sx-md em{font:700 12px 'Inter Tight';font-style:normal;letter-spacing:.1em;text-transform:uppercase;color:#9fb2ff;margin-left:4px}
.sx-ln{font:600 14px/1.45 'Inter Tight';color:#d5dcf7;margin-top:12px}.sx-ln b{display:block;font:800 11px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#9fb2ff}.sx-ln.oly b{color:#ffb3c8}
.sx-nm .axlink{color:#fff;display:inline-block;margin-top:14px}
.sx-ctr{position:relative;align-self:end}.sx-ctr::before{content:"";position:absolute;left:50%;top:-30px;width:320px;height:500px;transform:translateX(-50%);background:linear-gradient(rgba(255,255,255,.22),transparent 78%);clip-path:polygon(38% 0,62% 0,100% 100%,0 100%)}
.sx-fig{display:block;height:400px;margin:0 auto -24px;position:relative;z-index:1;color:#fff;filter:drop-shadow(0 18px 20px rgba(0,5,40,.6))}.sx-stage{display:block;width:100%}
.sx-tum .sx-fig,.sx-dmt .sx-fig{transform:translateX(-4%)}
.sx-side{align-self:center}.sx-side .a-mid{border-radius:20px;padding:20px 20px 16px;background:#fff;color:#000f3c;margin:0}
.sx-car{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin-top:20px;padding-top:16px;border-top:1px solid rgba(255,255,255,.18)}.sx-car div b{display:block;font:italic 900 28px/1 'Barlow Condensed'}.sx-car div b i{font:700 11px 'Inter Tight';font-style:normal;letter-spacing:.08em;text-transform:uppercase;color:#9fb2ff;margin-left:6px}.sx-car div small{font:700 10.5px/1.3 'Inter Tight';letter-spacing:.1em;text-transform:uppercase;color:#9fb2ff;display:block;margin-top:4px}
.sx-rl{font:800 11px 'Inter Tight';letter-spacing:.18em;text-transform:uppercase;color:#9fb2ff;margin:20px 0 10px}
.sx-ros{display:flex;gap:10px}.sx-rt{flex:1;min-width:0;border:0;cursor:pointer;border-radius:14px;padding:8px 6px 9px;text-align:center;font-family:inherit;background:rgba(255,255,255,.1);color:#fff;transition:transform .15s}
.sx-rt .sx-fig{height:70px;margin:0 auto 4px;color:#c7d2ff;filter:none}.sx-rt b{display:block;font:800 15px/1.05 'Barlow Condensed';text-transform:uppercase;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.sx-rt small{font:700 10px 'Inter Tight';letter-spacing:.1em}
.sx-rt:hover{transform:translateY(-3px)}.sx-rt.on{background:#fff;color:#000f3c;transform:translateY(-6px);cursor:default}.sx-rt.on .sx-fig{color:#0f23a0}
.sx-ex{display:grid;gap:18px;margin-top:20px;padding-top:16px;border-top:1px solid rgba(255,255,255,.18)}.sx-ex h4{font:800 11px 'Inter Tight';letter-spacing:.18em;text-transform:uppercase;color:#9fb2ff;margin:0 0 10px}.sx-ex h4 i{font-style:normal;margin-left:8px;padding:2px 7px;border-radius:5px;background:rgba(255,255,255,.14);color:#fff;letter-spacing:.1em}
.sx-ex small{display:block;font:500 12px/1.45 'Inter Tight';color:#b9c4ef;max-width:900px;margin-top:10px}
.sx-ws p{display:flex;gap:8px;flex-wrap:wrap;margin:0}.sx-ws p span{font:700 13px 'Inter Tight';padding:7px 12px;border-radius:9px;background:linear-gradient(160deg,var(--g1),var(--g2));color:#3a2703}.sx-ws p b{font:italic 900 17px 'Barlow Condensed';margin-right:8px}
.sx-rf{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin-bottom:10px}.sx-rf>div{padding:14px 14px 12px;border-radius:12px;background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)}.sx-rf b{display:block;font:italic 900 34px/1 'Barlow Condensed';color:#fff}.sx-rf .md b{color:#f0c040}.sx-rf .fi b{color:#ff4d82}.sx-rf .qu b{color:#9fb2ff}
.sx-rf small{display:block;margin:4px 0 6px;font:800 10.5px 'Inter Tight';letter-spacing:.1em;text-transform:uppercase;color:#fff}.sx-rf em{display:block;font:500 12px/1.35 'Inter Tight';font-style:normal;color:#b9c4ef}
@media (max-width:800px){.sx-rf{grid-template-columns:repeat(2,minmax(0,1fr))}}
.sx-qt{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:8px 22px;margin:0 0 10px}.sx-qt span{font:600 13px 'Inter Tight';color:#fff}.sx-qt b{font:italic 900 17px 'Barlow Condensed';margin-right:8px;color:#ff4d82}.sx-qt em{display:block;font:500 12px 'Inter Tight';font-style:normal;color:#b9c4ef}
.sx-efr{display:flex;gap:26px;flex-wrap:wrap;align-items:flex-start}.sx-efr .grp{display:flex;gap:20px;flex-wrap:wrap}.sx-efr .grp>span{flex-basis:100%;font:700 10.5px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#9fb2ff;margin-bottom:-12px}
.sx-efr b{display:block;font:italic 900 30px/1 'Barlow Condensed'}.sx-efr b i{font-size:.6em;font-style:inherit;margin-left:1px}.sx-efr .all b{font-size:54px;color:#ff4d82}.sx-efr div small{margin:3px 0 0;font:800 11px 'Inter Tight';letter-spacing:.1em;text-transform:uppercase;color:#fff}.sx-efr em{display:block;font:500 12px 'Inter Tight';font-style:normal;color:#b9c4ef;margin-top:2px}
/* legends: the golden card */
.sx-gt{background:linear-gradient(180deg,var(--g1) 8%,var(--g2) 46%,var(--g3) 54%,var(--g1) 96%);-webkit-background-clip:text;background-clip:text;color:transparent}
.sx-lgb{display:flex;align-items:center;gap:10px;font:italic 900 26px/1 'Barlow Condensed';letter-spacing:.14em;text-transform:uppercase;margin-bottom:10px}.sx-lgb i{color:var(--g2);font:20px/1 sans-serif}
.sx.lgd .sx-nm h3 span{color:var(--g2)}.sx.lgd .sx-ctr::before{display:none}.sx.lgd .sx-mid{align-items:center}.sx.lgd .sx-ctr{align-self:center}
.sx-gc{position:relative;max-width:330px;margin:10px auto;padding:14px 14px 10px;border-radius:22px;background:linear-gradient(145deg,var(--g1),var(--g2) 28%,var(--g3) 52%,var(--g1) 74%,var(--g3));box-shadow:0 30px 50px -20px rgba(0,5,40,.9),0 0 60px -10px rgba(240,192,64,.55);transform:perspective(900px) rotateY(var(--ry,-9deg)) rotateX(var(--rx,4deg));transition:transform .15s;overflow:hidden}
.sx-gc .t,.sx-gc .n{display:flex;justify-content:space-between;align-items:center;color:#3a2703;padding:0 6px}.sx-gc .t{font:800 11px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;padding-bottom:8px}.sx-gc .n{font:italic 900 28px/1 'Barlow Condensed';text-transform:uppercase;padding-top:9px}.sx-gc .n small{font:800 11px 'Inter Tight';font-style:normal;letter-spacing:.14em;white-space:nowrap}
.sx-gc .in{border-radius:12px;background:linear-gradient(170deg,#1f4fd8,#0f23a0 55%,#000f3c);padding:14px 10px 0;position:relative;overflow:hidden}.sx-gc .in::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(115deg,transparent 0 22px,rgba(255,226,140,.09) 22px 24px)}
.sx-gc .sx-fig{height:310px;margin:0 auto -18px}.sx-gc .sh{position:absolute;inset:-40%;background:linear-gradient(115deg,transparent 42%,rgba(255,255,255,.55) 50%,transparent 58%);transform:translateX(var(--sx,-30%));pointer-events:none;mix-blend-mode:screen}
.sx.lgd .sx-rt{background:linear-gradient(160deg,rgba(255,241,184,.9),rgba(240,192,64,.9) 55%,rgba(185,133,18,.9));color:#2a1c05;padding:5px 5px 8px;opacity:.62}.sx.lgd .sx-rt .sx-fig{color:#fff;background:linear-gradient(170deg,#1f4fd8,#000f3c);border-radius:9px;height:80px;width:100%;padding-top:6px;margin-bottom:6px}.sx.lgd .sx-rt.on{opacity:1;transform:translateY(-8px) rotate(-2deg);box-shadow:0 14px 24px -10px rgba(0,5,40,.9)}
@media(max-width:980px){.sx{padding:22px 18px;border-radius:22px}.sx-mid{grid-template-columns:1fr;min-height:0}.sx-ctr{order:-1;max-width:340px;margin:10px auto 0;width:100%}.sx-fig{height:300px}.sx-gc .sx-fig{height:250px}.sx-car{grid-template-columns:repeat(3,minmax(0,1fr))}.sx-ros{overflow-x:auto;padding:8px 0 4px}.sx-rt{flex:0 0 104px}}
@media(prefers-reduced-motion:reduce){.sx-gc,.sx-rt{transition:none}}
'''
JS=r'''const SXSL={'Best score':'Score','Best execution':'Execution','Highest difficulty':'Difficulty','Best time of flight':'Time of flight','Best horizontal displacement':'HD'},SXSK=Object.keys(SXSL);
function sxPer(e){return e.endsWith('-')?'since '+e.slice(0,-1):e.replace('-','–')}
function sxFv(l,v){return l==='Highest difficulty'?v.toFixed(1):v.toFixed(2)}
/* bests in groups: voluntary routines (rules in use, earlier rules), then the compulsory routine by number of difficulty elements */
const SXCOMP=__COMPULSORY__;
function sxGroups(discipline){const kind=discipline==='TRA'?'Voluntary · ':'',name=t=>kind?kind+t:t[0].toUpperCase()+t.slice(1);
return [[name('rules in use'),(e,sp)=>!sp&&e.endsWith('-'),false],[name('earlier rules'),(e,sp)=>!sp&&!e.endsWith('-'),false],
...Object.keys(SXCOMP).sort().reverse().map(p=>['Compulsory · '+SXCOMP[p],(e,sp)=>sp&&e===p,true])]}
function PBV(pb){const DN={TRA:'Trampoline',DMT:'Double mini',TUM:'Tumbling'},NT={TRA:'Each mark is divided only by the changes of the code that affect it, and different periods are never compared. Until 2021 the first qualification routine was compulsory: only 2 elements counted for difficulty until 2016, then 4. Fewer hard elements change every mark, so the compulsory routine has its own bests, one set for each version. Score from every semifinal and final, and from qualifications (World Championships since 2018, European Championships since 2016, World Cups since 2022); execution, difficulty, time of flight and HD only where the result book gives them (qualifications of the World Championships 2018 to 2026 and European Championships 2016 to 2026).',DMT:'Best pass. Each mark is divided only by the changes of the code that affect it (execution was out of 30 until 2021, out of 20 since). European Championships qualifications 2016 to 2026 only.'};NT.TUM=NT.DMT;
return ['TRA','DMT','TUM'].filter(d=>pb.some(x=>x[0]===d)).map(d=>{const r=pb.filter(x=>x[0]===d);return `<div class="sx-ef"><h4>${DN[d]} · personal bests <i>by rules</i></h4><div class="sx-efr sx-pbe">${sxGroups(d).map(([t,is,comp])=>[t,comp,r.filter(x=>is(x[1],x[2])).sort((p,q)=>p[3]-q[3]||q[1].localeCompare(p[1]))]).filter(z=>z[2].length).map(([t,comp,v])=>`<div class="grp${comp?' xsp':''}"><span>${t}</span>${v.map(x=>`<div><b>${sxFv(SXSK[x[3]],x[4])}</b><small>${SXSL[SXSK[x[3]]]} · ${sxPer(x[1])}</small><em>${esc(D.EVN[x[5]])} · ${x[6]} · ${{q:'qualification',s:'semifinal',f:'final'}[x[7]]}</em></div>`).join('')}</div>`).join('')}</div><small>${NT[d]}</small></div>`}).join('')}

/* athlete select screen (sx): every athlete on the apparatus of their own discipline; retired athletes get the golden card */
const SXF=document.getElementById('sxfig').innerHTML,SXS={TRA:document.getElementById('sxtra').innerHTML,DMT:document.getElementById('sxdmt').innerHTML,TUM:document.getElementById('sxtum').innerHTML},SXN={TRA:'Trampoline',DMT:'Double mini',TUM:'Tumbling'},SXC={};
/* order of the competitions decided by the owner: database/rules/medal_order.json. E1 = European champion of the Olympic event. */
const SXORDER=__MEDAL_ORDER__;
function SXCODE(competition,rank,olympic){const family=D.F[competition[1]];
if(family==='Olympic Games')return 'OG';if(family==='The World Games')return 'WG';if(family==='World Championships')return 'W';
if(family==='Multisport Events / Games')return 'G';
if(family==='Continental Championships')return !/Europe/i.test(competition[2])?'C':olympic&&rank===1?'E1':'E';
if(family==='World Cup qualifying for OG')return olympic?'OQ':'WC';
return /World.*Cup/.test(family)?'WC':''}
function SXT(r,olympic){const order=olympic?SXORDER.olympic_event:SXORDER.other_events,at=order.indexOf(SXCODE(D.C[r[0]],r[2],olympic));
return at<0?order.length:at}
const SXN0=()=>new Array(27).fill(0),SXA=(v,r,ol)=>{if(r[2]&&r[2]<4)v[SXT(r,ol)*3+r[2]-1]++},SXK=(x,y)=>{for(let k=0;k<27;k++)if(x[k]!==y[k])return y[k]-x[k];return 0};
function SXP(i){const n={TRA:0,DMT:0,TUM:0};D.R[i].forEach(r=>{let d=DISC(r[1]);if(d==='SYN')d='TRA';if(d)n[d]+=isSen(r)?3:1});return Object.keys(n).sort((x,y)=>n[y]-n[x])[0]}
function SXR(p,g,ret){const k=p+g+ret;if(!SXC[k]){const o=[];for(let j=0;j<A.length;j++){if(A[j][3]!==g||(A[j][5]||0)!==ret)continue;const m=SXN0();let f=0;D.R[j].forEach(r=>{if(!isSen(r)||!r[2])return;const d=DISC(r[1]);if(d!==p||(p==='TRA'&&!isOly(r)))return;f++;SXA(m,r,p==='TRA')});if(f)o.push([j,m,f])}SXC[k]=o.sort((x,y)=>SXK(x[1],y[1])||y[2]-x[2]).slice(0,8).map(x=>x[0])}return SXC[k]}
const SXO=n=>n+(['th','st','nd','rd'][(n%100>10&&n%100<14)?0:n%10]||'th');
function SXE(a){const ef=(D.EF||{})[a[0]],ws=(D.WS||{})[a[0]],pb=(D.PB||{})[a[0]],qt=(D.QT||{})[a[0]],rf=(D.RF||{})[a[0]];if(!ef&&!ws&&!pb&&!qt&&!rf)return '';const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const CYN={'2008-2012':'London','2012-2016':'Rio','2016-2021':'Tokyo','2021-2024':'Paris','2024-2028':'Los Angeles'},row=x=>`<div><b>${x[4].toFixed(0)}<i>%</i></b><small>${CYN[x[1]]?CYN[x[1]]+' '+x[1].replace('-','–'):x[1]}</small><em>${x[3]} of ${x[2]} routines${x[5]!=null?' · avg '+x[5].toFixed(2):''}</em></div>`;
const al=ef&&ef.find(x=>x[0]==='a'),cy=ef?ef.filter(x=>x[0]==='c'):[],ys=ef?ef.filter(x=>x[0]==='y'):[];
return `<div class="sx-ex">${rf?`<div class="sx-ef"><h4>Recent form <i>last ${rf.length} competition${rf.length>1?'s':''}</i></h4><div class="sx-rf">${rf.map(x=>`<div class="${x[4]==='final'?(x[3]<4?'md':'fi'):x[4]==='semifinal'?'se':'qu'}"><b>${SXO(x[3])}</b><small>${x[4]}${x[5]!=null?' · '+x[5].toFixed(2):''}</small><em>${esc(x[1])}<br>${esc(x[2])} · ${MON[+x[0].slice(5,7)-1]} ${x[0].slice(0,4)}</em></div>`).join('')}</div><small>Individual events at senior competitions, newest first. The place shown is the one of the last phase the athlete reached.</small></div>`:''}${ws?`<div class="sx-ws"><h4>World Cup series champion</h4><p>${ws.map(x=>`<span><b>${esc(x[0])}</b>${esc(x[1])}</span>`).join('')}</p><small>First of the official World Ranking of the season. A title of its own, shown apart from medals.</small></div>`:''}
${ef?`<div class="sx-ef"><h4>Trampoline · completed routines <i>estimated</i></h4><div class="sx-efr"><div class="all"><b>${al[4].toFixed(0)}<i>%</i></b><small>All time</small><em>${al[3]} of ${al[2]} routines${al[5]!=null?' · avg '+al[5].toFixed(2):''}</em></div><div class="grp"><span>By Olympic cycle</span>${cy.map(row).join('')}</div><div class="grp"><span>By year</span>${ys.map(row).join('')}</div></div>
<small>Individual trampoline, seniors: every semifinal and final routine at the Olympic Games, World Championships, World Cups, European Championships and other major events, plus the qualification routines taken one by one from the result books (World Championships 2018 to 2026 and European Championships 2016 to 2026 so far; World Cup qualifications still to be added). Hit rate = completed routines out of routines performed; the average counts completed voluntary routines only. Completion is estimated from time of flight and horizontal displacement where the result book gives them, and from the score of the routine in semifinals and finals. A cycle ends on the closing day of its Olympic Games: what comes after the Games in that year already counts for the next cycle. Scores of different Olympic cycles are not comparable.</small></div>`:''}
${pb?PBV(pb):''}
${qt?`<div class="sx-ef"><h4>Left out by the limit per country <i>${qt.length} time${qt.length>1?'s':''}</i></h4><p class="sx-qt">${qt.slice().reverse().map(x=>`<span><b>${x[0]}</b>${esc(x[1])} · ${esc(x[2])}<em>${SXO(x[4])} in the ${x[3]==='final'?'round before, no place in the final':'qualification, no place in the semifinal'}</em></span>`).join('')}</p><small>Ranked high enough to go through, but the federation already had its places (3 gymnasts or 2 pairs in the semifinal, 2 gymnasts or 1 pair in the final). Worked out from the official results.</small></div>`:''}</div>`}
function SXV(o){const a=o.a,i=o.i,p=SXP(i),lg=!!a[5],fn=a[1].slice(0,a[6]||0).trim(),ln=a[1].slice(a[6]||0).trim()||a[1],yrs=o.yrs,W=t=>Math.max(...t.split(/[\s-]+/).map(x=>x.length)),fs=Math.max(40,Math.min(88,Math.floor(330/(.44*Math.max(W(fn),.6*W(ln),1))))),era=yrs.length?Math.min(...yrs)+' – '+Math.max(...yrs):'',cc=esc(a[2]);
/* best place at a competition = the INDIVIDUAL event of the athlete's own discipline only (Pedro, 20/12): never teams or synchronised.
   The place is the FINAL rank; an athlete who never reached that final gets the best qualification rank, labelled as such. */
const IC={TRA:/^(Men|Women) Individual$/,DMT:/^(Men|Women) Double-Mini$/,TUM:/^(Men|Women) Tumbling$/}[p],ib=(f,eu)=>{const v=o.rs.filter(r=>D.F[D.C[r[0]][1]]===f&&IC.test(D.K[r[1]])&&(!eu||/Europe/i.test(D.C[r[0]][2])));const fi=v.map(r=>r[2]).filter(Boolean),q=v.map(r=>r[4]).filter(Boolean);return fi.length?o.ord(Math.min(...fi)):q.length?o.ord(Math.min(...q))+'<i>qualif.</i>':'—'};
let ro=SXR(p,a[3],a[5]||0).slice();if(!ro.includes(i)){ro=[i].concat(ro).slice(0,8)}
const figst=SXF+SXS[p],ctr=lg?`<div class="sx-gc"><div class="t"><span>Legend</span><span>${era}</span></div><div class="in">${figst}</div><div class="n"><span>${esc(ln)}</span><small>${fl(a[2])}${cc}</small></div><div class="sh"></div></div>`:figst;
const md=o.med.some(Boolean)?`<div class="sx-md"><span class="g">${o.med[0]}</span><span class="s">${o.med[1]}</span><span class="b">${o.med[2]}</span><em>Senior medals</em></div>`:'';
return `<div class="sx sx-${p.toLowerCase()}${lg?' lgd':''}"><div class="sx-hd"><span>${lg?'Legends of the sport':'Choose your athlete'}</span><span>${SXN[p]} · ${a[3]==='W'?'Women':'Men'}</span></div>
<div class="sx-mid"><div class="sx-nm">${lg?'<div class="sx-lgb"><i>★</i><span class="sx-gt">Legend</span><i>★</i></div>':''}<small>${fl(a[2])}${esc(D.CN[a[2]]||a[2])}${a[4]?' · born '+a[4]:''}</small><h3 style="--fs:${fs}px">${esc(fn)}<span>${esc(ln)}</span></h3>
<div class="sx-tags">${o.ds.map(d=>`<span class="sx-tag">${o.DN[d]}</span>`).join('')}<span class="sx-tag gh">${a[3]==='W'?'Women':'Men'}</span>${lg?'<span class="sx-tag lg">Legend</span>':''}</div>${md}
${o.oly.some(r=>r[2])?`<p class="sx-ln oly"><b>Individual trampoline · Olympic event</b>${o.omed[0]} gold · ${o.omed[1]} silver · ${o.omed[2]} bronze · ${o.oly.filter(r=>r[2]).length} finals</p>`:''}${o.ag.length?`<p class="sx-ln"><b>Juniors and age groups</b>${o.amed[0]} gold · ${o.amed[1]} silver · ${o.amed[2]} bronze · ${o.ag.filter(r=>r[2]).length} finals</p>`:''}
<a class="axlink" href="https://www.gymnastics.sport/site/athletes/bio_detail.php?id=${a[0]}" target="_blank" rel="noopener">Official World Gymnastics profile →</a></div>
<div class="sx-ctr">${ctr}</div>
<div class="sx-side"><div class="a-mid poll voted lead"><div class="kick">European Championships · best scores</div>${o.e?`<div class="axy">${o.es.map((x,k)=>`<button type="button" data-e="${k}" class="${x===o.e?'on':''}">${x[0]} · ${x[1]}</button>`).join('')}</div><div class="opts">${o.euro(a,o.e)}</div>`:'<p class="axnone">No component scores for this athlete yet. Difficulty, execution, time of flight and horizontal displacement are only loaded for the senior European Championships 2016 to 2026.</p>'}</div></div></div>
<div class="sx-car">${[['Senior seasons',era||'—'],['Competitions',new Set(o.rs.map(r=>r[0])).size],['Finals reached',o.rs.filter(r=>r[2]).length],p==='TRA'?['Olympic Games · individual',ib('Olympic Games')]:[SXN[p]+' · World Games',ib('The World Games')],['World Championships · individual',ib('World Championships')],['European Championships · individual',ib('Continental Championships',1)]].map(x=>`<div><b>${x[1]}</b><small>${x[0]}</small></div>`).join('')}</div>
${SXE(a)}<div class="sx-rl">${lg?'Legends':'Top active athletes'} · ${SXN[p]} · ${a[3]==='W'?'Women':'Men'}</div><div class="sx-ros">${ro.map(j=>`<button type="button" class="sx-rt${j===i?' on':''}" data-sx="${j}">${SXF}<b>${esc(A[j][1].slice(A[j][6]||0).trim()||A[j][1])}</b><small>${fl(A[j][2])}${esc(A[j][2])}</small></button>`).join('')}</div></div>`}
card.addEventListener('click',e=>{const t=e.target.closest('[data-sx]');if(t&&!t.classList.contains('on')){show(+t.dataset.sx)}});
card.addEventListener('mousemove',e=>{const c=card.querySelector('.sx-gc');if(!c||matchMedia('(prefers-reduced-motion:reduce)').matches)return;const r=c.getBoundingClientRect(),x=(e.clientX-r.left-r.width/2)/r.width,y=(e.clientY-r.top-r.height/2)/r.height;if(Math.abs(x)>1.2||Math.abs(y)>1.2)return;c.style.setProperty('--ry',(x*16)+'deg');c.style.setProperty('--rx',(-y*10)+'deg');c.style.setProperty('--sx',(x*60)+'%')});
'''
LCSS="""
/* legends page (golden cards) */
.sx-lch{display:flex;gap:8px;flex-wrap:wrap;margin:6px 0 4px}.sx-lch button{border:0;border-radius:12px;padding:10px 18px;font:800 18px 'Barlow Condensed';text-transform:uppercase;letter-spacing:.04em;background:#fff;color:#000f3c;cursor:pointer;box-shadow:0 10px 24px -18px rgba(0,15,60,.5)}.sx-lch button.on{background:#0f23a0;color:#fff}
.sx-lh{font:800 12px 'Inter Tight';letter-spacing:.18em;text-transform:uppercase;color:#e60046;margin:26px 0 12px}
.sx-lw{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px;--g1:#fff1b8;--g2:#f0c040;--g3:#b98512}
.sx-lc{border:0;font-family:inherit;cursor:pointer;text-align:left;padding:9px 9px 10px;border-radius:16px;position:relative;overflow:hidden;background:linear-gradient(145deg,var(--g1),var(--g2) 28%,var(--g3) 52%,var(--g1) 74%,var(--g3));color:#3a2703;box-shadow:0 18px 30px -18px rgba(60,40,0,.7);transition:transform .2s}
.sx-lc:hover,.sx-lc:focus-visible{transform:translateY(-6px) rotate(-1.5deg)}
.sx-lc::after{content:"";position:absolute;inset:-40%;background:linear-gradient(115deg,transparent 42%,rgba(255,255,255,.5) 50%,transparent 58%);transform:translateX(-70%);transition:transform .6s;pointer-events:none}.sx-lc:hover::after{transform:translateX(70%)}
.sx-lc .rk{position:absolute;left:16px;top:15px;z-index:2;font:italic 900 26px/1 'Barlow Condensed';color:#fff}
.sx-lc .in{display:block;border-radius:9px;background:linear-gradient(170deg,#1f4fd8,#0f23a0 55%,#000f3c);padding:12px 6px 0;overflow:hidden}.sx-lc .sx-fig{height:150px;margin:0 auto -9px;filter:none}
.sx-lc b{display:block;font:italic 900 22px/1 'Barlow Condensed';text-transform:uppercase;margin-top:8px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.sx-lc small{display:block;font:700 11px 'Inter Tight';margin-top:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sx-lc .m{display:flex;gap:5px;margin-top:7px;font:italic 900 15px 'Barlow Condensed'}.sx-lc .m i{font-style:inherit;display:grid;place-items:center;width:25px;height:25px;border-radius:50%;color:#000f3c;box-shadow:0 0 0 1px rgba(58,39,3,.35)}.sx-lc .m .g{background:#ffe08a}.sx-lc .m .s{background:#eef0f6}.sx-lc .m .b{background:#f0bf94}.sx-lc .m em{margin-left:auto;align-self:center;font:800 11px 'Inter Tight';font-style:normal}
.sx-le{font:500 14px 'Inter Tight';color:#5a6490}
.sx-lc.pr{cursor:default}.sx-lc.pr .in{display:flex;padding:12px 2px 0}.sx-lc.pr .in>span{flex:1;min-width:0}.sx-lc.pr .sx-fig{height:128px}.sx-lc.pr .sx-stage{margin-top:22px}
.sx-lc.pr b{white-space:normal;font-size:19px}.sx-lc.pr b button{border:0;background:none;padding:0;font:inherit;color:inherit;text-transform:inherit;cursor:pointer;display:block;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-decoration:underline;text-decoration-color:rgba(58,39,3,.35);text-underline-offset:3px}.sx-lc.pr b button:hover{text-decoration-color:#3a2703}
@media(max-width:1100px){.sx-lw{grid-template-columns:repeat(3,minmax(0,1fr))}}@media(max-width:560px){.sx-lw{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}}
"""
LJS=r"""
/* legends page: retired athletes with senior medals, by discipline and then women / men */
{const LN={TRA:'Trampoline',SYN:'Synchronised',DMT:'Double mini',TUM:'Tumbling'},LB={},lb=document.getElementById('sxlbody');
for(let j=0;j<A.length;j++){if(!A[j][5])continue;const t={};D.R[j].forEach(r=>{if(!isSen(r)||!r[2])return;const d=DISC(r[1]);if(!d)return;const x=t[d]||(t[d]={m:[0,0,0],f:0,y:[],v:SXN0(),tm:[0,0,0]});if(d==='TRA'&&!isOly(r)){if(r[2]<4)x.tm[r[2]-1]++;return}x.f++;x.y.push(D.C[r[0]][0]);if(r[2]<4)x.m[r[2]-1]++;SXA(x.v,r,d==='TRA')});
for(const d in t){if(t[d].m.some(Boolean))(LB[d+A[j][3]]||(LB[d+A[j][3]]=[])).push([j,t[d]])}}
for(const k in LB)LB[k].sort((x,y)=>SXK(x[1].v,y[1].v)||y[1].f-x[1].f);
function lrow(d,g){const L=(LB[d+g]||[]).slice(0,6);return `<div class="sx-lh">${d==='TRA'?'Individual trampoline · Olympic event':LN[d]} · ${g==='W'?'Women':'Men'}</div>`+(L.length?`<div class="sx-lw">${L.map((x,n)=>{const a=A[x[0]],t=x[1];return `<button type="button" class="sx-lc" data-lg="${x[0]}"><span class="rk">${n+1}</span><span class="in">${SXF}${SXS[d==='SYN'?'TRA':d]}</span><b>${esc(a[1].slice(a[6]||0).trim()||a[1])}</b><small>${fl(a[2])}${esc(a[1].slice(0,a[6]||0).trim())} · ${Math.min(...t.y)}–${Math.max(...t.y)}</small><span class="m"><i class="g">${t.m[0]}</i><i class="s">${t.m[1]}</i><i class="b">${t.m[2]}</i><em>${t.f} final${t.f===1?"":"s"}</em></span>${t.tm.some(Boolean)?`<small>Trampoline teams ${t.tm.join(' · ')}</small>`:''}</button>`}).join('')}</div>`:'<p class="sx-le">No retired medallist in our records yet.</p>')}
/* synchronised: a legend is the PAIR (Pedro, 20/12). Partners are matched by competition, event, country, final rank and score; both retired. */
const PK={},LP={W:[],M:[],X:[]};for(let j=0;j<A.length;j++)D.R[j].forEach(r=>{if(!isSen(r)||!r[2]||DISC(r[1])!=='SYN')return;const k=r[0]+'|'+r[1]+'|'+A[j][2]+'|'+r[2]+'|'+r[3];(PK[k]||(PK[k]=[])).push(j)});
{const P={};for(const k in PK){const v=PK[k];if(v.length!==2||!A[v[0]][5]||!A[v[1]][5])continue;const q=k.split('|'),id=Math.min(...v)+'-'+Math.max(...v),c=D.K[+q[1]],x=P[id]||(P[id]={a:Math.min(...v),b:Math.max(...v),g:/Mixed/.test(c)?'X':/Women/.test(c)?'W':'M',m:[0,0,0],f:0,y:[],v:SXN0()});x.f++;x.y.push(D.C[+q[0]][0]);if(+q[3]<4)x.m[+q[3]-1]++;SXA(x.v,[+q[0],+q[1],+q[3]],false)}
for(const id in P){const x=P[id];if(x.m.some(Boolean))LP[x.g].push(x)}for(const g in LP)LP[g].sort((x,y)=>SXK(x.v,y.v)||y.f-x.f)}
const sn=j=>esc(A[j][1].slice(A[j][6]||0).trim()||A[j][1]);
function prow(g){const L=LP[g].slice(0,6),gn={W:'Women',M:'Men',X:'Mixed'}[g];if(g==='X'&&!L.length)return '';return `<div class="sx-lh">Synchronised pairs · ${gn}</div>`+(L.length?`<div class="sx-lw">${L.map((x,n)=>`<div class="sx-lc pr"><span class="rk">${n+1}</span><span class="in"><span>${SXF}${SXS.TRA}</span><span>${SXF}${SXS.TRA}</span></span><b><button type="button" data-lg="${x.a}">${sn(x.a)}</button><button type="button" data-lg="${x.b}">${sn(x.b)}</button></b><small>${fl(A[x.a][2])}${esc(A[x.a][2])} · ${Math.min(...x.y)}–${Math.max(...x.y)}</small><span class="m"><i class="g">${x.m[0]}</i><i class="s">${x.m[1]}</i><i class="b">${x.m[2]}</i><em>${x.f} final${x.f===1?'':'s'}</em></span></div>`).join('')}</div>`:'<p class="sx-le">No retired pair with a medal in our records yet.</p>')}
function ldraw(d){if(d==='SYN'){document.querySelectorAll('#sxlch button').forEach(b=>b.classList.toggle('on',b.dataset.d===d));lb.innerHTML=prow('W')+prow('M')+prow('X');return}document.querySelectorAll('#sxlch button').forEach(b=>b.classList.toggle('on',b.dataset.d===d));lb.innerHTML=lrow(d,'W')+lrow(d,'M')}
document.querySelectorAll('#sxlch button').forEach(b=>b.onclick=()=>ldraw(b.dataset.d));lb.addEventListener('click',e=>{const t=e.target.closest('[data-lg]');if(t){show(+t.dataset.lg);location.hash='#athlete';scrollTo(0,0)}});
ldraw(/[?&]ld=(\w+)/.exec(location.search)?.[1]||'TRA')}
"""
def page(wrap,phero,NOTE):
    return wrap('lg',False,phero('hlg','Legends','The legends<br>of the sport','Retired athletes who left their mark, on golden cards. Pick a discipline and open a card.'),'Legends','The golden cards','',
     '<div class="sx-lch" id="sxlch">'+''.join(f'<button type="button" data-d="{k}">{n}</button>' for k,n in (('TRA','Trampoline'),('SYN','Synchronised pairs'),('DMT','Double mini'),('TUM','Tumbling')))+'</div><div id="sxlbody"></div>'
     +NOTE('a legend here is an athlete marked as retired in the official World Gymnastics profiles, with at least one senior medal in that discipline (individual and team events) in the results we hold, 2000 to 2026. In synchronised, the legend is the pair: two retired athletes matched in the same final. The six highest are shown, ordered by the importance of the competition first (Olympic Games, World Championships, European title, and so on) and only then by the number of medals. The trampoline tab counts the individual event, which is Olympic; trampoline team medals are shown on the card. Careers before 2000 are missing until older result books are added, and the commission still has to decide its own criteria.'))
def extra():
    # efficiency (trampoline, estimated) and World Cup series champions, keyed by wg_id
    import sqlite3,unicodedata,re
    db=sqlite3.connect(paths.DATABASE+'trampoline.sqlite')
    EF={}
    for w,pt,pv,n,c,h,av in db.execute("select wg_id,period_type,period,routines,completed_routines,hit_rate_pct,avg_total_completed from v_efficiency_major where wg_id is not null and discipline='TRA' order by period"):
        EF.setdefault(int(w),[]).append([{'year':'y','cycle':'c','all time':'a'}[pt],pv,n,c,h,av])
    key=lambda t:re.sub(r'[^a-z]','',unicodedata.normalize('NFD',t).encode('ascii','ignore').decode().lower())
    look={}
    for w,f,l in db.execute("select wg_id,firstname,lastname from athletes"):
        look.setdefault(key(l)+'|'+key(f),[]).append(w)
    # names the automatic match cannot resolve: Pedro Ferreira (born 1997, the synchro partner of Diogo Abreu in 2022; another Pedro Ferreira born 2004 exists) and a spelling variant
    ALIAS={'FERREIRA Pedro':[30376],'BLADTCEVA Anzhela':[60210]}
    WS={}; miss=[]
    for season,cat,name in db.execute("select season,category,gymnast from world_cup_series_top3 where rank=1 and season not like '%as of%'"):
        for nm in name.split(' / '):
            p=nm.split(' '); k=key(''.join(x for x in p if x.isupper()))+'|'+key(''.join(x for x in p if not x.isupper()))
            ws=look.get(k,[])
            ws=ALIAS.get(nm,ws)
            if len(ws)==1: WS.setdefault(int(ws[0]),[]).append([season,cat])
            else: miss.append(nm)
    print('series champions linked:',sum(len(v) for v in WS.values()),'not linked:',sorted(set(miss)))
    # personal bests (individual trampoline, major competitions) and times left out by the limit per country
    import pandas as pd
    # personal bests by period of the rules, one list of periods for each mark (Pedro, 22/12): record_periods.csv; the compulsory routine (until 2021) apart, by its number of difficulty elements
    short=lambda e:re.sub(r'^\d+(st|nd|rd|th) |FIG |Trampoline Gymnastics |Trampoline & Tumbling |Senior ','',e).strip()
    STATS=(('total','Best score'),('execution','Best execution'),('difficulty','Highest difficulty'),('time_of_flight','Best time of flight'),('horizontal_displacement','Best horizontal displacement'))
    m=pd.read_sql("select wg_id,gender,year,event,phase,total,execution,difficulty,time_of_flight,horizontal_displacement,compulsory from major_routines where completed=1",db)
    m['discipline']='TRA'
    eq=pd.read_sql("select wg_id,gender,year,discipline,total,execution,difficulty,compulsory from europeans_qualification_routines where wg_id is not null and discipline in ('DMT','TUM') and total>0",db)
    eq['gender']=eq.gender.str.title(); eq['event']='European Championships'; eq['phase']='qualification'; eq['time_of_flight']=None; eq['horizontal_displacement']=None
    # since this year the score of a phase is the score of one routine, so the qualifications of the World Cups count too (score only)
    cards=read_rules.rule_json('share_cards.json')
    wq=pd.read_sql("select wg_ids as wg_id,category,year,event,score_qualif as total from event_results where level='senior' and year>=? and category in ('Men Individual','Women Individual') "
                   "and wg_ids not like '%|%' and score_qualif>=? and score_qualif<=?",db,params=(cards['single_routine_scores_from'],cards['smallest_score_shown']['TRA'],cards['plausible_maximum']['TRA']['score']))
    wq['gender']=wq.category.str.split().str[0]; wq['discipline']='TRA'; wq['phase']='qualification'; wq['compulsory']=0
    ALLR=pd.concat([m,eq,wq],ignore_index=True); ALLR['wg_id']=ALLR.wg_id.astype(int)
    def with_period(x,col):
        x=x.copy(); x['period']=[period_of(d,g,col,int(y),s==1) for d,g,y,s in zip(x.discipline,x.gender,x.year,x.compulsory)]
        return x[x.period.notna()]
    PB={}; EVN=[]; _evi={}
    def evx(n):
        if n not in _evi: _evi[n]=len(EVN); EVN.append(n)
        return _evi[n]
    for li,(col,lab) in enumerate(STATS):
        x=ALLR[ALLR[col].notna()]
        x=with_period(x,col); x=x.loc[x.groupby(['wg_id','discipline','period','compulsory'])[col].idxmax()]
        for r in x.itertuples(): PB.setdefault(int(r.wg_id),[]).append([r.discipline,r.period,int(r.compulsory),li,round(float(getattr(r,col)),3),evx(short(r.event)),int(r.year),r.phase[0]])
    QT={}
    for y,ev,cat,ph,ids,rk in db.execute("select year,event,category,phase_missed,wg_ids,rank_before from left_out_by_country_limit order by date"):
        for w in str(ids).split('|'): QT.setdefault(int(w),[]).append([y,short(ev),cat,ph,rk])
    # recent form: last 5 senior individual competitions of each athlete (pairs for synchro are left out), newest first
    er=pd.read_sql("select wg_ids,start,event,city,category,rank_qualif,rank_semifinal,rank_final,score_qualif,score_semifinal,score_final from event_results where level='senior' and category not like '%Team%' and category not like '%Synchro%' and wg_ids not like '%|%' order by start desc",db)
    RF={}
    for r in er.itertuples():
        L=RF.setdefault(int(r.wg_ids),[])
        if len(L)>=5: continue
        if r.rank_final==r.rank_final: pl,ph,sc=int(r.rank_final),'final',r.score_final
        elif r.rank_semifinal==r.rank_semifinal: pl,ph,sc=int(r.rank_semifinal),'semifinal',r.score_semifinal
        elif r.rank_qualif==r.rank_qualif: pl,ph,sc=int(r.rank_qualif),'qualification',r.score_qualif
        else: continue
        L.append([r.start,short(r.event),r.city.title(),pl,ph,None if sc!=sc else round(float(sc),2)])
    # national records: best score, highest difficulty and best time of flight of each federation, by discipline and gender
    cco={w:c for w,c in db.execute('select wg_id,country_code from athletes')}
    nmf={w:(f or '')+' '+(l or '').title() for w,f,l in db.execute('select wg_id,firstname,lastname from athletes')}
    NR={}
    x0=ALLR.copy(); x0['cc']=x0.wg_id.map(cco); x0=x0[x0.cc.notna()]
    for li,(col,lab) in enumerate(STATS):
        x=x0[x0[col].notna()]
        x=with_period(x,col); x=x.loc[x.groupby(['cc','discipline','gender','period','compulsory'])[col].idxmax()]
        for r in x.itertuples():
            NR.setdefault(r.cc,[]).append([r.discipline,r.gender[0],r.period,int(r.compulsory),li,round(float(getattr(r,col)),3),int(r.wg_id),evx(short(r.event)+(', qualification' if r.discipline!='TRA' else '')),int(r.year)])
    # keep only the athletes the site shows (European federations for now)
    import json as _j
    _eu=sorted(read_rules.european_federations())
    keep={w for (w,) in db.execute('select wg_id from athletes where country_code in (%s)'%','.join('?'*len(_eu)),_eu)}
    EF,PB,QT,RF=[{k:v for k,v in d.items() if k in keep} for d in (EF,PB,QT,RF)]
    NR={k:v for k,v in NR.items() if k in set(_eu)}
    return EF,WS,PB,QT,RF,NR,EVN
def apply(SD):
    import json
    EF,WS,PB,QT,RF,NR,EVN=extra(); SD['DATA']=SD['DATA'][:-1]+',"EF":'+json.dumps(EF,separators=(',',':'))+',"WS":'+json.dumps(WS,separators=(',',':'))+',"PB":'+json.dumps(PB,separators=(',',':'))+',"QT":'+json.dumps(QT,separators=(',',':'))+',"RF":'+json.dumps(RF,separators=(',',':'))+',"NR":'+json.dumps(NR,separators=(',',':'))+',"EVN":'+json.dumps(EVN,separators=(',',':'))+'}'
    js=SD['JS']; a=js.index('card.innerHTML=`<div class="acard">'); b=js.index('<div class="axtb"><div class="axth">',a)
    js=js[:a]+'card.innerHTML=`${SXV({a,i,ds,med,omed,oly,rs,ag,amed,es,e,yrs,best,ord,euro,DN})}\n'+js[b:]
    k0='<div class="axtb"><h3>Athletes</h3><div class="axscroll">'; assert js.count(k0)==1
    js=js.replace(k0,"""${(()=>{const nr=(D.NR||{})[cc];if(!nr)return '';const ix=new Map(A.map((a,i)=>[a[0],i])),DL={TRA:'Trampoline individual',DMT:'Double mini',TUM:'Tumbling'};
const lk=x=>ix.has(x[6])?`<a href="#athlete" data-i="${ix.get(x[6])}">${esc(A[ix.get(x[6])][1])}</a>`:'';
const body=['TRA','DMT','TUM'].flatMap(d=>['W','M'].map(g=>{const r=nr.filter(x=>x[0]===d&&x[1]===g);if(!r.length)return '';const cols=SXSK.map((l,li)=>li).filter(li=>r.some(x=>x[4]===li));
return `<h4 class="nrh"><span class="tg ${d.toLowerCase()}">${d}</span> ${DL[d]} · ${g==='W'?'Women':'Men'}</h4><div class="axscroll"><table class="nrt"><thead><tr><th>Rules</th>${cols.map(c=>`<th class="n">${SXSL[SXSK[c]]}</th>`).join('')}</tr></thead><tbody>${sxGroups(d).flatMap(([t,is,comp])=>{const by=cols.map(c=>r.filter(x=>x[4]===c&&is(x[2],x[3])).sort((p,q)=>q[2].localeCompare(p[2])));
return [...Array(Math.max(...by.map(v=>v.length))).keys()].map(n=>`<tr${comp?' class="xsp"':''}><td>${t}</td>${by.map((v,c)=>v[n]?`<td class="n"><b>${sxFv(SXSK[cols[c]],v[n][5])}</b><small>${lk(v[n])}<br>${esc(D.EVN[v[n][7]])} · ${v[n][8]}<br><i>${sxPer(v[n][2])}</i></small></td>`:'<td class="n">—</td>').join('')}</tr>`)}).join('')}</tbody></table></div>`}).join(''));
return `<div class="axtb"><h3>National records <small>by rules</small></h3>${body.join('')}<p class="axnone">Best completed routine or pass of an athlete of this federation. Each mark is divided only by the changes of the code that affect it, and different periods are never compared. Trampoline: time of flight entered the score in 2011, horizontal displacement and execution out of 20 in 2017, new difficulty bonuses in 2025. Double mini: execution out of 20 since 2022. Tumbling: difficulty values changed in 2017, execution is out of 20 since 2022, and men have a new difficulty bonus since 2025. Until 2021 the first trampoline qualification routine was compulsory (2 elements counted for difficulty until 2016, then 4), so each version has its own records. Trampoline: semifinals and finals of all major competitions, plus the qualifications of the World Championships 2018 to 2026, European Championships 2016 to 2026 and, for the score only, World Cups since 2022 (execution, difficulty, time of flight and HD only from the first two). Double mini and tumbling: European Championships qualifications 2016 to 2026 only.</p></div>`})()}"""+k0)
    k='function find(q){'; assert js.count(k)==1
    medal_order=json.dumps(read_rules.rule_json('medal_order.json'))
    SD['JS']=js.replace(k,JS.replace('__MEDAL_ORDER__',medal_order).replace('__COMPULSORY__',json.dumps(compulsory_names()))+LJS+k); SD['CSS']+=CSS+LCSS
    SD['DATA']+='</script>'+DEFS+f'<template id="sxfig">{FIG}</template><template id="sxtra">{TRA}</template><template id="sxdmt">{DMT}</template><template id="sxtum">{TUM}</template><script type="application/json" id="sxnone">{{}}'
