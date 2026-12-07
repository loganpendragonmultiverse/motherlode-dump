import json, os, tempfile, unittest
from collections import Counter
from pathlib import Path
from build_world_cells import build,verify,memberships,encode,digest,tile
from geometry import normalized,bounds
from road_metadata import source_key
from retention import plan_packages

class Geography(unittest.TestCase):
 def test_date_line(self):
  cells=memberships([(0,179.9),(0,-179.9)],8)
  self.assertEqual(set(cells),{'8/255/128','8/0/128'})
  self.assertEqual(memberships([(0,15)],8,{'latitude':40,'longitude':10}),[])
 def test_limits(self):
  with self.assertRaises(ValueError): memberships([(0,0),(60,100)],16)
  with self.assertRaises(ValueError): tile(float('nan'),0,8)
  self.assertEqual(bounds(0,0,0)[::2],(-180,180))
 def test_normalize(self):
  stats=Counter()
  f={'id':'test','properties':{'subtype':'road','class':'track','connectors':['a']},'geometry':{'type':'LineString','coordinates':[[2,1],[2.1,1.1]]}}
  item=list(normalized(f,'roads',stats))[0]['data']
  self.assertEqual(item['points'][0],[1,2]); self.assertEqual(item['metadata']['connectors'],['a'])
  self.assertNotEqual(source_key(item['points']),source_key(item['points'][::-1]))
  ring=[[0,0],[1,0],[0,1],[0,0]]
  f.update(geometry={'type':'Polygon','coordinates':[ring]},properties={'num_floors':4})
  self.assertAlmostEqual(list(normalized(f,'buildings',stats))[0]['data']['height'],12.8)
  f['geometry']['coordinates'].append(ring)
  self.assertFalse(list(normalized(f,'buildings',stats)));self.assertEqual(stats['courtyard_footprints_deferred'],1)
 def test_package_and_tamper(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t); (root/'regions.json').write_text('["Demo"]')
   (root/'Demo.json').write_bytes(encode({'latitude':0,'longitude':0,'buildings':[],'roads':[{'id':'r','points':[[0,0],[0.0001,0.0001]]}]}))
   out=root/'pack'; m=build(root,out);self.assertEqual(verify(out)['features'],1)
   obj=out/next(iter(m['cells'].values()))['path']; obj.write_bytes(b'corrupt')
   with self.assertRaises(ValueError):verify(out)
 def test_read_only_retention(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t); obj=root/'objects'; obj.mkdir()
   sha=digest(b'x'); (obj/(sha+'.json')).write_bytes(b'x')
   reg=root/'regions/14/0'; reg.mkdir(parents=True)
   for i in range(2):
    p=reg/(str(i)+'.json'); p.write_bytes(encode({'cells':{'s':{'sha256':sha}}}));os.utime(p,(100,100))
   result=plan_packages(root,0,0,now=200000);self.assertEqual(result['projected_bytes'],0)
   self.assertEqual(len(result['candidate_regions']),2);self.assertEqual(len(list(reg.iterdir())),2);self.assertTrue((obj/(sha+'.json')).exists())
if __name__=='__main__':unittest.main()
