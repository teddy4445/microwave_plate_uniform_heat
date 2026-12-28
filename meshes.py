from profile_core import *
from matplotlib.colors import TwoSlopeNorm
from matplotlib import cm
import struct
def coords(g,n=75,k=192):
    theta=np.linspace(0,2*np.pi,k+1)
    a,t=np.meshgrid(np.linspace(0,100,n+1),theta,indexing='ij')
    x=a*np.cos(t);y=a*np.sin(t)
    z=surface(g,x.ravel()/80,y.ravel()/80).reshape(x.shape)
    return x,y,z
def stl(g,path,offset=0):
    x,y,z=coords(g,100,240);z+=offset
    top=np.stack([x,y,z],axis=-1)[:,:-1].astype('f')
    top[0]=top[0,0];n=top.shape[1];base=top[-1].copy();base[:,2]=0
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([[top[0,0],top[1,i],top[1,j]],[base[i],base[j],top[-1,j]],[base[i],top[-1,j],top[-1,i]],[[0,0,0],base[j],base[i]]])
        for a in range(1,len(top)-1):
            faces.extend([[top[a,i],top[a+1,i],top[a+1,j]],[top[a,i],top[a+1,j],top[a,j]]])
    v=np.asarray(faces,float)
    _,idx=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
    ids=idx.reshape(-1,3)
    e=np.vstack([ids[:,[i,(i+1)%3]] for i in range(3)])
    assert len(np.unique(e,axis=0))==len(e) and len(np.unique(np.sort(e,axis=1),axis=0))==len(e)//2
    normals=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);vol=np.sum(v[:,0]*normals)/6
    assert abs(vol/np.pi/100**2-z[-1,0])<.003
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    with open(path,'wb') as f:
        f.write(bytes(80)+struct.pack('<I',len(v)))
        for a,b in zip(normals,v):f.write(struct.pack('<12fH',*a,*b.ravel(),0))
    return vol

for label,g in [('Core15',np.loadtxt(D/'cold.csv')),('Flat5',np.zeros(P))]:
    print(label,stl(g,root/'experiment'/'prototypes'/(label+'.stl')))
