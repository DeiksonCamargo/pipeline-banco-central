# Página pública: quanto o Focus chega perto do que acontece

Data: 2026-12-23. Status: aprovado em 2026-12-23.

## Intenção
Usar o pipeline para responder perguntas de negócio numa página de portfólio, mostrando com
dados o quanto as previsões se aproximam do realizado. Não é apontar quem é bom ou ruim.

**Fora desta fase:** pessoas e influenciadores, agendamento automático.
**Não pode:** citar pessoas ou instituições privadas, recomendar investimento, coletar dados
de visitantes (sem cookies nem analytics), expor credencial.

## Abordagens consideradas
| Opção | Prós | Contras |
|---|---|---|
| **HTML estático + JSON exportado, no GitHub Pages** (escolhida) | grátis, sem servidor nem segredo | dados só mudam quando reexportados |
| Streamlit hospedado | interativo, Python | exige banco na nuvem e conta |
| Gerador de dashboards (Evidence, Observable) | visual pronto | exige instalar Node e aprender a ferramenta |

## Um site só: portfólio e projeto
| Endereço | Repositório | Conteúdo |
|---|---|---|
| `deiksoncamargo.github.io/` | `DeiksonCamargo.github.io` (novo) | o portfólio atual, refeito no mesmo conteúdo: apresentação, projetos, trabalho, trajetória, contato |
| `deiksoncamargo.github.io/pipeline-banco-central/` | este | a página do projeto |

Para quem visita é um site só: mesmo menu, mesmas cores e fontes. A folha de estilo fica no
repositório do portfólio e a página do projeto a usa. Outros projetos entram do mesmo jeito.
No portfólio, o texto do pipeline muda de "em andamento" para o resultado, com link, e a
descrição da gold passa a ser "uma tabela mensal de indicadores" (hoje diz fato e dimensões).

## Identidade visual
Dois temas, com botão para alternar. Na primeira visita segue o do sistema; depois lembra a
escolha no próprio navegador.

- **Claro (off-white e preto):** fundo `#F4F4F1` com degradê escuro suave, texto `#0E0F12`,
  azul `#1C46D6` só como destaque, seção de projetos quase preta.
- **Escuro (grafite):** fundo `#0C0D10`, texto `#F1F1EE`, destaque `#8AA8FF`.
- **Âmbar** reservado ao "chute simples", nos dois temas.
- **Movimento contido:** entrada do nome e aparecimento suave das seções. Saem a faixa
  correndo, o desfoque, a inclinação do cartão e os pontos pulsando.
- **Trajetória** em duas colunas, Experiência e Formação, com os dois itens mais recentes à vista
  e o resto em "ver mais".
- **Tipografia:** Archivo em títulos e texto, Newsreader itálica em citações pontuais, como no
  portfólio atual. Fontes servidas pelo próprio site.
- **Elemento marcante:** o gráfico "funil do erro". Para cada ano, a linha do realizado e os
  pontos do que se previa 12, 6 e 3 meses antes, mostrando se a previsão se aproxima.
- **Resto discreto:** sem animações espalhadas; números alinhados; respeita redução de
  movimento; foco visível no teclado.

```
| Deikson Camargo          Projetos  Trabalho  Trajetória  Contato |
| Quanto o Focus chega perto?                                      |
| [ funil do erro: IPCA | Selic | Dólar ]                          |
| Panorama  Crédito  Previsões  Chute simples  Como foi feito      |
| [ conteúdo da aba: um gráfico grande + leitura em frase ]        |
```

Legenda sempre por forma além da cor: realizado em linha cheia, Focus em ponto, chute em losango.

## Dados
- **Fonte nova:** API Expectativas do BCB, `ExpectativasMercadoAnuais`, indicadores IPCA, Selic
  e Câmbio, pesquisas desde 2011-01-01, `baseCalculo = 0` (respostas dos últimos 30 dias).
- **Bronze:** `bronze.focus_respostas`, mesmo desenho da decisão 0003 (JSON cru, append-only),
  uma requisição por indicador e ano de pesquisa. A API falha às vezes: repetir com espera.
- **Silver:** `slv_focus_anual`: data da pesquisa, indicador, ano previsto, mediana, média,
  número de respondentes.

## Gold
**`gld_focus_vs_realizado`**: uma linha por indicador × ano previsto × horizonte.
- Horizontes: última pesquisa até 31/12 do ano anterior, 30/06 e 30/09 do próprio ano.
- Realizado: Selic no fim do ano; IPCA acumulado no ano; dólar conforme a definição vigente
  na data da pesquisa (PTAX do último dia útil, ou média de dezembro após a mudança).
- **Chute simples** ("fica como está"), só com o que era conhecido na data: Selic e PTAX do
  dia; IPCA de 12 meses até o último mês já publicado.
- Erro = previsto − realizado, para o Focus e para o chute.
- Anos ainda não fechados (2026) aparecem como "em aberto" e não entram nas médias.

**`gld_defasagem_credito`**: correlação entre a variação da Selic e a variação dos juros do
crédito e da inadimplência, com atrasos de 0 a 24 meses.

**A conferir antes de pontuar:** a data exata em que o BCB mudou a definição do câmbio anual,
em documento do próprio BCB. Sem isso, o dólar não é publicado.

## Página (`site/`)
| Aba | Conteúdo |
|---|---|
| Panorama | Selic, IPCA 12m, dólar e inadimplência desde 2011 |
| Crédito | repasse aos juros e defasagem da inadimplência, com aviso de que não prova causa |
| Previsões | Focus × realizado por ano e horizonte, com o sentido do erro |
| Chute simples | erro médio do Focus × "fica como está" |
| Como foi feito | arquitetura, testes, limitações, fontes (ODbL) e data dos dados |

Rodapé em todas: projeto de estudo, não é recomendação de investimento, link para abrir issue
em caso de erro.

- `exportar/gerar_json.py` lê a gold e grava `site/dados/*.json` (versionados).
- HTML, CSS e JavaScript sem etapa de build, no padrão visual acima. Gráficos com Chart.js por CDN, versão fixa e
  verificação de integridade. Nada é instalado.
- Publicação por GitHub Actions no GitHub Pages:
  `https://deiksoncamargo.github.io/pipeline-banco-central/`.
- Precisa funcionar no celular.

## Testes
- Unitários no dbt: escolha da pesquisa por horizonte, chute simples sem olhar o futuro e
  cálculo do erro.
- `unittest` para a extração do Focus e o exportador.
- Conferência da página no navegador, em desktop e celular.

## Publicação
Commits ficam locais. O envio ao GitHub e a ativação do Pages são feitos com sua aprovação.

## Ajustes do protótipo (23/12/2026)

- LinkedIn em azul e GitHub em preto.
- Todos os projetos aparecem como itens iguais na lista, e cada um tem a sua página, com o link
  do repositório ou do projeto publicado.
- Camadas do medalhão representadas por moedas de bronze, prata e ouro desenhadas em SVG.
- Ferramentas logo abaixo dos botões do topo, agrupadas, sem letreiro animado.
- Textos sem travessão.
- Páginas de projeto com propósito, o que foi feito, resultado e links. Só ficam projetos com algo para mostrar (painel
  acessível ou resultado): medalhão, Curry Company e Mídia paga.
