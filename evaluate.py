from testplate import *
def profiles():
    return dict(flat=np.full(n,5.),general=5+np.loadtxt(D/'all.csv')@W,target=5+np.loadtxt(D/'cold.csv')@W)
def calc(F,p,h,e):
    rise,d=column(p,h,e)
    lam=60*1.4e-7*(np.pi*np.arange(48)/d)**2
    a=d[:,0]*rise.mean(1)
    co=dct(rise,norm='ortho')**2*d/48
    k=np.arange(65)
    den=lam[:,None,:]+2j*np.pi*5*k[None,:,None]
    f=np.divide(lam[:,None,:],den,out=np.zeros_like(den),where=abs(den)>0)
    f[:,0,:]=1
    f[:,-1,:]=f[:,-1,:].real
    b=(co[:,None,:]*abs(f)**2).sum(2)
    total=F[:,:,0]**.5@a
    sec=(F*b).sum((1,2))
    return np.sqrt(sec*d.sum()/total**2-1),total
def evaluate(I,label,group=loads):
    F=abs(np.fft.rfft(I,axis=2)/128)**2; F[:,:,1:-1]*=2
    q=I[:,:32].mean((1,2))/I.mean((1,2))
    out=[]
    for h,e in group:
        for name,p in profiles().items():
            v,t=calc(F,p,h,e)
            if name=='flat':base=v;power=t;continue
            out.append(pd.DataFrame(dict(suite=label,field=np.arange(len(q)),h=h,real=e.real,imag=e.imag,plate=name,core=q,cold=q<=.9,flat=base,shaped=v,gain=100*(1-v/base),rise_change=100*(t/power-1))))
    return pd.concat(out)
if __name__=='__main__':
    data=[]
    for seed,N,analytic,name in [(71931,400,False,'new_modal'),(51325,200,True,'new_analytic')]:
        I=np.array(list(batch(seed,N,analytic)))
        data.append(evaluate(I,name))
        if not analytic:data.append(evaluate(I,'broad',list(product(*cases(True)[:2]))))
    a=pd.concat(data);a.to_csv(D/'evaluation.csv',index=False)
    print(a.groupby(['suite','cold','plate']).agg({'gain':['mean','size',lambda v:(v>0).mean()],'rise_change':'mean'}).round(3))
    print(a.groupby(['suite','plate']).gain.mean())
