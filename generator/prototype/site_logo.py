# Applies the chosen logo (20/12: round table + name that takes off, full name) to the built site.
# Header = 4C (one line), footer = 4A (4D stacked on phones), hub of the round table and tab icon = symbol alone.
# Run after site_full.py:  python3 site_logo.py   (reads and rewrites generator/work/index-v4.html)
import paths
import re, os, urllib.parse
rd=lambda f: open(paths.LOGO+f).read()
dark=lambda b: b   # white versions are read ready-made from logo/final/svg
def ids(s,k): return s.replace('id="m"',f'id="m{k}"').replace('id="b"',f'id="b{k}"').replace('url(#m)',f'url(#m{k})').replace('url(#b)',f'url(#b{k})')
C=rd('logo-C-one-line-white.svg'); A=rd('logo-A-main-white.svg'); D=rd('logo-D-stacked-white.svg'); SYM=rd('symbol-colour.svg')
def apply(h):
    if 'class="blogo"' in h: return h
    n=0
    def hd(m):
        nonlocal n; n+=1
        return '<a class="brand" href="#home" aria-label="Trampoline Athletes\' Commission · European Gymnastics"><span class="blogo">'+ids(dark(C),f'h{n}')+'</span></a>'
    h=re.sub(r'<a class="brand" href="#home"><span class="mark">.*?</span><span class="bname">.*?</span></a>',hd,h,flags=re.S)
    h=re.sub(r'(<div class="hub0">)<span class="mark">.*?</span>',lambda m:m.group(1)+'<span class="hsym">'+ids(SYM,'u')+'</span>',h,flags=re.S)
    h=h.replace('<footer><div class="fin"><div>','<footer><div class="fin"><div class="flogo"><span class="fa">'+ids(dark(A),'f')+'</span><span class="fd">'+ids(dark(D),'d')+'</span></div><div>',1)
    ico='data:image/svg+xml,'+urllib.parse.quote(SYM)
    h=h.replace('</style></head>','.blogo{display:block}.blogo svg{display:block;height:42px;width:auto}.top .btn{white-space:nowrap}@media (max-width:1500px) and (min-width:1241px){.top-in{padding-left:28px;padding-right:28px;gap:14px}.blogo svg{height:38px}}@media (max-width:1400px) and (min-width:1241px){.blogo{width:37px;overflow:hidden}}.hsym{display:block;width:54px;margin:0 auto 6px}.hsym svg{display:block;width:100%}.flogo{flex:0 0 100%;margin-bottom:6px}.flogo svg{display:block;height:104px;width:auto}.flogo .fd{display:none}@media (max-width:700px){.blogo svg{height:38px}.flogo .fa{display:none}.flogo .fd{display:block}.flogo .fd svg{height:190px;margin:0 auto 10px}.fin{text-align:center;justify-content:center}}</style><link rel="icon" type="image/svg+xml" href="'+ico+'"></head>',1)
    return h,n
if __name__=='__main__':
    h=open(paths.WORK+'index-v4.html').read(); r=apply(h)
    if isinstance(r,tuple):
        h,n=r; open(paths.WORK+'index-v4.html','w').write(h); os.makedirs(paths.WORK+'site4',exist_ok=True); open(paths.WORK+'site4/index.html','w').write(h); print('logo applied, headers:',n,len(h))
    else: print('already applied')
