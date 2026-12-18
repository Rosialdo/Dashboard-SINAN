/* Dashboard SINAN: ponto de entrada da interface.

Sem framework e sem etapa de build: módulos JavaScript nativos + Plotly local.

  nucleo/       estado, filtros, API, utilidades (sem HTML)
  componentes/  pedaços de tela reutilizáveis (filtros, indicadores, gráficos...)
  paginas/      uma tela por arquivo, cada uma exporta montar(raiz, pedido)
  roteador.js   monta a tela atual
*/

import { erroHtml } from "./componentes/blocos.js";
import { ligarDicas } from "./componentes/dica.js";
import { redesenhar, salvarImagem } from "./componentes/graficos.js";
import { imprimir, prepararImpressao, restaurarImpressao } from "./componentes/impressao.js";
import { ligarFechamentoGlobal } from "./componentes/suspenso.js";
import { definirRender, estado, guardar } from "./nucleo/estado.js";
import { normalizarFiltros } from "./nucleo/filtros.js";
import { lerLink } from "./nucleo/link.js";
import { recarregarMeta } from "./nucleo/meta.js";
import { $, $$ } from "./nucleo/util.js";
import { render } from "./roteador.js";

function aplicarTema(tema) {
  document.documentElement.dataset.theme = tema;
  guardar.gravar("tema", tema);
  try { localStorage.setItem("tema", tema); } catch (e) { /* sem armazenamento */ }
  $$(".tema button").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.tema === tema)));
  redesenhar(); // gráficos pegam as cores do tema novo
}

/** Qualquer erro inesperado aparece na tela, em vez de deixar a página em branco. */
function mostrarErroGlobal(e) {
  const el = $("#pagina");
  if (el) el.insertAdjacentHTML("afterbegin", erroHtml(`Erro na interface: ${e?.message || e}`));
}

/** Filtros vindos do endereço (link recebido) valem mais que os guardados no navegador. */
function aplicarLink() { Object.assign(estado.f, lerLink(location.hash).filtros); }

async function iniciar() {
  window.addEventListener("error", (ev) => mostrarErroGlobal(ev.error || ev.message));
  window.addEventListener("unhandledrejection", (ev) => mostrarErroGlobal(ev.reason));
  definirRender(render);
  ligarFechamentoGlobal();
  ligarDicas();
  // Ctrl+P / Cmd+P passa pela mesma preparação do botão "Imprimir"
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "p") { e.preventDefault(); imprimir(); }
  });
  // shortcut: pelo menu do navegador não dá para esperar o Plotly; as cores saem certas, a largura pode ficar a da tela. Botão e Ctrl+P esperam tudo.
  window.addEventListener("beforeprint", () => { prepararImpressao(); });
  window.addEventListener("afterprint", () => { restaurarImpressao(); });
  // "Salvar imagem" de qualquer gráfico: os botões nascem a cada tela, o ouvinte fica um só, no documento
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-imagem]");
    if (b) salvarImagem(document.getElementById(b.dataset.imagem), b.closest(".card").querySelector("h2").textContent);
  });

  aplicarTema(document.documentElement.dataset.theme || "light");
  $$(".tema button").forEach((b) => b.onclick = () => aplicarTema(b.dataset.tema));
  // o roteador usa o #: sem preventDefault, o link de pular trocaria de tela
  $(".pular").onclick = (e) => { e.preventDefault(); $("#pagina").focus(); };
  $("#menu-abrir").onclick = () => $("#sidebar").classList.add("aberta");
  $("#menu-fechar").onclick = () => $("#sidebar").classList.remove("aberta");
  $("#sidebar-fundo").onclick = () => $("#sidebar").classList.remove("aberta");
  window.addEventListener("hashchange", () => {
    if (!estado.meta) return; // endereço mudou antes de /api/meta responder: iniciar() ainda vai montar a tela
    estado.mapaSel = null;
    aplicarLink();
    normalizarFiltros();
    render();
  });

  aplicarLink();
  try {
    await recarregarMeta();
  } catch (e) {
    $("#pagina").innerHTML = erroHtml("Não foi possível carregar o painel. Se ele roda no seu computador, feche e abra de novo o ABRIR_DASHBOARD.bat; "
      + "se for o site, tente de novo em alguns minutos.");
    return;
  }
  render();
}

iniciar();
