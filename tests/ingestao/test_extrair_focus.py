import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ingestao"))

import extrair_focus as focus  # noqa: E402
import extrair_sgs as sgs  # noqa: E402


class TestUrl(unittest.TestCase):
    def test_filtra_indicador_janela_e_base_de_calculo(self):
        self.assertEqual(
            focus.montar_url("Câmbio", date(2012, 1, 1), date(2012, 12, 31)),
            "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/"
            "ExpectativasMercadoAnuais?$format=json&$filter="
            "Indicador%20eq%20%27C%C3%A2mbio%27%20and%20baseCalculo%20eq%200%20and%20"
            "Data%20ge%20%272012-01-01%27%20and%20Data%20le%20%272012-12-31%27",
        )


class TestRespostaValida(unittest.TestCase):
    CORPO = json.dumps({"value": [{"Indicador": "IPCA"}]})

    def test_aceita_lista_com_pesquisas(self):
        self.assertTrue(focus.resposta_valida(200, self.CORPO))

    def test_recusa_lista_vazia_erro_e_formato_inesperado(self):
        for status, corpo in [
            (200, '{"value": []}'),
            (200, "[]"),
            (200, "<html/>"),
            (200, None),
            (500, self.CORPO),
            (None, None),
        ]:
            with self.subTest(status=status, corpo=corpo):
                self.assertFalse(focus.resposta_valida(status, corpo))


class TestInicioPorSerie(unittest.TestCase):
    def test_serie_pode_comecar_antes_das_outras(self):
        config = {"data_inicial": date(2011, 3, 1)}
        self.assertEqual(sgs.inicio_da_serie(config, {"codigo": 432}), date(2011, 3, 1))
        self.assertEqual(
            sgs.inicio_da_serie(config, {"codigo": 433, "data_inicial": date(2010, 1, 1)}),
            date(2010, 1, 1),
        )


if __name__ == "__main__":
    unittest.main()
