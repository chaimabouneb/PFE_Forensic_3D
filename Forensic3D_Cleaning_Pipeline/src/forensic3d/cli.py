"""Command line interface: inspect, export, label, texture-figure."""
import argparse
import json
from pathlib import Path
import numpy as np
from .inspection.io import load_mesh, digest
from .inspection.topology import edge_topology
from .inspection.visualize import make_ply, make_line_ply
from .inspection.pipeline import run
from .inspection.texture_figure import texture_crosscheck
from .inspection.review import label_region

def export_region(folder, region_id, mesh=None):
    folder=Path(folder);report=json.loads((folder/'inspection_v11.json').read_text())
    source=Path(mesh) if mesh else Path(report['source'])
    if not source.is_file():
        raise FileNotFoundError('Source mesh unavailable: provide --mesh <original OBJ>')
    if digest(source)!=report['sha256']:
        raise ValueError('Mesh SHA256 differs from inspection report')
    v,f,uv,ft,_=load_mesh(source);rid=region_id.upper()
    if rid.startswith('L'):
        topo=edge_topology(v,f)
        region=next((r for r in topo['loops'] if r['id']==rid),None)
        if region is None:raise ValueError('Unknown boundary loop '+rid)
        result=folder/f'REGION_{rid}_boundary.ply'
        make_line_ply(result,v,region['edges'],(255,0,0))
    else:
        data=np.load(folder/'face_data.npz')
        fields={'C':'component_id','R':'candidate_region_id','T':'texture_region_id'}
        if rid[0] not in fields:raise ValueError('Expected ID C###, L###, T### or R###')
        selected=data[fields[rid[0]]]==int(rid[1:])
        if not selected.any():raise ValueError('Region has no faces: '+rid)
        result=folder/f'REGION_{rid}_faces.ply'
        make_ply(result,v,f[selected],np.tile([245,55,20],(int(selected.sum()),1)))
    return result

def main(argv=None):
    ap=argparse.ArgumentParser(prog='forensic3d',description='Read-only forensic 3D mesh inspection')
    sub=ap.add_subparsers(dest='command',required=True)
    ins=sub.add_parser('inspect',help='run the inspector; input mesh never modified')
    ins.add_argument('mesh',type=Path);ins.add_argument('--texture',type=Path)
    ins.add_argument('--material-original',type=Path)
    ins.add_argument('--intersections',action='store_true')
    ins.add_argument('--seed-labels',type=Path,help='explicit reference annotations, hash checked')
    ins.add_argument('--out',type=Path,default=Path('outputs/inspection'))
    exp=sub.add_parser('export',help='export a labeled region for MeshLab')
    exp.add_argument('results',type=Path);exp.add_argument('region_id');exp.add_argument('--mesh',type=Path)
    lab=sub.add_parser('label',help='record an expert label without mesh edits')
    lab.add_argument('results',type=Path);lab.add_argument('region_id');lab.add_argument('label')
    lab.add_argument('--comment',default='');lab.add_argument('--by',default='expert')
    tex=sub.add_parser('texture-figure',help='create a 2D/3D UV-to-skull texture crosscheck PNG')
    tex.add_argument('mesh',type=Path);tex.add_argument('texture',type=Path);tex.add_argument('results',type=Path)
    args=ap.parse_args(argv)
    if args.command=='inspect':
        run(args.mesh,args.texture,args.out,args.intersections,material_original=args.material_original,seed_labels=args.seed_labels)
    elif args.command=='export': print('Exported',export_region(args.results,args.region_id,args.mesh))
    elif args.command=='label': print('Updated',label_region(args.results,args.region_id,args.label,args.comment,args.by))
    elif args.command=='texture-figure': print('Saved',texture_crosscheck(args.mesh,args.texture,args.results))
if __name__=='__main__':main()
