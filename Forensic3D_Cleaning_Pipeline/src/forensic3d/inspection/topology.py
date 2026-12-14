"""topology module (read-only); refactored from validated inspector_v11.py.

Face IDs are zero based and always refer to the original input face order.
"""
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from .io import obj_read, load_mesh

def edge_topology(v,f):
    n=len(f)
    directed=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    edge_face=np.tile(np.arange(n,dtype=np.int32),3)
    edges,inverse,count=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True)
    order=np.argsort(inverse,kind='stable')
    same=(inverse[order[1:]]==inverse[order[:-1]])
    r=edge_face[order[:-1][same]];c=edge_face[order[1:][same]]
    adj=coo_matrix((np.ones(len(r),np.uint8),(r,c)),shape=(n,n)).tocsr()
    nc,rawlabels=connected_components(adj,directed=False)
    sizes=np.bincount(rawlabels,minlength=nc)
    orderc=np.argsort(-sizes,kind='stable');remap=np.empty(nc,int);remap[orderc]=np.arange(nc)
    comp=remap[rawlabels];counts=np.bincount(comp)
    bmask=count==1; b=edges[bmask]; b_edgeids=np.flatnonzero(bmask)
    perface_border=np.bincount(edge_face[bmask[inverse]],minlength=n)>0
    nm_e=count>2
    sel_nonman=np.bincount(edge_face[nm_e[inverse]],minlength=n)>0
    # Angle between neighboring normals provided as independent downstream feature.
    # Explicit loop geometry preserving individual vertex IDs in the original mesh.
    neighbors=defaultdict(list)
    for a,z in b:
        neighbors[int(a)].append(int(z));neighbors[int(z)].append(int(a))
    seen=set();loops=[]
    for start in sorted(neighbors):
        if start in seen:continue
        stack=[start];vs=set()
        while stack:
            x=stack.pop()
            if x in seen:continue
            seen.add(x);vs.add(x);stack.extend(y for y in neighbors[x] if y not in seen)
        segs=np.asarray([(a,z) for a in vs for z in neighbors[a] if a<z],dtype=np.int64)
        positions=v[sorted(vs)]; degrees=[len(neighbors[i]) for i in vs]
        if all(d==2 for d in degrees): typ='CLOSED_BOUNDARY_LOOP'
        elif degrees.count(1)==2 and all(d<=2 for d in degrees):typ='OPEN_CHAIN'
        else:typ='BRANCHED_BOUNDARY'
        loops.append(dict(vertices=np.asarray(sorted(vs),np.int64),edges=segs,type=typ,
            perimeter=float(np.linalg.norm(v[segs[:,0]]-v[segs[:,1]],axis=1).sum()),
            center=positions.mean(axis=0),bbox_min=positions.min(axis=0),bbox_max=positions.max(axis=0)))
    loops.sort(key=lambda a:-a['perimeter'])
    for j,item in enumerate(loops,1):item['id']=f'L{j:03d}';item['rank']=j
    # Every vertex one-ring: count incident triangle fans via connected components of corners.
    # Each (face,vertex) corner is a graph node; same-vertex corners from faces sharing a MANIFOLD edge are connected.
    cc=np.arange(3*n,dtype=np.int64).reshape(n,3)
    # lookup node at corner (face,k) via sorting indexed corner tuples to a compact vectorized map
    labels0=np.repeat(np.arange(n,dtype=np.int64),3)
    fflatten=f.ravel()
    # A face-edge has original 3 local corner IDs based on edge index: (0,1), (1,2), (2,0)
    side_node_a=np.concatenate([cc[:,0],cc[:,1],cc[:,2]])
    side_node_b=np.concatenate([cc[:,1],cc[:,2],cc[:,0]])
    # For each shared edge, match local nodes by vertex index.
    # Link every consecutive face along each shared edge; this includes edges with >2 faces.
    # Non-manifold edges are separately reported; they need not make all endpoints split-fan vertices.
    ii=order[:-1][same];jj=order[1:][same]
    # side_node_a corresponds to directed[.] first endpoint; swap as necessary.
    ia=side_node_a[ii]; ib=side_node_b[ii];ja=side_node_a[jj];jb=side_node_b[jj]
    aligned=(directed[ii,0]==directed[jj,0]);ja2=np.where(aligned,ja,jb);jb2=np.where(aligned,jb,ja)
    src=np.concatenate([ia,ib]); dst=np.concatenate([ja2,jb2]);
    # Add non-manifold edge connections too (they are invalid anyway); outside matching not needed for known skull (zero such edges).
    graph=coo_matrix((np.ones(len(src),np.uint8),(src,dst)),shape=(3*n,3*n)).tocsr()
    _,fans=connected_components(graph,directed=False)
    orderv=np.lexsort((fans,fflatten))
    pair=np.column_stack([fflatten[orderv],fans[orderv]])
    different=np.ones(len(pair),bool);different[1:]=np.any(pair[1:]!=pair[:-1],axis=1)
    fans_per_vertex=np.bincount(pair[different,0],minlength=len(v))
    bdegree=np.bincount(b.ravel(),minlength=len(v))
    nm_vertex=np.flatnonzero((fans_per_vertex>1) | (bdegree!=0)&(bdegree!=2))
    # exact face ids in each component (ordered by size). Include useful centroids/bbox.
    comps=[]
    for ci,cnt in enumerate(counts):
        ids=np.flatnonzero(comp==ci);ix=np.unique(f[ids]);p=v[ix]
        comps.append(dict(id=f'C{ci+1:03d}',rank=ci+1,face_count=int(cnt),fraction=float(cnt/n),center=p.mean(axis=0),bbox_min=p.min(axis=0),bbox_max=p.max(axis=0),face_ids=ids))
    return dict(edges=edges,counts=count,boundary=b,loops=loops,comp=comp,comps=comps,
                nm_vertices=nm_vertex,bdegree=bdegree,fans=fans_per_vertex,
                boundary_face=perface_border,nonmanifold_face=sel_nonman,adj_pairs=np.column_stack([r,c]),
                edge_incidence_nonmanifold=int(nm_e.sum()),face_count=n)

def basic_mesh_integrity(v,f,base):
    """Retain v1 duplicate, degenerate and winding checks in the enhanced module."""
    # Repeated unordered triplets refer to the same triangle (orientation irrelevant).
    sf=np.sort(f,axis=1)
    u,idx,cnt=np.unique(sf,axis=0,return_inverse=True,return_counts=True)
    duplicate=cnt[idx]>1
    unit=max(float(np.linalg.norm(np.ptp(v,axis=0)))**2,1)
    tol=unit*1e-14
    degenerate=base['area']<=tol
    directed=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);src=np.tile(np.arange(len(f)),3)
    edges,inverse,counts=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True)
    signs=np.where(directed[:,0]<directed[:,1],1,-1)
    signed_sum=np.bincount(inverse,weights=signs,minlength=len(edges))
    windingedges=(counts==2)&(np.abs(signed_sum)==2)
    windingface=np.bincount(src[windingedges[inverse]],minlength=len(f))>0
    unused=(np.bincount(f.ravel(),minlength=len(v))==0)
    return {'duplicate_faces':duplicate,'degenerate_faces':degenerate,'winding_conflict_faces':windingface,
            'duplicate_face_groups':int(np.count_nonzero(cnt>1)),
            'duplicate_extra_faces':int(np.sum(cnt[cnt>1]-1)),
            'degenerate_faces_count':int(degenerate.sum()),'winding_conflict_edge_count':int(windingedges.sum()),
            'unused_vertices':int(unused.sum()),'area_threshold':tol}

def optional_intersections(path,n):
    """PyMeshLab selection, no mutation; optional Open3D cross-check. Never report 0 if skipped."""
    out={'status':'NOT_TESTED','reason':'optional PyMeshLab not installed'};ids=np.array([],dtype=int)
    try:
        import pymeshlab
        ms=pymeshlab.MeshSet();ms.load_new_mesh(str(path))
        if ms.current_mesh().face_number()!=n:raise RuntimeError('face count changed on import; cannot map IDs safely')
        ms.apply_filter('compute_selection_by_self_intersections_per_face')
        selected=np.flatnonzero(np.asarray(ms.current_mesh().face_selection_array(),dtype=bool))
        # The MeshLab importer may reorder faces. Map selected imported faces back to original by XYZ centroid.
        if str(path).lower().endswith('.obj'):
            ov,of,_,_,_=obj_read(path)
        else:
            ov,of,_,_,_=load_mesh(path)
        refctr=ov[of].mean(axis=1)
        pm=ms.current_mesh(); imported_v=np.asarray(pm.vertex_matrix()); imported_f=np.asarray(pm.face_matrix())
        if len(imported_f)!=len(of):raise RuntimeError('MeshLab changed triangle count; face mapping unsafe')
        ctr=imported_v[imported_f[selected]].mean(axis=1)
        distance,matched=cKDTree(refctr).query(ctr,k=1)
        tol=max(1e-5,float(np.linalg.norm(np.ptp(ov,axis=0)))*1e-6)
        if np.any(distance>tol):raise RuntimeError(f'Face mapping unresolved: max centroid mismatch {distance.max()}')
        ids=np.unique(matched.astype(int))
        if len(ids)!=len(selected):
            raise RuntimeError('Ambiguous face mapping: multiple selections matched the same source triangle')
        out={'status':'COMPUTED_PYMESHLAB','selected_face_count':int(len(selected)),
             'mapped_source_face_count':int(len(ids)),'face_ids':ids.tolist(),
             'face_order_mapping':'3D triangle centroids verified against source OBJ',
             'interpretation':'Selected faces, not number of intersection pairs. Tangencies/coplanar cases may differ between algorithms.'}
    except Exception as e:out={'status':'NOT_TESTED','reason':str(e)}
    return out,ids
