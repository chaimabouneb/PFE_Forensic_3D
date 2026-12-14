"""visualize module (read-only); refactored from validated inspector_v11.py.

Face IDs are zero based and always refer to the original input face order.
"""
import csv
import json
from pathlib import Path
import numpy as np
import trimesh

def make_ply(path,v,f,face_colors):
    colors=np.asarray(face_colors,np.uint8)
    tm=trimesh.Trimesh(vertices=v,faces=f,process=False)
    tm.visual.face_colors=np.c_[colors[:,:3],np.full(len(f),255,np.uint8)]
    tm.export(path,file_type='ply')

def make_line_ply(path,v,segments,color):
    """Vertices + edge element in ASCII PLY. MeshLab can open a polyline layer."""
    vids=np.unique(segments.ravel());remap={int(x):i for i,x in enumerate(vids)}
    with open(path,'w',encoding='ascii') as out:
        out.write('ply\nformat ascii 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nelement edge %d\nproperty int vertex1\nproperty int vertex2\nend_header\n'%(len(vids),len(segments)))
        for xyz in v[vids]:out.write(f'{xyz[0]} {xyz[1]} {xyz[2]} {color[0]} {color[1]} {color[2]}\n')
        for a,b in segments:out.write(f'{remap[int(a)]} {remap[int(b)]}\n')

def write_csv(path,items,fields):
    with open(path,'w',encoding='utf-8',newline='') as fh:
        wr=csv.DictWriter(fh,fieldnames=fields,extrasaction='ignore');wr.writeheader()
        for x in items:
            d={k:(','.join(f'{float(z):.4f}' for z in x[k]) if isinstance(x.get(k),np.ndarray) else x.get(k,'')) for k in fields}
            wr.writerow(d)

def report_html(path,report,src,v,f,score,flags,tex,top,groups):
    import html
    import plotly.graph_objects as go
    from plotly.offline import plot
    # Representative display only; full-res PLY overlays are authoritative
    sample=np.linspace(0,len(f)-1,min(len(f),19000),dtype=int)
    cf=np.clip(score[sample]/4,0,1)
    c=np.rint(220*(1-cf)).astype(int)
    colors=[f'rgb({int(200+55*s)},{int(203-150*s)},{int(208-190*s)})' for s in cf]
    fig=go.Figure(data=[go.Mesh3d(x=v[:,0],y=v[:,1],z=v[:,2],i=f[sample,0],j=f[sample,1],k=f[sample,2],
       facecolor=colors,opacity=1,flatshading=True,name='Risk score',hovertext=[f'Face {int(t)} | score {score[t]:.2f}' for t in sample],hoverinfo='text')])
    # Each boundary region gets its own toggleable trace: first two always visible.
    for j,lp in enumerate(top['loops']):
        se=lp['edges'];q=v[se];arr=np.full((3*len(q),3),np.nan);arr[0::3]=q[:,0];arr[1::3]=q[:,1]
        fig.add_trace(go.Scatter3d(x=arr[:,0],y=arr[:,1],z=arr[:,2],mode='lines',
          line=dict(color=['red','blue'][j] if j<2 else '#8e78c7',width=4 if j<2 else 2),
          visible=True if j<2 else 'legendonly',name=lp['id']+' boundary'))
    if len(top['comps'])>1:
        cs=top['comps'][1:];cxyz=np.stack([r['center'] for r in cs]);fig.add_trace(go.Scatter3d(
          x=cxyz[:,0],y=cxyz[:,1],z=cxyz[:,2],mode='markers',marker=dict(color='#14bfc8',size=5),
          text=[x['id']+f" ({x['face_count']} faces)" for x in cs],hoverinfo='text',name='Small components'))
    try:
        texture_regions=json.loads((Path(path).parent/'inspection_v11.json').read_text())['texture_pale_regions']
        if texture_regions:
            p=np.asarray([r['center'] for r in texture_regions]);fig.add_trace(go.Scatter3d(
                x=p[:,0],y=p[:,1],z=p[:,2],mode='markers',marker=dict(color='#e545d4',size=4),
                text=[r['id']+f" ({r['face_count']} faces)" for r in texture_regions],
                visible='legendonly',hoverinfo='text',name='Pale texture regions'))
    except Exception:pass
    if groups:
        g=groups[:100];p=np.stack([x['center'] for x in g]);fig.add_trace(go.Scatter3d(x=p[:,0],y=p[:,1],z=p[:,2],mode='markers',marker=dict(size=4,color='yellow'),
          text=[f"{x['id']} ({x['face_count']} faces; score {x['score_mean']:.2f})" for x in g],hoverinfo='text',name='Candidate region centers'))
    fig.update_layout(height=720,margin=dict(l=0,r=0,b=0,t=0),scene=dict(aspectmode='data'),legend=dict(orientation='h'))
    plotdiv=plot(fig,include_plotlyjs=True,output_type='div',config={'responsive':True})
    def card(name,txt):return f'<div class="card"><h3>{html.escape(name)}</h3><p>{html.escape(str(txt))}</p></div>'
    summary=report['summary'];head=''.join(card(k,v) for k,v in summary.items())
    data= '<!doctype html><html><head><meta charset="utf-8"><title>Forensic3D v1.1</title><style>body{margin:20px auto;max-width:1300px;font:14px/1.5 system-ui;background:#f4f5f7;color:#1b2430}h1{font-size:26px}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.card{background:white;border:1px solid #ddd;border-radius:10px;padding:12px}p{margin:0}h3{font-size:13px}</style></head><body>'
    data+='<h1>Forensic 3D Mesh Inspector v1.1 — review-only</h1><p>Original untouched. Colors indicate heuristic review candidates, not diagnosed bone defects. Face plot is subsampled. Full resolution provided as PLY and CSV.</p>'
    data+='<div class="grid">'+head+'</div>'+plotdiv
    data+='<h2>Texture provenance</h2><pre>'+html.escape(json.dumps(report['texture'],indent=2))+'</pre>'
    data+='<h2>Interpretation</h2><p>Natural open boundaries and confirmed unwanted components are preserved as expert labels, not automatically repaired. A filled artificial region can be topologically valid; color mismatch is evidence for review only.</p></body></html>'
    Path(path).write_text(data,encoding='utf-8')
