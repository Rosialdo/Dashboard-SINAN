# N18 (ISSUE #40): vários municípios e regionais de saúde. Plano de implementação

> **Para quem executar:** SUB-SKILL OBRIGATÓRIA: superpowers:executing-plans. Os passos usam checkbox (`- [ ]`).

**Objetivo:** quem coordena uma regional de saúde escolhe a sua regional (ou vários municípios) nos filtros e vê só esses municípios nos números, no mapa e na tabela, com o recorte no link da página.

**Arquitetura:** uma tabela nova de referência, `referencia/regionais_saude.csv` (município → regional), entra na tabela `mun` do DuckDB por `LEFT JOIN` quando o banco de referência é criado, e o `/api/meta` passa a dizer a regional de cada município. A **tela** transforma a regional escolhida na lista de municípios dela e manda só `mun=a,b,c` ao servidor, que já aceita lista. Assim `filtros.contexto()` e o `Filtro` não mudam (nada de conflito com a ISSUE #41 ali), e `Contexto.restrito`, o mapa, a tabela, a exportação e a população seguem as regras que já existem para município. Na interface, `f.mun` passa de texto a lista e surge `f.reg` (código de uma regional), que vai para o link.

**Tecnologias:** FastAPI, DuckDB, JS nativo em módulos (sem build), pytest (API e testes de função no node).

**Spec:** ficha N18 de `docs/analise/2026-11-analise-e-roadmap.md` (§4.5) e ISSUE #40.

**Branch:** `feature/issue-40-regionais-saude`, a partir da `develop`.

## Fonte das regionais: por que um CSV novo

O pedido era reaproveitar `referencia/tabnet/regsaude_munic2012.cnv`. Ele não serve sozinho:

- `regsaude_munic2012.cnv` só tem o **Espírito Santo** (78 municípios) e é de **2012** (o estado reorganizou as regiões depois disso);
- os demais `.cnv` de região de saúde (`<uf>_regsaud.cnv`) existem só para **RJ, RN, RO, RR, RS, SC e SE**. Ficariam de fora 19 UFs, inclusive PR e SP, que são as UFs da amostra dos testes.

Fonte escolhida: a **Base Territorial do DATASUS** (`ftp.datasus.gov.br/territorio/tabelas/<ano>/`, arquivo `rl_municip_regsaud.csv` + `tb_regsaud.csv`), do Ministério da Saúde, de acesso público, a mesma origem dos `.cnv` do TabNet. A versão de junho de 2026 tem 5.572 linhas (466 regionais cadastradas, 439 com município); todos os 5.571 municípios de `referencia/municipios.csv` têm regional. A linha a mais é o código `530000` do DF, que não existe em `municipios.csv` e some no `LEFT JOIN`. A divisão é a **atual**, aplicada a todos os anos (a tela "Sobre os dados" avisa). Os nomes ficam como o DATASUS publica (ex.: "Centro Norte - RR"), só com os espaços repetidos juntados.

O CSV gerado fica versionado em `referencia/` (o painel continua funcionando sem internet). A geração entra em `scripts/gerar_referencias.py` como etapa `regionais`, no mesmo padrão das outras referências.

## Regras gerais

- Textos da tela em português simples: **"Regional de saúde"**, nunca "CIR" nem "região de saúde (CIR)".
- Modo local continua igual para quem não escolhe regional; nada de internet em tempo de uso.
- Modo publicado: com município(s) **ou** regional, `Contexto.restrito` vale (variáveis sensíveis, curva semanal, canal e casos por mês somem). Há regionais com um município só (DF), então a regional **não** pode ter regra mais frouxa que o município. Como a regional chega ao servidor como lista de municípios, isso sai de graça, mas é testado com vários municípios.
- Edições aditivas em `config.py` e nos dois `filtros.js` (a ISSUE #41 mexe nos mesmos arquivos): chave nova no fim das listas, constante nova no fim do bloco de caminhos. `sinan/api/filtros.py` não muda.
- Antes de cada commit: `uv run pytest` e `uv run ruff check .`.

## Semântica do filtro

- Regional **ou** municípios, nunca os dois: escolher um município troca a regional por ele (somar uma regional e municípios soltos deixaria a conta ambígua na tela).
- `f.reg` escolhido: a consulta vai com todos os municípios da regional.
- `f.mun` com códigos: a consulta vai só com eles; repetidos contam uma vez.
- `normalizarFiltros` tira regional que não é das UFs escolhidas/disponíveis e município fora das UFs: um link `ufs=SP&reg=<regional do PR>` não mostra zero sem aviso, volta para a UF.
- A lista mandada ao servidor vai em ordem (mesma chave de cache para o mesmo recorte).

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

### Tarefa 3: vários municípios no servidor (só testes)

**Arquivos:** `tests/test_api.py`, `tests/test_publicacao.py`.

- [ ] `test_varios_municipios`: `/api/mapa?mun=a,b` traz só a e b na tabela, e as notificações são a soma das de cada um.
- [ ] Publicado, com os municípios de uma regional da amostra (`mun=<lista>`): `/api/visao` sem `semana`, `mes` e `canal`; perfil sem evolução; variável sensível sem valores; mapa e exportação por município sem óbitos.

### Tarefa 4: regional na tabela e na exportação por município

**Arquivos:** `sinan/api/rotas/registros.py` (coluna "Regional de saúde"), `web/js/paginas/mapa.js` (coluna da tabela), `tests/test_api.py`.

- [ ] Teste: CSV `formato=municipios` tem a coluna "Regional de saúde" e o valor bate com `/api/mapa`.
- [ ] Coluna "Regional de saúde" na tabela do mapa (ordenável, some no celular como as outras). Commit.

### Tarefa 5: interface (filtros, link, mapa)

**Arquivos:** `web/js/nucleo/estado.js`, `web/js/nucleo/filtros.js`, `web/js/nucleo/link.js`, `web/js/componentes/filtros.js`, `web/js/componentes/kpis.js`, `web/js/paginas/mapa.js`, `web/js/paginas/visao.js`, `web/css/componentes/filtros.css`, `tests/test_link_js.py`, `tests/test_interface.py`.

**Produz (nucleo/filtros.js):** `recorteMunicipal() -> boolean` (há município ou regional), `municipioUnico() -> string|null` (o único município escolhido, sem regional).

- [ ] `link.js`: `mun` entra em `LISTAS` e `reg` (5 dígitos) em `CHAVES`, no fim; exporta `listaMun(v) -> string[]` (texto antigo `"140010"` ou lista → lista só de códigos numéricos), usada também por `normalizarFiltros` para o filtro guardado no navegador. Testes no node: ida e volta com `mun: ["140010","140005"], reg: "14001"`; link antigo `mun=140010` vira `["140010"]`; `mun=abc` e `reg=1` são descartados; `listaMun("140010")`, `listaMun("")`, `listaMun(["1","x"])`.
- [ ] `estado.js`: padrão `mun: [], reg: ""`. `normalizarFiltros`: texto antigo vira lista; tira regional fora das UFs; tira município fora das UFs ou da regional.
- [ ] `query()` manda `mun` = municípios escolhidos (ou os da regional), em ordem; `areaNome()`: regional → "Centro Norte - RR"; vários municípios → "3 municípios"; um → como hoje.
- [ ] Textos que falam de "um município" no modo publicado (`kpis.js` `PRIVADO`, `visao.js`, títulos do mapa) passam a valer para regional e vários municípios. "Sobre os dados" ganha uma linha sobre a fonte das regionais (divisão atual, aplicada a todos os anos).
- [ ] Filtros: uma lista só, `<select id="f-mun">` "Município ou regional", com dois grupos: "Regionais de saúde" (ordem por nome, com números em ordem: "2ª" antes de "10ª") e "Municípios" da área. A regional fica marcada na lista; escolher um município troca a regional por ele, e a primeira opção passa a ser "Acrescentar município"; os escolhidos aparecem como botões `data-tirar-mun` ("Tirar <município> do filtro") e, com dois ou mais, "Tirar todos". Trocar UF limpa os dois. Sem regionais na área, a lista se chama só "Município".
- [ ] Lista vazia é "verdadeira" no JS: **todos** os `f.mun` (`grep -rn "f\.mun" web/js`) trocam para `recorteMunicipal()`/`municipioUnico()`; `mudarFiltro({ mun: cod })` vira `[cod]` e `mun: ""` vira `[]`. Mapa com recorte desenha só os municípios da resposta.
- [ ] Abrir a tela de verdade (servidor na porta 8601 com os dados de RR, só leitura) e capturar: regional escolhida, dois municípios escolhidos. Commit.

### Tarefa 6: soma por regional (decidida depois da revisão)

**Arquivos:** `sinan/api/servicos.py` (`somar_por_regional`, `tabela_regionais`), `sinan/api/rotas/painel.py` (`regionais` no `/api/mapa`), `sinan/api/rotas/registros.py` (`formato=regionais`), `web/js/paginas/mapa.js`, `web/js/paginas/sobre.js`.

- [x] `/api/mapa` manda uma linha por regional da área quando não há município escolhido: municípios, casos, óbitos, população e incidência (soma dos casos ÷ soma das pessoas-ano; vazia se faltar a população de algum município). No publicado, sem óbitos.
- [x] Exportação `formato=regionais`, com as mesmas colunas.
- [x] "Ver por: Município | Regional de saúde" no mapa: a tabela vira uma linha por regional e o mapa pinta cada município com o valor da sua regional (faixas de cor contam cada regional uma vez). Suavizada e alerta da semana somem por regional, porque são de cada município.

## Fora do escopo

- Macrorregiões de saúde.
- Escolher várias regionais de uma vez (dá para escolher os municípios um a um).
- Parâmetro `reg` nas rotas da API: a tela manda a lista de municípios.

## Riscos

- `/api/meta` cresce um pouco (5 caracteres por município e a lista de regionais); no Brasil todo são ~120 KB a mais antes da compressão.
- Conflito textual com a ISSUE #41 nos dois `filtros.js` e em `link.js`: mudanças mantidas pequenas e no fim das listas.
- A base territorial muda de nome a cada edição (`06-base_territorial_jun26.zip`); o script pega o arquivo mais recente da pasta do ano mais recente.
