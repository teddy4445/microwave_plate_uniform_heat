"""Convert the study workbook to the three CSVs consumed by reproduce.py."""
import sys
from pathlib import Path
import openpyxl
from trials import generate,keys,cols,reduce_data,compare,np,pd
def run(path,dest):
    wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
    def table(n):
        rows=wb[n].iter_rows(min_row=4,values_only=True)
        return pd.DataFrame(rows,columns=next(rows))
    a=table('Trials')[keys+cols].copy()
    if not a[keys].equals(generate()):raise ValueError('Randomized IDs or order changed.')
    if not a.status.isin(['include','exclude']).all():raise ValueError('Resolve every trial decision before export.')
    inc=a[a.status=='include']
    s=table('Sites');s=s[s.trial.isin(inc.trial)].copy()
    r=table('Screen');z=table('Reference')
    for t in [s,z]:
        for k in 'local_mm area_mm2 mean_depth_mm initial_C final_C'.split():
            v=pd.to_numeric(t[k],errors='coerce')
            bad=~np.isfinite(v)
            if k.endswith(('mm','mm2')):bad|=v<=0
            if bad.any():raise ValueError(f'Check {k} for {t.loc[bad,"trial"].iloc[0]}')
            t[k]=v
        t['z_mm']=t.fraction*t.local_mm
        t['weight']=t.area_mm2*t.mean_depth_mm/2
        if (t.area_mm2>np.pi*80**2/12+.01).any():raise ValueError('Occupied area exceeds cell area.')
        if (t.groupby(['trial','ring','angle_deg'])[['area_mm2','mean_depth_mm']].nunique()>1).any().any():
            raise ValueError('Use the same cell area and mean depth for both probes in each cell.')
    for i,name in enumerate(r.reference_id):
        b=z[z.trial==name]
        if len(b)!=24 or b.site.nunique()!=24:raise ValueError(name)
        for key,v in [('centre_rise_K',b[b.ring==1]),('disk_rise_K',b)]:
            r.loc[i,key]=np.average(v.final_C-v.initial_C,weights=v.weight)
    if not (r.disk_rise_K>0).all() or r[['rpm','turns']].isna().any().any():
        raise ValueError('Check screening turn counts, speeds and disk means.')
    s=s['trial site x_mm y_mm z_mm weight initial_C final_C standing_C'.split()]
    report=compare(reduce_data(a,s))
    dest.mkdir(parents=True,exist_ok=False)
    for name,t in [('allocation',a),('sites',s),('screening',r.iloc[:,:8])]:
        t.to_csv(dest/(name+'.csv'),index=False)
    print('Complete pairs:',report.pairs.iloc[0], 'Output:',dest)
if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('Usage: python export_excel.py completed.xlsx NEW_DIRECTORY')
    run(Path(sys.argv[1]),Path(sys.argv[2]))
