"""Ingestão crua das séries do SGS (Banco Central) para bronze.sgs_respostas.

Uma linha por requisição, append-only, sem transformar o corpo da resposta.
"""
import json
import os
import sys
import time
import uuid
from datetime import date, datetime
from pathlib import Path

import requests
import yaml

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent
BASE_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"


def janelas_anuais(inicio, fim):
    return [
        (max(inicio, date(ano, 1, 1)), min(fim, date(ano, 12, 31)))
        for ano in range(inicio.year, fim.year + 1)
    ]


def montar_url(codigo, inicio, fim):
    return (
        f"{BASE_URL.format(codigo=codigo)}?formato=json"
        f"&dataInicial={inicio:%d/%m/%Y}&dataFinal={fim:%d/%m/%Y}"
    )


def _e_json(texto):
    try:
        json.loads(texto)
    except ValueError:
        return False
    return True


def buscar(sessao, url, tentativas=4, esperar=time.sleep):
    """Devolve (status, corpo) da última tentativa; (None, None) se não houve resposta.

    Repete em falha de rede, 429, 5xx e 200 cujo corpo não é JSON.
    """
    status, corpo = None, None
    for n in range(tentativas):
        try:
            resposta = sessao.get(url, timeout=60)
            status, corpo = resposta.status_code, resposta.text
        except OSError:  # requests.RequestException herda de OSError
            status, corpo = None, None
        else:
            transitorio = status == 429 or status >= 500 or (status == 200 and not _e_json(corpo))
            if not transitorio:
                break
        if n < tentativas - 1:
            esperar(2 ** (n + 1))
    return status, corpo


def para_jsonb(corpo):
    """JSON segue como veio; qualquer outro texto é guardado como string JSON."""
    if corpo is None or _e_json(corpo):
        return corpo
    return json.dumps(corpo)


def carregar_env(caminho=RAIZ / ".env"):
    if not caminho.exists():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#") and "=" in linha:
            chave, valor = linha.split("=", 1)
            os.environ.setdefault(chave.strip(), valor.strip())


def sucesso(status, corpo):
    return status == 200 and corpo is not None and _e_json(corpo)


def conectar():
    import psycopg

    carregar_env()
    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        port=os.environ.get("POSTGRES_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        autocommit=True,  # cada resposta é gravada assim que chega
    )


def inicio_da_serie(config, serie):
    return serie.get("data_inicial", config["data_inicial"])


def main():
    config = yaml.safe_load((PASTA / "series.yml").read_text(encoding="utf-8"))
    fim = datetime.now().date()
    id_execucao = uuid.uuid4()
    falhas = 0

    with conectar() as conexao, requests.Session() as sessao:
        conexao.execute((PASTA / "ddl.sql").read_text(encoding="utf-8"))
        for serie in config["series"]:
            for janela_inicio, janela_fim in janelas_anuais(inicio_da_serie(config, serie), fim):
                url = montar_url(serie["codigo"], janela_inicio, janela_fim)
                status, corpo = buscar(sessao, url)
                conexao.execute(
                    "insert into bronze.sgs_respostas (id_execucao, codigo_serie, "
                    "janela_inicio, janela_fim, url_requisicao, status_http, payload) "
                    "values (%s, %s, %s, %s, %s, %s, %s::jsonb)",
                    (id_execucao, serie["codigo"], janela_inicio, janela_fim, url,
                     status, para_jsonb(corpo)),
                )
                if not sucesso(status, corpo):
                    falhas += 1
                    print(f"FALHA série {serie['codigo']} {janela_inicio.year}: status {status}")
            print(f"série {serie['codigo']} ({serie['nome']}) concluída")

    print(f"execução {id_execucao}: {falhas} falha(s)")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
