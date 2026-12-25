/* Lógica dos filtros: valores válidos, URL da API e textos que dependem deles. */

import { estado, filtrosPadrao, guardar, renderizar } from "./estado.js";
import { listaMun } from "./link.js";
import { cap } from "./util.js";

/** Sexos do filtro: valor gravado na ficha e texto da tela. */
export const SEXOS = [["Feminino", "Feminino"], ["Masculino", "Masculino"], ["Ignorado", "Não informado"]];

/** Anos que a tela mostra quando ninguém escolheu o período (o servidor guarda mais, para o canal). */
const ANOS_PADRAO = 6;

/** Agravo escolhido (objeto de /api/meta). */
export function agravoAtual() { return estado.meta.agravos.find((a) => a.codigo === estado.f.agravo); }

/** Corrige filtros que não fazem sentido (ano sem dados, município de outra UF...). */
export function normalizarFiltros() {
  const m = estado.meta, f = estado.f;
  if (!m.agravos.length) return;
  if (!agravoAtual()) f.agravo = (m.agravos.find((a) => a.codigo === "DENG") || m.agravos[0]).codigo;
  const ag = agravoAtual();
  const anos = ag.anos;
  if (!anos.includes(f.fim)) f.fim = anos[anos.length - 1];
  if (!anos.includes(f.ini)) f.ini = anos.find((a) => a > f.fim - ANOS_PADRAO) ?? anos[0];
  if (f.ini > f.fim) [f.ini, f.fim] = [f.fim, f.ini];
  f.ufs = f.ufs.filter((u) => m.ufs.includes(u));
  // município e regional só da área escolhida; regional ou municípios, nunca os dois (a conta seria ambígua)
  const area = f.ufs.length ? f.ufs : m.ufs;
  const validos = new Set(municipiosDaArea().map((x) => x.cod6));
  f.mun = listaMun(f.mun).filter((c) => validos.has(c));
  if (f.mun.length || !m.regionais.some((r) => r.codigo === f.reg && area.includes(r.uf))) f.reg = "";
  f.faixa = f.faixa.filter((x) => m.faixas.includes(x));
  if (ag.todos_casos) f.contagem = "todas";
  else if (f.contagem === "provaveis" && !ag.provaveis) f.contagem = "confirmados";
  else if (f.contagem === "todas" && !ag.todos_casos && !f._todasEscolhida) f.contagem = "confirmados";
  // semanas epidemiológicas: as duas ou nenhuma, em ordem; 1 a 53 é o ano inteiro. No site publicado não valem.
  const sem = (v) => (Number.isInteger(v) && v >= 1 && v <= 53 ? v : null);
  if (!m.publico && (sem(f.semini) || sem(f.semfim))) {
    [f.semini, f.semfim] = [sem(f.semini) ?? 1, sem(f.semfim) ?? 53].sort((a, b) => a - b);
  }
  if (m.publico || !sem(f.semini) || (f.semini === 1 && f.semfim === 53)) f.semini = f.semfim = null;
  guardar.gravar("filtros", f);
}

/** Municípios que o filtro "Município" oferece: os das UFs escolhidas (ou de todas). */
export function municipiosDaArea() {
  const m = estado.meta, f = estado.f, ufs = f.ufs.length ? f.ufs : m.ufs;
  return m.municipios.filter((x) => !ufs.length || ufs.includes(x.uf));
}

/** Há recorte por município (um, vários ou uma regional)? */
export function recorteMunicipal() { return estado.f.mun.length > 0 || !!estado.f.reg; }

/** O site publicado esconde o que é sensível neste recorte? Vale também para a UF de um só município, o DF
    (como Contexto.restrito, em sinan/api/filtros.py). */
export function recorteRestrito() {
  return estado.meta.publico && (recorteMunicipal() || municipiosDaArea().length === 1);
}

/** O único município escolhido, ou null. */
export function municipioUnico() { return estado.f.mun.length === 1 ? estado.f.mun[0] : null; }

/** Municípios mandados ao servidor: os escolhidos ou os da regional (em ordem: mesmo cache para o mesmo recorte). */
function munConsulta() {
  const f = estado.f;
  const muns = f.reg ? estado.meta.municipios.filter((x) => x.regional_cod === f.reg).map((x) => x.cod6) : f.mun;
  return [...muns].sort().join(",");
}

/** Parâmetros da URL da API com os filtros atuais (mais ``extra``). */
export function query(extra = {}) {
  const f = estado.f;
  const p = new URLSearchParams({ agravo: f.agravo, ini: f.ini, fim: f.fim, local: f.local, contagem: f.contagem,
                                  mun: munConsulta(), sexo: f.sexo.join(","), faixa: f.faixa.join(","), ufs: f.ufs.join(","),
                                  ...(f.semini ? { semini: f.semini, semfim: f.semfim } : {}), ...extra });
  return p.toString();
}

/** Muda filtros e remonta a tela. */
export function mudarFiltro(mudancas) {
  Object.assign(estado.f, mudancas);
  if ("contagem" in mudancas) estado.f._todasEscolhida = mudancas.contagem === "todas";
  normalizarFiltros();
  estado.mapaSel = null;
  renderizar();
}

/** Volta todos os filtros ao padrão, como na primeira abertura do painel. */
export function limparFiltros() {
  estado.cliqueFiltro = null; // não há mais clique a desfazer
  mudarFiltro(filtrosPadrao());
  const anuncio = document.getElementById("anuncio");
  if (anuncio) { anuncio.textContent = ""; setTimeout(() => { anuncio.textContent = "Todos os filtros voltaram ao padrão."; }, 50); }
}

/** "Roraima", "Boa Vista (RR)", "RR, AM"... */
export function areaNome() {
  const m = estado.meta, f = estado.f;
  if (f.mun.length > 1) return `${f.mun.length} municípios`;
  if (f.mun.length) {
    const mu = m.municipios.find((x) => x.cod6 === f.mun[0]);
    return mu ? `${mu.municipio} (${mu.uf})` : f.mun[0];
  }
  if (f.reg) return `Regional de saúde ${m.regionais.find((r) => r.codigo === f.reg)?.nome || f.reg}`;
  const ufs = f.ufs.length ? f.ufs : m.ufs;
  if (m.brasil && !f.ufs.length) return "Brasil";
  if (ufs.length === 1) return m.ufs_nome[ufs[0]] || ufs[0];
  return ufs.join(", ");
}

export function periodoTexto() {
  const f = estado.f;
  return (f.ini === f.fim ? `${f.ini}` : `${f.ini} a ${f.fim}`) + semanasTexto();
}

/** ", semanas 1 a 20" com o filtro de semanas epidemiológicas; "" no ano inteiro. */
export function semanasTexto() {
  const f = estado.f;
  if (!f.semini) return "";
  return f.semini === f.semfim ? `, semana ${f.semini}` : `, semanas ${f.semini} a ${f.semfim}`;
}

/** O que está sendo contado: "casos confirmados", "casos prováveis", "notificações". */
export function termo() {
  if (agravoAtual().todos_casos) return "casos";
  return { confirmados: "casos confirmados", provaveis: "casos prováveis", todas: "notificações" }[estado.f.contagem];
}

/** Complemento de "população" quando ela é a do grupo filtrado (como servicos.texto_grupo). */
export function textoGrupo(f = estado.f) {
  if (f.sexo.length && f.faixa.length) return " do mesmo sexo e faixa etária";
  return f.sexo.length ? " do mesmo sexo" : f.faixa.length ? " da mesma faixa etária" : "";
}

/** Período coberto pela população por sexo e idade ("2015 a 2026"), vindo do servidor. */
export function anosPopulacaoGrupo() {
  const [ini, fim] = estado.meta.anos_populacao_sexo_idade || [];
  return `${ini} a ${fim}`;
}

/** Recorte completo em texto, para a imagem dos gráficos e a impressão (a barra de filtros não vai junto). */
export function recorteTexto() {
  const f = estado.f;
  const partes = [agravoAtual().nome, areaNome(), periodoTexto(), cap(termo()),
    f.local === "not" ? "Por município de notificação" : "Por município de residência"];
  if (f.sexo.length) partes.push(`Sexo: ${f.sexo.map((s) => SEXOS.find(([v]) => v === s)?.[1] || s).join(", ")}`);
  if (f.faixa.length) partes.push(`Faixa etária: ${f.faixa.join(", ")} anos`);
  return partes.join(" · ");
}

// ---------------------------------------------------------------- clique no gráfico (N21)
const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b);

/** Aplica o filtro de um clique num gráfico ou no mapa e guarda o que havia antes, para o aviso "Desfazer".
    Cliques seguidos se somam: o Desfazer volta ao recorte de antes do primeiro.
    ``focar``: leva o foco ao "Desfazer" (quem usou um botão); no clique na barra, o foco fica e só a tela rola até o aviso.
    Devolve false, sem mudar nada, se o filtro já é esse. */
export function filtrarPeloGrafico(mudancas, texto, focar = true) {
  const f = estado.f;
  if (Object.entries(mudancas).every(([k, v]) => igual(f[k], v))) return false;
  const ant = cliqueAtivo();
  const antes = { ...Object.fromEntries(Object.keys(mudancas).map((k) => [k, structuredClone(f[k])])), ...ant?.antes };
  // um texto por grupo de campos: clicar outra faixa troca a faixa do texto em vez de somar
  const textos = { ...ant?.textos, [Object.keys(mudancas).join()]: texto };
  estado.cliqueFiltro = { textos, texto: Object.values(textos).join(" e "), antes, depois: { ...ant?.depois, ...mudancas } };
  mudarFiltro(mudancas); // o aviso é desenhado antes da primeira espera da tela, então já existe aqui
  const desfazer = document.getElementById("desfazer-clique");
  if (focar) desfazer?.focus();
  else {
    desfazer?.closest(".alerta").scrollIntoView({ block: "nearest" }); // gráfico abaixo da dobra: a pessoa vê o aviso
    // o aviso nasce com a tela redesenhada e não é anunciado; #anuncio fica fora da tela e já existe antes
    const anuncio = document.getElementById("anuncio"), txt = document.getElementById("texto-clique")?.textContent || "";
    if (anuncio) { anuncio.textContent = ""; setTimeout(() => { anuncio.textContent = txt; }, 50); } // limpar antes: o mesmo texto de novo é anunciado
  }
  return true;
}

/** O clique guardado, enquanto os filtros ainda são os que ele aplicou; mudou pela barra, o clique é esquecido. */
export function cliqueAtivo() {
  const c = estado.cliqueFiltro;
  if (c && !Object.entries(c.depois).every(([k, v]) => igual(estado.f[k], v))) estado.cliqueFiltro = null;
  return estado.cliqueFiltro;
}

/** Volta os filtros que o clique mudou para os valores de antes; o foco vai para o conteúdo (o botão some). */
export function desfazerClique() {
  const c = estado.cliqueFiltro;
  estado.cliqueFiltro = null;
  if (c) mudarFiltro(c.antes);
  document.getElementById("pagina")?.focus();
}
