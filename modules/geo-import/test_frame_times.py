import tempfile,unittest
from pathlib import Path
from summarize_frame_times import summarize
class CaptureTest(unittest.TestCase):
 def test_summary(self):
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'demo.csv'
   f.write_text('EVENTS,FrameTime,GPUTime\n'+''.join(f',{x},2\n' for x in range(1,101))+'EVENTS,FrameTime,GPUTime\n')
   out=summarize(f)['metrics']
   self.assertEqual(out['FrameTime']['median_ms'],50.5)
   self.assertAlmostEqual(out['FrameTime']['p95_ms'],95.05)
   self.assertEqual(out['GPUTime']['samples'],100)
