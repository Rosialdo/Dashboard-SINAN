/* Lógica dos filtros: valores válidos, URL da API e textos que dependem deles. */

import { estado, guardar, renderizar } from "./estado.js";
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
  guardar.gravar("filtros", f);
}

/** Municípios que o filtro "Município" oferece: os das UFs escolhidas (ou de todas). */
export function municipiosDaArea() {
  const m = estado.meta, f = estado.f, ufs = f.ufs.length ? f.ufs : m.ufs;
  return m.municipios.filter((x) => !ufs.length || ufs.includes(x.uf));
}

/** Há recorte por município (um, vários ou uma regional)? No site publicado, esconde o que é sensível. */
export function recorteMunicipal() { return estado.f.mun.length > 0 || !!estado.f.reg; }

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
                                  mun: munConsulta(), sexo: f.sexo.join(","), faixa: f.faixa.join(","), ufs: f.ufs.join(","), ...extra });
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
  return f.ini === f.fim ? `${f.ini}` : `${f.ini} a ${f.fim}`;
}

/** O que está sendo contado: "casos confirmados", "casos prováveis", "notificações". */
export function termo() {
  if (agravoAtual().todos_casos) return "casos";
  return { confirmados: "casos confirmados", provaveis: "casos prováveis", todas: "notificações" }[estado.f.contagem];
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
