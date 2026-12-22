# FULL SITE (20/12): site v2 + Hall of Fame + Votes + Awards + Stat leaders (real data) + Athlete card + Live, with a grouped menu.
# Run this to build the full site. Chain: site_hof.py (-> mock_hof -> site.py ...) and mockups/mock_awards.py (-> mock_votes).
import paths
import io, contextlib, os, re
import site_menu
P=paths.PROTO
H={}; A={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(P+'site_hof.py').read(),H); exec(open(P+'mockups/mock_awards.py').read(),A)
html=H['html']; V=A['V']
def rep(a,b,n=1):
    global html
    assert a in html, a[:70]
    html=html.replace(a,b,n)
# ---- real-data pages (athlete search + card, rule changes)
SD={}; exec(open(P+'site_data.py').read(),SD)
SX={}; exec(open(P+'site_select.py').read(),SX); SX['apply'](SD)
HM={}; exec(open(P+'site_home.py').read(),HM); HM['apply'](SD)
WR={}; exec(open(P+'site_race.py').read(),WR); WR['apply'](SD)
PV={}; exec(open(P+'site_preview.py').read(),PV); PV['apply'](SD)
OQ={}; exec(open(P+'site_olympic.py').read(),OQ); OQ['apply'](SD)
PD={}; exec(open(P+'site_predict.py').read(),PD); PD['apply'](SD)  # predictions (21/12)
# the eras page is a page of its own in the repository (site/eras.html), no longer built here (21/12)
LS={}; exec(open(P+'site_live.py').read(),LS); LS['apply'](SD); A['LIVE']=LS['build'](A['wrap'],A['phero'],A['NOTE'],A['flag'])  # world cup race + road to LA28 (20/12)
#  home band + reigning champions (20/12)  # athlete card -> Select screen (20/12)
_i=html.index('<form class="tsearch"'); TS=html[_i:html.index('</form>',_i)+7]
ATHR,RULES,RECORDS,COUNTRIES=SD['build'](A['spring'],A['phero'],A['wrap'],A['NOTE'],TS)
# ---- pages
V4=V['V4'].replace('Votes · springs and track','Open votes').replace('Springs for trampoline and double mini, the track for tumbling','Have your say')
pages=V4+''.join((ATHR if k=='ATH' else A[k]).replace('class="var on"','class="var"') for k in ('AWARDS','LEAD','ATH','LIVE'))+RULES+RECORDS+COUNTRIES+'<script type="application/json" id="axdata">'+SD['DATA']+'</script>'
MX={}; exec(open(P+'site_more.py').read(),MX); MP=MX['build'](A['wrap'],A['phero'],A['NOTE'],A['spring'],A['flag'])
HP=HM['build'](A['wrap'],A['phero'],A['NOTE'],A['flag'],A['lead_spring'],A['lead_track'])
pages+=SX['page'](A['wrap'],A['phero'],A['NOTE'])+HP['PAGE']+WR['build'](A['wrap'],A['phero'],A['NOTE'],A['flag']).replace('<!--OQPANE-->',OQ['pane']())+PV['build'](A['wrap'],A['phero'],A['NOTE'],A['flag'])+PD['build'](A['wrap'],A['phero'],A['NOTE'],A['flag'])+MP['CAL']+MP['PROP']+MP['GUIDE']+MP['DATA']
rep('</main>',pages+'</main>')
_h0=html.index('id="v-a"'); _h1=html.index('<div class="wrap">',_h0)+len('<div class="wrap">'); html=html[:_h1]+HP['HOME']+html[_h1:]
rep('<body>','<body>'+open(P+'flags/sprite.svg.html').read())
# ---- grouped menu (desktop)
old=html[html.index('<nav class="nav">'):html.index('</nav>',html.index('<nav class="nav">'))+6]
rep(old,site_menu.desktop())
# ---- mobile: a bar with four tabs and "More", which opens a sheet with every page
mi=html.index('<nav class="mnav">'); mj=html.index('</nav>',mi)+len('</nav>')
html=html[:mi]+site_menu.phone_sheet()+site_menu.phone_bar(H['S']['icon'])+html[mj:]
rep('<a class="flink" href="#why">Why we built this</a>',site_menu.footer())
# ---- css
NCSS=r'''
.nav{position:relative}.ng{position:relative}
.ng>button{display:flex;align-items:center;gap:6px;padding:8px 11px;border:0;background:none;cursor:pointer;border-radius:9px;font-family:'Barlow Condensed';font-size:16px;font-weight:800;text-transform:uppercase;letter-spacing:.05em;white-space:nowrap;color:#fff;transition:background .2s,color .2s}
.ng>button i{width:7px;height:7px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(45deg) translateY(-2px);opacity:.8}
.ng:hover>button,.ng.open>button{background:rgba(255,255,255,.14)}.ng.on>button{background:#fff;color:#0f23a0}
.top:not(.clear) .ng>button{color:inherit}
.dd{position:absolute;left:0;top:100%;padding-top:12px;min-width:210px;opacity:0;visibility:hidden;transform:translateY(-4px);transition:opacity .16s,transform .16s,visibility .16s;z-index:80}
.dd::before{content:"";position:absolute;inset:12px 0 0;background:#fff;border-radius:14px;box-shadow:0 22px 44px -18px rgba(0,15,60,.55),0 0 0 1px rgba(0,15,60,.08)}
.ng:hover .dd,.ng:focus-within .dd,.ng.open .dd{opacity:1;visibility:visible;transform:none}
.nav .dd a{position:relative;display:block;margin:0 6px;padding:10px 12px;color:#000f3c;font-size:17px}.nav .dd a:first-child{margin-top:6px}.nav .dd a:last-child{margin-bottom:6px}
.nav .dd a:hover{background:#eef1fb}.nav .dd a.on{background:#0f23a0;color:#fff}
.ldot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#e60046;margin-right:6px;vertical-align:2px}
.msheet{display:none}
@media (max-width:1240px){.msheet{position:fixed;left:12px;right:12px;bottom:92px;z-index:59;background:#000f3c;border-radius:22px;padding:18px 18px 12px;grid-template-columns:1fr 1fr;gap:16px 18px;box-shadow:0 18px 40px -14px rgba(0,15,60,.7)}
.msheet.open{display:grid}.msheet small{display:block;font:700 10.5px 'Inter Tight';letter-spacing:.14em;text-transform:uppercase;color:#9fb2ff;margin-bottom:4px}
.msheet a{display:block;padding:7px 10px;margin:0 -10px;border-radius:10px;color:#fff;font:800 19px 'Barlow Condensed';text-transform:uppercase;letter-spacing:.04em}.msheet a.on{background:#fff;color:#000f3c}
.mnav .mmore.on{background:#fff;color:#000f3c}}
'''
rep('</style></head>','.flg{display:inline-block;width:1.5em;height:1em;border-radius:2px;box-shadow:0 0 0 1px rgba(0,15,60,.18);vertical-align:-.14em;margin-right:.4em;flex:none}'+V['XCSS']+A['ACSS']+SD['CSS']+NCSS+MX['CSS']+HM['CSS']+HM['PCSS']+WR['CSS']+PV['CSS']+LS['CSS']+PD['CSS']+OQ['CSS']+'.ng>button .ldot{width:7px;height:7px;border:0;transform:none;opacity:1}'+'</style></head>')
# ---- js
rep("hof:'v-hof',","hof:'v-hof',votes:'v-v4',awards:'v-aw',leaders:'v-ld',athlete:'v-at',legends:'v-lg',champions:'v-ch',ranking:'v-pk',race:'v-wr',preview:'v-pv',predict:'v-pd',live:'v-lv',rules:'v-rl',records:'v-rc',countries:'v-co',calendar:'v-cal',proposals:'v-pr',guide:'v-gd',data:'v-ab',")
vj=V['JS']; vj=vj[vj.index('/* votes */'):]
aj=A['JS'][len(V['JS']):].replace("document.querySelectorAll('.tabs2')","document.querySelectorAll('.team .tabs2')")
NEW='#v-v4,#v-aw,#v-ld,#v-at,#v-lv'
XJS='{'+(vj+aj).replace("document.querySelectorAll('.var')",f"document.querySelectorAll('{NEW}')")+r'''
/* grouped menu */
const ngs=[...document.querySelectorAll('.ng')];ngs.forEach(g=>{g.querySelector('button').onclick=e=>{e.stopPropagation();ngs.forEach(x=>x.classList.toggle('open',x===g&&!g.classList.contains('open')))};g.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{g.classList.remove('open');a.blur()}))});
addEventListener('click',()=>ngs.forEach(x=>x.classList.remove('open')));
const sh=document.getElementById('msheet'),mm=document.querySelector('.mmore');mm.onclick=e=>{e.preventDefault();sh.classList.toggle('open');mm.classList.toggle('on',sh.classList.contains('open'))};
function grpOn(){const h=(location.hash||'#home').slice(1);ngs.forEach(g=>g.classList.toggle('on',g.dataset.rg.split(',').includes(h)));sh.classList.remove('open');mm.classList.remove('on')}
addEventListener('hashchange',grpOn);grpOn();
}
'''
rep('/* router */',XJS+SD['JS']+MX['JS']+'/* router */')
os.makedirs(paths.WORK+'site4',exist_ok=True); open(paths.WORK+'site4/index.html','w').write(html)
open(paths.WORK+'index-v4.html','w').write(html); print('site4',len(html))
# chosen logo (20/12): applied to the files just written
import subprocess; subprocess.run([__import__('sys').executable,P+'site_logo.py'],check=True)
