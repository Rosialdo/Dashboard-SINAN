/* Tela "Sobre os autores": iniciativa, instituições, contato e código aberto. Os textos ficam em nucleo/autoria.js. */

import { AVISO, CODIGO_ABERTO, EMAIL, ETIQUETAS, INICIATIVA, INSTITUICOES, REPOSITORIO, SUBTITULO } from "../nucleo/autoria.js";
import { estado, PAGINAS } from "../nucleo/estado.js";
import { ico } from "../nucleo/icones.js";
import { montarLink } from "../nucleo/link.js";
import { $, $$, esc } from "../nucleo/util.js";

const icone = (nome) => ico(nome, 'aria-hidden="true"');
const EXTERNO = 'target="_blank" rel="noopener noreferrer"';

const botaoCopiar = (alvo, rotulo) =>
  `<button type="button" class="btn" data-copiar="${alvo}">${icone("copiar")}<span aria-live="polite">${rotulo}</span></button>`;

const cartaoInstituicao = (i, n) => `
  <section class="card autores-inst" aria-labelledby="autores-inst-${n}">
    <img class="autores-logo" src="/static/img/${i.logo}" alt="${esc(i.alt)}">
    <div>
      <h2 id="autores-inst-${n}">${esc(i.titulo)}</h2>
      <p>${esc(i.descricao)}</p>
      <p>${esc(i.instituicao)} • <a href="${i.link}" ${EXTERNO}>${i.link.replace("https://", "")}</a></p>
    </div>
  </section>`;

/** Copia ``texto`` e mostra o resultado no próprio botão por 2 segundos. */
function ligarCopiar(btn, texto) {
  const rotulo = $("span", btn), original = rotulo.textContent;
  let volta;
  btn.addEventListener("click", async () => {
    let aviso = "Copiado!";
    // sem HTTPS o navegador nem oferece navigator.clipboard: o erro cai no mesmo catch da permissão negada
    try { await navigator.clipboard.writeText(texto()); } catch (e) { aviso = "Não foi possível copiar"; }
    rotulo.textContent = aviso;
    clearTimeout(volta);
    volta = setTimeout(() => { rotulo.textContent = original; }, 2000);
  });
}

export function montar(raiz) {
  const p = PAGINAS["sobre-os-autores"];
  raiz.innerHTML = `
  <div class="autores">
    <header class="cabecalho">
      <div>
        <p class="migalha"><a href="${esc(montarLink("visao-geral", estado.f))}">Painel</a><span>/</span>${p.menu}</p>
        <h1>${p.titulo}</h1>
        <div class="subtitulo">${esc(SUBTITULO)}</div>
      </div>
      <div class="cabecalho-acoes">
        ${botaoCopiar("link", "Copiar link")}
        <a class="btn" href="${REPOSITORIO}" ${EXTERNO}>${icone("github")}Repositório GitHub</a>
      </div>
    </header>
    <section class="card autores-iniciativa" aria-labelledby="autores-iniciativa">
      <h2 id="autores-iniciativa">Iniciativa e Cooperação</h2>
      <p>${esc(INICIATIVA)}</p>
    </section>
    <section class="alerta autores-aviso" role="note" aria-labelledby="autores-aviso">
      ${icone("aviso")}
      <div>
        <h2 id="autores-aviso">Importante</h2>
        <p>${esc(AVISO)}</p>
      </div>
    </section>
    <div class="grade autores-2">${INSTITUICOES.map(cartaoInstituicao).join("")}</div>
    <div class="card card-corpo autores-contato">
      <div class="grade autores-2">
        <section aria-labelledby="autores-contato">
          <h2 id="autores-contato">Contato</h2>
          <div class="autores-item">
            <div class="autores-icone">${icone("email")}</div>
            <div>
              <p>E-mail para contato:</p>
              <p class="autores-email">${EMAIL}</p>
              <div class="autores-botoes">
                ${botaoCopiar("email", "Copiar e-mail")}
                <a class="btn" href="mailto:${EMAIL}">${icone("email")}Enviar mensagem</a>
              </div>
            </div>
          </div>
        </section>
        <section aria-labelledby="autores-codigo">
          <h2 id="autores-codigo">Código Aberto &amp; Comunidade</h2>
          <div class="autores-item">
            <div class="autores-icone">${icone("codigo")}</div>
            <div>
              <p>${esc(CODIGO_ABERTO)}</p>
              <ul class="autores-tags">${ETIQUETAS.map((t) => `<li class="pilula">${esc(t)}</li>`).join("")}</ul>
            </div>
          </div>
        </section>
      </div>
    </div>
  </div>`;
  const textos = { link: () => location.href, email: () => EMAIL };
  $$("[data-copiar]", raiz).forEach((b) => ligarCopiar(b, textos[b.dataset.copiar]));
}
