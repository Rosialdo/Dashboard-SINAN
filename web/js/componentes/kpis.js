/* Quadros de indicadores do topo (notificações, confirmados, incidência...). */

import { agravoAtual, termo } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { cap, dataBR, esc, fmt } from "../nucleo/util.js";
import { textoVariacao } from "../nucleo/variacao.js";

export const PRIVADO = "Não mostrado no recorte por município, para proteger a privacidade das pessoas.";

/** Um quadro. ``ajuda`` aparece no ícone "i"; ``variacao`` é HTML pronto, posto depois do valor. */
export function kpi(rotulo, valor, ajuda, sub = "", pilula = "", variacao = "") {
  return `<div class="card kpi"><div class="kpi-rotulo">${rotulo}
    <span class="info" data-tip="${esc(ajuda)}" tabindex="0" aria-label="${esc(ajuda)}">${ico("info")}</span></div>
    <div class="kpi-valor">${valor}</div>${variacao}${sub ? `<div class="kpi-sub">${sub}</div>` : ""}${pilula ? `<span class="pilula">${pilula}</span>` : ""}</div>`;
}

/** Os seis quadros, a partir de ``indicadores`` da API. */
export function htmlKpis(ind) {
  const ag = agravoAtual();
  const t = termo();
  const privado = ind.obitos === null; // site publicado com município escolhido
  const pct = ind.notificacoes ? 100 * ind.confirmados / ind.notificacoes : null;
  const v = ind.variacao;
  const htmlVar = (chave) => {
    const t = v && textoVariacao(v[chave], v.ano_anterior);
    if (!t) return "";
    const dica = v.semana === 53
      ? `Ano inteiro de ${v.ano} comparado com ${v.ano_anterior}, só na área dos arquivos baixados.`
      : `Semanas epidemiológicas 1 a ${v.semana} de ${v.ano} e de ${v.ano_anterior}, só na área dos arquivos baixados. `
        + "As últimas semanas ainda recebem notificações e muitos casos ainda não foram classificados: uma queda pode ser só atraso.";
    return `<div class="kpi-var" data-tip="${esc(dica)}" tabindex="0" aria-label="${esc(`${v.ano}: ${t.texto}. ${dica}`)}">${v.ano}: `
      + `${t.seta ? `<span aria-hidden="true">${t.seta}</span> ` : ""}${esc(t.texto)}</div>`;
  };
  const conf = ag.todos_casos
    ? kpi("Casos", fmt(ind.confirmados), "Para este agravo toda notificação é um caso.", "", "", htmlVar("confirmados"))
    : kpi("Confirmados", fmt(ind.confirmados), "Notificações com classificação final confirmada.", "",
          pct !== null ? `${fmt(pct, 1)}% das notificações` : "", htmlVar("confirmados"));
  const inc = ind.incidencia === null
    ? kpi("Incidência", "–", "Não é calculada com filtro de sexo ou faixa etária, nem na contagem pelo município de notificação, porque a população não corresponde aos casos.")
    : kpi("Incidência", fmt(ind.incidencia, 1), `${cap(t)} por 100 mil habitantes${ind.n_anos > 1 ? " por ano (média do período)" : ""}. População: IBGE.`,
          ind.n_anos > 1 ? "por 100 mil hab./ano" : "por 100 mil hab.");
  const hosp = ind.hosp_informado
    ? kpi("Hospitalizados", fmt(ind.hospitalizados), "Casos confirmados com hospitalização registrada.", "",
          `${fmt(100 * ind.hospitalizados / ind.hosp_informado, 1)}% dos informados`)
    : kpi("Última notificação", ind.ultima_notificacao ? dataBR(ind.ultima_notificacao) : "–",
          "Data da notificação mais recente nos dados filtrados.");
  return `<section class="kpis" aria-label="Indicadores">
    ${kpi("Notificações", fmt(ind.notificacoes), "Total de fichas notificadas no período e área, qualquer que seja a classificação.", "", "", htmlVar("notificacoes"))}
    ${conf}${inc}
    ${kpi("Óbitos", fmt(ind.obitos), privado ? PRIVADO : "Óbitos pelo agravo notificado entre os casos confirmados (não inclui óbito por outras causas).",
          privado ? "não mostrado por município" : "", "", htmlVar("obitos"))}
    ${kpi("Letalidade", ind.letalidade === null ? "–" : `${fmt(ind.letalidade, 2)}%`, privado ? PRIVADO : "Óbitos pelo agravo ÷ casos confirmados × 100.",
          privado ? "não mostrado por município" : "")}
    ${hosp}
  </section>`;
}

/** Preenche o #kpis da tela com os indicadores. */
export function mostrarKpis(ind) {
  const el = document.querySelector("#kpis");
  if (el) el.innerHTML = htmlKpis(ind);
}
