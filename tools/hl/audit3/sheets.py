import sys, json, glob, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/claude/madeira-books/tools/hl'); import audit as A
AD='/home/claude/work/audit'; F=json.load(open(f'{AD}/flags.json')); D=json.load(open(f'{AD}/decisions.json'))
used=set()
for k,v in D.items():
    if isinstance(v,list): used|=set(v)
left=[i for i in range(len(F)) if i not in used]
svgs={}
for f in glob.glob(f'{A.DOC}/photos/*.js'):
    sid=os.path.basename(f).split('.')[0]; txt=open(f,encoding='utf8').read()
    for pm in A.RX_PAGE.finditer(txt): svgs[(pm.group(1),int(pm.group(2)))]=pm.group(3)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
def look(img,m):
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),0.9); t=img*(1-0.55*(1-a)[...,None]); t=t*(1-a[...,None])+np.clip(img*1.3+0.01,0,1)*a[...,None]
    ring=np.clip(cv2.dilate((a>0.5).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)-(a>0.5),0,1); t[ring>0]=(1,0.1,0.1); return t
tiles=[]
for k in left:
    r=F[k]; svg=svgs.get((r['sid'],r['page']))
    if svg is None: continue
    img=A.page_image(svg)
    if img is None: continue
    img=img.astype(np.float32)/255; d=np.load(f"{AD}/masks/{r['sid']}_{r['page']}__{r['i']}.npz"); om=d['old']; nm=d['new']
    ys,xs=np.nonzero(om|nm); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); cx,cy=(x0+x1)/2,(y0+y1)/2; w=max((x1-x0)*1.5,120); h=max((y1-y0)*1.5,90)
    s=max(w/4,h/3); w,h=4*s,3*s; X0=int(max(0,min(cx-w/2,1200-w))); Y0=int(max(0,min(cy-h/2,674-h))); X1=int(min(1200,X0+w)); Y1=int(min(674,Y0+h))
    pair=[]
    for m in (om,nm):
        t=look(img,m)[Y0:Y1,X0:X1]; pair.append(Image.fromarray((t*255).astype(np.uint8)).resize((280,210)))
    T=Image.new('RGB',(566,232),'white'); T.paste(pair[0],(0,22)); T.paste(pair[1],(286,22))
    ImageDraw.Draw(T).text((3,2),f"#{k} {r['sid']} p{r['page']+1} {r['keys']} {r['shape'][:18]}",font=font,fill=(0,0,0)); tiles.append(T)
per=18
for n in range(0,len(tiles),per):
    S=Image.new('RGB',(566*3,232*6),'white')
    for j,t in enumerate(tiles[n:n+per]): S.paste(t,((j%3)*566,(j//3)*232))
    S.save(f'/home/claude/work/audit3/sheet_{n//per:02d}.jpg',quality=80)
print(len(tiles))
