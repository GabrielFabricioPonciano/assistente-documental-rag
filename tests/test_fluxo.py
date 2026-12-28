import unittest
from unittest.mock import patch
from assistente.fluxo import executar

class FluxoTest(unittest.TestCase):
    def test_vazia(self):
        with patch("assistente.fluxo.enviar") as mock:
            self.assertEqual(executar(" ","x",{})["chamadas"],0)
            mock.assert_not_called()
    def test_sem_contexto(self):
        with patch("assistente.fluxo.enviar",return_value={"resposta":"Resposta simulada","erro":None}) as mock:
            executar("pergunta","instrucao",{"temperature":0.2})
            self.assertEqual(mock.call_args.args[0],[{"role":"system","content":"instrucao"},{"role":"user","content":"pergunta"}])
if __name__=="__main__": unittest.main()
