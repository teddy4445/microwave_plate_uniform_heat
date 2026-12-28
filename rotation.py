from profile_core import *
from scipy.ndimage import map_coordinates
# Fourier response to the continuously moving incident field, for an integer number of revolutions.
def response(I,d,rise,turns):
    m=rise.shape[1]
    lam=60*1.4e-7*(np.pi*np.arange(m)/d)**2
    H=np.divide(-np.expm1(-lam),lam,out=np.ones_like(lam),where=lam!=0)
    k=np.arange(I.shape[1]//2+1)
    den=lam[:,None,:]+2j*np.pi*turns*k[None,:,None]
    f=np.divide(lam[:,None,:],den,out=np.zeros_like(den),where=abs(den)>0)
    f[:,0,:]=1
    # rise already includes the zero-frequency diffusion multiplier H
    C=np.fft.rfft(I,axis=1)[:,:,None]*f*dct(rise,norm='ortho')[:,None,:]
    return idct(np.fft.irfft(C,axis=1),norm='ortho')
g=np.loadtxt(D/'cold.csv')
def metric(T,d):
    w=d[:,None,:]
    mean=(T*w).mean()/w.mean()
    return mean,np.sqrt(((T-mean)**2*w).mean()/w.mean())/mean
def foods():
    s=np.arange(-80,80,.3125)+.15625
    x,y=np.meshgrid(s,s);r=np.hypot(x,y)
    angle=.45;R=113;apex=2*R*np.sin(angle)/(3*angle)
    from scipy.spatial import cKDTree
    t=np.arange(4096)*2*np.pi/4096
    line=np.c_[22*(np.sin(t)+2*np.sin(2*t)),22*(np.cos(t)-2*np.cos(2*t))]
    pretzel=cKDTree(line).query(np.stack([x,y],axis=-1))[0]<=9
    masks=[('Pizza slice',(np.hypot(x,y-apex)<R)&(np.abs(x)<np.tan(angle)*(apex-y))),
           ('Soft pretzel',pretzel),('Potato cake',r<65)]
    nr=513;nt=128
    rad=np.linspace(0,1,nr);th=np.arange(nt)*2*np.pi/nt
    X,Y=rad[:,None]*np.cos(th),rad[:,None]*np.sin(th)
    v=modal(X.ravel(),Y.ravel(),OVENS[2],True,0).reshape(nr,nt)
    vp=modal(*points(128),OVENS[2],True,0)
    I=.25+.75*v/vp.mean()
    maps={};rows=[]
    for name,mask in masks:
        assert r[mask].max()<=80 and abs(y[mask].mean())<.1
        coords=np.array([r[mask]/80*(nr-1),np.arctan2(y[mask],x[mask])%(2*np.pi)*nt/(2*np.pi)])
        for label,c in [('Flat',g*0),('Core15',g)]:
            p=surface(c,rad,rad*0)
            h=10+surface(c,x[mask]/80,y[mask]/80).mean()-5
            rise,d=column(p,h,52+14j)
            z=response(I,d,rise,5)*60*.2*600/(np.pi*.08**2*3.6e6)
            T=np.stack([map_coordinates(z[:,:,k],coords,order=1,mode='grid-wrap') for k in range(48)],axis=1)
            w=(h+5-surface(c,x[mask]/80,y[mask]/80))[:,None]
            mean=(T*w).mean()/w.mean()
            cv=np.sqrt(((T-mean)**2*w).mean()/w.mean())/mean
            mid=T[:,23:25].mean(1)
            out=np.full_like(x,np.nan);out[mask]=mid;maps[name+'_'+label]=out
            rows.append([name,label,600,mean,cv,mid.min(),mid.max(),y[mask].mean()])
    df=pd.DataFrame(rows,columns='food plate output_W mean_rise_K cv mid_min_K mid_max_K centroid_y_mm'.split())
    df.to_csv(D/'foods.csv',index=False);np.savez_compressed(D/'foodmaps.npz',x=x,y=y,**maps)
    print(df.to_string(index=False),flush=True)
if __name__=='__main__':foods()
