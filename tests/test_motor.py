import unittest
import tempfile
import sqlite3
from contextlib import closing
from pathlib import Path
from app.motor import processar
from app.__main__ import registrar, EXEMPLO
class TestMotor(unittest.TestCase):
    def test_variantes(self):
        self.assertEqual(len(processar(EXEMPLO)["variantes"]),3)
        self.assertEqual(processar(EXEMPLO)["estado"],"rascunho")
        with self.assertRaises(ValueError):processar("{}")
    def test_historico(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"dados.sqlite";registrar(p,EXEMPLO,processar(EXEMPLO))
            with closing(sqlite3.connect(p)) as c:self.assertEqual(c.execute("SELECT count(*) FROM execucoes").fetchone()[0],1)
