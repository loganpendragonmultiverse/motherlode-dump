"""Download or install a bounded Motherlode geography package. Standard Python only."""
from pathlib import Path
import argparse,hashlib,json,math,re,tempfile,urllib.request,zipfile,os

RELEASE='2026-09-23.1'
LIMIT=256*1024**2
SHA=re.compile(r'^[0-9a-f]{64}$')

def references(manifest):
    if manifest.get('schema')!=1 or manifest.get('zoom')!=16 or manifest.get('release')!=RELEASE or manifest.get('roads_complete') is not True:
        raise ValueError('Unsupported or incomplete road package')
    region=manifest.get('region','').split('/')
    if len(region)!=3 or region[0]!='14' or not all(x.isdigit() for x in region[1:]):
        raise ValueError('Invalid region identity')
    x,y=map(int,region[1:])
    if not (0<=x<16384 and 0<=y<16384):raise ValueError('Invalid region bounds')
    cells=manifest.get('cells',{})
    if not isinstance(cells,dict) or len(cells)>32:raise ValueError('Invalid cell count')
    result={}
    def add(ref,destination,maximum):
        h=ref.get('sha256','');size=ref.get('bytes',0)
        if not SHA.fullmatch(h) or type(size)!=int or not 0<size<=maximum:raise ValueError('Invalid object reference')
        name='objects/'+h+'.json'
        if name in result and result[name][0]!=size:raise ValueError('Conflicting object reference')
        result[name]=(size,destination+'/'+h+'.json')
    for key,ref in cells.items():
        fields=key.split('/')
        if len(fields)!=4 or fields[0] not in ('roads','buildings') or fields[1]!='16' or not all(v.isdigit() for v in fields[2:]):
            raise ValueError('Invalid cell key')
        cx,cy=map(int,fields[2:])
        if cx//4!=x or cy//4!=y:raise ValueError('Cell outside its region')
        add(ref,'WorldCells/v1',8_000_000)
    if 'cover' in manifest:add(manifest['cover'],'RegionCover/v1',150_000)
    if sum(v[0] for v in result.values())>LIMIT:raise ValueError('Package exceeds storage limit')
    return x,y,result

def read_url(url,maximum):
    with urllib.request.urlopen(url,timeout=40) as response:
        data=response.read(maximum+1)
    if len(data)>maximum:raise ValueError('Response exceeds object limit')
    return data

def check_object(name,raw,size):
    if len(raw)!=size or hashlib.sha256(raw).hexdigest()!=Path(name).stem:
        raise ValueError('Object size or SHA256 mismatch: '+name)
    value=json.loads(raw)
    if value.get('schema')!=1:raise ValueError('Unsupported object schema')

def download(lat,lon,output,*,base):
    from urllib.parse import urlsplit
    parsed=urlsplit(base)
    if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment: raise ValueError('Supply an explicit HTTP(S) dataset base URL without credentials')
    base=base.rstrip('/')+'/'
    if not(math.isfinite(lat) and math.isfinite(lon) and abs(lat)<85.05 and -180<=lon<=180):
        raise ValueError('Geography packages use Mercator coverage below 85.05 degrees')
    x=int((lon+180)%360/360*16384);y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*16384)
    raw=read_url(base+f'regions/14/{x}/{y}.json',65536);manifest=json.loads(raw)
    mx,my,refs=references(manifest)
    if (mx,my)!=(x,y):raise ValueError('Server returned another region')
    output=Path(output).resolve()
    if output.exists():raise FileExistsError('Choose a new package filename')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.region-download-',delete=False) as f:temp=Path(f.name)
    try:
        with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('region.json',raw)
            for name,(size,_) in refs.items():
                data=read_url(base+name,size);check_object(name,data,size);archive.writestr(name,data)
            archive.writestr('README.txt','Motherlode regional geography. Overture Maps Foundation and OpenStreetMap contributors. Transportation includes ODbL-1.0. ESA WorldCover coverage, when present, is CC BY 4.0. The region manifest retains source release, attribution and measured/inferred metadata. Generated buildings and vertical road profiles are estimates. Install with Tools/region_package.py into the selected game profile Saved directory.\n')
        os.replace(temp,output)
    finally:
        if temp.exists():temp.unlink()
    return {'region':manifest['region'],'objects':len(refs),'bytes':output.stat().st_size,'buildings_complete':manifest.get('buildings_complete',False),'package':str(output)}

def verified_contents(package):
    with zipfile.ZipFile(package) as archive:
        entries=archive.infolist();names=[x.filename for x in entries]
        if len(entries)>35 or len(names)!=len(set(names)) or sum(x.file_size for x in entries)>LIMIT+70000:
            raise ValueError('Invalid or oversized archive')
        if 'region.json' not in names or archive.getinfo('region.json').file_size>65536:raise ValueError('Missing bounded manifest')
        raw=archive.read('region.json');manifest=json.loads(raw);x,y,refs=references(manifest)
        if set(names)-set(refs)-{'region.json','README.txt'}:raise ValueError('Unexpected archive members')
        out={}
        for name,(size,destination) in refs.items():
            info=archive.getinfo(name)
            if info.file_size!=size:raise ValueError('Archive size mismatch')
            data=archive.read(info);check_object(name,data,size);out[destination]=data
        out[f'WorldRegions/v1/{x}-{y}.json']=raw
        return manifest,out

def install(package,saved):
    manifest,files=verified_contents(package) # Validate every byte before changing the profile.
    saved=Path(saved).resolve()
    if saved.name!='Saved':raise ValueError('Destination must be the selected game profile Saved directory')
    for name in files:
        target=saved/name
        if not target.resolve().is_relative_to(saved):raise ValueError('Destination leaves the profile')
        for parent in [target,*target.parents]:
            if parent==saved.parent:break
            if parent.is_symlink() or (hasattr(parent,'is_junction') and parent.is_junction()):raise ValueError('Profile cache must not contain linked directories')
    for folder,maximum in [('WorldCells/v1',256*1024**2),('RegionCover/v1',15*1024**2),('WorldRegions/v1',8*1024**2)]:
        root=saved/folder;existing=sum(p.stat().st_size for p in root.glob('*.json')) if root.exists() else 0
        added=sum(len(v)-(saved/k).stat().st_size if (saved/k).exists() else len(v) for k,v in files.items() if k.startswith(folder+'/'))
        if existing+added>maximum:raise ValueError('Install would exceed the '+folder+' cache budget')
    for name,raw in files.items():
        target=saved/name;target.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent,prefix='.region-',delete=False) as f:f.write(raw);temp=Path(f.name)
        try:os.replace(temp,target)
        finally:
            if temp.exists():temp.unlink()
    return {'region':manifest['region'],'objects':len(files)-1,'saved':str(saved),'state':'verified and installed'}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='command',required=True)
    d=sub.add_parser('download');d.add_argument('--base-url',required=True);d.add_argument('latitude',type=float);d.add_argument('longitude',type=float);d.add_argument('output',type=Path)
    i=sub.add_parser('install');i.add_argument('package',type=Path);i.add_argument('saved',type=Path)
    v=sub.add_parser('verify');v.add_argument('package',type=Path)
    a=ap.parse_args()
    if a.command=='download':result=download(a.latitude,a.longitude,a.output,base=a.base_url)
    elif a.command=='install':result=install(a.package,a.saved)
    else:
        manifest,files=verified_contents(a.package);result={'region':manifest['region'],'verified_files':len(files)}
    print(json.dumps(result,indent=2))
