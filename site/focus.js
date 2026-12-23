(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var todos = function (sel, el) { return Array.from((el || document).querySelectorAll(sel)); };
  var MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
  var escolha = { funil: "IPCA", indicador: "IPCA", horizonte: 12 };
  var graficos = {}, dados, desenhadas = {};

  // ---------- texto ----------
  function num(v, casas) {
    if (v === null || v === undefined) return "";
    casas = casas === undefined ? 2 : casas;
    return v.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });
  }
  function sinal(v) { return v === null ? "" : (v > 0 ? "+" : "") + num(v); }
  function pontos(v) { return num(v) + (Math.abs(v) < 2 ? " ponto" : " pontos"); }
  function mesAno(m) { return MESES[+m.slice(5, 7) - 1] + "/" + m.slice(0, 4); }
  function dataBr(d) { return d.split("-").reverse().join("/"); }
  function em(ind) { return ind === "Selic" ? "a Selic" : "o IPCA"; }

  function tabela(alvo, colunas, linhas) {
    var caixa = document.createElement("div"), t = document.createElement("table");
    caixa.className = "tabela";
    caixa.tabIndex = 0;
    function por(pai, tag, texto, escopo) {
      var c = document.createElement(tag);
      c.textContent = texto;
      if (escopo) c.scope = escopo;
      pai.appendChild(c);
    }
    var cab = t.createTHead().insertRow(), corpo = t.createTBody();
    colunas.forEach(function (c) { por(cab, "th", c, "col"); });
    linhas.forEach(function (l) {
      var tr = corpo.insertRow();
      l.forEach(function (v, i) { por(tr, i ? "td" : "th", v, i ? null : "row"); });
    });
    caixa.appendChild(t);
    todos(".tabela", alvo).forEach(function (x) { x.remove(); });
    alvo.appendChild(caixa);
  }

  // ---------- gráficos ----------
  function cor(nome) { return getComputedStyle(document.documentElement).getPropertyValue(nome).trim(); }
  function cores() {
    return { tinta: cor("--ink"), apagado: cor("--muted"), linha: cor("--line"), focus: cor("--focus"),
             chute: cor("--chute"), fundo: cor("--fundo-grafico"), pagina: cor("--bg") };
  }

  function desenhar(id, descricao, montar) {
    var tela = $(id);
    if (graficos[id]) graficos[id].destroy();
    if (!window.Chart) {
      var aviso = document.createElement("p");
      aviso.className = "sem-grafico";
      aviso.textContent = "O gráfico não carregou. Os números estão na tabela.";
      if (tela) tela.replaceWith(aviso);
      todos("details").forEach(function (d) { d.open = true; });
      return;
    }
    tela.setAttribute("aria-label", descricao);
    var c = cores(), conf = montar(c), o = conf.options = conf.options || {};
    Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
    Chart.defaults.font.size = 12;
    Chart.defaults.color = c.apagado;
    o.responsive = true;
    o.maintainAspectRatio = false;
    o.animation = false;
    o.plugins = Object.assign({ legend: { display: false } }, o.plugins);
    o.plugins.tooltip = Object.assign({
      backgroundColor: c.tinta, titleColor: c.pagina, bodyColor: c.pagina, padding: 10,
      cornerRadius: 8, displayColors: false
    }, o.plugins.tooltip);
    Object.keys(o.scales).forEach(function (k) {
      var e = o.scales[k];
      e.border = Object.assign({ display: false }, e.border);
      e.grid = Object.assign({ color: c.linha, drawTicks: false }, e.grid);
      e.ticks = Object.assign({ padding: 8, maxRotation: 0 }, e.ticks);
    });
    graficos[id] = new Chart(tela, conf);
  }

  function eixoAnos(linhas) {
    var anos = linhas.map(function (l) { return l.ano_previsto; });
    var abertos = {};
    linhas.forEach(function (l) { if (!l.ano_fechado) abertos[l.ano_previsto] = true; });
    return {
      type: "linear", min: Math.min.apply(null, anos) - 0.6, max: Math.max.apply(null, anos) + 0.6,
      grid: { display: false },
      afterBuildTicks: function (e) {
        e.ticks = Array.from(new Set(anos)).map(function (a) { return { value: a }; });
      },
      ticks: { autoSkip: false, callback: function (v) { return abertos[v] ? [String(v), "em aberto"] : String(v); } }
    };
  }

  // limites comuns a gráficos que se comparam, arredondados ao passo do eixo
  function limites(valores, passo) {
    return { min: Math.floor(Math.min.apply(null, valores) / passo) * passo,
             max: Math.ceil(Math.max.apply(null, valores) / passo) * passo };
  }

  function linhasDe(ind) { return dados.previsoes.linhas.filter(function (l) { return l.indicador === ind; }); }
  function resumoDe(ind, h) {
    return dados.previsoes.resumo.find(function (r) { return r.indicador === ind && r.horizonte_meses === h; });
  }

  function funil() {
    var ind = escolha.funil, linhas = linhasDe(ind), longe = resumoDe(ind, 12), perto = resumoDe(ind, 3);
    var fechados = linhas.filter(function (l) { return l.ano_fechado; });
    var periodo = "de " + fechados[0].ano_previsto + " a " + fechados[fechados.length - 1].ano_previsto;
    var frase = "Doze meses antes, o Focus errou " + em(ind) + " em " + pontos(longe.erro_medio_focus) +
      ", em média, " + periodo + ". Três meses antes, o erro médio caiu para " + pontos(perto.erro_medio_focus) + ".";
    $("l-funil").textContent = frase;

    var realizado = [], focus = [], recuo = { 12: -0.26, 6: 0, 3: 0.26 };
    fechados.filter(function (l) { return l.horizonte_meses === 12; }).forEach(function (l) {
      realizado.push({ x: l.ano_previsto - 0.42, y: l.realizado }, { x: l.ano_previsto + 0.42, y: l.realizado },
                     { x: l.ano_previsto + 0.5, y: null });
    });
    linhas.forEach(function (l) {
      focus.push({ x: l.ano_previsto + recuo[l.horizonte_meses], y: l.focus, linha: l });
      if (l.horizonte_meses === 3) focus.push({ x: l.ano_previsto + 0.5, y: null });
    });
    desenhar("g-funil", "Focus e realizado de " + ind + " por ano. " + frase, function (c) {
      return {
        type: "scatter",
        data: { datasets: [
          { data: focus, showLine: true, borderColor: c.focus, borderWidth: 1.5, pointBackgroundColor: c.focus,
            pointBorderColor: c.fundo, pointBorderWidth: 1.5, pointRadius: 5.5, pointHoverRadius: 7, pointHitRadius: 14 },
          { data: realizado, showLine: true, borderColor: c.tinta, borderWidth: 3, pointRadius: 0, pointHitRadius: 0, order: -1,
            pointHoverRadius: 0 }
        ] },
        options: {
          interaction: { mode: "nearest", intersect: true },
          scales: { x: eixoAnos(linhas), y: { beginAtZero: true, ticks: { callback: function (v) { return num(v, 0) + "%"; } } } },
          plugins: { tooltip: { callbacks: {
            title: function (i) { return i.length ? String(i[0].raw.linha.ano_previsto) : ""; },
            label: function (i) {
              var l = i.raw.linha;
              return [l.horizonte_meses + " meses antes: " + num(l.focus) + "%"].concat(
                l.ano_fechado ? ["Realizado: " + num(l.realizado) + "%", "Diferença: " + sinal(l.erro_focus)] : ["Ano em aberto"]);
            }
          } } }
        }
      };
    });
    var anos = Array.from(new Set(linhas.map(function (l) { return l.ano_previsto; })));
    tabela($("n-funil"), ["Ano", "12 meses antes", "6 meses antes", "3 meses antes", "Realizado"], anos.map(function (a) {
      var doAno = linhas.filter(function (l) { return l.ano_previsto === a; });
      function de(h) { var l = doAno.find(function (x) { return x.horizonte_meses === h; }); return l ? num(l.focus) : ""; }
      return [String(a), de(12), de(6), de(3), doAno[0].ano_fechado ? num(doAno[0].realizado) : "em aberto"];
    }));
  }

  function serieMensal(id, nome, series, unidade) {
    var m = dados.panorama.meses;
    desenhar(id, nome + ", de " + mesAno(m[0]) + " a " + mesAno(m[m.length - 1]) + ".", function (c) {
      return {
        type: "line",
        data: { labels: m, datasets: series.map(function (s) {
          return { label: s.rotulo, data: dados.panorama[s.campo], borderColor: c[s.cor], borderWidth: 2, pointRadius: 0,
                   pointHoverRadius: 4, pointHoverBackgroundColor: c[s.cor], tension: 0 };
        }) },
        options: {
          interaction: { mode: "index", intersect: false },
          scales: {
            x: { grid: { display: false }, ticks: { autoSkip: false, callback: function (v) {
              var r = m[v]; return r.slice(5) === "01" && (+r.slice(0, 4)) % 3 === 0 ? r.slice(0, 4) : null; } } },
            y: { beginAtZero: true, ticks: { maxTicksLimit: 6, callback: function (v) { return num(v, 0) + unidade; } } }
          },
          plugins: { tooltip: { callbacks: {
            title: function (i) { return i.length ? mesAno(i[0].label) : ""; },
            label: function (i) { return (series.length > 1 ? i.dataset.label + ": " : "") + num(i.parsed.y) + unidade; }
          } } }
        }
      };
    });
  }

  function ultimo(campo) {
    var v = dados.panorama[campo], i = v.length - 1;
    while (v[i] === null) i--;
    return { valor: v[i], mes: mesAno(dados.panorama.meses[i]) };
  }

  function panorama() {
    var s = ultimo("selic_meta"), i = ultimo("ipca_12m"), d = ultimo("dolar_medio"), n = ultimo("inadimplencia");
    $("l-panorama").textContent = "Últimos valores: Selic em " + num(s.valor) + "% (" + s.mes + "), IPCA em 12 meses de " +
      num(i.valor) + "% (" + i.mes + "), dólar a R$ " + num(d.valor) + " (" + d.mes + ") e " + num(n.valor) +
      "% do crédito em atraso há mais de 90 dias (" + n.mes + ").";
    serieMensal("g-selic", "Meta Selic", [{ campo: "selic_meta", cor: "tinta" }], "%");
    serieMensal("g-ipca", "IPCA em 12 meses", [{ campo: "ipca_12m", cor: "tinta" }], "%");
    serieMensal("g-dolar", "Dólar médio do mês", [{ campo: "dolar_medio", cor: "tinta" }], "");
    serieMensal("g-inad", "Inadimplência", [{ campo: "inadimplencia", cor: "tinta" }], "%");
    var p = dados.panorama;
    tabela($("n-panorama"), ["Mês", "Selic", "IPCA 12 meses", "Dólar", "Inadimplência"], p.meses.map(function (m, k) {
      return [mesAno(m), num(p.selic_meta[k]), num(p.ipca_12m[k]), num(p.dolar_medio[k]), num(p.inadimplencia[k])];
    }).reverse());
  }

  function maiorAtraso(serie) {
    return dados.credito.filter(function (l) { return l.serie === serie; })
      .reduce(function (a, b) { return b.correlacao > a.correlacao ? b : a; });
  }

  function credito() {
    var p = dados.panorama, validos = p.spread_credito_pp.filter(function (v) { return v !== null; });
    $("l-credito").textContent = "Os dois andam na mesma direção, com uma distância grande: a taxa média do crédito ficou entre " +
      num(Math.min.apply(null, validos), 1) + " e " + num(Math.max.apply(null, validos), 1) + " pontos acima da Selic.";
    serieMensal("g-credito", "Taxa média do crédito e meta Selic", [
      { campo: "juros_credito", cor: "tinta", rotulo: "Crédito" }, { campo: "selic_meta", cor: "focus", rotulo: "Selic" }], "%");

    var j = maiorAtraso("juros_credito"), n = maiorAtraso("inadimplencia");
    $("l-defasagem").textContent = "Quando a Selic muda, a relação com os juros do crédito é mais forte " + j.atraso_meses +
      " meses depois (correlação de " + num(j.correlacao) + "). Com a inadimplência, o ponto mais alto vem " + n.atraso_meses +
      " meses depois, e é mais fraco (" + num(n.correlacao) + ").";
    var faixa = limites(dados.credito.map(function (l) { return l.correlacao; }), 0.2);
    [["g-def-juros", "juros_credito", j], ["g-def-inad", "inadimplencia", n]].forEach(function (x) {
      var linhas = dados.credito.filter(function (l) { return l.serie === x[1]; });
      desenhar(x[0], "Correlação por atraso, com o maior valor em " + x[2].atraso_meses + " meses.", function (c) {
        return {
          type: "bar",
          data: { labels: linhas.map(function (l) { return l.atraso_meses; }), datasets: [{
            data: linhas.map(function (l) { return l.correlacao; }), borderRadius: 3, categoryPercentage: 0.9, barPercentage: 0.8,
            backgroundColor: linhas.map(function (l) { return l === x[2] ? c.focus : c.apagado; }) }] },
          options: {
            interaction: { mode: "index", intersect: false },
            scales: { x: { grid: { display: false }, ticks: { autoSkip: false, callback: function (v) { return v % 6 ? null : v; } } },
                      y: { min: faixa.min, max: faixa.max, ticks: { stepSize: 0.2, callback: function (v) { return num(v, 1); } } } },
            plugins: { tooltip: { callbacks: {
              title: function (i) { return i.length ? i[0].label + " meses depois" : ""; },
              label: function (i) { return "Correlação: " + num(i.parsed.y); }
            } } }
          }
        };
      });
    });
    var inad = dados.credito.filter(function (l) { return l.serie === "inadimplencia"; });
    tabela($("n-credito"), ["Meses depois", "Juros do crédito", "Inadimplência"],
      dados.credito.filter(function (l) { return l.serie === "juros_credito"; }).map(function (l, k) {
        return [String(l.atraso_meses), num(l.correlacao), num(inad[k].correlacao)];
      }));
  }

  function previsoes() {
    var ind = escolha.indicador, h = escolha.horizonte, r = resumoDe(ind, h);
    var linhas = linhasDe(ind).filter(function (l) { return l.horizonte_meses === h && l.ano_fechado; });
    var pior = linhas.reduce(function (a, b) { return Math.abs(b.erro_focus) > Math.abs(a.erro_focus) ? b : a; });
    var faixa = limites(dados.previsoes.linhas.map(function (l) { return l.erro_focus || 0; }), 2);
    var exatos = linhas.filter(function (l) { return l.erro_focus === 0; }).length;
    var frase = "Com " + h + " meses de antecedência, o Focus previu menos do que aconteceu em " + r.focus_abaixo + " dos " +
      r.anos + " anos" + (exatos ? " e acertou em cheio em " + exatos : "") + ". O maior erro foi em " + pior.ano_previsto +
      ": previsão de " + num(pior.focus) + "% e resultado de " + num(pior.realizado) + "%.";
    $("l-previsoes").textContent = frase;
    desenhar("g-previsoes", "Erro do Focus para " + ind + " por ano. " + frase, function (c) {
      return {
        type: "bar",
        data: { labels: linhas.map(function (l) { return l.ano_previsto; }), datasets: [{
          data: linhas.map(function (l) { return l.erro_focus; }), backgroundColor: c.focus, borderRadius: 4,
          categoryPercentage: 0.8, barPercentage: 0.7, minBarLength: 2 }] },
        options: {
          interaction: { mode: "index", intersect: false },
          scales: { x: { grid: { display: false }, ticks: { autoSkip: false } },
                    // mesma escala nas três antecedências, para dar para comparar
                    y: { min: faixa.min, max: faixa.max, ticks: { stepSize: 2, callback: function (v) { return (v > 0 ? "+" : "") + num(v, 0); } },
                         grid: { color: function (g) { return g.tick.value === 0 ? c.apagado : c.linha; } } } },
          plugins: { tooltip: { callbacks: { label: function (i) {
            var l = linhas[i.dataIndex];
            return ["Previsto: " + num(l.focus) + "%", "Realizado: " + num(l.realizado) + "%", "Diferença: " + sinal(l.erro_focus)];
          } } } }
        }
      };
    });
    tabela($("n-previsoes"), ["Ano", "Pesquisa de", "Previsto", "Realizado", "Diferença"], linhas.map(function (l) {
      return [String(l.ano_previsto), dataBr(l.data_pesquisa), num(l.focus), num(l.realizado), sinal(l.erro_focus)];
    }));
  }

  function chute() {
    var r = dados.previsoes.resumo;
    var ganha = r.filter(function (x) { return x.erro_medio_focus < x.erro_medio_chute; }).length;
    var i12 = resumoDe("IPCA", 12), s12 = resumoDe("Selic", 12);
    var frase = (ganha === r.length ? "Na média, sim, em todas as comparações." : "Na média, em " + ganha + " das " + r.length + " comparações.") +
      " Mas a vantagem não aparece todo ano: com 12 meses de antecedência, o Focus ficou mais perto em " + i12.focus_mais_perto +
      " dos " + i12.anos + " anos no IPCA e em " + s12.focus_mais_perto + " dos " + s12.anos + " na Selic.";
    $("l-chute").textContent = frase;
    var rotulos = r.map(function (x) { return x.indicador + ", " + x.horizonte_meses + " meses"; });
    desenhar("g-chute", "Erro médio do Focus e do chute simples. " + frase, function (c) {
      function serie(campo) { return r.map(function (x, k) { return { x: x[campo], y: k }; }); }
      var ligas = [];
      r.forEach(function (x, k) { ligas.push({ x: x.erro_medio_focus, y: k }, { x: x.erro_medio_chute, y: k }, { x: null, y: null }); });
      return {
        type: "scatter",
        data: { datasets: [
          { label: "Focus", data: serie("erro_medio_focus"), backgroundColor: c.focus, borderColor: c.focus, pointRadius: 7, pointHoverRadius: 8, pointHitRadius: 14 },
          { label: "Chute simples", data: serie("erro_medio_chute"), backgroundColor: c.chute, borderColor: c.chute, pointStyle: "rectRot", pointRadius: 8, pointHoverRadius: 9, pointHitRadius: 14 },
          { data: ligas, showLine: true, borderColor: c.apagado, borderWidth: 1.5, pointRadius: 0, pointHitRadius: 0, pointHoverRadius: 0 }
        ] },
        options: {
          interaction: { mode: "nearest", intersect: true },
          scales: {
            x: { min: 0, max: Math.ceil(Math.max.apply(null, r.map(function (x) { return Math.max(x.erro_medio_chute, x.erro_medio_focus); }))),
                 ticks: { stepSize: 1, callback: function (v) { return num(v, 0); } } },
            y: { reverse: true, min: -0.5, max: r.length - 0.5, grid: { display: false },
                 afterBuildTicks: function (e) { e.ticks = r.map(function (_, k) { return { value: k }; }); },
                 ticks: { color: c.tinta, autoSkip: false, callback: function (v) { return rotulos[v]; } } }
          },
          plugins: { tooltip: { callbacks: {
            title: function (i) { return i.length ? rotulos[i[0].raw.y] + " antes" : ""; },
            label: function (i) { return i.dataset.label + ": erro médio de " + num(i.raw.x); }
          } } }
        }
      };
    });
    tabela($("placar"), ["Comparação", "Erro do Focus", "Erro do chute", "Focus mais perto", "Chute mais perto", "Empate"],
      r.map(function (x, k) {
        return [rotulos[k] + " antes", num(x.erro_medio_focus), num(x.erro_medio_chute),
                x.focus_mais_perto + " anos", x.chute_mais_perto + " anos", x.empates + " anos"].map(function (t) {
          return t.replace(/^1 anos$/, "1 ano").replace(/^0 anos$/, "nenhum");
        });
      }));
  }

  // ---------- abas e filtros ----------
  var PARTES = { panorama: panorama, credito: credito, previsoes: previsoes, chute: chute, como: function () {} };
  var abas = todos("[role=tab]");
  function abrir(nome, focar) {
    if (!PARTES[nome]) nome = "panorama";
    abas.forEach(function (a) {
      var ativa = a.getAttribute("aria-controls") === nome;
      a.setAttribute("aria-selected", ativa);
      a.tabIndex = ativa ? 0 : -1;
      $(a.getAttribute("aria-controls")).hidden = !ativa;
      if (ativa && focar) a.focus();
    });
    // só desenha à vista: gráfico em aba escondida nasce com tamanho zero
    if (!desenhadas[nome]) { desenhadas[nome] = true; PARTES[nome](); }
  }
  function aberta() { return abas.find(function (a) { return a.tabIndex === 0; }).getAttribute("aria-controls"); }

  function ligar() {
    abas.forEach(function (a, i) {
      function ir(destino, focar) {
        var nome = destino.getAttribute("aria-controls");
        history.replaceState(null, "", "#" + nome);
        abrir(nome, focar);
      }
      a.addEventListener("click", function () { ir(a); });
      a.addEventListener("keydown", function (e) {
        var j = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: abas.length - 1 }[e.key];
        if (j === undefined) return;
        e.preventDefault();
        ir(abas[(j + abas.length) % abas.length], true);
      });
    });
    addEventListener("hashchange", function () { abrir(location.hash.slice(1)); });
    todos("[data-opcao]").forEach(function (grupo) {
      var nome = grupo.dataset.opcao;
      grupo.addEventListener("click", function (e) {
        var b = e.target.closest("button");
        if (!b) return;
        escolha[nome] = nome === "horizonte" ? +b.value : b.value;
        todos("button", grupo).forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
        if (nome === "funil") funil(); else previsoes();
      });
    });
    new MutationObserver(function () {
      desenhadas = {};
      funil();
      abrir(aberta());
    }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-tema"] });
  }

  Promise.all(["panorama", "credito", "previsoes", "sobre"].map(function (nome) {
    return fetch("dados/" + nome + ".json").then(function (r) {
      if (!r.ok) throw new Error(nome + ": " + r.status);
      return r.json();
    });
  })).then(function (r) {
    dados = { panorama: r[0], credito: r[1], previsoes: r[2], sobre: r[3] };
    $("estado").hidden = true;
    $("conteudo").hidden = false;
    $("datas").textContent = "Dados coletados em " + dataBr(dados.sobre.dados_de) + ". Última pesquisa Focus: " +
      dataBr(dados.sobre.ultima_pesquisa) + ".";
    funil();
    abrir(location.hash.slice(1));
    ligar();
  }).catch(function (e) {
    console.error(e);
    $("conteudo").hidden = true;
    $("estado").hidden = false;
    $("estado").textContent = "Não foi possível carregar os dados. Recarregue a página para tentar de novo.";
  });
})();
