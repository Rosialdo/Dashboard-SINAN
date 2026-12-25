/* Lista de barras horizontais com número e porcentagem (raça/cor, evolução, variáveis...). */

import { esc, fmt } from "../nucleo/util.js";
import { CORTADO } from "./kpis.js";

/** ``lista``: [{valor, casos, oculto?}]. ``total`` padrão: soma dos casos. ``oculto``: texto no lugar do número que o
    site publicado não mostra; aí a soma não é o total, e quem chama precisa passá-lo. */
export function barrasHtml(lista, total) {
  const max = Math.max(1, ...lista.map((d) => d.casos));
  total = total || lista.reduce((s, d) => s + d.casos, 0) || 1;
  const cortado = lista.some((d) => d.oculto);
  return `<div class="barras${cortado ? " com-oculto" : ""}">${lista.map((d) => `
    <div class="barra-linha"><span class="barra-rotulo" title="${esc(d.valor)}">${esc(d.valor || "Não informado")}</span>
      ${d.oculto ? `<div class="barra-trilho sem-valor"></div><span class="barra-num">${esc(d.oculto)}</span></div>`
        : `<div class="barra-trilho"><div class="barra-valor-barra" style="width:${100 * d.casos / max}%"></div></div>
      <span class="barra-num"><b>${fmt(d.casos)}</b> · ${fmt(100 * d.casos / total, 1)}%</span></div>`}`).join("")}</div>${
    cortado ? `<p class="card-sub" style="margin-top:12px">${CORTADO}</p>` : ""}`;
}
