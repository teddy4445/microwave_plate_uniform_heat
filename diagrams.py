from study import *
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
def save(fig,name):
    for ext in ('pdf','png'):fig.savefig(F/(name+'.'+ext),dpi=340,bbox_inches='tight',pad_inches=.04)
from matplotlib.patches import Ellipse,Arc,Rectangle
fig,ax=plt.subplots(figsize=(10.6,6.25))
ax.set(xlim=(-1,101),ylim=(0,60),aspect='equal');ax.axis('off')
ink='black';hot='#d85635';cool='#2876b3'
palette=['#176ca6','#bb4c20','#137d72','#704aa0','#186a98','#197a55']
def txt(x,y,s,size=12,b=False,c=ink):
    ax.text(x,y,s,fontsize=size,ha='center',va='center',weight='bold' if b else 'normal',color=c)
def line(x,y,c=ink,lw=1.5,**kw):ax.plot(x,y,color=c,lw=lw,**kw)
def arrow(x,y,x1,y1,c=ink):
    ax.add_patch(FancyArrowPatch((x,y),(x1,y1),arrowstyle='-|>',mutation_scale=13,color=c,lw=1.35))
labels=[('Screen exposures','Measure the radial','heating pattern'),('Model heating','Track absorption','during rotation'),('Define geometry','Shape the surface','at fixed volume'),('Optimize profiles','Select and combine','candidate shapes'),('Test uniformity','Compare temperature','rise against flat'),('Plan paired trials','Print both plates','and measure heating')]
fig.patch.set_facecolor('white')
for i,(title,s1,s2) in enumerate(labels):
    x=15+35*(i%3);y=42-30*(i//3);c=palette[i]
    ax.add_patch(FancyBboxPatch((x-14.55,y-10.9),29.1,22,boxstyle='round,pad=.1,rounding_size=1.25',ec='black',fc='white',lw=1.3))
    txt(x,y+14.4,title,13.5,True)
    txt(x,y-4.6,s1,11.1,True);txt(x,y-8.2,s2,10.8)
    if i%3<2:arrow(x+14.7,y,x+20.3,y)
for j in range(24,0,-1):
    ax.add_patch(Circle((15,45.5),j*.235,fc=plt.cm.coolwarm(.12+.76*j/24),ec='none'))
ax.add_patch(Circle((15,45.5),2.82,ec='white',fc='none',lw=1.3,ls='--'))
for x in [44.5,50,55.5]:
    y=np.linspace(51,46.2,61);line(x+.43*np.sin((y-46.2)*3),y,hot,1.8);arrow(x,46.6,x,44.7,hot)
for y,c in [(41,'#b2cfe3'),(42,'#ffae5b')]:
    ax.add_patch(Ellipse((50,y),19,3.6,fc=c,ec=ink,lw=1.1))
ax.add_patch(Arc((50,42.3),23,6.8,theta1=188,theta2=343,color=ink,lw=1.3))
arrow(60,40.6,61.65,41.75)
u=np.linspace(-1,1,201);v=44+5*np.exp(-10*u*u)-1.9*np.exp(-50*(abs(u)-.62)**2)
ax.fill_between(85+11*u,40,v,color='#89d5c7',edgecolor=palette[2],lw=1.5)
line([74,96],[44,44],ink,.9,ls=':')
for x in np.linspace(75,95,9):ax.add_patch(Circle((x,np.interp(x,85+11*u,v)),.43,fc=ink,zorder=4))
for i in range(3):
    x=4.1+8*i
    for j in range(4):
        ax.add_patch(Rectangle((x+j*1.55,18.4),1.55,2.8,ec='white',fc=['#704aa0','#a990c3','#188478'][(i+j)%3]))
    arrow(x+3.1,18.4,15,14.4,palette[3])
for j in range(4):ax.add_patch(Rectangle((11+j*2,11.6),2,2.9,fc=['#a990c3','#188478','#704aa0','#188478'][j],ec='white'))
for x,mag in [(43.6,.49),(56.4,.21)]:
    for i in range(40,0,-1):
        ax.add_patch(Circle((x,15.1),i*.132,fc=plt.cm.coolwarm(.5+mag*np.cos(i/8)),ec='none'))
for x,c in [(79,cool),(91,palette[5])]:
    for h in (14.5,15.25):ax.add_patch(Ellipse((x,h),10,3,fc='white' if h>15 else c,ec=c,lw=1.2))
    ax.add_patch(Ellipse((x,15.45),7,1.95,fc='#efb35f',ec='none'))
    line([x,x+2,x+4],[15.6,20.7,20.7],ink,1.75)
    txt(x,11.4,'Flat' if x==79 else 'Shaped',9.5,True,ink)
save(fig,'plan')
fig,axes=plt.subplots(1,3,figsize=(9,3.1))
fig.subplots_adjust(left=.02,right=.98,top=.8,bottom=.19,wspace=.32)
a,b,c=axes
x=np.linspace(-1,1,401);X,Y=np.meshgrid(x,x);u=X**2+Y**2
v=modal(X.ravel(),Y.ravel(),OVENS[2],True,0).reshape(u.shape)
v=.25+.75*v/modal(*points(128),OVENS[2],True,0).mean()
v[u>1]=np.nan
r=np.linspace(0,1,501);th=np.arange(128)[:,None]*np.pi/64
z=modal((r*np.cos(th)).ravel(),(r*np.sin(th)).ravel(),OVENS[2],True,0).reshape(128,-1).mean(0)
z=.25+.75*z/modal(*points(128),OVENS[2],True,0).mean()
w=np.interp(np.sqrt(u),r,z);w[u>1]=np.nan
for ax,M,title in [(a,v,'Incident field'),(b,w,'Average over a turn')]:
    ax.imshow(M,cmap='inferno',origin='lower',extent=(-1,1,-1,1),vmin=0,vmax=np.nanmax(v))
    ax.set_title(title,weight='bold')
    for radius in [.36,.78]:ax.add_patch(Circle((0,0),radius,fill=False,color='white',ls='--',lw=1))
    ax.axis('off')
c.plot(80*r,z,color='k',lw=1.6);c.axhline(1,color='gray',ls=':')
for radius in [.36,.78]:c.axvline(80*radius,color='gray',ls='--',lw=1)
c.grid(alpha=.23);c.set(xlabel='Radius (mm)',ylabel='Relative intensity',xlim=(0,80),ylim=(0,max(z)*1.08))
c.set_title('Residual radial variation',weight='bold')
save(fig,'rotation')
