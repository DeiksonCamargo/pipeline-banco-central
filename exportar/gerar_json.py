"""Lê a gold e grava os JSON da página em site/dados/. Rode depois do dbt build."""
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "ingestao"))
DESTINO = RAIZ / "site" / "dados"

SERIES = ["selic_meta", "ipca_12m", "dolar_medio", "juros_credito", "spread_credito_pp",
          "inadimplencia"]


def simples(valor):
    if isinstance(valor, Decimal):
        return float(valor)
    if isinstance(valor, date):
        return valor.isoformat()
    return valor


def consultar(conexao, sql):
    cursor = conexao.execute(sql)
    nomes = [c.name for c in cursor.description]
    return [dict(zip(nomes, linha)) for linha in cursor.fetchall()]


def resumir(linhas):
    """Erro médio (sem sinal) por indicador e horizonte, só com anos fechados."""
    grupos = {}
    for l in linhas:
        if l["ano_fechado"]:
            grupos.setdefault((l["indicador"], -l["horizonte_meses"]), []).append(l)

    resumo = []
    for (indicador, menos_horizonte), grupo in sorted(grupos.items()):
        pares = [(abs(l["erro_focus"]), abs(l["erro_chute"])) for l in grupo]
        resumo.append({
            "indicador": indicador,
            "horizonte_meses": -menos_horizonte,
            "anos": len(grupo),
            "erro_medio_focus": round(float(sum(f for f, _ in pares)) / len(pares), 2),
            "erro_medio_chute": round(float(sum(c for _, c in pares)) / len(pares), 2),
            "focus_mais_perto": sum(f < c for f, c in pares),
            "chute_mais_perto": sum(c < f for f, c in pares),
            "empates": sum(f == c for f, c in pares),
            "focus_abaixo": sum(l["erro_focus"] < 0 for l in grupo),
        })
    return resumo


def montar(conexao):
    mensal = consultar(
        conexao,
        f"select mes, {', '.join(SERIES)} from gold.gld_indicadores_mensais "
        "where mes_fechado order by mes",
    )
    previsoes = consultar(
        conexao,
        "select * from gold.gld_focus_vs_realizado "
        "order by indicador, ano_previsto, horizonte_meses desc",
    )
    defasagem = consultar(
        conexao, "select * from gold.gld_defasagem_credito order by serie, atraso_meses"
    )
    [datas] = consultar(
        conexao,
        "select max(data_pesquisa) as ultima_pesquisa, "
        "(max(ingerido_em) at time zone 'America/Sao_Paulo')::date as dados_de "
        "from silver.slv_focus_anual",
    )
    return {
        "panorama": {
            "meses": [l["mes"].strftime("%Y-%m") for l in mensal],
            **{s: [simples(l[s]) for l in mensal] for s in SERIES},
        },
        "credito": [{k: simples(v) for k, v in l.items()} for l in defasagem],
        "previsoes": {
            "linhas": [{k: simples(v) for k, v in l.items()} for l in previsoes],
            "resumo": resumir(previsoes),
        },
        "sobre": {k: simples(v) for k, v in datas.items()},
    }


def gravar(destino, arquivos):
    destino.mkdir(parents=True, exist_ok=True)
    for nome, conteudo in arquivos.items():
        texto = json.dumps(conteudo, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        (destino / f"{nome}.json").write_text(texto + "\n", encoding="utf-8", newline="\n")


def main():
    from extrair_sgs import conectar

    with conectar() as conexao:
        arquivos = montar(conexao)
    gravar(DESTINO, arquivos)
    print(f"{len(arquivos)} arquivos em {DESTINO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
