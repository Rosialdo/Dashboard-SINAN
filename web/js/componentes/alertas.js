/* Avisos amarelos/azuis abaixo dos filtros (filtro aplicado por clique, dados preliminares, semanas escolhidas, avisos do agravo). */

import { estado } from "../nucleo/estado.js";
import { agravoAtual, cliqueAtivo, desfazerClique } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { $, $$, esc } from "../nucleo/util.js";

export function htmlAlertas(tela) {
  const ag = agravoAtual(), f = estado.f, m = estado.meta;
  const avisos = [];
  const prelim = ag.preliminares.filter((a) => a >= f.ini && a <= f.fim);
  if (prelim.length) {
    const anos = prelim.length === 1 ? `de ${prelim[0]}` : `de ${prelim.slice(0, -1).join(", ")} e ${prelim.at(-1)}`;
    avisos.push(["prelim-" + prelim.join(), "", `Dados ${anos} são preliminares e podem mudar conforme os casos são investigados e encerrados.`]);
  }
  if (f.semini && tela !== "atencao") { // "Exige atenção" não usa o intervalo de semanas
    avisos.push(["semanas", "info", "Com semanas escolhidas, o total pode ser menor que o do ano inteiro, mesmo de 1 a 52: "
      + "ficam de fora os casos do fim de um ano notificados no ano seguinte e os da semana 1 notificados em dezembro. "
      + "Entenda em “Sobre os dados”."]);
  }
  const ufsArea = f.ufs.length ? f.ufs : m.ufs;
  if (ag.aviso && (!ag.aviso_so_amazonia || ufsArea.some((u) => m.amazonia_legal.includes(u)))) {
    avisos.push(["aviso-" + ag.codigo, "info", ag.aviso]);
  }
  return htmlClique() + avisos.filter(([k]) => !estado.dispensados.has(k)).map(([k, tipo, txt]) => `
    <div class="alerta ${tipo}" role="status">${ico(tipo === "info" ? "info" : "alerta")}<span>${esc(txt)}</span>
      <button class="fechar" data-dispensar="${k}" aria-label="Fechar aviso">${ico("fechar")}</button></div>`).join("");
}

/** Filtro aplicado por um clique no gráfico ou no mapa, com o botão para voltar ao recorte de antes. */
function htmlClique() {
  const c = cliqueAtivo();
  // sem clique ativo (desfeito ou mudado pela barra), o anúncio para leitor de tela não pode ficar com o texto velho
  if (!c) { const anuncio = document.getElementById("anuncio"); if (anuncio) anuncio.textContent = ""; }
  return c ? `
    <div class="alerta info filtro-clique">${ico("funil")}<span id="texto-clique">${Object.keys(c.textos).length > 1 ? "Filtros aplicados" : "Filtro aplicado"}: ${esc(c.texto)}.</span>
      <button type="button" class="btn-link" id="desfazer-clique" aria-describedby="texto-clique">Desfazer</button></div>` : "";
}

export function ligarAlertas(raiz) {
  const desfazer = $("#desfazer-clique", raiz);
  if (desfazer) desfazer.onclick = desfazerClique;
  $$("[data-dispensar]", raiz).forEach((b) => b.onclick = () => {
    estado.dispensados.add(b.dataset.dispensar);
    b.closest(".alerta").remove();
  });
}
