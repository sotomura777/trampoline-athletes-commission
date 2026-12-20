# Parses World Gymnastics athlete profile pages (bio_detail.php, saved with scripts/images stripped) into two CSVs.
# Only sport data is kept (results, year of birth, club); personal biography stays on the source site, linked by URL.
import re,glob,csv,html,json,sys,os
SRC=sys.argv[1] if len(sys.argv)>1 else '/tmp/wg/p'
OUT='/mnt/project-files/athletes-commission/data/'
tx=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
res=[];ath=[]
for f in sorted(glob.glob(SRC+'/*.html')):
    i=os.path.basename(f)[:-5]; h=open(f).read()
    t1=h[h.find('id="tab1"'):h.find('id="tab2"')]; t2=h[h.find('id="tab2"'):h.find('id="tab3"')]
    idf=dict((tx(a),tx(b)) for a,b in re.findall(r'<div class="box__title">(.*?)</div>\s*<div class="box__subtitle">(.*?)</div>',t1,re.S))
    yob=re.match(r'\d{4}',idf.get('Year of birth','')); 
    ath.append([i,idf.get('Lastname',''),idf.get('Firstname',''),idf.get('Gender',''),idf.get('Country',''),yob.group(0) if yob else '',idf.get('Club',''),'https://www.gymnastics.sport/site/athletes/bio_detail.php?id='+i])
    # walk tab2 in order: competition family titles, event expanders, category panels
    fam=ev=None
    for m in re.finditer(r'<div class="box__title">(.*?)</div>|<h3 class="expander__title">(.*?)</h3>|<div class="panel-heading">(.*?)</div>\s*<div class="panel-body[^>]*>(.*?)</div>\s*</div>\s*</div>\s*</div>\s*(?=<div class="panel |</div>)',t2,re.S):
        if m.group(1) is not None: fam=tx(m.group(1))
        elif m.group(2) is not None: ev=tx(m.group(2))
        else:
            cat=tx(m.group(3)); kv=dict((tx(a),tx(b)) for a,b in re.findall(r'<div class="col-xs-6 text-left">(.*?)</div>\s*<div class="col-xs-6 text-left">(.*?)</div>',m.group(4)+'</div>',re.S))
            y=re.match(r'(\d{4}) - (.*)',ev or ''); 
            res.append([i,idf.get('Lastname',''),idf.get('Firstname',''),idf.get('Country',''),fam,y.group(1) if y else '',y.group(2) if y else ev,cat,kv.get('Rank Final',''),kv.get('Score Final',''),kv.get('Rank Qualif.',''),kv.get('Score Qualif.','')])
w=csv.writer(open(OUT+'worldgymnastics_tra_athletes_profiles.csv','w')); w.writerow(['wg_id','lastname','firstname','gender','country','year_of_birth','club','profile_url']); w.writerows(ath)
w=csv.writer(open(OUT+'worldgymnastics_tra_results.csv','w')); w.writerow(['wg_id','lastname','firstname','country','competition_family','year','event','category','rank_final','score_final','rank_qualif','score_qualif']); w.writerows(res)
print(len(ath),'athletes',len(res),'result rows')
