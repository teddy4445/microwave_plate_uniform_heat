"""Rebuild all simulated datasets, print meshes, figures and appendix checks."""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
                  MKL_NUM_THREADS='1', MPLBACKEND='Agg', PYTHONHASHSEED='0')

def run(*args):
    print('\n>>>', *args, flush=True)
    subprocess.run(args, check=True)

def script(name, *args):
    run(sys.executable, name + '.py', *args)

def check():
    import numpy as np
    import pandas as pd
    summary = pd.read_csv('data/summary.csv')
    target = summary.query("suite=='new_modal' and group=='cold' and plate=='target'").iloc[0]
    curve = pd.read_csv('data/figure4_steps.csv').set_index('generation')
    sweeps = pd.read_csv('data/sensitivity_summary.csv')
    refs = dict(T=60, rpm=5, freq=2450, depth=10, eps=1, alpha=1.4)
    if (target.fields, target.cases, target.wins) != (186,744,695):
        raise ValueError('Unexpected field or case counts')
    np.testing.assert_allclose(target['mean'],11.250,rtol=0,atol=.0005)
    np.testing.assert_allclose(curve.loc[[0,6,21],'mean'],[0,10.103,11.173],rtol=0,atol=.0005)
    for factor, value in refs.items():
        baseline = sweeps.loc[(sweeps.factor==factor)&np.isclose(sweeps.value,value),'mean'].item()
        np.testing.assert_allclose(baseline,target['mean'],atol=1e-8)
    for file in ['plan.pdf','microwave.png','rotation.pdf','curve.pdf','winner.pdf',
                 'change.pdf','placement.pdf','sensitivity.pdf','verification.pdf']:
        if (ROOT/'fig'/file).stat().st_size<1000:
            raise ValueError(file)
    print('All figures checked. Mean eligible gain = %.6f%%' % target['mean'])

def physical(folder):
    # Never write results into the raw submission directory.
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'experiment').mkdir()
        shutil.copy('trials.py',work)
        for name in ['allocation.csv','sites.csv','screening.csv']:
            shutil.copy(folder/name,work/'experiment')
        run(sys.executable,str(work/'trials.py'))
        dest = ROOT/'physical_results'
        dest.mkdir(exist_ok=True)
        for name in ['observations','contrasts','oven_effects','by_screen']:
            shutil.copy(work/'experiment'/(name+'.csv'),dest)
        with (dest/'contrasts.csv').open() as stream, (dest/'table1_rows.tex').open('w') as out:
            labels = dict(cv='Nonuniformity $U$',rise='Mean rise (K)',low='Minimum rise (K)',
                          high='Maximum rise (K)',energy_Wh='Energy (Wh)')
            for row in csv.DictReader(stream):
                a,b,d,l,h = [float(row[k]) for k in ['flat_mean','shaped_mean','estimate','low95','high95']]
                print(f"{labels[row['endpoint']]} & {a:.3f} & {b:.3f} & ${d:+.3f} [{l:.3f}, {h:.3f}]$"+r" \\",file=out)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render',action='store_true',help='Render the cutaway and CAD inset from source')
    parser.add_argument('--physical',type=Path,help='Only analyse separately supplied measurement files')
    parser.add_argument('--check',action='store_true',help='Check an existing run only')
    p=parser.parse_args()
    if p.physical:
        return physical(p.physical)
    if p.check:
        return check()
    for path in ['data','fig','experiment/prototypes']:
        Path(path).mkdir(parents=True,exist_ok=True)
    for name in ['testplate','evaluate','summary','evolution','placement','sensitivity',
                 'sensitivity_plot','rotation','change','diagrams','meshes']:
        script(name)
    if p.render:
        run('blender','-b','-t','4','--python-exit-code','1','-P','color_render.py')
        script('scene/render')
    else:
        for name in ['Core15_map.png','microwave.png']:
            shutil.copy(ROOT/'assets'/name,ROOT/'fig'/name)
    script('plateplot')
    script('verify')
    script('trials','test')
    check()

if __name__=='__main__':
    main()
