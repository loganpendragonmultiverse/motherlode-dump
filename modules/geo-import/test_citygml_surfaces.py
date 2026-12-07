"""Regression coverage for the mixed-LOD building collapse and courtyard loss."""
import json, tempfile, unittest, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from citygml_surfaces import GML, selected_surfaces, hole_triangles, ring_points, import_citygml

B = '{http://www.opengis.net/citygml/building/2.0}'
C = '{http://www.opengis.net/citygml/2.0}'

def polygon(parent, outer, holes=()):
    poly = ET.SubElement(parent, GML+'Polygon')
    for kind, points in [('exterior', outer)]+[('interior', h) for h in holes]:
        ring = ET.SubElement(ET.SubElement(poly, GML+kind), GML+'LinearRing')
        ET.SubElement(ring, GML+'posList').text = ' '.join(str(v) for p in points+[points[0]] for v in p)
    return poly

class BuildingSurfaceTests(unittest.TestCase):
    def test_one_lod_and_repeated_surfaces(self):
        b = ET.Element(B+'Building')
        box = [(0,0,5),(10,0,5),(10,10,5),(0,10,5)]
        roof = [(0,0,10),(10,0,10),(10,10,10),(0,10,10)]
        polygon(ET.SubElement(b,B+'lod1Solid'),box)
        polygon(ET.SubElement(b,B+'lod2Solid'),roof)
        polygon(ET.SubElement(ET.SubElement(b,B+'RoofSurface'),B+'lod2MultiSurface'),list(reversed(roof)))
        lod, surfaces = selected_surfaces(b)
        self.assertEqual(lod,2)
        self.assertEqual(len(surfaces),1)
        self.assertTrue(all(p[2]==10 for p in surfaces[0][1][0]))

    def test_single_lod_fallback_retains_roof(self):
        b = ET.Element(B+'Building')
        polygon(ET.SubElement(b,B+'lod1Solid'),[(0,0,3),(3,0,3),(3,3,3),(0,3,3)])
        lod, surfaces = selected_surfaces(b)
        self.assertEqual(lod,1); self.assertEqual(len(surfaces),1)

    def test_semantic_shell_replaces_alternate_solid_tessellation(self):
        b=ET.Element(B+'Building')
        roof=[(0,0,10),(10,0,10),(10,10,10),(0,10,10)]
        polygon(ET.SubElement(b,B+'lod2Solid'),roof[:3])
        polygon(ET.SubElement(b,B+'lod2Solid'),[roof[0],roof[2],roof[3]])
        polygon(ET.SubElement(ET.SubElement(b,B+'RoofSurface'),B+'lod2MultiSurface'),roof)
        polygon(ET.SubElement(ET.SubElement(b,B+'WallSurface'),B+'lod2MultiSurface'),[(0,0,0),(10,0,0),(10,0,10),(0,0,10)])
        lod,surfaces=selected_surfaces(b)
        self.assertEqual(lod,2);self.assertEqual(len(surfaces),2)
        self.assertEqual({s[0] for s in surfaces},{'WallSurface','RoofSurface'})

    def test_holes_keep_area_for_roofs_and_vertical_walls(self):
        outer = [(0,0,7),(10,0,7),(10,10,7),(0,10,7)]
        hole = [(3,3,7),(3,7,7),(7,7,7),(7,3,7)]
        for swap in (False,True):
            rings = [[(x,z,y) if swap else (x,y,z) for x,y,z in ring] for ring in (outer,hole)]
            faces = hole_triangles(rings)
            area = sum(np.linalg.norm(np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0])))*.5 for t in faces)
            self.assertAlmostEqual(area,84.)
            for t in faces:
                c=np.mean(t,axis=0); x,y=c[0],c[2] if swap else c[1]
                self.assertFalse(3<x<7 and 3<y<7,'Courtyard/window filled by a triangle')

    def test_reject_nonfinite_and_wrong_dimension(self):
        for data in ('0 0 nan 1 0 0 0 1 0','0 0 1 1'):
            r=ET.Element(GML+'LinearRing');ET.SubElement(r,GML+'posList').text=data
            with self.assertRaises(ValueError):ring_points(r)

    def test_archive_import_preserves_complex_roof_without_decimation(self):
        with tempfile.TemporaryDirectory() as folder:
            root=ET.Element(C+'CityModel')
            b=ET.SubElement(ET.SubElement(root,C+'cityObjectMember'),B+'Building',{GML+'id':'sample'})
            for i in range(50):
                x=i*.00002
                polygon(ET.SubElement(b,B+'lod2MultiSurface'),[(x,0,10),(x+.00001,0,10),(x+.00001,.00001,10),(x,.00001,10)])
            polygon(ET.SubElement(b,B+'lod1Solid'),[(0,0,2),(.001,0,2),(.001,.001,2),(0,.001,2)])
            duplicate=ET.SubElement(ET.SubElement(root,C+'cityObjectMember'),B+'Building',{GML+'id':'sample'})
            polygon(ET.SubElement(duplicate,B+'lod1Solid'),[(0,0,2),(.001,0,2),(.001,.001,2),(0,.001,2)])
            archive=Path(folder)/'source.zip';output=Path(folder)/'mesh.json'
            with zipfile.ZipFile(archive,'w') as z:z.writestr('buildings.gml',ET.tostring(root))
            stats=import_citygml(('Test',0,0,0),archive,4326,'test fixture',output)
            data=json.loads(output.read_text())
            self.assertEqual(stats['objects'],1)
            self.assertEqual(stats['duplicate_object_shells_removed'],1)
            self.assertEqual(len(data['objects'][0]['polygons']),50)
            self.assertEqual(data['objects'][0]['base'],10)
            self.assertEqual(data['objects'][0]['top'],10)
            self.assertTrue(all(len(p)==4 for p in data['objects'][0]['polygons']))

if __name__=='__main__':unittest.main()
