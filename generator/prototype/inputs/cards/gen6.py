import paths
import re,sys
exec(open(paths.INPUTS+'cards/'+'gen4.py').read().split("tra='<div")[0])
RX=float(sys.argv[1]) if len(sys.argv)>1 else 58
RZ=float(sys.argv[2]) if len(sys.argv)>2 else -32
SC=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
TX=sys.argv[4] if len(sys.argv)>4 else '0px'
TY=sys.argv[5] if len(sys.argv)>5 else '0px'
P='position:absolute;transform-style:preserve-3d;'
def box(x,y,w,h,z,top,side='#1a3fb0',front='#1d47c8',d=None):
    # box on floor plane: x along length, y across, height z; top face style string
    d=z if d is None else d
    return (f'<div style="{P}left:{x}px;top:{y}px;width:{w}px;height:{h}px;">'
      f'<div style="{P}inset:0;transform:translateZ({z}px);{top}"></div>'
      # near long side (y+h) face
      f'<div style="{P}left:0;top:{h}px;width:{w}px;height:{d}px;transform-origin:0 0;transform:translateZ({z}px) rotateX(-90deg);background:{front}"></div>'
      # left end face
      f'<div style="{P}left:0;top:0;width:{d}px;height:{h}px;transform-origin:0 0;transform:translateZ({z}px) rotateY(90deg);background:{side}"></div>'
      f'</div>')
padtex="background:url(dmt_bg.png) 0 600px/360px 430px, #2452de;"
bedface=lambda extra='',l=10,r=10,rad='6px': ('<div class="pad" style="position:absolute;inset:0;border-radius:'+rad+'"></div>'
   '<div class="meshsoft" style="position:absolute;left:'+str(l)+'px;right:'+str(r)+'px;top:49px;bottom:49px;box-shadow:inset 0 0 8px rgba(0,15,60,.4)"></div>'+extra)
# DMT: length 350 (x), width 190 (y). mount 110 inclined, spotting 240 flat at 70 high
L,Wd,Lm,Hz=350,190,112,70
ang=17
dmt=(f'<div style="{P}left:0;top:0;width:{L}px;height:{Wd}px">'
  # flat spotting part
  f'<div style="{P}left:{Lm}px;top:0;width:{L-Lm}px;height:{Wd}px;transform:translateZ({Hz}px)">'
    +('<div style="position:absolute;left:0;right:0;top:41px;bottom:41px;background:repeating-linear-gradient(90deg,#c9d0dc 0 2px,#5f6a80 2px 4px)"></div>''<div class="pad" style="position:absolute;left:0;right:0;top:0;height:41px;border-radius:0 6px 6px 0"></div>''<div class="pad" style="position:absolute;left:0;right:0;bottom:0;height:41px;border-radius:0 6px 6px 0"></div>''<div class="meshsoft" style="position:absolute;left:0;right:0;top:49px;bottom:49px;box-shadow:inset 0 0 6px rgba(0,15,60,.35);border-right:3px solid #e9edf5"></div>'+'<div class="redline" style="position:absolute;left:0;width:4px;top:49px;bottom:49px;background:#d81e3a"></div>'
             '<div style="position:absolute;left:96px;width:4px;top:49px;bottom:49px;background:#d81e3a;opacity:.85"></div>')+'</div>'
  # near side skirt of flat part
  f'<div style="{P}left:{Lm}px;top:{Wd}px;width:{L-Lm}px;height:{Hz}px;transform-origin:0 0;transform:translateZ({Hz}px) rotateX(-90deg);background:linear-gradient(180deg,#1b42bd 0 18px,#8a94a8 18px 21px,transparent 21px)"></div>'
  # legs
  +''.join(f'<div style="{P}left:{x}px;top:{Wd-14}px;width:6px;height:{Hz-18}px;transform-origin:0 0;transform:translateZ({Hz-18}px) rotateX(-90deg);background:linear-gradient(90deg,#6c768c,#dfe4ee,#6c768c)"></div>' for x in (150,230,320))+
  # mount inclined part: origin at its right edge
  f'<div style="{P}left:0;top:0;width:{Lm}px;height:{Wd}px;transform-origin:100% 50%;transform:translateZ({Hz}px) rotateY({-ang}deg)">'
    +bedface(l=14,r=0,rad='8px 0 0 8px',extra='<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,15,60,.22),rgba(0,15,60,0))"></div>')+'</div>'
  f'</div>')
mat=box(400,-50,250,290,30,"background:#2a5ae6;box-shadow:inset 0 0 0 1px rgba(255,255,255,.15)"+";background-image:linear-gradient(90deg,transparent 0 124px,rgba(0,15,60,.25) 124px 126px,transparent 126px)",side='#1a3fb0',front='#1739a6')
zone=f'<div style="{P}left:440px;top:10px;width:170px;height:170px;transform:translateZ(31px);border:4px solid #fff"></div>'
runup=box(-420,45,410,100,8,"background:#2a5ae6;background-image:repeating-linear-gradient(90deg,transparent 0 136px,rgba(0,15,60,.25) 136px 138px)",front='#1739a6')
shadow=f'<div style="{P}left:-10px;top:-10px;width:{L+20}px;height:{Wd+40}px;background:rgba(0,15,60,.35);filter:blur(18px);transform:translateZ(1px)"></div>'
floor=f'<div style="{P}left:-900px;top:-900px;width:2400px;height:2200px;background:#d6deef;background-image:radial-gradient(circle at 50% 50%,#eef2fb,#c7d2ea 70%)"></div>'
world=(f'<div style="position:absolute;inset:0;perspective:1100px;perspective-origin:50% 30%;overflow:hidden">'
  f'<div style="{P}left:50%;top:50%;width:0;height:0;transform:translate({TX},{TY}) scale({SC}) rotateX({RX}deg) rotateZ({RZ}deg) translate(-175px,-95px)">'
  +floor+shadow+runup+mat+zone+dmt+'</div></div>')
c=card(world,'Double mini trampoline','Double mini','3/4 view')
body=('<body style="margin:0"><div style="width:460px;box-sizing:border-box;padding:40px 50px;font-family:\'Inter Tight\';color:#000f3c;background:#e9eefb">'+c+'</div></body></html>')
open(paths.WORK+'dmt6.html','w').write(head+body)
