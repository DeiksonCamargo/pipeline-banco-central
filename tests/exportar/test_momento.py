import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "exportar"))

import momento

HOJE = date(2026, 12, 24)
SELIC = [{"data": "23/12/2026", "valor": "13.75"}, {"data": "24/12/2026", "valor": "13.75"}]


def focus(*linhas):
    return {"value": [{"Data": d, "DataReferencia": a, "Mediana": m} for d, a, m in linhas]}


FOCUS_SELIC = focus(("2026-12-11", "2027", 13.0), ("2026-12-18", "2027", 12.75), ("2026-12-18", "2028", 11.0))
FOCUS_IPCA = focus(("2026-12-18", "2027", 5.3765), ("2026-12-18", "2026", 5.2028))


class MontarTest(unittest.TestCase):
    def test_usa_a_selic_mais_recente_e_o_focus_do_ano_seguinte(self):
        saida, falhas = momento.montar(HOJE, SELIC, FOCUS_SELIC, FOCUS_IPCA, anterior={})
        self.assertEqual(falhas, [])
        self.assertEqual(saida["selic"], {"valor": 13.75, "consultado_em": "2026-12-24"})
        self.assertEqual(saida["focus_selic"], {"data": "2026-12-18", "ano": "2027", "mediana": 12.75})
        self.assertEqual(saida["focus_ipca"], {"data": "2026-12-18", "ano": "2027", "mediana": 5.3765})

    def test_fonte_que_falha_mantem_o_valor_anterior(self):
        anterior = {"selic": {"valor": 14.0, "consultado_em": "2026-12-17"}}
        saida, falhas = momento.montar(HOJE, None, FOCUS_SELIC, {"value": []}, anterior)
        self.assertEqual(saida["selic"], anterior["selic"])
        self.assertEqual(saida["focus_selic"]["mediana"], 12.75)
        self.assertNotIn("focus_ipca", saida)
        self.assertEqual(falhas, ["selic", "focus_ipca"])


if __name__ == "__main__":
    unittest.main()
