/* Monta a tela atual: menu, cabeçalho, filtros, avisos, conteúdo da página e rodapé.

Para criar uma tela nova:
  1. crie paginas/minha-tela.js exportando ``montar(raiz, pedido)``;
  2. registre em PAGINAS (nucleo/estado.js) e em MONTADORES (abaixo).
*/

import { htmlAlertas, ligarAlertas } from "./componentes/alertas.js";
import { htmlCabecalho, htmlRodape, ligarExportar } from "./componentes/cabecalho.js";
import { reiniciarDica } from "./componentes/dica.js";
import { htmlFiltros, ligarFiltros } from "./componentes/filtros.js";
import { limparGraficos } from "./componentes/graficos.js";
import { estado, PAGINAS } from "./nucleo/estado.js";
import { agravoAtual } from "./nucleo/filtros.js";
import { ico } from "./nucleo/icones.js";
import { montarLink } from "./nucleo/link.js";
import { nomeMarca } from "./nucleo/meta.js";
import { oculta, paginaAtual } from "./nucleo/navegacao.js";
import { $ } from "./nucleo/util.js";
import * as atualizar from "./paginas/atualizar.js";
import * as autores from "./paginas/autores.js";
import * as dados from "./paginas/dados.js";
import * as mapa from "./paginas/mapa.js";
import * as perfil from "./paginas/perfil.js";
import * as atencao from "./paginas/atencao.js";
import * as qualidade from "./paginas/qualidade.js";
import * as sobre from "./paginas/sobre.js";
import * as tabulacao from "./paginas/tabulacao.js";
import * as variaveis from "./paginas/variaveis.js";
import * as visao from "./paginas/visao.js";

const MONTADORES = {
  "visao-geral": visao.montar,
  "mapa": mapa.montar,
  "perfil": perfil.montar,
  "atencao": atencao.montar,
  "qualidade": qualidade.montar,
  "tabulacao": tabulacao.montar,
  "variaveis": variaveis.montar,
  "dados": dados.montar,
  "atualizar": atualizar.montar,
  "sobre": sobre.montar,
  "sobre-os-autores": autores.montar,
};

const NOTA_MAPA = "<b>Incidência</b> = casos ÷ soma da população dos anos selecionados × 100 mil "
  + "(população estimada pelo IBGE; anos sem estimativa são interpolados).";

export function montarMenu() {
  const atual = paginaAtual();
  let html = "", secao = "";
  for (const [id, p] of Object.entries(PAGINAS)) {
    if (oculta(id)) continue;
    if (p.secao !== secao) {
      if (secao) html += '<div class="nav-sep"></div>';
      secao = p.secao;
      html += `<div class="nav-secao">${secao}</div>`;
    }
    html += `<a class="nav-item ${id === atual ? "ativo" : ""}" href="${montarLink(id, p.filtros ? estado.f : {})}" ${id === atual ? 'aria-current="page"' : ""}>${ico(p.icone)}<span>${p.menu}</span></a>`;
  }
  $("#nav").innerHTML = html;
}

export async function render() {
  const id = paginaAtual();
  // endereço sempre igual ao recorte da tela, sem criar entrada no histórico nem disparar hashchange
  history.replaceState(null, "", montarLink(id, PAGINAS[id].filtros ? estado.f : {}));
  const pedido = ++estado.pedido; // respostas que chegarem depois de trocar de tela são ignoradas
  limparGraficos();
  reiniciarDica();
  montarMenu();
  $("#sidebar").classList.remove("aberta");
  document.title = `${PAGINAS[id].menu} · ${nomeMarca()}`;
  $(".fonte").textContent = `Fonte: ${agravoAtual()?.fonte || "SINAN / DATASUS"}`;
  const raiz = $("#pagina");
  const p = PAGINAS[id];

  if (p.filtros && !estado.meta.agravos.length) {
    raiz.innerHTML = htmlCabecalho(id, false) + (estado.meta.publico
      ? `<section class="card vazio">${ico("nuvem")}<h2>Os dados ainda não foram carregados</h2>
      <p>O painel é atualizado toda semana. Volte mais tarde.</p></section>`
      : `<section class="card vazio">${ico("nuvem")}<h2>Ainda não há dados no computador</h2>
      <p>Baixe os dados do SINAN uma vez (precisa de internet). Depois o painel funciona offline.</p>
      <button class="btn btn-prim" id="ir-atualizar">${ico("atualizar")}Ir para Atualizar dados</button></section>`);
    // evento ligado aqui, não como atributo no HTML: o site publicado proíbe código embutido (CSP)
    $("#ir-atualizar")?.addEventListener("click", () => { location.hash = "#/atualizar"; });
    return;
  }
  const foco = seletorDoFoco(raiz);
  raiz.innerHTML = (p.cabecalhoProprio ? "" : htmlCabecalho(id, p.filtros)) + (p.filtros ? htmlFiltros() + htmlAlertas(id) : "");
  if (p.filtros) { ligarFiltros(raiz); ligarAlertas(raiz); }
  if (foco) $(foco, raiz)?.focus(); // quem usa teclado continua no mesmo controle depois de trocar um filtro
  ligarExportar(raiz);
  const conteudo = document.createElement("div");
  raiz.appendChild(conteudo);
  await MONTADORES[id](conteudo, pedido);
  if (pedido !== estado.pedido) return;
  // "Exige atenção" usa a última semana de todos os agravos, não o agravo e o período da barra: sem as datas deles
  raiz.insertAdjacentHTML("beforeend", htmlRodape(id === "mapa" ? NOTA_MAPA : "", p.filtros && id !== "atencao"));
}

/** Seletor do controle com foco dentro de ``raiz`` (pelo id ou pelo primeiro atributo data-). */
function seletorDoFoco(raiz) {
  const el = document.activeElement;
  if (!el || !raiz.contains(el)) return null;
  if (el.id) return `#${CSS.escape(el.id)}`;
  const d = [...el.attributes].find((a) => a.name.startsWith("data-"));
  return d ? `[${d.name}="${CSS.escape(d.value)}"]` : null;
}
