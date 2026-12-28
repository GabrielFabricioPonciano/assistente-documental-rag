import io
import unittest
from unittest.mock import patch
from assistente.fluxo import executar
class FalhasTest(unittest.TestCase):
    def test_api_indisponivel(self):
        with patch("assistente.fluxo.enviar",return_value={"resposta":None,"erro":"Falha simulada de rede","chamadas":1,"latencia_s":0.01}):
            r=executar("pergunta","instrucao",{})
            self.assertEqual(r["situacao_final"],"erro")
            self.assertEqual(r["etapas"][-1]["situacao"],"erro")
    def test_sem_credencial(self):
        with patch("assistente.fluxo.enviar",side_effect=ValueError("Credencial ausente simulada")):
            self.assertEqual(executar("pergunta","instrucao",{})["situacao_final"],"erro")

    def test_resposta_da_api_com_conteudo_em_branco(self):
        body = b'{"choices": [{"message": {"content": "   "}}]}'
        with (
            patch("assistente.llm.settings", return_value=("https://example.invalid/v1", "fake", "modelo-teste")),
            patch("assistente.llm.urlopen", return_value=io.BytesIO(body)) as http,
        ):
            resultado = executar("pergunta", "instrucao", {})

        http.assert_called_once()
        self.assertIsNone(resultado["resposta"])
        self.assertEqual(resultado["erro"], "Resposta da API inválida ou vazia")
        self.assertEqual(resultado["situacao_final"], "erro")
        etapa_final = resultado["etapas"][-1]
        self.assertEqual(etapa_final["etapa"], "chamada_llm")
        self.assertEqual(etapa_final["situacao"], "erro")
