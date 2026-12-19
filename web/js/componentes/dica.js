/* Dica flutuante (#tooltip) dos ícones "i" e dos municípios no mapa. */

import { alvoDaDica, juntarId, tirarId } from "../nucleo/estado-dica.js";
import { $ } from "../nucleo/util.js";

export const dica = () => $("#tooltip");

// quem pede a dica de um [data-tip]: o mouse, o foco do teclado, ou ninguém depois do Esc
const s = { foco: null, mouse: null, dispensada: false };
let aberto = null, saida = null;
let noMapa = false; // dica de município visível: a do foco espera o mouse sair do mapa
let mapaDispensado = null, mapaAtual = null; // dica de município fechada com Esc: só volta em outro município

/** Mostra ``html`` perto do ponto (x, y) da tela (municípios do mapa: segue o cursor, não recebe o mouse). */
export function mostrarDica(html, x, y) {
  fechar();
  noMapa = true;
  if (html === mapaDispensado) return; // o mapa chama a cada movimento: o Esc vale até trocar de município
  mapaDispensado = null;
  mapaAtual = html; // o texto pedido, não o innerHTML (o navegador reescreve &#39; e outros)
  const tip = dica();
  tip.innerHTML = html;
  tip.style.display = "block";
  tip.style.left = Math.min(window.innerWidth - tip.offsetWidth - 8, x) + "px";
  tip.style.top = y + "px";
}

/** Esconde a dica do município; se havia uma dica pedida pelo foco, ela volta. */
export function esconderDica() {
  if (aberto) return;
  noMapa = false;
  mapaDispensado = null;
  dica().style.display = "none";
  atualizar();
}

function abrir(alvo) {
  const tip = dica();
  tip.textContent = alvo.dataset.tip;
  tip.classList.add("interativa"); // o mouse pode entrar na dica sem fechá-la
  tip.style.display = "block";
  const r = alvo.getBoundingClientRect();
  tip.style.left = Math.min(window.innerWidth - tip.offsetWidth - 8, Math.max(8, r.left - 10)) + "px";
  tip.style.top = (r.bottom + 8) + "px";
  // quem já traz o texto no aria-label não precisa dele de novo (o leitor de tela leria duas vezes)
  if (!(alvo.getAttribute("aria-label") || "").includes(alvo.dataset.tip)) {
    alvo.setAttribute("aria-describedby", juntarId(alvo.getAttribute("aria-describedby"), "tooltip"));
  }
  aberto = alvo;
}

function fechar() {
  const tip = dica();
  tip.classList.remove("interativa");
  if (!aberto) return;
  const resto = tirarId(aberto.getAttribute("aria-describedby"), "tooltip");
  if (resto) aberto.setAttribute("aria-describedby", resto); else aberto.removeAttribute("aria-describedby");
  aberto = null;
  tip.style.display = "none";
}

function atualizar() {
  if (noMapa) return; // a dica do município tem a vez enquanto o mouse está no mapa
  const alvo = alvoDaDica(s);
  if (alvo === aberto) return;
  fechar();
  if (alvo) abrir(alvo);
}

/** Novo alvo do mouse ou do foco; só um alvo novo desfaz o Esc (sair com o mouse não reabre a dica do foco). */
function trocar(campo, el) {
  if (el && el !== s[campo]) s.dispensada = false;
  s[campo] = el;
  atualizar();
}

const cancelarSaida = () => { clearTimeout(saida); saida = null; };

/** Esquece alvos e fecha a dica. O roteador chama ao trocar de tela: o elemento com foco some sem garantia de focusout. */
export function reiniciarDica() {
  cancelarSaida();
  Object.assign(s, { foco: null, mouse: null, dispensada: false });
  noMapa = false;
  mapaDispensado = null;
  fechar();
  dica().style.display = "none";
}

/** Liga as dicas dos elementos com [data-tip]. Chamado uma vez ao iniciar. */
export function ligarDicas() {
  document.addEventListener("mouseover", (e) => {
    const alvo = e.target.closest("[data-tip]");
    if (alvo) { cancelarSaida(); trocar("mouse", alvo); return; }
    if (e.target.closest("#tooltip.interativa")) { cancelarSaida(); return; }
    // espera um pouco: o mouse atravessa o vão entre o ícone e a dica
    if (s.mouse && !saida) saida = setTimeout(() => { saida = null; trocar("mouse", null); }, 150);
  });
  document.addEventListener("focusin", (e) => trocar("foco", e.target.closest?.("[data-tip]") || null));
  document.addEventListener("focusout", () => trocar("foco", null));
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    if (aberto) { s.dispensada = true; atualizar(); } else if (noMapa) { mapaDispensado = mapaAtual; dica().style.display = "none"; } // 1.4.13: a do mapa também se dispensa
  });
}
