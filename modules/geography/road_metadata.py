"""Keep scoped Overture road metadata separate from geometry and generated widths."""
import math

FIELDS=('road_flags','width_rules','level_rules','access_restrictions','connectors','subclass_rules','road_surface')
def source_key(points):
    h=14695981039346656037
    for point in points:
        for value in point:
            v=math.floor(value*1e7+.5)&0xffffffffffffffff
            for shift in range(0,64,8):
                h=((h^((v>>shift)&255))*1099511628211)&0xffffffffffffffff
    return f'{h:016x}'

def metadata(feature):
    p=feature.get('properties') or {}
    result={k:p[k] for k in FIELDS if p.get(k)}
    result['source_id']=p.get('id') or feature.get('id')
    result['kind']=p.get('class') or 'road'
    if p.get('names',{}).get('primary'):result['name']=p['names']['primary']
    if p.get('subclass'):result['subclass']=p['subclass']
    result['source_records']=[{'dataset':x.get('dataset'),'record_id':x.get('record_id'),'version':x.get('version'),'between':x.get('between')} for x in p.get('sources',[])]
    return result
