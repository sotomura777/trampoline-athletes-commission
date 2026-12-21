import paths
years=[2016,2018,2021,2022,2024,2026]
cnt={'TRA':[74+49,62+47,46+31,62+56,65+55,54+47],'DMT':[21+15,21+13,18+10,26+17,27+21,29+23],'TUM':[25+23,22+20,18+16,22+27,29+32,28+31]}
col={'TRA':'#1f4fd8','DMT':'#000f3c','TUM':'#d81e3a'}
name={'TRA':'Trampoline','DMT':'Double mini','TUM':'Tumbling'}
countries={'TRA':[23,25,None,25,25,20],'DMT':[7,8,None,9,13,12],'TUM':[11,9,None,10,11,10]}
women=[42,43,41,48,47,48]
W,H=560,330; L,R,T,B=48,20,30,50
def xpos(i,n=6): return L+(W-L-R)*(i+0.5)/n
def card(title,sub,svg,note=''):
    return f'<div class="card"><div class="t">{title}</div><div class="s">{sub}</div><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{svg}</svg><div class="n">{note}</div></div>'
def axis(maxv,step,fmt=lambda v:str(v)):
    s=''
    v=0
    while v<=maxv:
        y=H-B-(H-T-B)*v/maxv
        s+=f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" stroke="#dfe5f3"/><text x="{L-8}" y="{y+4:.1f}" text-anchor="end" class="ax">{fmt(v)}</text>'
        v+=step
    for i,yy in enumerate(years):
        s+=f'<text x="{xpos(i):.1f}" y="{H-B+22}" text-anchor="middle" class="ax">{yy}</text>'
        if i>0 and yy in {2018:1,2022:1,2026:1}:
            xm=(xpos(i-1)+xpos(i))/2; lab={2018:'2017 code',2022:'2022 code',2026:'2025 code'}[yy]
            s+=f'<line x1="{xm:.1f}" x2="{xm:.1f}" y1="{T}" y2="{H-B}" stroke="#e60046" stroke-width="1.5" stroke-dasharray="3 4"/><text x="{xm:.1f}" y="{T-8}" text-anchor="middle" class="cd">{lab}</text>'
    return s
# chart1 stacked bars
mx=250; s=axis(mx,50); bw=46
for i,y in enumerate(years):
    base=0
    for d in ['TRA','DMT','TUM']:
        v=cnt[d][i]; y0=H-B-(H-T-B)*base/mx; h=(H-T-B)*v/mx
        s+=f'<rect x="{xpos(i)-bw/2:.1f}" y="{y0-h:.1f}" width="{bw}" height="{h:.1f}" fill="{col[d]}"/>'
        if h>16: s+=f'<text x="{xpos(i):.1f}" y="{y0-h/2+4:.1f}" text-anchor="middle" class="in">{v}</text>'
        base+=v
    tot=base; yt=H-B-(H-T-B)*tot/mx
    s+=f'<text x="{xpos(i):.1f}" y="{yt-7:.1f}" text-anchor="middle" class="tot">{tot}</text>'
c1=card('How many athletes compete','Senior athletes in qualification, per apparatus',s,'2021 (Sochi) was held during the pandemic.')
# chart2 lines
mx=30; s=axis(mx,10)
for d in ['TRA','DMT','TUM']:
    pts=[(xpos(i),H-B-(H-T-B)*v/mx,v) for i,v in enumerate(countries[d]) if v is not None]
    segs=[pts[:1],pts[1:]]
    s+=f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y,_ in pts[:2])}" fill="none" stroke="{col[d]}" stroke-width="3" stroke-dasharray="0"/>'
    s+=f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y,_ in pts[1:])}" fill="none" stroke="{col[d]}" stroke-width="3"/>'
    for x,y,v in pts: s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#fff" stroke="{col[d]}" stroke-width="2.5"/><text x="{x:.1f}" y="{y-10:.1f}" text-anchor="middle" class="lv" fill="{col[d]}">{v}</text>'.replace(f'y="{y-10:.1f}"',f'y="{(y-10 if d=="TRA" or v>=(countries["TUM" if d=="DMT" else "DMT"][years.index(next(yy for j,yy in enumerate(years) if abs(xpos(j)-x)<1))]) else y+20):.1f}"')
s+=f'<text x="{xpos(2):.1f}" y="{H-B-12}" text-anchor="middle" class="ax">no data</text>'
c2=card('How many countries take part','Countries per apparatus (senior individual events)',s,'2026: Russian and Belarusian athletes competed as neutral athletes and are not counted as countries.')
# chart3 women share
mx=60; s=axis(mx,10,lambda v:f'{v}%')
y50=H-B-(H-T-B)*50/mx
s+=f'<line x1="{L}" x2="{W-R}" y1="{y50:.1f}" y2="{y50:.1f}" stroke="#e60046" stroke-dasharray="4 4"/><text x="{L+4}" y="{y50-6:.1f}" text-anchor="start" class="ax" fill="#e60046">parity</text>'
pts=[(xpos(i),H-B-(H-T-B)*v/mx,v) for i,v in enumerate(women)]
s+=f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y,_ in pts)}" fill="none" stroke="#1f4fd8" stroke-width="3"/>'
for x,y,v in pts: s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#1f4fd8"/><text x="{x:.1f}" y="{y-12:.1f}" text-anchor="middle" class="lv" fill="#000f3c">{v}%</text>'
c3=card('How many are women','Share of women among senior athletes',s,'')
leg=''.join(f'<span class="lg"><i style="background:{col[d]}"></i>{name[d]}</span>' for d in ['TRA','DMT','TUM'])
html=f'''<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#eef2fb;font-family:'Inter Tight','Inter',sans-serif;color:#000f3c}}
.wrap{{width:1340px;padding:44px 50px;box-sizing:border-box}}
.h{{font-family:'Barlow Condensed',sans-serif;font-size:44px;font-weight:700}}
.k{{font-size:13px;letter-spacing:.16em;text-transform:uppercase;font-weight:600;color:#1f4fd8}}
.row{{display:flex;gap:30px;margin-top:22px}}
.card{{background:#fff;border-radius:24px;padding:26px 26px 18px;box-shadow:0 20px 50px -24px rgba(0,15,60,.25)}}
.t{{font-family:'Barlow Condensed',sans-serif;font-size:30px;font-weight:700}}
.s{{font-size:14px;color:#3b4570;margin:2px 0 8px}}
.n{{font-size:12px;color:#5a6490;min-height:16px}}
.ax{{font-size:12px;fill:#5a6490}} .in{{font-size:12px;fill:#fff;font-weight:600}} .tot{{font-size:14px;font-weight:700;fill:#000f3c}} .lv{{font-size:13px;font-weight:700}}
.cd{{font-size:11px;fill:#e60046;font-weight:600}} .lg{{display:inline-flex;align-items:center;gap:8px;margin-right:22px;font-size:14px;font-weight:600}} .lg i{{width:14px;height:14px;border-radius:3px;display:inline-block}}
</style><link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700&family=Inter+Tight:wght@400;600;700&display=swap" rel="stylesheet"></head><body><div class="wrap">
<div class="k">Statistics · Evolution tab · real data, European Championships 2016–2026</div>
<div class="h">The sport in numbers</div><div style="margin-top:8px">{leg}</div>
<div class="row">{c1}{c2}</div>
<div style="margin-top:18px;font-size:12px;color:#5a6490">Source: official qualification results of the European Championships (seniors). Red dotted lines = new FIG Code of Points.</div>
</div></body></html>'''
open(paths.WORK+'ev.html','w').write(html)
