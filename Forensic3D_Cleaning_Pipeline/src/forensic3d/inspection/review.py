"""Expert review persistence. Labels never cause mesh edits."""
import json
from pathlib import Path

ALLOWED = ('NATURAL_ANATOMY','CONFIRMED_UNWANTED','CONFIRMED_DEFECT',
           'ACCEPTED_UNCERTAIN','UNCERTAIN')

def review_template(sha, comps, loops, groups, texregions=()):
    items=[]
    for typ, regs in (('component',comps),('boundary_loop',loops),
                       ('candidate_region',groups),('texture_region',texregions)):
        for reg in regs:
            items.append({'id':reg['id'],'type':typ,'label':'UNCERTAIN',
                'by':'none','source':'algorithm','comment':'Not reviewed'})
    return {'schema':'forensic3d.review.v1', 'input_sha256':sha,
       'allowed_labels':list(ALLOWED),
       'note':'Labels are review evidence, never automatic edit authorization.',
       'items':items}

def apply_reference_labels(review, reference_path):
    """Seed C/L labels ONLY when the input OBJ SHA256 matches prior expert-reviewed skull.

    Deliberately exclude dynamic candidate/texture region IDs (R/T).
    """
    seed=json.loads(Path(reference_path).read_text(encoding='utf-8'))
    if seed.get('input_sha256') != review['input_sha256']:
        raise ValueError('Seed annotations belong to a different source mesh (SHA256 mismatch)')
    lookup={(x['type'],x['id']):x for x in seed.get('items',[])
            if x.get('type') in ('component','boundary_loop')}
    for item in review['items']:
        old=lookup.get((item['type'],item['id']))
        if old:
            item.update({k:old[k] for k in ('label','by','source','comment') if k in old})
    return review

def save_review(path,new,sha):
    path=Path(path)
    if path.exists():
        old=json.loads(path.read_text(encoding='utf-8'))
        if old.get('input_sha256')!=sha:
            raise ValueError('Existing expert labels belong to another source SHA256')
        if old.get('analysis_fingerprint') != new.get('analysis_fingerprint'):
            raise ValueError('Analysis/texture changed: choose a new --out folder to protect prior manual labels')
        prior={(it['type'],it['id']):it for it in old.get('items',[])}
        for item in new['items']:
            if (item['type'],item['id']) in prior:
                older=prior[(item['type'],item['id'])]
                item.update({k:older[k] for k in ('label','by','source','comment') if k in older})
    path.write_text(json.dumps(new,indent=2),encoding='utf-8')

def label_region(result_folder, region_id, label, comment='', by='expert'):
    folder=Path(result_folder); path=folder/'expert_labels.json'
    record=json.loads(path.read_text(encoding='utf-8'))
    if label not in ALLOWED: raise ValueError('Unknown review label: '+label)
    selected=[x for x in record['items'] if x['id']==region_id.upper()]
    if len(selected)!=1: raise ValueError('Unknown or ambiguous region ID: '+region_id)
    item=selected[0];item['label']=label;item['by']=by
    if comment: item['comment']=comment
    path.write_text(json.dumps(record,indent=2),encoding='utf-8')
    return item
