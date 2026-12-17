import tempfile,unittest
from pathlib import Path
from app.arquivos import ler_entrada,exportar_resultado,ResultadoSessao,MAX_BYTES
class TestArquivos(unittest.TestCase):
    def test_arquivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"entrada.json";p.write_bytes(b"\xef\xbb\xbf{}")
            self.assertEqual(ler_entrada(p),"{}")
            p.write_bytes(b"a"*(MAX_BYTES+1))
            with self.assertRaises(ValueError):ler_entrada(p)
            q=Path(tmp)/"resultado.json";exportar_resultado(q,{"texto":"ação"})
            self.assertIn("ação",ler_entrada(q))
            with self.assertRaises(FileExistsError):exportar_resultado(q,{"texto":"outro"})
    def test_resultado_atual_e_aula(self):
        s=ResultadoSessao()
        s.guardar("a",{"x":1},True)
        with self.assertRaises(ValueError):s.obter("a",False)
        s.guardar("a",{"x":2},False)
        self.assertEqual(s.obter("a",False),{"x":2})
        with self.assertRaises(ValueError):s.obter("b",False)
        with self.assertRaises(ValueError):s.obter("a",True)
        s.limpar()
        with self.assertRaises(ValueError):s.obter("a",False)
