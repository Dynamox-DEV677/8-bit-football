import sys,glob,os,numpy as np
def load(p):
    L=open(p).read().split('\n'); J=[];st=[];i=0;ch=0
    while L[i].strip()!='MOTION':
        t=L[i].split(); i+=1
        if not t: continue
        if t[0] in('ROOT','JOINT'): J.append(dict(n=t[1],p=st[-1] if st else -1,o=None,c=None,ci=0)); cur=len(J)-1
        elif t[0]=='End': J.append(dict(n=J[st[-1]]['n']+'_end',p=st[-1],o=None,c=[],ci=0)); cur=len(J)-1
        elif t[0]=='{': st.append(cur)
        elif t[0]=='}': st.pop()
        elif t[0]=='OFFSET': J[st[-1]]['o']=np.array(list(map(float,t[1:4])))
        elif t[0]=='CHANNELS': J[st[-1]]['c']=t[2:]; J[st[-1]]['ci']=ch; ch+=int(t[1])
    n=int(L[i+1].split()[1]); dt=float(L[i+2].split()[2]); D=np.array([list(map(float,l.split())) for l in L[i+3:i+3+n]]); return J,D,dt
def rot(ax,a):
    a=np.radians(a);c,s=np.cos(a),np.sin(a);M=np.zeros((len(a),3,3));k='XYZ'.index(ax);u,v=(k+1)%3,(k+2)%3;M[:,k,k]=1;M[:,u,u]=c;M[:,v,v]=c;M[:,u,v]=-s;M[:,v,u]=s;return M
def fk(J,D):
    n=len(D);R=[];P=[];Lr=[]
    for j in J:
        r=np.tile(np.eye(3),(n,1,1));t=np.tile(j['o'],(n,1))
        for k,c in enumerate(j['c'] or []):
            v=D[:,j['ci']+k]
            if c.endswith('position'): t[:,'XYZ'.index(c[0])]=v if j['p']<0 else t[:,'XYZ'.index(c[0])]*0+v
            else: r=r@rot(c[0],v)
        Lr.append(r)
        if j['p']<0: R.append(r);P.append(t)
        else: q=j['p'];R.append(R[q]@r);P.append(P[q]+np.einsum('nij,nj->ni',R[q],t))
    return np.array(R),np.array(P),np.array(Lr)
if __name__=='__main__':
    for p in sorted(glob.glob(sys.argv[1]+'/*/*.bvh')):
        J,D,dt=load(p); D=D[1::4]; R,P,_=fk(J,D); f=1/(dt*4); ix={j['n']:i for i,j in enumerate(J)}
        l,r=P[ix['LeftUpLeg']],P[ix['RightUpLeg']]; d=l-r; yaw=np.unwrap(np.arctan2(d[:,2],d[:,0])); hip=P[0][:,1]; w=int(f*2); feet=np.minimum(P[ix['LeftToeBase']][:,1],P[ix['RightToeBase']][:,1]); air=feet-np.percentile(feet,5)
        sp=[(abs(yaw[min(i+w,len(yaw)-1)]-yaw[i])/6.283,i/f) for i in range(0,len(yaw),6)]; m=max(sp); hf=np.maximum(P[ix['LeftFoot']][:,1],P[ix['RightFoot']][:,1])/np.median(hip)
        print(os.path.basename(p)[:5],f'{len(D)/f:5.1f}s spin {m[0]:.1f} turns@{m[1]:.1f}s  jump {air.max()/np.median(hip):.2f}@{air.argmax()/f:.1f}s  foot-high {hf.max():.2f}@{hf.argmax()/f:.1f}s')
    print([j['n'] for j in J]); print('hip',np.median(hip),'fps',1/dt)
