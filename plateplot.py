from profile_core import *
from matplotlib.colors import TwoSlopeNorm
g=np.loadtxt(D/'cold.csv')
def export(fig,label):
    for ext in ['png','pdf']:fig.savefig(F/(label+'.'+ext),dpi=315,bbox_inches='tight')
x=np.linspace(-100,100,801)
z=surface(g,x/80,x*0)
fig=plt.figure(figsize=(8.1,6.2))
a=fig.add_axes([.03,.5,.425,.45],projection='3d')
r,t=np.meshgrid(np.linspace(0,100,161),np.linspace(0,np.pi*2,241))
Z=surface(g,r.ravel()/80,np.zeros(r.size)).reshape(r.shape)
norm=TwoSlopeNorm(5,vmin=4.4,vmax=6.4)
a.plot_surface(r*np.cos(t),r*np.sin(t),Z,cmap='coolwarm',norm=norm,rstride=2,cstride=1,linewidth=0,antialiased=True,rasterized=True)
a.view_init(30,-54);a.set_box_aspect([1,1,.38],zoom=.92)
a.set(xticks=[-100,0,100],yticks=[-100,0,100],zticks=[4.4,5,5.7,6.4],xlabel='x (mm)',ylabel='y (mm)')
a.tick_params(pad=0)
a=fig.add_axes([.565,.542,.32,.38])
im=a.pcolormesh(r*np.cos(t),r*np.sin(t),Z,cmap='coolwarm',norm=norm,shading='gouraud',rasterized=True)
a.set(aspect='equal',xticks=[-100,0,100],yticks=[-100,0,100],xlabel='x (mm)',ylabel='y (mm)')
fig.colorbar(im,cax=fig.add_axes([.91,.552,.015,.35]),label='Height (mm)',ticks=[4.4,5,5.7,6.4])
a=fig.add_axes([.078,.098,.37,.258])
from matplotlib.collections import PolyCollection
verts=[[(l,4.3),(l,v),(h,w),(h,4.3)] for l,h,v,w in zip(x,x[1:],z,z[1:])]
a.add_collection(PolyCollection(verts,facecolors=plt.cm.coolwarm(norm(.5*(z[:-1]+z[1:]))),edgecolors='face',lw=.25))
a.plot(x,z,color='#262a30',lw=1.35)
a.set(xlim=(-100,100),ylim=(4.3,6.5),xticks=[-100,-50,0,50,100],xlabel='Position (mm)',ylabel='Height (mm)')
a.grid(alpha=.25);a.axhline(5,color='k',ls=':',lw=.9)
a=fig.add_axes([.52,.06,.46,.342]);a.imshow(plt.imread(F/'Core15_map.png'));a.axis('off')
for x0,y0,title in [(.235,.96,'(a)  30° elevation'),(.726,.96,'(b)  Top view'),(.255,.393,'(c)  Diameter section'),(.75,.393,'(d)  CAD reconstruction')]:
    fig.text(x0,y0,title,ha='center',weight='bold',fontsize=11)
export(fig,'winner')
