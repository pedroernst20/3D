import sys, numpy as np, importlib.util
spec=importlib.util.spec_from_file_location('r','/home/pedro/3D/nutrinatvet/llaveros/scripts/03_render_preview.py'); r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
for p in sys.argv[1:]:
    t=r.load_stl(p); v=t.reshape(-1,3)
    _,idx=np.unique(np.round(v,5),axis=0,return_inverse=True); f=idx.reshape(-1,3)
    e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
    ue,c=np.unique(e,axis=0,return_counts=True)
    lo,hi=v.min(0),v.max(0)
    print(f"{p:50s} tri={len(t):6d} abiertos={int((c==1).sum())} no_manifold={int((c>2).sum())} tam={hi[0]-lo[0]:.1f}x{hi[1]-lo[1]:.1f}x{hi[2]-lo[2]:.2f}")
    bad=ue[c!=2]
    if len(bad):
        u=np.unique(np.round(v,5),axis=0); pts=u[bad.ravel()]
        print("   zona problemas: x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]"%(pts[:,0].min(),pts[:,0].max(),pts[:,1].min(),pts[:,1].max(),pts[:,2].min(),pts[:,2].max()))
