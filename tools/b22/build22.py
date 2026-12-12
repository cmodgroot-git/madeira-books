#!/usr/bin/env python3
"""Add book 22 (jogo, «O Jogo de Domingo») to docs/index.html.
Idempotent: each step checks whether it has already been applied.
  build18.py text media   # pages22, STORIES, GLOSS, NOT_SHOWN; pictures, regions, narration, clips, ACT
"""
import json,os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'..','..'))
DOC=os.path.join(ROOT,'docs'); HTML=os.path.join(DOC,'index.html')
WORK=os.environ.get('WORK','/home/claude/work/b22')
sys.path.insert(0,HERE)
ECHO={}
SID,TITLE,COVER='jogo','O Jogo de Domingo',3
def rd(): return open(HTML,encoding='utf8').read()
def wr(s): open(HTML,'w',encoding='utf8').write(s)
def once(s,old,new,mark):
    if mark in s: return s
    assert s.count(old)==1,(old[:60],s.count(old)); return s.replace(old,new)
def json_const(s,name):
    i=s.index(name+'=')+len(name)+1; d=json.JSONDecoder(); v,end=d.raw_decode(s,i); return v,i,end
def set_json_const(s,name,v):
    _,i,end=json_const(s,name); return s[:i]+json.dumps(v,ensure_ascii=False)+s[end:]
_QECHO={'Which word matches the picture?':'Which sentence reports these words?','Welches Wort passt zum Bild?':'Welcher Satz gibt diese Worte wieder?',
 'Które słowo pasuje do obrazka?':'Które zdanie przytacza te słowa?','Quel mot correspond à l’image ?':'Quelle phrase rapporte ces paroles ?',
 'Welk woord past bij de afbeelding?':'Welke zin geeft deze woorden weer?','¿Qué palabra corresponde a la imagen?':'¿Qué frase cuenta estas palabras?'}
def text(s):
    P=json.load(open(f'{HERE}/pages22.json',encoding='utf8'))
    i=s.index('const pages21b=['); j=s.index('\n];',i)+3
    s=once(s,s[i:j],s[i:j]+'\n\nconst pages22=[\n'+',\n'.join(json.dumps(p,ensure_ascii=False) for p in P)+'\n];','const pages22=[')
    i=s.index("{id:'casa3',"); j=s.index('\n',i)+1
    s=once(s,s[i:j],s[i:j]+"  {id:'jogo',title:'O Jogo de Domingo',cams:[],scenes:pages22.map(()=>()=>''),pages:pages22,cover:%d},\n"%COVER,"id:'jogo'")
    G,_,_=json_const(s,'const GLOSS'); G.update(json.load(open(f'{HERE}/gloss22.json',encoding='utf8'))); s=set_json_const(s,'const GLOSS',G)
    from hl_book22 import NOT_SHOWN as NS
    v,_,_=json_const(s,'const NOT_SHOWN'); v.update(NS); s=set_json_const(s,'const NOT_SHOWN',v)
    return s

# ---------------- media and data ----------------
import hashlib,subprocess,shutil
from PIL import Image
def h10(path): return hashlib.sha1(open(path,'rb').read()).hexdigest()[:10]
def hashed(tmp,dirn,ext):
    hp=h10(tmp); dst=os.path.join(DOC,dirn,f'{SID}.{hp}.{ext}')
    for f in os.listdir(os.path.join(DOC,dirn)):
        if f.startswith(SID+'.') and f!=os.path.basename(dst): os.remove(os.path.join(DOC,dirn,f))
    shutil.copy(tmp,dst); return f'{dirn}/{SID}.{hp}.{ext}'
ECOKEYS={i:' '.join(e['id'] for e in ECHO.get(f'{SID}:{i}',[])) for i in range(8)}
LIFE={int(k):v for k,v in json.load(open(f'{WORK}/life22.json')).items()} if os.path.exists(f'{WORK}/life22.json') else {}   # page -> animation layer (life17.py)
import math
# look-at beams (madeira-book-highlights, Step 4): page -> (key, eye, [(tx,ty,r)], day) in svg units
BEAMS={}
def gaze(gid,key,eye,targets,day=False):
    ex,ey=eye; parts=[]
    for j,(tx,ty,tr) in enumerate(targets):
        a=math.atan2(ty-ey,tx-ex); px,py=-math.sin(a),math.cos(a); w=tr*1.6
        cone=f'{ex:.1f},{ey:.1f} {tx+px*w:.1f},{ty+py*w:.1f} {tx-px*w:.1f},{ty-py*w:.1f}'
        parts.append(f'<linearGradient id="{gid}g{j}" gradientUnits="userSpaceOnUse" x1="{ex:.1f}" y1="{ey:.1f}" x2="{tx:.1f}" y2="{ty:.1f}">'
                     f'<stop offset="0" stop-color="#FFE2B8" stop-opacity=".05"/><stop offset="1" stop-color="#FFE2B8" stop-opacity=".55"/></linearGradient>'
                     f'<polygon class="gz-cone" points="{cone}" fill="url(#{gid}g{j})"/>'
                     f'<line class="gz-line" x1="{ex:.1f}" y1="{ey:.1f}" x2="{tx:.1f}" y2="{ty:.1f}"/>'
                     f'<circle class="gz-ring" cx="{tx:.1f}" cy="{ty:.1f}" r="{tr:.1f}"/>')
    parts.append(f'<circle class="gz-eye" cx="{ex:.1f}" cy="{ey:.1f}" r="2.2"/>')
    cls='gaze gz-day' if day else 'gaze'
    return "${o('"+key+"',`<g class=\""+cls+"\">"+"".join(parts)+"</g>`)}"
# pages with a second picture that takes over partway through the text (tools/reader/scenes.py does the reader side)
SCENE2={3:dict(img='b22p4b', start='Corre para as bancadas'), 6:dict(img='b22p7b', start='O Bruno conta')}
def scene_at(i):
    P=json.load(open(f'{HERE}/pages22.json',encoding='utf8')); plain=re.sub(r'\[([^|\]]+)\|[^\]]+\]',r'\1',P[i])
    return plain.index(SCENE2[i]['start'])
def regions(p,suffix,ph,masks,i,defs,groups):
    sx,sy=465.8/1600,260/898
    for j,(keys,m) in enumerate(masks):
        if i in BEAMS and keys==BEAMS[i][0] and not suffix: continue   # looking word: beam instead of region
        b64,(x0,y0,x1,y1),(bx0,by0,bx1,by1)=__import__('hlmask').mask_png(m)
        X,Y,Wd,Ht=x0*sx,y0*sy,(x1-x0)*sx,(y1-y0)*sy; mid=f'{p}m{suffix}{j}'
        defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}"><image href="data:image/png;base64,{b64}" x="{X:.1f}" y="{Y:.1f}" width="{Wd:.1f}" height="{Ht:.1f}" preserveAspectRatio="none"/></mask>')
        k=ECOKEYS[i] if keys=='eco' else keys
        groups.append("${o('"+k+"',`<use href=\"#"+ph+"\" mask=\"url(#"+mid+f")\"/><rect class=\"bb\" x=\"{bx0*sx:.1f}\" y=\"{by0*sy:.1f}\" width=\"{(bx1-bx0)*sx:.1f}\" height=\"{(by1-by0)*sy:.1f}\" fill=\"none\"/>`)}}")
def photos_js():
    sys.path.insert(0,HERE); import hlmask
    ents=[]
    for i in range(8):
        p=f'{SID}{i}'; defs=[]; groups=[]
        regions(p,'',f'{p}ph',hlmask.load(i),i,defs,groups)
        if i in BEAMS: groups.append(gaze(f'{p}gz',*BEAMS[i]))
        life=LIFE.get(i,'')
        if i in SCENE2:
            g2=[]; f2=f'{WORK}/hlcache/jogo_{i}b.pkl'
            if os.path.exists(f2): regions(p,'b',f'{p}ph2',__import__('pickle').load(open(f2,'rb')),i,defs,g2)
            at=scene_at(i); im2=SCENE2[i]['img']
            svg=(f'<defs>{"".join(defs)}</defs><image id="{p}ph" href="img/b22p{i+1}.jpg" x="0" y="0" width="465.8" height="260" preserveAspectRatio="none"/>'
                 f'<image class="ph2" id="{p}ph2" href="img/{im2}.jpg" x="0" y="0" width="465.8" height="260" preserveAspectRatio="none"/>'
                 f'<g class="sc1">{life}</g><rect class="dimmer" x="0" y="0" width="465.8" height="260" fill="#1B1512"/>'
                 '<g class="sc1">'+''.join(groups)+'</g><g class="sc2">'+''.join(g2)+'</g>'
                 f'<g class="scn" data-at="{at}"><circle class="d1" cx="227.4" cy="252.5" r="3.2"/><circle class="d2" cx="238.4" cy="252.5" r="3.2"/></g>')
        else:
            svg=f'<defs>{"".join(defs)}</defs><image id="{p}ph" href="img/b22p{i+1}.jpg" x="0" y="0" width="465.8" height="260" preserveAspectRatio="none"/>{life}<rect class="dimmer" x="0" y="0" width="465.8" height="260" fill="#1B1512"/>'+''.join(groups)
        ents.append(f"'{SID}:{i}':{{w:465.8,svg:()=>`{svg}`}}")
    js='__PHB(function(){return {'+',\n'.join(ents)+'}});\n'
    tmp=f'{WORK}/photos_{SID}.js'; open(tmp,'w',encoding='utf8').write(js); return hashed(tmp,'photos','js')
def media(s):
    M=f'{WORK}/masters'; T=f'{WORK}/build'; os.makedirs(T,exist_ok=True)
    thumbs=[]
    for n in range(1,9):
        im=Image.open(f'{M}/b22p{n}.jpg').convert('RGB'); pub=im.resize((1200,674),Image.LANCZOS); pub.save(f'{DOC}/img/b22p{n}.jpg',quality=86,optimize=True)
        thumbs.append(pub.resize((192,108),Image.LANCZOS))
    for i,sc in SCENE2.items():                       # second pictures
        if os.path.exists(f'{M}/{sc["img"]}.jpg'): Image.open(f'{M}/{sc["img"]}.jpg').convert('RGB').resize((1200,674),Image.LANCZOS).save(f'{DOC}/img/{sc["img"]}.jpg',quality=86,optimize=True)
    strip=Image.new('RGB',(192*8,108)); [strip.paste(t,(192*k,0)) for k,t in enumerate(thumbs)]; strip.save(f'{T}/strip.webp',quality=72,method=6)
    Image.open(f'{DOC}/img/b22p{COVER+1}.jpg').resize((720,404),Image.LANCZOS).save(f'{T}/cover.webp',quality=80,method=6)
    A=f'{WORK}/audio'; sil=f'{A}/clips/_sil3.mp3'
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t','0.3','-b:a','48k',sil],check=True)
    def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    L=[];off=[];end=[];t=0.0
    for n in range(1,9):
        f=f'{A}/out/b22p{n}.mp3'
        if n>1: L.append(f"file '{sil}'"); t+=dur(sil)
        L.append(f"file '{f}'"); off.append(round(t,2)); t+=dur(f); end.append(round(t,2))
    open(f'{T}/narr.txt','w').write('\n'.join(L))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{T}/narr.txt','-c','copy',f'{T}/narr.mp3'],check=True)
    narr=hashed(f'{T}/narr.mp3','audio/book','mp3'); strip=hashed(f'{T}/strip.webp','img/t/book','webp'); cover=hashed(f'{T}/cover.webp','img/c','webp')
    phf=photos_js()
    shutil.copy(f'{A}/clips/words.mp3',f'{DOC}/audio/words.mp3'); shutil.copy(f'{A}/clips/titles.mp3',f'{DOC}/audio/titles.mp3')
    # data
    s=re.sub(r"(COVER_IMG=\{.*?)(,jogo:'[^']*')?\};",lambda m:m.group(1)+f",jogo:'{cover}'"+'};',s,count=1)
    i=s.index('PHF=')+4; v,e=json.JSONDecoder().raw_decode(s,i); v[SID]=phf; s=s[:i]+json.dumps(v,ensure_ascii=False)+s[e:]
    i=s.index('const PACK=')+11; v,e=json.JSONDecoder().raw_decode(s,i); v['narr'][SID]={'src':narr,'off':off,'end':end}; v['thumbs'][SID]=strip; s=s[:i]+json.dumps(v,ensure_ascii=False,separators=(',',':'))+s[e:]
    N=json.load(open(f'{A}/narr22.json')); C=json.load(open(f'{A}/clips22.json'))
    for name,new in [('const NARR',N),('const WCLIP',C['WCLIP']),('const TCLIP',C['TCLIP']),('const TWORDS',C['TWORDS'])]:
        v,_,_=json_const(s,name); v.update(new); s=set_json_const(s,name,v)
    v,_,_=json_const(s,'const ACT'); v.update(json.load(open(f'{HERE}/act22.json'))); s=set_json_const(s,'const ACT',v)
    print('photos',phf,'narr',narr,'strip',strip,'cover',cover); return s

if __name__=='__main__':
    s=rd()
    for step in sys.argv[1:]: s=globals()[step](s)
    wr(s)
