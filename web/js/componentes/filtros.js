/* Barra de filtros do topo das telas de análise. */

import { estado } from "../nucleo/estado.js";
import { agravoAtual, limparFiltros, municipiosDaArea, mudarFiltro, periodoTexto, semanasTexto, SEXOS } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { $, $$, esc } from "../nucleo/util.js";
import { htmlFavoritos, ligarFavoritos } from "./favoritos.js";
import { suspenso } from "./suspenso.js";

export function htmlFiltros() {
  const m = estado.meta, f = estado.f, ag = agravoAtual();
  const opcAg = m.agravos.map((a) => `<option value="${a.codigo}" ${a.codigo === f.agravo ? "selected" : ""}>${esc(a.nome)}</option>`).join("");
  const opcMun = opcoesMunicipio();
  const chips = htmlEscolhidos();
  const extras = [f.sexo, f.faixa, f.ufs].filter((l) => l.length).length + (f.semini ? 1 : 0); // grupos com escolha, não opções
  const selo = extras ? ` <span class="badge"><span aria-hidden="true">${extras}</span><span class="so-leitor">${extras} filtro${extras > 1 ? "s" : ""} a mais</span></span>` : "";
  const aberto = !!estado.filtrosAberto;
  return `
  <section class="card filtros${aberto ? " aberta" : ""}" aria-label="Filtros">
    <button type="button" class="filtros-resumo" aria-expanded="${aberto}" aria-controls="filtros-campos">${ico("funil")}Filtros${selo}</button>
    <div id="filtros-campos" class="filtros-campos">
    <div class="campo campo-agravo"><label for="f-agravo">Agravo</label><select id="f-agravo" class="select" title="${esc(ag.nome)}">${opcAg}</select></div>
    <div class="campo campo-periodo"><span class="rotulo">Período</span>
      <div class="suspenso" id="periodo">
        <button class="select" id="periodo-btn" aria-haspopup="true" title="${periodoTexto()}">${f.ini === f.fim ? f.ini : `${f.ini} – ${f.fim}`}${semanasTexto()}</button>
        <div class="suspenso-menu esq painel-periodo">
          <div class="linha">
            <div class="campo"><label for="f-ini">De</label><select id="f-ini" class="select">${ag.anos.map((a) => `<option ${a === f.ini ? "selected" : ""}>${a}</option>`).join("")}</select></div>
            <div class="campo"><label for="f-fim">Até</label><select id="f-fim" class="select">${ag.anos.map((a) => `<option ${a === f.fim ? "selected" : ""}>${a}</option>`).join("")}</select></div>
          </div>
          <div class="atalhos">
            <button class="chip" data-anos="1">Último ano</button>
            <button class="chip" data-anos="3">Últimos 3 anos</button>
            <button class="chip" data-anos="6">Últimos 6 anos</button>
            <button class="chip" data-anos="0">Todos</button>
          </div>
        </div>
      </div>
    </div>
    <div class="campo campo-mun"><label for="f-mun">${opcMun.includes("<optgroup") ? "Município ou regional" : "Município"}</label><select id="f-mun" class="select">${opcMun}</select></div>
    <div class="campo campo-local"><label for="f-local">Contar por</label>
      <select id="f-local" class="select" title="Município de residência do paciente ou município onde o caso foi notificado">
        <option value="res" ${f.local === "res" ? "selected" : ""}>Residência</option>
        <option value="not" ${f.local === "not" ? "selected" : ""}>Notificação</option>
      </select></div>
    <div class="suspenso" id="mais">
      <button class="btn" id="mais-btn">${ico("funil")}Mais filtros${selo}</button>
      <div class="suspenso-menu esq painel-filtros">
        ${m.ufs.length > 1 ? `<div class="grupo"><span class="rotulo">UF</span><div class="chips">${m.ufs.map((u) =>
          `<button class="chip" data-uf="${u}" aria-pressed="${f.ufs.includes(u)}">${u}</button>`).join("")}</div></div>` : ""}
        <div class="grupo"><span class="rotulo">Sexo</span><div class="chips">${SEXOS.map(([s, r]) =>
          `<button class="chip" data-sexo="${s}" aria-pressed="${f.sexo.includes(s)}">${r}</button>`).join("")}</div></div>
        <div class="grupo"><span class="rotulo">Faixa etária (anos)</span><div class="chips">${m.faixas.map((s) =>
          `<button class="chip" data-faixa="${s}" aria-pressed="${f.faixa.includes(s)}">${s}</button>`).join("")}</div></div>
        ${m.publico ? "" : htmlSemanas(f)}
        <button class="btn-link" id="limpar-extras">Limpar estes filtros</button>
      </div>
    </div>
    ${htmlFavoritos()}
    ${htmlContagem(ag, f)}
    ${chips}
    <button type="button" class="btn-link" id="limpar-filtros">Limpar todos os filtros</button>
    </div>
  </section>`;
}

const ordemNome = (a, b) => a.localeCompare(b, "pt-BR", { numeric: true }); // "2ª RS" antes de "10ª RS"

/**
 * Opções da lista de município: as regionais de saúde da área e os municípios. A regional (uma só) fica
 * marcada na lista; com município escolhido, a lista só acrescenta outro município, e os escolhidos viram botões.
 */
function opcoesMunicipio() {
  const m = estado.meta, f = estado.f;
  const ufs = f.ufs.length ? f.ufs : m.ufs;
  const regs = m.regionais.filter((r) => ufs.includes(r.uf)).sort((a, b) => ordemNome(a.nome, b.nome) || a.codigo.localeCompare(b.codigo));
  const muns = municipiosDaArea(), variasUf = new Set(muns.map((x) => x.uf)).size > 1;
  const atual = f.reg ? `r:${f.reg}` : "";
  const opc = (v, texto) => `<option value="${v}"${v === atual ? " selected" : ""}>${esc(texto)}</option>`;
  const lista = muns.filter((x) => !f.mun.includes(x.cod6)).map((x) => opc(x.cod6, `${x.municipio}${variasUf ? ` (${x.uf})` : ""}`)).join("");
  const vazio = opc("", f.mun.length ? "Acrescentar município" : "Todos");
  // com município escolhido, sem regionais: no Chrome e no Edge a seta na lista fechada já aplica a opção, e
  // trocar por uma regional apagaria os municípios sem aviso ("Tirar todos" traz as regionais de volta)
  if (!regs.length || f.mun.length) return vazio + lista;
  return vazio + `<optgroup label="Regionais de saúde">${regs.map((r) => opc(`r:${r.codigo}`, r.nome)).join("")}</optgroup>`
    + `<optgroup label="Municípios">${lista}</optgroup>`;
}

/** Botões com os municípios escolhidos, para tirar um a um. */
function htmlEscolhidos() {
  const m = estado.meta, f = estado.f;
  if (!f.mun.length) return "";
  const variasUf = new Set(f.mun.map((c) => c.slice(0, 2))).size > 1;
  const nomes = Object.fromEntries(m.municipios.map((x) => [x.cod6, `${x.municipio}${variasUf ? ` (${x.uf})` : ""}`]));
  return `<div class="muns-escolhidos" role="group" aria-label="Municípios escolhidos">
    ${f.mun.map((c) => `<button class="chip" data-tirar-mun="${c}" aria-label="Tirar ${esc(nomes[c] || c)} do filtro">${
      esc(nomes[c] || c)}<span aria-hidden="true"> ×</span></button>`).join("")}
    ${f.mun.length > 1 ? `<button class="btn-link" id="limpar-mun">Tirar todos</button>` : ""}
    <p class="so-leitor" id="aviso-mun" aria-live="polite"></p></div>`;
}

/** Intervalo de semanas epidemiológicas (ex.: 1 a 20), para comparar "até a semana X". */
function htmlSemanas(f) {
  const opcoes = (atual) => Array.from({ length: 53 }, (_, i) => i + 1)
    .map((s) => `<option ${s === atual ? "selected" : ""}>${s}</option>`).join("");
  return `<div class="grupo semanas" role="group" aria-labelledby="semanas-rotulo">
    <span class="rotulo" id="semanas-rotulo" title="Semana epidemiológica do início dos sintomas, de domingo a sábado">Semanas epidemiológicas</span>
    <div class="linha">
      <div class="campo"><label for="f-semini">Da semana</label><select id="f-semini" class="select">${opcoes(f.semini ?? 1)}</select></div>
      <div class="campo"><label for="f-semfim">Até a semana</label><select id="f-semfim" class="select">${opcoes(f.semfim ?? 53)}</select></div>
    </div>
  </div>`;
}

/** Botões Confirmados / Prováveis / Notificações. */
function htmlContagem(ag, f) {
  if (ag.todos_casos) return `<div class="filtros-fim"><span class="pilula">Toda notificação é um caso</span></div>`;
  const ops = [["confirmados", "Confirmados"]];
  if (ag.provaveis) ops.push(["provaveis", "Prováveis"]);
  ops.push(["todas", "Notificações"]);
  return `<div class="filtros-fim"><div class="segmentado" role="group" aria-label="Contar">${ops.map(([v, r]) =>
    `<button data-contagem="${v}" aria-pressed="${f.contagem === v}">${r}</button>`).join("")}</div></div>`;
}

export function ligarFiltros(raiz) {
  const f = estado.f;
  $("#f-agravo", raiz).onchange = (e) => mudarFiltro({ agravo: e.target.value, ini: null, fim: null });
  $("#f-mun", raiz).onchange = (e) => {
    const v = e.target.value;
    if (v.startsWith("r:")) mudarFiltro({ reg: v.slice(2), mun: [] });
    else if (v) {
      mudarFiltro({ mun: [...f.mun, v], reg: "" }); // um município a mais; com regional, troca por ele
      const nome = estado.meta.municipios.find((x) => x.cod6 === v)?.municipio;
      // a região viva é desenhada de novo: o texto entra depois, para o leitor de tela perceber a mudança
      setTimeout(() => { const a = $("#aviso-mun"); if (a && nome) a.textContent = `${nome} acrescentado ao filtro. ${f.mun.length} ${f.mun.length === 1 ? "município escolhido" : "municípios escolhidos"}.`; }, 100);
    }
    else if (!f.mun.length) mudarFiltro({ reg: "" }); // "Todos"; com municípios, a opção vazia é só o aviso de acrescentar
  };
  const tirar = (mudancas) => { mudarFiltro(mudancas); $("#f-mun")?.focus(); }; // o botão sumiu: o foco vai para a lista
  $$("[data-tirar-mun]", raiz).forEach((b) => b.onclick = () => tirar({ mun: f.mun.filter((c) => c !== b.dataset.tirarMun) }));
  const limparMun = $("#limpar-mun", raiz);
  if (limparMun) limparMun.onclick = () => tirar({ mun: [] });
  $("#f-local", raiz).onchange = (e) => mudarFiltro({ local: e.target.value });
  $("#f-ini", raiz).onchange = (e) => mudarFiltro({ ini: +e.target.value });
  $("#f-fim", raiz).onchange = (e) => mudarFiltro({ fim: +e.target.value });
  $$("[data-anos]", raiz).forEach((b) => b.onclick = () => {
    const anos = agravoAtual().anos, n = +b.dataset.anos;
    const fim = anos[anos.length - 1];
    mudarFiltro({ ini: n ? anos.find((a) => a > fim - n) : anos[0], fim }); // anos do calendário, como o período inicial
  });
  const semini = $("#f-semini", raiz); // não existe no site publicado
  if (semini) {
    semini.onchange = (e) => mudarFiltro({ semini: +e.target.value });
    $("#f-semfim", raiz).onchange = (e) => mudarFiltro({ semfim: +e.target.value });
  }
  $$("[data-contagem]", raiz).forEach((b) => b.onclick = () => mudarFiltro({ contagem: b.dataset.contagem }));
  const alternar = (lista, v) => lista.includes(v) ? lista.filter((x) => x !== v) : [...lista, v];
  $$("[data-sexo]", raiz).forEach((b) => b.onclick = () => mudarFiltro({ sexo: alternar(f.sexo, b.dataset.sexo) }));
  $$("[data-faixa]", raiz).forEach((b) => b.onclick = () => mudarFiltro({ faixa: alternar(f.faixa, b.dataset.faixa) }));
  $$("[data-uf]", raiz).forEach((b) => b.onclick = () => mudarFiltro({ ufs: alternar(f.ufs, b.dataset.uf), mun: [], reg: "" }));
  const limpar = $("#limpar-extras", raiz);
  if (limpar) limpar.onclick = () => mudarFiltro({ sexo: [], faixa: [], ufs: [], semini: null, semfim: null });
  $("#limpar-filtros", raiz).onclick = limparFiltros;
  const resumo = $(".filtros-resumo", raiz);
  resumo.onclick = () => {
    estado.filtrosAberto = !estado.filtrosAberto;
    resumo.closest(".filtros").classList.toggle("aberta", estado.filtrosAberto);
    resumo.setAttribute("aria-expanded", estado.filtrosAberto);
  };
  suspenso($("#periodo", raiz), $("#periodo-btn", raiz));
  suspenso($("#mais", raiz), $("#mais-btn", raiz));
  ligarFavoritos(raiz);
}
