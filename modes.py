"""Dimension-informed exposure surrogates. All lengths in mm."""
import numpy as np
from itertools import product
OVENS=[('A',306,214,308,800,255),('B',330,211,324,800,288),('C',355,251,365,1100,340),('D',398,210,470,1100,380)]
def modal(x,y,oven,test=False,feed=0):
    _,W,H,D,power,tray=oven
    l,m,n=np.array(list(product(range(1,10),range(1,10),range(1,7)))).T
    f=149896.229*np.sqrt((l/W)**2+(m/D)**2+(n/H)**2)
    ix=np.argsort(abs(f-2450))[:12];l,m,n,f=[a[ix] for a in (l,m,n,f)]
    a,b,c=([(0.09,.36,.62),(.66,.1,.53)] if test else [(.08,.27,.58),(.73,.08,.47)])[feed]
    coeff=np.sin(np.pi*l*a)*np.sin(np.pi*m*b)*np.sin(np.pi*n*c)*np.sin(np.pi*n*(34 if test else 30)/H)/((f/2450)**2-1+.045j)
    field=(coeff*np.sin(np.pi*(.5+80*x[:,None]/W)*l)*np.sin(np.pi*(.5+80*y[:,None]/D)*m)).sum(1)
    return abs(field)**2
