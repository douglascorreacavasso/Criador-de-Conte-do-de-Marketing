import base64
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from PIL import Image
from studio.creativepack import build,verify

class TestMediaPack(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.project=self.root/"project.json";self.story=self.root/"story.json";self.output=self.root/"pack.zip"
        self.project.write_text(json.dumps({"version":1,"pages":[{"w":1080,"h":1080,"seconds":1,"layers":[]}]}))
        im=Image.new("RGB",(1080,1080),"purple");b=io.BytesIO();im.save(b,"PNG")
        self.s={"schema":"CreativeVideo.v1","width":1080,"height":1080,"scenes":[{"duration":1,"image":"data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()}]}
        self.story.write_text(json.dumps(self.s))
    def test_build_verify_draft(self):
        m=build(self.project,self.story,self.output)
        self.assertEqual(m,verify(self.output))
        self.assertEqual(len(m["files"]),2)
        self.assertFalse(m["published"])
        self.assertEqual(m["approval_state"],"not_reviewed")
        with self.assertRaises(ValueError):build(self.project,self.story,self.output)
    def test_mismatched_duration(self):
        self.s["scenes"][0]["duration"]=2;self.story.write_text(json.dumps(self.s))
        with self.assertRaises(ValueError):build(self.project,self.story,self.output)
        self.assertFalse(self.output.exists())
    def test_corrupted_content(self):
        build(self.project,self.story,self.output)
        with zipfile.ZipFile(self.output) as z: content={n:z.read(n) for n in z.namelist()}
        content["media/peca-01.png"]+=b"x"
        with zipfile.ZipFile(self.output,"w") as z:
            for n,data in content.items():z.writestr(n,data)
        with self.assertRaises(ValueError):verify(self.output)
    def test_traversal(self):
        build(self.project,self.story,self.output)
        with zipfile.ZipFile(self.output,"a") as z:z.writestr("../escape",b"x")
        with self.assertRaises(ValueError):verify(self.output)
    def test_invalid_png(self):
        self.s["scenes"][0]["image"]="data:image/png;base64,YWJj";self.story.write_text(json.dumps(self.s))
        with self.assertRaises(Exception):build(self.project,self.story,self.output)
        self.assertFalse(self.output.exists())
if __name__=="__main__":unittest.main()
