# Extra pages (20/12, Pedro: "b e c"): Calendar, Proposal status, Athlete guide, About the data.
# build(wrap,phero,NOTE,spring,flag) -> dict of page HTML; CSS and JS below. Executed by site_full.py. Class prefix: mx.
import paths
import sqlite3, re, html as _h
DB=paths.DATABASE+'trampoline.sqlite'
WG_CAL='https://www.gymnastics.sport/site/events/search.php?type=sport'; WG_RULES='https://www.gymnastics.sport/site/rules/'
def build(wrap,phero,NOTE,spring,flag):
    c=sqlite3.connect(DB); q=lambda s,*a: c.execute(s,a).fetchall(); n=lambda s: q(s)[0][0]; f=lambda v: f'{v:,}'
    # ---------- calendar (seasons from the database: no dates in the source, so none are shown)
    years=[y for (y,) in q('select distinct year from competitions order by year desc')][:8]
    LV=[('senior','Seniors'),('junior','Juniors'),('age_group','Age groups')]
    def comp(cid,name,cc):
        m=re.match(r'^(.*?)\s+([A-ZÀ-Ý][A-ZÀ-Ý .\'-]+)\s*\(([A-Z]{3})\)\s*$',name); title,city=(m.group(1),m.group(2).title()) if m else (name,'')
        ds=[d for (d,) in q('select distinct discipline from results where competition_id=?',cid)]
        na=q('select count(distinct wg_id) from results where competition_id=?',cid)[0][0]
        tags=''.join(f'<span class="tg {d.lower()}">{d}</span>' for d in ('TRA','SYN','DMT','TUM') if d in ds)
        return f'<div class="mxev"><span class="mxfl">{flag(cc)}</span><div class="mxen"><b>{_h.escape(title)}</b><small>{_h.escape(city)}{" · " if city else ""}{cc or ""}</small></div><div class="mxtg">{tags}</div><span class="mxna"><b>{na}</b> athletes in our data</span></div>'
    seasons=''
    for i,y in enumerate(years):
        blocks=''
        for lv,lab in LV:
            rows=q('select competition_id,name,host_country_code from competitions where year=? and level=? order by family,name',y,lv)
            if rows: blocks+=f'<div class="mxlv"><h3>{lab}<small>{len(rows)} competition{"s" if len(rows)>1 else ""}</small></h3>{"".join(comp(*r) for r in rows)}</div>'
        seasons+=f'<div class="mxse{" on" if i==0 else ""}" data-y="{y}">{blocks}</div>'
    bibs='<div class="ytabs mxys">'+''.join(f'<button class="ybib{" on" if i==0 else ""}" data-y="{y}"><small>Season</small><b>{y}</b></button>' for i,y in enumerate(years))+'</div>'
    CAL=wrap('cal',False,phero('hcal','Calendar','Every season,<br>every competition','Where the sport went each year, seniors apart from juniors and age groups, and where to watch.'),'Next season','What is coming','',
     f'''<div class="mxnext"><div><small>2027 season</small><b>Dates and live links arrive with the official calendar</b><p>As soon as a competition is confirmed it appears here with its dates, its live stream and, afterwards, its replay.</p></div><div class="btns"><a class="btn light" href="{WG_CAL}" target="_blank" rel="noopener">World Gymnastics calendar →</a><a class="btn red" href="#live">Live streams</a></div></div>
<div class="sh" style="margin-top:54px"><div><div class="kick">Past seasons</div><h2 style="margin-top:8px">Pick a season</h2></div></div>{bibs}<div class="mxses">{seasons}</div>'''
     +NOTE('seasons are rebuilt from the results on the athletes\' World Gymnastics profiles, so a competition only appears if one of the athletes in our data took part. Dates are not in that source yet.'))
    # ---------- proposal status
    ST=[('Received','Run-up','Your proposal arrives and gets a reference. Name and email are optional.'),
        ('Commission review','Mount','The six athletes of the Commission read it and look at the data behind it.'),
        ('Trampoline Committee','On the bed','If the Commission supports it, it is presented to the Trampoline Committee.'),
        ('Executive Committee','In flight','Proposals that need a decision above the Trampoline Committee go to the Executive Committee.'),
        ('Decision','Landing','Adopted, adapted or not adopted: the answer and the reasons are published here.')]
    pins=''.join(f'<button class="mxpin{" on" if i==0 else ""}" data-s="{i}" style="left:{x}%"><i>{i+1}</i><b>{t}</b><small>0</small></button>' for i,((t,_,_),x) in enumerate(zip(ST,(10,34,47,63,86))))
    DMT='''<svg class="mxdmt" viewBox="0 0 1200 250" preserveAspectRatio="xMidYMax meet" aria-hidden="true">
<defs><pattern id="mxm" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#f4f6fc"/><path d="M0 0H6M0 0V6" stroke="#b9c2de" stroke-width="1"/></pattern>
<linearGradient id="mxst" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfd5e6"/><stop offset="1" stop-color="#7f88a6"/></linearGradient></defs>
<rect x="0" y="222" width="1200" height="6" fill="#c9d0e6"/>
<rect x="20" y="206" width="330" height="16" rx="3" fill="#1f4fd8"/><path d="M40 214H330" stroke="#fff" stroke-width="2" stroke-dasharray="26 14" opacity=".8"/>
<g stroke="url(#mxst)" stroke-width="7" stroke-linecap="round" fill="none"><path d="M372 222V190M470 222V150M560 222V150M640 222V150M372 190L470 150H640M470 204H640"/></g>
<path d="M366 186L470 143" stroke="url(#mxm)" stroke-width="13"/><path d="M470 143H644" stroke="url(#mxm)" stroke-width="13"/>
<path d="M366 180L470 137H644" fill="none" stroke="#1f4fd8" stroke-width="5" stroke-linecap="round"/>
<path d="M500 137V149M610 137V149" stroke="#e60046" stroke-width="3"/>
<path d="M600 128C660 20 800 10 900 150" fill="none" stroke="#e60046" stroke-width="3" stroke-dasharray="3 9" stroke-linecap="round"/>
<rect x="690" y="186" width="480" height="36" rx="6" fill="#1f4fd8"/><rect x="780" y="186" width="290" height="7" fill="#fff"/><rect x="900" y="186" width="50" height="7" fill="#e60046"/>
<rect x="690" y="186" width="480" height="36" rx="6" fill="none" stroke="#163aa6" stroke-width="2"/></svg>'''
    det=''.join(f'<div class="mxsd{" on" if i==0 else ""}" data-s="{i}"><small>Step {i+1} · {m}</small><h3>{t}</h3><p>{d}</p></div>' for i,(t,m,d) in enumerate(ST))
    PROP=wrap('pr',False,phero('hpr','Proposal status','From your idea<br>to a decision','Every proposal follows the same pass: run-up, mount, bed, flight and landing. Here you see where each one is.'),'The pass','Five steps, one direction','Tap a step',
     f'''<div class="mxpass"><div class="mxpins">{pins}</div>{DMT}</div><div class="mxsds">{det}</div>
<div class="sh" style="margin-top:54px"><div><div class="kick">Proposals</div><h2 style="margin-top:8px">Nothing on the pass yet</h2></div></div>
<div class="mxempty"><div><b>Be the first</b><p>No proposal has been submitted yet. When one arrives it shows here with its step, its theme and its apparatus.</p><a class="btn red" href="#submit">Submit a proposal</a></div>
<div class="mxex"><span class="mxexl">How a proposal will look</span><div class="rlh"><span class="tg all">ALL</span><span class="rlty">Theme</span><span class="rlst s-stated">Step 2 · Commission review</span></div><h3>Title of the proposal</h3><p>One or two lines with the idea and the data that supports it.</p><div class="mxdots"><i class="on"></i><i class="on"></i><i></i><i></i><i></i></div></div></div>'''
     +NOTE('the steps follow the path Athletes → Commission → Trampoline Committee → Executive Committee. The wording of each step is to be confirmed by the Commission.'))
    # ---------- athlete guide
    EL=[('Who speaks for you','Six athletes elected by athletes: two for trampoline, two for double mini-trampoline, two for tumbling. They bring the athletes\' view to the Trampoline Committee.','<a class="btn ghost" href="#commission">Meet the Commission</a>'),
        ('Send an idea','Anything that would make the sport better for athletes: competitions, visibility, athlete life. Add data or a link if you have it. You can stay anonymous.','<a class="btn ghost" href="#submit">Submit a proposal</a>'),
        ('Follow it','Each proposal moves through five steps, from received to decision, and the answer is published with its reasons.','<a class="btn ghost" href="#proposals">Proposal status</a>'),
        ('How your score is built','<span class="mxfx"><b>Trampoline</b>Execution (max 20) + Horizontal displacement (max 10) + Difficulty + Time of flight − penalties</span><span class="mxfx"><b>Synchronised</b>Execution (max 10) + Horizontal displacement (max 10) + Synchronisation (max 20) + Difficulty − penalties</span><span class="mxfx"><b>Tumbling</b>Execution (max 20) + Difficulty − penalties</span><span class="mxfx soon"><b>Double mini</b>To be added from the Code of Points</span>','<a class="btn ghost" href="#rules">Rule changes</a>'),
        ('How a competition runs (2025 to 2028)','<span class="mxfx"><b>Trampoline</b>Qualification 1: two voluntary exercises, the best one counts. Qualification 2: 16 or 24 places, one exercise from zero. Final: top 8, one exercise from zero.</span><span class="mxfx"><b>Tumbling</b>After qualification, Final 1 with the top 8 and Final 2 with the top 4 of Final 1, which decides the medals.</span>','<a class="btn ghost" href="#rules">Rule changes</a>'),
        ('Official documents','The Code of Points, the technical regulations and the calendar live on the World Gymnastics site. This guide never replaces them.',f'<a class="btn ghost" href="{WG_RULES}" target="_blank" rel="noopener">Rules →</a><a class="btn ghost" href="{WG_CAL}" target="_blank" rel="noopener">Calendar →</a>')]
    els=''.join(f'<div class="mxel{" on" if i==0 else ""}"><button class="mxeh"><i>{i+1}</i><b>{t}</b><em></em></button><div class="mxeb"><p>{d}</p><div class="btns">{a}</div></div></div>' for i,(t,d,a) in enumerate(EL))
    GUIDE=wrap('gd',False,phero('hgd','Athlete guide','Your routine,<br>element by element','What the Commission is, how to be heard and how the rules that score you work.'),'Competition card','Six elements','Tap an element',
     f'<div class="mxcard"><div class="mxch"><span>Competition card</span><span>Athlete guide</span></div>{els}</div>'
     +NOTE('score formulas and formats were read in the official Codes of Points (2017 and 2025 editions). Sections on licences, clean sport and safeguarding are to be written by the Commission.'))
    # ---------- about the data
    na,nr,nc,nq=n('select count(*) from athletes'),n('select count(*) from results'),n('select count(*) from competitions'),n('select count(*) from europeans_qualification_routines')
    npf=n('select count(distinct wg_id) from results'); y0,y1=q('select min(year),max(year) from competitions')[0]
    lv=dict(q('select level,count(*) from competitions group by 1'))
    big=''.join(f'<div class="mxn"><b>{f(v)}</b><span>{t}</span></div>' for v,t in [(na,'athletes listed'),(npf,'athletes with results'),(nr,'results'),(nc,'competitions'),(nq,'scored routines and passes')])
    SRC=[('World Gymnastics athlete profiles','Official','Who the athletes are, and every rank and total score from {0} to {1}.'.format(y0,y1),'Profiles downloaded for the European federations and for all retired athletes. About 3,100 active athletes from outside Europe are still to come.'),
         ('European Gymnastics result books','Official','Execution, difficulty, time of flight and horizontal displacement of each routine at the senior European Championships, 2016 to 2026.','Qualification only, individual events. 2021 has counts but no detailed scores. Finals and synchronised are still to come.'),
         ('FIG Codes of Points','Official','The dates and the content of the rule changes.','2017 and 2025 editions read. The 2022 to 2024 edition is still to be read.')]
    src=''.join(f'<article class="mxsrc"><div class="rlh"><span class="rlty">{k}</span></div><h3>{t}</h3><p>{d}</p><p class="rlfx"><b>Limits</b>{l}</p></article>' for t,k,d,l in SRC)
    ey=q("select year,count(*) from europeans_qualification_routines group by 1 order by 1"); mx=max(v for _,v in ey)
    bars=''.join(f'<div class="spo" style="--p:{round(v/mx*100)}%"><span class="sl">Europeans {y}</span><span class="sline"><i class="spad"></i><span class="sp">{spring()}</span><i class="knob"></i><em>{v}<small>rows</small></em></span></div>' for y,v in ey)
    RL=[('Seniors apart','Senior results are never mixed with juniors or age groups: {0} senior, {1} junior and {2} age-group competitions are kept apart.'.format(lv.get('senior',0),lv.get('junior',0),lv.get('age_group',0))),
        ('Every discipline apart','Trampoline, synchronised, double mini and tumbling are never mixed, and women and men are always shown apart.'),
        ('All senior medals count','Individual, synchronised and team medals all count. Individual trampoline is shown apart because it is the Olympic event.'),
        ('Years are not compared blindly','Scores from different Codes of Points are shown side by side, never ranked against each other.'),
        ('No personal stories copied','Biography text from athlete profiles is not stored. We keep name, country, year of birth and results, and link to the official profile.')]
    rules=''.join(f'<div class="mxrule"><i></i><div><b>{t}</b><p>{d}</p></div></div>' for t,d in RL)
    DATA=wrap('ab',False,phero('hab','About the data','Where every<br>number comes from','The sources, what was checked, what is still missing and how a mistake gets fixed.'),'The database','What is in it today','',
     f'''<div class="mxnums">{big}</div>
<div class="sh" style="margin-top:54px"><div><div class="kick">Sources</div><h2 style="margin-top:8px">Official sources only</h2></div></div><div class="mxsrcs">{src}</div>
<div class="sh" style="margin-top:54px"><div><div class="kick">Detailed scores</div><h2 style="margin-top:8px">Routines and passes by championships</h2></div></div><div class="lead mxbars">{bars}</div>
<div class="sh" style="margin-top:54px"><div><div class="kick">Checks</div><h2 style="margin-top:8px">How the numbers were checked</h2></div></div>
<div class="mxchk"><div><b>660 <em>of 660</em></b><p>qualification ranks at the European Championships are the same in the World Gymnastics profiles and in the European Gymnastics result books.</p></div><div><b>E + D + … = Total</b><p>For every routine, the parts of the score add up to the total printed in the result book.</p></div><div><b>Last rank = rows</b><p>The number of athletes read from each result list matches the last rank on that list.</p></div></div>
<div class="sh" style="margin-top:54px"><div><div class="kick">Rules we follow</div><h2 style="margin-top:8px">How the data is read</h2></div></div><div class="mxrules">{rules}</div>
<div class="mxnext" style="margin-top:54px"><div><small>Found a mistake?</small><b>Tell us and it gets fixed at the source</b><p>Every correction is recorded with its date and its reason, and the whole database is rebuilt, so the fix reaches every page.</p></div><div class="btns"><a class="btn red" href="#submit">Report it</a></div></div>'''
     +NOTE('the extraction from the official sources still has to be reviewed by the Commission before these pages are final. 29 athletes with repeated names are not yet linked to their detailed scores.'))
    return {'CAL':CAL,'PROP':PROP,'GUIDE':GUIDE,'DATA':DATA}
CSS=r'''
.mxnext{display:flex;justify-content:space-between;align-items:center;gap:26px;flex-wrap:wrap;background:radial-gradient(120% 140% at 0 0,#2a4fe0 0,#0f23a0 48%,#000f3c 100%);color:#fff;border-radius:26px;padding:30px 34px}
.mxnext small{font:800 12px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;color:#9fb2ff}.mxnext b{display:block;font:italic 900 38px/1 'Barlow Condensed';text-transform:uppercase;margin:6px 0 8px}.mxnext p{font:500 15px/1.5 'Inter Tight';color:#d5dcf7;max-width:560px;margin:0}
.mxys{margin:20px 0 26px;flex-wrap:wrap}.mxse{display:none}.mxse.on{display:block}
.mxlv{margin-bottom:26px}.mxlv h3{font-size:28px;display:flex;align-items:baseline;gap:12px;margin-bottom:10px}.mxlv h3 small{font:700 12px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#5a6490}
.mxev{display:grid;grid-template-columns:44px minmax(0,1fr) auto 190px;align-items:center;gap:16px;background:#fff;border-radius:16px;padding:14px 20px;margin-bottom:8px;box-shadow:0 18px 36px -30px rgba(0,15,60,.55)}
.mxfl .flg{width:36px;height:24px;margin:0;border-radius:4px}.mxen b{display:block;font:800 21px/1.1 'Barlow Condensed';color:#000f3c}.mxen small{font:600 13px 'Inter Tight';color:#5a6490}
.mxtg{display:flex;gap:5px}.mxna{font:500 13px 'Inter Tight';color:#5a6490;text-align:right}.mxna b{font:italic 900 22px 'Barlow Condensed';color:#0f23a0;margin-right:4px}
.mxpass{position:relative;background:#fff;border-radius:26px;padding:150px 28px 18px;box-shadow:0 22px 44px -32px rgba(0,15,60,.55);overflow:hidden}
.mxdmt{display:block;width:100%;height:auto}.mxpins{position:absolute;left:28px;right:28px;top:22px;height:120px}
.mxpin{position:absolute;transform:translateX(-50%);border:0;background:none;cursor:pointer;text-align:center;width:150px;padding:0;font-family:inherit;color:#000f3c}
.mxpin i{display:grid;place-items:center;width:44px;height:44px;margin:0 auto 6px;border-radius:50%;background:#eef1fb;font:italic 900 24px 'Barlow Condensed';color:#0f23a0;transition:.2s}
.mxpin b{display:block;font:800 17px/1.05 'Barlow Condensed';text-transform:uppercase;letter-spacing:.03em}.mxpin small{display:block;font:italic 900 26px/1.1 'Barlow Condensed';color:#9aa3c0}
.mxpin::after{content:"";position:absolute;left:50%;top:112px;width:2px;height:34px;background:#d5dbee}
.mxpin.on i{background:#e60046;color:#fff;box-shadow:0 10px 20px -10px rgba(230,0,70,.8)}.mxpin.on::after{background:#e60046}
.mxsds{margin-top:14px}.mxsd{display:none;background:#000f3c;color:#fff;border-radius:20px;padding:22px 26px}.mxsd.on{display:block}
.mxsd small{font:800 12px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;color:#9fb2ff}.mxsd h3{color:#fff;font-size:34px;margin:6px 0}.mxsd p{font:500 15px/1.5 'Inter Tight';color:#d5dcf7;margin:0;max-width:760px}
.mxempty{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:20px}.mxempty>div{background:#fff;border-radius:20px;padding:24px 26px;box-shadow:0 22px 44px -32px rgba(0,15,60,.55)}
.mxempty b{font:italic 900 34px/1 'Barlow Condensed';text-transform:uppercase;color:#000f3c}.mxempty p{font:500 14px/1.5 'Inter Tight';color:#27325e;margin:8px 0 16px}
.mxex{position:relative;border:2px dashed #c3cbe6;background:#f7f9fe!important;box-shadow:none!important}.mxex h3{font-size:25px;margin:10px 0 2px;color:#5a6490}
.mxexl{display:block;font:800 11px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#e60046;margin-bottom:10px}
.mxdots{display:flex;gap:6px}.mxdots i{width:34px;height:6px;border-radius:3px;background:#d5dbee}.mxdots i.on{background:#0f23a0}
.mxcard{background:#fff;border-radius:26px;overflow:hidden;box-shadow:0 22px 44px -32px rgba(0,15,60,.55);max-width:980px}
.mxch{display:flex;justify-content:space-between;background:#000f3c;color:#fff;padding:14px 26px;font:800 13px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase}.mxch span+span{color:#9fb2ff}
.mxel{border-top:1px solid #e3e7f5}.mxeh{display:grid;grid-template-columns:54px 1fr 24px;align-items:center;gap:16px;width:100%;border:0;background:none;cursor:pointer;padding:18px 26px;text-align:left;font-family:inherit;color:#000f3c}
.mxeh i{font:italic 900 40px/1 'Barlow Condensed';color:#c3cbe6}.mxeh b{font:800 27px/1.05 'Barlow Condensed'}.mxeh em{width:10px;height:10px;border-right:2.5px solid #0f23a0;border-bottom:2.5px solid #0f23a0;transform:rotate(45deg);transition:.2s}
.mxel.on .mxeh i{color:#e60046}.mxel.on .mxeh em{transform:rotate(225deg)}.mxeb{display:none;padding:0 26px 22px 96px}.mxel.on .mxeb{display:block}
.mxeb p{font:500 15px/1.55 'Inter Tight';color:#27325e;margin:0 0 14px;max-width:720px}
.mxfx{display:block;padding:10px 0;border-top:1px solid #e3e7f5}.mxfx:first-child{border-top:0;padding-top:0}.mxfx b{display:block;font:800 12px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#0f23a0;margin-bottom:2px}.mxfx.soon{color:#8a93b4}.mxfx.soon b{color:#8a93b4}
.mxnums{display:flex;flex-wrap:wrap;gap:14px 46px}.mxn b{display:block;font:italic 900 64px/1 'Barlow Condensed';color:#0f23a0}.mxn span{font:700 12px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#5a6490}
.mxsrcs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:20px}.mxsrc{background:#fff;border-radius:20px;padding:20px 22px;box-shadow:0 22px 44px -32px rgba(0,15,60,.55)}
.mxsrc h3{font-size:25px;margin:8px 0 6px}.mxsrc p{font:500 14px/1.5 'Inter Tight';color:#27325e;margin:0}.mxsrc .rlfx{margin-top:10px;padding-top:10px;border-top:1px solid #e3e7f5}.mxsrc .rlty{color:#16a36a}
.mxbars{margin-top:20px;background:#fff;border-radius:22px;padding:22px 26px;box-shadow:0 22px 44px -32px rgba(0,15,60,.55)}
.mxchk{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:30px;margin-top:20px}.mxchk b{font:italic 900 40px/1 'Barlow Condensed';color:#000f3c}.mxchk b em{font-style:italic;color:#16a36a}.mxchk p{font:500 14px/1.5 'Inter Tight';color:#27325e;margin:8px 0 0}
.mxrules{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 40px;margin-top:20px}.mxrule{display:flex;gap:14px}.mxrule i{flex:none;width:6px;border-radius:3px;background:linear-gradient(#e60046,#0f23a0)}
.mxrule b{font:800 23px 'Barlow Condensed';color:#000f3c}.mxrule p{font:500 14px/1.5 'Inter Tight';color:#27325e;margin:2px 0 0}
@media (max-width:900px){.mxev{grid-template-columns:36px minmax(0,1fr);gap:8px 12px;padding:12px 14px}.mxtg,.mxna{grid-column:2;text-align:left}.mxfl .flg{width:30px;height:20px}
.mxpass{padding:16px}.mxpins{position:static;height:auto;display:grid;gap:8px;margin-bottom:10px}.mxpin{position:static;transform:none;width:100%;display:grid;grid-template-columns:44px 1fr auto;align-items:center;gap:12px;text-align:left}.mxpin i{margin:0}.mxpin::after{display:none}
.mxempty,.mxsrcs,.mxchk,.mxrules{grid-template-columns:1fr}.mxeb{padding-left:26px}.mxeh{grid-template-columns:38px 1fr 20px;padding:16px 18px}.mxeh i{font-size:32px}.mxeh b{font-size:22px}.mxn b{font-size:46px}.mxnext{padding:24px}.mxnext b{font-size:30px}}
'''
JS=r'''
/* extra pages */
{const $$=(s)=>[...document.querySelectorAll(s)];
$$('#v-cal .ybib').forEach(b=>b.onclick=()=>{$$('#v-cal .ybib').forEach(x=>x.classList.toggle('on',x===b));$$('#v-cal .mxse').forEach(s=>s.classList.toggle('on',s.dataset.y===b.dataset.y))});
$$('#v-pr .mxpin').forEach(b=>b.onclick=()=>{$$('#v-pr .mxpin').forEach(x=>x.classList.toggle('on',x===b));$$('#v-pr .mxsd').forEach(s=>s.classList.toggle('on',s.dataset.s===b.dataset.s))});
$$('#v-gd .mxeh').forEach(b=>b.onclick=()=>{const e=b.parentNode,o=e.classList.contains('on');$$('#v-gd .mxel').forEach(x=>x.classList.remove('on'));if(!o)e.classList.add('on')});}
'''
