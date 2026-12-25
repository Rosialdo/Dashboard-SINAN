/* Filtros no endereço da tela (#/mapa?agravo=DENG&ini=2023...), para mandar o recorte a outra pessoa.

Sem import: o teste roda este arquivo sozinho no node. Quem confere agravo, anos, municípios
e UFs contra os dados é normalizarFiltros (nucleo/filtros.js).
*/

const CHAVES = ["agravo", "ini", "fim", "local", "contagem", "mun", "sexo", "faixa", "ufs", "semini", "semfim", "reg"];
const LISTAS = ["sexo", "faixa", "ufs", "mun"];
const SEXOS = ["Feminino", "Masculino", "Ignorado"];
const CONTAGENS = ["confirmados", "provaveis", "todas"];

/** Municípios escolhidos como lista de códigos; aceita o texto de antes (um código só, guardado no navegador). */
export function listaMun(v) {
  return [...new Set((Array.isArray(v) ? v : String(v ?? "").split(",")).filter((x) => /^\d+$/.test(x)))];
}

/** Tela e filtros do endereço. Sem "?", nenhum filtro; com "?", o link vale pelo recorte inteiro. */
export function lerLink(hash) {
  const i = hash.indexOf("?");
  const pagina = (i < 0 ? hash : hash.slice(0, i)).replace(/^#\/?/, "");
  if (i < 0) return { pagina, filtros: {} };
  const p = new URLSearchParams(hash.slice(i + 1));
  const lista = (k) => (p.get(k) || "").split(",").filter(Boolean);
  const ano = (k) => (/^\d{4}$/.test(p.get(k)) ? Number(p.get(k)) : null);
  const semana = (k) => (/^\d{1,2}$/.test(p.get(k)) && +p.get(k) >= 1 && +p.get(k) <= 53 ? Number(p.get(k)) : null);
  const f = { agravo: "", ini: ano("ini"), fim: ano("fim"), local: "res", contagem: "confirmados", mun: listaMun(p.get("mun")),
              sexo: lista("sexo").filter((s) => SEXOS.includes(s)), faixa: lista("faixa"), ufs: lista("ufs"),
              semini: semana("semini"), semfim: semana("semfim"), reg: /^\d{5}$/.test(p.get("reg")) ? p.get("reg") : "",
              _todasEscolhida: false };
  if (/^[A-Z0-9]{2,8}$/.test(p.get("agravo"))) f.agravo = p.get("agravo");
  if (["res", "not"].includes(p.get("local"))) f.local = p.get("local");
  if (CONTAGENS.includes(p.get("contagem"))) f.contagem = p.get("contagem");
  f._todasEscolhida = f.contagem === "todas";
  return { pagina, filtros: f };
}

/** Endereço da tela com os filtros não vazios. */
export function montarLink(pagina, f) {
  const p = new URLSearchParams();
  for (const k of CHAVES) {
    const v = LISTAS.includes(k) ? [].concat(f[k] ?? []).join(",") : f[k];
    if (v === null || v === undefined || v === "") continue;
    // "todas" forçado pelo agravo (todos_casos) não é escolha: do outro lado normalizarFiltros o põe de novo
    if (k === "contagem" && v === "todas" && !f._todasEscolhida) continue;
    p.set(k, v);
  }
  const q = p.toString().replaceAll("%2C", ",");
  return `#/${pagina}${q ? `?${q}` : ""}`;
}
