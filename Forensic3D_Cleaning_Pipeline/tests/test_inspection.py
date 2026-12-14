import json,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image
import trimesh
ROOT=Path(__file__).resolve().parents[1]
from forensic3d.inspection.topology import edge_topology
from forensic3d.inspection.features import base_features, texture_features
from forensic3d.inspection.io import obj_read, digest
from forensic3d.inspection.regions import score_candidates, cluster_texture_regions
from forensic3d.inspection.review import review_template, save_review, apply_reference_labels

def make_quad():
    v=np.array([[0.,0.,0.],[1,0,0],[1,1,0],[0,1,0],[5,5,0],[6,5,0],[5.5,6,0]],float)
    f=np.array([[0,1,2],[0,2,3],[4,5,6]],int)
    return v,f

def test_topology_connected_and_boundary():
    v,f=make_quad();t=edge_topology(v,f)
    assert len(t['comps'])==2
    assert [x['face_count'] for x in t['comps']]==[2,1]
    assert len(t['boundary'])==7
    assert len(t['loops'])==2
    assert len(t['nm_vertices'])==0

def test_one_ring_point_contact():
    v=np.array([[0.,0.,0.],[1,0,0],[0,1,0],[-1,0,0],[0,-1,0]])
    f=np.array([[0,1,2],[0,3,4]])
    t=edge_topology(v,f)
    assert t['nm_vertices'].tolist()==[0]
    assert len(t['comps'])==2

def test_texture_mapping_and_provenance(tmp_path):
    v=np.array([[0.,0.,0],[1,0,0],[0,1,0]])
    f=np.array([[0,1,2]])
    # Red throughout: independent of UV y flip in this simple test.
    im=np.zeros((16,16,3),np.uint8);im[:]=[235,40,25]
    path=tmp_path/'sample.png';Image.fromarray(im).save(path)
    uv=np.array([[.2,.2],[.8,.2],[.5,.8]],float)
    t=edge_topology(v,f);b=base_features(v,f,t)
    tex,meta=texture_features(v,f,uv,np.array([[0,1,2]]),path,t,b)
    assert meta['uv_complete']
    assert np.all(tex['rgb'][0]==[235,40,25])

def test_review_hash_and_preserved_user_labels(tmp_path):
    v,f=make_quad();t=edge_topology(v,f)
    sha='abc'*20 + '1234'
    labels=review_template(sha,t['comps'],t['loops'],[])
    assert labels['items'][1]['label']=='UNCERTAIN'  # no specimen-specific automatic expert labels
    assert labels['items'][0]['label']=='UNCERTAIN' # main skull NOT entirely validated
    p=tmp_path/'labels.json';save_review(p,labels,sha)
    j=json.loads(p.read_text());j['items'][1]['label']='NATURAL_ANATOMY';p.write_text(json.dumps(j))
    save_review(p,labels,sha)
    assert json.loads(p.read_text())['items'][1]['label']=='NATURAL_ANATOMY'

def test_readonly_source(tmp_path):
    path=tmp_path/'test.obj';path.write_text('v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n')
    old=digest(path);a,b,uv,ft,mt=obj_read(path)
    assert len(a)==3 and len(b)==1
    assert digest(path)==old

def test_finite_geometry_features():
    v,f=make_quad();t=edge_topology(v,f);b=base_features(v,f,t)
    for k in ('quality','curvature','boundary_dist_approx'):
        assert np.all(np.isfinite(b[k]))

def test_basic_integrity_duplicates_and_nonmanifold_edges():
    from forensic3d.inspection.topology import basic_mesh_integrity
    v=np.array([[0.,0.,0],[1,0,0],[0,1,0],[0,0,1]])
    f=np.array([[0,1,2],[2,1,0],[0,1,3]])
    t=edge_topology(v,f);b=base_features(v,f,t);integ=basic_mesh_integrity(v,f,b)
    assert integ['duplicate_face_groups']==1
    assert integ['duplicate_extra_faces']==1
    assert t['edge_incidence_nonmanifold']==1


def test_synthetic_baseline_compatibility():
    from forensic3d.inspection.io import load_mesh
    src=ROOT/'tests'/'fixtures'/'synthetic_specimen_with_defects.ply'
    if not src.exists():return
    v,f,_,_,_=load_mesh(src);t=edge_topology(v,f)
    assert len(f)==1101
    assert len(t['comps'])==2
    assert len(t['boundary'])==32
    assert t['edge_incidence_nonmanifold']==3
    assert len(t['nm_vertices'])==0
