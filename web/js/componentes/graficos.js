/* Gráficos com Plotly: estilo padrão, registro para limpar e redesenho ao trocar o tema. */

import { nomeDaImagem, quebrarLinhas } from "../nucleo/arquivo.js";
import { estado } from "../nucleo/estado.js";
import { agravoAtual, recorteTexto } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { dadosDaTabela } from "../nucleo/tabela-grafico.js";
import { css, esc, fmt } from "../nucleo/util.js";

const CFG = { displayModeBar: false, responsive: true, locale: "pt-BR" };
const graficos = [];
let _redesenhar = null;

/** Layout base (cores do tema, eixos, fonte). ``extra`` sobrescreve o que precisar. */
export function layoutBase(extra = {}) {
  const fonte = { family: getComputedStyle(document.body).fontFamily, size: 13, color: css("--text-2") };
  return Object.assign({
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)", font: fonte,
    margin: { l: 48, r: 12, t: 10, b: 40 }, showlegend: false, separators: ",.",
    hoverlabel: { bgcolor: css("--text"), bordercolor: css("--text"), font: { color: css("--bg"), size: 13, family: fonte.family } },
    xaxis: { gridcolor: css("--grid"), linecolor: css("--eixo"), zeroline: false, tickfont: { color: css("--text-2") }, fixedrange: true },
    yaxis: { gridcolor: css("--grid"), linecolor: css("--eixo"), zeroline: false, rangemode: "tozero", tickfont: { color: css("--text-2") },
             fixedrange: true, separatethousands: true },
  }, extra);
}

/** Tela sem mouse (celular): o primeiro toque numa barra mostra o valor e só o segundo, na mesma barra, filtra. */
const toque = () => matchMedia("(hover: none)").matches;
const TOQUE_MS = 5000; // o segundo toque precisa vir antes disso, senão vale como primeiro
/** Linha da dica de uma barra que filtra o painel (``oque``: "este ano", "esta faixa etária"). */
export const dicaFiltro = (oque) => `<br>${toque() ? "Toque de novo" : "Clique"} para filtrar ${oque}`;

/** Botão "Salvar imagem" do gráfico ``id``: nasce escondido e só aparece quando ``plot`` desenha o gráfico. */
export const botaoImagem = (id) => {
  const t = "Salvar este gráfico como imagem (PNG)";
  return `<button class="btn-icone" data-imagem="${id}" hidden title="${t}" aria-label="${t}">${ico("imagem")}</button>`;
};

/** Desenha (ou atualiza) um gráfico em ``el``, com a tabela "Ver em tabela" logo abaixo.
    ``tabela``: {categoria (título da primeira coluna), rotulo?(c), limites?, inicio? (ver dadosDaTabela), filtrar?(c)}. A promessa termina com o gráfico desenhado.
    Com ``filtrar``, clicar numa barra, ou no nome da linha na tabela (teclado), filtra o painel pela categoria. */
export function plot(el, traces, layout, tabela) {
  if (!graficos.includes(el)) graficos.push(el);
  el._filtrar = tabela.filtrar; // o redesenho pelo tema chama plot de novo: o ouvinte lê sempre o atual
  el.classList.toggle("filtra", !!tabela.filtrar);
  // gráfico trocado por aviso de privacidade não passa por aqui, então o botão e a tabela dele não aparecem
  el._desenho = Plotly.react(el, traces, layout, CFG).then(() => {
    document.querySelector(`[data-imagem="${el.id}"]`)?.removeAttribute("hidden");
    verEmTabela(el, traces, tabela);
    if (el._clique) return;
    el._clique = true; // um ouvinte só por gráfico
    el.on("plotly_click", (ev) => {
      const p = ev.points[0];
      if (!p || !el._filtrar) return;
      const c = p.data.orientation === "h" ? p.y : p.x;
      // o Plotly já mostra a dica deste toque; um primeiro toque antigo não vale mais
      const ant = el._tocado;
      if (toque() && (ant?.c !== c || Date.now() - ant.t > TOQUE_MS)) { el._tocado = { c, t: Date.now() }; return; }
      el._tocado = null;
      el._filtrar(c, false);
    });
  });
  return el._desenho;
}

/** Alternativa em texto do gráfico (leitor de tela): o gráfico vira imagem com nome e a tabela fica ao lado, fora dele. */
function verEmTabela(el, traces, { categoria, rotulo = String, limites = null, inicio = 1, filtrar = null }) {
  const titulo = el.closest(".card")?.querySelector("h2")?.textContent || "";
  el.setAttribute("role", "img");
  el.setAttribute("aria-label", `${titulo}. Os valores estão em “Ver em tabela”, logo abaixo.`);
  const { categorias, series } = dadosDaTabela(traces, { limites, inicio });
  // casas decimais por série, para a coluna não misturar "1" e "1,5"
  const casas = series.map((s) => s.valores.some((v) => typeof v === "number" && !Number.isInteger(v)) ? 1 : 0);
  const cel = (v, i) => v === null ? "–" : typeof v === "number" ? fmt(v, casas[i]) : esc(v);
  const falta = series.some((s) => s.valores.includes(null));
  const traco = limites ? "O traço (–) indica semana ainda não encerrada ou sem dados baixados." : "O traço (–) indica valor sem dado, não é zero.";
  const html = `<table><caption>${esc(titulo)}${falta ? `. ${traco}` : ""}</caption>
    <thead><tr><th scope="col">${esc(categoria)}</th>${series.map((s) => `<th scope="col" class="num">${esc(s.nome)}</th>`).join("")}</tr></thead>
    <tbody>${categorias.map((c, k) => `<tr><th scope="row">${filtrar
      ? `<button type="button" class="botao-filtro" data-filtro="${esc(String(c))}" aria-describedby="${el.id}-filtra">${esc(rotulo(c))}</button>`
      : esc(rotulo(c))}</th>${
      series.map((s, i) => `<td class="num">${cel(s.valores[k], i)}</td>`).join("")}</tr>`).join("")}</tbody></table>${filtrar
    ? `<p class="so-leitor" id="${el.id}-filtra">Filtra o painel por ${esc(categoria.toLowerCase())}</p>` : ""}`;
  const caixa = document.getElementById(`${el.id}-tabela`);
  if (caixa) caixa.querySelector(".tabela-wrap").innerHTML = html; // redesenho (tema, anos anteriores): continua aberta
  else {
    el.insertAdjacentHTML("afterend", `<details class="tabela-grafico" id="${el.id}-tabela"><summary>Ver em tabela</summary><div class="tabela-wrap">${html}</div></details>`);
    // ouvinte na caixa, não nos botões: o redesenho troca a tabela inteira
    el.nextElementSibling.addEventListener("click", (e) => {
      const b = e.target.closest("[data-filtro]");
      if (b && el._filtrar) el._filtrar(b.dataset.filtro, true);
    });
  }
}

/** Salva o gráfico ``el`` como PNG com título, recorte, fonte, data dos dados e legenda. O gráfico da tela não muda. */
export async function salvarImagem(el, titulo) {
  if (!el?.data) return;
  const recorte = recorteTexto();
  const m = estado.meta;
  const quando = m.atualizado_em ? ` · Dados atualizados em ${new Date(m.atualizado_em).toLocaleDateString("pt-BR")}` : "";
  // cópias profundas: mexer na margem de uma cópia rasa mudaria o gráfico da tela
  const data = structuredClone(el.data), layout = structuredClone(el.layout);
  const legenda = data.filter((t) => t.name && t.showlegend !== false).length > 1 || !!layout.shapes?.some((s) => s.showlegend);
  const extraB = legenda ? 40 : 0;
  const width = Math.max(el.clientWidth, 900);
  // recorte longo (várias UFs ou faixas) em várias linhas: ~6,5 px por letra no tamanho <sup>
  const linhas = quebrarLinhas(recorte, Math.floor((width - 40) / 6.5));
  // título preso ao topo (o Plotly sobe títulos de várias linhas: 30 px dão ~14 de respiro); margem = respiro + linha do título + ~22 px por linha do <sup> (recorte e fonte)
  const extraT = 50 + 22 * (linhas.length + 1);
  const height = el.clientHeight + extraT + extraB;
  layout.title = {
    text: `<b>${esc(titulo)}</b><br><sup>${linhas.map(esc).join("<br>")}<br>Fonte: ${esc(agravoAtual().fonte || "SINAN / DATASUS")}${quando}</sup>`,
    x: 0.01, xanchor: "left", y: 1 - 30 / height, yref: "container", yanchor: "top", font: { ...layout.font, size: 17, color: css("--text") },
  };
  layout.paper_bgcolor = layout.plot_bgcolor = css("--card");
  layout.margin = { ...layout.margin, t: (layout.margin?.t || 0) + extraT, b: (layout.margin?.b || 0) + extraB };
  layout.showlegend = legenda;
  if (legenda) layout.legend = { orientation: "h", x: 0, y: -0.22, yanchor: "top", font: layout.font };
  const url = await Plotly.toImage({ data, layout }, { format: "png", width, height, scale: 2 });
  const a = document.createElement("a");
  a.href = url;
  a.download = nomeDaImagem(titulo, recorte);
  a.click();
}

/** Libera os gráficos da tela anterior. Chamado pelo roteador ao trocar de tela. */
export function limparGraficos() {
  _redesenhar = null;
  graficos.forEach((g) => { try { Plotly.purge(g); } catch (e) { /* já removido */ } });
  graficos.length = 0;
}

/** A tela registra como se redesenhar quando o tema (claro/escuro) muda. */
export function definirRedesenho(fn) { _redesenhar = fn; }
/** Redesenha a tela e espera todos os gráficos terminarem (a impressão precisa disso antes de abrir). */
export async function redesenhar() {
  if (_redesenhar) _redesenhar();
  await Promise.all(graficos.map((g) => g._desenho));
}

/** Ajusta cada gráfico à largura atual do cartão (ao preparar e ao desfazer a impressão). */
export const redimensionarGraficos = () => Promise.all(graficos.map((g) => Plotly.Plots.resize(g)));
