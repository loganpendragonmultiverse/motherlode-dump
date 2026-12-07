import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from region_package import references,verified_contents,install

class RegionPackageTests(unittest.TestCase):
 def fixture(self,root,corrupt=False,extra=False):
  payload=b'{"schema":1,"cell":"16/4/8","features":[]}'
  digest=hashlib.sha256(payload).hexdigest()
  manifest={'schema':1,'zoom':16,'release':'2026-09-23.1','region':'14/1/2','roads_complete':True,'cells':{'roads/16/4/8':{'sha256':digest,'bytes':len(payload)}}}
  path=root/'area.mlregion'
  with zipfile.ZipFile(path,'w') as archive:
   archive.writestr('region.json',json.dumps(manifest));archive.writestr('objects/'+digest+'.json',payload.replace(b'features',b'featurxs') if corrupt else payload)
   if extra:archive.writestr('../escape.json','{}')
  return path
 def test_round_trip(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp);package=self.fixture(root);manifest,files=verified_contents(package)
   self.assertEqual(manifest['region'],'14/1/2');self.assertEqual(len(files),2)
   install(package,root/'Saved')
   for name,data in files.items():self.assertEqual((root/'Saved'/name).read_bytes(),data)
 def test_corrupt_package_never_changes_profile(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp);package=self.fixture(root,corrupt=True)
   with self.assertRaises(ValueError):install(package,root/'Saved')
   self.assertFalse((root/'Saved').exists())
 def test_paths_and_region_bounds(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp);package=self.fixture(root,extra=True)
   with self.assertRaises(ValueError):verified_contents(package)
   self.assertFalse((root.parent/'escape.json').exists())
  with self.assertRaises(ValueError):references({'schema':1,'zoom':16,'release':'2026-09-23.1','region':'14/1/2','roads_complete':True,'cells':{'roads/16/20/20':{'sha256':'a'*64,'bytes':20}}})

if __name__=='__main__':unittest.main()
