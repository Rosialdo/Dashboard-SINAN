/* Cabeçalho (título, subtítulo, botão Exportar) e rodapé das telas. */

import { baixar } from "../nucleo/api.js";
import { estado, PAGINAS } from "../nucleo/estado.js";
import { agravoAtual, query, recorteTexto } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { nomeMarca } from "../nucleo/meta.js";
import { $, $$, dataBR, esc } from "../nucleo/util.js";
import { imprimir } from "./impressao.js";
import { fecharSuspensos, suspenso } from "./suspenso.js";

export function htmlCabecalho(id, comExportar) {
  const p = PAGINAS[id];
  const sub = p.filtros && estado.meta.agravos.length
    ? `<div class="subtitulo">${esc(recorteTexto())}</div>` : "";
  // no site publicado as fichas individuais não saem do servidor: só o resumo por município
  const fichas = estado.meta?.publico ? "" : `
        <button class="menu-opcao" data-exportar="xlsx">Planilha Excel (.xlsx)<small>Registros + resumos por município, semana e ano</small></button>
        <button class="menu-opcao" data-exportar="csv">CSV – colunas principais<small>Uma linha por notificação</small></button>
        <button class="menu-opcao" data-exportar="csv_completo">CSV – ficha completa<small>Todas as colunas originais do SINAN</small></button>`;
  const dica = "Copia o endereço desta tela com os filtros escolhidos, para mandar a outra pessoa"
    + (estado.meta?.publico ? "" : " (só abre em computadores com o painel instalado)");
  const exp = comExportar ? `
    <div class="cabecalho-acoes">
    <button class="btn" id="imprimir" title="Imprime a tela ou salva em PDF">${ico("imprimir")}Imprimir</button>
    <button class="btn" id="copiar-link" title="${dica}">${ico("link")}<span aria-live="polite">Copiar link</span></button>
    <div class="suspenso" id="exportar">
      <button class="btn" id="exportar-btn">${ico("baixar")}Exportar ${ico("seta", 'style="width:16px;height:16px"')}</button>
      <div class="suspenso-menu">${fichas}
        <button class="menu-opcao" data-exportar="municipios">CSV – resumo por município<small>Casos, incidência e óbitos</small></button>
      </div>
    </div>
    <p class="aviso-exportar" role="alert" aria-live="assertive"></p>
    </div>` : "";
  return `
  <header class="cabecalho">
    <div>
      <p class="migalha">Painel<span>/</span>${p.menu}</p>
      <h1>${p.titulo}</h1>${sub}
    </div>${exp}
  </header>`;
}

/** Copia o endereço da tela (com os filtros); sem área de transferência (site sem HTTPS), mostra o link numa caixa. */
function copiarLink(btn) {
  const rotulo = $("span", btn);
  const mostrar = () => window.prompt("Copie o link abaixo:", location.href);
  if (!navigator.clipboard) return mostrar();
  navigator.clipboard.writeText(location.href).then(() => {
    rotulo.textContent = "Link copiado";
    setTimeout(() => { rotulo.textContent = "Copiar link"; }, 2000);
  }, mostrar);
}

/** Liga os botões [data-exportar] de ``raiz`` (menu do cabeçalho e botões soltos) e o "Copiar link". */
export function ligarExportar(raiz) {
  const copiar = $("#copiar-link", raiz);
  if (copiar) copiar.onclick = () => copiarLink(copiar);
  const imp = $("#imprimir", raiz);
  if (imp) imp.onclick = () => imprimir();
  const el = $("#exportar", raiz);
  if (el) suspenso(el, $("#exportar-btn", raiz), false);
  $$("[data-exportar]", raiz).forEach((b) => b.onclick = () => {
    fecharSuspensos();
    const url = `/api/exportar?${query({ formato: b.dataset.exportar })}`;
    // shortcut: ficha completa baixa direto, sem aviso de andamento (pode não caber na memória do navegador); com streaming no servidor, passar por baixar()
    if (b.dataset.exportar === "csv_completo") window.location = url;
    // opção do menu mostra o andamento no botão "Exportar", que continua visível depois que o menu fecha
    else baixar(url, b.closest("#exportar") ? $("#exportar-btn", raiz) : b);
  });
}

/** Data do arquivo do DATASUS de cada ano do período escolhido, para saber se o ano está atualizado. */
function htmlDatas() {
  const ag = agravoAtual(), f = estado.f;
  const anos = ag.anos.filter((a) => a >= f.ini && a <= f.fim)
    .map((a) => `<span>${a} – ${ag.datas[a] ? dataBR(ag.datas[a]) : "não informada"}</span>`).join("; ");
  return `<span class="rodape-datas">Data do arquivo do DATASUS de cada ano (${esc(ag.nome)}): ${anos}</span>`;
}

/** Rodapé da tela; ``comDatas``: telas com filtros, que têm agravo e período escolhidos. */
export function htmlRodape(esquerda, comDatas) {
  const m = estado.meta;
  const quando = m.atualizado_em ? `${m.publico ? "Dados atualizados em" : "Dados baixados em"} ${new Date(m.atualizado_em).toLocaleDateString("pt-BR")}` : "";
  // a fonte fica no menu lateral, que não vai para o papel
  const fonte = `<span class="so-impressao"> · Fonte: ${esc(agravoAtual()?.fonte || "SINAN / DATASUS")}</span>`;
  return `<footer class="rodape">${comDatas ? htmlDatas() : ""}<span>${[esquerda, quando].filter(Boolean).join(" · ")}${fonte}</span><span><b>${esc(nomeMarca())}</b> · Monitoramento para decisões em saúde</span></footer>`;
}
