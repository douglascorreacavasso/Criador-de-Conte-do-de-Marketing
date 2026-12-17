import unittest
from app.briefing import criar,digest
class TestBriefing(unittest.TestCase):
    def pedido(self):
        p={"tipo":"ResearchPack","schema_version":"1.0","produto":{"id":"p1","revisao":"r1","nome":"Copo","fatos":["300 ml"],"cta":"Conheça"},"receitas":[{"id":"faq","versao":"1","estado":"hipotese"}]}
        p["pack_id"]=digest(p)
        return {"tipo":"criar_de_receita","research_pack":p,"receita_id":"faq"}
    def test_criar(self):
        r=criar(self.pedido())
        self.assertEqual(len(r["variantes"]),3)
        self.assertEqual(r["estado"],"rascunho")
        self.assertTrue(all("300 ml" in v["texto"] for v in r["variantes"]))
        self.assertEqual(r["pack_id"],criar(self.pedido())["pack_id"])
    def test_alterado(self):
        p=self.pedido();p["research_pack"]["produto"]["fatos"]=["alterado"]
        with self.assertRaises(ValueError):criar(p)
    def test_oferta(self):
        p=self.pedido();a=p["research_pack"];del a["pack_id"];a["receitas"][0]["id"]="oferta";a["pack_id"]=digest(a);p["receita_id"]="oferta"
        with self.assertRaises(ValueError):criar(p)
