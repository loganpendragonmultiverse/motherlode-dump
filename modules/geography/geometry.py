import hashlib,json,math
from build_world_cells import encode,digest
from road_metadata import metadata

def bounds(x,y,zoom=14):
 if type(zoom) is not int or not 0<=zoom<=20: raise ValueError('Unsupported zoom')
 n=2**zoom
 if not isinstance(x,int) or not isinstance(y,int) or not 0<=x<n or not 0<=y<n:raise ValueError('Invalid region coordinate')
 def lat(v):return math.degrees(math.atan(math.sinh(math.pi*(1-2*v/n))))
 return x/n*360-180,lat(y+1),(x+1)/n*360-180,lat(y)
def numeric(value):return int(hashlib.sha256(value.encode()).hexdigest()[:8],16)&0x7fffffff
def normalized(feature,kind,stats,release='unspecified'):
 if kind not in ('roads','buildings'):raise ValueError('Unknown layer')
 a=feature.get('properties') or {};g=feature.get('geometry') or {};coords=g.get('coordinates',[]);sid=str(a.get('id') or feature.get('id') or '')
 if not sid:return []
 result=[]
 if kind=='roads':
  if a.get('subtype')!='road' or g.get('type')!='LineString':return []
  if not 2<=len(coords)<=4096:stats['oversize_geometry']+=1;return []
  points=[[round(v[1],7),round(v[0],7)] for v in coords]
  # Scoped widths, bridge/tunnel flags, levels and source connectors travel with
  # their road, rather than requiring an installer-wide metadata update.
  data={'points':points,'kind':a.get('class') or 'road','source_id':sid,'metadata':json.loads(json.dumps(metadata(feature)))}
  result.append((sid,data))
 else:
  polygons=[coords] if g.get('type')=='Polygon' else coords if g.get('type')=='MultiPolygon' else []
  for part,poly in enumerate(polygons):
   if not poly or not 4<=len(poly[0])<=512:stats['oversize_geometry']+=1;continue
   if len(poly)>1:stats['courtyard_footprints_deferred']+=1;continue
   points=[[round(v[1],7),round(v[0],7)] for v in poly[0]]
   h=a.get('height');measured=isinstance(h,(int,float)) and math.isfinite(h)
   if not measured:h=(a.get('num_floors') or 3)*3.2
   if not isinstance(h,(int,float)) or not math.isfinite(h):stats['invalid']+=1;continue
   ident=sid+'/'+str(part)
   minimum=a.get('min_height');minimum=minimum if isinstance(minimum,(int,float)) and math.isfinite(minimum) and minimum>=0 else None
   result.append((ident,{'id':numeric(ident),'source_id':sid,'part':part,'points':points,'height':max(3.,min(600.,float(h))),'height_measured':measured,'min_height':minimum,'is_underground':a.get('is_underground') is True,'num_floors':a.get('num_floors'),'roof_shape':a.get('roof_shape'),'class':a.get('class'),'source_release':release}))
 for ident,data in result:
  if any(not all(isinstance(v,(int,float)) and math.isfinite(v) for v in pair) or abs(pair[0])>90 or abs(pair[1])>180 for pair in data['points']):stats['invalid']+=1;continue
  yield {'id':digest(encode([kind,ident])),'source_key':sid,'kind':kind,'region':'Overture-'+release,'data':data}
