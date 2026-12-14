"""io module (read-only); refactored from validated inspector_v11.py.

Face IDs are zero based and always refer to the original input face order.
"""
from pathlib import Path
import hashlib
import numpy as np
import trimesh

def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as fh:
        for c in iter(lambda:fh.read(1024*1024),b''):h.update(c)
    return h.hexdigest()

def obj_read(path):
    """Preserve v/f/vt indexing and file face order; don't flatten UV seams into geometry."""
    V=[]; UV=[]; F=[]; FT=[]; MT=[]; materials=[]; current=''; triangles=0; unusual=0
    with open(path,encoding='utf-8',errors='replace') as fh:
        for line in fh:
            if line.startswith('v '):
                V.append([float(x) for x in line.split()[1:4]])
            elif line.startswith('vt '):
                UV.append([float(x) for x in line.split()[1:3]])
            elif line.startswith('mtllib '): MT.extend(line.split()[1:])
            elif line.startswith('usemtl '): current=line.strip()[7:]
            elif line.startswith('f '):
                toks=line.split()[1:]
                if len(toks)!=3: unusual+=1; raise ValueError('OBJ with non-triangle faces: triangulate explicitly first to preserve IDs')
                f=[];vt=[]
                for t in toks:
                    bits=t.split('/')
                    i=int(bits[0]); f.append(i-1 if i>0 else len(V)+i)
                    if len(bits)>1 and bits[1]:
                        j=int(bits[1]); vt.append(j-1 if j>0 else len(UV)+j)
                    else:vt.append(-1)
                F.append(f);FT.append(vt);triangles+=1
    v=np.asarray(V,np.float64);f=np.asarray(F,np.int64);uv=np.asarray(UV,np.float64).reshape((-1,2));ft=np.asarray(FT,np.int64)
    if not len(f) or not np.isfinite(v).all():raise ValueError('Empty or non-finite geometry')
    if np.min(f)<0 or np.max(f)>=len(v):raise ValueError('Invalid OBJ vertex indices')
    if len(uv) and (np.any(ft>=len(uv)) or np.min(ft)<-1):raise ValueError('Invalid OBJ UV indices')
    return v,f,uv,ft,MT

def load_mesh(path):
    path=Path(path)
    if path.suffix.lower()=='.obj':return obj_read(path)
    m=trimesh.load(path,force='mesh',process=False)
    v=np.asarray(m.vertices,dtype=float);f=np.asarray(m.faces,dtype=np.int64)
    # STL can have one vertex per face corner, analytically weld exactly coincident positions.
    u,inverse=np.unique(v,axis=0,return_inverse=True)
    return u,inverse[f],np.zeros((0,2)),np.full(f.shape,-1,np.int64),[]

def safe(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,(np.integer,np.floating)):return x.item()
    if isinstance(x,dict):return {k:safe(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [safe(v) for v in x]
    return x
