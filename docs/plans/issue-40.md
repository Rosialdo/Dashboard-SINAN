# N18 (ISSUE #40): vários municípios e regionais de saúde. Plano de implementação

> **Para quem executar:** SUB-SKILL OBRIGATÓRIA: superpowers:executing-plans. Os passos usam checkbox (`- [ ]`).

**Objetivo:** quem coordena uma regional de saúde escolhe a sua regional (ou vários municípios) nos filtros e vê só esses municípios nos números, no mapa e na tabela, com o recorte no link da página.

**Arquitetura:** uma tabela nova de referência, `referencia/regionais_saude.csv` (município → regional), entra na tabela `mun` do DuckDB por `LEFT JOIN` quando o banco de referência é criado. O servidor ganha o parâmetro `reg` (lista de códigos de regional) no **fim** de `filtros.contexto()`, que vira uma lista de municípios dentro de `Filtro.municipios` (o `Filtro` não muda de forma). Assim `Contexto.restrito`, o mapa, a tabela, a exportação e a população seguem as regras que já existem para município. Na interface, `f.mun` passa de texto a lista e surge `f.reg`.

**Tecnologias:** FastAPI, DuckDB, JS nativo em módulos (sem build), pytest (API e testes de função no node).

**Spec:** ficha N18 de `docs/analise/2026-11-analise-e-roadmap.md` (§4.5) e ISSUE #40.

**Branch:** `feature/issue-40-regionais-saude`, a partir da `develop`.

## Fonte das regionais: por que um CSV novo

O pedido era reaproveitar `referencia/tabnet/regsaude_munic2012.cnv`. Ele não serve sozinho:

- `regsaude_munic2012.cnv` só tem o **Espírito Santo** (78 municípios) e é de **2012** (o estado reorganizou as regiões depois disso);
- os demais `.cnv` de região de saúde (`<uf>_regsaud.cnv`) existem só para **RJ, RN, RO, RR, RS, SC e SE**. Ficariam de fora 19 UFs, inclusive PR e SP, que são as UFs da amostra dos testes.

Fonte escolhida: a **Base Territorial do DATASUS** (`ftp.datasus.gov.br/territorio/tabelas/<ano>/`, arquivo `rl_municip_regsaud.csv` + `tb_regsaud.csv`), do Ministério da Saúde, de acesso público, a mesma origem dos `.cnv` do TabNet. A versão de junho de 2026 tem **5.572 municípios em 466 regionais**, todos os municípios de `referencia/municipios.csv` com regional. Os nomes ficam como o DATASUS publica (ex.: "Centro Norte - RR").

O CSV gerado fica versionado em `referencia/` (o painel continua funcionando sem internet). A geração entra em `scripts/gerar_referencias.py` como etapa `regionais`, no mesmo padrão das outras referências.

## Regras gerais

- Textos da tela em português simples: **"Regional de saúde"**, nunca "CIR" nem "região de saúde (CIR)".
- Modo local continua igual para quem não escolhe regional; nada de internet em tempo de uso.
- Modo publicado: com município(s) **ou** regional, `Contexto.restrito` vale (variáveis sensíveis somem). Como a regional vira `Filtro.municipios`, isso sai de graça, mas é testado.
- Valores do usuário só como parâmetro `?` no SQL. Código de regional fora da tabela → `ErroUsuario` (400).
- Edições aditivas em `filtros.py`, `config.py` e nos dois `filtros.js` (a ISSUE #41 mexe nos mesmos arquivos): parâmetro novo no fim de `contexto()`, constante nova no fim do bloco de caminhos.
- Antes de cada commit: `uv run pytest` e `uv run ruff check .`.

## Semântica do filtro

- `reg` vazio: igual a hoje.
- `reg` com códigos: municípios = os das regionais. Com `mun` também: só os municípios de `mun` que estão nessas regionais (interseção, como UF + município). Interseção vazia → `ErroUsuario`, nunca "todos os municípios".
- Na tela, a regional é uma escolha só (`<select>`); vários municípios entram um a um pela lista "Município" e saem pelo botão de cada um. O servidor aceita várias regionais (o link pode trazer `reg=14001,14002`).

## Pontos de revisão (o que os testes automáticos não pegam)

1. Filtro guardado no navegador com `mun` antigo em texto (`"140010"`) precisa virar `["140010"]` sem quebrar a tela.
2. Link antigo `#/mapa?mun=140010` continua abrindo o município.
3. Trocar a UF limpa município e regional (regional de outra UF não faz sentido).
4. Mapa com vários municípios ou regional: desenha só esses municípios e permite clicar em cada um; com um município só, comporta-se como hoje.
5. Painel publicado com regional escolhida: os quadros (KPIs) já reservam espaço sem óbitos (`kpis.js` `privado`).

---

### Tarefa 1: tabela de regionais em `referencia/`

**Arquivos:** modificar `scripts/gerar_referencias.py` (etapa `regionais`), criar `referencia/regionais_saude.csv`.

- [ ] `gerar_regionais()`: baixa o zip mais recente de `/territorio/tabelas/<maior ano>/`, junta `rl_municip_regsaud.csv` (`;`, `CO_MUNICIP;CO_REGSAUD`) com `tb_regsaud.csv` (`CO_REGSAUD,…,DS_NOME`) e grava `cod6,regional_cod,regional`, ordenado por `cod6`. Etapa `regionais` só roda se pedida ou no padrão (junto com as outras).
- [ ] Rodar `uv run python scripts/gerar_referencias.py regionais`; conferir 5.572 linhas e Boa Vista (140010) em "Centro Norte - RR".
- [ ] Commit.

### Tarefa 2: regional na tabela `mun` e em `/api/meta`

**Arquivos:** `sinan/config.py` (`ARQ_REGIONAIS`), `sinan/consultas.py` (`_conexao_base`, `municipios_da_uf`), `sinan/api/rotas/meta.py`, `tests/test_api.py`.

**Produz:** `municipios_da_uf()` devolve também `regional_cod` e `regional`. `/api/meta` devolve `municipios[].regional_cod` e `regionais: [{codigo, nome, uf}]` (só das UFs disponíveis, ordenado por nome).

- [ ] Teste `test_meta_traz_regionais`: todo município da amostra tem `regional_cod` de 5 dígitos que existe em `regionais`; as UFs de `regionais` são PR e SP.
- [ ] Ver falhar, implementar (`LEFT JOIN` em `CREATE TABLE mun`), ver passar, commit.

### Tarefa 3: parâmetro `reg` no servidor

**Arquivos:** `sinan/api/filtros.py` (`contexto(..., reg: str = "")` no fim), `tests/test_api.py`, `tests/test_publicacao.py`.

- [ ] Testes:
  - `test_regional_filtra_os_municipios`: `/api/mapa?agravo=ACBI&reg=<cod>` só traz municípios dessa regional e todos eles; notificações = soma das de `mun=<lista dos municípios da regional>`.
  - `test_regional_com_municipio_e_intersecao` e `test_regional_sem_municipio_em_comum_da_erro` (400 com `erro`).
  - `test_regional_desconhecida_da_erro` (`reg=99999` → 400).
  - `test_varios_municipios` (`mun=a,b`: tabela só com a e b).
  - publicado: `test_publico_regional_esconde_variaveis_sensiveis` (perfil sem evolução, variável sensível sem valores, mapa sem óbitos) com `reg=`.
- [ ] Ver falhar, implementar com `cq._q("SELECT cod6 FROM mun WHERE regional_cod IN (?,…)")`, ver passar, commit.

### Tarefa 4: regional na tabela e na exportação por município

**Arquivos:** `sinan/api/rotas/registros.py` (coluna "Regional de saúde"), `web/js/paginas/mapa.js` (coluna da tabela), `tests/test_api.py`.

- [ ] Teste: CSV `formato=municipios` tem a coluna "Regional de saúde" e o valor bate com `/api/mapa`.
- [ ] Coluna "Regional de saúde" na tabela do mapa (ordenável, some no celular como as outras). Commit.

### Tarefa 5: interface (filtros, link, mapa)

**Arquivos:** `web/js/nucleo/estado.js`, `web/js/nucleo/filtros.js`, `web/js/nucleo/link.js`, `web/js/componentes/filtros.js`, `web/js/componentes/kpis.js`, `web/js/paginas/mapa.js`, `web/js/paginas/visao.js`, `web/css/componentes/filtros.css`, `tests/test_link_js.py`, `tests/test_interface.py`.

**Produz (nucleo/filtros.js):** `recorteMunicipal() -> boolean` (há município ou regional), `municipioUnico() -> string|null` (o único município escolhido, sem regional).

- [ ] `link.js`: `mun` e `reg` entram em `LISTAS`/`CHAVES`; só aceitam dígitos. Testes no node: ida e volta com `mun: ["140010","140005"], reg: ["14001"]`; link antigo `mun=140010` vira `["140010"]`; `mun=abc` é descartado.
- [ ] `estado.js`: padrão `mun: [], reg: []`. `normalizarFiltros`: texto antigo vira lista; tira município/regional fora das UFs; tira município fora da regional.
- [ ] `query()` manda `mun` e `reg` em lista; `areaNome()`: regional → "Centro Norte - RR"; vários municípios → "3 municípios"; um → como hoje.
- [ ] Filtros: `<select id="f-reg">` "Regional de saúde" (só aparece se a área tem regionais); `<select id="f-mun">` lista os municípios da área (e da regional), primeira opção "Todos" ou "Adicionar município"; escolhidos aparecem como botões `data-tirar-mun` com o nome e rótulo "Tirar <município>". Trocar UF limpa os dois.
- [ ] `kpis.js` e `mapa.js`/`visao.js` trocam `f.mun` por `recorteMunicipal()`/`municipioUnico()`. Mapa com recorte desenha só os municípios da resposta.
- [ ] Abrir a tela de verdade (servidor na porta 8601 com os dados de RR, só leitura) e capturar: regional escolhida, dois municípios escolhidos. Commit.

## Fora do escopo

- Tabela somando os números **por regional** (uma linha por regional) e mapa colorido por regional: ficam para uma ficha própria.
- Macrorregiões de saúde.
- Escolher várias regionais pela tela (o servidor e o link já aceitam).

## Riscos

- `/api/meta` cresce um pouco (5 caracteres por município e a lista de regionais); no Brasil todo são ~30 KB a mais antes da compressão.
- Conflito textual com a ISSUE #41 em `contexto()` e nos dois `filtros.js`: mudanças mantidas pequenas e no fim das listas.
- A base territorial muda de nome a cada edição (`06-base_territorial_jun26.zip`); o script pega o arquivo mais recente da pasta do ano mais recente.
