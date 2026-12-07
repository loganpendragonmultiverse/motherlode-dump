"""Offline geographic cell publisher for the native position-driven loader.

Cell membership includes every bounding-box overlap; consumers must deduplicate
feature IDs. Original geometry is retained, not clipped at tile boundaries.
"""
import argparse, hashlib, json, math
from pathlib import Path

def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def tile(lat, lon, zoom):
    if not math.isfinite(lat) or not math.isfinite(lon) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
        raise ValueError('Invalid geographic coordinate')
    lat = max(-85.05112878, min(85.05112878, lat))
    n = 2 ** zoom
    return min(n-1, max(0, int((lon+180)/360*n))), min(n-1, max(0, int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)))

def longitude_ranges(west, east, zoom):
    """Inclusive column ranges for an unwrapped longitude interval."""
    n=2**zoom
    if east<west or east-west>360:raise ValueError('Invalid longitude interval')
    first=math.floor((west+180)/360*n);last=math.floor((east+180)/360*n)
    width=last-first+1
    if width>=n:return [(0,n-1)]
    first%=n;last=first+width-1
    return [(first,min(n-1,last))]+([(0,last-n)] if last>=n else [])

def memberships(points, zoom, region=None):
    if not points:raise ValueError('Empty geometry')
    if not isinstance(zoom,int) or not 0<=zoom<=20:raise ValueError('Unsupported zoom')
    pairs=[tile(p[0],p[1],zoom) for p in points]
    ymin,ymax=min(p[1] for p in pairs),max(p[1] for p in pairs)
    longitudes=sorted(p[1] for p in points)
    west,east=longitudes[0],longitudes[-1]
    if east-west>180:
        # The smallest circular interval represents short geometry at the seam.
        # Never expand a date-line crossing into a near-global bounding box.
        longitudes=sorted({(value+180)%360-180 for value in longitudes})
        gaps=[((longitudes[i+1] if i+1<len(longitudes) else longitudes[0]+360)-value,i) for i,value in enumerate(longitudes)]
        gap,index=max(gaps)
        west=longitudes[(index+1)%len(longitudes)];east=west+360-gap
    xranges=longitude_ranges(west,east,zoom)
    if region is not None:
        lat,lon=region['latitude'],region['longitude']
        tile(lat,lon,zoom)
        extent=region.get('half_extent_m',1300)
        if not math.isfinite(extent) or extent<=0:raise ValueError('Invalid region extent')
        dy=extent/111194.927;dx=min(180,dy/max(.01,math.cos(math.radians(lat))))
        _,bottom=tile(max(-90,lat-dy),lon,zoom);_,top=tile(min(90,lat+dy),lon,zoom)
        clip=longitude_ranges(lon-dx,lon+dx,zoom)
        xranges=[(max(a,c),min(b,d)) for a,b in xranges for c,d in clip if max(a,c)<=min(b,d)]
        ymin,ymax=max(ymin,top),min(ymax,bottom)
        if not xranges or ymin>ymax:return []
    count=sum(b-a+1 for a,b in xranges)*(ymax-ymin+1)
    if count>256:raise ValueError('Feature exceeds bounded cell budget')
    return sorted({f'{zoom}/{x}/{y}' for a,b in xranges for x in range(a,b+1) for y in range(ymin,ymax+1)})

def blob(root, data):
    sha=digest(data); path=root/'objects'/(sha+'.json')
    if path.exists():
        if digest(path.read_bytes())!=sha: raise ValueError('Existing object failed integrity check')
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        temp=path.with_suffix('.part');temp.write_bytes(data);temp.replace(path)
    return {'sha256':sha,'bytes':len(data),'path':'objects/'+sha+'.json'}

def build(source, output, zoom=16):
    if not 0<=zoom<=20: raise ValueError('Unsupported zoom')
    if output.exists(): raise ValueError('Use a fresh output directory')
    output.mkdir(parents=True, exist_ok=False)
    names=json.loads((source/'regions.json').read_text())
    if len(names)!=len(set(names)): raise ValueError('Duplicate region')
    manifest={'schema':1,'generator':'motherlode-world-cells/1','zoom':zoom,
              'coverage':'bounded imported extracts; not global coverage',
              'membership':'bbox overlap, uncut geometry; deduplicate feature IDs',
              'runtime_compatibility':'motherlode-geographic-cells/schema-1','regions':{},'cells':{},'sources':{}}
    cells={}; expected=set()
    for name in sorted(names):
        if not name.isalnum(): raise ValueError('Unsafe region name')
        raw=(source/(name+'.json')).read_bytes(); region=json.loads(raw)
        manifest['sources'][name]=digest(raw)
        meta={k:v for k,v in region.items() if k not in ('buildings','roads')}
        survey=source/(name+'-mesh.json')
        if survey.exists():meta['survey_blob']=blob(output,survey.read_bytes())
        manifest['regions'][name]=meta
        for kind in ('buildings','roads'):
            for item in region[kind]:
                source_id=item.get('source_id',item.get('id'))
                # Geometry fallback is deterministic but changes on source revision.
                identity=str(source_id) if source_id is not None else digest(encode(item))
                source_key=digest(encode([name,kind,identity]))
                # Multipart source objects may share a source ID. Preserve each
                # geometry; source_key remains available for later save migration.
                fid=digest(encode([source_key,item]))
                feature={'id':fid,'source_key':source_key,'kind':kind,'region':name,'data':item}
                keys=memberships(item['points'],zoom,region)
                if not keys:continue
                expected.add(fid)
                for key in keys:
                    bucket=cells.setdefault(key,{})
                    if fid in bucket and bucket[fid]!=feature:raise ValueError('Conflicting source identity')
                    bucket[fid]=feature
    seen=set()
    for key,features in sorted(cells.items()):
        seen.update(features)
        payload={'schema':1,'cell':key,'features':[features[k] for k in sorted(features)]}
        data=encode(payload)
        if len(data)>8_000_000:raise ValueError('Cell exceeds 8 MB budget')
        manifest['cells'][key]=dict(blob(output,data),features=len(features))
    if seen!=expected:raise ValueError('Feature coverage mismatch')
    manifest['unique_features']=len(expected)
    (output/'manifest.json').write_bytes(encode(manifest))
    verify(output)
    return manifest

def verify(root):
    manifest=json.loads((root/'manifest.json').read_bytes());seen=set()
    refs=list(manifest['cells'].values())+[v['survey_blob'] for v in manifest['regions'].values() if 'survey_blob' in v]
    for ref in refs:
        if len(ref['sha256'])!=64 or any(c not in '0123456789abcdef' for c in ref['sha256']) or ref['path']!='objects/'+ref['sha256']+'.json':raise ValueError('Unsafe object path')
        target=root/ref['path']
        if target.is_symlink() or not target.resolve().is_relative_to(root.resolve()): raise ValueError('Unsafe object path')
        data=target.read_bytes()
        if len(data)!=ref['bytes'] or digest(data)!=ref['sha256']:raise ValueError('Object integrity failure')
    for key,ref in manifest['cells'].items():
        data=json.loads((root/ref['path']).read_bytes())
        if data['cell']!=key or len(data['features'])!=ref['features']:raise ValueError('Cell metadata mismatch')
        for f in data['features']:
            if key not in memberships(f['data']['points'],manifest['zoom'],manifest['regions'][f['region']]):raise ValueError('Cell membership mismatch')
            seen.add(f['id'])
    if len(seen)!=manifest['unique_features']:raise ValueError('Feature count mismatch')
    return {'state':'passed','cells':len(manifest['cells']),'features':len(seen),'regions':len(manifest['regions'])}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--verify',action='store_true');a=p.parse_args()
    if a.verify:print(json.dumps(verify(a.output)))
    else:
        if not a.source:p.error('--source required')
        build(a.source,a.output);print(json.dumps(verify(a.output)))
