import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ingestao"))

import extrair_sgs as sgs  # noqa: E402


class Resposta:
    def __init__(self, status, corpo):
        self.status_code = status
        self.text = corpo


class Sessao:
    """Devolve (ou levanta) os itens da fila, um por chamada."""

    def __init__(self, *itens):
        self.itens = list(itens)
        self.chamadas = 0

    def get(self, url, timeout):
        self.chamadas += 1
        item = self.itens.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def sem_espera(_segundos):
    pass


class TestJanelas(unittest.TestCase):
    def test_quebra_por_ano_civil_sem_buracos(self):
        self.assertEqual(
            sgs.janelas_anuais(date(2011, 3, 1), date(2013, 2, 10)),
            [
                (date(2011, 3, 1), date(2011, 12, 31)),
                (date(2012, 1, 1), date(2012, 12, 31)),
                (date(2013, 1, 1), date(2013, 2, 10)),
            ],
        )

    def test_url_usa_datas_no_formato_brasileiro(self):
        self.assertEqual(
            sgs.montar_url(433, date(2024, 1, 1), date(2024, 1, 31)),
            "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados"
            "?formato=json&dataInicial=01/01/2024&dataFinal=31/01/2024",
        )


class TestBuscar(unittest.TestCase):
    CORPO = '[{"data":"01/01/2024","valor":"0.42"}]'

    def test_devolve_corpo_como_veio(self):
        sessao = Sessao(Resposta(200, self.CORPO))
        self.assertEqual(sgs.buscar(sessao, "u", esperar=sem_espera), (200, self.CORPO))

    def test_repete_apos_429_5xx_falha_de_rede_e_200_sem_json(self):
        sessao = Sessao(
            Resposta(429, ""),
            Resposta(503, ""),
            OSError("caiu"),
            Resposta(200, "<html>manutenção</html>"),
            Resposta(200, self.CORPO),
        )
        status, corpo = sgs.buscar(sessao, "u", tentativas=5, esperar=sem_espera)
        self.assertEqual((status, corpo, sessao.chamadas), (200, self.CORPO, 5))

    def test_nao_repete_404(self):
        sessao = Sessao(Resposta(404, '{"erro":"sem dados"}'))
        self.assertEqual(sgs.buscar(sessao, "u", esperar=sem_espera)[0], 404)
        self.assertEqual(sessao.chamadas, 1)

    def test_sem_resposta_nenhuma_devolve_nulos(self):
        sessao = Sessao(OSError(), OSError())
        self.assertEqual(sgs.buscar(sessao, "u", tentativas=2, esperar=sem_espera), (None, None))


class TestPayload(unittest.TestCase):
    def test_json_passa_intacto(self):
        self.assertEqual(sgs.para_jsonb('[{"valor":"0.42"}]'), '[{"valor":"0.42"}]')

    def test_corpo_que_nao_e_json_vira_string_json(self):
        self.assertEqual(json.loads(sgs.para_jsonb("<html/>")), "<html/>")

    def test_sem_corpo(self):
        self.assertIsNone(sgs.para_jsonb(None))


if __name__ == "__main__":
    unittest.main()
