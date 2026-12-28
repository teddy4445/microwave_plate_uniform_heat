from study import *
a=pd.read_csv(D/'sensitivity.csv')
fig,axes=plt.subplots(2,3,figsize=(11.2,6.2),sharey=True,layout='constrained')
indices=np.random.default_rng(4711).integers(186,size=(10000,186))
rows=[]
for ax,(key,label,ref,ticks),letter in zip(axes.flat,[
 ('T','Heating time (s)',60,[30,45,60,75,90]),('rpm','Rotation rate (rpm)',5,[2.5,3.5,5,6.5,7.5]),('freq','Free-space wavelength (mm)',2450,[120,121,122,123,124,125]),
 ('depth','Nominal depth (mm)',10,[8,9,10,11,12]),('eps','Permittivity multiplier',1,[.8,.9,1,1.1,1.2]),('alpha',r'Diffusivity ($10^{-7}$ m²/s)',1.4,[1,1.2,1.4,1.6,1.8])],'abcdef'):
    v=a[a.factor==key].pivot(index='field',columns='value',values='gain')
    x=v.columns.values;y=v.mean().values
    lo,hi=np.percentile(v.values[indices].mean(1),[2.5,97.5],axis=0)
    r=np.argmin(abs(x-ref))
    X=299792.458/x if key=='freq' else x
    rows.extend(zip([key]*len(x),x,X,y,lo,hi))
    ax.axhline(0,color='#444444',lw=.9,ls=':')
    ax.grid(alpha=.2)
    ax.fill_between(X,lo,hi,color='black',alpha=.2)
    ax.plot(X,y,'o--',color='black',ms=4,mfc='black',lw=1.4)
    ax.scatter(X[r],y[r],c='#d7191c',s=65,edgecolors='white',linewidths=.7,zorder=8)
    ax.text(.03,.94,'('+letter+')',transform=ax.transAxes,va='top',weight='bold',fontsize=12)
    ax.set(xticks=ticks,ylim=(-16,18),yticks=np.arange(-15,16,5))
    ax.set_xlabel(label,fontsize=11);ax.tick_params(labelsize=10)
for ax in axes[:,0]:ax.set_ylabel('Improvement over flat (%)',fontsize=11)
pd.DataFrame(rows,columns=['factor','value','axis_value','mean','lower','upper']).to_csv(D/'sensitivity_summary.csv',index=False)
for ext in ['pdf','png']:fig.savefig(F/('sensitivity.'+ext),dpi=300,bbox_inches='tight')
