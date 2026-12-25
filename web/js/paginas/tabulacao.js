/* Tela "Tabulação cruzada": casos por duas variáveis, com totais. Só no modo local. */

import { erroHtml, esqueleto, vazioHtml } from "../componentes/blocos.js";
import { api, baixar } from "../nucleo/api.js";
import { estado } from "../nucleo/estado.js";
import { query, termo } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { $, cap, esc, fmt } from "../nucleo/util.js";

const PADRAO = { linha: "semana", coluna: "faixa" };
const escolha = { ...PADRAO, agravo: null }; // sobrevive à troca de filtros

/** Opções das duas listas: as três do painel e as variáveis da ficha, por assunto. */
function opcoes(lista) {
  const mun = `Município de ${estado.f.local === "not" ? "notificação" : "residência"}`;
  const grupos = new Map([["Lugar, tempo e idade", [["mun", mun], ["semana", "Semana epidemiológica"], ["faixa", "Faixa etária (a do filtro)"]]]]);
  for (const v of lista) grupos.set(v.grupo, [...(grupos.get(v.grupo) || []), [String(v.id), v.nome]]);
  return [...grupos].map(([g, itens]) => `<optgroup label="${esc(g)}">${itens.map(([id, nome]) =>
    `<option value="${id}">${esc(nome)}</option>`).join("")}</optgroup>`).join("");
}

function tabelaHtml(d) {
  const nf = new Intl.NumberFormat("pt-BR"); // um só: criar um por célula (fmt) pesa com milhares delas
  const celulas = (casos, total) => casos.map((n) => `<td class="num">${nf.format(n)}</td>`).join("") + `<td class="num total">${nf.format(total)}</td>`;
  const titulo = `${cap(termo())}: ${d.linha} (linhas) por ${d.coluna} (colunas)`;
  return `<div class="tabela-wrap" tabindex="0" role="region" aria-label="${esc(titulo)}">
    <table><caption class="so-leitor">${esc(titulo)}</caption>
      <colgroup span="1"></colgroup><colgroup span="${d.colunas.length}"></colgroup><colgroup span="1"></colgroup>
      <thead><tr><th scope="col" rowspan="2">${esc(d.linha)}</th><th scope="colgroup" colspan="${d.colunas.length}"><span class="nome-colunas">${esc(d.coluna)}</span></th>
        <th scope="col" rowspan="2" class="num total">Total</th></tr>
        <tr>${d.colunas.map((c) => `<th scope="col" class="num">${esc(c)}</th>`).join("")}</tr></thead>
      <tbody>${d.linhas.map((l) => `<tr><th scope="row">${esc(l.rotulo)}</th>${celulas(l.casos, l.total)}</tr>`).join("")}
        <tr class="total"><th scope="row">Total</th>${celulas(d.totais, d.total)}</tr></tbody>
    </table></div>`;
}

export async function montar(raiz, pedido) {
  raiz.insertAdjacentHTML("beforeend", `
    <section class="card card-corpo" style="margin-bottom:14px">
      <h2>Casos por duas variáveis</h2>
      <p class="card-sub">Escolha o que vai nas linhas e o que vai nas colunas. A tabela respeita todos os filtros acima.</p>
      <div class="tab-escolha" style="margin-top:12px">
        <div class="campo"><label for="tab-linha">Linhas</label><select id="tab-linha" class="select"></select></div>
        <div class="campo"><label for="tab-coluna">Colunas</label><select id="tab-coluna" class="select"></select></div>
        <button class="btn" id="tab-exportar" hidden>${ico("baixar")}Baixar esta tabela (CSV)</button>
      </div>
      <p class="card-sub" id="tab-resumo" role="status" style="margin-top:12px"></p>
      <div id="tab-cruzada">${esqueleto(400)}</div>
    </section>`);
  let lista;
  try { lista = await api(`/api/variaveis?agravo=${estado.f.agravo}`); } catch (e) {
    if (pedido === estado.pedido) $("#tab-cruzada").innerHTML = erroHtml(e);
    return;
  }
  if (pedido !== estado.pedido) return;
  // em outra doença o mesmo número pode ser outra variável: volta ao padrão
  if (escolha.agravo !== estado.f.agravo && [escolha.linha, escolha.coluna].some((v) => /^\d+$/.test(v))) Object.assign(escolha, PADRAO);
  escolha.agravo = estado.f.agravo;

  const [linha, coluna, exportar] = [$("#tab-linha"), $("#tab-coluna"), $("#tab-exportar")];
  linha.innerHTML = coluna.innerHTML = opcoes(lista);
  let vez = 0; // ignora respostas de escolhas antigas

  const carregar = async () => {
    linha.value = escolha.linha;
    coluna.value = escolha.coluna;
    const minhaVez = ++vez;
    exportar.hidden = true;
    $("#tab-resumo").textContent = "";
    $("#tab-cruzada").innerHTML = esqueleto(400);
    let d;
    try { d = await api(`/api/tabulacao?${query({ linha: escolha.linha, coluna: escolha.coluna })}`); } catch (e) {
      if (minhaVez === vez && pedido === estado.pedido) $("#tab-cruzada").innerHTML = `<div role="alert">${erroHtml(e)}</div>`;
      return;
    }
    if (minhaVez !== vez || pedido !== estado.pedido) return;
    if (!d.total) { $("#tab-cruzada").innerHTML = vazioHtml("Nenhum caso com os filtros escolhidos."); return; }
    const semana = [escolha.linha, escolha.coluna].includes("semana")
      ? " A semana é a do início dos sintomas e soma os anos do período."
        // com o filtro de semanas, só entram as do próprio ano
        + (estado.f.semini ? "" : " Pode incluir a última semana do ano anterior ou a primeira do seguinte.") : "";
    $("#tab-resumo").textContent = `${fmt(d.total)} ${termo()}, o mesmo total do painel: ficha sem resposta entra em “Não informado”. `
      + `Só aparecem linhas e colunas com pelo menos um caso.${semana}`;
    $("#tab-cruzada").innerHTML = tabelaHtml(d);
    // o nome das colunas para ao lado da primeira coluna, que muda de largura com os rótulos e a tela
    const primeira = $("#tab-cruzada thead th");
    new ResizeObserver(() => $("#tab-cruzada")?.style.setProperty("--primeira-coluna", `${primeira.offsetWidth}px`)).observe(primeira);
    exportar.hidden = false;
  };

  const mudar = (eixo, outro, valor) => {
    if (valor === escolha[outro]) escolha[outro] = escolha[eixo]; // a mesma dos dois lados: troca linhas e colunas
    escolha[eixo] = valor;
    carregar();
  };
  linha.onchange = () => mudar("linha", "coluna", linha.value);
  coluna.onchange = () => mudar("coluna", "linha", coluna.value);
  exportar.onclick = () => baixar(`/api/tabulacao/exportar?${query({ linha: escolha.linha, coluna: escolha.coluna })}`, exportar);
  await carregar();
}
