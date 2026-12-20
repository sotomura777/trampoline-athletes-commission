import re, json, glob, os, subprocess
NUM=re.compile(r'^-?\d+[.,]\d+$')
def nums(toks): return [float(t.replace(',','.')) for t in toks if NUM.match(t)]
ATH=re.compile(r'^\s*(\d+)\s+(.+?)\s{2,}(?:(\d+)\s+)?([A-Z]{3}\d?)\s+1\s+(.*)$')
R2=re.compile(r'^\s*2\s+(-?\d+[.,]\d+.*)$')
def header(page):
    h=page[:1500]
    disc=re.search(r'\b(TRA|DMT|TUM)\b',h); gen=re.search(r"(Men|Women)",h)
    age='SENIORS' if re.search(r'SENIOR',h,re.I) else ('JUNIORS' if re.search(r'JUNIOR',h,re.I) else '?')
    rnd=re.search(r'(Qualification\s*\d?|Prelims|Semi ?final|Final)',h,re.I)
    return (disc.group(1) if disc else None, gen.group(1) if gen else None, age, rnd.group(1) if rnd else None)
def split_routine(vals,disc):
    """return dict of components from decimal list for one routine; validate"""
    if disc=='TRA':
        # modern: E T D H rtot pen [tot]
        for E,T,D,H,tot,pen in [vals[:6]] if len(vals)>=6 else []:
            if abs(E+T+D+H-abs(pen)-tot)<0.011: return dict(E=E,T=T,D=D,H=H,total=tot,pen=abs(pen))
        # 2016: E D T [P] score
        if len(vals)>=4:
            E,D,T=vals[:3]
            for k in (3,4):
                if len(vals)>k:
                    P=vals[3] if k==4 else 0.0
                    if abs(E+D+T-P-vals[k])<0.011: return dict(E=E,T=T,D=D,H=None,total=vals[k],pen=P)
    else:
        if len(vals)>=4:
            E,D,tot,pen=vals[:4]
            if abs(E+D-abs(pen)-tot)<0.011: return dict(E=E,D=D,total=tot,pen=abs(pen))
        if len(vals)>=3:
            E,D=vals[:2]
            for k in (2,3):
                if len(vals)>k:
                    P=vals[2] if k==3 else 0.0
                    if abs(E+D-P-vals[k])<0.011: return dict(E=E,D=D,total=vals[k],pen=P)
    return None
def parse_file(path,year,disc_hint,gen_hint):
    txt=open(path).read(); out=[]; bad=[]
    for page in txt.split('\f'):
        disc,gen,age,rnd=header(page)
        if year==2016: disc,gen,age,rnd=disc_hint,gen_hint,'SENIORS','Prelims'
        if age!='SENIORS' or disc!=disc_hint or (gen or '')!=gen_hint: continue
        if rnd and re.search(r'2|semi|final',rnd,re.I) and not re.search(r'prelim',rnd,re.I) and rnd.strip().lower()!='qualification': continue
        cur=None
        for line in page.split('\n'):
            m=ATH.match(line)
            if m:
                rank,name,bib,noc,rest=m.groups()
                vals=nums(rest.replace('!',' ').split())
                r1=split_routine(vals,disc)
                cur=dict(year=year,disc=disc,gender=gen_hint,rank=int(rank),name=name.strip(),noc=noc,routines=[r1] if r1 else [], raw=[vals])
                if not r1: bad.append((name,vals))
                out.append(cur); continue
            m2=R2.match(line)
            if m2 and cur is not None and len(cur['raw'])==1:
                vals=nums(m2.group(1).replace('!',' ').split())
                r2=split_routine(vals,disc); cur['raw'].append(vals)
                if r2: cur['routines'].append(r2)
                elif any(vals): bad.append((cur['name']+' r2',vals))
    return out,bad
rows=[];report=[]
for y in ['2016','2018','2022','2024','2026']:
    for f in sorted(glob.glob(f'/tmp/ref/eg/{y}/*_[MW].txt')):
        k=os.path.basename(f)[:-4]; disc,g=k.split('_'); gen='Men' if g=='M' else 'Women'
        r,b=parse_file(f,int(y),disc,gen)
        rows+=r; report.append((y,k,len(r),len(b),b[:3]))
for x in report: print(x)
json.dump(rows,open('/tmp/stats/rows.json','w'))
