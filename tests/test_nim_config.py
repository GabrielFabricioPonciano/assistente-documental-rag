import json, os, unittest
from pathlib import Path
from unittest.mock import patch
from assistente.llm import settings

class NIMConfigTest(unittest.TestCase):
    @patch("assistente.llm.load_env")
    def test_modelo_e_endpoint(self, _):
        with patch.dict(os.environ, {"NVIDIA_API_KEY":"chave-ficticia"}, clear=True):
            url, _, modelo = settings()
            self.assertEqual(url, "https://integrate.api.nvidia.com/v1")
            self.assertEqual(modelo, "nvidia/nemotron-3.5-lightning-30b-a3b")
    @patch("assistente.llm.load_env")
    def test_credencial_ausente(self, _):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError): settings()
    def test_variavel_unica(self):
        c=json.loads(Path("configs/configuracoes.json").read_text(encoding="utf-8"))
        self.assertEqual({k for k in c["A"] if c["A"][k]!=c["B"][k]}, {"temperature"})
        self.assertEqual(c["A"]["temperature"],0.2)
        self.assertEqual(c["B"]["temperature"],0.8)
