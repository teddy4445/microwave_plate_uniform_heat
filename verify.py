"""External benchmarks from Tang (2015) Table 3 and Zhou et al. (2023) Table 1."""
from study import *
water=[('Pure water',20,78.2,10.3,16.8),('Saline 0.5%',23,75.8,15.6,10.9),('Tap water',20,80,14,12.5),('Tap water',80,61.2,4,38),('Corn oil',25,2.5,.14,220),('Apple',22,57,12,12.3),('Potato',25,54,16,9)]
mode=[[2,4,9,5759.5],[6,7,7,5760.7],[4,3,9,5765.4],[6,5,8,5771.7],[7,9,5,5772.1],[5,2,9,5774.6],[7,8,6,5791.5],[8,3,8,5791.7],[0,7,8,5810.9],[4,8,7,5814.1],[3,4,9,5817.3],[9,0,8,5817.4],[9,8,5,5819.3],[1,7,8,5822.4],[9,5,7,5825.1],[6,0,9,5825.7],[9,1,8,5836.2],[5,9,6,5837.5],[8,6,7,5839.7],[6,1,9,5844.5]]
def verify():
    a=pd.DataFrame(water,columns='sample temp real loss published'.split())
    a['model']=1000/(2*K*np.sqrt(a.real+1j*a.loss).apply(complex).to_numpy().imag)
    b=pd.DataFrame(mode,columns='l m n published'.split())
    b['model']=299792458/2e6*np.linalg.norm(b[['l','m','n']].values/[.410,.320,.250],axis=1)
    for df,name in [(a,'penetration'),(b,'modes')]:
        df['relative_pct']=100*(df.model/df.published-1)
        print(df.round(5).to_string(index=False));print('MAPE,max',df.relative_pct.abs().mean(),df.relative_pct.abs().max())
        df.to_csv(D/(name+'.csv'),index=False)
    z=(np.arange(96)+.5)/96
    q=1+.5*np.cos(np.pi*z)
    exactT=1+.5*np.exp(-1.4e-7*60*(np.pi/.016)**2)*np.cos(np.pi*z)
    print('thermal',abs(diffuse(q,.016,60)-exactT).max())
    f,ax=plt.subplots(1,3,figsize=(9.7,2.95),layout='constrained')
    for j,(df,unit,title) in enumerate([(a,'mm','(a) Power depth'),(b,'MHz','(b) Cavity modes')]):
        lo=df.published.min();hi=df.published.max()
        ax[j].plot([lo,hi],[lo,hi],'--',color='.35')
        ax[j].scatter(df.published,df.model,s=22,edgecolor='#164a70',facecolor='none')
        ax[j].set(title=title,xlabel='Published ('+unit+')',ylabel='Calculated ('+unit+')')
        if not j:ax[j].set(xscale='log',yscale='log')
    ax[2].plot(z,q,'k--',label='Initial');ax[2].plot(z,exactT,color='#164a70',label='Exact, 60 s')
    ax[2].plot(z[::10],diffuse(q,.016,60)[::10],'o',mfc='none',mec='k',label='Solver')
    ax[2].set(title='(c) Heat diffusion',xlabel='Fractional depth',ylabel='Relative rise')
    ax[2].legend(fontsize=7,frameon=False)
    for a in ax:a.grid(alpha=.28)
    f.savefig(F/'verification.pdf',bbox_inches='tight')
def diffuse(q,d,t):
    return idct(dct(q,norm='ortho')*np.exp(-1.4e-7*t*(np.pi*np.arange(len(q))/d)**2),norm='ortho')
if __name__=='__main__':verify()
