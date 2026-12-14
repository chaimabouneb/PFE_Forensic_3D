"""regions module (read-only); refactored from validated inspector_v11.py.

Face IDs are zero based and always refer to the original input face order.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def score_candidates(v,f,top,base,tex):
    n=len(f); component=(top['comp']!=0)
    curv=base['curvature'];q=base['quality']; dist=base['boundary_dist_approx']
    # Flag strong shape transitions, low quality and texture changes, all explainable features.
    sharp=curv>max(30,float(np.percentile(curv,99)))
    sliver=q<.2
    near_boundary=dist < max(1.5,float(np.percentile(dist[np.isfinite(dist)],5))) if np.isfinite(dist).any() else np.zeros(n,bool)
    # High smoothness is contextual and not necessarily abnormal: search candidates where texture suggests anomalies AND surface flat.
    flats=curv<np.percentile(curv,35)
    score=np.zeros(n,float)
    score+=1.0*sharp+1.0*sliver+1.0*near_boundary
    score+=2.0*component
    flags={'small_component':component,'sharp_curvature':sharp,'sliver':sliver,'near_boundary':near_boundary,
           'knn_sparse':base['knn_sparse_face']}
    score+=0.8*base['knn_sparse_face']
    if tex:
        jump=tex['flags']['texture_color_jump'];dev=tex['flags']['texture_color_global_dev'];nb=tex['flags']['texture_near_black_sample']
        score+=1.4*jump+1.0*dev+1.3*nb+0.6*(dev&flats)+0.9*tex['flags']['texture_pale_low_chroma']
        flags.update(tex['flags'])
        flags['smooth_color_outlier']=dev&flats
        flags['pale_low_planarity']=tex['flags']['texture_pale_low_chroma']&(base['local_planarity_proxy']<np.percentile(base['local_planarity_proxy'],35))
        score+=0.5*flags['pale_low_planarity']
    # Do not allow boundary-only observation to become an auto-confirmed defect.
    score[component]=np.maximum(score[component],2)
    plausible=score>=2.4
    # Region-based grouping of candidate faces that share mesh edges.
    pair=top['adj_pairs'];mask=plausible[pair[:,0]]&plausible[pair[:,1]]
    ff=pair[mask]; graph=coo_matrix((np.ones(len(ff),np.uint8),(ff[:,0],ff[:,1])),shape=(n,n)).tocsr()
    nc,cl=connected_components(graph,directed=False);sizes=np.bincount(cl)
    groups=[]
    for c in np.flatnonzero(sizes>=6):
        ids=np.flatnonzero((cl==c)&plausible)
        if not len(ids):continue
        xyz=base['center'][ids]
        hist={k:int(np.count_nonzero(arr[ids])) for k,arr in flags.items() if np.any(arr[ids])}
        groups.append({'face_count':int(len(ids)), 'center':xyz.mean(axis=0),'bbox_min':xyz.min(axis=0),'bbox_max':xyz.max(axis=0),
                       'score_mean':float(score[ids].mean()),'score_max':float(score[ids].max()),'signals':hist,'face_ids':ids})
    groups.sort(key=lambda x:(-x['score_mean'],-x['face_count']))
    for j,g in enumerate(groups,1):g['id']=f'R{j:03d}'
    return score,flags,groups

def cluster_texture_regions(v,f,top,base,tex,min_faces=15):
    """Label surface-connected low-chroma color patches; do not call them defects."""
    if not tex:return [],np.full(len(f),-1,dtype=np.int32)
    mask=tex['flags']['texture_pale_low_chroma']
    pairs=top['adj_pairs'];selected=mask[pairs[:,0]]&mask[pairs[:,1]]
    sub=pairs[selected]; graph=coo_matrix((np.ones(len(sub),np.uint8),(sub[:,0],sub[:,1])),shape=(len(f),len(f))).tocsr()
    _,ids=connected_components(graph,directed=False)
    cnt=np.bincount(ids)
    candidates=np.flatnonzero(cnt>=min_faces)
    result=[];out_labels=np.full(len(f),-1,dtype=np.int32)
    for c in candidates:
        face_ids=np.flatnonzero((ids==c)&mask)
        if len(face_ids)<min_faces:continue
        center=base['center'][face_ids]
        region={'face_count':int(len(face_ids)),'area_file_units_sq':float(base['area'][face_ids].sum()),
                'center':center.mean(axis=0),'bbox_min':center.min(axis=0),'bbox_max':center.max(axis=0),
                'mean_Lab':tex['lab'][face_ids].mean(axis=0),'color_deltaE_bone_reference_mean':float(tex['delta'][face_ids].mean()),
                'neighbor_jump_gt25_faces':int(np.sum(tex['flags']['texture_color_jump'][face_ids])),
                'face_ids':face_ids}
        result.append(region)
    result.sort(key=lambda x:-x['area_file_units_sq'])
    for j,region in enumerate(result,1):
        region['id']=f'T{j:03d}';out_labels[region['face_ids']]=j
    return result,out_labels
