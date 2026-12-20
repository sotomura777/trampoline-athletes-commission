import json,glob,csv,collections
ev={e['id']:e for e in json.load(open('ev.json'))['data']}
rows=[]
for i,e in ev.items():
    try: ac=json.load(open(f'api/{i}_ac.json'))['data'] or []
    except Exception: continue
    for a in ac:
        try: cs=json.load(open(f'api/{i}_c{a["iddiscipline"]}.json'))['data'] or []
        except Exception: continue
        for c in cs:
            try: d=json.load(open(f'api/{i}_r_{a["id"]}_{c["id"]}.json'))['data'] or []
            except Exception: continue
            for x in d:
                g=x['gymnasts']
                rows.append(dict(event_id=i,start=e['startevent'],event=e['title'],city=e['city']['name'],host=e['city']['country']['code'],age_category=a['name'],category=c['name'],result_id=x['id'],country=x['country'],
                  wg_ids='|'.join(str(y['id']) for y in g),gymnasts=' / '.join(f"{y['lastname']} {y['firstname']}" for y in g),
                  rank_qualif=x['rankqualif'],score_qualif=x['scorequalif'],rank_semifinal=x['ranksemifinal'],score_semifinal=x['scoresemifinal'],rank_final=x['rankfinal'],score_final=x['scorefinal']))
w=csv.DictWriter(open('wg_event_results.csv','w',newline=''),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(rows))
sf=[r for r in rows if r['rank_semifinal'] is not None or r['score_semifinal'] is not None]
print('semi rows',len(sf))
c=collections.Counter((r['start'][:4],r['event'][:60],r['age_category']) for r in sf)
for k,v in sorted(c.items()):print(k,v)
