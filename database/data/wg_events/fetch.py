import json,os,subprocess,concurrent.futures as cf,sys
B='https://www.gymnastics.sport/api/sportevents/'
def get(u,f):
    if os.path.exists(f) and os.path.getsize(f)>5: return json.load(open(f))
    for i in range(3):
        r=subprocess.run(['curl','-s','-m','60',u],capture_output=True)
        try:
            d=json.loads(r.stdout); open(f,'wb').write(r.stdout); return d
        except Exception: pass
    return {'data':None}
ev=json.load(open('ev.json'))['data']
def one(e):
    i=e['id'];n=0
    ac=get(f'{B}{i}/agecategories/',f'api/{i}_ac.json')['data'] or []
    for a in ac:
        cs=get(f'{B}{i}/categories/?idDiscipline={a["iddiscipline"]}',f'api/{i}_c{a["iddiscipline"]}.json')['data'] or []
        for c in cs:
            d=get(f'{B}{i}/results/?ageCategory={a["id"]}&category={c["id"]}&country=',f'api/{i}_r_{a["id"]}_{c["id"]}.json')['data']
            n+=len(d or [])
    return i,n
with cf.ThreadPoolExecutor(5) as ex:
    res=list(ex.map(one,ev))
print(len(res),sum(n for _,n in res),[i for i,n in res if n==0])
