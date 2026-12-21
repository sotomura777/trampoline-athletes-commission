/* Router: one real address per page (History API). Built into site.js by tools/seo.py. */
const TAC_PAGES={"home":["Trampoline Athletes' Commission","The Trampoline Athletes' Commission: the voice of European trampoline, double mini-trampoline and tumbling athletes. Proposals, statistics, results and news."],"roadmap":["Vision and roadmap · Trampoline Athletes' Commission","What the Trampoline Athletes' Commission is working on: visibility and media, competitions and athletes."],"tra":["Trampoline · Trampoline Athletes' Commission","Trampoline gymnastics: the apparatus, the history, the milestones and the athletes of reference."],"dmt":["Double mini-trampoline · Trampoline Athletes' Commission","Double mini-trampoline: the apparatus, the history, the milestones and the athletes of reference."],"tum":["Tumbling · Trampoline Athletes' Commission","Tumbling: the track, the history, the milestones and the athletes of reference."],"ranking":["Power ranking · Trampoline Athletes' Commission","Trampoline power ranking by season: every final, semifinal and place weighed by the importance of the competition, by discipline, for women and men."],"race":["World Cup race · Trampoline Athletes' Commission","Trampoline World Cup series standings after every round, the duels for the title and the podium, and the road to the Los Angeles 2028 Olympic Games."],"preview":["Competition preview · Trampoline Athletes' Commission","Who arrives in form at the big trampoline competitions: last results, completed routines, scores and contenders."],"leaders":["Stat leaders · Trampoline Athletes' Commission","Leaders in total score, difficulty, execution, time of flight and horizontal displacement in trampoline, double mini-trampoline and tumbling."],"records":["Record book · Trampoline Athletes' Commission","Best scores, difficulty, execution and time of flight at the European Championships in trampoline, double mini-trampoline and tumbling."],"athlete":["Athletes · Trampoline Athletes' Commission","Search any trampoline, double mini-trampoline or tumbling athlete: results, medals, finals, best scores and head-to-head comparison."],"countries":["Countries · Trampoline Athletes' Commission","Trampoline gymnastics by country: medals by discipline, the most decorated athletes and the national records for score and difficulty."],"stats":["Evolution and scores · Trampoline Athletes' Commission","How trampoline gymnastics has evolved: athletes and countries per apparatus and scores at the European Championships."],"rules":["Rule changes · Trampoline Athletes' Commission","Timeline of the rule changes in trampoline, double mini-trampoline and tumbling and how they affect the scores."],"data":["About the data · Trampoline Athletes' Commission","Where the statistics of the Trampoline Athletes' Commission come from, how they are checked and how to report a mistake."],"awards":["Season awards · Trampoline Athletes' Commission","Season awards of European trampoline gymnastics: teams of the year and individual awards."],"hof":["Hall of Fame · Trampoline Athletes' Commission","Hall of Fame of European trampoline, double mini-trampoline and tumbling."],"legends":["Legends · Trampoline Athletes' Commission","The legends of European trampoline, synchronised trampoline, double mini-trampoline and tumbling, ranked by their medals."],"champions":["Reigning champions · Trampoline Athletes' Commission","The current world, European and World Cup series champions in trampoline, synchronised, double mini-trampoline and tumbling."],"votes":["Votes · Trampoline Athletes' Commission","Votes of the athletes on competitions, visibility and the future of trampoline gymnastics."],"proposals":["Proposal status · Trampoline Athletes' Commission","Follow the proposals of the athletes from the commission to the Trampoline Committee and the Executive Committee."],"guide":["Athlete guide · Trampoline Athletes' Commission","A guide for trampoline athletes: how scores are built, the competition format and what the rules say."],"calendar":["Calendar · Trampoline Athletes' Commission","Calendar of trampoline, double mini-trampoline and tumbling competitions, season by season."],"live":["Live streams · Trampoline Athletes' Commission","Where to watch trampoline, double mini-trampoline and tumbling competitions live, and the replays."],"commission":["The Commission · Trampoline Athletes' Commission","Who the Trampoline Athletes' Commission is and how the voice of the athletes reaches the Trampoline Committee and the Executive Committee."],"news":["News · Trampoline Athletes' Commission","News from the Trampoline Athletes' Commission and from trampoline, double mini-trampoline and tumbling."],"submit":["Submit a proposal · Trampoline Athletes' Commission","Send a proposal to the Trampoline Athletes' Commission. Any athlete can do it, with or without a name."],"predict":["Predictions · Trampoline Athletes' Commission","Predict the World Cup series champions, the finalists and the final top 8 of every trampoline, double mini-trampoline and tumbling competition."],"eras":["Eras of the sport · Trampoline Athletes' Commission","The eras of trampoline, double mini-trampoline and tumbling: what changed in the rules, the records of each era and the athletes who ruled it."]},TAC_URL='https://trampoline-athletes-commission.pedro-r-f.workers.dev',TAC_NAME='Trampoline Athletes\' Commission';
let TAC_LAST=null;
function TAC_ROUTE(){
  const p=location.pathname.replace(/^\/+|\/+$/g,'');
  return p||'home';
}
function TAC_HEAD(title,description,path){
  document.title=title;
  const set=(sel,attr,v)=>{const e=document.querySelector(sel);if(e)e.setAttribute(attr,v)};
  set('meta[name="description"]','content',description);
  set('meta[property="og:title"]','content',title);
  set('meta[property="og:description"]','content',description);
  set('meta[property="og:url"]','content',TAC_URL+path);
  set('link[rel="canonical"]','href',TAC_URL+path);
}
function TAC_META(){
  const r=TAC_ROUTE(),m=TAC_PAGES[r];
  if(!m)return;
  if(r==='athlete'&&TAC_LAST&&/[?&]id=/.test(location.search)){
    const a=TAC_LAST;
    TAC_HEAD(a[1]+' ('+a[2]+') · results, medals and scores · '+TAC_NAME,
      'Results, medals, finals and best scores of '+a[1]+' ('+a[2]+') in trampoline gymnastics, from the official World Gymnastics records.',
      '/athlete'+TAC_ASEARCH(a));
  }else TAC_HEAD(m[0],m[1],r==='home'?'/':'/'+r);
}
function TAC_ASEARCH(a){
  return '?a='+encodeURIComponent(a[1])+'&id='+a[0];
}
function TAC_GO(route){
  let u=route==='home'?'/':'/'+route;
  if(route==='athlete'&&TAC_LAST)u+=TAC_ASEARCH(TAC_LAST);
  if(u!==location.pathname+location.search)history.pushState(null,'',u);
  dispatchEvent(new Event('tac:route'));
}
function TAC_ATHLETE(a){
  const first=TAC_LAST===null;
  TAC_LAST=a;
  if(TAC_ROUTE()!=='athlete')return;
  if(first&&!/[?&](id|a)=/.test(location.search))return;
  history.replaceState(null,'','/athlete'+TAC_ASEARCH(a));
  TAC_META();
}
if(location.hash.length>1&&TAC_PAGES[location.hash.slice(1)]){
  const r=location.hash.slice(1);
  history.replaceState(null,'',(r==='home'?'/':'/'+r)+location.search);
}
document.addEventListener('click',e=>{
  const a=e.target.closest('a[href]');
  if(!a||e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||a.target)return;
  const m=/^\/([a-z]*)$/.exec(a.getAttribute('href'));
  if(!m||!TAC_PAGES[m[1]||'home'])return;
  e.preventDefault();
  TAC_GO(m[1]||'home');
});
addEventListener('popstate',()=>dispatchEvent(new Event('tac:route')));
addEventListener('tac:route',TAC_META);
addEventListener('DOMContentLoaded',TAC_META);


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
addEventListener('scroll',u,{passive:true});addEventListener('resize',u);addEventListener('tac:route',()=>setTimeout(u,0));u()})();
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
function grpOn(){const h=TAC_ROUTE();ngs.forEach(g=>g.classList.toggle('on',g.dataset.rg.split(',').includes(h)));sh.classList.remove('open');mm.classList.remove('on')}
addEventListener('tac:route',grpOn);grpOn();
}

/* athlete search + card (real data) */
{const D=window.TAC_DATA,A=D.A,root=document.getElementById('v-at'),inp=root.querySelector('.sq'),box=document.getElementById('axres'),card=document.getElementById('axcard'),sp=document.getElementById('axspring').innerHTML;
const nz=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(),KEY=A.map(a=>nz(a[1]+' '+a[2])),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const DISC=k=>{const c=D.K[k];return /Double-Mini/.test(c)?'DMT':/Tumbling/.test(c)?'TUM':/Synchro/.test(c)?'SYN':/Individual|Team Trampoline/.test(c)?'TRA':''};
const AGEF=new Set(['World Age Group Competitions','Junior Continental Championships','Junior World Championships','Youth Olympic Games']),isSen=r=>!AGEF.has(D.F[D.C[r[0]][1]]),isOly=r=>/^(Men|Women) Individual$/.test(D.K[r[1]]);let lvl='s';
const FL=new Set(["ALG", "ANG", "ARG", "ARM", "AUS", "AUT", "AZE", "BEL", "BEN", "BLR", "BOL", "BRA", "BUL", "CAN", "CHI", "CHN", "COL", "CUB", "CZE", "DEN", "DOM", "ECU", "EGY", "ESA", "ESP", "EST", "FIN", "FRA", "GBR", "GEO", "GER", "GRE", "GUA", "HKG", "HUN", "INA", "IND", "IRI", "IRL", "ISL", "ISR", "ITA", "JOR", "JPN", "KAZ", "KGZ", "LAT", "LTU", "MAR", "MDA", "MEX", "MOZ", "NAM", "NED", "NGR", "NZL", "PAN", "PAR", "PER", "PHI", "POL", "POR", "PRK", "PUR", "QAT", "ROU", "RSA", "RUS", "SGP", "SLO", "SRB", "SUI", "SVK", "SWE", "TJK", "TUN", "TUR", "UKR", "USA", "UZB", "VEN", "VIE"]),fl=c=>FL.has(c)?`<svg class="flg" aria-hidden="true"><use href="#fl-${c}"/></svg>`:'';
const DN={TRA:'Trampoline',SYN:'Synchronised',DMT:'Double mini',TUM:'Tumbling'};
const SXSL={'Best score':'Score','Best execution':'Execution','Highest difficulty':'Difficulty','Best time of flight':'Time of flight','Best horizontal displacement':'HD'},SXSK=Object.keys(SXSL);
function sxEra(e,sp,brief){return (brief?'':'Code of Points ')+e.replace('-','–')+(sp?(brief?' · 1st routine, special requirements':' · 1st qualification routine (special requirements)'):'')}
function sxFv(l,v){return l==='Highest difficulty'?v.toFixed(1):v.toFixed(2)}
function sxEraKeys(r){const k=[...new Map(r.map(x=>[x[0]+'|'+x[1],[x[0],x[1]]])).values()];return k.sort((a,b)=>b[0].localeCompare(a[0])||a[1]-b[1])}
function PBV(pb){const DN={TRA:'Trampoline',DMT:'Double mini',TUM:'Tumbling'},NT={TRA:'Best completed routine in each era of the Code of Points: eras are never compared. Until 2021 the first qualification routine had special requirements and was simpler (more time of flight, execution and HD), so it is shown apart. Score from every semifinal, final and qualification routine we hold; execution, difficulty, time of flight and HD only where the result book gives them (qualifications of the World Championships 2018 to 2026 and European Championships 2016 to 2026).',DMT:'Best pass in each era of the Code of Points (execution was out of 30 until 2018, out of 20 since). European Championships qualifications 2016 to 2026 only.'};NT.TUM=NT.DMT;
return ['TRA','DMT','TUM'].filter(d=>pb.some(x=>x[0]===d)).map(d=>{const r=pb.filter(x=>x[0]===d);return `<div class="sx-ef"><h4>${DN[d]} · personal bests <i>by era of the rules</i></h4><div class="sx-efr sx-pbe">${sxEraKeys(r.map(x=>[x[1],x[2]])).map(([e,sp])=>`<div class="grp${sp?' xsp':''}"><span>${sxEra(e,sp)}</span>${SXSK.map((l,li)=>r.find(x=>x[1]===e&&x[2]===sp&&x[3]===li)).filter(Boolean).map(x=>`<div><b>${sxFv(SXSK[x[3]],x[4])}</b><small>${SXSL[SXSK[x[3]]]}</small><em>${esc(D.EVN[x[5]])} · ${x[6]} · ${{q:'qualification',s:'semifinal',f:'final'}[x[7]]}</em></div>`).join('')}</div>`).join('')}</div><small>${NT[d]}</small></div>`}).join('')}

/* athlete select screen (sx): every athlete on the apparatus of their own discipline; retired athletes get the golden card */
const SXF=document.getElementById('sxfig').innerHTML,SXS={TRA:document.getElementById('sxtra').innerHTML,DMT:document.getElementById('sxdmt').innerHTML,TUM:document.getElementById('sxtum').innerHTML},SXN={TRA:'Trampoline',DMT:'Double mini',TUM:'Tumbling'},SXC={};
/* importance ladders (Pedro, 20/12). Olympic event (individual trampoline): Olympic Games, World Championships, European champion,
   Olympic-qualifying World Cup medal, European silver/bronze, other World Cups, European/Asian Games, other continental championships.
   Non-Olympic events: World Championships, World Games, European Championships, World Cups, European/Asian Games, other continental championships. */
const SXT=(r,ol)=>{const c=D.C[r[0]],f=D.F[c[1]],eu=/Europe/i.test(c[2]),wc=/World.*Cup/.test(f);if(ol)return f==='Olympic Games'?0:f==='World Championships'?1:f==='Continental Championships'&&eu?(r[2]===1?2:4):f==='World Cup qualifying for OG'?3:wc?5:f==='Multisport Events / Games'?6:f==='Continental Championships'?7:8;
return f==='World Championships'?0:f==='The World Games'?1:f==='Continental Championships'&&eu?2:wc?3:f==='Multisport Events / Games'?4:f==='Continental Championships'?5:6};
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
document.querySelectorAll('#sxlch button').forEach(b=>b.onclick=()=>ldraw(b.dataset.d));lb.addEventListener('click',e=>{const t=e.target.closest('[data-lg]');if(t){show(+t.dataset.lg);TAC_GO('athlete');scrollTo(0,0)}});
ldraw(/[?&]ld=(\w+)/.exec(location.search)?.[1]||'TRA')}

/* home: next competitions, live now; champions page */
{const D0=new Date(),T=new Date(D0.getFullYear(),D0.getMonth(),D0.getDate()).getTime(),day=864e5,P=s=>{const a=s.split('-');return new Date(+a[0],a[1]-1,+a[2]).getTime()};
const es=[...document.querySelectorAll('.hm-ev')];let n=0,lv=[];
es.forEach(e=>{const s=P(e.dataset.s),x=P(e.dataset.e);if(x<T){e.classList.add('past');return}
const live=s<=T,d=Math.round((s-T)/day),st=e.querySelector('.hm-st b');if(live)lv.push(e);
if(n===0){e.classList.add('first');if(live)e.classList.add('live');st.textContent=live?'Live now':d===1?'Next up · tomorrow':'Next up · in '+d+' days'}
if(n>5)e.classList.add('off');n++});
const al=document.querySelector('.hm-al.live');if(al&&lv.length){al.hidden=false;al.querySelector('span').textContent=lv.map(e=>e.querySelector('.hm-tt').textContent+' · '+e.querySelector('.hm-ci').textContent).join('  |  ')+' →'}
if(!n){const b=document.querySelector('.hm-evs');if(b)b.innerHTML='<p class="hm-src">No competitions announced yet. See the full calendar.</p>'}
const tb=document.querySelector('.hm-tabs');if(tb)tb.addEventListener('click',e=>{const b=e.target.closest('.ybib');if(!b)return;tb.querySelectorAll('.ybib').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.hm-p').forEach(p=>p.classList.toggle('on',p.dataset.t===b.dataset.t))});
document.addEventListener('click',e=>{const t=e.target.closest('button.hm-n');if(!t)return;const i=A.findIndex(a=>a[0]==t.dataset.wg);if(i>=0){show(i);TAC_GO('athlete');scrollTo(0,0)}});}

/* power ranking: boards drawn from D.PK */
{const box=document.getElementById('hmpk'),TABS=[["tra", "Individual \u00b7 Olympic event", [["Women", "Women Individual"], ["Men", "Men Individual"]]], ["syn", "Pairs", [["Women", "Women Synchro"], ["Men", "Men Synchro"], ["Mixed", "Mixed Synchro"]]], ["dmt", "", [["Women", "Women Double-Mini"], ["Men", "Men Double-Mini"]]], ["tum", "", [["Women", "Women Tumbling"], ["Men", "Men Tumbling"]]]],ix=new Map(A.map((a,i)=>[String(a[0]),i]));let V='ath',Y='2026',T='tra';
const nm=r=>{const ids=r[0].split('|'),ns=r[1].split(' & ');return ns.map((n,k)=>ix.has(ids[k])?`<button type="button" class="hm-n" data-wg="${ids[k]}">${esc(n)}</button>`:esc(n)).join(' <i class="amp">&amp;</i> ')};
function draw(){if(!box)return;const t=TABS.find(x=>x[0]===T),P0=(D.PK||{})[Y]||{},P=V==='nat'?(P0.NAT||{}):P0;
box.innerHTML=(t[1]?`<p class="hm-ps">${t[1]}</p>`:'')+'<div class="pgrid">'+t[2].map(g=>{const rows=P[g[1]]||[];if(!rows.length)return `<article class="poll lead soonb hm-pk"><div class="phd"><span class="stt">${g[0]} · ${Y}</span></div><h3>${g[0]}</h3><div class="psub">No results for this season in our data yet.</div></article>`;const mx=V==='nat'?rows[0][1]:rows[0][3];
return `<article class="poll voted lead hm-pk"><div class="phd"><span class="tg ${T==='syn'?'tra':T}">${T==='syn'?'TRA':T.toUpperCase()}</span><span class="stt">${g[0]} · ${Y}</span></div><h3>${g[0]}</h3><div class="opts">`+rows.map((r,k)=>{if(V==='nat')r=['',D.CN[r[0]]||r[0],r[0],r[1]];const p=Math.round(100*r[3]/mx),who=`<i class="rk">${k+1}</i>${V==='nat'?esc(r[1]):nm(r)} <small>${fl(r[2])}${r[2]}</small>`;
return T==='tum'?`<div class="lane${k?'':' win'}" style="--n:${p}"><i class="fill"></i><span class="lb">${who}</span><em><b>${r[3]}</b> pts</em></div>`:`<div class="spo${k?'':' win'}" style="--p:${p}%"><span class="sl">${who}</span><span class="sline"><i class="spad"></i><span class="sp">${sp}</span><i class="knob"></i><em>${r[3]}<small> pts</small></em></span></div>`}).join('')+'</div></article>'}).join('')+'</div>'}
const py=document.querySelector('.hm-py'),pt=document.querySelector('.hm-pt');
if(py)py.addEventListener('click',e=>{const b=e.target.closest('.ybib');if(!b)return;Y=b.dataset.y;py.querySelectorAll('.ybib').forEach(x=>x.classList.toggle('on',x===b));draw()});
if(pt)pt.addEventListener('click',e=>{const b=e.target.closest('.chip2');if(!b)return;T=b.dataset.t;pt.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===b));draw()});
const pv=document.querySelector('.hm-pv');if(pv)pv.addEventListener('click',e=>{const b=e.target.closest('.chip2');if(!b)return;V=b.dataset.v;pv.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===b));draw()});
draw()}

/* world cup race: standings and duels drawn from D.WR (all numbers arrive computed) */
{const W=D.WR||{cats:{}},box=document.getElementById('wrbox'),TABS=[["tra", [["Women", "Women Individual"], ["Men", "Men Individual"]]], ["syn", [["Women", "Women Synchro"], ["Men", "Men Synchro"], ["Mixed", "Mixed Synchro"]]], ["dmt", [["Women", "Women Double-Mini"], ["Men", "Men Double-Mini"]]], ["tum", [["Women", "Women Tumbling"], ["Men", "Men Tumbling"]]]],ix=new Map(A.map((a,i)=>[String(a[0]),i]));
let T='tra',G=0,R=-1;
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th');
const nm=r=>{const ids=r[0].split('|'),ns=r[1].split(' & ');return ns.map((n,k)=>ix.has(ids[k])?`<button type="button" class="hm-n" data-wg="${ids[k]}">${esc(n)}</button>`:esc(n)).join(' <i class="amp">&amp;</i> ')};
const cat=()=>{const t=TABS.find(x=>x[0]===T);return t[1][Math.min(G,t[1].length-1)]};
function duel(d,S,C,last){const a=S.rows[d.a],b=S.rows[d.b];if(!a||!b)return '';const nx=C.rounds[R+1],sh=x=>esc(x[1].split(' & ').map(n=>n.split(' ').slice(-1)[0]).join(' & '));
const big=x=>{const ps=x[1].split(' & ');return ps.length>1?ps.map(n=>`<span>${esc(n.split(' ').slice(-1)[0])}</span>`).join('<i>&amp;</i>'):`<small>${esc(ps[0].split(' ').slice(0,-1).join(' '))}</small><span>${esc(ps[0].split(' ').slice(-1)[0])}</span>`};
const cor=(x,i,side)=>`<div class="wr-co ${side}"><em>${ord(i+1)} place</em><p class="wr-fl">${fl(x[2])}<b>${x[2]}</b></p><h4>${big(x)}</h4><strong>${x[3]}<small>pts</small></strong><p class="wr-lk">${nm(x)}</p></div>`;
const LB=['Wins','Podiums','Finals','Best place','World Cups'],tape=LB.map((l,k)=>{const x=d.ta[k],y=d.tb[k],w=k===3?(x<y?1:y<x?2:0):k===4?0:(x>y?1:y>x?2:0),f=v=>k===3?ord(v):v;
return `<li><b class="${w===1?'w':''}">${f(x)}</b><span>${l}</span><b class="${w===2?'w':''}">${f(y)}</b></li>`}).join('');
const tgt=n=>n===1?'Win':'Top '+n;let mv;
if(last)mv=`<div class="wr-mv fin"><div><small>${d.k==='title'?'Series winner':'On the podium'}</small><b>${sh(a)}</b><span>by ${d.gap} point${d.gap===1?'':'s'} after ${C.rounds.length} round${C.rounds.length===1?'':'s'}</span></div></div>`;
else{const L=d.safe===99?['Safe','cannot be passed in '+esc(nx[0])]:d.safe>0?[tgt(d.safe),'keeps the place whatever '+sh(b)+' does']:['Open duel','a win for '+sh(b)+' changes the order'];
const Rr=d.safe===99?['Out of reach','not even a win is enough in '+esc(nx[0])]:d.need>0?[tgt(d.need),'goes ahead if '+sh(a)+' adds no points']:['Needs help','a win is not enough alone'];
mv=`<div class="wr-mv"><div><small>${sh(a)} needs</small><b>${L[0]}</b><span>${L[1]}</span></div><p>Next round<b>${esc(nx[0])}</b><span>${nx[1]}</span></p><div><small>${sh(b)} needs</small><b>${Rr[0]}</b><span>${Rr[1]}</span></div></div>`}
return `<article class="wr-vx ${T}"><header><span>Round ${R+1} of ${C.rounds.length} · ${esc(C.rounds[R][0])}</span><b>${d.k==='title'?(last?'The title':'Fight for the title'):(last?'The podium':'Fight for the podium')}</b></header>
<div class="wr-hp"><i style="--w:100%"></i><u>${d.gap}<small>pt${d.gap===1?'':'s'}</small></u><i class="r" style="--w:${Math.round(100*b[3]/a[3])}%"></i></div>
<div class="wr-ring">${cor(a,d.a,'l')}<div class="wr-vsb"><b>VS</b></div>${cor(b,d.b,'r')}</div><ul class="wr-tp">${tape}</ul>${mv}</article>`}
function draw(){if(!box)return;const t=TABS.find(x=>x[0]===T),g=cat(),C=W.cats[g[1]];
document.querySelector('.wr-gt').innerHTML=t[1].map((x,i)=>`<button type="button" class="chip2${i===Math.min(G,t[1].length-1)?' on':''}" data-g="${i}">${x[0]}</button>`).join('');
const rd=document.querySelector('.wr-rd');if(!C){rd.innerHTML='';box.innerHTML='<p class="hm-src">No World Cup results for this event in the season.</p>';return}
if(R<0||R>=C.rounds.length)R=C.rounds.length-1;const last=R===C.rounds.length-1,S=C.after[R];
rd.innerHTML=C.rounds.map((r,i)=>`<button type="button" class="${i===R?'on':''}" data-r="${i}"><small>After round ${i+1} · ${r[1]}</small><b>${esc(r[0])}</b></button>`).join('');
box.innerHTML='<div class="wr-du">'+S.duels.map(d=>duel(d,S,C,last)).join('')+'</div><div class="wr-sc"><table class="wr-tb"><thead><tr><th></th><th>'+(T==='syn'?'Pair':'Athlete')+'</th>'
+C.rounds.slice(0,R+1).map(r=>`<th>${esc(r[0])}</th>`).join('')+'<th>Points</th></tr></thead><tbody>'
+S.rows.map((r,k)=>`<tr class="${k===2?'cut':''}"><td>${k+1}</td><td>${nm(r)}<small>${fl(r[2])}${r[2]}</small></td>`+r[4].map((p,j)=>`<td class="pl">${p==null?'':`<i class="${r[5].includes(j)?(p===1?'g':''):'off'}">${p}</i>`}</td>`).join('')+`<td class="pts">${r[3]}</td></tr>`).join('')+'</tbody></table></div>'}
const pg=document.getElementById('v-wr');
if(pg)pg.addEventListener('click',e=>{let b;
if(b=e.target.closest('.wr-vw .chip2')){pg.querySelectorAll('.wr-vw .chip2').forEach(x=>x.classList.toggle('on',x===b));pg.querySelectorAll('.wr-pane').forEach(x=>x.classList.toggle('on',x.dataset.p===b.dataset.v));return}
if(b=e.target.closest('.wr-dt .chip2')){T=b.dataset.t;G=0;R=-1;pg.querySelectorAll('.wr-dt .chip2').forEach(x=>x.classList.toggle('on',x===b));draw();return}
if(b=e.target.closest('.wr-gt .chip2')){G=+b.dataset.g;R=-1;draw();return}
if(b=e.target.closest('.wr-rd button')){R=+b.dataset.r;draw()}});
const cd=document.getElementById('wrcd');if(cd){const n=Math.ceil((new Date('2027-05-28T00:00:00')-new Date())/864e5);cd.textContent=n>1?n+' days':n===1?'1 day':'Under way'}
draw()}

/* preview: cards drawn from D.PV (all numbers arrive computed) */
{const P=D.PV||{cats:{}},box=document.getElementById('pvbox'),st=document.querySelector('.pv-st'),ix=new Map(A.map((a,i)=>[String(a[0]),i]));let C=Object.keys(P.cats)[0];
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th'),ROLE=k=>k<3?'Title contender':k<8?'Final contender':'Outsider';
function card(r,k,S,mx){const ps=r.n.split(' '),ln=esc(ps.slice(-1)[0]),fn=esc(ps.slice(0,-1).join(' ')),bd=Object.keys(S.badges).filter(b=>S.badges[b]===r.id);
const nm=ix.has(r.id)?`<button type="button" class="hm-n" data-wg="${r.id}"><small>${fn}</small>${ln}</button>`:`<small>${fn}</small>${ln}`;
const res=r.act<=3?['md','Medal'] :r.act<=8?['','Final']:['out','No final'];
return `<article class="pv-c" style="--k:${k}"><span class="pv-rk">${k+1}</span><em>${ROLE(k)}</em><p class="pv-cc">${fl(r.cc)}${r.cc}</p><h4>${nm}</h4><div class="pv-bd">${bd.map(b=>`<span>${b}</span>`).join('')}</div>
<div class="pv-l5"><small>Last five</small>${r.l5.map(p=>`<i class="${p<=3?'p':p<=8?'f':''}">${p}</i>`).join('')||'<small>no results</small>'}</div>
<div class="pv-pw"><i style="--w:${Math.round(100*r.idx/mx)}%"></i></div>
<div class="pv-mt"><div><small>Form</small><b>${r.idx}</b></div><div><small>Completed</small><b>${r.rt?r.done+'<u>of '+r.rt+'</u>':'—'}</b></div><div><small>Average</small><b>${r.avg==null?'—':r.avg.toFixed(2)}</b></div><div><small>Best</small><b>${r.best==null?'—':r.best.toFixed(2)}</b></div></div>
<div class="pv-rs ${res[0]}"><b>${ord(r.act)}</b>${res[1]} in the real competition</div></article>`}
function draw(){if(!box)return;const S=P.cats[C];if(!S){box.innerHTML='';return}const mx=S.rows[0].idx||1;
box.innerHTML=`<p class="pv-sum"><b>${S.called} of 8</b>finalists were called by the form index, and ${S.medalsIn} of the 3 medallists were among the eight favourites. Podium: ${S.medals.map(esc).join(', ')}. ${S.entries} athletes took part.</p>
<div class="pv-top">${S.rows.slice(0,3).map((r,k)=>card(r,k,S,mx)).join('')}</div><div class="pv-ls">${S.rows.slice(3).map((r,k)=>card(r,k+3,S,mx)).join('')}</div>`}
const pg=document.getElementById('v-pv');
if(pg)pg.addEventListener('click',e=>{let b;
if(b=e.target.closest('.pv-gt .chip2')){C=b.dataset.c;pg.querySelectorAll('.pv-gt .chip2').forEach(x=>x.classList.toggle('on',x===b));draw();return}
if(b=e.target.closest('.pv-tg button')){pg.querySelectorAll('.pv-tg button').forEach(x=>x.classList.toggle('on',x===b));st.classList.toggle('post',b.dataset.m==='post')}});
draw()}

/* road to Paris 2024: replay drawn from D.OQ (all numbers arrive computed) */
{const O=D.OQ||{cats:{}},box=document.getElementById('oqbox'),ix=new Map(A.map((a,i)=>[String(a[0]),i]));let C='Women Individual',R=-1;
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th'),ST={in:'In',out:'Out',W:'Via Worlds',X:'Country full'};
const nm=r=>ix.has(r[1])?`<button type="button" class="hm-n" data-wg="${r[1]}">${esc(r[2])}</button>`:esc(r[2]);
function big(r){const ps=r[2].split(' ');return `<small>${esc(ps.slice(0,-1).join(' '))}</small><span>${esc(ps.slice(-1)[0])}</span>`}
function duel(d,S){if(!d)return '';const a=S.rows.find(r=>r[0]===d.a+1),b=S.rows.find(r=>r[0]===d.b+1);if(!a||!b)return '';const nx=d.next!=null?O.rounds[d.next]:null,sa=esc(a[2].split(' ').slice(-1)[0]),sb=esc(b[2].split(' ').slice(-1)[0]);
const cor=(r,side,lab)=>`<div class="wr-co ${side}"><em>${lab} · ${ord(r[0])} in the ranking</em><p class="wr-fl">${fl(r[3])}<b>${r[3]}</b></p><h4>${big(r)}</h4><strong>${r[4]}<small>pts</small></strong><p class="wr-lk">${nm(r)}</p></div>`;
let mv;if(!nx)mv=`<div class="wr-mv fin"><div><small>Final cut</small><b>${sa} goes to Paris</b><span>${d.gap} point${d.gap===1?'':'s'} ahead of ${sb}</span></div></div>`;
else{const t=n=>n===1?'Win':'Top '+n,L=d.safe===99?['Safe','cannot be caught in '+esc(nx.city)]:d.safe>0?[t(d.safe),'keeps the place whatever '+sb+' does']:['Open duel','a win for '+sb+' changes it'],
Rr=d.need>0?[t(d.need),'jumps above '+sa+' if '+sa+' adds no points']:['Out of reach','not even a win is enough'];
mv=`<div class="wr-mv"><div><small>${sa} needs</small><b>${L[0]}</b><span>${L[1]}</span></div><p>Next World Cup<b>${esc(nx.city)}</b><span>${nx.date}</span></p><div><small>${sb} needs</small><b>${Rr[0]}</b><span>${Rr[1]}</span></div></div>`}
return `<article class="wr-vx tra oq-du"><header><span>The bubble · last place in against first place out</span><b>${nx?'Fight for the last ticket':'The last ticket'}</b></header>
<div class="wr-hp"><i style="--w:100%"></i><u>${d.gap}<small>pt${d.gap===1?'':'s'}</small></u><i class="r" style="--w:${a[4]?Math.round(100*b[4]/a[4]):0}%"></i></div>
<div class="wr-ring">${cor(a,'l','Last in')}<div class="wr-vsb"><b>VS</b></div>${cor(b,'r','First out')}</div>${mv}</article>`}
function draw(){if(!box)return;const A2=O.cats[C];if(!A2)return;if(R<0)R=A2.length-1;const S=A2[R];
document.querySelector('.oq-rd').innerHTML=O.rounds.map((r,i)=>`<button type="button" class="${i===R?'on ':''}${r.kind}" data-r="${i}"><small>${r.kind==='wch'?'World Championships':'World Cup'} · ${r.date}</small><b>${esc(r.city)}</b></button>`).join('');
const li=S.duel?S.duel.a+1:null,fo=S.duel?S.duel.b+1:null;let rows='';
S.rows.forEach(r=>{const m=r[7],mv=m==null?'<i class="mv eq">new</i>':m>0?`<i class="mv up">▲${m}</i>`:m<0?`<i class="mv dn">▼${-m}</i>`:'<i class="mv eq">–</i>';
rows+=`<div class="oq-r ${r[6]}${r[0]===li||r[0]===fo?' bub':''}"><span class="ps">${r[0]}</span>${mv}<span class="nm">${nm(r)}<small>${fl(r[3])}${r[3]}</small></span><span class="rs">${r[5]} result${r[5]===1?'':'s'}</span><span class="pt">${r[4]}</span><span class="st">${ST[r[6]]}</span></div>`;
if(r[0]===li)rows+=`<div class="oq-cut">Cut line</div>`});
box.innerHTML=(S.worlds.length?`<div class="oq-wq"><small>Qualified at the Worlds</small>${S.worlds.map(w=>`<span>${fl(w[2])}${esc(w[1])}</span>`).join('')}</div>`:'')+duel(S.duel,S)+`<div class="oq-grid">${rows}</div>`}
const pg=document.getElementById('v-wr');
if(pg)pg.addEventListener('click',e=>{let b;
if(b=e.target.closest('.oq-gt .chip2')){C=b.dataset.c;R=-1;pg.querySelectorAll('.oq-gt .chip2').forEach(x=>x.classList.toggle('on',x===b));draw();return}
if(b=e.target.closest('.oq-rd button')){R=+b.dataset.r;draw()}});
draw()}

/* predictions */
{const pdGo=()=>{const P=D.PD,API='/api/predictions',LS=localStorage,el=id=>document.getElementById(id);if(P&&el('pdbody')){
const tok=LS.getItem('tac_pd_token')||(()=>{const a=new Uint8Array(16);crypto.getRandomValues(a);const t=[...a].map(b=>b.toString(16).padStart(2,'0')).join('');LS.setItem('tac_pd_token',t);return t})();
let mine=JSON.parse(LS.getItem('tac_pd_picks')||'{}'),sum={},cur=P.contests.find(c=>Date.parse(c.lock)>Date.now()&&c.kind==='event')||P.contests[0],cat=cur.cats[0],kind=cur.kinds[0],q='',note=null;
const key=(c,k,t)=>c.id+'|'+k+'|'+t,locked=c=>Date.parse(c.lock)<=Date.now(),MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],dd=s=>{const a=s.split('-');return +a[2]+' '+MON[a[1]-1]};
const list=c=>c.europe?P.candsEU[cat]:P.cands[cat],who=(id)=>P.cands[cat].find(x=>x[0]===id)||P.candsEU[cat].find(x=>x[0]===id)||[id,'—',''];
const json=r=>(r.headers.get('content-type')||'').includes('application/json')?r.json():Promise.reject(new Error('offline'));
function loadSum(){fetch(API+'/summary?contest='+cur.id).then(json).then(s=>{sum=s;draw()}).catch(()=>{sum={}})}
function tabs(){el('pdtabs').innerHTML=P.contests.map((c,i)=>`<button type="button" role="tab" data-i="${i}" class="${c===cur?'on':''}${locked(c)?' lk':''}" aria-selected="${c===cur}"><small>${c.kind==='series'?'All season':dd(c.start)+(locked(c)?' · locked':'')}</small>${c.kind==='series'?'Series champions':esc(c.city)}</button>`).join('');
el('pdtabs').querySelectorAll('button').forEach(b=>b.onclick=()=>{cur=P.contests[+b.dataset.i];cat=cur.cats[0];kind=cur.kinds[0];q='';note=null;tabs();draw();loadSum()})}
function pct(id){const s=((sum.counts||{})[cat]||{})[kind]||{},n=(sum.players||{})[cat+'|'+kind]||0;return n?Math.round(100*(s[id]||0)/n):null}
function draw(){const L=locked(cur),k=key(cur,cat,kind),pk=mine[k]||[],need=P.picks[kind],head=cur.kind==='series'?`World Cup series ${P.season}`:`${esc(cur.name)} · ${esc(cur.city)}`;
const chips=cur.kind==='series'?'':`<div class="pd-chips">${cur.cats.map(c=>`<button type="button" data-c="${c}" class="${c===cat?'on':''}">${P.cats[c]}</button>`).join('')}</div><div class="pd-chips">${cur.kinds.map(t=>`<button type="button" data-k="${t}" class="${t===kind?'on':''}">${t==='finalists'?'Who reaches the final':'Final top 8'}</button>`).join('')}</div>`;
const slots=cur.kind==='series'?`<div class="pd-slots pd-ser">${cur.cats.map(c=>{const p=(mine[key(cur,c,'champion')]||[])[0],w=p&&(P.cands[c].find(x=>x[0]===p)||[p,'—','']);return `<button type="button" class="pd-slot${p?' f':' e'}${c===cat?' act':''}" data-c="${c}"><i></i><span><small>${P.cats[c]}</small><b>${p?fl(w[2])+esc(w[1]):'Pick the champion'}</b></span></button>`}).join('')}</div>`
:`<div class="pd-slots">${Array.from({length:need},(_,n)=>{const p=pk[n],w=p&&who(p);return `<button type="button" class="pd-slot${p?' f':' e'}${kind==='top8'&&n<3?' p'+(n+1):''}" data-n="${n}"${L?' disabled':''}><i>${kind==='top8'?n+1:''}</i><span><small>${kind==='top8'?'Place '+(n+1):'Finalist'}</small><b>${p?fl(w[2])+esc(w[1]):'Empty'}</b></span></button>`}).join('')}</div>`;
const cands=list(cur).filter(x=>!q||x[1].toLowerCase().includes(q)||x[2].toLowerCase()===q);
el('pdbody').innerHTML=`<section class="pd-stage"><div class="pd-head"><h3>${head}</h3><em>${cur.kind==='series'?'One champion per category':kind==='finalists'?'Pick the 8 finalists':'Pick the final top 8, in order'}</em></div>
${L?`<p class="pd-lock">Locked: the competition has started. Picks can no longer change.</p>`:''}${chips}
<div class="pd-grid">${slots}<div class="pd-list"><input type="search" id="pdq" placeholder="Search ${P.cats[cat]}" value="${esc(q)}" aria-label="Search athletes"><ol>${cands.map(x=>{const pc=pct(x[0]);return `<li><button type="button" data-id="${x[0]}" class="${pk.includes(x[0])?'in':''}"${L?' disabled':''}>${fl(x[2])}<span>${esc(x[1])}</span><em>${pc==null?esc(x[2]):pc+'%'}</em>${pc?`<u style="width:${pc}%"></u>`:''}</button></li>`}).join('')}</ol></div></div>
<div class="pd-bar"><span class="pd-msg${note?' '+note[1]:''}" id="pdmsg">${note?esc(note[0]):pk.length+'/'+need+' picked'}${note?'':''}${(sum.players||{})[cat+'|'+kind]?' · '+(sum.players[cat+'|'+kind]===1?'1 person':sum.players[cat+'|'+kind]+' people')+' predicted this':''}</span>${L?'':'<button type="button" class="btn red" id="pdsave">Save my picks</button>'}</div></section>`;
const b=el('pdbody');b.querySelectorAll('[data-c]').forEach(x=>x.onclick=()=>{cat=x.dataset.c;q='';draw()});b.querySelectorAll('[data-k]').forEach(x=>x.onclick=()=>{kind=x.dataset.k;draw()});
b.querySelectorAll('.pd-slot[data-n]').forEach(x=>x.onclick=()=>{const a=(mine[k]||[]).slice();a.splice(+x.dataset.n,1);mine[k]=a;keep();draw()});
b.querySelectorAll('.pd-list li button').forEach(x=>x.onclick=()=>{const id=x.dataset.id;let a=(mine[k]||[]).slice();if(a.includes(id))a=a.filter(v=>v!==id);else if(need===1)a=[id];else if(a.length<need)a.push(id);mine[k]=a;keep();draw()});
const qi=el('pdq');qi.oninput=()=>{q=qi.value.trim().toLowerCase();const p=qi.selectionStart;draw();const n=el('pdq');n.focus();n.setSelectionRange(p,p)};
const sv=el('pdsave');if(sv)sv.onclick=save}
function keep(){note=null;LS.setItem('tac_pd_picks',JSON.stringify(mine))}
function say(t,c){note=c?[t,c]:null;const m=el('pdmsg');m.textContent=t;m.className='pd-msg '+(c||'')}
function save(){const todo=cur.kind==='series'?cur.cats.map(c=>[c,'champion']).filter(z=>(mine[key(cur,z[0],z[1])]||[]).length):[[cat,kind]];
const bad=todo.find(z=>(mine[key(cur,z[0],z[1])]||[]).length!==P.picks[z[1]]);if(!todo.length||bad){say(`Pick ${P.picks[kind]} athletes before saving.`,'err');return}
say('Saving…');
Promise.all(todo.map(z=>fetch(API,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({token:tok,contest:cur.id,category:z[0],kind:z[1],picks:mine[key(cur,z[0],z[1])]})}).then(r=>json(r).then(j=>r.ok?j:Promise.reject(new Error(j.error||'error'))))))
.then(()=>{say('Saved. You can change your picks until the competition starts.','ok');loadSum()})
.catch(e=>say(e.message==='offline'?'Saving opens very soon. Your picks are kept on this device.':e.message,'err'))}
tabs();draw();loadSum();
fetch(API+'/mine',{headers:{'x-player-token':tok}}).then(json).then(m=>{(m.picks||[]).forEach(p=>{mine[p.contest+'|'+p.category+'|'+p.kind]=p.picks});keep();draw()}).catch(()=>{})}};document.readyState==='loading'?document.addEventListener('DOMContentLoaded',pdGo):setTimeout(pdGo)}

/* eras */
{const erGo=()=>{const R=D.ER,body=document.getElementById('erbody');if(!R||!body)return;let disc='TRA',g='W';
const grp=d=>d==='TRA'?'TRA':'DT',band=d=>d==='TUM'?'tum':'tra',ix=new Map(A.map((a,i)=>[a[0],i]));
const who=(id,nm)=>ix.has(id)?`<a href="#athlete" data-i="${ix.get(id)}">${esc(nm)}</a>`:esc(nm);
const fmt=r=>r.label==='Highest difficulty'?r.value.toFixed(1):r.label==='Best final score'?r.value.toFixed(3).replace(/0$/,''):r.value.toFixed(2);
const LB={'Best final score':'Best final score','Highest difficulty':'Highest difficulty','Best execution':'Best execution','Best time of flight':'Best time of flight','Best horizontal displacement':'Best HD'};
function draw(){const es=R[grp(disc)].slice().reverse();
document.getElementById('errail').innerHTML=es.map(e=>`<a href="#era-${e.id}" data-e="${e.id}"><small>${e.from}–${e.to}</small>${esc(e.name)}</a>`).join('');
body.innerHTML=es.map(e=>{const d=((e.d||{})[disc]||{})[g]||{},rec=d.rec||[],ic=d.icons||[];
return `<article class="er-era" id="era-${e.id}"><div class="er-top"><div><span class="er-yr">${e.from}–${e.to}</span><h3 class="er-nm">${esc(e.name)}</h3><p class="er-tag">${esc(e.tag)}</p></div>
<ul class="er-ch"><h4>What changed</h4>${e.changes.map(c=>`<li>${esc(c)}</li>`).join('')}</ul></div><div class="er-band ${band(disc)}"></div>
<div class="er-bot"><div><h4>Records of the era</h4>${rec.length?`<div class="er-rec">${rec.map(r=>`<div><b>${fmt(r)}</b><small>${LB[r.label]}</small><em>${who(r.id,r.name)} ${fl(r.cc)}<br>${esc(r.where)} · ${r.year}</em></div>`).join('')}</div>`:'<p class="er-none">No digital result books for this era yet: its records are being added.</p>'}</div>
<div><h4>Era icons · titles</h4>${ic.length?`<div class="er-ic">${ic.map((a,k)=>`<${ix.has(a.id)?`a href="#athlete" data-i="${ix.get(a.id)}"`:'span class="x"'}><i>${k+1}</i><b>${esc(a.name)}<small>${fl(a.cc)}${esc(a.cc)}</small></b><u>${a.gold?`<em class="g">${a.gold}</em>`:''}${a.silver?`<em class="s">${a.silver}</em>`:''}${a.bronze?`<em class="b">${a.bronze}</em>`:''}</u></${ix.has(a.id)?'a':'span'}>`).join('')}</div>`:'<p class="er-none">No individual medals at the Olympic Games, World or European Championships in our data for this era yet.</p>'}</div></div></article>`}).join('');
body.querySelectorAll('a[data-i]').forEach(a=>a.onclick=()=>{show(+a.dataset.i)});
document.querySelectorAll('#errail a').forEach(a=>a.onclick=ev=>{ev.preventDefault();document.getElementById('era-'+a.dataset.e).scrollIntoView({behavior:'smooth'})})}
document.querySelectorAll('#erdisc button').forEach(b=>b.onclick=()=>{disc=b.dataset.d;document.querySelectorAll('#erdisc button').forEach(x=>x.classList.toggle('on',x===b));draw()});
document.querySelectorAll('.er-g button').forEach(b=>b.onclick=()=>{g=b.dataset.g;document.querySelectorAll('.er-g button').forEach(x=>x.classList.toggle('on',x===b));draw()});draw()};
document.readyState==='loading'?document.addEventListener('DOMContentLoaded',erGo):setTimeout(erGo)}

/* live streams: state of each competition by today's date */
{const day=864e5,n=new Date(),T=new Date(n.getFullYear(),n.getMonth(),n.getDate()).getTime(),P=s=>{const a=s.split('-');return new Date(+a[0],a[1]-1,+a[2]).getTime()};
document.querySelectorAll('.ls-ev').forEach(e=>{const s=P(e.dataset.s),f=P(e.dataset.e),l=e.querySelector('.ls-st');
if(T>f){e.classList.add('past');l.textContent='Finished'}else if(T>=s){e.classList.add('now');l.textContent='Live now'}else{const d=Math.round((s-T)/day);l.textContent=d===1?'Tomorrow':'In '+d+' days'}})}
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
card.innerHTML=`${SXV({a,i,ds,med,omed,oly,rs,ag,amed,es,e,yrs,best,ord,euro,DN})}
<div class="axtb"><div class="axth"><h3>Results</h3><div class="axy" style="margin:0"><button type="button" data-l="s" class="${tb===rs?'on':''}"${rs.length?'':' disabled'}>Senior · ${rs.length}</button><button type="button" data-l="a" class="${tb===ag?'on':''}"${ag.length?'':' disabled'}>Juniors and age groups · ${ag.length}</button></div></div><div class="axscroll"><table><thead><tr><th>Year</th><th>Competition</th><th>Event</th><th class="n">Qualif.</th><th class="n">Score</th><th class="n">Final</th><th class="n">Score</th></tr></thead><tbody>${tb.map((r,k)=>{const c=D.C[r[0]],ny=k===0||D.C[tb[k-1][0]][0]!==c[0],f=v=>v==null?'—':v.toFixed(2),pod=r[2]&&r[2]<4?`<span class="pod p${r[2]}">${r[2]}</span>`:(r[2]||'—');return `<tr><td class="y">${ny?c[0]:''}</td><td>${esc(c[2])}<small>${esc(D.F[c[1]])}</small></td><td>${esc(D.K[r[1]])}</td><td class="n">${r[4]||'—'}</td><td class="n">${f(r[5])}</td><td class="n">${pod}</td><td class="n">${f(r[3])}</td></tr>`}).join('')}</tbody></table></div></div>`;
card.insertAdjacentHTML('beforeend',`<div class="axtb axcmp"><h3>Compare with another athlete</h3><div class="cmpin"><input id="cmpq" placeholder="Type a name" aria-label="Compare with"><div id="cmpl"></div></div><div id="cmpout"></div></div>`);
const cq=card.querySelector('#cmpq'),cl=card.querySelector('#cmpl');cq.oninput=()=>{const r=cq.value.trim().length>1?find(cq.value).filter(j=>j!==i):[];cl.innerHTML=r.map(j=>`<button type="button" data-j="${j}">${fl(A[j][2])}<span class="cc">${esc(A[j][2])}</span>${esc(A[j][1])}</button>`).join('');cl.querySelectorAll('button').forEach(b=>b.onclick=()=>{cmp(i,+b.dataset.j);cq.value='';cl.innerHTML=''})};
card.querySelectorAll('.axy button[data-e]').forEach(b=>b.onclick=()=>show(i,+b.dataset.e));card.querySelectorAll('.axy button[data-l]').forEach(b=>b.onclick=()=>{lvl=b.dataset.l;show(i,ei);card.querySelector('.axth').scrollIntoView({block:'nearest'})});cur=i;TAC_ATHLETE(a)}
let cur=0;
function facts(i){const a=A[i],rs=D.R[i].filter(isSen),yrs=rs.map(r=>D.C[r[0]][0]),best=f=>{const v=rs.filter(r=>D.F[D.C[r[0]][1]]===f&&/^(Men|Women) (Individual|Double-Mini|Tumbling)$/.test(D.K[r[1]])).map(r=>r[2]||r[4]).filter(Boolean);return v.length?Math.min(...v):null};
return {a,seasons:yrs.length?Math.max(...yrs)-Math.min(...yrs)+1:0,comps:new Set(rs.map(r=>r[0])).size,finals:rs.filter(r=>r[2]).length,g:rs.filter(r=>r[2]===1).length,s:rs.filter(r=>r[2]===2).length,b:rs.filter(r=>r[2]===3).length,om:rs.filter(r=>isOly(r)&&r[2]&&r[2]<4).length,og:best('Olympic Games'),wc:best('World Championships'),ec:best('Continental Championships'),es:(D.E[a[0]]||[])}}
let cmpG=new Set(['career','medals','best','pb','routines','form','euro']);
const CMPG=[['career','Career'],['medals','Medals'],['best','Best results'],['pb','Personal bests'],['routines','Completed routines'],['form','Recent form'],['euro','Europeans in common']];
function cmp(i,j){const x=facts(i),y=facts(j),rows=[['Senior seasons','seasons',1,'career'],['Competitions','comps',1,'career'],['Finals reached','finals',1,'career'],['Gold','g',1,'medals'],['Silver','s',1,'medals'],['Bronze','b',1,'medals'],['Olympic event medals','om',1,'medals'],['Best at the Olympic Games · individual','og',-1,'best'],['Best at World Championships · individual','wc',-1,'best'],['Best at European Championships · individual','ec',-1,'best']].map(r=>[r[0],x[r[1]],y[r[1]],r[2],r[3]]);
{const px=(D.PB||{})[x.a[0]]||[],py=(D.PB||{})[y.a[0]]||[],free=(p,d,e)=>p.filter(q=>q[0]===d&&q[2]===0&&(e==null||q[1]===e));
const both=['TRA','DMT','TUM'].map(d=>[d,free(px,d).map(q=>q[1]).filter(e=>free(py,d).some(q=>q[1]===e)).sort().pop()]).filter(z=>z[1]);
both.forEach(([d,e])=>SXSK.forEach((l,li)=>{const a=free(px,d,e).find(q=>q[3]===li),b=free(py,d,e).find(q=>q[3]===li);if(a&&b)rows.push([SXSL[l]+' · '+(d==='TRA'?'trampoline':d==='DMT'?'double mini':'tumbling')+' · Code '+e.replace('-','–'),+sxFv(l,a[4]),+sxFv(l,b[4]),1,'pb'])}))}
{const fx=((D.EF||{})[x.a[0]]||[]).find(q=>q[0]==='a'),fy=((D.EF||{})[y.a[0]]||[]).find(q=>q[0]==='a');if(fx&&fy){rows.push(['Completed routines, % · trampoline, estimate',fx[4],fy[4],1,'routines'],['Completed routines · trampoline',fx[3],fy[3],1,'routines']);if(fx[5]!=null&&fy[5]!=null)rows.push(['Average score of completed routines',+fx[5].toFixed(2),+fy[5].toFixed(2),1,'routines'])}}
{const av=w=>{const r=((D.RF||{})[w]||[]).filter(q=>q[3]);return r.length?+(r.reduce((t,q)=>t+q[3],0)/r.length).toFixed(1):null},ax=av(x.a[0]),ay=av(y.a[0]);if(ax!=null&&ay!=null)rows.push(['Average place · last 5 competitions',ax,ay,-2,'form'])}
const com=x.es.filter(e=>y.es.some(f=>f[0]===e[0]&&f[1]===e[1])).sort((p,q)=>q[0]-p[0])[0];if(com){const f=y.es.find(f=>f[0]===com[0]&&f[1]===com[1]);[['Total score',2],['Difficulty',3],['Execution',4],['Time of flight',5],['Horizontal displacement',6]].forEach(t=>{if(com[t[1]]!=null&&f[t[1]]!=null)rows.push([t[0]+' · Europeans '+com[0]+' '+com[1],com[t[1]],f[t[1]],1,'euro'])})}
const c=(v,o,d)=>v!=null&&(o==null||(d>0?v>o:v<o))?' class="n win"':' class="n"',sh=v=>v==null?'—':v;
const IND=/^(Men|Women) (Individual|Double-Mini|Tumbling)$/,key=r=>r[0]+'|'+r[1],my=new Map(D.R[i].filter(r=>isSen(r)&&IND.test(D.K[r[1]])).map(r=>[key(r),r]));let hw=0,hl=0,hn=0;
D.R[j].filter(r=>isSen(r)&&my.has(key(r))).forEach(r=>{const m=my.get(key(r)),p=m[2]&&r[2]?[m[2],r[2]]:m[2]?[0,1]:r[2]?[1,0]:[m[4],r[4]];if(p[0]==null||p[1]==null)return;hn++;if(p[0]<p[1])hw++;else if(p[1]<p[0])hl++});
const big=a=>{const ps=a[1].split(' ');return `<small>${esc(ps.slice(0,a[6]?1:-1).join(' ')||ps[0])}</small><span>${esc(ps.slice(a[6]?1:-1).join(' '))}</span>`},
cor=(f,side,n)=>`<div class="wr-co ${side}"><em>${f.g+f.s+f.b} senior medal${f.g+f.s+f.b===1?'':'s'}</em><p class="wr-fl">${fl(f.a[2])}<b>${esc(f.a[2])}</b></p><h4>${big(f.a)}</h4><strong>${n}<small>ahead</small></strong></div>`,
wn=(v,o,d)=>v!=null&&(o==null||(d>0?v>o:v<o))?'w':'',od=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th'),fm=(v,d)=>v==null?'—':d===-1?od(v):v,tot=Math.max(1,hw+hl);
card.querySelector('#cmpout').innerHTML=`<article class="wr-vx cmpvx"><header><span>${hn?hn+' competition'+(hn===1?'':'s')+' against each other':'Never in the same individual event'}</span><b>Head to head</b></header>
<div class="wr-hp"><i style="--w:${hn?Math.round(100*hw/tot):0}%"></i><u>${hw}–${hl}</u><i class="r" style="--w:${hn?Math.round(100*hl/tot):0}%"></i></div>
<div class="wr-ring">${cor(x,'l',hw)}<div class="wr-vsb"><b>VS</b></div>${cor(y,'r',hl)}</div>
<div class="cmpf" role="group" aria-label="Metrics to compare">${CMPG.filter(g=>rows.some(r=>r[4]===g[0])).map(g=>`<button type="button" data-g="${g[0]}" class="${cmpG.has(g[0])?'on':''}" aria-pressed="${cmpG.has(g[0])}">${g[1]}</button>`).join('')}</div><ul class="wr-tp"></ul>
<p class="cmpnt">Pick the metrics to compare. Personal bests are compared only inside the latest era of the rules both athletes competed in. Head to head counts senior competitions where both were in the same individual event: the better place in the final, or in the qualification when neither reached it.${com?'':' No European Championships in common with component scores.'}</p></article>`;
const out=card.querySelector('#cmpout'),tp=out.querySelector('.wr-tp'),draw=()=>{const sh=rows.filter(r=>cmpG.has(r[4]));tp.innerHTML=sh.length?sh.map(r=>`<li><b class="${wn(r[1],r[2],r[3])}">${fm(r[1],r[3])}</b><span>${r[0]}</span><b class="${wn(r[2],r[1],r[3])}">${fm(r[2],r[3])}</b></li>`).join(''):'<li class="cmpe">Pick at least one group of metrics</li>'};
out.querySelectorAll('.cmpf button').forEach(b=>b.onclick=()=>{const g=b.dataset.g;cmpG.has(g)?cmpG.delete(g):cmpG.add(g);b.classList.toggle('on');b.setAttribute('aria-pressed',cmpG.has(g));draw()});draw()}
window.axShow=q=>{const r=find(q);if(r.length)show(r[0])};
const sug=['Gabriel Albuquerque','Bryony Page','Kirsty Way','Vasco Peso','Lea Labrousse','Fabian Vogel'].map(n=>find(n)[0]).filter(i=>i!=null);
document.getElementById('axsug').innerHTML='Try: '+sug.map(i=>`<button type="button" data-i="${i}">${esc(A[i][1])}</button>`).join('');document.querySelectorAll('#axsug button').forEach(b=>b.onclick=()=>show(+b.dataset.i));
const iq=/[?&]id=(\d+)/.exec(location.search),ii=iq?A.findIndex(a=>a[0]==iq[1]):-1;addEventListener('popstate',()=>{const q=/[?&]id=(\d+)/.exec(location.search),k=q?A.findIndex(a=>a[0]==q[1]):-1;if(k>=0&&k!==cur)show(k)});const aq=/[?&]a=([^&#]+)/.exec(location.search);if(ii>=0)show(ii);else if(aq)axShow(decodeURIComponent(aq[1]));else if(sug.length)show(sug[0]);
/* home search goes to the athlete card */
const hs=document.querySelector('#v-a .tsearch');if(hs){hs.querySelector('.sq').placeholder='Search an athlete by name or country';hs.onsubmit=e=>{e.preventDefault();const v=hs.querySelector('.sq').value;if(v.trim()){axShow(v);TAC_GO('athlete')}}}
/* record book */
{const ST=[['Total score',5,''],['Difficulty',6,''],['Execution',7,''],['Time of flight',8,' s'],['Horizontal displacement',9,'']];let rd='TRA',rg='W';
function rec(){const rows=D.EB.filter(r=>r[1]===rd&&r[2]===rg),ys=[...new Set(rows.map(r=>r[0]))].sort((a,b)=>b-a),st=ST.filter(s=>rows.some(r=>r[s[1]]!=null));
const cell=(y,sp,s)=>{const v=rows.filter(r=>r[0]===y&&r[11]===sp&&r[s[1]]!=null);if(!v.length)return '<td>—</td>';const m=Math.max(...v.map(r=>r[s[1]])),h=v.filter(r=>r[s[1]]===m);return `<td><b>${m.toFixed(s[1]===5||s[1]===8?2:1)}${s[2]}</b><small>${h.slice(0,2).map(r=>`${r[10]?`<a href="#athlete" data-w="${r[10]}">`:''}${esc(r[3])}${r[10]?'</a>':''} ${fl(r[4])}${r[4]}`).join('<br>')}${h.length>2?'<br>+'+(h.length-2)+' more':''}</small></td>`};
let era='';const tr=y=>{const e=(rows.find(r=>r[0]===y)||[])[12],head=e!==era?`<tr class="era"><td colspan="${st.length+1}">Code of Points ${String(e).replace('-','–')}</td></tr>`:'';era=e;
return head+`<tr><td class="y">${y}</td>${st.map(s=>cell(y,0,s)).join('')}</tr>`+(rows.some(r=>r[0]===y&&r[11]===1)?`<tr class="xsp"><td class="y">${y}<small>1st routine, special requirements</small></td>${st.map(s=>s[1]===6?'<td>—</td>':cell(y,1,s)).join('')}</tr>`:'')};
document.getElementById('rcbody').innerHTML=`<div class="axtb"><div class="axscroll"><table class="rct"><thead><tr><th>Europeans</th>${st.map(s=>`<th>${s[0]}</th>`).join('')}</tr></thead><tbody>${ys.map(tr).join('')}</tbody></table></div></div>`;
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
${(()=>{const nr=(D.NR||{})[cc];if(!nr)return '';const ix=new Map(A.map((a,i)=>[a[0],i])),DL={TRA:'Trampoline individual',DMT:'Double mini',TUM:'Tumbling'};
const lk=x=>ix.has(x[6])?`<a href="#athlete" data-i="${ix.get(x[6])}">${esc(A[ix.get(x[6])][1])}</a>`:'';
const body=['TRA','DMT','TUM'].flatMap(d=>['W','M'].map(g=>{const r=nr.filter(x=>x[0]===d&&x[1]===g);if(!r.length)return '';const cols=SXSK.map((l,li)=>li).filter(li=>r.some(x=>x[4]===li));
return `<h4 class="nrh"><span class="tg ${d.toLowerCase()}">${d}</span> ${DL[d]} · ${g==='W'?'Women':'Men'}</h4><div class="axscroll"><table class="nrt"><thead><tr><th>Era of the rules</th>${cols.map(c=>`<th class="n">${SXSL[SXSK[c]]}</th>`).join('')}</tr></thead><tbody>${sxEraKeys(r.map(x=>[x[2],x[3]])).map(([e,sp])=>`<tr${sp?' class="xsp"':''}><td>${sxEra(e,sp,1)}</td>${cols.map(c=>{const v=r.find(x=>x[2]===e&&x[3]===sp&&x[4]===c);return v?`<td class="n"><b>${sxFv(SXSK[c],v[5])}</b><small>${lk(v)}<br>${esc(D.EVN[v[7]])} · ${v[8]}</small></td>`:'<td class="n">—</td>'}).join('')}</tr>`).join('')}</tbody></table></div>`}).join(''));
return `<div class="axtb"><h3>National records <small>by era of the rules</small></h3>${body.join('')}<p class="axnone">Best completed routine or pass of an athlete of this federation in each era of the Code of Points. Eras are never compared: the scales and the rules changed (execution out of 30 until 2016 in trampoline and until 2018 in double mini and tumbling, horizontal displacement from 2017, new difficulty values from 2025). Until 2021 the first trampoline qualification routine had special requirements and was simpler, so its records are on their own line. Trampoline: semifinals and finals of all major competitions, plus the qualifications of the World Championships 2018 to 2026 and European Championships 2016 to 2026 (execution, difficulty, time of flight and HD only from those qualifications). Double mini and tumbling: European Championships qualifications 2016 to 2026 only.</p></div>`})()}<div class="axtb"><h3>Athletes</h3><div class="axscroll"><table><thead><tr><th>Athlete</th><th>Disciplines</th><th class="n">Senior finals</th><th class="n">Medals</th></tr></thead><tbody>${per.slice(0,25).map(p=>{const a=A[p[0]],ds=[...new Set(D.R[p[0]].map(r=>DISC(r[1])).filter(Boolean))];return `<tr><td><a href="#athlete" data-i="${p[0]}"><b>${esc(a[1])}</b></a><small>${a[3]==='W'?'Women':'Men'}${a[4]?' · born '+a[4]:''}</small></td><td>${ds.map(d=>`<span class="tg ${d.toLowerCase()}">${d}</span>`).join(' ')}</td><td class="n">${p[4]}</td><td class="n"><span class="pod p1">${p[1]}</span> <span class="pod p2">${p[2]}</span> <span class="pod p3">${p[3]}</span></td></tr>`}).join('')}</tbody></table></div>${per.length>25?`<p class="axnone">Showing the 25 athletes with most medals, of ${per.length}.</p>`:''}</div>`;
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
const R={home:'v-a',tra:'v-tra',dmt:'v-dmt',tum:'v-tum',roadmap:'v-roadmap',stats:'v-stats',commission:'v-commission',news:'v-news',hof:'v-hof',votes:'v-v4',awards:'v-aw',leaders:'v-ld',athlete:'v-at',legends:'v-lg',champions:'v-ch',ranking:'v-pk',race:'v-wr',preview:'v-pv',predict:'v-pd',eras:'v-er',live:'v-lv',rules:'v-rl',records:'v-rc',countries:'v-co',calendar:'v-cal',proposals:'v-pr',guide:'v-gd',data:'v-ab',submit:'v-submit'};
function route(){const h=TAC_ROUTE();if(!R[h])return;document.querySelectorAll('.var').forEach(v=>v.classList.toggle('on',v.id===R[h]));document.querySelectorAll('[data-r]').forEach(a=>a.classList.toggle('on',a.dataset.r===h));scrollTo(0,0);tc();if(h==='stats')_st();if(h==='roadmap')_rd()}
addEventListener('tac:route',route);route();

/* forms (were inline handlers) */
document.querySelectorAll('form.tsearch').forEach(f=>f.addEventListener('submit',e=>e.preventDefault()));
{const f=document.getElementById('pform');if(f)f.addEventListener('submit',e=>{e.preventDefault();f.classList.add('sent');scrollTo({top:0,behavior:'smooth'})})}
