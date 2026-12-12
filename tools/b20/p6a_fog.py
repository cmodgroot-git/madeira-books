import cv2,numpy as np
im=cv2.imread('/home/claude/madeira-books/books/20-nevoeiro/art/b20p6.jpg').astype(np.float32)
H,W=im.shape[:2]
# fog colour/texture: sample the painted fog
fogc=np.median(im[120:330,380:820].reshape(-1,3),0); print(fogc)
rng=np.random.default_rng(3)
def noise(sc):
    n=rng.random((H//sc+2,W//sc+2)).astype(np.float32); return cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)
n=0.5*noise(160)+0.3*noise(60)+0.2*noise(20); n=(n-n.min())/(n.max()-n.min())
fog=fogc[None,None,:]*(0.93+0.10*n[...,None])
# keep paper grain: high-pass of original greyscale, softened
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); hp=g-cv2.GaussianBlur(g,(0,0),3)
fog=fog+0.15*hp[...,None]
# alpha: everything right of the group, soft edge, keeps the foreground grass and bikes
a=np.zeros((H,W),np.float32)
poly=np.array([(860,0),(1600,0),(1600,898),(1330,898),(1180,820),(1040,760),(1015,640),(960,520),(890,470),(905,300)],np.int32)
cv2.fillPoly(a,[poly],1); a=cv2.GaussianBlur(a,(0,0),45)
a=np.clip(a*1.7,0,1)*(0.96+0.04*n)
# keep bikes + Rui's hand crisp
keep=np.zeros((H,W),np.uint8); cv2.fillPoly(keep,[np.array([(700,515),(1020,515),(1025,830),(700,830)],np.int32)],1)
cv2.fillPoly(keep,[np.array([(800,255),(890,255),(890,310),(800,310)],np.int32)],1)
k=cv2.GaussianBlur(keep.astype(np.float32),(0,0),6)
# bikes: only keep dark strokes (frames) from original
dark=(g<110).astype(np.float32); dark=cv2.GaussianBlur(dark,(0,0),1.2)
a=a*(1-np.clip(k*dark*1.3,0,1)); a=a*(1-cv2.GaussianBlur((keep[:,:]*(np.arange(W)[None,:]<900)).astype(np.float32),(0,0),4)*0)
out=im*(1-a[...,None])+fog*a[...,None]
cv2.imwrite('b20p6a.jpg',out.clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94])
