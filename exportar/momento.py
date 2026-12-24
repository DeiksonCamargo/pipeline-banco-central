"""Grava em site/dados/momento.json a Selic e o Focus mais recentes.

Usa só a biblioteca padrão e APIs públicas do Banco Central, sem banco e sem chave.
Se uma fonte falhar, mantém o valor anterior e termina com código 1.
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import urlopen

SAIDA = Path(__file__).resolve().parents[1] / "site" / "dados" / "momento.json"
URL_SELIC = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados"
URL_FOCUS = (
    "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/"
    "ExpectativasMercadoAnuais"
)


def url_selic(hoje):
    # limitar a data final em hoje: sem isso a API devolve a meta até a próxima reunião
    periodo = {
        "formato": "json",
        "dataInicial": f"{hoje - timedelta(days=10):%d/%m/%Y}",
        "dataFinal": f"{hoje:%d/%m/%Y}",
    }
    return f"{URL_SELIC}?{urlencode(periodo)}"


def url_focus(indicador):
    consulta = {
        "$format": "json",
        "$filter": f"Indicador eq '{indicador}' and baseCalculo eq 0",
        "$orderby": "Data desc",
        "$top": "20",
    }
    return f"{URL_FOCUS}?{urlencode(consulta, quote_via=quote)}"


def ler_selic(resposta, hoje):
    return {"valor": float(resposta[-1]["valor"]), "consultado_em": hoje.isoformat()}


def ler_focus(resposta):
    """Pesquisa mais recente, para o fim do ano seguinte ao dela."""
    linhas = resposta["value"]
    data = max(linha["Data"] for linha in linhas)
    ano = str(int(data[:4]) + 1)
    linha = next(x for x in linhas if x["Data"] == data and x["DataReferencia"] == ano)
    return {"data": data, "ano": ano, "mediana": linha["Mediana"]}


def montar(hoje, selic, focus_selic, focus_ipca, anterior):
    saida, falhas = dict(anterior), []
    leituras = {
        "selic": lambda: ler_selic(selic, hoje),
        "focus_selic": lambda: ler_focus(focus_selic),
        "focus_ipca": lambda: ler_focus(focus_ipca),
    }
    for nome, ler in leituras.items():
        try:
            saida[nome] = ler()
        except (TypeError, KeyError, IndexError, ValueError, StopIteration):
            falhas.append(nome)
    return saida, falhas


def baixar(url):
    try:
        with urlopen(url, timeout=30) as resposta:
            return json.load(resposta)
    except (OSError, ValueError) as erro:
        print(f"FALHA ao buscar {url}: {erro}")
        return None


def main():
    hoje = date.today()
    anterior = json.loads(SAIDA.read_text(encoding="utf-8")) if SAIDA.exists() else {}
    saida, falhas = montar(
        hoje,
        baixar(url_selic(hoje)),
        baixar(url_focus("Selic")),
        baixar(url_focus("IPCA")),
        anterior,
    )
    SAIDA.write_text(json.dumps(saida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{SAIDA.name} gravado, {len(falhas)} falha(s) {falhas}")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
