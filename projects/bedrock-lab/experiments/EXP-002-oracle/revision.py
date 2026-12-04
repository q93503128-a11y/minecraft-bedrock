from pathlib import Path
import json, math, sys
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent
B=R/'BP'; P=R/'RP'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
# Called after original asset generation, before packing. Idempotent for generated assets.
for p in [B/'manifest.json',P/'manifest.json']:
 d=load(p);d['header']['name']=d['header']['name'].replace('v0.1.0','v0.1.1');d['header']['version']=[0,1,1]
 for m in d['modules']:m['version']=[0,1,1]
 for dep in d.get('dependencies',[]):
  if 'uuid' in dep:dep['version']=[0,1,1]
 save(p,d)
# First-person pose is a candidate, not calibrated to an actual client.
p=P/'animations/oracle.animation.json';d=load(p);a=d['animations'];a['animation.oracle.fp']['bones']['device'].update(rotation=[-20,24,-12],position=[0,-5,1],scale=.54);a['animation.oracle.aim']['bones']['device'].update(rotation=[-20,24,-12],position=[0,-5,1],scale=.001);save(p,d)
# Square optic plus flexible opaque side strips; circle stays round on landscape displays.
S=1024;c=512;rad=408;green=(154,255,181,240);mid=(75,208,124,160);dark=(4,14,10,244)
for level in range(6):
 im=Image.new('RGBA',(S,S),dark);dr=ImageDraw.Draw(im);dr.ellipse((c-rad,c-rad,c+rad,c+rad),fill=(9,35,19,13),outline=mid,width=3)
 for r in [rad+15,rad-14]:dr.ellipse((c-r,c-r,c+r,c+r),outline=(60,130,94,115),width=2)
 for t in range(0,360,6):
  q=math.radians(t);r=rad-25 if t%30==0 else rad-10;dr.line((c+math.cos(q)*r,c+math.sin(q)*r,c+math.cos(q)*rad,c+math.sin(q)*rad),fill=green if t%30==0 else mid,width=2)
 for x,y,u,v in [(350,350,1,1),(674,350,-1,1),(350,674,1,-1),(674,674,-1,-1)]:dr.line([(x+u*30,y),(x,y),(x,y+v*30)],fill=mid,width=2)
 # dark outline ensures contrast against sky, fine center point.
 for x1,y1,x2,y2 in [(c-58,c,c-9,c),(c+9,c,c+58,c),(c,c-58,c,c-9),(c,c+9,c,c+58)]:
  dr.line((x1,y1,x2,y2),fill=(0,12,7,220),width=6);dr.line((x1,y1,x2,y2),fill=green,width=2)
 dr.ellipse((c-2,c-2,c+2,c+2),fill=green)
 font=ImageFont.load_default(size=25);sm=ImageFont.load_default(size=19)
 dr.text((512,70),'O R A C L E   /   VX-9',font=font,fill=green,anchor='mm')
 dr.text((512,930),'SPECTRAL OPTIC  /  '+'CAPACITOR',font=sm,fill=mid,anchor='mm')
 for i in range(5):
  x=412+i*42;dr.rounded_rectangle((x,873,x+32,884),radius=2,fill=green if i<level else (12,46,27,220),outline=mid,width=1)
 for side in [-1,1]:
  x=c+side*440
  for k in range(3):
   y=190+k*48;dr.line([(x,y),(x-side*24,y),(x-side*44,y+20)],fill=mid,width=2)
 im.save(P/f'textures/ui/oracle_scope_{level}.png')
(P/'textures/ui/oracle_scope.png').unlink(missing_ok=True)
Image.new('RGBA',(4,4),dark).save(P/'textures/ui/oracle_scope_edge.png')
markers=[f'ORACLE // OPTIC {i}' for i in range(6)]
expr='('+' or '.join(f"(#hud_title_text_string = '{m}')" for m in markers)+')'
def binding(e):return [{'binding_name':'#hud_title_text_string','binding_condition':'always'},{'binding_type':'view','source_property_name':e,'target_property_name':'#visible'}]
edge={'type':'image','texture':'textures/ui/oracle_scope_edge','size':['fill','100%'],'keep_ratio':False,'fill':True}
controls=[{'left_edge':edge}]
controls.append({'optic_square':{'type':'panel','size':['100%y','100%'],'controls':[{f'level_{i}':{'type':'image','texture':f'textures/ui/oracle_scope_{i}','size':['100%','100%'],'bindings':binding(f"(#hud_title_text_string = '{m}')")}} for i,m in enumerate(markers)]}})
controls.append({'right_edge':edge})
p=P/'ui/hud_screen.json';d=load(p);d['oracle_scope']={'type':'stack_panel','orientation':'horizontal','size':['100%','100%'],'layer':5,'bindings':binding(expr),'controls':controls}
# Retain old title suppression structure, expanded to all scope markers.
d['hud_title_text/title_frame/title']['modifications'][0]['value']['source_property_name']='(not ('+' or '.join(f"(#text = '{m}')" for m in markers)+'))'
d['hud_title_text/title_frame/title_background']['bindings']=binding('(not '+expr+')');save(p,d)
# More restrained frosted buttons, clear unique symbols; preserve native touch hitboxes.
for name in ['joystick_frame','joystick_knob','attack','interact','jump','sneak']:
 for pressed in ([False] if name.startswith('joystick') else [False,True]):
  im=Image.new('RGBA',(128,128));dr=ImageDraw.Draw(im);g=(188,255,207,245 if pressed else 215);sub=(91,199,133,175);bg=(6,21,15,155 if pressed else 100)
  dr.ellipse((7,7,120,120),fill=bg,outline=sub,width=2)
  for angle in (0,90,180,270):dr.arc((3,3,124,124),angle+10,angle+35,fill=g,width=4)
  if name=='joystick_frame':
   for angle in range(0,360,90):
    t=math.radians(angle);dr.line((64+math.cos(t)*45,64+math.sin(t)*45,64+math.cos(t)*52,64+math.sin(t)*52),fill=g,width=3)
  elif name=='joystick_knob':dr.ellipse((34,34,94,94),fill=(103,220,151,100),outline=g,width=3)
  elif name=='sneak':
   dr.ellipse((43,43,85,85),outline=g,width=3)
   for a,b in [((64,30),(64,48)),((64,80),(64,98)),((30,64),(48,64)),((80,64),(98,64))]:dr.line((a,b),fill=g,width=4)
  elif name=='interact':dr.polygon([(69,30),(46,66),(62,66),(58,97),(85,55),(69,55)],fill=g)
  elif name=='jump':dr.line([(43,60),(64,39),(85,60)],fill=g,width=5);dr.line((64,40,64,88),fill=g,width=4)
  else:dr.line((43,84,85,42),fill=g,width=6);dr.line((38,67,58,87),fill=g,width=4)
  filename=name+('_pressed' if pressed else '')+'.png';im.save(P/'textures/ui'/filename)
  if name in ('jump','sneak'):im.save(P/'textures/gui/controls'/filename)
