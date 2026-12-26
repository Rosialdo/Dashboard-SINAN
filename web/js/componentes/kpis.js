/* Quadros de indicadores do topo (notificações, confirmados, incidência...). */

import { estado } from "../nucleo/estado.js";
import { agravoAtual, anosPopulacaoGrupo, recorteRestrito, termo, textoGrupo } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { unidadeIncidencia } from "../nucleo/incidencia.js";
import { cap, dataBR, esc, fmt } from "../nucleo/util.js";
import { dicaVariacao, textoVariacao } from "../nucleo/variacao.js";

export const PRIVADO = "Não mostrado no recorte por município, regional de saúde ou Distrito Federal (que tem um só município), para proteger a privacidade das pessoas.";
/** Site publicado, sem município: o servidor corta contagens de 1 a 4 (sinan/api/privacidade.py). */
export const CORTADO = "Para proteger a privacidade das pessoas, números de 1 a 4 aparecem como “menos de 5”. “Não mostrado” pode ser qualquer número: fica escondido para não dar para calcular outro pela diferença.";
/** HIV, aids e sífilis: uma resposta rara esconde o quadro inteiro (servicos.quadro_sensivel). */
export const RARO = "Não mostrado: neste quadro, alguma resposta tem de 1 a 4 casos com estes filtros. O quadro inteiro fica escondido, para proteger a privacidade das pessoas.";
export const POUCOS = "Não mostrado: há poucos casos com estes filtros, e os números poderiam identificar pessoas.";

/**
 * Os seis quadros (telas de ``mostrarKpis``; a Qualidade tem quatro) vazios enquanto os números carregam.
 * Montados pelo próprio ``htmlKpis`` com o conteúdo provável (variação, percentuais), para terem a
 * altura dos quadros de verdade em qualquer largura e a curva não pular quando os números chegam.
 */
export function esqueletoKpis() {
  const ag = agravoAtual(), f = estado.f;
  const privado = recorteRestrito(); // o servidor não manda óbitos nem variação
  // o servidor só calcula a variação com o ano anterior baixado (servicos.variacao_ano_anterior)
  const variacao = !privado && ag.anos.includes(f.fim - 1)
    ? { ano: f.fim, ano_anterior: f.fim - 1, semana: 1, notificacoes: 88, confirmados: 88, obitos: estado.meta.publico ? null : 88 } : null;
  const [pIni, pFim] = estado.meta.anos_populacao_sexo_idade || [];
  const semIncidencia = f.sexo.includes("Ignorado") || f.local === "not"
    || ((f.sexo.length || f.faixa.length) && (f.ini < pIni || f.fim > pFim)); // como servicos.incidencia_disponivel
  // shortcut: hospitalização é suposta presente nos agravos com confirmação; erra a altura se faltar o campo
  const ind = { notificacoes: 88888, confirmados: 44444, incidencia: semIncidencia ? null : 888.8, n_anos: f.fim - f.ini + 1,
    obitos: privado ? null : 88, letalidade: privado ? null : 0.88, hospitalizados: 8, hosp_informado: ag.todos_casos ? 0 : 88,
    ultima_notificacao: "2000-12-31", variacao };
  return htmlKpis(ind).replace('<section class="kpis"', '<section class="kpis esqueleto-kpis" aria-hidden="true"')
    .replaceAll('class="card kpi"', 'class="card kpi esqueleto"');
}

/** Um quadro. ``ajuda`` aparece no ícone "i"; ``variacao`` é HTML pronto, posto depois do valor. */
export function kpi(rotulo, valor, ajuda, sub = "", pilula = "", variacao = "") {
  return `<div class="card kpi"><div class="kpi-rotulo">${rotulo}
    <span class="info" role="img" data-tip="${esc(ajuda)}" tabindex="0" aria-label="${esc(ajuda)}">${ico("info")}</span></div>
    <div class="kpi-valor">${valor}</div>${variacao}${sub ? `<div class="kpi-sub">${sub}</div>` : ""}${pilula ? `<span class="pilula">${pilula}</span>` : ""}</div>`;
}

/** Os seis quadros, a partir de ``indicadores`` da API. */
export function htmlKpis(ind) {
  const ag = agravoAtual();
  const t = termo();
  const ocultos = ind.ocultos || {}; // site publicado: textos no lugar dos números cortados
  const privado = ind.obitos === null && !ocultos.obitos; // site publicado com recorte por município
  const texto = (chave) => `<span class="kpi-oculto">${esc(ocultos[chave])}</span>`;
  const valor = (chave) => ocultos[chave] ? texto(chave) : fmt(ind[chave]);
  const motivo = (...chaves) => chaves.some((c) => ocultos[c]) ? ` ${CORTADO}` : "";
  const pct = ind.notificacoes ? 100 * ind.confirmados / ind.notificacoes : null;
  const v = ind.variacao;
  const htmlVar = (chave) => {
    const tv = v && textoVariacao(v[chave], v.ano_anterior);
    if (!tv) return "";
    const dica = dicaVariacao(v);
    return `<div class="kpi-var" role="note" data-tip="${esc(dica)}" tabindex="0" aria-label="${esc(`${v.ano}: ${tv.texto}. ${dica}`)}">${v.ano}: `
      + `${tv.seta ? `<span aria-hidden="true">${tv.seta}</span> ` : ""}${esc(tv.texto)}</div>`;
  };
  const conf = ag.todos_casos
    ? kpi("Casos", valor("confirmados"), `Para este agravo toda notificação é um caso.${motivo("confirmados")}`, "", "", htmlVar("confirmados"))
    : kpi("Confirmados", valor("confirmados"), `Notificações com classificação final confirmada.${motivo("confirmados")}`, "",
          pct !== null ? `${fmt(pct, 1)}% das notificações` : "", htmlVar("confirmados"));
  const grupo = textoGrupo();
  const inc = ocultos.incidencia ? kpi("Incidência", texto("incidencia"), `Com a incidência e a população daria para calcular o número de casos.${motivo("incidencia")}`)
    : ind.incidencia === null
    ? kpi("Incidência", "–", `Não é calculada na contagem pelo município de notificação, com sexo “Não informado”, nem com filtro de sexo ou faixa etária fora dos anos de ${anosPopulacaoGrupo()}, porque não há população que corresponda aos casos.`)
    : kpi("Incidência", fmt(ind.incidencia, 1), (estado.f.semini
      ? `${cap(t)} ${unidadeIncidencia(estado.f)}: acumulada nessas semanas, sobre a população${grupo} do ano. `
      : `${cap(t)} por 100 mil habitantes${grupo}${ind.n_anos > 1 ? " por ano (média do período)" : ""}. `)
          + (grupo ? "População por sexo e idade: estimativas do DATASUS." : "População: IBGE."),
          unidadeIncidencia(estado.f, ind.n_anos > 1));
  const investigacao = ocultos.obitos_investigacao ? `Em investigação entre os prováveis: ${esc(ocultos.obitos_investigacao)}`
    : ind.obitos_investigacao == null ? "" : `${fmt(ind.obitos_investigacao)} em investigação entre os prováveis`;
  const hosp = ind.hosp_informado || ind.hosp_informado === null // null: a base foi cortada, e com ela o percentual
    ? kpi("Hospitalizados", valor("hospitalizados"), `Casos confirmados com hospitalização registrada.${motivo("hospitalizados")}`, "",
          ind.hosp_informado && !ocultos.hospitalizados ? `${fmt(100 * ind.hospitalizados / ind.hosp_informado, 1)}% dos informados` : "")
    : kpi("Última notificação", ocultos.ultima_notificacao ? texto("ultima_notificacao") : ind.ultima_notificacao ? dataBR(ind.ultima_notificacao) : "–",
          ocultos.ultima_notificacao ? PRIVADO : "Data da notificação mais recente nos dados filtrados.");
  return `<section class="kpis" aria-label="Indicadores">
    ${kpi("Notificações", valor("notificacoes"), `Total de fichas notificadas no período e área, qualquer que seja a classificação.${motivo("notificacoes")}`, "", "", htmlVar("notificacoes"))}
    ${conf}${inc}
    ${kpi("Óbitos", valor("obitos"), privado ? PRIVADO : "Óbitos pelo agravo notificado entre os casos confirmados (não inclui óbito por outras causas)."
          + (investigacao ? " Em investigação: óbitos com a causa ainda em apuração, entre as notificações não descartadas; ficam fora do total até a investigação terminar." : "") + motivo("obitos", "obitos_investigacao"),
          privado ? "não mostrado por município" : investigacao, "", htmlVar("obitos"))}
    ${kpi("Letalidade", ocultos.letalidade ? texto("letalidade") : ind.letalidade === null ? "–" : `${fmt(ind.letalidade, 2)}%`, privado ? PRIVADO : `Óbitos pelo agravo ÷ casos confirmados × 100.${motivo("letalidade")}`,
          privado ? "não mostrado por município" : "")}
    ${hosp}
  </section>`;
}

/** Preenche o #kpis da tela com os indicadores. */
export function mostrarKpis(ind) {
  const el = document.querySelector("#kpis");
  if (el) el.innerHTML = htmlKpis(ind);
}
