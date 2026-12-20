if(/shot/.test(location.search))document.documentElement.classList.add('shot');
const T=document.querySelector('.top');function tc(){T.classList.toggle('clear',scrollY<40)}addEventListener('scroll',tc);tc();
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
/* A: bed that dents */
(function(){const hero=document.querySelector('.heroA'),svg=hero.querySelector('.dent'),sh=svg.querySelector('#dshade'),mk=svg.querySelector('#mk'),mk2=svg.querySelector('#mk2'),mk3=svg.querySelector('#mk3'),htxt=hero.querySelector('.htxt'),bg=hero.querySelector('.hsvg');
function seg(x1,y1,x2,y2){const n=Math.max(2,Math.ceil(Math.hypot(x2-x1,y2-y1)/8)),p=[];for(let i=0;i<=n;i++)p.push([x1+(x2-x1)*i/n,y1+(y2-y1)*i/n]);return p}
const L1=[seg(780,150,1300,150),seg(1300,150,1300,412),seg(1300,412,780,412),seg(780,412,780,150)],L2=[seg(1040,0,1040,540),seg(600,281,1440,281)],L3=[seg(1010,281,1070,281),seg(1040,251,1040,311)];
let mx=1040,my=281,d=0,v=0,tgt=0,inside=false;
function draw(){const s=110;function P(L){return L.map(pts=>'M'+pts.map(([x,y])=>{const dx=mx-x,dy=my-y,r2=dx*dx+dy*dy,k=d*Math.exp(-r2/(2*s*s))/100;return (x+dx*k).toFixed(1)+' '+(y+dy*k+d*.25*Math.exp(-r2/(2*s*s))).toFixed(1)}).join('L')).join('')}
mk.setAttribute('d',P(L1));mk2.setAttribute('d',P(L2));mk3.setAttribute('d',P(L3));sh.setAttribute('cx',mx);sh.setAttribute('cy',my);sh.setAttribute('opacity',Math.min(1,d/40));sh.setAttribute('r',120+d)}
function loop(){const a=(tgt-d)*.12-v*.18;v+=a;d+=v;draw();if(Math.abs(v)>.01||Math.abs(tgt-d)>.05)requestAnimationFrame(loop);else{d=tgt;draw()}}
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
/* C: arena */
(function(){const ar=document.querySelector('.arena'),aps=[...ar.querySelectorAll('.ap')],inf=[...document.querySelectorAll('.appb')];let i=0,user=false;
function sel(k){ar.classList.add('sel');aps.forEach(a=>a.classList.toggle('on',a.dataset.k===k));inf.forEach(a=>a.classList.toggle('on',a.dataset.k===k))}
aps.forEach(a=>{a.addEventListener('mouseenter',()=>{user=true;sel(a.dataset.k)});a.addEventListener('click',()=>{user=true;sel(a.dataset.k)});a.addEventListener('focus',()=>{user=true;sel(a.dataset.k)})});
sel('TRA');setInterval(()=>{if(user||RM)return;i=(i+1)%3;sel(['TRA','DMT','TUM'][i])},3200)})();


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
function draw(x){const w=sp.clientWidth-60,X=(x-30)/w*1000,n=13,a0=60,a1=X-40,st=(a1-a0)/n;let back='',front='';const rx=Math.max(3,st*.5);for(let i=0;i<=n;i++){const c=a0+st*i;back+=`M${c-rx} 40 A${rx} 24 0 0 1 ${c+rx} 40 `;front+=`M${c+rx} 40 A${rx} 24 0 0 1 ${c-rx} 40 `}
coil.setAttribute('d',front);coilB.setAttribute('d',back);hk.setAttribute('d',`M22 40 H${a0-rx} M${a1+rx} 40 H${X}`);kn.style.left=x+'px';const s=snaps();labs.forEach((l,i)=>l.style.left=s[i]+'px')}
function set(i){cur=i;const tx=snaps()[i],x0=sx,t0=performance.now();labs.forEach((l,j)=>l.classList.toggle('on',j===i));const k=labs[i].dataset.t;document.querySelectorAll('#v-stats .chart').forEach(c=>c.classList.toggle('on',c.id==='t-'+k));
(function f(t){const q=Math.min(1,(t-t0)/600),e=RM?1:1-Math.pow(1-q,3)*Math.cos(q*9);sx=x0+(tx-x0)*e;draw(sx);if(q<1)requestAnimationFrame(f);else{sx=tx;draw(sx)}})(t0)}
let drag=false;kn.addEventListener('pointerdown',e=>{drag=true;kn.setPointerCapture(e.pointerId)});
kn.addEventListener('pointermove',e=>{if(!drag)return;const r=sp.getBoundingClientRect(),s=snaps();sx=Math.max(s[0]-80,Math.min(s[1]+20,e.clientX-r.left));draw(sx)});
kn.addEventListener('pointerup',()=>{drag=false;const s=snaps();set(Math.abs(s[0]-sx)<Math.abs(s[1]-sx)?0:1)});
kn.addEventListener('keydown',e=>{if(e.key==='ArrowRight')set(1);if(e.key==='ArrowLeft')set(0)});
labs.forEach((l,i)=>l.onclick=()=>set(i));window._st=()=>{sx=snaps()[cur];draw(sx);labs.forEach((l,j)=>l.classList.toggle('on',j===cur))};addEventListener('resize',window._st)})();
/* submit: progress down the track */
(function(){const f=document.getElementById('pform'),r=document.getElementById('frun'),tr=r.parentElement;const fs=[...f.querySelectorAll('input,select,textarea')];
function u(done){const n=fs.filter(x=>x.tagName==='SELECT'?x.selectedIndex>0:x.value.trim()).length,w=tr.clientWidth-150-70;r.style.left=(done?tr.clientWidth-90:40+w*n/fs.length)+'px';r.style.transform='rotate('+(n*180)+'deg)'}
fs.forEach(x=>{x.addEventListener('input',()=>u());x.addEventListener('change',()=>u())});f.addEventListener('submit',()=>u(true));
const an=document.getElementById('anon');an.onclick=()=>{an.classList.toggle('on');document.querySelectorAll('.opt').forEach(o=>o.textContent=an.classList.contains('on')?'(hidden)':'(optional)')}})();
/* news filter */
document.querySelectorAll('#v-news .chip2').forEach(c=>c.onclick=()=>{document.querySelectorAll('#v-news .chip2').forEach(x=>x.classList.toggle('on',x===c));const k=c.dataset.k;document.querySelectorAll('#v-news .nrow').forEach(r=>r.classList.toggle('hide',k!=='all'&&!r.querySelector('.tg.'+k)&&!r.querySelector('.tg.all')))});

/* hall of fame: pick a banner, filter by apparatus */
document.querySelectorAll('[data-hf]').forEach(root=>{const items=[...root.querySelectorAll('[data-i]')],p=root.querySelector('.hfpanel');
function pick(el){items.forEach(x=>x.classList.toggle('on',x===el));const k=el.dataset.k;p.querySelector('.pk').className='tg pk '+k;p.querySelector('.pk').textContent=k.toUpperCase();p.querySelector('.papp').textContent=el.dataset.app;p.querySelector('.pera').textContent=el.dataset.era;p.querySelector('.hfp').outerHTML=el.querySelector('.hfp').outerHTML}
items.forEach(el=>el.addEventListener('click',()=>pick(el)));
root.querySelectorAll('.chip2').forEach(c=>c.addEventListener('click',e=>{e.stopImmediatePropagation();root.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===c));const k=c.dataset.k;let first=null;items.forEach(el=>{const h=k!=='all'&&el.dataset.k!==k;el.classList.toggle('hide',h);if(!h&&!first)first=el});if(first)pick(first)},true))});
{/* votes */
document.querySelectorAll('.poll').forEach(p=>p.querySelectorAll('.opts button').forEach(b=>b.onclick=()=>{if(p.classList.contains('closed'))return;p.querySelectorAll('.opts button').forEach(x=>x.classList.toggle('mine',x===b));p.classList.add('voted');const s=p.querySelector('.stt');s.className='stt voted';s.textContent='You voted'}));
document.querySelectorAll('#v-v4,#v-aw,#v-ld,#v-at,#v-lv').forEach(v=>v.querySelectorAll('.chip2[data-t]').forEach(c=>c.onclick=()=>{v.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===c));v.querySelectorAll('.poll').forEach(p=>p.classList.toggle('hide',c.dataset.t!=='all'&&p.dataset.t!==c.dataset.t))}));

let LD='tra',LG='Women';const lshow=()=>{document.querySelectorAll('.dsel').forEach(x=>x.classList.toggle('on',x.dataset.d===LD));document.querySelectorAll('.gsel button').forEach(x=>x.classList.toggle('on',x.dataset.g===LG));document.querySelectorAll('.dgrid').forEach(g=>g.classList.toggle('on',g.dataset.d===LD&&g.dataset.g===LG))};document.querySelectorAll('.dsel').forEach(c=>c.onclick=()=>{LD=c.dataset.d;lshow()});document.querySelectorAll('.gsel button').forEach(b=>b.onclick=()=>{LG=b.dataset.g;lshow()});const gq=/[?&]g=(\w+)/.exec(location.search);if(gq){LG=gq[1];lshow()}
const dq=/[?&]d=(\w+)/.exec(location.search);if(dq)document.querySelector('.dsel[data-d="'+dq[1]+'"]').click();

document.querySelectorAll('.team .tabs2').forEach(t=>t.querySelectorAll('button').forEach(b=>b.onclick=()=>{t.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));t.closest('.team').querySelector('h3 em').textContent=b.textContent}));
document.querySelectorAll('#v-v4,#v-aw,#v-ld,#v-at,#v-lv').forEach(v=>{v.querySelectorAll('.ytabs .ybib:not([data-y])').forEach(b=>b.onclick=()=>v.querySelectorAll('.ybib').forEach(x=>x.classList.toggle('on',x===b)));v.querySelectorAll('.filt .chip2:not([data-t]):not(.dsel)').forEach(c=>c.onclick=()=>v.querySelectorAll('.filt .chip2').forEach(x=>x.classList.toggle('on',x===c)))});

/* grouped menu */
const ngs=[...document.querySelectorAll('.ng')];ngs.forEach(g=>{g.querySelector('button').onclick=e=>{e.stopPropagation();ngs.forEach(x=>x.classList.toggle('open',x===g&&!g.classList.contains('open')))};g.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{g.classList.remove('open');a.blur()}))});
addEventListener('click',()=>ngs.forEach(x=>x.classList.remove('open')));
const sh=document.getElementById('msheet'),mm=document.querySelector('.mmore');mm.onclick=e=>{e.preventDefault();sh.classList.toggle('open');mm.classList.toggle('on',sh.classList.contains('open'))};
function grpOn(){const h=(location.hash||'#home').slice(1);ngs.forEach(g=>g.classList.toggle('on',g.dataset.rg.split(',').includes(h)));sh.classList.remove('open');mm.classList.remove('on')}
addEventListener('hashchange',grpOn);grpOn();
}

/* athlete search + card (real data) */
{const D=window.TAC_DATA,A=D.A,root=document.getElementById('v-at'),inp=root.querySelector('.sq'),box=document.getElementById('axres'),card=document.getElementById('axcard'),sp=document.getElementById('axspring').innerHTML;
const nz=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(),KEY=A.map(a=>nz(a[1]+' '+a[2])),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const DISC=k=>{const c=D.K[k];return /Double-Mini/.test(c)?'DMT':/Tumbling/.test(c)?'TUM':/Synchro/.test(c)?'SYN':/Individual|Team Trampoline/.test(c)?'TRA':''};
const AGEF=new Set(['World Age Group Competitions','Junior Continental Championships','Junior World Championships','Youth Olympic Games']),isSen=r=>!AGEF.has(D.F[D.C[r[0]][1]]),isOly=r=>/^(Men|Women) Individual$/.test(D.K[r[1]]);let lvl='s';
const FL=new Set(["ALG", "ANG", "ARG", "ARM", "AUS", "AUT", "AZE", "BEL", "BEN", "BLR", "BOL", "BRA", "BUL", "CAN", "CHI", "CHN", "COL", "CUB", "CZE", "DEN", "DOM", "ECU", "EGY", "ESA", "ESP", "EST", "FIN", "FRA", "GBR", "GEO", "GER", "GRE", "GUA", "HKG", "HUN", "INA", "IND", "IRI", "IRL", "ISL", "ISR", "ITA", "JOR", "JPN", "KAZ", "KGZ", "LAT", "LTU", "MAR", "MDA", "MEX", "MOZ", "NAM", "NED", "NGR", "NZL", "PAN", "PAR", "PER", "PHI", "POL", "POR", "PRK", "PUR", "QAT", "ROU", "RSA", "RUS", "SGP", "SLO", "SRB", "SUI", "SVK", "SWE", "TJK", "TUN", "TUR", "UKR", "USA", "UZB", "VEN", "VIE"]),fl=c=>FL.has(c)?`<svg class="flg" aria-hidden="true"><use href="#fl-${c}"/></svg>`:'';
const DN={TRA:'Trampoline',SYN:'Synchronised',DMT:'Double mini',TUM:'Tumbling'};
function find(q){const t=nz(q).split(/\s+/).filter(Boolean);if(!t.length)return[];const o=[];for(let i=0;i<A.length;i++){if(t.every(x=>KEY[i].includes(x)))o.push(i)}return o.sort((a,b)=>D.R[b].length-D.R[a].length).slice(0,8)}
function list(q){const r=find(q);box.innerHTML='<div class="axl on">'+(r.length?r.map(i=>`<button type="button" data-i="${i}">${fl(A[i][2])}<span class="cc">${esc(A[i][2])}</span>${esc(A[i][1])}<small>${A[i][3]==='W'?'Women':'Men'}${A[i][4]?' · born '+A[i][4]:''} · ${D.R[i].length} results</small></button>`).join(''):'<div class="none">No athlete found. Try a surname or a country code, like POR.</div>')+'</div>';box.querySelectorAll('button').forEach(b=>b.onclick=()=>{show(+b.dataset.i);inp.value='';box.innerHTML=''})}
inp.placeholder='Search an athlete by name or country';inp.addEventListener('input',()=>inp.value.trim().length>1?list(inp.value):box.innerHTML='');
root.querySelector('.tsearch').onsubmit=e=>{e.preventDefault();const r=find(inp.value);if(r.length){show(r[0]);inp.value='';box.innerHTML=''}};
addEventListener('click',e=>{if(!e.target.closest('#axres,.tsearch'))box.innerHTML=''});
const bar=(tum,lbl,v,max,unit)=>{const p=Math.max(8,Math.round(v/max*100));return tum?`<div class="lane" style="--n:${Math.min(p,100)}"><i class="fill"></i><span class="lb">${lbl}</span><em><b>${v}</b>${unit}</em></div>`:`<div class="spo" style="--p:${Math.min(p,100)*.6}%"><span class="sl">${lbl}</span><span class="sline"><i class="spad"></i><span class="sp">${sp}</span><i class="knob"></i><em>${v}<small>${unit}</small></em></span></div>`};
function euro(a,e){const tum=e[1]==='TUM',m=D.M[e[0]+e[1]+a[3]]||[],L=[['Total score',2,''],['Difficulty',3,''],['Execution',4,''],['Time of flight',5,' s'],['Horizontal displacement',6,'']];
return L.filter(x=>e[x[1]]!=null).map(x=>bar(tum,x[0],e[x[1]],m[x[1]-2]||e[x[1]],x[2])).join('')+`<div class="psub" style="margin-top:12px">Best ${e[1]==='TRA'?'routine':'pass'} in qualification. The ${tum?'track':'spring'} shows the athlete against the best of that championships.</div>`}
function show(i,ei){const a=A[i],all=D.R[i].slice().sort((x,y)=>D.C[y[0]][0]-D.C[x[0]][0]||x[0]-y[0]),rs=all.filter(isSen),ag=all.filter(r=>!isSen(r)),tb=(lvl==='a'&&ag.length)||!rs.length?ag:rs,amed=[1,2,3].map(p=>ag.filter(r=>r[2]===p).length),oly=rs.filter(isOly),omed=[1,2,3].map(p=>oly.filter(r=>r[2]===p).length),es=(D.E[a[0]]||[]).slice().sort((x,y)=>y[0]-x[0]);
const ds=[...new Set(all.map(r=>DISC(r[1])).filter(Boolean))],med=[1,2,3].map(p=>rs.filter(r=>r[2]===p).length),yrs=(rs.length?rs:all).map(r=>D.C[r[0]][0]);
const best=f=>{const v=rs.filter(r=>D.F[D.C[r[0]][1]]===f).map(r=>r[2]||r[4]).filter(Boolean);return v.length?Math.min(...v):null},ord=n=>n==null?'—':n+(['th','st','nd','rd'][n%100>10&&n%100<14?0:n%10]||'th');
const e=es[ei||0];
card.innerHTML=`<div class="acard"><div class="a-left"><div class="axbib"><i></i><i></i><span class="bf">${fl(a[2])}</span><b>${esc(a[2])}</b></div><div class="a-id"><div class="axtg">${ds.map(d=>`<span class="tg ${d.toLowerCase()}">${d}</span>`).join('')}</div><h3>${esc(a[1])}</h3><small>${a[3]==='W'?'Women':'Men'} · ${ds.map(d=>DN[d]).join(', ')}${a[4]?' · Born '+a[4]:''}</small></div>
<div class="bdgs">${[['g','Gold'],['s','Silver'],['b','Bronze']].map((x,k)=>med[k]?`<span class="bdg ${x[0]}"><b>${med[k]}×</b>${x[1]}</span>`:'').join('')||'<span class="bdg"><b>'+rs.filter(r=>r[2]).length+'</b>Senior finals</span>'}</div>${oly.some(r=>r[2])?`<p class="axage oly"><b>Individual trampoline · Olympic event</b>${omed[0]} gold · ${omed[1]} silver · ${omed[2]} bronze · ${oly.filter(r=>r[2]).length} finals</p>`:''}${ag.length?`<p class="axage"><b>Juniors and age groups</b>${amed[0]} gold · ${amed[1]} silver · ${amed[2]} bronze · ${ag.filter(r=>r[2]).length} finals</p>`:''}<a class="axlink" href="https://www.gymnastics.sport/site/athletes/bio_detail.php?id=${a[0]}" target="_blank" rel="noopener">Official World Gymnastics profile →</a></div>
<div class="a-mid poll voted lead"><div class="kick">European Championships · best scores</div>${e?`<div class="axy">${es.map((x,k)=>`<button type="button" data-e="${k}" class="${x===e?'on':''}">${x[0]} · ${x[1]}</button>`).join('')}</div><div class="opts">${euro(a,e)}</div>`:'<p class="axnone">No component scores for this athlete yet. Difficulty, execution, time of flight and horizontal displacement are only loaded for the senior European Championships 2016 to 2026.</p>'}</div>
<div class="a-right hfpanel"><div class="kick" style="color:#9fb2ff">Senior career</div><dl class="hfdl" style="margin-top:8px">${[['Seasons',yrs.length?Math.min(...yrs)+' – '+Math.max(...yrs):'—'],['Competitions',new Set(rs.map(r=>r[0])).size],['Finals reached',rs.filter(r=>r[2]).length],['Best at the Olympic Games',ord(best('Olympic Games'))],['Best at World Championships',ord(best('World Championships'))],['Best at European Championships',ord(best('Continental Championships'))]].map(x=>`<div><dt>${x[0]}</dt><dd>${x[1]}</dd></div>`).join('')}</dl></div></div>
<div class="axtb"><div class="axth"><h3>Results</h3><div class="axy" style="margin:0"><button type="button" data-l="s" class="${tb===rs?'on':''}"${rs.length?'':' disabled'}>Senior · ${rs.length}</button><button type="button" data-l="a" class="${tb===ag?'on':''}"${ag.length?'':' disabled'}>Juniors and age groups · ${ag.length}</button></div></div><div class="axscroll"><table><thead><tr><th>Year</th><th>Competition</th><th>Event</th><th class="n">Qualif.</th><th class="n">Score</th><th class="n">Final</th><th class="n">Score</th></tr></thead><tbody>${tb.map((r,k)=>{const c=D.C[r[0]],ny=k===0||D.C[tb[k-1][0]][0]!==c[0],f=v=>v==null?'—':v.toFixed(2),pod=r[2]&&r[2]<4?`<span class="pod p${r[2]}">${r[2]}</span>`:(r[2]||'—');return `<tr><td class="y">${ny?c[0]:''}</td><td>${esc(c[2])}<small>${esc(D.F[c[1]])}</small></td><td>${esc(D.K[r[1]])}</td><td class="n">${r[4]||'—'}</td><td class="n">${f(r[5])}</td><td class="n">${pod}</td><td class="n">${f(r[3])}</td></tr>`}).join('')}</tbody></table></div></div>`;
card.insertAdjacentHTML('beforeend',`<div class="axtb axcmp"><h3>Compare with another athlete</h3><div class="cmpin"><input id="cmpq" placeholder="Type a name" aria-label="Compare with"><div id="cmpl"></div></div><div id="cmpout"></div></div>`);
const cq=card.querySelector('#cmpq'),cl=card.querySelector('#cmpl');cq.oninput=()=>{const r=cq.value.trim().length>1?find(cq.value).filter(j=>j!==i):[];cl.innerHTML=r.map(j=>`<button type="button" data-j="${j}">${fl(A[j][2])}<span class="cc">${esc(A[j][2])}</span>${esc(A[j][1])}</button>`).join('');cl.querySelectorAll('button').forEach(b=>b.onclick=()=>{cmp(i,+b.dataset.j);cq.value='';cl.innerHTML=''})};
card.querySelectorAll('.axy button[data-e]').forEach(b=>b.onclick=()=>show(i,+b.dataset.e));card.querySelectorAll('.axy button[data-l]').forEach(b=>b.onclick=()=>{lvl=b.dataset.l;show(i,ei);card.querySelector('.axth').scrollIntoView({block:'nearest'})});cur=i}
let cur=0;
function facts(i){const a=A[i],rs=D.R[i].filter(isSen),yrs=rs.map(r=>D.C[r[0]][0]),best=f=>{const v=rs.filter(r=>D.F[D.C[r[0]][1]]===f).map(r=>r[2]||r[4]).filter(Boolean);return v.length?Math.min(...v):null};
return {a,seasons:yrs.length?Math.max(...yrs)-Math.min(...yrs)+1:0,comps:new Set(rs.map(r=>r[0])).size,finals:rs.filter(r=>r[2]).length,g:rs.filter(r=>r[2]===1).length,s:rs.filter(r=>r[2]===2).length,b:rs.filter(r=>r[2]===3).length,om:rs.filter(r=>isOly(r)&&r[2]&&r[2]<4).length,og:best('Olympic Games'),wc:best('World Championships'),ec:best('Continental Championships'),es:(D.E[a[0]]||[])}}
function cmp(i,j){const x=facts(i),y=facts(j),rows=[['Senior seasons','seasons',1],['Competitions','comps',1],['Finals reached','finals',1],['Gold','g',1],['Silver','s',1],['Bronze','b',1],['Medals in individual trampoline (Olympic event)','om',1],['Best at the Olympic Games','og',-1],['Best at World Championships','wc',-1],['Best at European Championships','ec',-1]].map(r=>[r[0],x[r[1]],y[r[1]],r[2]]);
const com=x.es.filter(e=>y.es.some(f=>f[0]===e[0]&&f[1]===e[1])).sort((p,q)=>q[0]-p[0])[0];if(com){const f=y.es.find(f=>f[0]===com[0]&&f[1]===com[1]);[['Total score',2],['Difficulty',3],['Execution',4],['Time of flight',5],['Horizontal displacement',6]].forEach(t=>{if(com[t[1]]!=null&&f[t[1]]!=null)rows.push([t[0]+' · Europeans '+com[0]+' '+com[1],com[t[1]],f[t[1]],1])})}
const c=(v,o,d)=>v!=null&&(o==null||(d>0?v>o:v<o))?' class="n win"':' class="n"',sh=v=>v==null?'—':v;
card.querySelector('#cmpout').innerHTML=`<div class="axscroll"><table class="cmpt"><thead><tr><th></th><th class="n">${esc(x.a[1])} <small>${fl(x.a[2])}${esc(x.a[2])}</small></th><th class="n">${esc(y.a[1])} <small>${fl(y.a[2])}${esc(y.a[2])}</small></th></tr></thead><tbody>${rows.map(r=>`<tr><td>${r[0]}</td><td${c(r[1],r[2],r[3])}>${sh(r[1])}</td><td${c(r[2],r[1],r[3])}>${sh(r[2])}</td></tr>`).join('')}</tbody></table></div>${com?'':'<p class="axnone">No European Championships in common with component scores, so only career numbers are compared.</p>'}`}
window.axShow=q=>{const r=find(q);if(r.length)show(r[0])};
const sug=['Gabriel Albuquerque','Bryony Page','Kirsty Way','Vasco Peso','Lea Labrousse','Fabian Vogel'].map(n=>find(n)[0]).filter(i=>i!=null);
document.getElementById('axsug').innerHTML='Try: '+sug.map(i=>`<button type="button" data-i="${i}">${esc(A[i][1])}</button>`).join('');document.querySelectorAll('#axsug button').forEach(b=>b.onclick=()=>show(+b.dataset.i));
const aq=/[?&]a=([^&#]+)/.exec(location.search);if(aq)axShow(decodeURIComponent(aq[1]));else if(sug.length)show(sug[0]);
/* home search goes to the athlete card */
const hs=document.querySelector('#v-a .tsearch');if(hs){hs.querySelector('.sq').placeholder='Search an athlete by name or country';hs.onsubmit=e=>{e.preventDefault();const v=hs.querySelector('.sq').value;if(v.trim()){axShow(v);location.hash='#athlete'}}}
/* record book */
{const ST=[['Total score',5,''],['Difficulty',6,''],['Execution',7,''],['Time of flight',8,' s'],['Horizontal displacement',9,'']];let rd='TRA',rg='W';
function rec(){const rows=D.EB.filter(r=>r[1]===rd&&r[2]===rg),ys=[...new Set(rows.map(r=>r[0]))].sort((a,b)=>b-a),st=ST.filter(s=>rows.some(r=>r[s[1]]!=null));
document.getElementById('rcbody').innerHTML=`<div class="axtb"><div class="axscroll"><table class="rct"><thead><tr><th>Europeans</th>${st.map(s=>`<th>${s[0]}</th>`).join('')}</tr></thead><tbody>${ys.map(y=>`<tr><td class="y">${y}</td>${st.map(s=>{const v=rows.filter(r=>r[0]===y&&r[s[1]]!=null);if(!v.length)return '<td>—</td>';const m=Math.max(...v.map(r=>r[s[1]])),h=v.filter(r=>r[s[1]]===m);return `<td><b>${m.toFixed(s[1]===5||s[1]===8?2:1)}${s[2]}</b><small>${h.slice(0,2).map(r=>`${r[10]?`<a href="#athlete" data-w="${r[10]}">`:''}${esc(r[3])}${r[10]?'</a>':''} ${fl(r[4])}${r[4]}`).join('<br>')}${h.length>2?'<br>+'+(h.length-2)+' more':''}</small></td>`}).join('')}</tr>`).join('')}</tbody></table></div></div>`;
document.querySelectorAll('#rcbody a[data-w]').forEach(a=>a.onclick=()=>{const i=A.findIndex(x=>x[0]==a.dataset.w);if(i>=0)show(i)})}
document.querySelectorAll('#v-rc [data-rd]').forEach(c=>c.onclick=()=>{rd=c.dataset.rd;document.querySelectorAll('#v-rc [data-rd]').forEach(x=>x.classList.toggle('on',x===c));rec()});
document.querySelectorAll('#v-rc [data-rg]').forEach(c=>c.onclick=()=>{rg=c.dataset.rg;document.querySelectorAll('#v-rc [data-rg]').forEach(x=>x.classList.toggle('on',x===c));rec()});rec()}
/* countries */
{const SEN=['Olympic Games','World Championships','Continental Championships','World Cup','World / Challenge Cup','The World Games','World Cup qualifying for OG'],byC={};A.forEach((a,i)=>(byC[a[2]]=byC[a[2]]||[]).push(i));
const top=Object.keys(byC).sort((p,q)=>byC[q].reduce((n,i)=>n+D.R[i].length,0)-byC[p].reduce((n,i)=>n+D.R[i].length,0));
const sel=`<select id="cosel" aria-label="All countries">${Object.keys(byC).sort().map(c=>`<option value="${c}">${c}${D.CN[c]?' · '+esc(D.CN[c]):''}</option>`).join('')}</select>`;
document.getElementById('cochips').innerHTML=top.slice(0,10).map(c=>`<button class="chip2" data-cc="${c}">${fl(c)}${c}</button>`).join('')+sel;
function country(cc){const ids=byC[cc],m={},seen=new Set();let fin=0;const per=ids.map(i=>{let g=0,s=0,b=0,f=0;D.R[i].forEach(r=>{const k=D.K[r[1]],d=DISC(r[1]);if(!d||!SEN.includes(D.F[D.C[r[0]][1]])||!r[2])return;f++;const key=(/Team/.test(k)?'TEAM':d)+(/^Women/.test(k)?'W':/^Men/.test(k)?'M':'X');m[key]=m[key]||[0,0,0];if(r[2]<4){const u=r[0]+'|'+r[1]+'|'+r[2];if(!seen.has(u)){seen.add(u);m[key][r[2]-1]++}r[2]===1?g++:r[2]===2?s++:b++}});fin+=f;return [i,g,s,b,f]}).sort((p,q)=>q[1]-p[1]||q[2]-p[2]||q[3]-p[3]||q[4]-p[4]);
const cell=k=>{const v=m[k]||[0,0,0];return `<td class="n"><span class="pod p1">${v[0]}</span> <span class="pod p2">${v[1]}</span> <span class="pod p3">${v[2]}</span></td>`},tot=[0,1,2].map(p=>Object.values(m).reduce((n,v)=>n+v[p],0));
document.querySelectorAll('#cochips .chip2').forEach(x=>x.classList.toggle('on',x.dataset.cc===cc));document.getElementById('cosel').value=cc;
document.getElementById('cobody').innerHTML=`<div class="cogrid"><div class="a-left"><div class="axbib"><i></i><i></i><span class="bf">${fl(cc)}</span><b>${cc}</b></div><div class="a-id"><h3>${esc(D.CN[cc]||cc)}</h3><small>${ids.length} athletes with results · ${fin} senior finals</small></div><div class="bdgs"><span class="bdg g"><b>${tot[0]}×</b>Gold</span><span class="bdg s"><b>${tot[1]}×</b>Silver</span><span class="bdg b"><b>${tot[2]}×</b>Bronze</span></div></div>
<div class="axtb" style="margin:0"><h3>Medals by discipline</h3><table><thead><tr><th>Discipline</th><th class="n">Women</th><th class="n">Men</th></tr></thead><tbody>${['TRA','SYN','DMT','TUM','TEAM'].map(d=>`<tr${d==='TRA'?' class="olyrow"':''}><td><span class="tg ${d==='TEAM'?'all':d.toLowerCase()}">${d}</span> ${d==='TRA'?'Trampoline individual <em>Olympic event</em>':d==='TEAM'?'Team events':DN[d]}</td>${cell(d+'W')}${cell(d+'M')}</tr>`).join('')}</tbody></table>${m.SYNX&&m.SYNX.some(Boolean)?`<p class="axnone">Mixed synchronised: ${m.SYNX.join(' / ')} (gold / silver / bronze).</p>`:''}</div></div>
<div class="axtb"><h3>Athletes</h3><div class="axscroll"><table><thead><tr><th>Athlete</th><th>Disciplines</th><th class="n">Senior finals</th><th class="n">Medals</th></tr></thead><tbody>${per.slice(0,25).map(p=>{const a=A[p[0]],ds=[...new Set(D.R[p[0]].map(r=>DISC(r[1])).filter(Boolean))];return `<tr><td><a href="#athlete" data-i="${p[0]}"><b>${esc(a[1])}</b></a><small>${a[3]==='W'?'Women':'Men'}${a[4]?' · born '+a[4]:''}</small></td><td>${ds.map(d=>`<span class="tg ${d.toLowerCase()}">${d}</span>`).join(' ')}</td><td class="n">${p[4]}</td><td class="n"><span class="pod p1">${p[1]}</span> <span class="pod p2">${p[2]}</span> <span class="pod p3">${p[3]}</span></td></tr>`}).join('')}</tbody></table></div>${per.length>25?`<p class="axnone">Showing the 25 athletes with most medals, of ${per.length}.</p>`:''}</div>`;
document.querySelectorAll('#cobody a[data-i]').forEach(a=>a.onclick=()=>show(+a.dataset.i))}
document.querySelectorAll('#cochips .chip2').forEach(c=>c.onclick=()=>country(c.dataset.cc));document.getElementById('cosel').onchange=e=>country(e.target.value);
country(/[?&]cc=(\w+)/.exec(location.search)?.[1]||'POR')}
/* rule changes filter */
document.querySelectorAll('#v-rl .chip2').forEach(c=>c.onclick=()=>{document.querySelectorAll('#v-rl .chip2').forEach(x=>x.classList.toggle('on',x===c));document.querySelectorAll('#v-rl .rlit').forEach(p=>p.classList.toggle('hide',c.dataset.rt!=='all'&&p.dataset.t!==c.dataset.rt));document.querySelectorAll('#v-rl .rlyr').forEach(y=>y.style.display=y.querySelector('.rlit:not(.hide)')?'':'none')});
}

/* extra pages */
{const $$=(s)=>[...document.querySelectorAll(s)];
$$('#v-cal .ybib').forEach(b=>b.onclick=()=>{$$('#v-cal .ybib').forEach(x=>x.classList.toggle('on',x===b));$$('#v-cal .mxse').forEach(s=>s.classList.toggle('on',s.dataset.y===b.dataset.y))});
$$('#v-pr .mxpin').forEach(b=>b.onclick=()=>{$$('#v-pr .mxpin').forEach(x=>x.classList.toggle('on',x===b));$$('#v-pr .mxsd').forEach(s=>s.classList.toggle('on',s.dataset.s===b.dataset.s))});
$$('#v-gd .mxeh').forEach(b=>b.onclick=()=>{const e=b.parentNode,o=e.classList.contains('on');$$('#v-gd .mxel').forEach(x=>x.classList.remove('on'));if(!o)e.classList.add('on')});}
/* router */
const R={home:'v-a',tra:'v-tra',dmt:'v-dmt',tum:'v-tum',roadmap:'v-roadmap',stats:'v-stats',commission:'v-commission',news:'v-news',hof:'v-hof',votes:'v-v4',awards:'v-aw',leaders:'v-ld',athlete:'v-at',live:'v-lv',rules:'v-rl',records:'v-rc',countries:'v-co',calendar:'v-cal',proposals:'v-pr',guide:'v-gd',data:'v-ab',submit:'v-submit'};
function route(){const h=(location.hash||'#home').slice(1);if(!R[h])return;document.querySelectorAll('.var').forEach(v=>v.classList.toggle('on',v.id===R[h]));document.querySelectorAll('[data-r]').forEach(a=>a.classList.toggle('on',a.dataset.r===h));scrollTo(0,0);tc();if(h==='stats')_st();if(h==='roadmap')_rd()}
addEventListener('hashchange',route);route();

/* forms (were inline handlers) */
document.querySelectorAll('form.tsearch').forEach(f=>f.addEventListener('submit',e=>e.preventDefault()));
{const f=document.getElementById('pform');if(f)f.addEventListener('submit',e=>{e.preventDefault();f.classList.add('sent');scrollTo({top:0,behavior:'smooth'})})}
