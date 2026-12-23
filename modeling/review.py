"""Refresh local preview cache keys and check projected mesh bounds before review."""
import base64, struct, hashlib, json, math, re, sys
from pathlib import Path

base = Path(__file__).resolve().parent
web = base.parent/'world'
index = web/'index.html'
def stamp(match):
    path = web/match[1]
    key = hashlib.sha256(path.read_bytes()).hexdigest()[:10]
    return f'"{path.name}?v={key}"'


def validate(region):
    content=(web/(region+'-parts.js')).read_text()
    name,x,y,parts=json.loads(content[len('mountBlender('):-3])
    light=(web/(region+'-light.js')).read_text()
    # Detect stale lighting when a mesh was rebuilt without its matching render.
    encoded=light.split('data:image/png;base64,',1)[1].split('"',1)[0]
    png=base64.b64decode(encoded,validate=True)
    assert png==(base/(region+'.png')).read_bytes(),region
    cx,cy,w,h=json.loads(re.search(r'\[.*?\]',light)[0])
    pw,ph=struct.unpack('>II',png[16:24])
    assert pw*h==ph*w and pw>=4*w,region
    assert name==region and (cx,cy)==(x,y) and parts
    sine=math.sin(.263)
    cosine=math.cos(.263)
    paints=set()
    for label,xyz,triangles,runs in parts:
        vertices=base64.b64decode(xyz,validate=True)
        count=len(vertices)//6
        assert len(runs)%2==0 and sum(runs[::2])==count,label
        assert all(n>0 for n in runs[::2]) and all(0<=c<=0xffffff for c in runs[1::2]),label
        paints.update(runs[1::2])
        for dx,dz,dy in struct.iter_unpack('<hhh',vertices):
            assert abs(dx/32)<w/2 and abs(dy*sine/(16 if region=='car' else 32)-dz*cosine/32)<h/2,label
        data=base64.b64decode(triangles,validate=True)
        assert len(data)%(6 if count<65536 else 12)==0
        assert max(memoryview(data).cast('H' if count<65536 else 'I'),default=0)<count,label
    assert len(paints)>1,region
    print(name,len(parts),'meshes checked,',len(paints),'paints')

if '--check' in sys.argv:
    path=(web/'walk.js').read_text().strip()
    assert path.startswith('walkShadow(') and path.endswith(');')
    points=json.loads(path[len('walkShadow('):-2])
    assert points[0]==[923,721] and points[-1]==[1217,310]
    assert all(len(p)==2 and all(math.isfinite(x) for x in p) for p in points)

    for region in ('bridge','pittsburgh','hill','sf','car','nvidia'):
        validate(region)
for page in (index,web/'palettes.html',web/'rail-options.html',web/'apples.html'):
    page.write_text(re.sub(r'"([\w.-]+\.(?:js|css))(?:\?v=\w+)?"',stamp,page.read_text()))
