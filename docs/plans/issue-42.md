# N21 (ISSUE #42): clicar no gráfico para filtrar. Plano de implementação

> **Para quem executar:** SUB-SKILL OBRIGATÓRIA: superpowers:executing-plans. Os passos usam checkbox (`- [ ]`).

**Objetivo:** clicar numa barra de faixa etária (pirâmide do perfil), numa barra de ano (visão geral) ou num
município (mapa) aplica esse filtro em todo o painel e mostra um aviso "Filtro aplicado: ..." com o botão
**Desfazer**. Funciona também pelo teclado e com leitor de tela.

**Arquitetura:** só interface (`web/`), sem rota nova e sem mudar o servidor. O clique usa os filtros que já existem
(`mudarFiltro` em `nucleo/filtros.js`), então o endereço (link), a barra de filtros e a regra do site publicado
(`Contexto.restrito`, aplicada pelo servidor quando há município) continuam valendo sem nenhum caminho novo.
O acesso pelo teclado reaproveita a tabela "Ver em tabela" de cada gráfico (PR #98): o nome de cada linha vira um
botão que aplica o mesmo filtro do clique na barra.

**Tecnologias:** JS nativo em módulos, Plotly (evento `plotly_click`), pytest com Playwright e o Chrome instalado
(padrão de `tests/test_acessibilidade_navegador.py`).

**Spec:** ficha N21 de `docs/analise/2026-11-analise-e-roadmap.md` (§4.4) e a ISSUE #42.

## Regras gerais

- Só categorias que já são filtros do painel (`sinan/api/filtros.py::contexto`: período `ini`/`fim`, `ufs`, `mun`,
  `sexo`, `faixa`, `local`, `contagem`).
- Textos em português simples. Nada de `onclick="..."` no HTML (CSP do site publicado).
- Não mudar a estrutura dos filtros (as issues #40 e #41 mexem em `nucleo/filtros.js` e `componentes/filtros.js`
  em paralelo): as funções novas entram **no fim** de `nucleo/filtros.js`, sem reformatar o resto, e
  `componentes/filtros.js` não é tocado.
- Antes de cada commit: `uv run pytest` e `uv run ruff check .`.

## Decisões

| Gráfico | Clique aplica | Texto do aviso |
|---|---|---|
| Pirâmide etária (perfil) | `faixa: [faixa clicada]` (o sexo da barra não entra: a ficha fala em faixa etária, e a pirâmide filtrada continua mostrando os dois sexos) | `faixa etária de 20-39 anos` |
| Casos por ano (visão geral) | `ini = fim = ano clicado`; com um ano só no período, o gráfico não filtra | `ano 2023` |
| Mapa | o botão "Filtrar este município" do painel lateral, que já existia, passa a usar o mesmo caminho e ganha aviso e Desfazer | `município de Boa Vista` |

- **Desfazer** devolve só os campos que o clique mudou, com os valores de antes.
- O aviso aparece enquanto o filtro do clique continua igual. Se a pessoa mudar esse filtro pela barra, o aviso some
  e o clique é esquecido (não volta se ela escolher o mesmo valor depois).
- Clique que não muda nada (o filtro já é aquele) não cria aviso.
- Teclado: na tabela "Ver em tabela", o nome da linha é um `<button>` (o nome dele é o da linha, "2023", porque é o cabeçalho lido em cada célula) com a descrição "Filtra o painel por Ano" em `aria-describedby`.
  Depois de filtrar pelo botão, o foco vai para o **Desfazer**. Depois de desfazer, o foco vai para `#pagina`
  (o mesmo destino do link "Pular para o conteúdo").
- A dica do Plotly ganha a linha "Clique para filtrar"; o cursor vira a mãozinha nos gráficos que filtram.
- Celular (`(hover: none)`): o primeiro toque mostra a dica e só um segundo toque na mesma barra, em até 5 segundos, filtra; depois disso o toque volta a ser o primeiro. Caso aceito: tocar em outro lugar e voltar à mesma barra dentro dos 5 segundos filtra sem mostrar o valor de novo (o Desfazer fica à mão).
- Leitor de tela: o aviso nasce com a tela redesenhada e não é região viva. Nos cliques com mouse ou toque, o texto do aviso vai para `#anuncio` (região `role="status"` escondida em `index.html`, fora de `#pagina`), que já existe antes. Pelo teclado, nada é anunciado além do foco no Desfazer.
- Com o filtro por semanas (#41), clicar num ano troca só `ini/fim`: as semanas escolhidas ficam, e o Desfazer também não mexe nelas.

## Fora do escopo

- **Clicar numa semana** da curva semanal: dependia da ISSUE #41 (filtro por semanas), já incorporada à `develop`. Fica como continuação desta PR.
- **Raça/cor** e os demais quadros do perfil (evolução, critério, hospitalização...): não são filtros do painel
  hoje, e a issue proíbe criar filtro novo no servidor.
- **Mês de início dos sintomas**: não é filtro (o período é por ano).
- Clicar direto na forma do município no mapa continua só mostrando o município no painel lateral (decisão do
  PR #98 e do uso atual); o filtro vem do botão do painel, que também é alcançado pelo teclado pela lista
  "Ver detalhes do município".

## Riscos

- `plot()` é chamado de novo ao trocar o tema: o ouvinte do clique não pode ser registrado duas vezes.
- Conflito de merge com #40/#41 em `nucleo/filtros.js`: mitigado por só acrescentar no fim do arquivo e uma linha
  de `import`.
- Foco perdido depois do redesenho da tela: tratado acima e conferido no teste de navegador.

## Review Focus

1. Clique numa barra quando o filtro já é aquele: nada muda e não aparece aviso
   (`test_clique_sem_mudanca_nao_cria_aviso`; a comparação vale para listas como `faixa: ["20-39"]`).
2. Mudar pela barra o filtro aplicado pelo clique: o aviso some (`test_mudar_pela_barra_esconde_o_aviso`).
3. Trocar o tema com o gráfico na tela: os botões da tabela continuam filtrando (ouvinte delegado na caixa
   `<details>`, ligado uma vez; `test_botao_da_tabela_filtra_depois_de_trocar_o_tema`) e o `plotly_click` é ligado
   uma vez por elemento (marca `el._clique`).
4. O eixo do gráfico por ano é de texto (`"2023"`): o filtro converte para número antes de `mudarFiltro`, senão
   `normalizarFiltros` voltaria ao período padrão sem avisar. Com um ano só no período, o gráfico não filtra
   (`test_ano_com_um_ano_so_no_periodo_nao_filtra`). A amostra de teste só tem 2006: `test_clique_no_ano_filtra_o_periodo_com_ano_numero`
   acrescenta um 2007 na lista do agravo, no navegador, para ter dois anos no período.
5. Foco: filtrar por um botão (tabela do gráfico ou "Filtrar este município") leva o foco ao Desfazer, porque o
   botão some no redesenho (`test_filtrar_pela_tabela_do_grafico_com_teclado`,
   `test_filtrar_municipio_pelo_mapa_mostra_aviso`). A faixa `<1` vai para o endereço como `%3C1`.
6. Site publicado com município pelo mapa: o servidor recebe `mun` como sempre e aplica `restrito` (sem mudança
   no servidor; o caminho é o mesmo `mudarFiltro`).

---

### Task 1: filtro pelo clique, aviso e Desfazer

**Arquivos:** modificar `web/js/nucleo/estado.js` (campo `cliqueFiltro: null`), `web/js/nucleo/filtros.js` (fim do
arquivo), `web/js/componentes/alertas.js`, `web/js/componentes/graficos.js`, `web/js/paginas/perfil.js`,
`web/js/paginas/visao.js`, `web/js/paginas/mapa.js`, `web/css/componentes/graficos.css`,
`web/css/componentes/alertas.css`. Testes em `tests/test_acessibilidade_navegador.py` (navegador) e
`tests/test_interface.py` (texto).

**Interfaces (produz):**
- `filtrarPeloGrafico(mudancas: object, texto: string) -> boolean` em `nucleo/filtros.js`: guarda
  `estado.cliqueFiltro = { texto, antes, depois }` e chama `mudarFiltro`; devolve `false` sem mudar nada se os
  valores já são esses.
- `cliqueAtivo() -> object|null` em `nucleo/filtros.js`: o clique guardado enquanto `estado.f` ainda tem os valores
  `depois`; senão esquece o clique e devolve `null`.
- `desfazerClique()` em `nucleo/filtros.js`: aplica `antes` e esquece o clique.
- `plot(el, traces, layout, tabela)` aceita `tabela.filtrar?: (categoria) => void`: liga `plotly_click` (uma vez por
  elemento) e põe um `<button class="botao-filtro" data-filtro="k">` no nome de cada linha da tabela.
- No aviso: `<button class="btn-link" id="desfazer-clique">Desfazer</button>`.

- [ ] **Passo 1: testes que falham.** Em `tests/test_acessibilidade_navegador.py`:
  - `test_clique_na_piramide_filtra_e_desfaz`: no perfil, clicar na barra feminina da primeira faixa com casos;
    o endereço passa a ter `faixa=<faixa>`, aparece `#desfazer-clique` com o texto do aviso contendo
    "Faixa etária"; clicar em Desfazer tira `faixa=` do endereço e o aviso some.
  - `test_filtrar_pela_tabela_do_grafico_com_teclado`: abrir "Ver em tabela" da pirâmide, focar o primeiro
    `.botao-filtro` e apertar Enter; o endereço tem a faixa e o foco está em `#desfazer-clique`; Espaço nele desfaz e
    o foco vai para `#pagina`.
  - `test_mudar_pela_barra_esconde_o_aviso`: depois de filtrar pela pirâmide, tirar a faixa pela barra
    ("Mais filtros" → chip da faixa); o aviso some.
  - `test_filtrar_municipio_pelo_mapa_mostra_aviso`: no mapa, escolher um município em `#sel-mun` e clicar em
    "Filtrar este município"; endereço com `mun=` e aviso com "Município:".
  Em `tests/test_interface.py`, `test_clique_filtra_so_categorias_que_sao_filtros`: `perfil.js` e `visao.js` passam
  `filtrar:` ao `plot`, `perfil.js` não liga clique no quadro de raça (o `barrasHtml` continua sem botão) e
  `graficos.js` registra `plotly_click` protegido por uma marca no elemento.
- [ ] **Passo 2:** `uv run pytest tests/test_acessibilidade_navegador.py tests/test_interface.py -q` falha nos testes novos.
- [ ] **Passo 3:** implementar as interfaces acima e as chamadas nas três telas.
- [ ] **Passo 4:** os testes passam; `uv run pytest` e `uv run ruff check .` inteiros passam.
- [ ] **Passo 5:** conferir na tela de verdade (servidor na porta 8603 com os dados reais só para leitura, captura com
  o Chrome sem janela) e commitar por assunto.

### Task 2: documentação

- [ ] Nenhuma regra epidemiológica muda, então a tela "Sobre os dados" fica como está. Registrar na ficha N21 do
  roadmap (`docs/analise/2026-11-analise-e-roadmap.md`) o que ficou para depois (semanas, raça/cor) e commitar.
