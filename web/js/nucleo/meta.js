/* Informações gerais vindas do servidor (/api/meta) e o nome do painel. */

import { api } from "./api.js";
import { estado } from "./estado.js";
import { normalizarFiltros } from "./filtros.js";
import { $ } from "./util.js";

/** Nome do painel no cabeçalho, no título da aba e no rodapé. */
export function nomeMarca() {
  return "SinanLizando";
}

/** Busca de novo o que existe no computador (depois de baixar ou remover dados). */
export async function recarregarMeta() {
  estado.meta = await api("/api/meta");
  $("#brand-nome").textContent = nomeMarca();
  normalizarFiltros();
}
