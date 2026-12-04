"""Approximate screen-space calibration for Bedrock static cuboid attachables.
No engine or camera emulation. Uses a confirmed neutral-pose screenshot.
"""
import argparse, io, json, zipfile, copy
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OBS={'size':[1536,709],'pivot':[1148,286],'ends':[[1070,361],[1158,397],[1368,392]],'lengths':[7,10,13],'item':'riglab:offset_01'}
VERSION=[0,1,0]

def fit(obs):
    return (np.array(obs['ends'],float)-obs['pivot']).T/np.array(obs['lengths'])

def candidate(obs, anchor, scale):
    a=fit(obs)
    # Screen +Y down; preserve original long axis, flip vertical and lateral.
    r=np.diag([-1.,-1.,1.])
    t=np.linalg.pinv(a)@(np.array(anchor)-obs['pivot'])
    return a,r,t,float(scale)

def bake(geometry,r,t,s):
    g=copy.deepcopy(geometry)
    assert len(g['bones'])==2 and g['bones'][1]['parent']==g['bones'][0]['name']
    for b in g['bones']:
        assert b.get('pivot',[0,0,0])==[0,0,0] and not b.get('rotation')
    # Only uniform scale, diagonal signs and unrotated cubes supported.
    for c in g['bones'][1]['cubes']:
        assert not c.get('rotation') and not c.get('inflate')
        assert isinstance(c['uv'],dict) and len({json.dumps(v,sort_keys=True) for v in c['uv'].values()})==1, 'only identical flat UV per face supported'
        o=np.array(c['origin']);e=o+c['size'];lo=np.minimum(r@o,r@e)*s+t;hi=np.maximum(r@o,r@e)*s+t
        c['origin']=np.round(lo,5).tolist();c['size']=np.round(hi-lo,5).tolist()
    g['description']['identifier']='geometry.rigpose.preview'
    return g

def manifest(name,uid,mid,kind,dep=None):
    m={'format_version':2,'header':{'name':f'Rig Pose Preview v0.1.0 [{name}]','description':'Independent developer preview','uuid':uid,'version':VERSION,'min_engine_version':[1,26,50]},'modules':[{'type':kind,'uuid':mid,'version':VERSION}]}
    if dep:m['dependencies']=[{'uuid':dep,'version':VERSION}]
    return m

def pack(files):
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for k,v in sorted(files.items()):
            info=zipfile.ZipInfo(k,(2026,12,4,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,v if isinstance(v,bytes) else json.dumps(v,indent=2).encode())
    return out.getvalue()

def preview(g,obs,a,path):
    w,h=obs['size'];im=Image.new('RGB',(w,h),(30,42,48));d=ImageDraw.Draw(im)
    d.rectangle((0,h//2,w,h),fill=(35,50,46));d.line((0,h//2,w,h//2),fill=(72,94,86),width=2)
    d.line((w//2-13,h//2,w//2+13,h//2),fill='white',width=2);d.line((w//2,h//2-13,w//2,h//2+13),fill='white',width=2)
    for c in g['bones'][1]['cubes']:
        o=np.array(c['origin']);s=np.array(c['size']);v=np.array([o+s*np.array([x,y,z]) for z in (0,1) for y in (0,1) for x in (0,1)])
        pts=v@a.T+obs['pivot'];
        for i in range(8):
            for j in (i^1,i^2,i^4):
                if i<j:d.line([tuple(pts[i]),tuple(pts[j])],fill=(100,220,155),width=2)
    d.text((24,24),'AFFINE SCREEN PROXY / NOT GAME RENDER',fill='white',font_size=22)
    im.save(path)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source',type=Path,help='existing ORACLE v0.1.1 mcaddon');ap.add_argument('--out',type=Path,default=Path('.'));ap.add_argument('--anchor',type=float,nargs=2,default=[1090,550]);ap.add_argument('--scale',type=float,default=.65);args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    if not 0<args.scale<=2:raise ValueError('scale outside preview bounds')
    with zipfile.ZipFile(args.source) as z:
        with zipfile.ZipFile(io.BytesIO(z.read('RP.mcpack'))) as rp:
            raw=json.loads(rp.read('models/entity/oracle.geo.json'));tex=rp.read('textures/entity/oracle.png');icon=rp.read('textures/items/oracle.png')
    g=raw['minecraft:geometry'][0];a,r,t,s=candidate(OBS,args.anchor,args.scale);baked=bake(g,r,t,s)
    assert np.allclose(a@t+OBS['pivot'],args.anchor);assert np.linalg.det(r)>0
    bp='8be3f23d-0f5a-4894-8d21-6cdd147dc719';rp='42d43632-4e9f-4c30-8699-4d27dc64dabc';ident='rigpose:preview'
    B={'manifest.json':manifest('BP',bp,'3b391c03-a9f7-43c4-96e4-6b5288cb2fbd','data',rp),'items/preview.json':{'format_version':'1.21.90','minecraft:item':{'description':{'identifier':ident,'menu_category':{'category':'equipment'}},'components':{'minecraft:display_name':{'value':'Rig Pose Preview'},'minecraft:icon':{'textures':{'default':'rigpose_preview'}},'minecraft:max_stack_size':1,'minecraft:hand_equipped':True}}}}
    # Separate preview pack, no camera/HUD/gameplay code. Neutral attachable binding.
    R={'manifest.json':manifest('RP',rp,'6ec4f851-b0d1-4723-8070-c2bf112cd862','resources'),'models/entity/preview.geo.json':{'format_version':raw['format_version'],'minecraft:geometry':[baked]},'textures/entity/preview.png':tex,'textures/items/preview.png':icon,'textures/item_texture.json':{'resource_pack_name':'rigpose','texture_name':'atlas.items','texture_data':{'rigpose_preview':{'textures':'textures/items/preview'}}},'attachables/preview.json':{'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':ident,'materials':{'default':'entity_alphatest','enchanted':'entity_alphatest_glint'},'textures':{'default':'textures/entity/preview','enchanted':'textures/misc/enchanted_item_glint'},'geometry':{'default':'geometry.rigpose.preview'},'render_controllers':['controller.render.item_default']}}}}
    out=args.out/'Rig-Pose-Preview-v0.1.0.mcaddon';out.write_bytes(pack({'BP.mcpack':pack(B),'RP.mcpack':pack(R)}))
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for n in z.namelist():
            with zipfile.ZipFile(io.BytesIO(z.read(n))) as q:
                assert q.testzip() is None
                for k in q.namelist():
                    if k.endswith('.json'):json.loads(q.read(k))
    result={'observation':OBS,'affine_matrix':a.tolist(),'rotation_signs':r.diagonal().tolist(),'translation':t.tolist(),'scale':s,'anchor':args.anchor,'limitations':'single screenshot affine estimate; depth, exact engine projection and hand fit unknown; not final 3D pose'}
    (args.out/'calibration.json').write_text(json.dumps(result,indent=2)+'\n');preview(baked,OBS,a,args.out/'pose-proxy.png');print(json.dumps(result,indent=2));print(out)
if __name__=='__main__':main()
