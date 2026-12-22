import json,tempfile,unittest
from pathlib import Path
from app.rede_grafo import RedeComGrafo

NS="criador-marketing"

class TestGrafoAprendizado(unittest.TestCase):
    def test_registra_reabre_sugere_e_exporta(self):
        with tempfile.TemporaryDirectory() as d:
            r=RedeComGrafo(d,NS)
            for i in range(3):
                r.observar("preparar",{"texto":"segredo %d"%i},{});r.observar("entregar",{},{})
            r.observar("preparar",{},{})
            r=RedeComGrafo(d,NS)
            self.assertEqual(r.sugerir()[0]["acao"],"entregar")
            eventos=r.exportar_mnemos()
            self.assertEqual(len(eventos),7)
            self.assertEqual({"project","task","schema_id","x","y","event_id","source"}-set(eventos[0]),set())
            self.assertNotIn("segredo",json.dumps(eventos))
    def test_falha_conta_como_erro(self):
        with tempfile.TemporaryDirectory() as d:
            r=RedeComGrafo(d,NS)
            def falhar(_):raise ValueError("x")
            with self.assertRaises(ValueError):r.executar("calcular",falhar,"e")
            with r.grafo() as g:a=g.arestas()
            self.assertEqual((a[0]["acertos"],a[0]["erros"]),(0,1))
    def test_avaliacao_humana_e_chamada_repetida(self):
        with tempfile.TemporaryDirectory() as d:
            r=RedeComGrafo(d,NS)
            a=r.observar("s",{},{},origem="externa",chamada_id="c1")
            r.observar("s",{},{},origem="externa",chamada_id="c1")
            r.avaliar(a,-1);r.avaliar(a,-1)
            with r.grafo() as g:x=g.arestas()
            self.assertEqual((x[0]["acertos"],x[0]["erros"]),(1,1))
    def test_grafo_com_defeito_nao_derruba_a_operacao(self):
        with tempfile.TemporaryDirectory() as d:
            r=RedeComGrafo(d,NS)
            Path(r.caminho_grafo).write_bytes(b"nao e banco"*200)
            self.assertTrue(r.observar("s",{},{}))
            self.assertEqual(r.resumo()["experiencias"],1)
