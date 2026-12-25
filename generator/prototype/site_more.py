# Extra pages (20/12, Pedro: "b e c"): Calendar, Athlete guide, About the data.
# build(wrap,phero,NOTE,spring,flag) -> dict of page HTML; CSS and JS below. Executed by site_full.py. Class prefix: mx.
import paths
from generator.about_data import sections as about_data
WG_CAL='https://www.gymnastics.sport/site/events/search.php?type=sport'; WG_RULES='https://www.gymnastics.sport/site/rules/'
def build(wrap,phero,NOTE,spring,flag):
    # ---------- calendar: drawn by site/assets/js/calendar.js from site/data/calendar.json
    CAL=wrap('cal',False,phero('hcal','Calendar','Every season,<br>every competition','What is coming, and where the sport went each year since 1964.'),
     'Next','What is coming','',f'''<div id="cal-next" class="cal-list"></div>
<p class="cal-links"><a class="more" href="#live">Where to watch →</a><a class="more" href="{WG_CAL}" target="_blank" rel="noopener">World Gymnastics calendar →</a></p>
<div class="sh" style="margin-top:54px"><div><div class="kick">Past seasons</div><h2 style="margin-top:8px">Pick a season</h2></div></div>
<div id="cal-years"></div><div id="cal-season"></div>'''
     +NOTE('the coming competitions are from the official World Gymnastics calendar. The past seasons are the competitions whose results we hold, not every competition that took place: some World Cups before 2014 are missing.'))
    # ---------- athlete guide
    EL=[('Who speaks for you','Six athletes: two for trampoline, two for double mini-trampoline, two for tumbling. They are in contact with the technical committee and take the voice of the athletes there.','<a class="btn ghost" href="#about">Meet the group</a>'),
        ('Have your say','Tell us what works, what does not and what you would change. A single sentence is enough, and you can leave your name out.','<a class="btn ghost" href="#submit">Have your say</a>'),
        ('How your score is built','<span class="mxfx"><b>Trampoline</b>Execution (max 20) + Horizontal displacement (max 10) + Difficulty + Time of flight − penalties</span><span class="mxfx"><b>Synchronised</b>Execution (max 10) + Horizontal displacement (max 10) + Synchronisation (max 20) + Difficulty − penalties</span><span class="mxfx"><b>Tumbling</b>Execution (max 20) + Difficulty − penalties</span><span class="mxfx soon"><b>Double mini</b>To be added from the Code of Points</span>','<a class="btn ghost" href="#rules">Rule changes</a>'),
        ('How a competition runs (2025 to 2028)','<span class="mxfx"><b>Trampoline</b>Qualification: two voluntary exercises, the best one counts. Semifinal: 16 or 24 places, one exercise from zero. Final: top 8, one exercise from zero.</span><span class="mxfx"><b>Tumbling</b>After qualification, Final 1 with the top 8 and Final 2 with the top 4 of Final 1, which decides the medals.</span>','<a class="btn ghost" href="#rules">Rule changes</a>'),
        ('Official documents','The Code of Points, the technical regulations and the calendar live on the World Gymnastics site. This guide never replaces them.',f'<a class="btn ghost" href="{WG_RULES}" target="_blank" rel="noopener">Rules →</a><a class="btn ghost" href="{WG_CAL}" target="_blank" rel="noopener">Calendar →</a>')]
    els=''.join(f'<div class="mxel{" on" if i==0 else ""}"><button class="mxeh"><i>{i+1}</i><b>{t}</b><em></em></button><div class="mxeb"><p>{d}</p><div class="btns">{a}</div></div></div>' for i,(t,d,a) in enumerate(EL))
    GUIDE=wrap('gd',False,phero('hgd','Athlete guide','Your routine,<br>element by element','Who we are, how to be heard and how the rules that score you work.'),'Competition card','Five elements','Tap an element',
     f'<div class="mxcard"><div class="mxch"><span>Competition card</span><span>Athlete guide</span></div>{els}</div>'
     +NOTE('score formulas and formats were read in the official Codes of Points (2017 and 2025 editions). Sections on licences, clean sport and safeguarding are still to be written.'))
    # ---------- about the data: generator/about_data/sections.py, from site/data/about_data.json
    DATA=wrap('ab',False,phero('hab','About the data','Where every<br>number comes from','The sources, what was checked, what is still missing and how a mistake gets fixed.'),
     'The database','What is in it today','',about_data.page(spring())+NOTE(about_data.NOTE))
    return {'CAL':CAL,'GUIDE':GUIDE,'DATA':DATA}
CSS=r'''
.mxnext{display:flex;justify-content:space-between;align-items:center;gap:26px;flex-wrap:wrap;background:radial-gradient(120% 140% at 0 0,#2a4fe0 0,#0f23a0 48%,#000f3c 100%);color:#fff;border-radius:26px;padding:30px 34px}
.mxnext small{font:800 12px 'Inter Tight';letter-spacing:.16em;text-transform:uppercase;color:#9fb2ff}.mxnext b{display:block;font:italic 900 38px/1 'Barlow Condensed';text-transform:uppercase;margin:6px 0 8px}.mxnext p{font:500 15px/1.5 'Inter Tight';color:#d5dcf7;max-width:560px;margin:0}
.mxlv{margin-bottom:26px}.mxlv h3{font-size:28px;display:flex;align-items:baseline;gap:12px;margin-bottom:10px}.mxlv h3 small{font:700 12px 'Inter Tight';letter-spacing:.12em;text-transform:uppercase;color:#5a6490}
.mxev{display:grid;grid-template-columns:44px minmax(0,1fr) auto 190px;align-items:center;gap:16px;background:#fff;border-radius:16px;padding:14px 20px;margin-bottom:8px;box-shadow:0 18px 36px -30px rgba(0,15,60,.55)}
.mxfl .flg{width:36px;height:24px;margin:0;border-radius:4px}.mxen b{display:block;font:800 21px/1.1 'Barlow Condensed';color:#000f3c}.mxen small{font:600 13px 'Inter Tight';color:#5a6490}
.mxtg{display:flex;gap:5px}.mxna{font:500 13px 'Inter Tight';color:#5a6490;text-align:right}.mxna b{font:italic 900 22px 'Barlow Condensed';color:#0f23a0;margin-right:4px}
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
.mxempty,.mxsrcs,.mxchk,.mxrules{grid-template-columns:1fr}.mxeb{padding-left:26px}.mxeh{grid-template-columns:38px 1fr 20px;padding:16px 18px}.mxeh i{font-size:32px}.mxeh b{font-size:22px}.mxn b{font-size:46px}.mxnext{padding:24px}.mxnext b{font-size:30px}}
'''
JS=r'''
/* extra pages */
{const $$=(s)=>[...document.querySelectorAll(s)];
$$('#v-gd .mxeh').forEach(b=>b.onclick=()=>{const e=b.parentNode,o=e.classList.contains('on');$$('#v-gd .mxel').forEach(x=>x.classList.remove('on'));if(!o)e.classList.add('on')});}
'''
