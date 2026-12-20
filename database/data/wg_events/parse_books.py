# Parse qualification exercises (one row per exercise) of individual trampoline from World Gymnastics result books in the "1st / 2nd" layout
# (World Championships 2009-2026, World Games, Olympic Games). Usage: python3 parse_books.py -> wg_qualification_exercises.csv
import re,json,csv,sys,os
ev=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ev.json')))['data']
NUM=re.compile(r'-?\d+\.\d+')
ATH=re.compile(r"^\s*(\d+)?\s+([A-ZÀ-ÝĀ-Ž][A-ZÀ-ÝĀ-Ž'’. -]+ [A-ZÀ-ÝĀ-Ž][^\d]*?)\s{2,}([A-Z]{3})\b(.*)$")
rows=[]
def parse(e,txt):
    out=[]
    for page in txt.split('\f'):
        head=[l.strip() for l in page.split('\n')[:14] if l.strip()]
        d=next((h for h in head if re.fullmatch(r"(Men|Women)'s (Individual )?Trampoline|Trampoline (Men|Women)|(Men|Women)'s Individual",h)),None)
        if not d: continue
        ph=next((h for h in head if re.match(r'Qualif',h)),None)
        if not ph or re.search(r'Round 2|2nd Round|Q2',ph): continue
        if not any(re.fullmatch(r'Results?( Summary)?|Detailed Results',h) for h in head) and 'Results' not in ' '.join(head): continue
        g='Men' if d.startswith('Men') or d.endswith(' Men') else 'Women'
        L=page.split('\n'); pend=None; cur=None
        for l in L:
            m=re.match(r'^\s+(1st|2nd)\b(.*)$',l)
            if m:
                v=[float(x) for x in NUM.findall(m.group(2))]
                ex=dict(no=1 if m.group(1)=='1st' else 2,vals=v,dash=bool(re.search(r'\s-\s*$',m.group(2))) or not v)
                if ex['no']==1: pend=ex; cur=None
                elif cur is not None: cur['ex'].append(ex); cur=None
                continue
            m=ATH.match(l)
            if m and pend is not None:
                tail=m.group(4); v=NUM.findall(tail)
                cur=dict(rank=int(m.group(1)) if m.group(1) else None,name=m.group(2).strip(),noc=m.group(3),best=float(v[-1]) if v else None,flag=(re.search(r'\b(Q|NR|R\d?)\s*$',tail) or [None])[0] if re.search(r'\b(Q|NR|R\d?)\s*$',tail) else None,ex=[pend],gender=g)
                if cur['flag']: cur['flag']=re.search(r'\b(Q|NR|R\d?)\s*$',tail).group(1)
                out.append(cur); pend=None
    return out
for e in ev:
    b=e.get('resultbook'); f=f'books/{b}.txt'
    if not b or not os.path.exists(f): continue
    txt=open(f,errors='replace').read()
    if len(re.findall(r'^\s+(1st|2nd)\s',txt,flags=re.M))<20: continue
    for a in parse(e,txt):
        for x in a['ex']:
            v=x['vals']
            rows.append(dict(event_id=e['id'],year=e['startevent'][:4],event=e['title'],gender=a['gender'],rank_qualif=a['rank'],athlete=a['name'],noc=a['noc'],qualif_score=a['best'],status=a['flag'],exercise=x['no'],performed=0 if x['dash'] else 1,
                             n_values=len(v),values=' '.join(map(str,v)),exercise_score=v[-1] if v else None))
w=csv.DictWriter(open('wg_qualification_exercises.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
import collections
c=collections.Counter((r['year'],r['event'][:40],r['gender']) for r in rows)
for k in sorted(c):print(k,c[k])
