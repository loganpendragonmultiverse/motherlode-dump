"""Keep building surfaces and one source LOD; never decimate mixed LOD shells."""
import collections, hashlib, json, math, zipfile
import xml.etree.ElementTree as ET
import numpy as np
import mapbox_earcut
from pyproj import Transformer

GML = '{http://www.opengis.net/gml}'

def local_name(tag):
    return tag.split('}')[-1]

def ring_points(ring):
    positions = ring.find(GML+'posList')
    if positions is not None and positions.text:
        values = list(map(float, positions.text.split()))
        if len(values) % 3:
            raise ValueError('CityGML positions must have three coordinates')
        points = list(zip(values[::3], values[1::3], values[2::3]))
    else:
        points = [tuple(map(float, p.text.split())) for p in ring.findall(GML+'pos') if p.text]
    clean = []
    for p in points:
        if len(p) != 3 or not all(map(math.isfinite, p)):
            raise ValueError('Invalid CityGML coordinate')
        if not clean or math.dist(clean[-1], p) > 1.e-6:
            clean.append(p)
    if len(clean) > 1 and math.dist(clean[0], clean[-1]) <= 1.e-6:
        clean.pop()
    return clean

def selected_surfaces(building):
    """Prefer LOD2; keep LOD1 only when no LOD2/3 representation exists."""
    by_lod = collections.defaultdict(list)
    def visit(node, lod=None, kind='unknown'):
        tag = local_name(node.tag)
        if tag in ('appearance', 'Appearance'):
            return
        if tag.startswith('lod') and len(tag) > 3 and tag[3].isdigit():
            lod = int(tag[3])
        if tag in ('RoofSurface','WallSurface','GroundSurface','ClosureSurface','FloorSurface','CeilingSurface','OuterFloorSurface','OuterCeilingSurface'):
            kind = tag
        if node.tag == GML+'Polygon':
            outer = node.find(GML+'exterior/'+GML+'LinearRing')
            if outer is not None:
                rings = [ring_points(outer)]
                rings += [ring_points(x) for x in node.findall(GML+'interior/'+GML+'LinearRing')]
                if all(len(r) >= 3 for r in rings):
                    by_lod[lod if lod is not None else 0].append((kind, rings))
            return
        for child in node:
            visit(child, lod, kind)
    visit(building)
    if not by_lod:
        return None, []
    lod = 2 if 2 in by_lod else max(by_lod)
    candidates = by_lod[lod]
    kinds = {kind for kind, _ in candidates}
    # CityGML may contain both a triangulated solid and a separately tessellated
    # semantic shell for the same LOD. Choose the complete semantic shell once.
    if 'RoofSurface' in kinds and 'WallSurface' in kinds:
        candidates = [(kind, rings) for kind, rings in candidates if kind != 'unknown']
    result, seen = [], set()
    for kind, rings in candidates:
        # Source solid references and semantic surfaces can repeat the same ring.
        signature = tuple(sorted(tuple(sorted(ring)) for ring in rings))
        if signature not in seen:
            seen.add(signature); result.append((kind, rings))
    return lod, result

def hole_triangles(rings):
    """Triangulate in the surface plane, retaining courtyard/window openings."""
    points = np.asarray([p for ring in rings for p in ring], dtype=np.float64)
    normal = np.zeros(3)
    for i in range(1, len(rings[0])-1):
        normal += np.cross(points[i]-points[0], points[i+1]-points[0])
    if np.linalg.norm(normal) < 1.e-8:
        return []
    flat = np.delete(points-points[0], int(np.argmax(np.abs(normal))), axis=1)
    ends = np.cumsum([len(r) for r in rings], dtype=np.uint32)
    indices = mapbox_earcut.triangulate_float64(flat, ends).reshape(-1, 3)
    faces=[]
    for t in indices:
        face=points[t]
        if np.dot(np.cross(face[1]-face[0],face[2]-face[0]),normal)<0:
            face=face[::-1]
        faces.append(face.tolist())
    return faces

def import_citygml(site, archive, epsg, source, output, radius=650., object_ids=None):
    name, lat, lon, _ = site
    transform = Transformer.from_crs(epsg, 4326, always_xy=True)
    scale = 111194.927; cosine = math.cos(math.radians(lat))
    objects = []; stats = collections.Counter()
    with zipfile.ZipFile(archive) as z:
        for path in sorted(n for n in z.namelist() if n.lower().endswith('.gml')):
            with z.open(path) as stream:
                for _, node in ET.iterparse(stream, events=('end',)):
                    if local_name(node.tag) != 'cityObjectMember':
                        continue
                    b = next(iter(node), None)
                    if b is None or local_name(b.tag) not in ('Building', 'Bridge'):
                        node.clear(); continue
                    first = b.find('.//'+GML+'posList')
                    if first is None or not first.text:
                        node.clear(); continue
                    first_xyz = list(map(float, first.text.split()[:3]))
                    first_lon, first_lat = transform.transform(*first_xyz[:2])
                    if (b.attrib.get(GML+'id','') not in object_ids if object_ids is not None else math.hypot((first_lon-lon)*cosine, first_lat-lat)*scale > radius):
                        node.clear(); continue
                    lod, surfaces = selected_surfaces(b)
                    polygons, kinds, source_points = [], [], []
                    for kind, rings in surfaces:
                        stats['source_surfaces'] += 1
                        source_points.extend(p for ring in rings for p in ring)
                        # Keep ordinary planar source rings. Only split rings with
                        # holes or very long outlines into topology-preserving faces.
                        faces = hole_triangles(rings) if len(rings)>1 or len(rings[0])>256 else [rings[0]]
                        if len(rings)>1: stats['surfaces_with_holes'] += 1
                        for face in faces:
                            points = []
                            for x,y,h in face:
                                ln,lt = transform.transform(x,y)
                                points.append([round((ln-lon)*scale*cosine,3),round((lat-lt)*scale,3),round(h,3)])
                            # East/south/up reflects source east/north/up. Reverse
                            # rings so the exterior normals still face outwards.
                            polygons.append(list(reversed(points)));kinds.append(kind)
                    if polygons:
                        objects.append({'id':b.attrib.get(GML+'id',''),'base':min(p[2] for p in source_points),'top':max(p[2] for p in source_points),'lod':lod,'polygons':polygons,'surface_types':kinds})
                        stats['objects'] += 1;stats['output_polygons'] += len(polygons);stats['lod'+str(lod)] += 1
                    node.clear()
    # Some exports repeat a building as separate LOD1 and LOD2 city objects.
    # Keep its most useful representation once instead of overlapping shells.
    unique = {}
    for obj in objects:
        key = obj['id'] or str(len(unique))
        old = unique.get(key)
        rank = lambda o: (o['lod']==2,o['lod'],len(o['polygons']))
        if old is None or rank(obj)>rank(old):
            unique[key]=obj
    stats['duplicate_object_shells_removed']=len(objects)-len(unique)
    objects=list(unique.values())
    stats['objects']=len(objects)
    stats['output_polygons']=sum(len(o['polygons']) for o in objects)
    for key in list(stats):
        if key.startswith('lod'):del stats[key]
    for obj in objects:stats['lod'+str(obj['lod'])]+=1
    if not objects:
        raise ValueError('No CityGML geometry in '+name)
    with open(archive,'rb') as f: source_hash=hashlib.file_digest(f,'sha256').hexdigest()
    result={'name':name,'latitude':lat,'longitude':lon,'source':source,'epsg':epsg,'sha256':source_hash,'conversion':{'revision':2,'method':'one source LOD with intact planar surfaces and preserved holes; no quadric decimation','statistics':dict(stats)},'objects':objects}
    output.write_text(json.dumps(result,separators=(',',':')))
    return dict(stats)
