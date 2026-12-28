from testplate import *
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from functools import lru_cache
I=np.load(D/'modal.npy')
keep=eligible(I)
assert keep.sum()==186
field=CubicSpline(u,I,axis=1)
g=np.loadtxt(D/'cold.csv')
@lru_cache(None)
def quad(N):
    a,w=np.polynomial.legendre.leggauss(N)
    return (a+1)/2,w/2
def geo(R,s,N):
    # Area and first moment on rings about the rotation axis.
    t,w=quad(N)
    r=(R-s)*np.sqrt(t);alpha=np.full_like(r,np.pi)
    mass=w*((R-s)/R)**2
    if s>1e-10:
        b=R-s+2*s*t
        phi=np.arccos(np.clip((b*b+s*s-R*R)/(2*b*s),-1,1))
        mass=np.r_[mass,w*4*s*b*phi/(np.pi*R*R)]
        r=np.r_[r,b];alpha=np.r_[alpha,phi]
    mass/=mass.sum()
    p=5+g@basis((r/80)**2)
    d=10+mass@p-p
    return r,mass,p,d,float(mass@(d*r*np.sinc(alpha/np.pi))/10)
def score(R,s,N,shaped):
    r,w,p,d,com=geo(R,s,N)
    if not shaped:p=np.full_like(r,5); d=p*0+10
    a,b=moments(p,10+w@p-5,52+14j)
    L=field((r/80)**2)
    return np.sqrt(.01*(L**2@(w*b))/(L@(w*a))**2-1)
def run(N):
    out=[]
    for R in [40,50,60]:
        for delta in range(0,81-R,2):
            s=brentq(lambda x:geo(R,x,N)[-1]-delta,0,R-1e-6) if delta else 0
            assert s+R<=80.0001 and abs(geo(R,s,N)[-1]-delta)<1e-6
            a=score(R,delta,N,False);b=score(R,s,N,True)
            out.append(pd.DataFrame(dict(radius=R,offset=delta,mask_shift=s,field=np.arange(len(I)),eligible=keep,flat=a,shaped=b,gain=100*(1-b/a))))
    return pd.concat(out,ignore_index=True)
if __name__=='__main__':
    a=run(192);b=run(96)
    a.to_csv(D/'placement.csv',index=False)
    print('max change',abs((a.gain-b.gain)[a.eligible].groupby([a.radius,a.offset]).mean()).max())
    fig,ax=plt.subplots(figsize=(8.2,4.6),layout='constrained')
    rows=[]
    rng=np.random.default_rng(2401)
    ids=rng.integers(186,size=(10000,186))
    for (R,z),c,m in zip(a[a.eligible].groupby('radius'),['#175eaa','#bd5127','#008475'],['o','D','^']):
        v=z.pivot(index='field',columns='offset',values='gain')
        x=v.columns.values;y=v.mean().values
        low,high=np.percentile(v.values[ids].mean(1),[2.5,97.5],axis=0)
        rows.extend(zip([R]*len(x),x,y,low,high))
        ax.fill_between(x,low,high,color=c,alpha=.13)
        ax.plot(x,y,marker=m,mfc='white',mew=1.5,ms=6.5,ls='--',lw=1.8,color=c,label=f'{2*R} mm')
    df=pd.DataFrame(rows,columns=['radius','offset','mean','low','high'])
    df.to_csv(D/'placement_summary.csv',index=False)
    print(df[df.offset%10==0].round(3))
    ax.axhline(0,ls=':',color='.24');ax.set(xlim=(-.4,40.4),xticks=np.arange(0,41,4),xlabel='Distance from food centre of mass to plate axis (mm)',ylabel='Improvement over flat (%)')
    ax.grid(alpha=.2);ax.legend(title='Food diameter',framealpha=1)
    for ext in ['pdf','png']:fig.savefig(F/('placement.'+ext),dpi=300,bbox_inches='tight')
