"""Ingestão crua das expectativas anuais do Focus para bronze.focus_respostas.

Uma linha por requisição (indicador e ano de pesquisa), append-only.
"""
import json
import sys
import uuid
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

import requests
import yaml

from extrair_sgs import buscar, conectar, janelas_anuais, para_jsonb

PASTA = Path(__file__).resolve().parent
BASE_URL = (
    "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/"
    "ExpectativasMercadoAnuais"
)


def montar_url(indicador, inicio, fim):
    # baseCalculo 0: respostas dos últimos 30 dias, a base do Relatório Focus
    filtro = (
        f"Indicador eq '{indicador}' and baseCalculo eq 0 "
        f"and Data ge '{inicio:%Y-%m-%d}' and Data le '{fim:%Y-%m-%d}'"
    )
    return f"{BASE_URL}?$format=json&$filter={quote(filtro)}"


def resposta_valida(status, corpo):
    """Toda janela pedida tem pesquisa, então lista vazia também é falha."""
    if status != 200 or corpo is None:
        return False
    try:
        conteudo = json.loads(corpo)
    except ValueError:
        return False
    return isinstance(conteudo, dict) and bool(conteudo.get("value"))


def main():
    config = yaml.safe_load((PASTA / "focus.yml").read_text(encoding="utf-8"))
    janelas = janelas_anuais(config["data_inicial"], datetime.now().date())
    id_execucao = uuid.uuid4()
    falhas = 0

    with conectar() as conexao, requests.Session() as sessao:
        conexao.execute((PASTA / "ddl.sql").read_text(encoding="utf-8"))
        for indicador in config["indicadores"]:
            for inicio, fim in janelas:
                url = montar_url(indicador, inicio, fim)
                status, corpo = buscar(sessao, url)
                conexao.execute(
                    "insert into bronze.focus_respostas (id_execucao, indicador, "
                    "janela_inicio, janela_fim, url_requisicao, status_http, payload) "
                    "values (%s, %s, %s, %s, %s, %s, %s::jsonb)",
                    (id_execucao, indicador, inicio, fim, url, status, para_jsonb(corpo)),
                )
                if not resposta_valida(status, corpo):
                    falhas += 1
                    print(f"FALHA {indicador} {inicio.year}: status {status}")
            print(f"{indicador} concluído")

    print(f"execução {id_execucao}: {falhas} falha(s)")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
