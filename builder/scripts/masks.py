import numpy as np, json, sys
from collections import deque
d=np.load('work/meshc.npz'); V,F=d['V'],d['F']
ipc=json.load(open('work/ipc_refs.json'))
used=set(json.load(open(sys.argv[1])))
DX,DY=0.85,-0.8
def T(x,y): return (y*0.0254+DX, 370.205-x*0.0254+DY)
G=0.5
x0g,y0g=-8.0,-8.0
nx,ny=int((202-x0g)/G)+1,int((378-y0g)/G)+1
H=np.zeros((nx,ny),np.float32)
tv=V[F]  # (n,3,3)
mn=tv[:,:,:2].min(1); mx=tv[:,:,:2].max(1); zt=tv[:,:,2].max(1)
i0=np.floor((mn[:,0]-x0g)/G).astype(int); i1=np.floor((mx[:,0]-x0g)/G).astype(int)
j0=np.floor((mn[:,1]-y0g)/G).astype(int); j1=np.floor((mx[:,1]-y0g)/G).astype(int)
small=(i0==i1)&(j0==j1)
np.maximum.at(H,(i0[small],j0[small]),zt[small])
for k in np.where(~small)[0]:
    # rasterise by sampling barycentric grid
    a,b,c=tv[k]
    n=int(max(i1[k]-i0[k],j1[k]-j0[k]))*2+2
    u=np.linspace(0,1,n)
    U,W=np.meshgrid(u,u); m=U+W<=1
    P=a[None]+np.outer(U[m],b-a)+np.outer(W[m],c-a)
    ii=np.floor((P[:,0]-x0g)/G).astype(int); jj=np.floor((P[:,1]-y0g)/G).astype(int)
    np.maximum.at(H,(ii,jj),P[:,2])
np.save('work/H.npy',H)
masks={}
for k in used:
    if k not in ipc: continue
    P=np.array([T(x,y) for _,x,y,_ in ipc[k]['pins']])
    m=1.0
    bx0,by0=P.min(0)-m; bx1,by1=P.max(0)+m
    ci0,cj0=int((bx0-x0g)/G),int((by0-y0g)/G); ci1,cj1=int((bx1-x0g)/G),int((by1-y0g)/G)
    box=H[ci0:ci1+1,cj0:cj1+1]
    h0=float(box.max())
    span=float(np.hypot(*(P.max(0)-P.min(0))))
    sel=set()
    if h0>4:
        R=max(8.0,0.5*span+8.0)
        cx,cy=P.mean(0)
        q=deque()
        for i in range(ci0,ci1+1):
            for j in range(cj0,cj1+1):
                if H[i,j]>=0.5*h0: q.append((i,j)); sel.add((i,j))
        while q:
            i,j=q.popleft()
            for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
                a,b=i+di,j+dj
                if (a,b) in sel or not(0<=a<nx and 0<=b<ny): continue
                X=x0g+(a+.5)*G; Y=y0g+(b+.5)*G
                if np.hypot(X-cx,Y-cy)>R: continue
                if 0.5*h0<=H[a,b]<=h0*1.25+1: sel.add((a,b)); q.append((a,b))
    for i in range(ci0,ci1+1):
        for j in range(cj0,cj1+1): sel.add((i,j))
    A=np.array(sorted(sel)); a0=A.min(0); a1=A.max(0)
    w,h=a1-a0+1
    bits=np.zeros((w,h),np.uint8); bits[A[:,0]-a0[0],A[:,1]-a0[1]]=1
    import base64
    masks[k]=dict(i=int(a0[0]),j=int(a0[1]),w=int(w),h=int(h),b=base64.b64encode(np.packbits(bits.ravel())).decode(),z=round(h0,1))
json.dump(dict(G=G,x0=x0g,y0=y0g,masks=masks),open('work/masks.json','w'))
print(len(masks), sum(len(m['b']) for m in masks.values()))
