import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import io,json
from assistente.llm import enviar
class ClienteTest(unittest.TestCase):
    @patch("assistente.llm.settings",return_value=("https://example.invalid/v1","fake","modelo-teste"))
    def test_resposta_e_consumo(self,_):
        body={"choices":[{"message":{"content":"Resposta simulada"}}],"model":"modelo-teste","usage":{"prompt_tokens":12,"completion_tokens":3,"total_tokens":15}}
        with patch("assistente.llm.urlopen",return_value=io.BytesIO(json.dumps(body).encode())) as mock:
            r=enviar([{"role":"user","content":"Pergunta"}],{"temperature":0.2,"max_tokens":500})
            self.assertEqual(r["tokens_total"],15)
            self.assertIsNone(r["erro"])
            payload=json.loads(mock.call_args.args[0].data)
            self.assertEqual(payload["temperature"],0.2)
            self.assertEqual(payload["model"],"modelo-teste")
    @patch("assistente.llm.settings",return_value=("https://example.invalid/v1","fake","modelo-teste"))
    def test_http_429(self,_):
        with patch("assistente.llm.urlopen",side_effect=HTTPError("https://example.invalid",429,"limite",{},None)):
            r=enviar([],{"temperature":0.8})
            self.assertIn("429",r["erro"])
            self.assertEqual(r["chamadas"],1)
            self.assertIsNone(r["tokens_total"])
