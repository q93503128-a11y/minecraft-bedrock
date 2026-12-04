from pathlib import Path
from PIL import Image, ImageDraw
import json, zipfile, io, shutil, tempfile, sys
ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'build'/'Bedrock-Lab-Topdown-v0.1.1.mcaddon'

def art(root):
    def save(rel,kind,pressed=False):
        im=Image.new('RGBA',(128,128));d=ImageDraw.Draw(im); white=(255,255,255,210 if pressed else 155)
        if kind=='frame':
            d.ellipse((5,5,122,122),fill=(12,21,29,30),outline=(255,255,255,105),width=3);d.ellipse((14,14,113,113),outline=(255,255,255,37),width=2)
            for x,y in [(64,10),(64,118),(10,64),(118,64)]:d.ellipse((x-2,y-2,x+2,y+2),fill=white)
        elif kind=='knob':d.ellipse((7,7,120,120),fill=(255,255,255,57),outline=white,width=5);d.ellipse((19,19,108,108),outline=(255,255,255,45),width=2)
        elif kind in ('fire','attack'):
            d.ellipse((6,6,121,121),fill=(15,20,26,100 if pressed else 48),outline=white,width=4)
            if kind=='fire':
                d.ellipse((43,43,85,85),outline=white,width=4)
                for a,b in [((64,30),(64,48)),((64,80),(64,98)),((30,64),(48,64)),((80,64),(98,64))]:d.line((a,b),fill=white,width=4)
            else:d.line((42,86,84,42),fill=white,width=8);d.line((36,69,59,92),fill=white,width=5)
        elif kind in ('pistol','burst','scatter'):
            im=Image.new('RGBA',(32,32));d=ImageDraw.Draw(im);edge=(29,36,45,255);metal=(110,135,153,255);light=(189,216,224,255);grip=(64,83,96,255)
            length={'pistol':19,'burst':26,'scatter':29}[kind];d.rectangle((2,10,length,16),fill=edge);d.rectangle((3,11,length-1,14),fill=metal);d.line((4,11,length-2,11),fill=light);d.polygon([(5,16),(12,16),(10,25),(5,25)],fill=grip);d.rectangle((length-3,12,length,14),fill=(85,204,214,255))
            if kind=='burst':d.polygon([(13,16),(18,16),(20,23),(15,23)],fill=edge)
            if kind=='scatter':d.rectangle((15,16,25,18),fill=grip)
        p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
    for name,kind in [('joystick_frame','frame'),('joystick_knob','knob'),('interact','fire'),('attack','attack'),('jump','hidden'),('sneak','hidden')]:
        save('textures/ui/'+name+'.png',kind)
        if kind not in ('frame','knob'):save('textures/ui/'+name+'_pressed.png',kind,True)
    for name in ['jump','jump_pressed','jump_dpad','jump_dpad_pressed','sneak','sneak_pressed','sneak_dpad','sneak_dpad_pressed']:save('textures/gui/controls/'+name+'.png','hidden')
    for name in ['pistol','burst','scatter']:save('textures/items/'+name+'.png',name)

def validate_camera():
    d=json.loads((ROOT/'BP/cameras/presets/topdown.json').read_text(encoding='utf-8'))
    c=d['minecraft:camera_preset']
    assert d['format_version']=='1.26.50'
    assert set(c)=={'identifier','inherit_from','radius','control_scheme','listener','starting_rot'}
    assert c['starting_rot']==[60,0] and c['inherit_from']=='minecraft:fixed_boom'
    assert c['control_scheme']=='camera_relative'

validate_camera()

def pack(folder):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob('*')):
            if f.is_file():
                if f.suffix=='.json':json.loads(f.read_text(encoding='utf-8'))
                i=zipfile.ZipInfo(f.relative_to(folder).as_posix(),(2026,12,4,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,f.read_bytes())
    return buf.getvalue()
with tempfile.TemporaryDirectory() as t:
    t=Path(t);shutil.copytree(ROOT/'BP',t/'BP');shutil.copytree(ROOT/'RP',t/'RP');art(t/'RP');OUT.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
        for name in ('BP','RP'):
            i=zipfile.ZipInfo(name+'.mcpack',(2026,12,4,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,pack(t/name))
    with zipfile.ZipFile(OUT) as z:
        assert z.testzip() is None
        for n in z.namelist():
            with zipfile.ZipFile(io.BytesIO(z.read(n))) as inner:assert inner.testzip() is None and 'manifest.json' in inner.namelist()
print(OUT)
