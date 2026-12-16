import tempfile,unittest,json
from pathlib import Path
from app.rede import Rede

class TestRede(unittest.TestCase):
    def test_persistencia_feedback_e_replay(self):
        with tempfile.TemporaryDirectory() as d:
            r=Rede(d,"criador-marketing")
            a=r.observar("teste","segredo de entrada",{"x":1},origem="externa",chamada_id="c1")
            self.assertEqual(Rede(d,"criador-marketing").observar("teste","segredo de entrada",{"x":1},origem="externa",chamada_id="c1"),a)
            with self.assertRaises(ValueError):
                r.observar("teste","diferente",{"x":1},origem="externa",chamada_id="c1")
            b=r.observar("teste","b",{})
            self.assertEqual(r.resumo()["feedbacks"],[])
            self.assertTrue(r.avaliar(a,1))
            self.assertFalse(r.avaliar(a,1))
            r.avaliar(b,-1)
            self.assertEqual(r.resumo()["feedbacks"][0]["peso"],0)
            self.assertEqual(r.resumo()["experiencias"],2)
            p=r.pacote()
            self.assertNotIn("segredo de entrada",json.dumps(p))
            self.assertEqual(p["experiences"][0]["outcome"],"observed")
            dest=Path(d)/"pack.json";r.exportar(dest)
            with self.assertRaises(FileExistsError):r.exportar(dest)
            with self.assertRaises(ValueError):Rede(d,"outro")
    def test_falha_registrada_sem_confianca(self):
        with tempfile.TemporaryDirectory() as d:
            r=Rede(d,"criador-marketing")
            def falhar(_):raise ValueError("dado privado")
            with self.assertRaises(ValueError):r.executar("teste",falhar,"privado")
            p=r.pacote()
            self.assertEqual(p["experiences"][0]["outcome"],"failed")
            self.assertNotIn("privado",json.dumps(p))
            with self.assertRaises(ValueError):r.avaliar(p["experiences"][0]["event_id"],1)
            self.assertEqual(r.resumo()["feedbacks"],[])
