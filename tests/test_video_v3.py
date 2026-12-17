import unittest,tempfile
from pathlib import Path
from PIL import Image
from moviepy import VideoFileClip
from app.video_v3 import renderizar_storyboard
class TestVideoV3(unittest.TestCase):
 def test_render_real(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)
   for n,c in [("a","red"),("b","blue")]:Image.new("RGB",(100,100),c).save(p/(n+".png"))
   scenes=[{"tipo":"imagem","arquivo":str(p/(n+".png")),"duracao":.5} for n in ("a","b")]
   out=p/"out.mp4";r=renderizar_storyboard(scenes,out,resolucao=(128,128),fps=12)
   self.assertEqual(r["estado"],"rascunho")
   with VideoFileClip(str(out)) as clip:
    self.assertAlmostEqual(clip.duration,1,delta=.12);self.assertEqual(tuple(clip.size),(128,128));self.assertGreater(clip.get_frame(.2)[64,64,0],150);self.assertGreater(clip.get_frame(.8)[64,64,2],150)
   with self.assertRaises(ValueError):renderizar_storyboard(scenes,out,resolucao=(128,128))
