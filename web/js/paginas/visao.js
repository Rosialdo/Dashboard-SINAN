/* Tela "Visão geral": indicadores e curvas por semana epidemiológica, ano e mês. */

import { erroHtml } from "../componentes/blocos.js";
import { botaoImagem, definirRedesenho, dicaFiltro, layoutBase, plot } from "../componentes/graficos.js";
import { esqueletoKpis, mostrarKpis } from "../componentes/kpis.js";
import { api } from "../nucleo/api.js";
import { estado } from "../nucleo/estado.js";
import { filtrarPeloGrafico, municipioUnico, query, termo } from "../nucleo/filtros.js";
import { urlInfoDengue } from "../nucleo/infodengue.js";
import { $, cap, css, esc, fmt } from "../nucleo/util.js";

const AVISO_GERAL = "As últimas semanas costumam estar incompletas por atraso de notificação.";

export async function montar(raiz, pedido) {
  raiz.insertAdjacentHTML("beforeend", `
    <div id="kpis">${esqueletoKpis()}</div>
    <section class="card card-corpo" style="margin-bottom:14px">
      <div class="card-titulo"><div><h2 id="t-semana">Casos por semana epidemiológica</h2>
        <p class="card-sub">Semana do início dos sintomas (ou do diagnóstico/notificação quando não informado). <span id="aviso-incompletas">${AVISO_GERAL}</span></p>${linkInfoDengue()}</div>
        <div class="legenda" id="leg-semana"></div>${botaoImagem("g-semana")}</div>
      <div id="g-semana" class="grafico" style="height:300px"></div>
    </section>
    <div class="grade g2">
      <section class="card card-corpo"><div class="card-titulo"><h2 id="t-ano">Casos por ano de notificação</h2>${botaoImagem("g-ano")}</div><div id="g-ano" class="grafico" style="height:240px"></div></section>
      <section class="card card-corpo"><div class="card-titulo"><div><h2 id="t-mes">Casos por mês de início dos sintomas</h2>${estado.f.semini ? `
        <p class="card-sub">O primeiro e o último mês podem estar incompletos: as semanas escolhidas não começam nem terminam junto com os meses.</p>` : ""}</div>${botaoImagem("g-mes")}</div><div id="g-mes" class="grafico" style="height:240px"></div></section>
    </div>`);
  let d;
  try { d = await api(`/api/visao?${query()}`); } catch (e) { $("#kpis").innerHTML = erroHtml(e); return; }
  if (pedido !== estado.pedido) return;
  mostrarKpis(d.indicadores);
  const t = cap(termo());
  $("#t-semana").textContent = `${t} por semana epidemiológica`;
  $("#t-ano").textContent = `${t} por ano de notificação`;
  $("#t-mes").textContent = `${t} por mês de início dos sintomas`;

  // com um ano só no período não há o que filtrar
  const filtraAno = estado.f.ini !== estado.f.fim;
  const dicaAno = filtraAno ? dicaFiltro("este ano") : "";
  const desenhar = () => {
    if (d.contagens_ocultas) {
      $("#leg-semana").innerHTML = "";
      $("#g-semana").style.height = "auto";
      $("#g-semana").innerHTML = `<p class="card-sub">${d.aviso ? esc(d.aviso) : "No site publicado, a curva por semana de um município, de uma regional ou do Distrito Federal (que tem um só município) não é mostrada, para proteger a privacidade. Veja a curva de um estado ou use o painel instalado no computador."}</p>`;
    } else curvaSemanal(d.semana, t, d.canal, d.canal_motivo, d.semanas_encerradas, d.semanas_incompletas);
    if (!d.ano) {
      $("#g-ano").style.height = "auto";
      $("#g-ano").innerHTML = `<p class="card-sub">Não mostrado, pelo mesmo motivo do quadro acima. Para ver o total de cada ano, escolha um ano de cada vez.</p>`;
    } else plot($("#g-ano"), [{
      x: d.ano.map((r) => String(r.ano)), y: d.ano.map((r) => r.casos), type: "bar", name: t,
      marker: { color: css("--serie-1"), cornerradius: 4 }, text: d.ano.map((r) => fmt(r.casos)), textposition: "outside",
      textfont: { color: css("--text") }, cliponaxis: false, hovertemplate: `%{x}: %{y:,.0f}${dicaAno}<extra></extra>`,
    }], layoutBase({ bargap: 0.28, xaxis: { ...layoutBase().xaxis, type: "category", showgrid: false }, margin: { l: 44, r: 8, t: 22, b: 30 } }),
    // o eixo é de texto ("2023"): o filtro guarda o ano como número
    { categoria: "Ano", filtrar: filtraAno ? (c, focar) => filtrarPeloGrafico({ ini: +c, fim: +c }, `ano ${c}`, focar) : null });
    if (d.mes) plot($("#g-mes"), [{
      x: d.mes.map((r) => r.mes), y: d.mes.map((r) => r.casos), type: "bar", name: t,
      marker: { color: css("--serie-1"), cornerradius: 2 }, hovertemplate: "%{x|%m/%Y}: %{y:,.0f}<extra></extra>",
    }], layoutBase({ bargap: 0.18, xaxis: { ...layoutBase().xaxis, tickformat: "%m/%Y", showgrid: false, dtick: "M12" }, margin: { l: 44, r: 8, t: 10, b: 30 } }),
    { categoria: "Mês", rotulo: (c) => `${c.slice(5, 7)}/${c.slice(0, 4)}` });
    else {
      $("#g-mes").style.height = "auto";
      $("#g-mes").innerHTML = `<p class="card-sub">${d.aviso ? "Não mostrado, pelo mesmo motivo do quadro acima." : "No site publicado, os casos por mês de um município, de uma regional ou do Distrito Federal (que tem um só município) não são mostrados, para proteger a privacidade. Use o painel instalado no computador para vê-los."}</p>`;
    }
  };
  desenhar();
  definirRedesenho(desenhar);
}

/** Link para a página do município no InfoDengue; aparece também com a curva oculta no site publicado. */
function linkInfoDengue() {
  const mu = estado.meta.municipios.find((x) => x.cod6 === municipioUnico());
  const url = mu && urlInfoDengue(estado.f.agravo, mu.cod7);
  return url ? `
    <p class="card-sub" id="link-infodengue"><a href="${url}" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer">Veja o nível de alerta e a estimativa das últimas semanas de ${esc(mu.municipio)} no InfoDengue</a></p>` : "";
}

/** Uma linha por ano; o último e o penúltimo em destaque, os demais em cinza. */
function curvaSemanal(semana, titulo, canal, motivo, encerradas, incompletas) {
  const anos = [...new Set(semana.map((r) => r.ano_epi))].sort();
  // com faixa, o destaque é o último ano do período, mesmo sem casos nele
  const ult = canal ? canal.ano : anos.at(-1), pen = anos.filter((a) => a !== ult).at(-1);
  const corDe = (a) => a === ult ? "--serie-1" : a === pen ? "--serie-2" : "--serie-ctx";
  const ini = estado.f.semini ?? 1, fim = estado.f.semfim ?? 53;
  // uma semana só: linha sem segundo ponto não aparece; vira ponto, e a faixa vira uma barra de q1 a q3
  const uma = ini === fim, modo = uma ? "lines+markers" : "lines";
  const faixa = canal ? [
    { x: canal.semanas.map((r) => r.sem_epi), y: canal.semanas.map((r) => r.q1), type: "scatter", mode: "lines",
      line: { width: 0 }, hoverinfo: "skip", showlegend: false },
    { x: canal.semanas.map((r) => r.sem_epi), y: canal.semanas.map((r) => r.q3), type: "scatter", mode: "lines",
      line: { width: 0 }, fill: "tonexty", fillcolor: css("--faixa"), name: "Faixa histórica",
      ...(uma ? { mode: "markers", marker: { size: 0.1 }, error_y: { type: "data", symmetric: false, array: [0],
        arrayminus: canal.semanas.map((r) => r.q3 - r.q1), color: css("--faixa"), thickness: 18, width: 0 } } : {}),
      customdata: canal.semanas.map((r) => `${fmt(r.q1, 1)} a ${fmt(r.q3, 1)}`), hovertemplate: "Faixa histórica: de %{customdata}<extra></extra>" },
    { x: canal.semanas.map((r) => r.sem_epi), y: canal.semanas.map((r) => r.mediana), type: "scatter", mode: modo,
      line: { color: css("--faixa-linha"), width: 1.4, dash: "dash" }, marker: { size: uma ? 8 : 6 }, hoverinfo: "skip", name: "Mediana" },
  ] : [];
  const todos = !canal || estado.anosAnteriores;
  const visiveis = anos.filter((a) => todos || a === canal.ano);
  // só com a linha de outro ano na tela, o sombreado pareceria ser dela; contra a faixa histórica ou sem linha nenhuma, zero casos também pode ser atraso
  const inc = incompletas && (visiveis.includes(incompletas.ano) || (canal ? canal.ano === incompletas.ano : !anos.length)) ? incompletas : null;
  const incIni = inc?.semanas[0], incFim = inc?.semanas.at(-1), nomeInc = `Semanas incompletas (${inc?.ano})`;
  const traces = visiveis.map((a) => {
    const pts = semana.filter((r) => r.ano_epi === a);
    // semana em curso ainda sem casos: ponto vazio, para a tabela ir até ela
    if (a === inc?.ano && incFim > (encerradas?.[a] ?? 0) && !pts.some((r) => r.sem_epi === incFim)) pts.push({ sem_epi: incFim, casos: null });
    return { x: pts.map((r) => r.sem_epi), y: pts.map((r) => r.casos), name: String(a), type: "scatter", mode: modo,
             line: { color: css(corDe(a)), width: a === ult ? 2.6 : a === pen ? 2 : 1.3 }, marker: { size: uma ? 10 : 6 },
             hovertemplate: `${a}: %{y:,.0f}<extra></extra>` };
  });
  const fx = canal ? `<span><span class="q faixa"></span>Faixa histórica (anos usados: ${canal.anos.join(", ")}${canal.excluidos.length ? `; fora por terem muito mais casos: ${canal.excluidos.join(", ")}` : ""})</span><span><i style="border-color:var(--faixa-linha);border-top-style:dashed"></i>Mediana</span>` : "";
  const caixa = canal && anos.some((a) => a !== canal.ano)
    ? `<label><input type="checkbox" id="anos-ant"${estado.anosAnteriores ? " checked" : ""}> Mostrar anos anteriores</label>` : "";
  // ano não baixado avisa mesmo com linhas: o arquivo anterior pode trazer algumas fichas dele
  const semCasos = !canal ? ""
    : !canal.ano_coberto ? `<span>Dados de ${canal.ano} não baixados para esta área</span>`
    : !anos.includes(canal.ano) ? `<span>Nenhum caso registrado em ${canal.ano} neste recorte</span>` : "";
  const legInc = inc ? `<span><span class="q incompleta"></span>${nomeInc}</span>` : "";
  $("#leg-semana").innerHTML = fx + legInc + visiveis.map((a) => `<span><i style="border-color:var(${corDe(a)})"></i>${a}</span>`).join("") + semCasos + caixa;
  $("#anos-ant")?.addEventListener("change", (e) => { estado.anosAnteriores = e.target.checked; curvaSemanal(semana, titulo, canal, motivo, encerradas, incompletas); });
  const sub = $("#t-semana").parentElement.querySelector(".card-sub");
  // na virada do ano, parte das últimas 4 semanas é do ano anterior e fica sem sombra
  const viradaAno = incIni === 1 && incFim < 4 && fim >= 49 + incFim && visiveis.includes(inc.ano - 1)
    ? ` O fim da linha de ${inc.ano - 1} também pode estar incompleto.` : "";
  $("#aviso-incompletas").textContent = !inc ? AVISO_GERAL
    : incIni === incFim ? `Semana sombreada (${incFim} de ${inc.ano}): ainda recebe fichas atrasadas, e uma queda nela pode ser só atraso.${viradaAno}`
    : `Semanas sombreadas (${incIni} a ${incFim} de ${inc.ano}): ainda recebem fichas atrasadas, e uma queda nelas pode ser só atraso.${viradaAno}`;
  sub.querySelector(".aviso-faixa")?.remove();
  const faltaFaixa = motivo === "poucos_anos_validos"
    ? "Faixa histórica indisponível: depois de tirar os anos com muito mais casos que o normal, sobraram menos de 5 anos."
    : "Faixa histórica indisponível: são precisos pelo menos 5 anos anteriores completos baixados.";
  if (!canal) sub.insertAdjacentHTML("beforeend", ` <span class="aviso-faixa">${faltaFaixa}</span>`);
  plot($("#g-semana"), [...faixa, ...traces], layoutBase({
    hovermode: "x unified",
    xaxis: { ...layoutBase().xaxis, title: { text: "Semana epidemiológica", font: { size: 13 } }, range: [ini - 0.5, fim + 0.5], dtick: fim - ini < 12 ? 1 : 4, tick0: 4, showgrid: false },
    yaxis: { ...layoutBase().yaxis, title: { text: titulo, font: { size: 13 } } },
    margin: { l: 58, r: 12, t: 10, b: 46 },
    shapes: inc ? [{ type: "rect", name: nomeInc, showlegend: true, layer: "below", yref: "paper", y0: 0, y1: 1,
      x0: incIni - 0.5, x1: incFim + 0.5, fillcolor: css("--incompleta"), line: { color: css("--incompleta-linha"), width: 1.2, dash: "dot" } }] : [],
  }), { categoria: "Semana epidemiológica", rotulo: (s) => inc?.semanas.includes(s) ? `${s} (incompleta em ${inc.ano})` : String(s), limites: encerradas, inicio: ini }); // a consulta só traz semanas com casos
}
