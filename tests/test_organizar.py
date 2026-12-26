import unittest
from scripts.organizar import day_index

def game(jid):
    return dict(jid=jid,mandante="Casa "+jid,visitante="Fora "+jid,competicao="Liga",
                inicio_utc="2026-12-22T21:00:00Z")

class AgendaTests(unittest.TestCase):
    def test_union_and_unknown(self):
        a,b=game("a"),game("b")
        out=day_index(dict(data="2026-12-22",agenda=dict(cobertura="parcial",jogos=[a,b]),
                           palpites=dict(status="ok",itens=[a]),entradas=dict(status="sem_entradas",itens=[])))
        self.assertEqual(out["cobertura"],"parcial")
        self.assertEqual([(r["jid"],r["projecoes"],r["entradas"]) for r in out["jogos"]],[("a",1,0),("b",None,None)])
    def test_empty(self):
        self.assertEqual(day_index(dict(data="2026-12-22",agenda=dict(cobertura="completa",jogos=[])))["jogos"],[])
    def test_arbitro_so_no_jogo_conhecido(self):
        out=day_index(dict(data="2026-12-22",agenda=dict(jogos=[game("a"),game("b")]),arbitros={"a":"Fulano","z":"Outro"}))
        self.assertEqual([(r["jid"],r.get("arbitro")) for r in out["jogos"]],[("a","Fulano"),("b",None)])
    def test_wrong_day(self):
        with self.assertRaises(ValueError):
            day_index(dict(data="2026-12-23",agenda=dict(jogos=[game("a")])))
    def test_mismatch(self):
        a=game("a")
        with self.assertRaises(ValueError):
            day_index(dict(data="2026-12-22",agenda=dict(jogos=[a]),times=[dict(a,mandante="Outro")]))
