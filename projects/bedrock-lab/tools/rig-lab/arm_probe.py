"""Developer-only visibility probe; retains exact v0.1.0 item geometry."""
import argparse, io, json, zipfile
from pathlib import Path

VERSION = [0, 1, 1]
CONTROLLER = 'controller.render.player.first_person'
MATCH = "query.is_item_name_any('slot.weapon.mainhand', 'rigpose:preview')"


def read_zip(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
        return {n: z.read(n) for n in z.namelist()}


def write_zip(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for k, v in sorted(files.items()):
            i = zipfile.ZipInfo(k, (2026, 12, 4, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, v)
    return buf.getvalue()


def encode(d):
    return (json.dumps(d, indent=2) + '\n').encode()


def patch_manifest(files):
    m = json.loads(files['manifest.json'])
    assert m['header']['version'] == [0, 1, 0]
    m['header']['version'] = VERSION
    m['header']['name'] = m['header']['name'].replace('v0.1.0', 'v0.1.1')
    for x in m['modules'] + m.get('dependencies', []):
        x['version'] = VERSION
    files['manifest.json'] = encode(m)


def patch_controller(vanilla):
    # Require current reference as input, do not vendor the vanilla RP.
    import copy
    c = copy.deepcopy(vanilla['render_controllers'][CONTROLLER])
    for bone in ('rightArm', 'rightSleeve'):
        rows = [x for x in c['part_visibility'] if bone in x]
        assert len(rows) == 1 and isinstance(rows[0][bone], str)
        rows[0][bone] = f"({rows[0][bone]}) || {MATCH}"
    return {'format_version': vanilla['format_version'], 'render_controllers': {CONTROLLER: c}}


def build(source, vanilla, output):
    a = read_zip(source.read_bytes())
    bp, rp = read_zip(a['BP.mcpack']), read_zip(a['RP.mcpack'])
    before = dict(rp)
    patch_manifest(bp)
    patch_manifest(rp)
    key = 'render_controllers/rigpose_player.render_controllers.json'
    rp[key] = encode(patch_controller(json.loads(vanilla.read_text())))
    assert all(rp[k] == v for k, v in before.items() if k != 'manifest.json')
    output.write_bytes(write_zip({'BP.mcpack': write_zip(bp), 'RP.mcpack': write_zip(rp)}))
    check = read_zip(output.read_bytes())
    for data in check.values():
        for k, v in read_zip(data).items():
            if k.endswith('.json'):
                json.loads(v)
    print('PASS: unchanged geometry, conditional arm visibility, manifest versions, JSON/ZIP integrity')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('vanilla', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    build(a.source, a.vanilla, a.output)
