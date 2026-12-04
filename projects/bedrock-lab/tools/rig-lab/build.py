"""Independent Bedrock attachable calibration pack; stdlib only."""
from pathlib import Path
import json, zipfile, io, struct, zlib
ROOT=Path(__file__).resolve().parent
VERSION=[0,1,1]
NS='riglab'
BP='9c846baa-6a48-4e8d-9246-c28c32374f28'
RP='84e6e842-ad2e-44df-872a-81fb91388e62'
# Each group varies a single parameter. All values are hypotheses, not calibrated poses.
CASES={
 'offset': [([0,y,0],[0,0,0],1) for y in (0,-24,24,-12,12,-6,6,-18,18)],
 'rotate': [([0,-24,0],r,1) for r in ([0,0,0],[90,0,0],[-90,0,0],[180,0,0],[0,90,0],[0,-90,0],[0,0,90],[0,0,-90],[0,180,0])],
 'scale': [([0,-24,0],[0,0,0],s) for s in (.35,.5,.65,.8,1,1.2,1.4,1.6,2)]}
# The original probe: white pivot, red +X, green +Y, blue +Z. Unequal lengths.
COLORS=[(230,230,230),(230,62,62),(54,215,100),(65,135,250)]
CUBES=[([-1,-1,-1],[2,2,2],0),([0,-.45,-.45],[7,.9,.9],1),([-.45,0,-.45],[.9,10,.9],2),([-.45,-.45,0],[.9,.9,13],3)]
def png(w,h,pixels):
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+bytes(pixels[y*w*4:(y+1)*w*4]) for y in range(h))))+chunk(b'IEND',b'')
def js(x):return (json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()
def archive(files):
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  for name,data in sorted(files.items()):
   i=zipfile.ZipInfo(name,(2026,12,4,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,data)
 return out.getvalue()
def manifest(name,uid,mod,typ):
 d={'format_version':2,'header':{'name':f'Rig Lab v0.1.1 [{name}]','description':'Developer calibration only','uuid':uid,'version':VERSION,'min_engine_version':[1,26,50]},'modules':[{'type':typ,'uuid':mod,'version':VERSION}]}
 if typ=='data':d['dependencies']=[{'uuid':RP,'version':VERSION}]
 return d
def build():
 b={'manifest.json':js(manifest('BP',BP,'d72e36b6-7ea3-41d7-bf25-1ebba0284c58','data'))};p={'manifest.json':js(manifest('RP',RP,'9e4d6e33-77f2-4649-8d8f-e6086f397fbe','resources'))}
 tex=[]
 for y in range(16):
  for x in range(64):tex.extend((*COLORS[x//16],255))
 p['textures/entity/probe.png']=png(64,16,tex)
 pix=[]
 for y in range(16):
  for x in range(16):
   c=0 if abs(x-7)<=1 and abs(y-7)<=1 else 1 if y==7 and x>=7 else 2 if x==7 and y<=7 else 3 if x==y and x<=7 else -1
   pix.extend((*COLORS[c],255) if c>=0 else (0,0,0,0))
 p['textures/items/probe.png']=png(16,16,pix)
 p['textures/item_texture.json']=js({'resource_pack_name':NS,'texture_name':'atlas.items','texture_data':{'riglab_probe':{'textures':'textures/items/probe'}}})
 cubes=[{'origin':o,'size':s,'uv':{face:{'uv':[c*16,0],'uv_size':[16,16]} for face in ('north','south','east','west','up','down')}} for o,s,c in CUBES]
 geo={'format_version':'1.16.0','minecraft:geometry':[{'description':{'identifier':'geometry.riglab.probe','texture_width':64,'texture_height':16,'visible_bounds_width':6,'visible_bounds_height':6,'visible_bounds_offset':[0,1,0]},'bones':[{'name':'mount','pivot':[0,0,0],'binding':'q.item_slot_to_bone_name(context.item_slot)'},{'name':'probe','parent':'mount','pivot':[0,0,0],'cubes':cubes}]}]}
 p['models/entity/probe.geo.json']=js(geo); anim={}; rows=[]
 for group,cases in CASES.items():
  commands=[]
  for i,(pos,rot,scale) in enumerate(cases,1):
   key=f'{group}_{i:02}';ident=f'{NS}:{key}';a=f'animation.riglab.{key}'
   b[f'items/{key}.json']=js({'format_version':'1.21.90','minecraft:item':{'description':{'identifier':ident,'menu_category':{'category':'equipment'}},'components':{'minecraft:display_name':{'value':f'Rig {group} {i:02}'},'minecraft:icon':{'textures':{'default':'riglab_probe'}},'minecraft:max_stack_size':1,'minecraft:hand_equipped':True}}})
   anim[a]={'loop':True,'bones':{'mount':{'position':pos},'probe':{'rotation':rot,'scale':scale}}}
   p[f'attachables/{key}.json']=js({'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':ident,'materials':{'default':'entity_alphatest','enchanted':'entity_alphatest_glint'},'textures':{'default':'textures/entity/probe','enchanted':'textures/misc/enchanted_item_glint'},'geometry':{'default':'geometry.riglab.probe'},'animations':{'fp':a,'tp':a},'scripts':{'animate':[{'fp':'context.is_first_person'},{'tp':'!context.is_first_person'}]},'render_controllers':['controller.render.item_default']}}})
   commands.append(f'give @s {ident} 1');rows.append({'id':ident,'position':pos,'rotation':rot,'scale':scale})
  b[f'functions/rig/{group}.mcfunction']=('\n'.join(commands)+'\n').encode()
 b['functions/rig/quick.mcfunction']=b'give @s riglab:offset_01 1\n'
 p['animations/probe.animation.json']=js({'format_version':'1.8.0','animations':anim})
 for f in (b,p):
  for k,v in f.items():
   assert v and not k.startswith('/')
   if k.endswith('.json'):json.loads(v)
 assert len(rows)==27 and len(anim)==27
 out=ROOT/'Rig-Lab-v0.1.1.mcaddon';out.write_bytes(archive({'BP.mcpack':archive(b),'RP.mcpack':archive(p)}))
 (ROOT/'cases.json').write_bytes(js(rows));(ROOT/'probe.geo.json').write_bytes(js(geo));(ROOT/'probe.animation.json').write_bytes(p['animations/probe.animation.json']);(ROOT/'probe.png').write_bytes(p['textures/entity/probe.png'])
 with zipfile.ZipFile(out) as z:
  assert z.testzip() is None
  for k in z.namelist():
   with zipfile.ZipFile(io.BytesIO(z.read(k))) as q:assert q.testzip() is None and 'manifest.json' in q.namelist();print(k,len(q.namelist()))
 print(out)
if __name__=='__main__':build()
