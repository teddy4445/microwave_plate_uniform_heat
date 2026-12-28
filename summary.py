from evaluate import *
from scipy.special import ndtr
a=pd.read_csv(D/'evaluation.csv')
rows=[]
for suite,x in a.groupby('suite'):
    for group,z in [('all',x),('cold',x[x.cold]),('other',x[~x.cold])]:
        table=z.groupby(['field','plate']).gain.mean().unstack()
        q=z.groupby('field').core.first()
        table['screen']=table.target*(q<=.90)
        table['noisy']=table.target*ndtr((.9-q)/.05)
        rng=np.random.default_rng(737)
        b=table.values[rng.integers(len(table),size=(10000,len(table)))].mean(1)
        for k,col in enumerate(table):
            vals=z[z.plate==col]
            rows.append([suite,group,col,len(table),table[col].mean(),*np.percentile(b[:,k],[2.5,97.5]),len(vals),sum(vals.gain>0),vals.rise_change.mean()])
s=pd.DataFrame(rows,columns='suite group plate fields mean lo hi cases wins rise_pct'.split())
s.to_csv(D/'summary.csv',index=False)
print(s.query('suite=="new_modal" or (suite=="new_analytic" and group=="cold")').round(3).to_string(index=False))
I=np.array([v.mean(1) for v in batch(71931,400)])
np.save(D/'modal.npy',I)
ii=I[eligible(I)]
paths=np.load(D/'cold_paths.npy')
def track(h,e):
    a,b=moments(np.linspace(2,8,601),h,e)
    base=cv(np.full((1,n),a[300]),np.full((1,n),b[300]),ii,h)
    z=np.clip(300+100*(paths.reshape(-1,P)@W),0,599.999999)
    i=z.astype(int);f=z-i
    return (100*(1-cv(a[i]+f*(a[i+1]-a[i]),b[i]+f*(b[i+1]-b[i]),ii,h)/base)).mean(1).reshape(100,101)
z=np.mean([track(h,e) for h,e in loads],axis=0)
pd.DataFrame(dict(generation=range(101),mean=z.mean(0),se=z.std(0,ddof=1)/10)).to_csv(D/'curve.csv',index=False)
print(z.mean(0)[[0,50,100]],z.std(0,ddof=1)[-1]/10)
