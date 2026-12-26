/* Tela "Exige atenção esta semana": nível da última semana de cada agravo baixado. */

import { erroHtml, esqueleto } from "../componentes/blocos.js";
import { api } from "../nucleo/api.js";
import { estado } from "../nucleo/estado.js";
import { normalizarFiltros, query } from "../nucleo/filtros.js";
import { irPara } from "../nucleo/navegacao.js";
import { $, dataBR, esc, fmt } from "../nucleo/util.js";

const fx = (x) => fmt(x, Number.isInteger(x) ? 0 : 1);

const SEM_INFO = {
  sem_historico: (i) => i.motivo_historico === "poucos_anos_validos"
    ? "Sem histórico suficiente (sobraram poucos anos sem surto)"
    : "Sem histórico suficiente (são precisos 5 anos anteriores completos baixados)",
  sem_dados_periodo: () => "Sem dados do período (a semana não foi baixada ou o arquivo está vazio)",
  erro: () => "Não foi possível calcular este agravo",
};

function pendencias(i, ocultas) {
  if (i.em_aberto_60 > 0)
    return `<span class="atencao-pend">${fmt(i.em_aberto_60)} ${i.em_aberto_60 === 1 ? "ficha" : "fichas"} em aberto (sem classificação) há mais de 60 dias, notificadas neste ano e no anterior</span>`;
  if (i.em_aberto_60 === null && !ocultas && !["sem_dados_periodo", "erro"].includes(i.estado)) return `<span class="atencao-pend">pendências: não se aplica a este agravo</span>`;
  return "";
}

function dataArquivo({ arquivo: a }) {
  return a ? `<span class="atencao-pend">Arquivo do DATASUS de ${a.ano}, ${a.data ? `gerado em ${dataBR(a.data)}` : "data não informada"}</span>` : "";
}

function linha(i, d, texto, detalhe = "") {
  const outra = i.semana && d.semana && (i.semana.ano !== d.semana.ano || i.semana.semana !== d.semana.semana);
  return `<li><button type="button" class="atencao-linha" data-agravo="${esc(i.agravo)}">
    <strong>${esc(i.nome)}</strong>: ${texto}
    ${outra ? `<span class="atencao-outra">semana ${i.semana.semana}${i.semana.ano !== d.semana.ano ? ` de ${i.semana.ano}` : ""}</span>` : ""}
    ${detalhe}${pendencias(i, d.contagens_ocultas)}${dataArquivo(i)}</button></li>`;
}

function acima(i, d) {
  const num = i.casos == null ? "" : ` (${fmt(i.casos)} casos; faixa até ${fx(i.esperado_ate)})`;
  const zero = i.faixa_zero ? ": faixa histórica zero: poucos casos, confira" : "";
  const muns = i.municipios_acima.map((m) => `<li>${esc(m.municipio)}${d.contagens_ocultas ? ""
    : `: ${fmt(m.casos_semana)} casos; faixa até ${fx(m.esperado_ate)}`}${m.faixa_zero ? " (faixa histórica zero: poucos casos, confira)" : ""}</li>`).join("");
  return linha(i, d, `acima da faixa histórica${num}${zero}`, muns ? `<ul class="atencao-muns">${muns}</ul>` : "");
}

function bloco(titulo, classe, lis, vazio) {
  return `<section class="card card-corpo atencao-bloco ${classe}"><h2>${titulo}</h2>
    ${lis.length ? `<ul class="atencao-lista">${lis.join("")}</ul>` : `<p class="card-sub">${vazio}</p>`}</section>`;
}

export async function montar(raiz, pedido) {
  raiz.insertAdjacentHTML("beforeend", `<div id="atencao">${esqueleto(160)}</div>`);
  let d;
  try { d = await api(`/api/atencao?${query()}`); } catch (e) { if (pedido === estado.pedido) $("#atencao").innerHTML = erroHtml(e); return; }
  if (pedido !== estado.pedido) return;
  const it = (...e) => d.itens.filter((i) => e.includes(i.estado));
  const s = d.semana;
  $("#atencao").innerHTML = `
    <p class="card-sub">${s ? `Última semana epidemiológica considerada: ${s.semana} (${dataBR(s.inicio)} a ${dataBR(s.fim)})` : ""}</p>
    <p class="card-sub">Conta as ${esc(d.contagem_texto)}. Mostra todos os agravos baixados.</p>
    <p class="card-sub">É um sinal para investigar, não a declaração de uma epidemia. A última semana ainda recebe notificações atrasadas: "sem alerta" não quer dizer que os casos caíram.</p>
    ${d.contagens_ocultas ? `<p class="card-sub">No site publicado, os números de casos da semana por município não são mostrados, para proteger a privacidade; use o painel instalado no computador para vê-los.</p>` : ""}
    ${d.nao_mostrados.length ? `<p class="card-sub" id="nao-mostrados">Não aparecem aqui com um município, uma regional de saúde ou o Distrito Federal (sozinho ou, às vezes, junto com outro estado), para proteger a privacidade das pessoas: ${esc(d.nao_mostrados.join(", "))}.</p>` : ""}
    ${bloco("Acima da faixa histórica", "atencao-acima", it("acima").map((i) => acima(i, d)), "Nenhum agravo acima da faixa histórica.")}
    ${bloco("Sem alerta", "atencao-sem-alerta", it("dentro", "abaixo").map((i) =>
      linha(i, d, i.casos === 0 ? "sem alerta. Nenhum caso na semana" : "sem alerta")), "Nenhum agravo neste grupo.")}
    ${bloco("Sem informação suficiente", "atencao-sem-info", it("sem_historico", "sem_dados_periodo", "erro").map((i) =>
      linha(i, d, SEM_INFO[i.estado](i))), "Nenhum agravo neste grupo.")}`;
  $("#atencao").addEventListener("click", (e) => {
    const b = e.target.closest("[data-agravo]");
    if (!b) return;
    // sem mudarFiltro: ele redesenha e o irPara redesenharia de novo (dois pedidos)
    Object.assign(estado.f, { agravo: b.dataset.agravo, ini: null, fim: null });
    normalizarFiltros();
    irPara("visao-geral");
  });
}
