# Plano — ISSUE #44 (N30): data de cada ano e "Limpar todos os filtros"

**Objetivo:** mostrar no rodapé a data do arquivo do DATASUS de cada ano usado e oferecer um botão que
volta todos os filtros ao padrão, para saber se o ano está atualizado e desfazer recortes rapidamente.

**Ficha:** N30 em `docs/analise/2026-11-analise-e-roadmap.md`. Modo: local e publicado. Não muda regra
epidemiológica.

## Decisões

- **Formato da data.** `data_ftp` tem dois formatos no inventário: mês-dia-ano com hora na listagem do FTP
  (`05-12-26 03:32PM` é 12 de maio) e dia-mês-ano no SRAG (`23-11-2026`). `processar.data_dos_arquivos()` já
  trata os dois; a leitura de um item sai dela para `processar.data_do_arquivo(item) -> date | None`, usada
  também por `/api/meta`. A interface recebe a data pronta (`AAAA-MM-DD`), nunca o texto do FTP.
- **API:** cada agravo de `/api/meta` ganha `datas`, `{ano: "AAAA-MM-DD"}`, só com os anos que têm data.
- **Rodapé:** nas telas com filtros, uma linha própria com os anos do período escolhido que existem para o
  agravo: "Data do arquivo do DATASUS de cada ano (Dengue): 2023 – 17/03/2026; 2024 – 27/02/2026". Ano sem
  data aparece como "não informada", para não parecer que ficou de fora. "Dados baixados em" continua: é outra
  data. Sai também na impressão. "Exige atenção" fica sem a linha: avalia a última semana de todos os agravos,
  e as datas do agravo e do período da barra dariam a entender que o alerta vem daqueles arquivos. "Sobre os
  dados" e "Atualizar dados" não têm período escolhido e também ficam sem ela.
- **Padrão num lugar só:** `filtrosPadrao()` em `nucleo/estado.js` devolve o objeto inicial (listas novas a
  cada chamada), usado para abrir o painel e para limpar. `normalizarFiltros()` completa agravo e anos, como
  na primeira abertura.
- **Botão "Limpar todos os filtros"** na barra, sempre visível (no celular, dentro do painel de filtros).
  Chama `limparFiltros()` (`nucleo/filtros.js`), que usa `mudarFiltro(filtrosPadrao())`: altera o mesmo
  objeto `estado.f`, zera `_todasEscolhida`, grava e atualiza o endereço. O aviso do clique no gráfico
  (`estado.cliqueFiltro`) é esquecido. "Limpar estes filtros", dentro de "Mais filtros", continua parcial.
- **Teclado e leitor de tela:** como o botão não some, o foco volta para ele depois do redesenho (o roteador
  já faz isso pelo `id`), e a região `#anuncio` diz "Todos os filtros voltaram ao padrão."

## Arquivos

| Arquivo | Mudança |
|---|---|
| `sinan/processar.py` | `data_do_arquivo(item)`, extraída de `data_dos_arquivos()` |
| `sinan/api/rotas/meta.py` | campo `datas` |
| `web/js/nucleo/estado.js`, `web/js/nucleo/filtros.js` | `filtrosPadrao()`, `limparFiltros()` |
| `web/js/componentes/filtros.js` | botão e ligação |
| `web/js/componentes/cabecalho.js`, `web/js/roteador.js`, `web/css/componentes/blocos.css` | linha das datas |
| `web/css/componentes/filtros.css` | o botão divide a linha com os municípios escolhidos |
| `web/js/paginas/sobre.js`, `README.md` | uma frase cada |
| `tests/test_api.py`, `tests/test_publicacao.py`, `tests/test_primeira_tela.py` | testes |

## Tarefas (TDD: teste primeiro, falha, implementa, passa, `uv run pytest` + `uv run ruff check .`, commit)

1. **Plano** — este arquivo. Commit.
2. **API** — `/api/meta` traz `datas` nos dois formatos e omite o ano sem data; o site publicado também. Commit.
3. **Rodapé** — no navegador: só os anos do período, data em dia/mês/ano, "não informada" sem data, sem a
   linha em "Exige atenção" e em "Sobre os dados", sem rolagem lateral no celular. Commit.
4. **Limpar todos os filtros** — no navegador: depois de mudar todos os filtros e limpar, `estado.f`, o
   endereço e o que fica guardado são iguais aos da primeira abertura; foco no botão; anúncio; aviso do clique
   no gráfico some; vale depois de recarregar. Commit.
5. **Documentação e verificação** — "Sobre os dados" e README; suíte completa, lint e telas de verdade
   (claro, escuro, 390 px, modo publicado).

## Riscos

- Um botão a mais na barra pode criar outra linha e empurrar a curva no notebook: coberto pelos testes de
  primeira tela (`test_curva_aparece_na_primeira_tela`).
- Período longo deixa a linha do rodapé comprida: ela quebra e não gera rolagem lateral.
- A ISSUE #45 mexe na mesma barra: a mudança aqui fica só depois dos botões de município.

## Fora do escopo

- Conferir na internet se há arquivo mais novo (já existe em "Atualizar dados").
- Voltar preferências que não são filtros: tema, medida do mapa, visão por regional.
- Data dos arquivos usados em "Exige atenção" (o ano mais recente de cada agravo).
- Datas dos anos anteriores ao período, usados só na faixa histórica.
