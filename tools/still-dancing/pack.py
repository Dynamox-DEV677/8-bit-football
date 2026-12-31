import sys,json; sys.path.insert(0,sys.argv[1])
from bvh import *
JN=['Hips','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase_end','RightUpLeg','RightLeg','RightFoot','RightToeBase_end','Spine','Spine1','Neck1','Head','Head_end','LeftArm','LeftForeArm','LeftHand','LeftHandIndex1_end','RightArm','RightForeArm','RightHand','RightHandIndex1_end']
PA=[-1,0,1,2,3,0,5,6,7,0,9,10,11,12,10,14,15,16,10,18,19,20]
CL=[('idle','05_12',1.0,8.8),('spin','05_11',.85,4.4),('spin','05_13',4.45,7.2),('leap','05_08',1.95,4.3),('leap','05_17',3.35,5.4),('lean','05_14',3.45,5.38),('lean','05_20',6.1,8.9),('bow','49_10',1.5,5.6)]
FPS=30; S=None; LEN=None; out=[]; meta=[]; off=0
for k,c,a,b in CL:
    J,D,dt=load(f'{sys.argv[2]}/0{c[:2]}/{c}.bvh'); D=D[1:]; f=1/dt; _,P,_=fk(J,D); ix={j['n']:i for i,j in enumerate(J)}; Q=np.stack([P[ix[n]] for n in JN],1)
    if S is None: S=.95/np.median(Q[:,0,1])
    floor=np.percentile(np.minimum(P[ix['LeftToeBase']][:,1],P[ix['RightToeBase']][:,1]),4)-.25; t=np.arange(a,b,1/FPS)*f; i0=np.clip(t.astype(int),0,len(Q)-2); w=(t-i0)[:,None,None]; q=Q[i0]*(1-w)+Q[i0+1]*w
    s=S if c[:2]=='05' else .95/np.median(Q[:60,0,1]); q=q.copy(); q[:,:,1]-=floor; q*=s
    if LEN is None: LEN=[0]+[float(np.median(np.linalg.norm(q[:,i]-q[:,PA[i]],axis=1))) for i in range(1,22)]
    r=q.copy()
    for i in range(1,22):
        d=q[:,i]-q[:,PA[i]]; r[:,i]=r[:,PA[i]]+d/np.linalg.norm(d,axis=1,keepdims=True)*LEN[i]
    d=r[0,1]-r[0,5]; th=np.arctan2(d[2],d[0]); C,Z=np.cos(th),np.sin(th); x,z=r[:,:,0]-r[0,0,0],r[:,:,2]-r[0,0,2]; r[:,:,0],r[:,:,2]=x*C+z*Z,-x*Z+z*C
    out.append(np.round(r*4000).astype('<i2')); meta.append(dict(k=k,f=len(r),o=off)); off+=len(r)*66; print(k,c,len(r),'root travel',np.round(np.ptp(r[:,0],0),2),'max',np.abs(r).max().round(2))
open(sys.argv[3]+'/dance.bin','wb').write(b''.join(o.tobytes() for o in out)); json.dump(dict(fps=FPS,scale=4000,parent=PA,len=[round(v,4) for v in LEN],clips=meta),open(sys.argv[3]+'/dance.json','w')); print(dict(zip(JN,np.round(LEN,3))))
