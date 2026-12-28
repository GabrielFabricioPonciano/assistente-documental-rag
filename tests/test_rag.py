import unittest
from unittest.mock import patch
from assistente.rag import ler_corpus,cosine
from assistente.fluxo import executar
class RAGTest(unittest.TestCase):
    def test_particionamento(self):
        c=ler_corpus()
        self.assertGreaterEqual(len(c),15)
        self.assertTrue(any(t["fonte"]=="CALENDARIO.md#C1" for t in c))
        self.assertFalse(any("CATALOGO" in t["fonte"] for t in c))
    def test_similaridade(self):
        self.assertAlmostEqual(cosine([1,0],[1,0]),1)
        self.assertAlmostEqual(cosine([1,0],[0,1]),0)
    def test_contexto(self):
        class Fake:
            def recuperar(self,q): return [{"fonte":"X#Y","texto":"trecho simulado"}]
        with patch("assistente.fluxo.enviar",return_value={"resposta":"simulada","erro":None}) as m:
            r=executar("pergunta","instrucao",{},"com_rag",Fake())
            self.assertIn("X#Y",m.call_args.args[0][1]["content"])
            self.assertEqual(r["fontes_recuperadas"],["X#Y"])
