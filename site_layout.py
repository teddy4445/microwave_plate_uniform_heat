"""Create 24-site templates. Blank z and weight require the observed depth and cell volume."""
from trials import *
def site_layout():
    records=[]
    for ring in range(1,5):
        radius=80*np.sqrt((ring-.5)/4)
        for angle in (0,120,240):
            for frac in (.25,.75):
                records.append([len(records)+1,ring,angle,radius,radius*np.cos(np.deg2rad(angle)),radius*np.sin(np.deg2rad(angle)),frac])
    return pd.DataFrame(records,columns='site ring azimuth_deg radius_mm x_mm y_mm depth_fraction'.split())
if __name__=='__main__':
    m=site_layout()
    m.to_csv(E/'site_map.csv',index=False,float_format='%.5f')
    v=generate()[['trial']].merge(m,how='cross')
    v.reindex(columns='trial site x_mm y_mm z_mm weight initial_C final_C standing_C'.split()).to_csv(E/'sites_template.csv',index=False,float_format='%.5f')
