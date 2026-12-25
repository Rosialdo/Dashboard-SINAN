/* Endereço da tela atual: a tela e os filtros (#/mapa?agravo=DENG&ini=2023...). */

import { estado, PAGINAS } from "./estado.js";
import { lerLink } from "./link.js";

export function paginaAtual() {
  const h = lerLink(location.hash).pagina;
  return PAGINAS[h] && !oculta(h) ? h : "visao-geral";
}

/** Telas que o servidor mandou esconder (no site publicado: "dados", "atualizar" e "tabulacao"). */
export function oculta(id) { return Boolean(estado.meta?.telas_ocultas?.includes(id)); }

export function irPara(id) { location.hash = `#/${id}`; }
