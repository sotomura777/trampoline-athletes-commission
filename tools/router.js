/* Router: one real address per page (History API). Built into site.js by tools/seo.py. */
const TAC_PAGES=__PAGES__,TAC_URL='__SITE_URL__',TAC_NAME='__SITE_NAME__';
let TAC_LAST=null;
function TAC_ROUTE(){
  const p=location.pathname.replace(/^\/+|\/+$/g,'');
  return p||'home';
}
function TAC_HEAD(title,description,path){
  document.title=title;
  const set=(sel,attr,v)=>{const e=document.querySelector(sel);if(e)e.setAttribute(attr,v)};
  set('meta[name="description"]','content',description);
  set('meta[property="og:title"]','content',title);
  set('meta[property="og:description"]','content',description);
  set('meta[property="og:url"]','content',TAC_URL+path);
  // not in the file, because every address is served the same file and would claim to be the home page
  let canonical=document.querySelector('link[rel="canonical"]');
  if(!canonical){
    canonical=document.createElement('link');
    canonical.rel='canonical';
    document.head.append(canonical);
  }
  canonical.href=TAC_URL+path;
}
function TAC_META(){
  const r=TAC_ROUTE(),m=TAC_PAGES[r];
  if(!m)return;
  if(r==='athlete'&&TAC_LAST&&/[?&]id=/.test(location.search)){
    const a=TAC_LAST;
    TAC_HEAD(a[1]+' ('+a[2]+') · results, medals and scores · '+TAC_NAME,
      'Results, medals, finals and best scores of '+a[1]+' ('+a[2]+') in trampoline gymnastics, from the official World Gymnastics records.',
      '/athlete'+TAC_ASEARCH(a));
  }else TAC_HEAD(m[0],m[1],r==='home'?'/':'/'+r);
}
function TAC_ASEARCH(a){
  return '?a='+encodeURIComponent(a[1])+'&id='+a[0];
}
function TAC_GO(route){
  let u=route==='home'?'/':'/'+route;
  if(route==='athlete'&&TAC_LAST)u+=TAC_ASEARCH(TAC_LAST);
  if(u!==location.pathname+location.search)history.pushState(null,'',u);
  dispatchEvent(new Event('tac:route'));
}
function TAC_ATHLETE(a){
  const first=TAC_LAST===null;
  TAC_LAST=a;
  if(TAC_ROUTE()!=='athlete')return;
  if(first&&!/[?&](id|a)=/.test(location.search))return;
  history.replaceState(null,'','/athlete'+TAC_ASEARCH(a));
  TAC_META();
}
if(location.hash.length>1&&TAC_PAGES[location.hash.slice(1)]){
  const r=location.hash.slice(1);
  history.replaceState(null,'',(r==='home'?'/':'/'+r)+location.search);
}
document.addEventListener('click',e=>{
  const a=e.target.closest('a[href]');
  if(!a||e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||a.target)return;
  const m=/^\/([a-z]*)$/.exec(a.getAttribute('href'));
  if(!m||!TAC_PAGES[m[1]||'home'])return;
  e.preventDefault();
  TAC_GO(m[1]||'home');
});
addEventListener('popstate',()=>dispatchEvent(new Event('tac:route')));
addEventListener('tac:route',TAC_META);
addEventListener('DOMContentLoaded',TAC_META);
