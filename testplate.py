from study import *
from scipy.optimize import minimize
n=128
u=(np.arange(n)+.5)/n
angles=np.arange(128)*np.pi/64
def batch(seed,N,analytic=False,freq=2450):
    rng=np.random.default_rng(seed)
    x=80*np.sqrt(u[:,None])*np.cos(angles)
    y=80*np.sqrt(u[:,None])*np.sin(angles)
    l,m,k=np.array(list(product(range(1,10),range(1,10),range(1,7)))).T
    for i in range(N):
        if analytic:
            a,b=rng.uniform(-.65,.65),rng.uniform(-.48,.48)
            while abs(a)+abs(b)>.95:a,b=rng.uniform(-.65,.65),rng.uniform(-.48,.48)
            yield (1+a*(2*u[:,None]-1)+b*np.cos(2*np.pi*u[:,None]))*(1+.32*x/80+.44*x*y/6400)
            continue
        W,H,D=rng.uniform([306,210,308],[398,251,470])
        A,B,C=rng.uniform([.05,.16,.32],[.14,.84,.72])
        if rng.random()<.5:A,B=B,A
        z=rng.uniform(26,38)
        f=149896.229*np.sqrt((l/W)**2+(m/D)**2+(k/H)**2)
        ix=np.argsort(abs(f-freq))[:12]
        w=(np.sin(np.pi*l*A)*np.sin(np.pi*m*B)*np.sin(np.pi*k*C)*np.sin(np.pi*k*z/H)/((f/freq)**2-1+.045j))[ix]
        v=abs((np.sin(np.pi*(.5+x[:,:,None]/W)*l[ix])*np.sin(np.pi*(.5+y[:,:,None]/D)*m[ix]))@w)**2
        yield .25+.75*v/v.mean()
def eligible(I):
    return I[:,:n//4].mean(1)/I.mean(1)<=.90
def basis(u):
    a,w=np.polynomial.legendre.leggauss(6)
    a=((a[:,None]+1)/2+np.arange(12))/12
    w=w[:,None]*(1-a**3)**2
    shift=np.sum(spl(a)*w[:,:,None],(0,1))/w.sum()
    return ((spl(u)-shift)*np.maximum(0,1-u**3)[:,None]**2).T
W=basis(u)
def objective(I):
    I=I[:,::2]*.5+I[:,1::2]*.5
    w=basis((np.arange(64)+.5)/64)
    a,b=moments(np.linspace(2,8,601),10,52+14j)
    def fn(g):
        z=np.clip(300+100*(g@w),0,599.999999)
        i=z.astype(int);f=z-i
        return cv(a[i]+f*(a[i+1]-a[i]),b[i]+f*(b[i+1]-b[i]),I,10)
    base=fn(np.zeros((1,P)))
    return lambda g:fn(g)/base
def run(seed):
    return evolve(seed,fit,np.inf)[-1]
def train():
    global fit
    I=np.array([v.mean(1) for v in batch(4391,192)])
    np.save(D/'training.npy',I)
    for name,ii in [('all',I),('cold',I[eligible(I)])]:
        fit=objective(ii)
        with ProcessPoolExecutor(5) as pool:
            paths=np.array(list(pool.map(run,range(100))))
        np.save(D/(name+'_paths.npy'),paths)
        def loss(g):return cv(*moments(5+g@W,10,52+14j),ii,10)
        base=loss(np.zeros(P))
        def fun(g):return (loss(g)/base).mean()
        g=min(paths[:,-1],key=fun)
        r=minimize(fun,g,method='L-BFGS-B',bounds=[(-1.5,1.5)]*P,options=dict(ftol=1.e-12))
        print(name,len(ii),100*(1-fun(g)),100*(1-r.fun),r.success,flush=True)
        np.savetxt(D/(name+'.csv'),r.x)
if __name__=='__main__':train()
