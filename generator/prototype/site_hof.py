# Site v2 + Hall of Fame page (variation C1: white pennants in the rafters). Run this to build the full site.
import paths
import io, contextlib, os
G={}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(paths.PROTO+'mockups/mock_hof.py').read(),G)
S=G['S']; html=S['html']
def rep(a,b,n=1):
    global html
    assert a in html, a[:60]
    html=html.replace(a,b,n)
banners=''.join(G['banner'](i,k,e) for i,(k,e) in enumerate(G['IND']))
HOF=f'''<div class="var" id="v-hof" data-hf>{G['HERO']('hof')}<div class="wrap"><section class="block" style="padding-top:44px">
<div class="sh"><div><div class="kick">The legends</div><h2 style="margin-top:8px">Their banners hang over the arena</h2></div>{G['HINT']("Pick a banner to lower it")}</div>
<div class="filt">{G['filt']()}</div><div class="hall"><div class="truss"></div><div class="lights"></div><div class="bans">{banners}</div><div class="hfloor"><i class="b-pad pad"></i><i class="meshsoft"></i><i class="redline"></i></div></div>
{G['panel']('wide')}</section>{G['CRIT'].replace('href="#">Nominate','href="#submit">Nominate')}</div></div>'''
rep('<a href="#tum" data-r="tum">TUM</a>','<a href="#tum" data-r="tum">TUM</a><a href="#hof" data-r="hof">Hall of Fame</a>')
rep('</main>',HOF+'</main>')
rep('</style></head>',G['HCSS']+'.nav a{padding:8px 11px;font-size:16px}#v-news .chip2,#v-hof .chip2{}</style></head>')
rep("news:'v-news',","news:'v-news',hof:'v-hof',")
HJS=r'''
/* hall of fame: pick a banner, filter by apparatus */
document.querySelectorAll('[data-hf]').forEach(root=>{const items=[...root.querySelectorAll('[data-i]')],p=root.querySelector('.hfpanel');
function pick(el){items.forEach(x=>x.classList.toggle('on',x===el));const k=el.dataset.k;p.querySelector('.pk').className='tg pk '+k;p.querySelector('.pk').textContent=k.toUpperCase();p.querySelector('.papp').textContent=el.dataset.app;p.querySelector('.pera').textContent=el.dataset.era;p.querySelector('.hfp').outerHTML=el.querySelector('.hfp').outerHTML}
items.forEach(el=>el.addEventListener('click',()=>pick(el)));
root.querySelectorAll('.chip2').forEach(c=>c.addEventListener('click',e=>{e.stopImmediatePropagation();root.querySelectorAll('.chip2').forEach(x=>x.classList.toggle('on',x===c));const k=c.dataset.k;let first=null;items.forEach(el=>{const h=k!=='all'&&el.dataset.k!==k;el.classList.toggle('hide',h);if(!h&&!first)first=el});if(first)pick(first)},true))});
'''
rep("document.querySelectorAll('.chip2').forEach(c=>c.onclick=()=>{document.querySelectorAll('.chip2')","document.querySelectorAll('#v-news .chip2').forEach(c=>c.onclick=()=>{document.querySelectorAll('#v-news .chip2')")
rep('/* router */',HJS+'/* router */')
os.makedirs(paths.WORK+'site3',exist_ok=True); open(paths.WORK+'site3/index.html','w').write(html)
open(paths.WORK+'index-v3.html','w').write(html); print('site3',len(html))
