"""Convert the existing project-owned static cuboid geometry to MCP edit ops.
Only supports numeric static clips, per-face UV and one texture. Fail closed.
The original runtime pack remains authoritative; this is an editor/render roundtrip.
"""
import argparse, base64, json, math
from pathlib import Path

def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,v): p.write_text(json.dumps(v,indent=2)+"\n",encoding="utf-8")
def mirror(v): return [-v[0],v[1],v[2]]
def rot(v): return [-v[0],-v[1],v[2]]
def geo(rp): return read(rp/"models/entity/oracle.geo.json")["minecraft:geometry"][0]
def anim(rp): return read(rp/"animations/oracle.animation.json")["animations"]

def prepare(rp,out):
    g=geo(rp); d=g["description"]; ops=[]
    tex=base64.b64encode((rp/"textures/entity/oracle.png").read_bytes()).decode()
    ops.append(dict(op="add_texture",name="oracle.png",source="data:image/png;base64,"+tex,width=d["texture_width"],height=d["texture_height"]))
    seen=set()
    for b in g["bones"]:
        assert not (set(b)-{"name","pivot","parent","binding","rotation","cubes"})
        assert not b.get("parent") or b["parent"] in seen
        seen.add(b["name"])
        q=dict(op="add_group",name=b["name"],origin=mirror(b["pivot"]),rotation=rot(b.get("rotation",[0,0,0])))
        if b.get("parent"):q["parent"]=b["parent"]
        ops.append(q)
        for i,c in enumerate(b.get("cubes",[])):
            assert not (set(c)-{"origin","size","uv","pivot","rotation","inflate"})
            x,y,z=c["origin"]; a,h,l=c["size"]
            faces={}
            assert set(c["uv"])=={"north","south","east","west","up","down"}
            for f,v in c["uv"].items():
                assert set(v)=={"uv","uv_size"}
                u,t=v["uv"];du,dv=v["uv_size"]
                rect=[u+du,t+dv,u,t] if f in ("up","down") else [u,t,u+du,t+dv]
                faces[f]={"uv":rect,"texture":0}
            q=dict(op="add_cube",name=b["name"]+"_"+str(i),parent=b["name"],from_=[-x-a,y,z],to=[-x,y+h,z+l],box_uv=False,faces=faces)
            q["from"]=q.pop("from_")
            if "pivot" in c:q["origin"]=mirror(c["pivot"])
            if "rotation" in c:q["rotation"]=rot(c["rotation"])
            if "inflate" in c:q["inflate"]=c["inflate"]
            ops.append(q)
    for name,a in anim(rp).items():
        assert a.get("loop") is True and not (set(a)-{"loop","bones"})
        ops.append(dict(op="add_animation",name=name,length=0,loop="loop"))
        for bone,channels in a["bones"].items():
            for ch,v in channels.items():
                assert ch in ("rotation","position","scale")
                if isinstance(v,(int,float)):v=[v]*3
                assert len(v)==3 and all(isinstance(n,(int,float)) for n in v)
                v=mirror(v) if ch=="position" else rot(v) if ch=="rotation" else v
                ops.append(dict(op="set_keyframe",animation=name,bone=bone,channel=ch,time=0,value=v))
    write(out/"create.json",dict(file="oracle.bbmodel",format="bedrock",name="ORACLE",box_uv=False,resolution=dict(width=d["texture_width"],height=d["texture_height"])))
    write(out/"edit.json",dict(file="oracle.bbmodel",operations=ops))
def binding(rp,out):
    # MCP add_group does not expose bedrock_binding. Set only that native .bbmodel field.
    p=out/"oracle.bbmodel";d=read(p);bindings={b["name"]:b["binding"] for b in geo(rp)["bones"] if "binding" in b}
    for b in d["groups"]:
        if b["name"] in bindings:b["bedrock_binding"]=bindings.pop(b["name"])
    assert not bindings
    write(p,d)
def equal(a,b):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return math.isclose(a,b,abs_tol=1e-5)
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
    if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(equal(a[k],b[k]) for k in a)
    return a==b
def verify(rp,out):
    a=geo(rp);b=read(out/"oracle.geo.json")["minecraft:geometry"][0]
    for k in ("identifier","texture_width","texture_height"):assert a["description"][k]==b["description"][k],k
    assert equal(a["bones"],b["bones"]),"bone/cuboid/UV/binding mismatch"
    src=anim(rp);dst=read(out/"oracle.animation.json")["animations"]
    assert src.keys()==dst.keys()
    for k,x in src.items():
        y=dst[k];assert y["loop"] is True and x["bones"].keys()==y["bones"].keys()
        for bone,chs in x["bones"].items():
            assert chs.keys()==y["bones"][bone].keys()
            for ch,v in chs.items():
                if isinstance(v,(int,float)):v=[v]*3
                keys=y["bones"][bone][ch]
                assert len(keys)==1
                vals=next(iter(keys.values()))
                assert equal(v,[float(n) for n in vals]),(k,bone,ch,v,vals)
    report={"geometry":"PASS","bones":len(a["bones"]),"cubes":sum(len(b.get("cubes",[])) for b in a["bones"]),"static_clips":len(src),"scope":"editor roundtrip only; computed visible bounds excluded; player/camera/game client not tested"}
    write(out/"roundtrip.json",report);print(json.dumps(report))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["prepare","binding","verify"]);p.add_argument("rp",type=Path);p.add_argument("out",type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);globals()[a.mode](a.rp,a.out)
