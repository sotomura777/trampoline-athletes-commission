import paths
src=open(paths.INPUTS+'cards/'+'cards2.html').read()
head=src[:src.index('<body')]
parts=src.split('<div style="width:360px">')
tra_inner=parts[1][:parts[1].rindex('<div style="font-family:\'Barlow Condensed\';font-size:24px')]
def plate(disc):
    return ('<div style="position:absolute;left:34px;right:34px;bottom:34px;background:rgba(255,255,255,.95);border-radius:14px;padding:12px 16px;box-shadow:0 10px 24px -8px rgba(0,15,60,.35);display:flex;align-items:center;justify-content:space-between">'
 '<div><div style="font-family:\'Barlow Condensed\';font-size:26px;font-weight:700;line-height:1">Member name</div><div style="font-size:12px;color:#3b4570;margin-top:3px;font-weight:500">'+disc+'</div></div>'
 '<div style="display:flex;align-items:center;gap:8px;font-size:12px;font-weight:600;color:#3b4570"><svg width="22" height="15" viewBox="0 0 22 15"><rect width="9" height="15" fill="#046a38"/><rect x="9" width="13" height="15" fill="#da291c"/><circle cx="9" cy="7.5" r="3" fill="#ffe900"/></svg>POR</div></div>')
photo='<div style="position:absolute;left:20px;right:20px;top:20px;bottom:20px;overflow:hidden;border-radius:4px"><img src="duo.png" style="position:absolute;left:50%;bottom:-40px;width:330px;transform:translateX(-50%);filter:drop-shadow(0 8px 10px rgba(0,15,60,.35))"></div>'
def card(bg,disc,tag,cap):
    return ('<div style="width:360px"><div style="position:relative;height:430px;border-radius:34px;overflow:hidden;box-shadow:0 20px 40px -22px rgba(0,15,60,.45)">'
      +bg+photo+plate(disc)+'</div><div class="lab" style="margin-top:16px">'+tag+'</div><div style="font-family:\'Barlow Condensed\';font-size:24px;font-weight:700;margin-top:4px">'+cap+'</div></div>')
A='position:absolute;'
sh='box-shadow:inset 0 0 0 1px rgba(0,15,60,.12),inset 0 6px 14px -6px rgba(0,15,60,.35);'
# fabric rib for track
rib='background:repeating-linear-gradient(90deg,rgba(0,0,0,.06) 0 1px,transparent 1px 3px),repeating-linear-gradient(0deg,transparent 0 68px,rgba(90,0,20,.35) 68px 69px,rgba(255,255,255,.12) 69px 70px),radial-gradient(120% 80% at 50% 30%,#e02a45,#c4182f);'
white_c='<div style="'+A+'top:0;bottom:0;left:calc(50% - 3px);width:6px;background:#fbfbfd;box-shadow:0 0 0 .5px rgba(90,0,20,.25)"></div>'
edge=lambda side: '<div style="'+A+'top:0;bottom:0;'+side+':14px;width:2px;background:rgba(255,255,255,.75)"></div>'

# DMT A: narrow bed from above, pads wide on sides
dmtA=('<div class="pad" style="'+A+'inset:0"></div>'
 '<div class="tab" style="left:0;width:24px;top:0;height:100%"></div><div class="tab" style="right:0;width:24px;left:auto;top:0;height:100%"></div>'
 '<div class="meshsoft" style="'+A+'left:62px;right:62px;top:20px;bottom:20px;border-radius:3px;'+sh+'"></div>'
 # incline shading on mount zone
 '<div style="'+A+'left:62px;right:62px;top:20px;height:110px;background:linear-gradient(180deg,rgba(0,15,60,.28),rgba(0,15,60,0));border-radius:3px 3px 0 0"></div>'
 '<div class="redline" style="'+A+'left:62px;right:62px;top:130px;height:4px"></div>'
 '<div class="redline" style="'+A+'left:62px;right:62px;bottom:150px;height:4px"></div>'
 '<div class="redlineV" style="'+A+'top:134px;bottom:154px;left:calc(50% - 2px);width:4px;opacity:.9"></div>')
# DMT B: end of bed + landing mat with zone
dmtB=('<div class="pad" style="'+A+'inset:0;filter:saturate(1.05)"></div>'
 '<div style="'+A+'left:0;right:0;top:0;height:112px;background:#fff0"></div>'
 '<div class="meshsoft" style="'+A+'left:96px;right:96px;top:-10px;height:86px;border-radius:0 0 3px 3px;'+sh+'"></div>'
 '<div class="redline" style="'+A+'left:96px;right:96px;top:40px;height:4px"></div>'
 '<div style="'+A+'left:70px;right:70px;top:76px;height:16px;background:#1a45c4;border-radius:0 0 6px 6px;box-shadow:0 6px 12px -4px rgba(0,15,60,.5)"></div>'
 # mat seams
 '<div style="'+A+'left:0;right:0;top:128px;bottom:0;background-image:repeating-linear-gradient(90deg,transparent 0 119px,rgba(0,15,60,.22) 119px 120px);border-top:1px solid rgba(0,15,60,.25)"></div>'
 # zone rectangle
 '<div style="'+A+'left:44px;right:44px;top:150px;bottom:36px;border:3px solid #fff;border-radius:2px;box-shadow:0 0 0 1px rgba(0,15,60,.12)"></div>'
 '<div style="'+A+'left:44px;right:44px;top:250px;height:3px;background:#fff"></div>')
# TUM A: full track, blue safety mats at sides
tumA=('<div class="pad" style="'+A+'inset:0"></div>'
 '<div style="'+A+'left:20px;right:20px;top:0;bottom:0;'+rib+'box-shadow:inset 10px 0 12px -8px rgba(60,0,15,.5),inset -10px 0 12px -8px rgba(60,0,15,.5)">'
 +white_c+edge('left')+edge('right')+'</div>')
# TUM B: track end + landing mat at top
tumB=('<div class="pad" style="'+A+'inset:0"></div>'
 '<div style="'+A+'left:0;right:0;top:0;height:120px;background-image:repeating-linear-gradient(90deg,transparent 0 119px,rgba(0,15,60,.22) 119px 120px)"></div>'
 '<div style="'+A+'left:40px;right:40px;top:22px;height:80px;border:3px solid #fff;border-bottom:none;border-radius:2px 2px 0 0"></div>'
 '<div style="'+A+'left:52px;right:52px;top:120px;bottom:0;'+rib+'box-shadow:0 -6px 12px -4px rgba(0,15,60,.45),inset 10px 0 12px -8px rgba(60,0,15,.5),inset -10px 0 12px -8px rgba(60,0,15,.5)">'
 +white_c+edge('left')+edge('right')+'</div>'
 '<div style="'+A+'left:52px;right:52px;top:118px;height:6px;background:#fff"></div>')

tra='<div style="width:360px">'+tra_inner+'<div class="lab" style="margin-top:16px">Reference</div><div style="font-family:\'Barlow Condensed\';font-size:24px;font-weight:700;margin-top:4px">Trampoline · bed from above</div></div>'
cards=[tra,
 card(dmtA,'Double mini trampoline','DMT · option A','Narrow bed from above'),
 card(dmtB,'Double mini trampoline','DMT · option B','Bed end + landing mat'),
 card(tumA,'Tumbling','Tumbling · option A','Track from above'),
 card(tumB,'Tumbling','Tumbling · option B','Track ends on the landing mat')]
body=('<body style="margin:0"><div style="width:2100px;box-sizing:border-box;padding:48px 56px 56px;font-family:\'Inter Tight\';color:#000f3c;background:linear-gradient(180deg,#dbe4fb,#eef2fd)">'
 '<div class="lab">Member cards · same language as the trampoline card: real material, seen from above</div>'
 '<div style="display:flex;gap:36px;margin-top:22px">'+''.join(cards)+'</div></div></body></html>')
open(paths.WORK+'cards4.html','w').write(head+body)
print('ok')
