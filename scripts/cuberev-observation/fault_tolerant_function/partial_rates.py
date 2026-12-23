"""Random partial boolean-letter functions: measured slope s of exact D_E against FC+1, R_dom and R_all (see the paper note).
Usage: partial_costs n M Emax count seed | partial_rates.py n h   (slope over the last h budgets)."""
import sys,numpy as np
from scipy.optimize import linprog
from collections import Counter
n=int(sys.argv[1]);h=int(sys.argv[2]);C=Counter();ex={}
def FC(X,f):
    b=0
    for i,x in enumerate(X):
        Y=[y for j,y in enumerate(X) if f[j]!=f[i]]
        b=max(b,-linprog(-np.ones(len(Y)),A_ub=[[(x^y)>>q&1 for y in Y] for q in range(n)],b_ub=np.ones(n)).fun)
    return b
def R(X,f,words):  # G_A from v in words(A)
    best=0;cl=sorted(set(f));M=len(X)
    for w in range(1<<n):
        # vars z_y ; per class A, rho_{v,y}, alpha_v
        cols=M;blocks=[]
        for a in cl:
            A=[j for j in range(M) if f[j]==a];V=words(X,f,a);blocks.append((A,V,cols));cols+=len(V)*(len(A)+1)
        U=[];u=[];Eq=[];e=[]
        for q in range(n):
            r=np.zeros(cols)
            for j in range(M): r[j]=(w^X[j])>>q&1
            U.append(r);u.append(1)
        for A,V,o in blocks:
            k=len(A)+1
            r=np.zeros(cols)
            for i in range(len(V)): r[o+i*k+k-1]=1
            Eq.append(r);e.append(1)
            for jj,j in enumerate(A):
                r=np.zeros(cols);r[j]=1
                for i in range(len(V)): r[o+i*k+jj]=-1
                U.append(r);u.append(0)
            for i,v in enumerate(V):
                for q in range(n):
                    r=np.zeros(cols)
                    for jj,j in enumerate(A): r[o+i*k+jj]=(v^X[j])>>q&1
                    r[o+i*k+k-1]=-1;U.append(r);u.append(0)
        c=np.zeros(cols);c[:M]=-1
        best=max(best,-linprog(c,A_ub=np.array(U),b_ub=u,A_eq=np.array(Eq),b_eq=e,method='highs').fun)
    return best
inn=lambda X,f,a:[X[j] for j in range(len(X)) if f[j]!=a]
allw=lambda X,f,a:[v for v in range(1<<n) if v not in [X[j] for j in range(len(X)) if f[j]==a]]
for l in sys.stdin:
    a=l.split();X=list(map(int,a[0].strip(',').split(',')));f=list(map(int,a[1].strip(',').split(',')));D=list(map(int,a[2:]))
    s=(D[-1]-D[-1-h])/h;t=(round(s,2),round(FC(X,f)+1,3),round(R(X,f,inn),3),round(R(X,f,allw),3))
    key=('s=FC+1' if abs(s-t[1])<1e-6 else 's>FC+1' if s>t[1] else 's<FC1!','s=Rdom' if abs(s-t[2])<1e-6 else 's<Rdom' if s<t[2] else 's>Rdom','s=Rall' if abs(s-t[3])<1e-6 else 's<Rall' if s<t[3] else 's>Rall!')
    C[key]+=1;ex.setdefault(key,(X,f,D,t))
assert not any('<FC' in k[0] or '>Rall' in k[2] for k in C)
for k,v in sorted(C.items()):print(v,*k,'example: words, values, D_E, (s, FC+1, R_dom, R_all) =',*ex[k])
