from testplate import *
from matplotlib.collections import PolyCollection
paths=np.load(D/'cold_paths.npy')
I=np.load(D/'training.npy');I=I[eligible(I)]
def loss(g):return cv(*moments(5+g@W,10,52+14j),I,10)
base=loss(np.zeros(P))
seed=np.argmin([(loss(g)/base).mean() for g in paths[:,-1]])
print('Winning run',seed)
x=np.linspace(-100,100,401)
Z=5+paths[seed,0:22:3]@basis((x/80)**2)
Z[0]=5
pd.DataFrame(Z.T,index=x,columns=range(0,22,3)).rename_axis('diameter_mm').to_csv(D/'profiles.csv')
a=pd.read_csv(D/'curve.csv')[:22].copy()
a.loc[0,['mean','se']]=0
a.to_csv(D/'figure4_steps.csv',index=False)
v=a['mean'].values;se=a.se.values
fig=plt.figure(figsize=(10,5.5))
ax=fig.add_axes([.105,.31,.81,.415])
ink='#142f45';blue='#2766af';red='#d45339'
ax.set(xlim=(0,21),ylim=(-.4,12),xticks=np.arange(0,22,3),yticks=np.arange(0,13,2))
ax.set_ylabel('Improvement over flat (%)',fontsize=12)
ax.set_xlabel('Search step',fontsize=12,labelpad=3)
ax.grid(axis='y',alpha=.2);ax.tick_params(labelsize=10)
ax.fill_between(a.generation,v-se,v+se,color='#bbbbbb',alpha=.95)
ax.plot(a.generation,v,lw=2.1,color='black',ls='--')
ax.errorbar(a.generation[::3],v[::3],yerr=se[::3],color='black',fmt='o',ms=8.5,capsize=3,mfc='black',clip_on=False)
for i,z in enumerate(Z):
    g=i*3; top=i%2==0
    cx=.105+.81*g/21
    cy=.775 if top else .038
    ax.vlines(g,v[g],12 if top else 0,color='#9baeba',lw=1,linestyles=':',zorder=0)
    b=fig.add_axes([cx-.087,cy,.174,.145])
    b.set(xlim=(-100,100),ylim=(3.8,6.65));b.axis('off')
    for side,color in [(1,red),(-1,blue)]:
        b.fill_between(x,5,z,where=side*(z-5)>=0,interpolate=True,color=color,alpha=.9)
    b.axhline(5,color=ink,lw=.7,ls=':')
    b.plot(x,z,color=ink,lw=1.15)
    b.text(.5,1.01 if top else -.02,'Step %d'%g,transform=b.transAxes,ha='center',va='bottom' if top else 'top',fontsize=11,weight='bold',color=ink)
for ext in ['pdf','png']:fig.savefig(F/('curve.'+ext),dpi=300,bbox_inches='tight',pad_inches=.06)
