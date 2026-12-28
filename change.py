from study import *
m=np.load(D/'foodmaps.npz')
q=pd.read_csv(D/'foods.csv').query('output_W==600').set_index(['food','plate'])
fig,axs=plt.subplots(1,3,figsize=(9,3.94))
fig.subplots_adjust(left=.01,right=.99,top=.87,bottom=.275,wspace=.055)
rows=[];out={}
for ax,name in zip(axs,['Pizza slice','Soft pretzel','Potato cake']):
    def deviation(label):
        return np.abs(m[name+'_'+label]/q.loc[(name,label),'mean_rise_K']-1)
    d=100*(deviation('Flat')-deviation('Core15'))
    out[name]=d
    pos=100*np.nanmean(np.where(np.isfinite(d),d>0,np.nan))
    rows.append([name,pos,np.nanmin(d),np.nanmax(d),np.nanmean(d)])
    im=ax.imshow(d,origin='lower',extent=(-80,80,-80,80),cmap='coolwarm',vmin=-40,vmax=40,interpolation='bilinear',interpolation_stage='data')
    assert np.nanmax(abs(d))<=40
    ax.contour(m['x'],m['y'],np.isfinite(d).astype(float),levels=[.5],colors='#3d4146',linewidths=.55)
    ax.set(xlim=(-80,80),ylim=(-76,76),xticks=[],yticks=[])
    for sp in ax.spines.values():sp.set_visible(False)
    ax.set_title(name,weight='bold',fontsize=13)
    ax.text(.5,-.048,'%.1f%% of area closer to mean'%pos,transform=ax.transAxes,ha='center',fontsize=10,weight='bold')
fig.colorbar(im,cax=fig.add_axes([.15,.115,.70,.042]),orientation='horizontal',ticks=np.arange(-40,41,10),label='Reduction in relative temperature-rise deviation (percentage points)')
fig.text(.15,.182,'Further from mean',color='#284f9f',weight='bold')
fig.text(.85,.182,'Closer to mean',color='#ac292d',weight='bold',ha='right')
np.savez_compressed(D/'change.npz',**out)
pd.DataFrame(rows,columns=['food','area_pct','min_pp','max_pp','mean_pp']).to_csv(D/'change.csv',index=False)
for ext in ['pdf','png']:fig.savefig(F/('change.'+ext),dpi=340,bbox_inches='tight')
