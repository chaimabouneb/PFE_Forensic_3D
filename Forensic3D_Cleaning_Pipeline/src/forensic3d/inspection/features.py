"""features module (read-only); refactored from validated inspector_v11.py.

Face IDs are zero based and always refer to the original input face order.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from skimage.color import rgb2lab
from .io import digest

def base_features(v,f,top):
    tri=v[f];e0=tri[:,1]-tri[:,0];e1=tri[:,2]-tri[:,0];nvec=np.cross(e0,e1)
    magnitude=np.linalg.norm(nvec,axis=1);area=magnitude*.5;normal=nvec/np.maximum(magnitude[:,None],1e-15)
    sides=np.linalg.norm(np.roll(tri,-1,axis=1)-tri,axis=2)
    q=4*np.sqrt(3)*area/np.maximum((sides**2).sum(axis=1),1e-12)
    facecenter=tri.mean(axis=1)
    # curvature proxy = mean absolute normal change across edge-adjacent faces
    pairs=top['adj_pairs'];dot=np.sum(normal[pairs[:,0]]*normal[pairs[:,1]],axis=1)
    angle=np.rad2deg(np.arccos(np.clip(dot,-1,1)))
    sumang=np.bincount(pairs.ravel(),weights=np.repeat(angle,2),minlength=len(f)) if 0 else None
    accumulated=np.bincount(np.r_[pairs[:,0],pairs[:,1]],weights=np.r_[angle,angle],minlength=len(f))
    degree=np.bincount(pairs.ravel(),minlength=len(f))
    curvature=accumulated/np.maximum(degree,1)
    # boundary distance to nearest boundary vertex (lower bound to true edge distance)
    if len(top['boundary']):
        bv=np.unique(top['boundary'].ravel()); near=cKDTree(v[bv]);dist=near.query(facecenter,k=1,workers=-1)[0]
    else:dist=np.full(len(f),np.inf)
    # Point-spacing anomaly / local PCA planarity: useful for smooth artificial patches and spikes.
    k=min(17,len(v))
    if k>=4:
        dkn,ikn=cKDTree(v).query(v,k=k,workers=-1)
        avg_neighbor=dkn[:,1:].mean(axis=1)
        med=np.median(avg_neighbor); mad=np.median(np.abs(avg_neighbor-med))
        robust_z=0.6745*(avg_neighbor-med)/max(mad,1e-9)
        local=v[ikn[:,1:]]
        centered=local-local.mean(axis=1,keepdims=True)
        covariance=np.einsum('nki,nkj->nij',centered,centered)/(k-1)
        vals=np.linalg.eigvalsh(covariance)
        planarity=np.clip(vals[:,0]/np.maximum(vals.sum(axis=1),1e-15),0,1)
        face_sparse=np.any(robust_z[f]>4.5,axis=1)
        face_planarity=planarity[f].mean(axis=1)
    else:
        robust_z=np.zeros(len(v));face_sparse=np.zeros(len(f),bool);face_planarity=np.zeros(len(f))
    return dict(area=area,normal=normal,quality=q,center=facecenter,curvature=curvature,normal_jump_deg=angle,
                boundary_dist_approx=dist,aspect=sides.max(axis=1)/np.maximum(sides.min(axis=1),1e-9),
                knn_sparse_face=face_sparse,knn_sparse_vertex_robust_z=robust_z,local_planarity_proxy=face_planarity)

def texture_features(v,f,uv,ft,image_path,top,base):
    if image_path is None or not Path(image_path).is_file() or len(uv)==0 or np.any(ft<0):
        return None, {'status':'NOT_AVAILABLE','reason':'missing usable image or UV triplets'}
    im=Image.open(image_path).convert('RGB');W,H=im.size;pix=np.asarray(im,dtype=np.uint8)
    uvf=uv[ft];uvout=np.any((uvf<0)|(uvf>1),axis=(1,2));
    # Three interior barycentric sampling points; image coordinates use V flip.
    rgb=[]
    for w in ([.7,.15,.15],[.15,.7,.15],[.15,.15,.7],[1/3]*3):
        uvs=(uvf*np.asarray(w)[None,:,None]).sum(axis=1)
        x=np.clip(np.rint(uvs[:,0]*(W-1)).astype(int),0,W-1)
        y=np.clip(np.rint((1-uvs[:,1])*(H-1)).astype(int),0,H-1)
        rgb.append(pix[y,x].astype(float))
    rawcolors=np.stack(rgb,axis=1)
    medrgb=np.median(rawcolors,axis=1).astype(np.uint8)
    lab=rgb2lab(medrgb.reshape((-1,1,3))/255.0).reshape((-1,3))
    # Spatially adjacent face color differences, not between adjacent atlas pixels.
    pair=top['adj_pairs'];delta=np.linalg.norm(lab[pair[:,0]]-lab[pair[:,1]],axis=1)
    jump=np.zeros(len(f));np.maximum.at(jump,pair[:,0],delta);np.maximum.at(jump,pair[:,1],delta)
    # Neighborhood deviation detects isolated color patches; strong internal uniform patches produce boundary rings.
    if len(f)>1:
        distances,indices=cKDTree(base['center']).query(base['center'],k=min(15,len(f)),workers=-1)
        med=np.median(lab[indices[:,1:]],axis=1)
    else:med=lab.copy()
    localde=np.linalg.norm(lab-med,axis=1)
    # Color of face vs dominant bone-like average, robustly estimated from large main component, excluding dark pixels.
    main=(top['comp']==0);light=(lab[:,0]>25); valid=main&light
    baseline=np.median(lab[valid],axis=0) if np.any(valid) else np.median(lab,axis=0)
    globalde=np.linalg.norm(lab-baseline,axis=1)
    nearblack=np.max(medrgb,axis=1)<35
    # Bone can have low-chroma/gray patches: identify outlying pale low-yellow face colors.
    yellow=lab[:,2]
    low_chroma_threshold=float(np.percentile(yellow[main&(lab[:,0]>50)],5)) if np.any(main&(lab[:,0]>50)) else 12.
    low_chroma=(yellow<low_chroma_threshold)&(lab[:,0]>65)&main
    # flag only outliers by robust+absolute color separation
    p=np.percentile(globalde[valid] if np.any(valid) else globalde,[50,90,95,99])
    global_threshold=max(float(p[2]),25.0)
    color_dev_flag=(globalde>global_threshold)&main
    jump_flag=(jump>25)&main
    # Distinguish severely suspect color from atlas padded black; validation is always required.
    flags={'texture_color_global_dev':color_dev_flag, 'texture_color_jump':jump_flag,'texture_pale_low_chroma':low_chroma,
           'texture_near_black_sample':nearblack,'texture_uv_out_of_bounds':uvout}
    result={'status':'PROVISIONAL_SOURCE_NOT_ORIGINAL' if str(image_path).lower().endswith('.webp') else 'TEXTURE_PROVIDED_UNVERIFIED',
            'image':str(image_path),'image_sha256':digest(image_path),'size_px':[W,H],
            'uv_complete':True,'uv_out_of_bounds_faces':int(uvout.sum()),
            'face_sample_nearblack':int(nearblack.sum()),'face_color_global_de_threshold':global_threshold,
            'face_color_global_de_candidate_count':int(color_dev_flag.sum()),
            'face_neighbor_deltae_gt25_count':int(jump_flag.sum()),
            'pale_low_chroma_b_threshold_percentile_5':low_chroma_threshold,
            'pale_low_chroma_candidate_faces':int(low_chroma.sum()),
            'median_main_component_Lab':baseline.tolist(),
            'warning':'Colors are sampled from the supplied image, NOT proof of original VXelements color or geometry validity. UV seams, lighting, jpeg artifacts, missing texture can produce false positives.'}
    return dict(rgb=medrgb,lab=lab,delta=globalde,jump=jump,local_de=localde,flags=flags),result
