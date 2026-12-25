// Aplica o tema salvo antes de desenhar a página (evita "piscar").
// Script comum (não módulo), carregado no <head>: roda antes do CSS pintar a tela.
// Fica num arquivo, e não embutido no index.html, para o site publicado poder proibir scripts embutidos (CSP).
try {
  // sem escolha salva, abre no claro (não segue o modo escuro do sistema)
  const t = new URLSearchParams(location.search).get("tema") || localStorage.getItem("tema");
  document.documentElement.dataset.theme = t === "dark" ? "dark" : "light";
} catch (e) {}
