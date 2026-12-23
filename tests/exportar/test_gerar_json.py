import json
import sys
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "exportar"))

import gerar_json as exp  # noqa: E402


def linha(ano, focus, chute, fechado=True, horizonte=12):
    return {
        "indicador": "IPCA",
        "ano_previsto": ano,
        "horizonte_meses": horizonte,
        "erro_focus": None if focus is None else Decimal(focus),
        "erro_chute": None if chute is None else Decimal(chute),
        "ano_fechado": fechado,
    }


class TestSimples(unittest.TestCase):
    def test_converte_numeros_datas_e_mantem_nulo(self):
        self.assertEqual(exp.simples(Decimal("5.79")), 5.79)
        self.assertEqual(exp.simples(date(2022, 12, 30)), "2022-12-30")
        self.assertIsNone(exp.simples(None))


class TestResumo(unittest.TestCase):
    def test_media_do_erro_ignora_o_sinal_e_o_ano_aberto(self):
        [r] = exp.resumir([
            linha(2023, "-1.00", "2.00"),
            linha(2024, "3.00", "-1.00"),
            linha(2025, "0.50", "-0.50"),
            linha(2026, None, None, fechado=False),
        ])
        self.assertEqual(r["anos"], 3)
        self.assertEqual(r["erro_medio_focus"], 1.5)
        self.assertEqual(r["erro_medio_chute"], 1.17)
        # empate não conta para nenhum lado
        self.assertEqual((r["focus_mais_perto"], r["chute_mais_perto"], r["empates"]), (1, 1, 1))
        # previu menos do que aconteceu
        self.assertEqual(r["focus_abaixo"], 1)

    def test_um_resumo_por_horizonte_do_mais_longe_ao_mais_perto(self):
        r = exp.resumir([linha(2024, "1", "1", horizonte=h) for h in (3, 12, 6)])
        self.assertEqual([x["horizonte_meses"] for x in r], [12, 6, 3])


class TestGravar(unittest.TestCase):
    def test_saida_igual_em_duas_execucoes_com_acento_legivel(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta) / "dados"
            exp.gravar(destino, {"sobre": {"fonte": "Previsões", "n": 1.5}})
            primeira = (destino / "sobre.json").read_bytes()
            exp.gravar(destino, {"sobre": {"fonte": "Previsões", "n": 1.5}})
            self.assertEqual(primeira, (destino / "sobre.json").read_bytes())
            self.assertIn("Previsões", primeira.decode("utf-8"))
            self.assertNotIn(b"\r", primeira)
            self.assertEqual(json.loads(primeira)["n"], 1.5)


if __name__ == "__main__":
    unittest.main()
