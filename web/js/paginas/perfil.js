/* Tela "Perfil dos casos": pirâmide etária e distribuições (raça/cor, evolução...). */

import { barrasHtml } from "../componentes/barras.js";
import { erroHtml, esqueleto, vazioHtml } from "../componentes/blocos.js";
import { botaoImagem, definirRedesenho, dicaFiltro, layoutBase, plot } from "../componentes/graficos.js";
import { esqueletoKpis, mostrarKpis, POUCOS, PRIVADO, RARO } from "../componentes/kpis.js";
import { api } from "../nucleo/api.js";
import { estado } from "../nucleo/estado.js";
import { agravoAtual, filtrarPeloGrafico, query, recorteRestrito, termo } from "../nucleo/filtros.js";
import { $, $$, cap, css, esc, fmt } from "../nucleo/util.js";

const QUADROS = ["raca", "situacao", "classificacao", "evolucao", "criterio", "hospitalizado"];
const TOTAL_CASOS = new Set(["evolucao", "criterio", "hospitalizado"]); // podem vir com números cortados: a soma não daria o total

export async function montar(raiz, pedido) {
  const ag = agravoAtual();
  const t = cap(termo());
  const quadro = (id, titulo, sub, alt = 200) =>
    `<section class="card card-corpo"><h2>${titulo}</h2><p class="card-sub">${sub}</p><div id="b-${id}">${esqueleto(alt)}</div></section>`;
  raiz.insertAdjacentHTML("beforeend", `
    <div id="kpis">${esqueletoKpis()}</div>
    <div class="grade g2">
      <section class="card card-corpo"><div class="card-titulo"><h2>Pirâmide etária</h2>
        <div class="legenda"><span><span class="q" style="background:var(--serie-1)"></span>Masculino</span><span><span class="q" style="background:var(--serie-2)"></span>Feminino</span></div>${botaoImagem("g-pir")}</div>
        <p class="card-sub">${t} por faixa etária (anos) e sexo</p><div id="g-pir" style="height:380px"></div></section>
      ${quadro("raca", "Raça/cor", t, 300)}
    </div>
    <div class="grade g2">
      ${ag.todos_casos ? "" : quadro("situacao", "Situação das notificações", "Todas as notificações, pela classificação final")}
      ${quadro("classificacao", "Classificação final", ag.todos_casos ? "Casos" : "Todas as notificações")}
      ${quadro("evolucao", "Evolução", t)}
      ${quadro("criterio", "Critério de confirmação", t)}
      ${quadro("hospitalizado", "Hospitalização", t, 160)}
    </div>
    ${estado.meta.publico ? "" : `<section class="card card-corpo" style="margin-bottom:14px" id="recortes" aria-labelledby="tit-recortes">
      <h2 id="tit-recortes">Pessoas indígenas, imigrantes e infecção fora do Brasil</h2><div id="recortes-corpo">${esqueleto(240)}</div></section>`}
    <p class="card-sub">Procura outro campo da ficha de notificação? Veja em <a href="#/variaveis">Outras variáveis</a>.</p>`);
  let d;
  try { d = await api(`/api/perfil?${query()}`); } catch (e) { $("#kpis").innerHTML = erroHtml(e); return; }
  if (pedido !== estado.pedido) return;
  mostrarKpis(d.indicadores);
  if (d.aviso) { // site publicado, HIV, aids e sífilis com município: um aviso só, no lugar de todos os quadros
    $$(".grade", raiz).forEach((g) => { g.hidden = true; });
    $("#kpis").insertAdjacentHTML("afterend", `<section class="card card-corpo" id="aviso-protegido" style="margin-bottom:14px">${vazioHtml(d.aviso)}</section>`);
    return;
  }
  for (const k of QUADROS) {
    const el = $(`#b-${k}`);
    if (!el) continue;
    if (d[k] === null) el.innerHTML = `<p class="card-sub">${recorteRestrito() ? PRIVADO : ag.total_protegido ? RARO : POUCOS}</p>`; // site publicado
    else el.innerHTML = d[k].length ? barrasHtml(d[k], TOTAL_CASOS.has(k) ? d.indicadores.casos : undefined) : `<p class="card-sub">Sem informação.</p>`;
  }
  if (d.recortes) $("#recortes-corpo").innerHTML = recortesHtml(d.recortes); // o site publicado não recebe
  const desenhar = () => piramide(d.piramide);
  desenhar();
  definirRedesenho(desenhar);
}

function piramide(linhas) {
  const dica = dicaFiltro("esta faixa etária");
  const faixas = estado.meta.faixas;
  const val = (sexo) => faixas.map((fx) => (linhas.find((r) => r.sexo === sexo && r.faixa_etaria === fx) || {}).casos || 0);
  const mas = val("Masculino"), fem = val("Feminino");
  const max = Math.max(1, ...mas, ...fem);
  const passo = Math.pow(10, Math.floor(Math.log10(max)));
  const lim = Math.ceil(max / passo) * passo;
  const ticks = [-lim, -lim / 2, 0, lim / 2, lim];
  plot($("#g-pir"), [
    { y: faixas, x: mas.map((v) => -v), customdata: mas, name: "Masculino", type: "bar", orientation: "h",
      marker: { color: css("--serie-1"), cornerradius: 3 }, hovertemplate: `Masculino, %{y}: %{customdata:,.0f}${dica}<extra></extra>` },
    { y: faixas, x: fem, customdata: fem, name: "Feminino", type: "bar", orientation: "h",
      marker: { color: css("--serie-2"), cornerradius: 3 }, hovertemplate: `Feminino, %{y}: %{customdata:,.0f}${dica}<extra></extra>` },
  ], layoutBase({ barmode: "relative", bargap: 0.14, margin: { l: 56, r: 12, t: 6, b: 30 },
    xaxis: { ...layoutBase().xaxis, tickvals: ticks, ticktext: ticks.map((v) => fmt(Math.abs(v))), range: [-lim * 1.05, lim * 1.05] },
    yaxis: { ...layoutBase().yaxis, showgrid: false, rangemode: undefined } }),
    // filtra só a faixa (o sexo da barra não entra): a pirâmide filtrada continua mostrando os dois sexos
    { categoria: "Faixa etária (anos)", filtrar: (c, focar) => filtrarPeloGrafico({ faixa: [c] }, `faixa etária de ${c} anos`, focar) });
}

// ---------------------------------------------------------------- pessoas indígenas, imigrantes e infecção fora do Brasil (só modo local)
const SEM_CAMPO = "Esta informação não existe na ficha desta doença, no período escolhido.";

/** "33,3% (1 de 3)", sem quebrar a linha dentro dos parênteses. */
const parte = (n, base, pct) => `${fmt(pct, 1)}% <span style="white-space:nowrap">(${fmt(n)} de ${fmt(base)})</span>`;

const dosCasos = () => `${termo().startsWith("notif") ? "das" : "dos"} ${termo()}`;

const anosFora = (anos) => anos.length
  ? `<p class="card-sub">Fora desta conta: ${anos.join(", ")}. O arquivo ${anos.length > 1 ? "desses anos" : "desse ano"} não traz esta informação.</p>` : "";

/** Tabela com rolagem própria, que também rola pelo teclado. */
const tabela = (titulo, cab, linhas) => `<div class="tabela-grafico"><div class="tabela-wrap" tabindex="0" role="region" aria-label="${titulo}">
  <table class="tabela-estreita"><caption>${titulo}</caption><thead><tr>${cab.map((c, i) => `<th scope="col"${i ? ' class="num"' : ""}>${c}</th>`).join("")}</tr></thead>
  <tbody>${linhas.map(([nome, ...v]) => `<tr><th scope="row">${nome}</th>${v.map((x) => `<td class="num">${x}</td>`).join("")}</tr>`).join("")}</tbody></table></div></div>`;

function indigenasHtml(i) {
  if (!i) return `<p>${SEM_CAMPO}</p>`;
  const t = i.total, local = estado.f.local === "not" ? "notificação" : "residência";
  return `<p>${t.base ? `<b>${parte(t.indigenas, t.base, t.pct)}</b> ${dosCasos()} com raça/cor informada são de pessoas indígenas.` : `Não há ${termo()} com raça/cor informada nestes filtros.`}</p>
    <p class="card-sub">Raça/cor não informada: ${fmt(t.nao_informado)} de ${fmt(t.casos)} ${termo()}. Essas fichas ficam fora da conta, por isso o percentual pode ser um pouco maior que o do quadro Raça/cor, que inclui todas.</p>
    ${anosFora(i.anos_sem_campo)}
    ${tabela(`Pessoas indígenas por município de ${local}`, ["Município", "Indígenas (% dos informados)", "Não informado"],
      i.municipios.map((m) => [`${esc(m.municipio)}${m.fronteira ? `<span class="fronteira">Cidade na fronteira</span>` : ""}`,
        m.base ? parte(m.indigenas, m.base, m.pct) : m.casos ? "sem raça/cor informada" : "sem casos", fmt(m.nao_informado)]))}`;
}

function imigrantesHtml(m) {
  if (!m) return `<p>${SEM_CAMPO}</p>`;
  // com a maioria das fichas sem resposta, um percentual (ou um "0%") enganaria
  const poucas = m.nao_informado > m.base;
  return `<p>${!m.base ? `Não há ${termo()} com a pergunta respondida nestes filtros.`
    : poucas ? `<b>${fmt(m.imigrantes)} de ${fmt(m.base)}</b> ${termo()} com a pergunta respondida são de pessoas imigrantes. A maioria das fichas está sem resposta, por isso o percentual não é mostrado.`
    : `<b>${parte(m.imigrantes, m.base, m.pct)}</b> ${dosCasos()} com a pergunta respondida são de pessoas imigrantes.`}</p>
    <p class="card-sub">Sem resposta: ${fmt(m.nao_informado)} de ${fmt(m.casos)} ${termo()}. Essas fichas ficam fora da conta. A resposta vem da pergunta “Imigrante” da ficha, que não diz de que país a pessoa veio.${estado.f.ini < 2015 ? " Nas fichas de Roraima, essa pergunta quase não foi respondida antes de 2015." : ""}</p>
    ${anosFora(m.anos_sem_campo)}`;
}

function paisHtml(p) {
  if (!p) return `<p>${SEM_CAMPO}</p>`;
  return `<p>${p.base ? `<b>${parte(p.exterior, p.base, p.pct)}</b> ${dosCasos()} com país informado têm provável infecção fora do Brasil.` : `Não há ${termo()} com o país da provável infecção informado nestes filtros.`}</p>
    <p class="card-sub">País não informado: ${fmt(p.nao_informado)} de ${fmt(p.casos)} ${termo()}. Essas fichas ficam fora da conta e não são contadas como infecção no Brasil. É o país onde a pessoa provavelmente se infectou, não o país de onde ela veio. Os nomes dos países são os da tabela do TabNet, por isso alguns aparecem em maiúsculas.</p>
    ${anosFora(p.anos_sem_campo)}
    ${tabela("País provável da infecção", ["País", cap(termo())],
      [...p.paises.map((x) => [esc(x.pais), fmt(x.casos)]), ["Brasil", fmt(p.brasil)], ["Não informado", fmt(p.nao_informado)]])}`;
}

const recortesHtml = (r) => `
  <div class="grade g2" style="margin-top:14px">
    <div style="min-width:0"><h3>Pessoas indígenas</h3>${indigenasHtml(r.indigenas)}</div>
    <div style="min-width:0"><h3>Provável infecção fora do Brasil</h3>${paisHtml(r.pais_infeccao)}</div>
  </div>
  <div id="recorte-imigrantes"><h3>Pessoas imigrantes</h3>${imigrantesHtml(r.imigrantes)}</div>
  <h3>O que não dá para mostrar</h3>
  <p class="card-sub"><b>Casos em migrantes nas outras doenças:</b> só a ficha da tuberculose pergunta se a pessoa é imigrante. Nas outras, o país de residência diz onde a pessoa mora, não de onde ela veio: quem migrou e mora no Brasil aparece como residente no Brasil.</p>
  <p class="card-sub"><b>Taxa de casos entre indígenas:</b> falta no painel a população indígena de cada município. O percentual acima é a parte dos casos que é de pessoas indígenas; não mede o risco de adoecer.</p>`;
