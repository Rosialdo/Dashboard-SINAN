/* Impressão e PDF: a página vai para o tema claro e a largura da folha antes de abrir a impressão. */

import { redesenhar, redimensionarGraficos } from "./graficos.js";

let temaAntes = null; // tema da tela enquanto a página está preparada para imprimir

/** Põe a página no jeito da impressão e espera os gráficos se redesenharem. Chamada sem await, a parte
 *  síncrona (tema, disposição e início do redesenho) já acontece na hora. */
export async function prepararImpressao() {
  if (temaAntes) return;
  const raiz = document.documentElement;
  temaAntes = raiz.dataset.theme || "light";
  raiz.dataset.theme = "light"; // só durante a impressão, sem gravar a escolha da pessoa
  raiz.classList.add("imprimindo");
  await redesenhar();
  await redimensionarGraficos();
}

/** Volta ao tema e ao tamanho de antes (depois de imprimir ou cancelar). */
export async function restaurarImpressao() {
  if (!temaAntes) return;
  const raiz = document.documentElement;
  raiz.dataset.theme = temaAntes;
  temaAntes = null;
  raiz.classList.remove("imprimindo");
  await redesenhar();
  await redimensionarGraficos();
}

/** Botão "Imprimir" e Ctrl+P: prepara tudo e só então abre a impressão. O afterprint restaura. */
export async function imprimir() {
  await prepararImpressao();
  window.print();
}
