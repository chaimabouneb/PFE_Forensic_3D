"""Coordinating read-only Mesh Inspector v1.1.1. No correction operations."""
import json
import hashlib
from pathlib import Path
import numpy as np
from .io import digest, load_mesh, safe
from .topology import edge_topology, basic_mesh_integrity, optional_intersections
from .features import base_features, texture_features
from .regions import score_candidates, cluster_texture_regions
from .visualize import make_ply, make_line_ply, write_csv, report_html
from .review import review_template, save_review, apply_reference_labels
VERSION = '1.1.1'

def run(input_path,texture_path=None,out_path='inspection_v11',intersections=False,material_original=None,seed_labels=None):
    src=Path(input_path).resolve();out=Path(out_path).resolve();out.mkdir(parents=True,exist_ok=True)
    if not src.is_file():raise FileNotFoundError(src)
    sha=digest(src)
    v,f,uv,ft,mtllib=load_mesh(src)
    print(f'[1/7] Parsed {len(v)} geom vertices, {len(f)} faces, {len(uv)} UV coordinates',flush=True)
    top=edge_topology(v,f);print(f"[2/7] Components {len(top['comps'])}, loops {len(top['loops'])}, nonmanifold vertices {len(top['nm_vertices'])}",flush=True)
    base=base_features(v,f,top);print('[3/7] Computed face geometry and boundary proximity',flush=True)
    tex,texstats=texture_features(v,f,uv,ft,texture_path,top,base)
    print(f"[4/7] Texture: {texstats['status']}",flush=True)
    # Fail before writing any derived output if an existing reviewed analysis
    # refers to a different texture or implementation version.
    analysis_key=sha+str(texstats.get('image_sha256','NONE'))+VERSION
    analysis_fingerprint=hashlib.sha256(analysis_key.encode('utf-8')).hexdigest()
    prior_reviews=out/'expert_labels.json'
    if prior_reviews.is_file():
        existing=json.loads(prior_reviews.read_text(encoding='utf-8'))
        if existing.get('input_sha256')!=sha:
            raise ValueError('Result folder belongs to another input mesh; select a new --out path')
        if existing.get('analysis_fingerprint') != analysis_fingerprint:
            raise ValueError('Texture or algorithm differs from existing review; use a new --out path')
    if seed_labels is not None:
        reference=json.loads(Path(seed_labels).read_text(encoding='utf-8'))
        if reference.get('input_sha256')!=sha:
            raise ValueError('Expert reference SHA256 does not match input mesh')
    score,flags,groups=score_candidates(v,f,top,base,tex)
    integrity=basic_mesh_integrity(v,f,base)
    for key in ('duplicate_faces','degenerate_faces','winding_conflict_faces'):
        flags[key]=integrity[key]
    texregions,texregion_labels=cluster_texture_regions(v,f,top,base,tex)
    print(f'[5/7] Candidate regions: {len(groups)}',flush=True)
    ix={'status':'NOT_REQUESTED'};ids=np.array([],int)
    if intersections: ix,ids=optional_intersections(src,len(f))
    if len(ids):flags['self_intersecting_face']=np.isin(np.arange(len(f)),ids)
    print(f"[6/7] Intersection check: {ix['status']}",flush=True)
    # source MTL audit: name from original mtl, plus alternate texture override
    mchecks=[]
    for m in mtllib:
        mp=src.parent/m;item={'mtllib':m,'found':mp.is_file(),'diffuse_map':None,'diffuse_exists':False}
        if mp.exists():
            for line in mp.read_text(errors='replace').splitlines():
                if line.lower().startswith('map_kd '):
                    name=line.strip()[7:];item['diffuse_map']=name;item['diffuse_exists']=(mp.parent/name).is_file()
        mchecks.append(item)
    if material_original:
        mp=Path(material_original)
        entry={'alternative_material_file':str(mp),'found':mp.is_file(),'diffuse_map':None,'diffuse_exists':False}
        if mp.is_file():
            for line in mp.read_text(errors='replace').splitlines():
                if line.lower().startswith('map_kd '):
                    name=line.strip()[7:];entry['diffuse_map']=name;entry['diffuse_exists']=(mp.parent/name).is_file()
        mchecks.append(entry)
    outcomps=[{k:safe(z) for k,z in c.items() if k!='face_ids'} for c in top['comps']]
    outloops=[{k:safe(z) for k,z in l.items() if k not in ('vertices','edges')} for l in top['loops']]
    outgroups=[{k:safe(z) for k,z in r.items() if k!='face_ids'} for r in groups]
    outtexregions=[{k:safe(z) for k,z in r.items() if k!='face_ids'} for r in texregions]
    write_csv(out/'components.csv',outcomps,['id','rank','face_count','fraction','center','bbox_min','bbox_max'])
    write_csv(out/'boundary_loops.csv',outloops,['id','rank','type','perimeter','center','bbox_min','bbox_max'])
    write_csv(out/'candidate_regions.csv',outgroups,['id','face_count','score_mean','score_max','center','bbox_min','bbox_max','signals'])
    write_csv(out/'texture_pale_regions.csv',outtexregions,['id','face_count','area_file_units_sq','center','bbox_min','bbox_max','mean_Lab','color_deltaE_bone_reference_mean','neighbor_jump_gt25_faces'])
    write_csv(out/'nonmanifold_vertices.csv',[{'vertex_id':int(j),'xyz':v[j],'incident_boundary_edges':int(top['bdegree'][j]),'one_ring_fans':int(top['fans'][j])} for j in top['nm_vertices']],['vertex_id','xyz','incident_boundary_edges','one_ring_fans'])
    candidate_region_labels=np.zeros(len(f),dtype=np.int32)
    for reg in groups:candidate_region_labels[reg['face_ids']]=int(reg['id'][1:])
    np.savez_compressed(out/'face_data.npz',face_vertices=f,component_id=top['comp']+1,score=score,texture_region_id=texregion_labels,uv_face_indices=ft,
                        candidate_region_id=candidate_region_labels,**flags,
                        **({'texture_rgb':tex['rgb'],'texture_deltaE_global':tex['delta'],'texture_deltaE_neighbor':tex['jump'],
                            'texture_deltaE_local':tex['local_de']} if tex else {}),
                        **{k:base[k] for k in ('quality','curvature','boundary_dist_approx','local_planarity_proxy','knn_sparse_face')})
    face_rgb=tex['rgb'] if tex else np.full((len(f),3),185,dtype=np.uint8)
    colors=face_rgb.copy()
    colors[flags['near_boundary']]=[148,111,241]
    colors[flags['small_component']]=[40,197,207]
    colors[flags['sharp_curvature']]=[255,171,49]
    colors[flags.get('texture_pale_low_chroma',np.zeros(len(f),bool))]=[120,15,185]
    colors[flags.get('texture_color_global_dev',np.zeros(len(f),bool))]=[234,50,173]
    colors[flags.get('texture_color_jump',np.zeros(len(f),bool))]=[235,200,42]
    colors[(score>=3)&(top['comp']==0)]=[221,51,42]
    colors[flags['duplicate_faces'] | flags['degenerate_faces']]=[230,0,0]
    colors[flags['winding_conflict_faces']]=[255,128,0]
    if len(ids):
        colors[ids]=[255,0,0]
        make_ply(out/'self_intersections_SELECTED_RED.ply',v,f[ids],np.tile(np.array([255,30,10],np.uint8),(len(ids),1)))
        write_csv(out/'self_intersecting_faces.csv',[
           {'face_id_zero_based':int(i),'center':base['center'][i],
            'component':f'C{int(top["comp"][i]+1):03d}'} for i in ids],
            ['face_id_zero_based','center','component'])
    make_ply(out/'combined_diagnostic_faces.ply',v,f,colors)
    if tex:
        make_ply(out/'texture_mapped_faces_APPROX.ply',v,f,tex['rgb'])
        tex_vis=tex['rgb'].copy();tex_vis[flags['texture_pale_low_chroma']]=[215,60,240]
        make_ply(out/'texture_pale_chroma_overlay.ply',v,f,tex_vis)
        top_vis=np.full((len(f),3),170,dtype=np.uint8)
        for j,region in enumerate(texregions[:20]):
            colorset=np.asarray([[227,20,90],[28,140,225],[237,160,15],[25,180,125],[176,40,240]])
            top_vis[region['face_ids']]=colorset[j%len(colorset)]
        make_ply(out/'texture_regions_top20_colored.ply',v,f,top_vis)
    else:make_ply(out/'texture_mapped_faces_APPROX.ply',v,f,np.full((len(f),3),180,dtype=np.uint8))
    for k,l in enumerate(top['loops'][:5]):make_line_ply(out/f'{l["id"]}_boundary.ply',v,l['edges'],[(255,0,0),(0,80,255),(255,180,0),(0,190,130),(225,0,200)][k])
    review=review_template(sha,top['comps'],top['loops'],groups,texregions)
    review['analysis_fingerprint']=analysis_fingerprint
    if seed_labels is not None: apply_reference_labels(review,seed_labels)
    save_review(out/'expert_labels.json',review,sha)
    # Scoped reference labels for later training/validation: positive unwanted geometry and
    # negative examples ONLY for the *boundary observation* category; all other anomalies unknown.
    confirmed_ids={int(it['id'][1:]) for it in review['items'] if it['type']=='component' and it['label']=='CONFIRMED_UNWANTED'}
    confirmed_unwanted=np.isin(top['comp']+1,list(confirmed_ids))
    natural_ids={it['id'] for it in review['items'] if it['type']=='boundary_loop' and it['label']=='NATURAL_ANATOMY'}
    natural_selected=[lp['edges'] for lp in top['loops'] if lp['id'] in natural_ids]
    natural_edges=np.vstack(natural_selected) if natural_selected else np.zeros((0,2),int)
    directed=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);srcids=np.tile(np.arange(len(f)),3)
    V=len(v);ecodes=np.sort(directed,axis=1); keys=ecodes[:,0].astype(np.int64)*V+ecodes[:,1]
    if len(natural_edges):
        naturalcodes=natural_edges[:,0].astype(np.int64)*V+natural_edges[:,1]
        natural_boundary_face=np.zeros(len(f),dtype=bool)
        natural_boundary_face[srcids[np.isin(keys,naturalcodes)]]=True
    else:natural_boundary_face=np.zeros(len(f),dtype=bool)
    np.savez_compressed(out/'expert_reference_seeds.npz',
         confirmed_unwanted_component_faces=confirmed_unwanted,
         natural_boundary_adjacent_faces=natural_boundary_face,
         face_ids_zero_based=np.arange(len(f)),
         note='Natural-boundary labels apply to the boundary observation, NOT to all defect types.')
    summary={'input_sha256':sha,'vertices':len(v),'triangles':len(f),'components':len(top['comps']),
             'boundary_edges':len(top['boundary']),'boundary_regions':len(top['loops']),
             'nonmanifold_vertices':len(top['nm_vertices']),
             'nonmanifold_edges':top['edge_incidence_nonmanifold'],
             'duplicate_face_groups':integrity['duplicate_face_groups'],
             'degenerate_faces':integrity['degenerate_faces_count'],
             'winding_conflict_edges':integrity['winding_conflict_edge_count'],
             'unused_vertices':integrity['unused_vertices'],
             'self_intersections':ix.get('selected_face_count',ix['status']),
             'candidate_regions':len(groups),'texture_color_regions':len(texregions),'texture_status':texstats['status']}
    report={'version':VERSION,'mode':'READ_ONLY','source':str(src),'sha256':sha,'summary':summary,
            'material_audit':mchecks,'texture':texstats,'intersections':ix,
            'integrity_metrics':{k:safe(val) for k,val in integrity.items() if not isinstance(val,np.ndarray)},
            'geometry_metrics':{
               'triangle_quality_q_percentiles':{str(p):float(np.percentile(base['quality'],p)) for p in (0,1,5,25,50,75,95,99,100)},
               'triangle_area_percentiles':{str(p):float(np.percentile(base['area'],p)) for p in (0,1,5,50,95,99,100)},
               'normal_change_proxy_percentiles_deg':{str(p):float(np.percentile(base['curvature'],p)) for p in (0,25,50,75,95,99,100)},
               'local_planarity_proxy_percentiles':{str(p):float(np.percentile(base['local_planarity_proxy'],p)) for p in (0,25,50,75,95,99,100)},
               'knn_sparse_face_count':int(base['knn_sparse_face'].sum()),
               'source_unit':'UNKNOWN; physical mm requires acquisition provenance'},
            'components':outcomps,'boundary_loops':outloops,'nonmanifold_vertices':top['nm_vertices'].tolist(),
            'candidate_regions':outgroups,'texture_pale_regions':outtexregions,'feature_definitions':{
                'curvature':'Mean angular difference of neighboring face normals in degrees (proxy, not mean/Gaussian curvature)',
                'boundary_dist_approx':'Nearest boundary vertex distance in source units, not exact edge distance',
                'local_planarity_proxy':'Smallest eigenvalue / sum eigenvalues of local kNN point XYZ covariance; low means flatter patches',
                'knn_sparse_face':'Any vertex has average kNN distance modified z score >4.5; density anomaly, not validated artifact detection',
                'texture_color_global_dev':'CIE Lab DeltaE76 from robust large-component bone-color reference, heuristic',
                'texture_color_jump':'Max DeltaE76 between mesh-edge adjacent faces, highlights texture seams too',
                'score':'Heuristic weighted combination of independent indicators, NOT a probability or trained model'},
            'limitations':['Artifact/healthy anatomy differentiation requires expert review','Texture image provenance is not verified from scanner archive; material filenames are audited',
                           'Self-intersections require optional PyMeshLab, open3D or CGAL checks','No automatic repairs, preserve original geometry and SHA256','Largest face-color analysis is approximate (4 barycentric samples) and texture seams can cause false flags']}
    (out/'inspection_v11.json').write_text(json.dumps(safe(report),indent=2),encoding='utf-8')
    report_html(out/'inspection_v11.html',report,src,v,f,score,flags,tex,top,groups)
    print('[7/7] Saved '+str(out),flush=True)
    return report
