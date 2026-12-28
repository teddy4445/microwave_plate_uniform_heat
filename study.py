"""Centred rotation and continuous heating on a radial spline."""
import os
for var in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[var]='1'
import numpy as np,pandas as pd
from scipy.interpolate import BSpline
from scipy.fft import dct,idct
from itertools import product
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'axes.labelweight':'bold','pdf.fonttype':42,'font.size':9,'axes.spines.right':False,'axes.spines.top':False})
root=Path(__file__).resolve().parent;D=root/'data';F=root/'fig'
K=2*np.pi*2.45e9/299792458
def cases(test):
    h,e,f=([11,16,21,26],[22+6j,39+11j,56+16j],[(.65,.1),(-.65,.1),(.3,-.4),(-.3,-.4),(.05,.48),(-.05,.48)]) if test else ([10,15,20,25],[18+5j,35+9j,52+14j],[(.55,0),(-.55,0),(.25,-.3),(-.25,-.3),(0,.4),(0,0)])
    return h,e,f
def points(n):
    u,t=np.meshgrid((np.arange(n)+.5)/n,(np.arange(2*n)+.5)*np.pi/n)
    return (np.sqrt(u)*np.cos(t)).ravel(),(np.sqrt(u)*np.sin(t)).ravel()
from modes import modal,OVENS
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
P=15
def spl(u):
    return BSpline(np.r_[[-1]*3,np.linspace(-1,1,P-2),[1]*3],np.eye(P),3)(2*np.minimum(u,1)-1)
def column(p,h,eps,m=48):
    d=(h+5-p[:,None])*.001;p=p[:,None]*.001
    nf=np.sqrt(eps);np_=np.sqrt(5+.04j)
    r=lambda a,b:(a-b)/(a+b)
    P=lambda n,z:np.exp(1j*K*n*z)
    s=r(np_,1)*P(np_,p)**2
    g=(r(nf,np_)+s)/(1+r(nf,np_)*s)
    A=(1+r(1,nf))/(1+r(1,nf)*g*P(nf,d)**2)
    z=d*((np.arange(m)+.5)/m)
    E=A*(P(nf,z)+g*P(nf,2*d-z))
    q=K*eps.imag*abs(E)**2
    z=60*1.4e-7*(np.pi*np.arange(m)/d)**2
    fac=np.divide(-np.expm1(-z),z,out=np.ones_like(z),where=z>0)
    v=idct(dct(q,norm='ortho')*fac,norm='ortho')
    return v,d
def moments(p,h,e,m=48):
    v,d=column(p,h,e,m)
    return (v*d).mean(1),(v*v*d).mean(1)
def cv(a,b,I,h):
    return np.sqrt(np.maximum(0,h*.001*I.shape[1]*(b@(I**2).T)/(a@I.T)**2-1))
def evolve(seed,fn,cap,gens=100,pop=72):
    rng=np.random.default_rng(seed);G=rng.uniform(-1.5,1.5,(pop,P));G[0]=0
    history=[];path=[]
    for it in range(gens+1):
        U=fn(G);v=np.minimum(U,cap).mean(1);order=v.argsort()
        path.append(G[order[0]].copy())
        history.append([it,v.min(),np.median(v)])
        if it==gens:return G[order[0]],U[order[0]],history,path
        def parent():
            t=rng.integers(0,pop,(pop-3,3))
            return G[t[np.arange(pop-3),v[t].argmin(1)]]
        a,b=parent(),parent()
        C=np.where(rng.random(a.shape)<.5,a,b)
        C+=(rng.random(C.shape)<.13)*rng.normal(0,.5-.4*it/gens,C.shape)
        G=np.vstack([G[order[:3]],np.clip(C,-1.5,1.5)])

loads=list(product([9.75,10.25],[(52+14j)*k for k in [.98,1.02]]))
