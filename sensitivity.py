from evaluate import *
import study
target=profiles()['target']
ref=np.load(D/'modal.npy')
keep=eligible(ref)
def spectrum(freq):
    I=np.stack([m for i,m in enumerate(batch(71931,400,freq=freq)) if keep[i]])
    if freq==2450: assert np.allclose(I.mean(2),ref[keep])
    S=abs(np.fft.rfft(I,axis=2)/128)**2
    S[:,:,1:-1]*=2
    return S
def metric(S,p,h,e,T,rpm,alpha,freq):
    study.K=2*np.pi*freq*1e6/299792458
    rise,d=column(p,h,e)
    q=dct(rise,norm='ortho')
    rate=(np.pi*np.arange(48)/d)**2
    z=60*1.4e-7*rate
    q*=np.divide(z,-np.expm1(-z),out=np.ones_like(z),where=z>0)
    lam=T*alpha*rate[:,None,:]
    phase=2*np.pi*T*rpm/60*np.arange(65)[None,:,None]
    den=lam+1j*phase
    H=np.divide(np.exp(1j*phase)-np.exp(-lam),den,out=np.ones_like(den),where=abs(den)>0)
    H[:,-1,:]=H[:,-1,:].real
    b=((q*q*d/48)[:,None,:]*abs(H)**2).sum(2)
    a=q[:,0]*d[:,0]/np.sqrt(48)
    return np.sqrt((S*b).sum((1,2))*d.sum()/(np.sqrt(S[:,:,0])@a)**2-1)
def gains(S,T=60,rpm=5,alpha=1.4,freq=2450,depth=10,eps=1):
    scores=[]
    for h,e in loads:
        args=(depth+h-10,e*eps,T,rpm,alpha*1e-7,freq)
        scores.append(100*(1-metric(S,target,*args)/metric(S,target*0+5,*args)))
    return np.mean(scores,axis=0)
def freqrun(freq):
    return gains(spectrum(freq),freq=freq)
if __name__=='__main__':
    S=spectrum(2450)
    a=gains(S)
    refgain=pd.read_csv(D/'evaluation.csv').query('suite=="new_modal" and cold and plate=="target"').groupby('field').gain.mean()
    assert np.allclose(a,refgain,atol=1e-9)
    rows=[]
    with ProcessPoolExecutor(3) as pool:
        jobs={f:pool.submit(freqrun,f) for f in range(2400,2501,10) if f!=2450}
        for key,vals in [('T',range(30,91,5)),('rpm',np.linspace(2.5,7.5,11)),('depth',np.arange(8,12.1,.5)),('eps',np.linspace(.8,1.2,9)),('alpha',np.linspace(1,1.8,9)),('freq',range(2400,2501,10))]:
            for val in vals:
                v=(a if val==2450 else jobs[val].result()) if key=='freq' else gains(S,**{key:val})
                rows.extend((key,val,i,y) for i,y in zip(np.where(keep)[0],v))
            print(key,flush=True)
    df=pd.DataFrame(rows,columns=['factor','value','field','gain'])
    df.to_csv(D/'sensitivity.csv',index=False)
    print(df.groupby(['factor','value']).gain.mean().round(3).to_string())
