/* Filtros favoritos (N24): recortes salvos com nome, guardados só neste navegador. */

import { estado, guardar } from "../nucleo/estado.js";
import { agravoAtual, areaNome, mudarFiltro, periodoTexto } from "../nucleo/filtros.js";
import { ico } from "../nucleo/icones.js";
import { lerLink, montarLink } from "../nucleo/link.js";
import { $, $$, esc } from "../nucleo/util.js";
import { fecharSuspensos, suspenso } from "./suspenso.js";

/** Favoritos do navegador, [{nome, link}]; o que estiver estragado é ignorado. Sempre relidos: outra aba pode ter mudado. */
function lerFavoritos() {
  const lista = guardar.ler("favoritos", []);
  return Array.isArray(lista) ? lista.filter((x) => typeof x?.nome === "string" && typeof x.link === "string") : [];
}

/** Os filtros atuais como link, sem a tela: o favorito abre na tela em que a pessoa estiver. */
const linkAtual = () => montarLink("", estado.f);

export function htmlFavoritos() {
  const sugestao = [agravoAtual().nome, areaNome(), periodoTexto()].join(" · ");
  return `<div class="suspenso" id="favoritos">
      <button class="btn" id="favoritos-btn" aria-haspopup="true">${ico("favorito")}Favoritos</button>
      <div class="suspenso-menu esq painel-favoritos">
        <div id="fav-lista">${htmlLista()}</div>
        <label class="rotulo" for="fav-nome">Salvar os filtros atuais com o nome</label>
        <form id="fav-form"><input id="fav-nome" maxlength="120" autocomplete="off" value="${esc(sugestao)}">
          <button class="btn" id="fav-salvar">Salvar</button></form>
        <p id="fav-aviso" role="status"></p>
        <p>Os favoritos ficam guardados só neste navegador.</p>
      </div>
    </div>`;
}

function htmlLista() {
  const itens = lerFavoritos().map(({ nome }) => `<li><button class="menu-opcao" data-abrir-fav="${esc(nome)}">${esc(nome)}</button>
    <button class="fechar" data-apagar-fav="${esc(nome)}" aria-label="Apagar o favorito ${esc(nome)}" title="Apagar">${ico("fechar")}</button></li>`);
  return itens.length ? `<ul aria-label="Filtros favoritos">${itens.join("")}</ul>` : "";
}

export function ligarFavoritos(raiz) {
  const botao = $("#favoritos-btn", raiz);
  suspenso($("#favoritos", raiz), botao);
  botao.addEventListener("click", encaixarMenu); // depois do clique que abre o menu, ligado em suspenso()
  encaixarMenu(); // o menu pode já nascer aberto
  ligarLista();
  $("#fav-form", raiz).onsubmit = (e) => { e.preventDefault(); salvar($("#fav-nome", raiz)); };
}

/** O botão muda de lugar conforme a largura da tela: puxa o menu para a esquerda o quanto faltar para caber. */
function encaixarMenu() {
  const menu = $("#favoritos .suspenso-menu"), x = $("#favoritos").getBoundingClientRect().left;
  menu.style.left = `${Math.min(0, document.documentElement.clientWidth - 12 - menu.offsetWidth - x)}px`;
}

function ligarLista() {
  $$("[data-abrir-fav]").forEach((b) => b.onclick = () => abrir(b.dataset.abrirFav));
  $$("[data-apagar-fav]").forEach((b, i) => b.onclick = () => apagar(b.dataset.apagarFav, i));
}

/** Só a lista é redesenhada: o aviso continua na página e o leitor de tela o anuncia. */
function redesenharLista() {
  $("#fav-lista").innerHTML = htmlLista();
  ligarLista();
}

function avisar(texto) { $("#fav-aviso").textContent = texto; }

function salvar(campo) {
  const nome = campo.value.trim(), lista = lerFavoritos();
  const erro = !nome ? "Escreva um nome para o favorito."
    : lista.some((x) => x.nome === nome) ? "Já existe um favorito com esse nome. Escolha outro nome ou apague o antigo." : "";
  if (erro) { avisar(erro); campo.focus(); return; }
  if (!guardar.gravar("favoritos", [...lista, { nome, link: linkAtual() }])) {
    avisar("Não foi possível salvar: o navegador não deixou guardar o favorito.");
    return;
  }
  redesenharLista();
  avisar(`Favorito “${nome}” salvo.`);
}

function apagar(nome, i) {
  if (!guardar.gravar("favoritos", lerFavoritos().filter((x) => x.nome !== nome))) {
    avisar("Não foi possível apagar: o navegador não deixou mudar os favoritos.");
    return;
  }
  redesenharLista();
  avisar(`Favorito “${nome}” apagado.`);
  const botoes = $$("[data-apagar-fav]");
  (botoes[Math.min(i, botoes.length - 1)] ?? $("#favoritos-btn")).focus(); // o botão usado sumiu
}

function abrir(nome) {
  const link = lerFavoritos().find((x) => x.nome === nome)?.link;
  if (link === undefined) {
    redesenharLista();
    avisar("Este favorito foi apagado em outra aba.");
    $("#favoritos-btn").focus();
    return;
  }
  estado.cliqueFiltro = null; // com o mesmo valor do clique, o "Desfazer" dele mudaria o favorito
  mudarFiltro(lerLink(link).filtros);
  // as regiões de aviso acabaram de ser redesenhadas ou limpas: o texto entra depois, para ser anunciado
  if (linkAtual() === link) {
    fecharSuspensos();
    $("#favoritos-btn").focus();
    setTimeout(() => { $("#anuncio").textContent = `Favorito “${nome}” aberto.`; }, 100);
  } else {
    setTimeout(() => avisar("Este favorito não abriu igual ao que foi salvo: parte dos filtros não existe mais nos dados do painel. Confira os filtros."), 100);
  }
}
