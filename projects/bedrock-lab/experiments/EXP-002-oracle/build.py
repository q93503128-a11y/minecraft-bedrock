from pathlib import Path
import json, math, zipfile, io, subprocess, wave, struct, tempfile, random
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent; B=R/'BP'; P=R/'RP'; V=[0,1,0]; NS='lab_oracle'; ID=NS+':vx9'; OUT=R.parent/'Bedrock-Lab-ORACLE-v0.1.1.mcaddon'
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n' if not isinstance(x,str) else x,encoding='utf8')
def save(p,im):
 p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
bu='15a62d52-2a26-4dab-8a4e-2ea0102b516e';ru='a836f64b-49c8-4cc0-8cf6-a6d5b876ee74'
for root,uid,mod,typ in [(B,bu,'1c8851da-a836-43c1-9542-643b997fa63a','data'),(P,ru,'07c525c6-de57-4ed5-ac73-535c2d8375f1','resources')]:
 m={'format_version':2,'header':{'name':'VX-9 ORACLE v0.1.0 ['+root.name+']','description':'Bedrock Lab EXP-002','uuid':uid,'version':V,'min_engine_version':[1,26,50]},'modules':[{'type':typ,'uuid':mod,'version':V}]}
 if root==B:m['modules'].append({'type':'script','language':'javascript','entry':'scripts/main.js','uuid':'21d84ca4-ce4c-4a65-8ec5-1e0fc08bfed9','version':V});m['dependencies']=[{'uuid':ru,'version':V},{'module_name':'@minecraft/server','version':'2.11.0'}]
 write(root/'manifest.json',m)
write(B/'items/vx9.json',{'format_version':'1.21.90','minecraft:item':{'description':{'identifier':ID,'menu_category':{'category':'equipment'}},'components':{'minecraft:display_name':{'value':'VX-9 ORACLE'},'minecraft:icon':{'textures':{'default':'oracle_vx9'}},'minecraft:max_stack_size':1,'minecraft:hand_equipped':True,'minecraft:interact_button':'CHARGE','lab_oracle:trigger':{}}}})
write(P/'textures/item_texture.json',{'resource_pack_name':NS,'texture_name':'atlas.items','texture_data':{'oracle_vx9':{'textures':'textures/items/oracle'}}})
# Independent original fictional energy device. Per-face atlas tiles.
pal=[(27,36,39,255),(57,70,71,255),(98,115,113,255),(6,16,17,255),(96,255,129,255),(25,138,89,255),(187,222,191,255)]
tex=Image.new('RGBA',(128,32));d=ImageDraw.Draw(tex)
for i,c in enumerate(pal):
 x=i*16;d.rectangle((x,0,x+15,15),fill=c);d.line((x,0,x+15,0),fill=tuple(min(255,k+22) for k in c[:3])+(255,));d.line((x,15,x+15,15),fill=tuple(max(0,k-12) for k in c[:3])+(255,));d.line((x+2,3,x+12,3),fill=c)
save(P/'textures/entity/oracle.png',tex)
parts=[]
def cube(o,s,i,rot=None):
 q={'origin':o,'size':s,'uv':{f:{'uv':[i*16,0],'uv_size':[16,16]} for f in ['north','south','east','west','up','down']}}
 if rot:q.update({'pivot':[o[j]+s[j]/2 for j in range(3)],'rotation':rot})
 parts.append(q)
# Model is a fictional blocky sci-fi scanner/rail device; longitudinal axis -Z.
for o,s,i in [([-2,0,-9],[4,5,12],0),([-2.6,1,-8],[5.2,2,9],1),([-1.5,5,-7],[3,1,7],2),([-1.4,-4,-1],[2.8,4,2.7],3),([-2,0,3],[4,3,5],1),([-2.4,-.5,7],[4.8,4,1.4],3),([-1.4,1,-24],[2.8,2,15],3),([-2.1,.4,-24],[.9,3.4,15],1),([1.2,.4,-24],[.9,3.4,15],1),([-2.3,.1,-25],[4.6,4,2.1],0),([-2.6,1.4,-11],[.5,.7,10],4),([2.1,1.4,-11],[.5,.7,10],4),([-1,1.3,-23],[2,1.4,14],4),([-2.4,-1,-8],[4.8,1.4,6],0),([-2.1,-2.7,-7],[4.2,2,4],1),([-1.8,-2.8,-6.8],[.35,1.5,3.5],5),([1.45,-2.8,-6.8],[.35,1.5,3.5],5),([-1.2,5.8,-5],[2.4,2,4.5],0),([-2,6.1,-6],[4,2.2,1.5],1),([-1.5,6.45,-6.2],[3,1.5,.3],4),([-1.7,6.1,-.5],[3.4,2,1],2),([-1.1,6.4,.5],[2.2,1.3,.3],5),([-2.65,3.2,-6],[.3,.8,4.6],4),([2.35,3.2,-6],[.3,.8,4.6],4),([-2.65,2.2,-3],[.3,.8,1.4],6),([2.35,2.2,-3],[.3,.8,1.4],6)]:cube(o,s,i)
for z in [-21,-17,-13]:
 cube([-2.45,0,z],[4.9,4.2,.7],0);cube([-2.55,1.1,z+.05],[.25,1.6,.6],4);cube([2.3,1.1,z+.05],[.25,1.6,.6],4)
geo={'format_version':'1.16.0','minecraft:geometry':[{'description':{'identifier':'geometry.oracle.vx9','texture_width':128,'texture_height':32,'visible_bounds_width':6,'visible_bounds_height':6,'visible_bounds_offset':[0,1,0]},'bones':[{'name':'mount','pivot':[0,0,0],'binding':'q.item_slot_to_bone_name(context.item_slot)'},{'name':'device','parent':'mount','pivot':[0,0,0],'cubes':parts}]}]}
write(P/'models/entity/oracle.geo.json',geo)
write(P/'attachables/oracle.json',{'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':ID,'materials':{'default':'entity_alphatest','enchanted':'entity_alphatest_glint'},'textures':{'default':'textures/entity/oracle','enchanted':'textures/misc/enchanted_item_glint'},'geometry':{'default':'geometry.oracle.vx9'},'animations':{'fp':'animation.oracle.fp','tp':'animation.oracle.tp','aim':'animation.oracle.aim'},'scripts':{'animate':[{'fp':'context.is_first_person && !query.is_sneaking'},{'aim':'context.is_first_person && query.is_sneaking'},{'tp':'!context.is_first_person'}]},'render_controllers':['controller.render.item_default']}}})
write(P/'animations/oracle.animation.json',{'format_version':'1.8.0','animations':{k:{'loop':True,'bones':{'device':{'rotation':r,'position':p,'scale':s}}} for k,r,p,s in [('animation.oracle.fp',[0,0,0],[0,0,0],.72),('animation.oracle.tp',[0,0,0],[0,0,0],.55),('animation.oracle.aim',[0,0,0],[0,-24,0],.72)]}})
# Icon from orthographic model silhouette, original artwork.
im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
for q in parts:
 x,y,z=q['origin'];a,b,c=q['size'];i=q['uv']['north']['uv'][0]//16;d.rectangle((round(9+(z+25)*1.45),round(31-(y+b)*2.6),round(9+(z+c+25)*1.45),round(31-y*2.6)),fill=pal[i])
save(P/'textures/items/oracle.png',im)
# UI overlays: aspect 16:9 baseline, actual UI scales to viewport.
W,H=1600,900; im=Image.new('RGBA',(W,H),(2,12,8,218));d=ImageDraw.Draw(im);cx,cy=800,450;rad=391;d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill=(12,50,22,17),outline=(77,245,123,215),width=3)
g=(118,255,156,225);dim=(60,204,112,125);faint=(62,172,96,65)
for r in (374,357,308):d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=dim if r!=308 else faint,width=2)
for a in range(0,360,3):
 t=math.radians(a);r=367 if a%15==0 else 375;d.line((cx+math.cos(t)*r,cy+math.sin(t)*r,cx+math.cos(t)*386,cy+math.sin(t)*386),fill=g if a%15==0 else dim,width=2)
for k in range(-5,6):
 if k:d.line((cx+k*24,cy-5,cx+k*24,cy+5),fill=dim,width=2);d.line((cx-5,cy+k*24,cx+5,cy+k*24),fill=dim,width=2)
for a,b in [((cx-120,cy),(cx-14,cy)),((cx+14,cy),(cx+120,cy)),((cx,cy-100),(cx,cy-14)),((cx,cy+14),(cx,cy+100))]:d.line((a,b),fill=g,width=2)
d.ellipse((cx-3,cy-3,cx+3,cy+3),fill=g)
for side in [-1,1]:
 x=cx+side*163;d.line([(x,cy-45),(x+side*22,cy-45),(x+side*22,cy+45),(x,cy+45)],fill=dim,width=2)
 for k in range(4):
  y=200+k*49;start=295 if side<0 else 1305;end=397 if side<0 else 1203;d.line([(start,y),(end,y),(end+side*-23,y+23)],fill=dim,width=2);d.ellipse((start-3,y-3,start+3,y+3),fill=g)
font=ImageFont.load_default(size=25);small=ImageFont.load_default(size=17)
def label(x,y,t,f=font):d.text((x,y),t,font=f,fill=g)
label(72,70,'VX-9  /  ORACLE');label(72,108,'SPECTRAL OPTIC',small);label(72,143,'[ ACTIVE LINK ]',small);label(1255,70,'OPTIC / 04');label(1255,108,'ENERGY SYSTEM',small);label(1255,143,'[ LINK ACTIVE ]',small)
for x in (72,1255):d.line((x,174,x+240,174),fill=dim,width=2)
label(72,660,'SPECTRAL ARRAY',small);label(1255,660,'CAPACITOR',small)
for j in range(8):d.rectangle((72+j*22,695,86+j*22,709),outline=dim,width=2)
for j in range(5):d.line((1255,698+j*12,1435-j*18,698+j*12),fill=faint,width=2)
label(695,105,'OPTIC ACTIVE',small);label(699,765,'ANALYSIS LINK',small)
save(P/'textures/ui/oracle_scope.png',im)
# Conditional HUD: marker title, normal titles retained. Actionbar shows live readout.
marker='ORACLE // OPTIC'; bind=[{'binding_name':'#hud_title_text_string'},{'binding_type':'view','source_property_name':"(#hud_title_text_string = '"+marker+"')",'target_property_name':'#visible'}]
write(P/'ui/hud_screen.json',{'namespace':'hud','oracle_scope':{'type':'image','texture':'textures/ui/oracle_scope','size':['100%','100%'],'anchor_from':'center','anchor_to':'center','layer':5,'bindings':bind},'root_panel':{'modifications':[{'array_name':'controls','operation':'insert_front','value':{'oracle_scope@hud.oracle_scope':{}}}]},'hud_title_text/title_frame/title':{'modifications':[{'array_name':'bindings','operation':'insert_back','value':{'binding_type':'view','source_property_name':"(not (#text = '"+marker+"'))",'target_property_name':'#visible'}}]},'hud_title_text/title_frame/title_background':{'bindings':[{'binding_name':'#hud_title_text_string'},{'binding_type':'view','source_property_name':"(not (#hud_title_text_string = '"+marker+"'))",'target_property_name':'#visible'}]}})
# Mobile skin: actual verified vanilla paths, preserves jump/sneak functionality.
for name in ['joystick_frame','joystick_knob','attack','interact','jump','sneak']:
 for press in ([False] if name.startswith('joystick') else [False,True]):
  i=Image.new('RGBA',(128,128));d=ImageDraw.Draw(i);a=240 if press else 170;g=(101,255,148,a);f=(27,101,58,105)
  d.ellipse((6,6,121,121),fill=(3,22,12,88 if press else 48),outline=g,width=3)
  for t in [0,90,180,270]:d.arc((2,2,125,125),t+8,t+54,fill=g,width=4)
  d.ellipse((15,15,112,112),outline=f,width=2)
  if name=='joystick_frame':
   for t in range(0,360,45):
    a=math.radians(t);d.line((64+math.cos(a)*43,64+math.sin(a)*43,64+math.cos(a)*50,64+math.sin(a)*50),fill=g,width=2)
  elif name=='joystick_knob':d.regular_polygon((64,64,35),6,rotation=30,fill=(58,217,113,70),outline=g)
  elif name=='interact':d.polygon([(68,26),(42,66),(60,66),(54,101),(87,56),(67,56)],fill=g)
  elif name=='sneak':
   d.ellipse((48,48,80,80),outline=g,width=4)
   for x,y,u,v in [(34,34,1,1),(94,34,-1,1),(34,94,1,-1),(94,94,-1,-1)]:d.line([(x+u*17,y),(x,y),(x,y+v*17)],fill=g,width=4)
  elif name=='jump':d.line([(40,63),(64,38),(88,63)],fill=g,width=5);d.line((64,38,64,91),fill=g,width=5)
  else:d.line((42,87,84,42),fill=g,width=7);d.line((37,67,60,90),fill=g,width=5)
  save(P/('textures/ui/'+name+('_pressed' if press else '')+'.png'),i)
  if name in ['jump','sneak']:save(P/('textures/gui/controls/'+name+('_pressed' if press else '')+'.png'),i)
# Synthetic original sounds, no outside audio. ffmpeg encodes Vorbis.
for name,dur in [('optic',.23),('charge',1.12),('shot',.5),('cool',.32)]:
 with tempfile.TemporaryDirectory() as t:
  w=Path(t)/'sound.wav';rate=24000;rng=random.Random(9);data=[]
  for n in range(int(rate*dur)):
   t0=n/rate;u=t0/dur;env=min(1,u*30)*(1-u)**(.5 if name=='charge' else 2)
   if name=='charge':
    pulse=.52+.48*math.sin(2*math.pi*(5*t0+8*t0*t0))**2;env=min(1,u*10)*(.25+.75*u)*min(1,(1-u)*40);v=pulse*(.27*math.sin(2*math.pi*(95*t0+270*t0*t0))+.15*math.sin(2*math.pi*(380*t0+440*t0*t0)))+.08*math.sin(2*math.pi*52*t0)
   elif name=='shot':v=.52*math.sin(2*math.pi*(125*t0+17*(1-math.exp(-t0*25))))+.28*(rng.random()*2-1)*math.exp(-t0*9)
   else:v=.34*math.sin(2*math.pi*((650 if name=='optic' else 380)*t0-220*t0*t0))+.13*math.sin(2*math.pi*910*t0)
   data.append(int(max(-1,min(1,v*env))*32767))
  with wave.open(str(w),'wb') as f:f.setparams((1,2,rate,0,'NONE','not compressed'));f.writeframes(struct.pack('<'+'h'*len(data),*data))
  dest=P/f'sounds/oracle/{name}.ogg';dest.parent.mkdir(parents=True,exist_ok=True);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(w),'-c:a','libvorbis',str(dest)],check=True)
write(P/'sounds/sound_definitions.json',{'format_version':'1.14.0','sound_definitions':{'oracle.'+n:{'category':'player','sounds':['sounds/oracle/'+n]} for n in ['optic','charge','shot','cool']}})
# Simple emissive green particle, instantaneous positions for beam.
for name,color,size,life in [('beam',[.28,1,.4,1],.095,.12),('spark',[.65,1,.72,1],.18,.25)]:
 write(P/f'particles/{name}.json',{'format_version':'1.10.0','particle_effect':{'description':{'identifier':NS+':'+name,'basic_render_parameters':{'material':'particles_alpha','texture':'textures/particle/oracle_dot'}},'components':{'minecraft:emitter_rate_instant':{'num_particles':1},'minecraft:emitter_lifetime_once':{'active_time':.05},'minecraft:particle_lifetime_expression':{'max_lifetime':life},'minecraft:particle_appearance_billboard':{'size':[size,size],'facing_camera_mode':'lookat_xyz','uv':{'texture_width':16,'texture_height':16,'uv':[0,0],'uv_size':[16,16]}},'minecraft:particle_appearance_tinting':{'color':color}}}})
i=Image.new('RGBA',(16,16));d=ImageDraw.Draw(i);d.ellipse((1,1,14,14),fill=(130,255,160,95));d.ellipse((4,4,11,11),fill=(255,255,255,255));save(P/'textures/particle/oracle_dot.png',i)
import revision
for root in (B,P):
 for f in root.rglob('*.json'):json.loads(f.read_text(encoding='utf8'))
subprocess.run(['node','--input-type=module','--check'],input=(B/'scripts/main.js').read_bytes(),check=True)
def pack(root):
 f=io.BytesIO()
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
  for p in sorted(root.rglob('*')):
   if p.is_file():z.write(p,p.relative_to(root).as_posix())
 return f.getvalue()
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
 for root in (B,P):z.writestr(root.name+'.mcpack',pack(root))
with zipfile.ZipFile(OUT) as z:
 assert z.testzip() is None
 for n in z.namelist():
  with zipfile.ZipFile(io.BytesIO(z.read(n))) as q:assert q.testzip() is None and 'manifest.json' in q.namelist();print(n,len(q.namelist()))
print(OUT)
