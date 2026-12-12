import cv2,numpy as np
src='/home/claude/madeira-books/books/22-jogo/art/b22p4b.jpg'
im=cv2.imread(src).astype(np.float32)
cx,cy,r=121,538,29
H,W=im.shape[:2]
ball=im[cy-r-2:cy+r+3, cx-r-2:cx+r+3].copy()
ba=np.zeros(ball.shape[:2],np.float32); cv2.circle(ba,(r+2,r+2),r,1,-1,cv2.LINE_AA)
# 1) clean: feathered copy from one net-repeat to the left
best=None
for dx in range(-80,-40):
    a=im[cy-r-12:cy+r+13, cx-r-12+dx:cx+r+13+dx]; b=im[cy-r-12:cy+r+13, cx-r-12:cx+r+13]
    ring=np.ones(a.shape[:2],np.float32); cv2.circle(ring,(r+12,r+12),r+4,0,-1)
    e=((a-b)**2).sum(2)[ring>0].mean()
    if best is None or e<best[0]: best=(e,dx)
dx=best[1]; print('dx',dx)
m=np.zeros((H,W),np.float32); cv2.circle(m,(cx,cy),r+6,1,-1); cv2.ellipse(m,(cx,cy+r),(r+6,7),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),2.5)
sh=np.roll(im,-dx,axis=1)
clean=im*(1-m[...,None])+sh*m[...,None]
# 2) net mask from clean background
g=cv2.cvtColor(clean.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((7,7),np.uint8)).astype(np.float32)
net=np.clip((th-6)/16,0,1)
# 3) place ball inside the net, resting on the goal floor
s=0.8; nb=cv2.resize(ball,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); na=cv2.resize(ba,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
h,w=na.shape; rr=r*s; nx,ny=152,int(553-rr)
y0,x0=ny-h//2,nx-w//2
out=clean.copy()
shad=np.zeros((H,W),np.float32); cv2.ellipse(shad,(nx+2,ny+int(rr)-1),(int(rr*1.05),4),0,0,360,1,-1); shad=cv2.GaussianBlur(shad,(0,0),2.5)
out*=1-0.4*shad[...,None]
nb=nb*0.93  # a touch darker: deeper in the goal, in net shade
roi=out[y0:y0+h,x0:x0+w]; a=na[...,None]
comp=roi*(1-a)+nb*a
n=net[y0:y0+h,x0:x0+w][...,None]*a*0.9
comp=comp*(1-n)+np.array([150,172,188],np.float32)*n
out[y0:y0+h,x0:x0+w]=comp
out=out.clip(0,255).astype(np.uint8)
cv2.imwrite('b22p4b_fixed.png',out)
cv2.imwrite('crop.png',cv2.resize(out[430:600,40:240],(800,680),interpolation=cv2.INTER_CUBIC))
