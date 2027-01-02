import unittest,tempfile
from pathlib import Path
from PIL import Image
from app.composicao_v2 import renderizar
class TestV2(unittest.TestCase):
 def test_render(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); f=p/"foto.png"; Image.new("RGB",(100,200),"red").save(f)
   r=renderizar(f,"Produto","Legenda",["tag"],"https://example.org/p","vertical",p/"out")
   with Image.open(p/"out"/"arte.png") as im: self.assertEqual(im.size,(1080,1920))
   self.assertEqual(r["estado"],"rascunho")
   with self.assertRaises(FileExistsError): renderizar(f,"Produto","Legenda",[],"https://example.org/p","vertical",p/"out")
