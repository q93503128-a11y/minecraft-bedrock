"""CPU preview for static Bedrock cuboids. Not a Minecraft player/camera emulator."""
import argparse,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
FACES={'north':(0,1,3,2),'south':(4,6,7,5),'west':(0,2,6,4),'east':(1,5,7,3),'up':(2,3,7,6),'down':(0,4,5,1)}
VERT=np.array([[x,y,z] for z in (0,1) for y in (0,1) for x in (0,1)],float)
def vec(v):
 a=np.array(v,float);return np.full(3,a) if a.ndim==0 else a

def transform(pivot,rotation=(0,0,0),position=(0,0,0),scale=1):
 x,y,z=np.radians(vec(rotation));cx,sx=np.cos(x),np.sin(x);cy,sy=np.cos(y),np.sin(y);cz,sz=np.cos(z),np.sin(z)
 rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
 # Conventional ZYX rotation, explicit preview approximation.
 m=np.eye(4);m[:3,:3]=rz@ry@rx@np.diag(vec(scale));p=vec(pivot);m[:3,3]=p+vec(position)-m[:3,:3]@p;return m

def meshes(geometry,pose):
 bones={b['name']:b for b in geometry['bones']};done={};visiting=set()
 def get(name):
  if name in done:return done[name]
  if name in visiting:raise ValueError('Bone cycle: '+name)
  visiting.add(name);b=bones[name];a=pose.get(name,{});p=b.get('pivot',[0,0,0]);rot=vec(b.get('rotation',[0,0,0]))+vec(a.get('rotation',[0,0,0]));m=transform(p,rot,a.get('position',[0,0,0]),a.get('scale',1))
  if b.get('parent'):m=get(b['parent'])@m
  visiting.remove(name);done[name]=m;return m
 for name,b in bones.items():
  for c in b.get('cubes',[]):
   o,s=vec(c['origin']),vec(c['size']);inf=float(c.get('inflate',0));v=o-inf+VERT*(s+2*inf)
   m=get(name)@transform(c.get('pivot',b.get('pivot',[0,0,0])),c.get('rotation',[0,0,0]));v=(m@np.column_stack([v,np.ones(8)]).T).T[:,:3]
   for face,ids in FACES.items():
    uv=c.get('uv',{});uv=uv.get(face) if isinstance(uv,dict) else None
    yield v[list(ids)],uv

def draw(geometry,pose,texture,size=420,zoom=10):
 # Orthographic view. UV center sampling (not full UV rasterization), per-pixel triangle depth.
 a=np.array([1,.62,1.45]);a/=np.linalg.norm(a);right=np.cross([0,1,0],a);right/=np.linalg.norm(right);up=np.cross(a,right);view=np.stack([right,-up,a]);pixels=np.full((size,size,3),27,np.uint8);depth=np.full((size,size),-np.inf);center=np.array([size/2,size/2])
 for v,uv in meshes(geometry,pose):
  p=v@view.T;p[:,:2]=p[:,:2]*zoom+center
  col=np.array([170,180,190],float)
  if uv and texture is not None:
   u,w=uv['uv'];du,dw=uv.get('uv_size',[1,1]);tx=int(np.clip(u+du/2,0,texture.width-1));ty=int(np.clip(w+dw/2,0,texture.height-1));rgba=texture.getpixel((tx,ty));
   if rgba[3]==0:continue
   col=np.array(rgba[:3],float)
  n=np.cross(v[1]-v[0],v[2]-v[0]);n=n/(np.linalg.norm(n) or 1);col=np.clip(col*(.65+.35*abs(n@np.array([.35,.8,.48]))),0,255).astype(np.uint8)
  for i,j,k in [(0,1,2),(0,2,3)]:
   t=p[[i,j,k]];lo=np.maximum(np.floor(t[:,:2].min(axis=0)).astype(int),0);hi=np.minimum(np.ceil(t[:,:2].max(axis=0)).astype(int),size-1)
   if np.any(lo>hi):continue
   xx,yy=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5);x0,y0=t[0,:2];x1,y1=t[1,:2];x2,y2=t[2,:2];d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
   if abs(d)<1e-9:continue
   b0=((y1-y2)*(xx-x2)+(x2-x1)*(yy-y2))/d;b1=((y2-y0)*(xx-x2)+(x0-x2)*(yy-y2))/d;b2=1-b0-b1;zz=b0*t[0,2]+b1*t[1,2]+b2*t[2,2];region=depth[lo[1]:hi[1]+1,lo[0]:hi[0]+1];mask=(b0>=-1e-8)&(b1>=-1e-8)&(b2>=-1e-8)&(zz>region);region[mask]=zz[mask];pixels[lo[1]:hi[1]+1,lo[0]:hi[0]+1][mask]=col
 im=Image.fromarray(pixels);d=ImageDraw.Draw(im);c=size//2;d.line((c-5,c,c+5,c),fill=(240,210,80));d.line((c,c-5,c,c+5),fill=(240,210,80));return im

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--geometry',type=Path,default=ROOT/'probe.geo.json');ap.add_argument('--animation',type=Path,default=ROOT/'probe.animation.json');ap.add_argument('--texture',type=Path,default=ROOT/'probe.png');ap.add_argument('--group',default='offset');ap.add_argument('--output',type=Path,default=ROOT/'preview.png');a=ap.parse_args();g=json.loads(a.geometry.read_text())['minecraft:geometry'][0];an=json.loads(a.animation.read_text())['animations'];tex=Image.open(a.texture).convert('RGBA') if a.texture.exists() else None;chosen=[(k,v['bones']) for k,v in an.items() if a.group in k]
 if not chosen:raise ValueError('No matching static animation')
 sz=350;sheet=Image.new('RGB',(3*sz,math.ceil(len(chosen)/3)*(sz+34)),(18,20,23));d=ImageDraw.Draw(sheet)
 for i,(key,pose) in enumerate(chosen):
  x=i%3*sz;y=i//3*(sz+34);sheet.paste(draw(g,pose,tex,sz,5), (x,y));d.text((x+10,y+sz+6),key.split('.')[-1]+'  (local space)',fill=(230,235,240))
 sheet.save(a.output);print(a.output)
if __name__=='__main__':main()
