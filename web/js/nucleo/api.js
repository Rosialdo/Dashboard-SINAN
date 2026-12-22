/* Conversa com o servidor local (pasta sinan/api no Python). */

import { nomeDoAnexo } from "./arquivo.js";

/** GET (ou outro método via ``opcoes``). Erros viram exceção com a mensagem do servidor. */
export async function api(caminho, opcoes) {
  const r = await fetch(caminho, opcoes);
  const dados = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(dados.erro || `Erro ${r.status}`);
  return dados;
}

/** POST com corpo JSON (o servidor só aceita POST em JSON, por segurança). */
export const postJSON = (caminho, corpo = {}) => api(caminho, {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo),
});

/** Botões de exportar: todos ficam travados enquanto um arquivo é preparado. */
export const CONTROLES_EXPORTAR = "#exportar-btn, [data-exportar], #exp-mun, #tab-exportar";
let ocupado = false;

/** Baixa um arquivo da API (Excel/CSV) mostrando "Preparando o arquivo..." em ``botao``.
 *  Erros aparecem na área ``.aviso-exportar``, junto aos botões. */
export async function baixar(caminho, botao) {
  if (ocupado) return; // clique repetido enquanto prepara
  ocupado = true;
  const aviso = document.querySelector(".aviso-exportar");
  if (aviso) aviso.textContent = "";
  const controles = new Set([...document.querySelectorAll(CONTROLES_EXPORTAR), botao]);
  const original = botao.innerHTML;
  controles.forEach((c) => { c.disabled = true; c.setAttribute("aria-busy", "true"); });
  botao.innerHTML = '<span aria-live="polite">Preparando o arquivo...</span>';
  try {
    const r = await fetch(caminho).catch(() => { throw new Error("Não foi possível conectar ao servidor."); });
    if (!r.ok) {
      const { erro } = await r.json().catch(() => ({}));
      throw new Error(erro ? `Não foi possível preparar o arquivo: ${erro}` : "O servidor encontrou um erro ao preparar a exportação.");
    }
    // a conexão pode cair depois dos cabeçalhos: a leitura do corpo falha com mensagem do navegador, em inglês
    const corpo = await r.blob().catch(() => { throw new Error("A conexão caiu enquanto o arquivo era baixado. Tente de novo."); });
    const url = URL.createObjectURL(corpo);
    const a = document.createElement("a");
    a.href = url;
    a.download = nomeDoAnexo(r.headers.get("Content-Disposition"), "exportacao");
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (e) {
    if (aviso) aviso.textContent = e.message;
  } finally {
    botao.innerHTML = original;
    controles.forEach((c) => { c.disabled = false; c.removeAttribute("aria-busy"); });
    ocupado = false;
  }
}
