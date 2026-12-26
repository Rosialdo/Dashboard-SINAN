/* Tela "Qualidade dos dados": notificação, digitação, investigação e encerramento no prazo; no painel instalado,
   também por unidade notificadora. */

import { erroHtml, esqueleto, vazioHtml } from "../componentes/blocos.js";
import { ligarExportar } from "../componentes/cabecalho.js";
import { kpi } from "../componentes/kpis.js";
import { api } from "../nucleo/api.js";
import { estado } from "../nucleo/estado.js";
import { query } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { $, $$, dataBR, esc, fmt } from "../nucleo/util.js";

const QUADROS = {
  notificacao: ["Notificação no prazo", "Casos avisados até 7 dias depois dos primeiros sintomas.", "meta: até 7 dias"],
  digitacao: ["Digitação no prazo", "Fichas lançadas no sistema até 7 dias depois da notificação.", "meta: até 7 dias"],
  investigacao: ["Investigação no prazo", "Casos investigados até 2 dias depois da notificação. Esse prazo vale para as doenças de notificação imediata; nas demais é só uma referência provisória, ainda não validada pela vigilância.", "referência provisória: até 2 dias"],
  encerramento: ["Encerramento no prazo", "Casos com data de encerramento até 60 dias depois da notificação. Fichas sem data de encerramento registrada há mais de 60 dias contam como fora do prazo.", "meta: até 60 dias"],
};

function quadro(p) {
  const [rotulo, ajuda, pilula] = QUADROS[p.id];
  if (!p.disponivel) return kpi(rotulo, "–", ajuda, "esta doença não tem essa data nos arquivos do DATASUS", pilula);
  if (!p.base) return kpi(rotulo, "–", ajuda, "nenhuma ficha avaliável", pilula);
  let sub = `${fmt(p.no_prazo)} de ${fmt(p.base)} fichas avaliáveis`;
  if (p.id === "encerramento" && p.sem_encerramento > 0)
    sub += ` · ${fmt(p.sem_encerramento)} sem data de encerramento registrada há mais de 60 dias`;
  return kpi(rotulo, `${fmt(p.pct, 1)}%`, ajuda, sub, pilula);
}

// no celular só cabem as duas primeiras sem rolar: a unidade e o que é preciso cobrar
const COLUNAS = [["nome", "Unidade (nome e código CNES)"], ["em_aberto_60", "Fichas em aberto há mais de 60 dias"],
                 ["municipio", "Município da unidade"], ["notificacoes", "Notificações"],
                 ...Object.entries(QUADROS).map(([id, [rotulo]]) => [`${id}_pct`, rotulo])];
const LIMITE = 500; // linhas desenhadas: com o Brasil inteiro são milhares e a tela travaria; a planilha leva todas

/** Nome com o código embaixo; sem nome conhecido, o código continua à vista. */
const nomeUnidade = (u) => u.unidade === null ? "Não informado" : `${esc(u.nome ?? "Nome não disponível")}<small>CNES ${esc(u.unidade)}</small>`;

/** Percentual sempre com a base junto ("66,7% 2 de 3"); sem ficha avaliável, só "–". */
function celula(u, col) {
  if (col === "municipio") return `<td>${esc(u.municipio ?? "–")}</td>`;
  if (!col.endsWith("_pct")) return `<td class="num" data-c="${col}">${fmt(u[col])}</td>`;
  const id = col.slice(0, -4);
  return `<td class="num" data-c="${col}">${u[col] === null ? "–" : `${fmt(u[col], 1)}% <small>${fmt(u[`${id}_no_prazo`])} de ${fmt(u[`${id}_base`])}</small>`}</td>`;
}

function tabelaUnidades(unidades, aplica) {
  const el = $("#tab-unidades");
  let ordem = { col: aplica ? "em_aberto_60" : "notificacoes", desc: true };
  const desenhar = () => {
    // o servidor já manda na ordem padrão, com desempate único, e o sort é estável: empates seguem essa ordem
    const linhas = [...unidades].sort((a, b) => {
      const x = a[ordem.col], y = b[ordem.col];
      if (x === null || y === null) return (x === null) - (y === null); // "–" e unidade sem nome sempre no fim
      return (typeof x === "string" ? x.localeCompare(y, "pt-BR") : x - y) * (ordem.desc ? -1 : 1);
    }).slice(0, LIMITE);
    const rolagem = $(".tabela-wrap", el)?.scrollLeft || 0;
    el.innerHTML = `<div class="tabela-wrap" tabindex="0" role="region" aria-label="Tabela por unidade notificadora"><table>
      <caption class="so-leitor">Unidades notificadoras. Os títulos das colunas ordenam a tabela.</caption>
      <thead><tr>${COLUNAS.map(([c, r]) => `<th scope="col" class="ord${c === "nome" || c === "municipio" ? "" : " num"}" data-col="${c}"${ordem.col === c ? ` aria-sort="${ordem.desc ? "descending" : "ascending"}"` : ""}><button type="button" class="botao-ord">${r}${ordem.col === c ? `<span aria-hidden="true">${ordem.desc ? " ↓" : " ↑"}</span>` : ""}</button></th>`).join("")}</tr></thead>
      <tbody>${linhas.map((u) => `<tr><th scope="row">${nomeUnidade(u)}</th>${COLUNAS.slice(1).map(([c]) => celula(u, c)).join("")}</tr>`).join("")}</tbody></table></div>`;
    $(".tabela-wrap", el).scrollLeft = rolagem;
    $$("th.ord button", el).forEach((b) => b.onclick = () => {
      const col = b.parentElement.dataset.col;
      ordem = { col, desc: ordem.col === col ? !ordem.desc : !["nome", "municipio"].includes(col) };
      desenhar();
      $(`th[data-col="${col}"] button`, el).focus(); // a tabela foi redesenhada: o foco volta ao mesmo título
      $("#ordem-unidades").textContent = `Tabela ordenada por ${COLUNAS.find(([c]) => c === col)[1]}, em ordem ${ordem.desc ? "decrescente" : "crescente"}.`;
    });
  };
  desenhar();
}

/** Bloco por unidade notificadora: só existe na resposta do painel instalado no computador. */
function mostrarUnidades(raiz, d) {
  const un = d.unidades, f = estado.f;
  const comArea = f.ufs.length || f.mun.length;
  const aplica = !!un?.length && un[0].em_aberto_60 !== null;
  const abertas = aplica ? un.reduce((s, u) => s + u.em_aberto_60, 0) : 0;
  const paragrafos = !un ? ["Os arquivos desta doença não trazem o código da unidade que notificou."]
    : !un.length ? ["Nenhuma notificação com os filtros escolhidos."] : [
      "A unidade é o serviço de saúde onde o caso foi notificado, não onde a pessoa mora. O nome é o atual no cadastro nacional de estabelecimentos de saúde (CNES), mesmo para fichas antigas. “Nome não disponível” indica um código que não está nesse cadastro, ou um profissional autônomo, consultório, clínica, laboratório ou serviço de exames particular, cujo nome foi retirado.",
      !comArea ? "Se você baixou só alguns estados, as unidades de outros estados aparecem apenas com as fichas de quem mora nos estados baixados, e não com tudo o que notificaram."
        : f.local === "res" ? "Os casos estão sendo contados pela residência: cada unidade mostra só as fichas de quem mora na área escolhida. Para ver tudo o que as unidades da área notificaram, escolha “Contar por: Notificação”." : "",
      aplica ? `<b>${fmt(abertas)} ${abertas === 1 ? "ficha" : "fichas"} em aberto há mais de 60 dias</b>${d.referencia ? `, até ${dataBR(d.referencia)}` : ""}: notificadas no período e com os filtros escolhidos acima e ainda sem classificação final (confirmado ou descartado). Não é o mesmo que “sem data de encerramento”, do quadro acima. O número pode ser diferente do da tela “Exige atenção esta semana”, que olha sempre o ano mais recente e o anterior, qualquer que seja o período escolhido aqui.`
        : "A contagem de fichas em aberto não se aplica: nesta doença toda notificação já é um caso, ou os arquivos do período não trazem a classificação final.",
      aplica && d.anos_sem_classificacao.length ? `Não entram na conta das fichas em aberto os anos sem classificação final nos arquivos: ${d.anos_sem_classificacao.join(", ")}.` : "",
      "Abaixo de cada percentual está o número de fichas no prazo e de fichas avaliáveis: com poucas fichas, o percentual muda muito. O traço (–) indica que não há ficha avaliável.",
      un.length > LIMITE ? `A tabela mostra as ${LIMITE} primeiras de ${fmt(un.length)} linhas, na ordem escolhida. A planilha traz todas.` : "",
    ];
  raiz.insertAdjacentHTML("beforeend", `<section class="card card-corpo" id="unidades">
    <div class="card-titulo"><h2>Por unidade notificadora</h2>${un?.length ? `<button class="btn" data-exportar="unidades">${ico("baixar")}Exportar planilha</button>` : ""}</div>
    ${paragrafos.filter(Boolean).map((t) => `<p class="card-sub">${t}</p>`).join("")}
    ${un?.length ? `<div id="tab-unidades"></div><p class="so-leitor" id="ordem-unidades" aria-live="polite"></p>` : ""}</section>`);
  if (!un?.length) return;
  tabelaUnidades(un, aplica);
  ligarExportar(raiz);
}

export async function montar(raiz, pedido) {
  raiz.insertAdjacentHTML("beforeend", `<div id="kpis">${esqueleto(120)}</div>`);
  let d;
  try { d = await api(`/api/qualidade?${query()}`); } catch (e) { $("#kpis").innerHTML = erroHtml(e); return; }
  if (pedido !== estado.pedido) return;
  if (d.aviso) { $("#kpis").innerHTML = `<section class="card card-corpo">${vazioHtml(d.aviso)}</section>`; return; }
  $("#kpis").innerHTML = `
    <p class="card-sub">${fmt(d.notificacoes)} notificações no total no período e área.</p>
    <section class="kpis quatro">${d.prazos.map(quadro).join("")}</section>
    <p class="card-sub">Considera notificações confirmadas, prováveis e descartadas. O percentual é calculado sobre as fichas que possuem as datas necessárias preenchidas e válidas. Fichas com datas ausentes, inválidas ou inconsistentes ficam fora da base de cálculo, exceto no encerramento: nele, as fichas sem data de encerramento registrada há mais de 60 dias contam como fora do prazo.</p>
    ${d.referencia ? `<p class="card-sub">Casos sem data de encerramento avaliados considerando os dados disponíveis até ${dataBR(d.referencia)}.</p>` : ""}`;
  if ("unidades" in d) mostrarUnidades(raiz, d);
}
