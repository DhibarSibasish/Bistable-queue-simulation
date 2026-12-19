"""Exact checks quoted in Section 6.1.
1. Cycle identity (11) and bias bound (13) on a system with eight servers; every term is computed by linear algebra.
2. GTH solver against a dense linear solver on a system with six servers."""
from common import *
s,lam,th,nu,de,ka,R=8,.75*8,1.,.2,.4,.5,45;b_=s+1;N=(R+1)*b_;Q=np.zeros((N,N))
for r in range(R+1):
  for n in range(b_):
    i=r*b_+n;mu=1-de*min(1,r/s/ka)
    if n<s:Q[i,i+1]+=lam
    elif r<R:Q[i,i+b_]+=lam
    if n:Q[i,i-1]+=n*mu
    if r:
      Q[i,i-b_]+=nu*r
      if n<s:Q[i,i-b_+1]+=th*r
q=np.array([i%b_+i//b_ for i in range(N)]);out=Q.sum(1);G=Q-np.diag(out)
M=G.T.copy();M[-1]=1;e=np.zeros(N);e[-1]=1;pi=np.linalg.solve(M,e);mu=pi@q
A=np.where(q<=6)[0];B=np.where(q>=15)[0]
def side(A,B):
    """augmented chain: state (x, left) ; cycle from entrance in A until re-entrance to A or entrance to B"""
    inA=np.zeros(N,bool);inA[A]=1;inB=np.zeros(N,bool);inB[B]=1
    # phase 0: inside A ; phase 1: outside A and B
    I0=np.where(inA)[0];I1=np.where(~inA&~inB)[0];P=Q/out[:,None]
    n0,n1=len(I0),len(I1);T=np.zeros((n0+n1,)*2);T[:n0,:n0]=P[np.ix_(I0,I0)];T[:n0,n0:]=P[np.ix_(I0,I1)];T[n0:,n0:]=P[np.ix_(I1,I1)]
    toA=np.zeros((n0+n1,n0));toA[n0:]=P[np.ix_(I1,I0)];toB=np.zeros((n0+n1,N));toB[:n0]=P[I0]*inB;toB[n0:]=P[I1]*inB
    F=np.linalg.inv(np.eye(n0+n1)-T);h=1/np.r_[out[I0],out[I1]];z=np.r_[q[I0],q[I1]]
    return I0,(F@toA)[:n0],(F@toB)[:n0],(F@h)[:n0],(F@(h*z))[:n0]
IA,KA,HA,tA,rA=side(A,B);IB,KB,HB,tB,rB=side(B,A)
pA=HA.sum(1);pB=HB.sum(1);GA=np.linalg.inv(np.eye(len(IA))-KA);GB=np.linalg.inv(np.eye(len(IB))-KB)
# alpha_A stationary: alpha_A -> exit law to B -> exit law to A
RA=GA@HA[:,IB];RB=GB@HB[:,IA];W=RA@RB
M=(W.T-np.eye(len(IA)));M[-1]=1;e=np.zeros(len(IA));e[-1]=1;al=np.linalg.solve(M,e);be=al@RA
mA=al@GA;mA/=mA.sum();mB=be@GB;mB/=mB.sum()
D=lambda m,t,p:(m@t)/(m@p)
val=(D(mA,rA,pA)+D(mB,rB,pB))/(D(mA,tA,pA)+D(mB,tB,pB));print(f'identity (11), 8 servers: stationary mean {mu:.15g}, right side {val:.15g}, relative difference {abs(val/mu-1):.1e}')
nu0=np.zeros(len(IA));nu0[np.where(q[IA]==6)[0][0]]=1;mn=nu0@GA;mn/=mn.sum()
QA=KA+np.outer(pA,al);E=np.unique(np.where(KA.sum(0)>0)[0]);S=0;X=np.eye(len(IA))
for j in range(200):
    S+=max(.5*abs(X[x]-X[y]).sum() for x in E for y in E);X=X@QA
print(f'bound (13), fixed restart state: switching probability {mn@pA:.3f}, total variation distance {.5*abs(mn-mA).sum():.3f}, bound {(mn@pA)*S:.3f}')

# dense solver for six servers with the truncation used by bin/exact
s,lam=6,.75;R=int(2.4*s)+20;b_=s+1;N=(R+1)*b_;Q=np.zeros((N,N))
for r in range(R+1):
  for n in range(b_):
    i=r*b_+n;m=1-de*min(1,r/s/ka)
    if n<s:Q[i,i+1]+=lam*s
    elif r<R:Q[i,i+b_]+=lam*s
    if n:Q[i,i-1]+=n*m
    if r:
      Q[i,i-b_]+=nu*r
      if n<s:Q[i,i-b_+1]+=th*r
M=(Q-np.diag(Q.sum(1))).T;M[-1]=1;e=np.zeros(N);e[-1]=1;pi=np.linalg.solve(M,e)
q=np.array([i%b_+i//b_ for i in range(N)]);v=exact(s,lam)['mean']
print(f'solver, 6 servers: dense {pi@q:.10g}, GTH {v:.10g}')
