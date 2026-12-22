# LIVE STREAMS page (20/12, asked by Pedro): where each competition can be watched, and the Instagram accounts
# that go live there when there is no official stream. Class prefix: ls. Replaces the placeholder page v-lv.
# Competitions come from the official calendar (data/wg_events/calendar.json); links and accounts from prototype/streams.json.
import paths
import json, re, html as _h
CALF=paths.DATA+'wg_events/calendar.json'
STRF=paths.PROTO+'streams.json'
WG_EV='https://www.gymnastics.sport/site/events/detail.php?id='
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
HANDLE=re.compile(r'^[A-Za-z0-9._]{1,30}$')

def _dates(a,b):
    ya,ma,da=a.split('-'); yb,mb,db=b.split('-')
    return f'{int(da)}–{int(db)} {MON[int(ma)-1]} {ya}' if ma==mb else f'{int(da)} {MON[int(ma)-1]} – {int(db)} {MON[int(mb)-1]} {ya}'

def _link(url):
    return url if isinstance(url,str) and url.startswith('https://') else None

def build(wrap,phero,NOTE,flag):
    S=json.load(open(STRF))['events']
    evs=sorted(json.load(open(CALF))['data'],key=lambda e:e['startevent'])
    def card(e):
        s=S.get(str(e['id']),{}); st=_link(s.get('stream')); rp=_link(s.get('replay'))
        ig=[a for a in s.get('instagram',[]) if HANDLE.match(a.get('handle',''))]
        ds=[d['code'] for d in e['disciplines']]; cc=e['city']['country']['code']
        t=re.sub(r'\s*\(Qualifying OG[^)]*\)','',e['title'])
        tags=''.join(f'<span class="tg {d.lower()}">{d}</span>' for d in ('TRA','DMT','TUM') if d in ds)
        y,m,d=e['startevent'].split('-')
        watch=(f'<a class="btn red" href="{_h.escape(st)}" target="_blank" rel="noopener">Watch live</a>' if st else '<span class="ls-no">Link to be announced</span>')
        if rp: watch+=f'<a class="btn navy" href="{_h.escape(rp)}" target="_blank" rel="noopener">Replay</a>'
        insta=(''.join(f'<a class="ls-ig" href="https://www.instagram.com/{a["handle"]}/" target="_blank" rel="noopener"><b>@{a["handle"]}</b><small>{_h.escape(a.get("who",""))}</small></a>' for a in ig)
               if ig else '<span class="ls-no">No accounts listed yet</span>')
        return (f'<article class="ls-ev" data-s="{e["startevent"]}" data-e="{e["endevent"]}"><span class="dbib"><small>{MON[int(m)-1]}</small><b>{int(d)}</b></span>'
                f'<div class="ls-t"><em class="ls-st"></em><h3>{_h.escape(t)}</h3><p>{flag(cc)}{_h.escape(e["city"]["name"].title())} · {_dates(e["startevent"],e["endevent"])}</p><div class="ls-tg">{tags}</div>'
                f'<a class="ls-of" href="{WG_EV}{e["id"]}" target="_blank" rel="noopener">Official event page →</a></div>'
                f'<div class="ls-w"><small>Official stream</small><div>{watch}</div></div>'
                f'<div class="ls-i"><small>Instagram lives</small><div>{insta}</div></div></article>')
    tell=('<button class="hm-rc ls-tell" type="button" data-contribute>'
          '<em>Going live from a competition?<small>Athletes, clubs and federations</small></em>'
          '<span><b>Tell us the account and the competition and it goes on this page.</b></span><u>Tell us →</u></button>')
    body='<div class="ls-list">'+''.join(card(e) for e in evs)+'</div>'+tell
    return wrap('lv',False,phero('hlv','Live','Watch every<br>competition','Where to watch trampoline, double mini-trampoline and tumbling: the official streams and the Instagram accounts that go live from the hall.'),
                'Where to watch','Competition by competition','',body+NOTE('Competitions from the official World Gymnastics calendar. Stream links and Instagram accounts are added by the commission as they are announced; an account is listed only after it is confirmed.'))

CSS=r'''
.ls-list{display:grid;gap:14px}
.ls-ev{display:grid;grid-template-columns:auto minmax(0,1.5fr) minmax(0,1fr) minmax(0,1.2fr);gap:22px;align-items:start;background:#fff;border-radius:18px;padding:20px 22px;color:#000f3c;box-shadow:0 18px 40px -32px rgba(0,15,60,.5)}
.ls-ev.past{opacity:.6}.ls-ev.now{box-shadow:0 0 0 2px #e60046,0 18px 40px -28px rgba(230,0,70,.5)}
.ls-st{display:block;font:800 10.5px 'Inter Tight';font-style:normal;letter-spacing:.16em;text-transform:uppercase;color:#1f4fd8;margin-bottom:4px}.ls-ev.now .ls-st{color:#e60046}
.ls-t h3{margin:0 0 6px;font:800 23px/1.05 'Barlow Condensed';text-transform:uppercase}.ls-t p{margin:0 0 8px;font:600 14px 'Inter Tight';color:#333d5c}
.ls-tg{display:flex;gap:6px;margin-bottom:8px}.ls-of{font:700 12.5px 'Inter Tight';color:#0f23a0}
.ls-w>small,.ls-i>small{display:block;font:800 10.5px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;color:#4a5578;margin-bottom:10px}
.ls-w>div,.ls-i>div{display:flex;flex-wrap:wrap;gap:8px}
.ls-no{font:600 13.5px 'Inter Tight';color:#6b7699;padding:9px 0}
.ls-ig{display:grid;gap:1px;padding:8px 14px;border-radius:12px;background:#f3f5fc;color:#000f3c;text-decoration:none}
.ls-ig b{font:800 15px 'Inter Tight'}.ls-ig small{font:500 11.5px 'Inter Tight';color:#4a5578}.ls-ig:hover{background:#e6ebfb}
.ls-tell{margin-top:22px;width:100%;border:0;font-family:inherit;text-align:left;cursor:pointer}
@media (max-width:900px){.ls-ev{grid-template-columns:auto minmax(0,1fr);gap:14px 16px}.ls-w,.ls-i{grid-column:1/-1}}
'''

JS=r"""
/* live streams: state of each competition by today's date */
{const day=864e5,n=new Date(),T=new Date(n.getFullYear(),n.getMonth(),n.getDate()).getTime(),P=s=>{const a=s.split('-');return new Date(+a[0],a[1]-1,+a[2]).getTime()};
document.querySelectorAll('.ls-ev').forEach(e=>{const s=P(e.dataset.s),f=P(e.dataset.e),l=e.querySelector('.ls-st');
if(T>f){e.classList.add('past');l.textContent='Finished'}else if(T>=s){e.classList.add('now');l.textContent='Live now'}else{const d=Math.round((s-T)/day);l.textContent=d===1?'Tomorrow':'In '+d+' days'}})}
"""

def apply(SD):
    k='function find(q){'
    assert SD['JS'].count(k)==1
    SD['JS']=SD['JS'].replace(k,JS+k)
