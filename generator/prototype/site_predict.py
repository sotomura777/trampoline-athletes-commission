# PREDICTIONS page (21/12, asked by Pedro): fans and athletes predict results.
#  - World Cup series champions of the season: open all season, until the last World Cup starts.
#  - Each competition of the calendar: who reaches the final, and the final top 8 in order; locked when the competition starts.
# Class prefix: pd. Page v-pd, address /predict. Picks are saved by the site's server (worker/ in the repository, Cloudflare D1),
# never in the repository. This module also writes worker/contests.json, the list the server checks every pick against.
import paths
import read_rules
import json, re, os, sqlite3, html as _h
CALF = paths.DATA+'wg_events/calendar.json'
DBF = paths.DATABASE+'trampoline.sqlite'
EUROPE = read_rules.european_federations()
REPO_WORKER = paths.REPO+'worker/contests.json'
_RULES = read_rules.rule_json('predictions.json')
SEASON = _RULES['season']
FORM_FROM_YEAR = _RULES['candidates_with_results_from']        # candidates: seniors with results in this year or later
MAX_CANDIDATES = _RULES['candidates_per_category']          # per category, ordered by finals and semifinals reached
CATS = [  # code, category in the results, label, discipline of the calendar
    ('TW', 'Women Individual', 'Trampoline · Women', 'TRA'), ('TM', 'Men Individual', 'Trampoline · Men', 'TRA'),
    ('SW', 'Women Synchro', 'Synchronised · Women', 'TRA'), ('SM', 'Men Synchro', 'Synchronised · Men', 'TRA'),
    ('DW', 'Women Double-Mini', 'Double mini · Women', 'DMT'), ('DM', 'Men Double-Mini', 'Double mini · Men', 'DMT'),
    ('UW', 'Women Tumbling', 'Tumbling · Women', 'TUM'), ('UM', 'Men Tumbling', 'Tumbling · Men', 'TUM')]
PICKS = _RULES['points']


def _person(g):
    ws = g.split()
    last = ' '.join(w for w in ws if w.isupper() and len(w) > 1).title()
    first = ' '.join(w for w in ws if not (w.isupper() and len(w) > 1))
    return (first + ' ' + last).strip()


def _name(g):
    return ' / '.join(_person(p) for p in g.split(' / '))


def candidates():
    db = sqlite3.connect(DBF)
    out = {}
    for code, cat, _, _ in CATS:
        rows = db.execute(
            "select wg_ids, max(gymnasts), max(country), sum(rank_final is not null), sum(rank_semifinal is not null), "
            "min(coalesce(rank_final, 99)), min(coalesce(rank_qualif, 999)), max(start) from event_results "
            "where level='senior' and year>=? and category=? group by wg_ids", (FORM_FROM_YEAR, cat)).fetchall()
        rows.sort(key=lambda r: (-r[3], -r[4], r[5], r[6], r[7]))
        out[code] = [[r[0], _name(r[1]), r[2]] for r in rows[:MAX_CANDIDATES]]
    return out


def contests():
    evs = sorted(json.load(open(CALF))['data'], key=lambda e: e['startevent'])
    evs = [e for e in evs if e['startevent'].startswith(str(SEASON))]
    wcs = [e for e in evs if 'World Cup' in e['title']]
    out = [{'id': 'wcs%d' % SEASON, 'kind': 'series', 'name': 'World Cup series %d' % SEASON, 'city': '', 'cc': '',
            'start': wcs[0]['startevent'], 'lock': max(e['startevent'] for e in wcs) + 'T00:00:00Z',
            'cats': [c[0] for c in CATS], 'kinds': ['champion'], 'europe': False}]
    for e in evs:
        ds = {d['code'] for d in e['disciplines']}
        cats = [c[0] for c in CATS if c[3] in ds]
        if not cats:
            continue
        title = re.sub(r'\s*\(Qualifying OG[^)]*\)', '', e['title'])
        out.append({'id': 'ev%d' % e['id'], 'kind': 'event', 'name': title, 'city': e['city']['name'].title(),
                    'cc': e['city']['country']['code'], 'start': e['startevent'], 'end': e['endevent'],
                    'lock': e['startevent'] + 'T00:00:00Z', 'cats': cats, 'kinds': ['finalists', 'top8'],
                    'olympic': 'Qualifying OG' in e['title'], 'europe': 'European' in title})
    return out


def data():
    cand = candidates()
    eu = {c: [x for x in v if all(p in EUROPE for p in [x[2]])] for c, v in cand.items()}
    return {'season': SEASON, 'contests': contests(), 'cats': {c[0]: c[2] for c in CATS}, 'cands': cand, 'candsEU': eu,
            'picks': PICKS}


def write_worker_config(d):
    cfg = {'contests': {c['id']: {'lock': c['lock'], 'cats': c['cats'], 'kinds': c['kinds'], 'europe': c['europe']}
                        for c in d['contests']},
           'cands': {k: [x[0] for x in v] for k, v in d['cands'].items()},
           'candsEU': {k: [x[0] for x in v] for k, v in d['candsEU'].items()}, 'picks': PICKS}
    if os.path.isdir(os.path.dirname(os.path.dirname(REPO_WORKER))):
        os.makedirs(os.path.dirname(REPO_WORKER), exist_ok=True)
        json.dump(cfg, open(REPO_WORKER, 'w'), indent=1)


def build(wrap, phero, NOTE, flag):
    body = ('<div class="pd-top"><div class="pd-tabs" id="pdtabs" role="tablist" aria-label="Competitions"></div></div>'
            '<div id="pdbody"></div>'
            '<div class="pd-rules"><h4>How it works</h4><p>Make your picks and save them: the bars show what everyone predicts. '
            'No account and no points, just the crowd against the results. You can change your picks until the competition starts.</p></div>')
    return wrap('pd', False, phero('hpd', 'Predictions', 'Call it<br>before it happens',
                'Who wins the World Cup series? Who makes the final, and in which order? See what everyone predicts before each competition starts.'),
                'Predictions', 'Pick a competition', '',
                body + NOTE('candidates are the seniors with results since %d, ordered by finals and semifinals reached; at the '
                            'European Games only athletes of European federations. Picks lock when the competition starts. '
                            'Anonymous: no name, no email, no account.' % FORM_FROM_YEAR))


CSS = r'''
.pd-top{display:flex;gap:18px;align-items:end;justify-content:space-between;flex-wrap:wrap;margin-bottom:18px}
.pd-tabs{display:flex;gap:8px;flex-wrap:wrap}.pd-tabs button{display:grid;gap:1px;text-align:left;padding:9px 14px;border-radius:14px;border:1px solid rgba(15,35,160,.18);background:#fff;color:#000f3c;cursor:pointer;font:800 15px/1.05 'Barlow Condensed';text-transform:uppercase}
.pd-tabs button small{font:700 10.5px 'Inter Tight';letter-spacing:.08em;color:#4a5578;text-transform:uppercase}.pd-tabs button.on{background:#0f23a0;color:#fff;border-color:#0f23a0}.pd-tabs button.on small{color:#cfd8ff}.pd-tabs button.lk{opacity:.55}
.pd-me{display:grid;gap:4px}.pd-me small{font:800 10.5px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#4a5578}.pd-me input{font:700 15px 'Inter Tight';padding:10px 14px;border-radius:12px;border:1px solid rgba(15,35,160,.25);min-width:220px;color:#000f3c}
.pd-stage{position:relative;border-radius:26px;overflow:hidden;color:#fff;padding:24px;background:radial-gradient(120% 90% at 50% 0%,#3d63e8 0%,#0f23a0 48%,#000f3c 100%)}
.pd-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:16px}.pd-head h3{margin:0;font:italic 900 34px/1 'Barlow Condensed';text-transform:uppercase}.pd-head em{font:800 11px 'Inter Tight';font-style:normal;letter-spacing:.16em;text-transform:uppercase;color:#ffd34d}
.pd-chips{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}.pd-chips button{font:800 12px 'Inter Tight';letter-spacing:.06em;text-transform:uppercase;padding:8px 14px;border-radius:999px;border:1px solid rgba(255,255,255,.35);background:transparent;color:#cfd8ff;cursor:pointer}.pd-chips button.on{background:#fff;color:#0f23a0;border-color:#fff}
.pd-grid{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:22px;align-items:start}
.pd-slots{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;counter-reset:pd}
.pd-slot{position:relative;display:grid;grid-template-columns:auto minmax(0,1fr);gap:12px;align-items:center;min-height:64px;padding:10px 14px;border-radius:16px;background:rgba(255,255,255,.08);border:1px dashed rgba(255,255,255,.28);color:#fff;text-align:left;cursor:pointer;font:inherit}
.pd-slot.f{background:rgba(255,255,255,.14);border-style:solid;border-color:rgba(255,255,255,.4)}.pd-slot.act{box-shadow:0 0 0 2px #ffd34d}
.pd-slot>i{font:italic 900 30px/1 'Barlow Condensed';font-style:italic;color:rgba(255,255,255,.55);min-width:30px;text-align:center}
.pd-slot.p1>i{color:#ffd34d}.pd-slot.p2>i{color:#dfe6f5}.pd-slot.p3>i{color:#f0a868}
.pd-slot span{display:grid;gap:2px;min-width:0}.pd-slot small{font:800 10.5px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#cfd8ff}.pd-slot b{font:italic 900 22px/1 'Barlow Condensed';text-transform:uppercase;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pd-slot.e b{color:rgba(255,255,255,.5);font-style:normal;font:700 14px 'Inter Tight';text-transform:none}
.pd-ser{grid-template-columns:repeat(2,minmax(0,1fr))}.pd-ser .pd-slot>i{font-size:12px;font-style:normal;font-weight:800;letter-spacing:.1em;min-width:0;display:none}
.pd-list{background:#fff;color:#000f3c;border-radius:18px;padding:12px;max-height:520px;display:flex;flex-direction:column;gap:8px}
.pd-list input{font:600 14px 'Inter Tight';padding:9px 12px;border-radius:10px;border:1px solid rgba(15,35,160,.22)}
.pd-list ol{list-style:none;margin:0;padding:0;overflow:auto;display:grid;gap:4px}
.pd-list li button{width:100%;display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:8px;align-items:center;padding:7px 10px;border-radius:10px;border:0;background:#f3f5fc;color:#000f3c;font:700 14px 'Inter Tight';text-align:left;cursor:pointer;position:relative;overflow:hidden}
.pd-list li button:hover{background:#e6ebfb}.pd-list li button.in{background:#0f23a0;color:#fff}.pd-list li button em{font:700 11.5px 'Inter Tight';font-style:normal;color:#4a5578}.pd-list li button.in em{color:#cfd8ff}
.pd-list li button u{position:absolute;left:0;bottom:0;height:3px;background:#e60046;text-decoration:none}
.pd-bar{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap;margin-top:18px}
.pd-bar .btn{border:0;cursor:pointer}.pd-msg{font:700 13px 'Inter Tight';color:#cfd8ff}.pd-msg.ok{color:#8ef0b4}.pd-msg.err{color:#ffb3c7}
.pd-lock{font:700 14px 'Inter Tight';color:#ffd34d;margin:0 0 12px}
.pd-rules{margin-top:22px;background:#fff;border-radius:18px;padding:18px 22px;color:#000f3c}.pd-rules h4{margin:0 0 10px;font:800 13px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase}
.pd-rules ul{list-style:none;margin:0 0 8px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px}.pd-rules li{display:flex;gap:10px;align-items:center}.pd-rules li b{font:italic 900 30px/1 'Barlow Condensed';color:#e60046;min-width:30px}.pd-rules li span{font:600 13.5px 'Inter Tight'}
.pd-rules p{margin:0;font:500 13px 'Inter Tight';color:#4a5578}
@media (max-width:900px){.pd-grid{grid-template-columns:1fr}.pd-slots{grid-template-columns:1fr}.pd-ser{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.pd-ser .pd-slot{min-height:54px;padding:8px 10px}.pd-ser .pd-slot small{font-size:9.5px;letter-spacing:.08em}.pd-ser .pd-slot.e b{font-size:12.5px}.pd-ser .pd-slot b{font-size:17px}.pd-list{max-height:380px}.pd-head h3{font-size:28px}}
'''

JS = r"""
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
"""


def apply(SD):
    d = data()
    write_worker_config(d)
    assert SD['DATA'].count(',"EF":') == 1
    SD['DATA'] = SD['DATA'].replace(',"EF":', ',"PD":' + json.dumps(d, separators=(',', ':')) + ',"EF":')
    k = 'function find(q){'
    assert SD['JS'].count(k) == 1
    SD['JS'] = SD['JS'].replace(k, JS + k)
