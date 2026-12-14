"""Regression tests for provenance, review, and missing texture handling."""
import json
from pathlib import Path
import numpy as np
import pytest
from forensic3d.inspection.io import obj_read, digest
from forensic3d.inspection.topology import edge_topology
from forensic3d.inspection.review import (
    review_template, apply_reference_labels, save_review, label_region)
from forensic3d.inspection.features import texture_features, base_features


def tiny_mesh(tmp_path):
    p=tmp_path/'three.obj'
    p.write_text('v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n',encoding='utf8')
    return p


def test_default_label_is_unreviewed(tmp_path):
    src=tiny_mesh(tmp_path);v,f,_,_,_=obj_read(src)
    topology=edge_topology(v,f)
    review=review_template(digest(src),topology['comps'],topology['loops'],[])
    assert all(r['label']=='UNCERTAIN' for r in review['items'])
    assert all(r['by']=='none' for r in review['items'])


def test_reference_hash_guard(tmp_path):
    source=tiny_mesh(tmp_path);v,f,_,_,_=obj_read(source)
    top=edge_topology(v,f)
    review=review_template(digest(source),top['comps'],top['loops'],[])
    seed=tmp_path/'wrong.json'
    seed.write_text(json.dumps({'input_sha256':'different','items':[]}))
    with pytest.raises(ValueError,match='SHA256'):
        apply_reference_labels(review,seed)


def test_run_fingerprint_protects_previous_labels(tmp_path):
    p=tmp_path/'expert_labels.json'
    first={'input_sha256':'sha','analysis_fingerprint':'texture_A','items':[
        {'id':'T001','type':'texture_region','label':'UNCERTAIN','by':'none'}]}
    save_review(p,first,'sha')
    edit=json.loads(p.read_text());edit['items'][0]['label']='NATURAL_ANATOMY'
    p.write_text(json.dumps(edit))
    save_review(p,first,'sha')
    assert json.loads(p.read_text())['items'][0]['label']=='NATURAL_ANATOMY'
    changed=dict(first,analysis_fingerprint='texture_B')
    with pytest.raises(ValueError,match='new --out'):
        save_review(p,changed,'sha')


def test_label_validation(tmp_path):
    p=tmp_path/'expert_labels.json'
    p.write_text(json.dumps({'allowed_labels':['UNCERTAIN','NATURAL_ANATOMY'],
        'input_sha256':'a', 'items':[{'id':'L001','type':'boundary_loop','label':'UNCERTAIN'}]}))
    with pytest.raises(ValueError,match='Unknown review label'):
        label_region(tmp_path,'L001','REMOVE_NOW')
    label_region(tmp_path,'L001','NATURAL_ANATOMY',comment='Natural')
    assert json.loads(p.read_text())['items'][0]['label']=='NATURAL_ANATOMY'


def test_missing_texture_not_zero_error(tmp_path):
    p=tiny_mesh(tmp_path);v,f,uv,ft,_=obj_read(p)
    top=edge_topology(v,f);features=base_features(v,f,top)
    tex,status=texture_features(v,f,uv,ft,None,top,features)
    assert tex is None and status['status']=='NOT_AVAILABLE'


def test_obj_nontriangle_rejected(tmp_path):
    p=tmp_path/'quad.obj'
    p.write_text('v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0\nf 1 2 3 4\n')
    with pytest.raises(ValueError,match='non-triangle'):
        obj_read(p)
