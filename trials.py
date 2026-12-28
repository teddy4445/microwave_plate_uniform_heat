"""Create a blank allocation or reduce separately acquired trial observations."""
from pathlib import Path
from itertools import product
import sys
import pandas as pd
import numpy as np
from scipy.stats import t
E=Path(__file__).resolve().parent/'experiment'
foods=['mash','rice','pasta','chicken','pizza','lasagna']
arms=['flat5','Core15']
keys=['trial','block','oven','food','rep','order','arm']
cols='rpm turns start_angle_deg offset_mm unit specimen batch operator mass_g start_C power_W duration_s delay_s energy_Wh plate_C image_id status reason'.split()
def generate():
    rng=np.random.default_rng(417)
    rows=[]
    blocks=list(product(range(1,6),foods,range(1,6)))
    rng.shuffle(blocks)
    for j,(o,f,r) in enumerate(blocks,1):
        for z,a in enumerate(rng.permutation(arms),1):
            rows.append([f'T{len(rows)+1:04}',f'B{j:03}',f'O{o}',f,r,z,a])
    return pd.DataFrame(rows,columns=keys)
def templates():
    frame=generate()
    frame.reindex(columns=keys+cols).to_csv(E/'allocation.csv',index=False,mode='x')
    pd.DataFrame(columns='trial site x_mm y_mm z_mm weight initial_C final_C'.split()).to_csv(E/'sites.csv',index=False,mode='x')
def reduce_data(a,s):
    if not a[keys].equals(generate()):raise ValueError('Allocation changed. Restore original order and IDs.')
    if not a.status.isin(['include','exclude']).all():raise ValueError('Resolve missing trial status.')
    if a.loc[a.status=='exclude','reason'].isna().any():raise ValueError('Exclusion without reason')
    a=a[a.status=='include'].copy()
    if not len(a) or a[cols[:-1]].isna().any().any() or a.specimen.duplicated().any():raise ValueError('Incomplete data or reused specimen')
    if (a[['mass_g','power_W','duration_s','energy_Wh']]<=0).any().any():raise ValueError('Nonpositive trial quantity')
    if not set(s.trial)<=set(generate().trial):raise ValueError('Unknown trial')
    s=s[s.trial.isin(a.trial)]
    if s.duplicated(['trial','site']).any() or set(a.trial)!=set(s.trial) or s['trial site x_mm y_mm z_mm weight initial_C final_C'.split()].isna().any().any():raise ValueError('Check site records')
    rows=[]
    for i,g in s.groupby('trial'):
        w=g.weight.to_numpy(); d=(g.final_C-g.initial_C).to_numpy()
        if len(w)!=24 or set(g.site)!=set(range(1,25)) or min(w)<=0 or not np.isfinite(w+d).all():raise ValueError(i)
        m=np.average(d,weights=w)
        if m<=0:raise ValueError('Nonpositive rise '+i)
        rows.append([i,m,np.sqrt(np.average((d-m)**2,weights=w))/m,d.min(),d.max()])
    return a.merge(pd.DataFrame(rows,columns=['trial','rise','cv','low','high']),on='trial')
def compare(a):
    rows=[]
    for arm,base in [('Core15','flat5')]:
        for metric in ['cv','rise','low','high','energy_Wh']:
            v=a.pivot(index=['oven','food','block'],columns='arm',values=metric).reindex(columns=arms)
            z=(v[arm]-v[base]).dropna()
            cells=z.groupby(level=[0,1]).mean()
            if len(cells)!=30:raise ValueError('Missing paired oven-food cell')
            y=cells.groupby(level=0).mean()
            half=t.ppf(.975,4)*y.std()/np.sqrt(5)
            means=v.dropna().groupby(level=[0,1]).mean().groupby(level=0).mean().mean()
            rows.append([arm,base,metric,len(z),means[base],means[arm],y.mean(),y.mean()-half,y.mean()+half,*y])
    return pd.DataFrame(rows,columns='arm reference endpoint pairs flat_mean shaped_mean estimate low95 high95 O1 O2 O3 O4 O5'.split())
if __name__=='__main__':
    if sys.argv[1:]==['init']:templates()
    elif sys.argv[1:]==['test']:
        a=generate();a[cols]=1;a['status']='include';a['specimen']=a.trial
        s=pd.DataFrame([[i,j,j,0,1,1,0,10+j] for i in a.trial for j in range(1,25)],columns='trial site x_mm y_mm z_mm weight initial_C final_C'.split())
        out=reduce_data(a,s)
        assert np.allclose(out.cv,np.std(np.arange(24))/22.5) and (compare(out).estimate==0).all()
        print('In-memory test passed')
    else:
        a=reduce_data(pd.read_csv(E/'allocation.csv'),pd.read_csv(E/'sites.csv'))
        a.to_csv(E/'observations.csv',index=False)
        compare(a).to_csv(E/'contrasts.csv',index=False)
    if sys.argv[1:]==[]:
        r=pd.read_csv(E/'screening.csv')
        if not (r.groupby('oven').size()==3).all() or set(r.oven)!=set(a.oven) or r.reference_id.duplicated().any() or not (r.disk_rise_K>0).all() or not np.isfinite(r.centre_rise_K).all():raise ValueError('Check independent reference disks')
        ratio=(r.centre_rise_K/r.disk_rise_K).groupby(r.oven).mean()
        scores=compare(a).set_index('endpoint')[list(ratio.index)].T
        scores['ratio']=ratio
        scores['eligible']=ratio<=.90
        scores.to_csv(E/'oven_effects.csv')
        scores.groupby('eligible').mean().to_csv(E/'by_screen.csv')
