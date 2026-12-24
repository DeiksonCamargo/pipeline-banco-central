(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var CAMPOS = ["renda", "contas", "preco", "entrada", "nparc", "juro"];

  function num(v) { return v.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function brl(v) { return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
  function dataBr(d) { return d.split("-").reverse().join("/"); }
  // parcela fixa (tabela Price)
  function parcela(valor, n, taxa) { return taxa ? valor * taxa / (1 - Math.pow(1 + taxa, -n)) : valor / n; }

  function momento(m, previsoes) {
    var selic = m.selic.valor, esperada = m.focus_selic.mediana;
    var erros = previsoes.linhas.filter(function (l) {
      return l.indicador === "Selic" && l.horizonte_meses === 12 && l.ano_fechado;
    }).map(function (l) { return Math.abs(l.erro_focus); });
    var erro = erros.reduce(function (a, b) { return a + b; }, 0) / erros.length;
    var rumo = esperada < selic ? "uma queda" : esperada > selic ? "uma alta" : "estabilidade";
    $("momento").textContent = "A Selic está em " + num(selic) + "% ao ano (consulta de " +
      dataBr(m.selic.consultado_em) + "). No Focus de " + dataBr(m.focus_selic.data) + ", o mercado espera " +
      num(esperada) + "% no fim de " + m.focus_selic.ano + " (" + rumo + ") e inflação de " +
      num(m.focus_ipca.mediana) + "% em " + m.focus_ipca.ano + ". O Focus erra: a previsão da Selic para 12 meses errou em média " +
      num(erro) + " pontos.";
  }

  function simular() {
    var v = function (id) { return parseFloat($(id).value) || 0; };
    var renda = v("renda"), fin = v("preco") - v("entrada"), n = Math.floor(v("nparc"));
    var saida = $("resultado");
    saida.textContent = "";
    function linha(texto, forte) {
      var p = document.createElement(forte ? "strong" : "p");
      p.textContent = texto;
      saida.appendChild(p);
    }
    if (!(renda > 0 && fin > 0 && n > 0)) { linha("Preencha renda, preço e número de parcelas para ver a conta."); return; }
    var pmt = parcela(fin, n, v("juro") / 100), total = v("contas") + pmt, sobra = renda - total, pct = total / renda * 100;
    linha("Parcela: " + brl(pmt) + ". Juros no total: " + brl(pmt * n - fin) + ".");
    linha("Comprometido: " + pct.toFixed(0) + "% da renda. Sobra: " + brl(sobra) + " por mês.");
    linha(sobra < 0 ? "A conta não fecha: as parcelas e contas passam da renda."
      : pct > 30 ? "Atenção: contas e parcelas passariam de 30% da renda, um limite de referência bastante usado. Se as contas incluem moradia e comida, olhe principalmente a sobra."
      : "Contas e parcelas ficam dentro de 30% da renda, uma referência comum.", true);
    linha("Guardando o valor da parcela por 12 meses, você junta " + brl(pmt * 12) + ", sem contar rendimento. O preço do bem também pode subir nesse tempo.");
    linha("Antes de decidir: dá para esperar? Há reserva para imprevisto? A renda é estável?");
  }

  CAMPOS.forEach(function (id) { $(id).addEventListener("input", simular); });
  simular();

  Promise.all(["momento", "previsoes"].map(function (nome) {
    return fetch("dados/" + nome + ".json").then(function (r) {
      if (!r.ok) throw new Error(nome + ": " + r.status);
      return r.json();
    });
  })).then(function (r) { momento(r[0], r[1]); }).catch(function (e) {
    console.error(e);
    $("momento").textContent = "Não foi possível carregar a Selic e o Focus. A conta abaixo funciona mesmo assim.";
  });
})();
