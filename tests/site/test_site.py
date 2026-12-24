import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SITE = RAIZ / "site"
HTML = (SITE / "index.html").read_text(encoding="utf-8")
JS = (SITE / "focus.js").read_text(encoding="utf-8")
CALC = (SITE / "calculadora.js").read_text(encoding="utf-8")


def dados(nome):
    return json.loads((SITE / "dados" / f"{nome}.json").read_text(encoding="utf-8"))


class TestPagina(unittest.TestCase):
    def test_sem_travessao(self):
        for texto in (HTML, JS, CALC):
            self.assertNotRegex(texto, "[\u2014\u2013]")

    def test_de_fora_so_o_chart_js_com_versao_fixa_e_integridade(self):
        externos = re.findall(r'<(?:script|img|iframe)[^>]+src="https?:[^>]+>|<link[^>]+href="https?:[^>]+>', HTML)
        self.assertEqual(len(externos), 1)
        self.assertRegex(externos[0], r'chart\.js@\d+\.\d+\.\d+/.*integrity="sha256-[^"]{44}" crossorigin="anonymous"')

    def test_sem_rastreio_formulario_nem_email(self):
        for texto in (HTML, JS, CALC):
            self.assertNotRegex(texto, r"googletagmanager|google-analytics|document\.cookie|<form|[\w.]+@[\w-]+\.com")

    def test_cada_aba_abre_uma_parte_que_existe(self):
        abas = re.findall(r'role="tab" id="([^"]+)" aria-controls="([^"]+)"', HTML)
        self.assertEqual(len(abas), 6)
        for aba, painel in abas:
            self.assertIn(f'id="{painel}" role="tabpanel" aria-labelledby="{aba}"', HTML)

    def test_ids_usados_no_script_existem(self):
        for i in set(re.findall(r'\$\("([\w-]+)"\)', JS)) | set(re.findall(r'"(g-[\w-]+)"', JS)) | set(re.findall(r'\$\("([\w-]+)"\)', CALC)):
            self.assertIn(f'id="{i}"', HTML)

    def test_avisa_que_nao_e_recomendacao(self):
        self.assertIn("não é recomendação de investimento", HTML)


    def test_calculadora_nao_guarda_nem_envia_o_que_foi_digitado(self):
        self.assertNotRegex(CALC, r"localStorage|sessionStorage|sendBeacon|XMLHttpRequest|WebSocket")
        self.assertEqual(re.findall(r"fetch\(([^)]*)\)", CALC), ['"dados/" + nome + ".json"'])
        self.assertIn("não é consultoria financeira", HTML)


class TestDados(unittest.TestCase):
    def test_momento_tem_selic_e_focus_com_data(self):
        momento = dados("momento")
        self.assertEqual(set(momento["selic"]), {"valor", "consultado_em"})
        for chave in ("focus_selic", "focus_ipca"):
            self.assertEqual(set(momento[chave]), {"data", "ano", "mediana"})

    def test_previsoes_sem_dolar_e_com_tres_horizontes_por_ano_fechado(self):
        linhas = dados("previsoes")["linhas"]
        self.assertEqual({l["indicador"] for l in linhas}, {"IPCA", "Selic"})
        por_ano = {}
        for l in linhas:
            self.assertLessEqual(l["data_pesquisa"], l["data_limite"])
            if l["ano_fechado"]:
                por_ano.setdefault((l["indicador"], l["ano_previsto"]), []).append(l["horizonte_meses"])
        self.assertTrue(por_ano)
        for horizontes in por_ano.values():
            self.assertEqual(horizontes, [12, 6, 3])

    def test_erro_e_a_conta_do_que_aparece(self):
        for l in dados("previsoes")["linhas"]:
            if l["ano_fechado"]:
                self.assertAlmostEqual(l["erro_focus"], l["focus"] - l["realizado"], places=6)
                self.assertAlmostEqual(l["erro_chute"], l["chute"] - l["realizado"], places=6)

    def test_ipca_do_ano_igual_ao_oficial(self):
        # valores publicados pelo IBGE
        oficial = {2015: 10.67, 2017: 2.95, 2020: 4.52, 2021: 10.06, 2022: 5.79, 2023: 4.62, 2024: 4.83}
        achado = {l["ano_previsto"]: l["realizado"] for l in dados("previsoes")["linhas"]
                  if l["indicador"] == "IPCA" and l["ano_previsto"] in oficial}
        self.assertEqual(achado, oficial)

    def test_focus_igual_ao_boletim_de_31_12_2021(self):
        # https://www.bcb.gov.br/content/focus/focus/R20211231.pdf
        achado = {l["indicador"]: l["focus"] for l in dados("previsoes")["linhas"]
                  if l["data_pesquisa"] == "2021-12-31"}
        self.assertEqual(achado, {"IPCA": 5.03, "Selic": 11.5})

    def test_series_do_panorama_com_o_mesmo_tamanho(self):
        tamanhos = {len(v) for v in dados("panorama").values()}
        self.assertEqual(len(tamanhos), 1)


if __name__ == "__main__":
    unittest.main()
