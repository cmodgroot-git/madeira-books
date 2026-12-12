import cv2,numpy as np
src='/home/claude/madeira-books/books/16-golfe/art/b16p7.jpg'
im=cv2.imread(src).astype(np.float32); H,W=im.shape[:2]
crop=lambda pts:[(660+x/4,700+y/4) for x,y in pts]
poly=np.array(crop([(440,555),(460,470),(560,400),(735,195),(760,190),(880,255),(870,300),(600,470),(480,560)]),np.int32)
m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[poly],1); cv2.circle(m,(810,775),15,1,-1)
m[836:,:772]=0
m=cv2.GaussianBlur(m,(0,0),2.5)[...,None]
best=None
inside=m[...,0]>0.05; ring=(cv2.dilate(inside.astype(np.uint8),np.ones((15,15),np.uint8))>0)&~inside
for dy in range(-200,-30,6):
  for dx in range(-220,221,10):
    sh=np.roll(np.roll(im,dy,0),dx,1); d=((sh-im)**2).sum(2)
    g=sh.mean(2)[inside]
    e=d[ring].mean()+40*g.std()+20*max(0,im.mean(2)[ring].mean()-g.min()-25)
    if best is None or e<best[0]: best=(e,dy,dx)
_,dy,dx=best; print(best)
sh=np.roll(np.roll(im,dy,0),dx,1)
out=im*(1-m)+sh*m
# the ball down in the cup, right of the pole
o=out.astype(np.uint8); ball=o.copy(); bx,by,r=755,841,7
cv2.circle(ball,(bx,by),r,(236,240,242),-1,cv2.LINE_AA); cv2.ellipse(ball,(bx-2,by-2),(3,2),0,0,360,(250,252,252),-1,cv2.LINE_AA)
cv2.circle(ball,(bx,by),r,(60,55,50),1,cv2.LINE_AA)
for ddx,ddy in [(2,1),(-3,2),(1,-3),(4,-2)]: cv2.circle(ball,(bx+ddx,by+ddy),1,(200,205,210),-1)
vis=np.zeros((H,W),np.uint8); cv2.ellipse(vis,(743,842),(21,7),0,0,360,255,-1)
v=(cv2.GaussianBlur(vis.astype(np.float32),(0,0),0.8)/255)[...,None]
out=(o*(1-v)+ball*v).astype(np.uint8)
cv2.imwrite('b16p7.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,95])
cv2.imwrite('crop.png',cv2.resize(out[700:880,660:920],(1040,720),interpolation=cv2.INTER_CUBIC))
