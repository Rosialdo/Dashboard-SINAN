# Plano — ISSUE #45 (N24): filtros favoritos, só no navegador

**Objetivo:** salvar o recorte atual com um nome (ex.: "Dengue · Boa Vista (RR) · 2024"), abrir com um clique e
apagar, para quem acompanha os mesmos recortes não refazer os filtros toda vez.

**Ficha:** N24 em `docs/analise/2026-11-analise-e-roadmap.md`, com a decisão posterior "só no navegador, sem conta":
nenhuma rota no servidor. Vale nos modos local e publicado. Não muda regra epidemiológica.

## Decisões

- **O que é guardado:** chave `favoritos` do `localStorage`, por `guardar.ler/gravar`: lista de `{nome, link}`, na
  ordem em que foram salvos. `link` é o texto de `montarLink("", estado.f)` (N17), sem a tela.
- **Abrir** aplica os filtros na tela em que a pessoa está, por `mudarFiltro(lerLink(link).filtros)`. É o mesmo caminho da
  barra e do link recebido: valores validados, `normalizarFiltros()` aplicado e as regras do site publicado
  (sem semanas, sem dados sensíveis com município) mantidas.
- **Favorito que não abre igual** (ano, agravo ou município que não está mais nos dados): depois de abrir, o link do
  recorte da tela é comparado com o guardado. Se for diferente, o menu continua aberto com o aviso para conferir os
  filtros; senão os números de outro recorte apareceriam sob o nome do favorito.
- **Nome:** sugerido com agravo, área e período, e editável (até 120 caracteres). Vazio não salva. Nome repetido não
  salva nem substitui: a pessoa escolhe outro ou apaga o antigo.
- **Falha ao gravar:** `guardar.gravar` passa a devolver `true`/`false` (quem já o usa ignora o retorno). Sem
  armazenamento, a tela diz que não deu para salvar ou apagar, e a lista fica como estava.
- **Conteúdo malformado** no navegador: o que não for lista de `{nome, link}` com textos é ignorado. Nome sempre com
  `esc()`.
- **Duas abas:** a lista é relida antes de cada gravação, e abrir e apagar usam o nome, não a posição.
- **Apagar** não pede confirmação: refazer é abrir o recorte e salvar.
- **Tela:** botão "Favoritos" na barra de filtros, com o menu `suspenso` que já existe. Lista (abrir e apagar) em
  cima, formulário de salvar embaixo. O botão muda de lugar conforme a largura, então o menu é puxado para a esquerda
  ao abrir, o quanto faltar para caber na tela.
- **Teclado e leitor de tela:** salvar e apagar redesenham só a lista; o aviso é uma região `role="status"` que não é
  redesenhada. Ao salvar, o foco fica onde está; ao apagar, vai para o botão de apagar vizinho ou, sem favoritos, para
  "Favoritos"; ao abrir, o menu fecha, o foco vai para "Favoritos" e `#anuncio` diz o que foi aberto.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `web/js/componentes/favoritos.js` | novo: `htmlFavoritos()` e `ligarFavoritos(raiz)` |
| `web/js/componentes/filtros.js` | `import`, uma linha em `htmlFiltros()` e uma no fim de `ligarFiltros()` |
| `web/js/nucleo/estado.js` | `guardar.gravar` devolve se gravou |
| `web/js/nucleo/icones.js` | ícone `favorito` |
| `web/css/componentes/filtros.css` | painel dos favoritos |
| `web/js/paginas/sobre.js`, `README.md` | aviso de privacidade e lista de filtros citam os favoritos |
| `tests/test_favoritos_navegador.py` | novo |

## Tarefas (teste primeiro, falha, implementa, passa, `uv run pytest` + `uv run ruff check .`, commit)

1. **Favoritos na barra.** `tests/test_favoritos_navegador.py`, no navegador de verdade, com as fixtures de
   `tests/test_primeira_tela.py`:
   - salvar, recarregar a página, mudar o filtro e abrir: o endereço volta ao recorte salvo, na mesma tela, com o menu
     fechado e o foco em "Favoritos";
   - apagar: some da lista e do navegador, e o foco vai para o vizinho e depois para "Favoritos";
   - nome vazio e nome repetido não salvam e avisam;
   - gravação que falha não diz "salvo" nem mostra o favorito;
   - conteúdo malformado e nome com HTML não quebram a tela nem viram elemento;
   - favorito com ano que não existe mais abre com o aviso;
   - no celular o menu cabe na largura da tela;
   - no site publicado, abrir um favorito com município mantém os dados sensíveis escondidos.
2. **Textos.** "Sobre os dados" (privacidade, site publicado) e README.
3. **Conferência** na tela: claro, escuro, 390 px, site publicado.

## Riscos

- Limpar os dados do navegador apaga os favoritos, e outra pessoa no mesmo computador os vê. O menu diz que ficam
  guardados só neste navegador.
- Um botão a mais na linha dos campos quebraria a barra em duas linhas e empurraria a curva semanal. Por isso, a partir
  de 1160 px de largura, "Favoritos" fica no canto direito da linha dos rótulos, que era vazio. Abaixo disso é um botão
  comum ao lado de "Mais filtros".
- A ISSUE #44 mexe na mesma barra em paralelo: aqui `filtros.js` só recebe três linhas, fora dos trechos dela.

## Fora do escopo

- Conta, rota no servidor, favoritos em mais de um computador.
- Pastas, ordenação, renomear, exportar e importar favoritos.
- Guardar a tela, a medida do mapa ou a ordenação das tabelas junto com os filtros.
