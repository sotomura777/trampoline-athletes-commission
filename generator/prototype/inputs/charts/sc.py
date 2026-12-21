import paths
import json,statistics as st
rows=json.load(open(paths.WORK+'rows.json'))
W,H=560,300; L,R,T,B=48,24,30,44
def top8(y,d,g): return [r for r in rows if r['year']==y and r['disc']==d and r['gender']==g and r['rank']<=8]
def bestD(y,d,g): return round(st.mean(max(x['D'] for x in r['routines']) for r in top8(y,d,g)),2)
def bestKey(y,d,g,k): return round(st.mean(max(r['routines'],key=lambda x:x['total'])[k] for r in top8(y,d,g)),2)
def card(title,sub,svg,note=''):
    return f'<div class="card"><div class="t">{title}</div><div class="s">{sub}</div><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{svg}</svg><div class="n">{note}</div></div>'
CODES={2018:'2017 code',2022:'2022 code',2026:'2025 code'}
def lines(years,series,lo,hi,step,fmt=lambda v:f'{v:g}'):
    n=len(years); xp=lambda i:L+(W-L-R)*(i+0.5)/n; yp=lambda v:H-B-(H-T-B)*(v-lo)/(hi-lo)
    s=''; v=lo
    while v<=hi+1e-9:
        s+=f'<line x1="{L}" x2="{W-R}" y1="{yp(v):.1f}" y2="{yp(v):.1f}" stroke="#dfe5f3"/><text x="{L-8}" y="{yp(v)+4:.1f}" text-anchor="end" class="ax">{fmt(v)}</text>'; v+=step
    for i,y in enumerate(years): s+=f'<text x="{xp(i):.1f}" y="{H-B+22}" text-anchor="middle" class="ax">{y}</text>'
    for i,y in enumerate(years):
        if i>0 and y in CODES:
            xm=(xp(i-1)+xp(i))/2
            s+=f'<line x1="{xm:.1f}" x2="{xm:.1f}" y1="{T}" y2="{H-B}" stroke="#e60046" stroke-width="1.5" stroke-dasharray="3 4"/><text x="{xm:.1f}" y="{H-B-6}" text-anchor="middle" class="cd">{CODES[y]}</text>'
    for k,(label,vals,color,dash) in enumerate(series):
        pts=[(xp(i),yp(v),v) for i,v in enumerate(vals)]
        s+=f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y,_ in pts)}" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/>'
        other=series[1-k][1] if len(series)==2 else vals
        for i,(x,y,v) in enumerate(pts):
            up = v>=other[i] if k==0 else v>other[i]
            s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{"#fff" if dash else color}" stroke="{color}" stroke-width="2.5"/>'
            s+=f'<text x="{x:.1f}" y="{(y-11 if up else y+21):.1f}" text-anchor="middle" class="lv" fill="{color}">{v:g}</text>'
    lg=''.join(f'<g transform="translate({L+8+k*110},{T-14})"><line x1="0" x2="22" y1="0" y2="0" stroke="{c}" stroke-width="3" stroke-dasharray="{d}"/><text x="28" y="4" class="ax">{l}</text></g>' for k,(l,_,c,d) in enumerate(series))
    return s+lg
Y=[2016,2018,2022,2024,2026]; Y2=[2018,2022,2024,2026]
col={'TRA':'#1f4fd8','DMT':'#000f3c','TUM':'#d81e3a'}
cards=[]
for d,name,lo,hi,step in [('TRA','Trampoline',10,20,2),('DMT','Double mini',4,12,2),('TUM','Tumbling',4,12,2)]:
    ser=[('Men',[bestD(y,d,'Men') for y in Y],col[d],''),('Women',[bestD(y,d,'Women') for y in Y],col[d],'6 5')]
    note='Jump in 2026 coincides with the 2025–2028 Code.' if d=='TRA' else ''
    cards.append(card(f'{name}: difficulty','Average difficulty (D) of the top 8 in qualification',lines(Y,ser,lo,hi,step),note))
ser=[('Men',[bestKey(y,'TRA','Men','T') for y in Y2],'#1f4fd8',''),('Women',[bestKey(y,'TRA','Women','T') for y in Y2],'#1f4fd8','6 5')]
cards.append(card('Trampoline: time of flight','Average time of flight of the top 8 (best routine)',lines(Y2,ser,14,19,1),'Comparable only from 2018 (scoring rules changed in 2017).'))
ser=[('Men',[bestKey(y,'TRA','Men','E') for y in Y2],'#e60046',''),('Women',[bestKey(y,'TRA','Women','E') for y in Y2],'#e60046','6 5')]
cards.append(card('Trampoline: execution','Average execution (E) of the top 8 (best routine)',lines(Y2,ser,14,18,1),'Comparable only from 2018.'))
# top-8 by country bars
import collections
c=collections.Counter(); 
for r in rows:
    if r['rank']<=8: c['Neutral (AIN)' if r['noc'].startswith('AIN') else r['noc']]+=1
top=c.most_common(10); mx=60; s=''
for i,(k,v) in enumerate(top):
    y=T+6+i*24; w=(W-L-R-60)*v/mx
    s+=f'<text x="{L+52}" y="{y+13}" text-anchor="end" class="ax">{k}</text><rect x="{L+60}" y="{y}" width="{w:.1f}" height="17" rx="3" fill="#1f4fd8"/><text x="{L+66+w:.1f}" y="{y+13}" class="lv" fill="#000f3c">{v}</text>'
cards.append(card('Who reaches the top 8','Top-8 places in qualification by country, all apparatus, 2016–2026',s,'Russia/Belarus competed as neutral athletes (AIN) in 2026.'))
html=open(paths.WORK+'ev.html').read()
head=html[:html.index('<body>')]
body=f'''<body><div class="wrap"><div class="k">Statistics · Scores tab · real data, European Championships 2016–2026 (seniors)</div>
<div class="h">How the sport is scored</div>
<div class="row">{cards[0]}{cards[1]}{cards[2]}</div><div class="row">{cards[3]}{cards[4]}{cards[5]}</div>
<div style="margin-top:18px;font-size:12px;color:#5a6490">Source: official qualification results. 2021 not included (scanned document). Solid line = men, dashed = women. Red dotted lines = new FIG Code of Points.</div></div></body></html>'''
open(paths.WORK+'sc.html','w').write(head+body)
