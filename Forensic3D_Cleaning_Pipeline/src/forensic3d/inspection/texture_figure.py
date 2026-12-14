"""Optional atlas-to-3D diagnostic figure; not an anatomical defect diagnosis."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from .io import obj_read, digest


def texture_crosscheck(mesh, texture, results):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    mesh=Path(mesh); texture=Path(texture); results=Path(results)
    report=json.loads((results/'inspection_v11.json').read_text(encoding='utf-8'))
    if digest(mesh)!=report['sha256']:
        raise ValueError('Source OBJ fingerprint differs from inspection report')
    if digest(texture)!=report['texture'].get('image_sha256'):
        raise ValueError('Texture fingerprint differs from the inspected image')
    v,f,uv,ft,_=obj_read(mesh)
    if len(uv)==0 or np.any(ft<0):
        raise ValueError('OBJ does not contain complete UV coordinate mapping')
    with np.load(results/'face_data.npz') as z:
        region=z['texture_region_id'].copy()
        if 'texture_rgb' not in z.files:
            raise ValueError('No sampled texture RGB: rerun inspector with --texture')
        rgb=z['texture_rgb'].copy()
        component=z['component_id'].copy()
    with Image.open(texture) as image:
        pix=np.asarray(image.convert('RGB').resize((800,800)))
    center=v[f].mean(axis=1)
    fig, axes=plt.subplots(2,2,figsize=(14,10),layout='constrained')
    palette=['#e31f59','#1196db','#f9a423','#ae42d7']
    sampled=np.arange(0,len(f),max(1,len(f)//50000))
    for ax,ab,title in ((axes[0,0],(0,2),'X-Z scanner coordinates'),(axes[0,1],(1,2),'Y-Z scanner coordinates')):
        ax.scatter(center[sampled,ab[0]],center[sampled,ab[1]],c=rgb[sampled]/255,s=.5,linewidths=0,rasterized=True)
        for i,color in enumerate(palette,1):
            pts=center[region==i]
            if len(pts):ax.scatter(pts[:,ab[0]],pts[:,ab[1]],c=color,s=1.2,label=f'T{i:03d}',rasterized=True)
        ax.set_title(title);ax.set_xlabel('XYZ'[ab[0]]+' (source units)');ax.set_ylabel('XYZ'[ab[1]]+' (source units)')
        ax.set_aspect('equal',adjustable='box');ax.legend(loc='best',fontsize=8)
    axes[1,0].imshow(pix);axes[1,0].set_title('Actual supplied image with UV-mapped T regions')
    for i,color in enumerate(palette[:3],1):
        u=uv[ft[region==i]].mean(axis=1)
        if len(u): axes[1,0].scatter(u[:,0]*800,(1-u[:,1])*800,s=.6,c=color,rasterized=True)
    axes[1,0].axis('off')
    ax=axes[1,1]
    for k,(mask,name) in enumerate(((component==1,'Main component'),(region==1,'T001'),(region==2,'T002'))):
        if np.any(mask):
            med=np.median(rgb[mask],axis=0)
            ax.bar(np.arange(3)+k*4,med,color=['#bf4c52','#57a974','#477fd5'])
            ax.text(k*4+1,264,name,ha='center',fontsize=9)
    ax.set_ylim(0,283);ax.set_xlim(-1,11);ax.set_xticks([]);ax.set_ylabel('Median sampled channel value (0-255)')
    ax.set_title('Approximate UV-to-face sampled color')
    fig.suptitle('Forensic3D | Texture mapped to the source skull | Review only',fontsize=16)
    output=results/'texture_crosscheck.png'
    fig.savefig(output,dpi=145);plt.close(fig)
    return output
