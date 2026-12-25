# N10 (ISSUE #39): teclado e leitor de tela. Plano de implementação (revisão 2)

> **Para quem executar:** SUB-SKILL OBRIGATÓRIA: superpowers:subagent-driven-development (recomendada) ou superpowers:executing-plans. Os passos usam checkbox (`- [ ]`).

**Objetivo:** quem usa só o teclado escolhe um município, ordena a tabela e lê as dicas. Quem usa leitor de tela lê os números de cada gráfico.

**Arquitetura:** só mudanças na interface (`web/`), sem rota nova e sem mudar nenhum número. Cada peça segue o WAI-ARIA APG e o WCAG 2.2 AA: dica (APG Tooltip + 1.4.13), tabela ordenável (APG Sortable Table), alternativa em tabela para gráfico (1.1.1), link para pular o menu (2.4.1) e foco visível (2.4.7). As regras com decisão ficam em funções puras, sem `import`, testadas no node (padrão do `test_faixas_js.py`): `estado-dica.js` e `tabela-grafico.js`. O comportamento no DOM é conferido à mão na Tarefa 7, porque o projeto não tem automação de navegador.

**Tecnologias:** JS nativo em módulos (sem build), Plotly já instalado, pytest (testes de texto em `test_interface.py` e testes de função no node).

**Spec:** `docs/analise/2026-11-analise-e-roadmap.md`: ficha N10 (§4.2), achados G13 e G14 (§2.5), N10 sai da Fase 0 (§7.1), fases atuais (§7.3) e pendência P3, item 15 (§7.6). Os critérios da Fase 0 em §5.2 **não** se aplicam a esta issue.

**Branch:** `git switch -c feature/acessibilidade-teclado develop`. O plano aprovado vai para `docs/plans/2026-12-18-issue-39-teclado-leitor-de-tela.md`.

## Regras gerais (valem em todas as tarefas)

- Textos da tela em português simples, sem sigla: **"Ver em tabela"**, **"Pular para o conteúdo"**, **"Ver detalhes do município"**.
- Nada de `onclick="..."` (o CSP do site publicado bloqueia: `test_sem_codigo_embutido`). Use `addEventListener` ou `.onclick =`.
- Sem dependência nova e sem CDN. Os `import` usam caminho relativo.
- Gráfico escondido por privacidade continua sem `plot()` e, portanto, sem tabela (`test_graficos_ocultos_por_privacidade_nao_chamam_plot`).
- **Impressão:** esconder só os controles e nunca o texto. `.botao-ord` não entra nas listas de `impressao.css` (o título da coluna fica impresso como texto comum). O que for escondido entra nas **duas** listas (`html.imprimindo` e `@media print`). Classe nova não pode se chamar `.btn`.
- O foco nunca some: nenhuma regra `outline: none` ou `outline: 0` nova.
- Antes de cada commit: `uv run pytest` e `uv run ruff check .`. Mensagem em português e sem assinatura.

## Desvio registrado em relação à ficha N10

A ficha pede "municípios do mapa alcançáveis por Tab". O plano atende à mesma finalidade, escolher um município sem mouse, com **um único `<select>` nativo, "Ver detalhes do município"**, no cartão do mapa. Ele custa uma parada de Tab e procura pela letra digitada, mesmo nos 853 municípios de Minas Gerais. O mapa fica como imagem com descrição, e cada forma deixa de ser uma parada de Tab. Os nomes na tabela continuam texto. O `<select>` de município dos filtros não serve para isso: ele troca o filtro e recarrega a tela, e este só mostra o município no painel lateral. A Tarefa 3 escreve o desvio na ficha N10 do roadmap.

## Pontos de revisão (o que os testes automáticos não pegam)

1. A dica precisa sobreviver ao vão de 8 px entre o ícone e ela quando o mouse vai até a dica (fechar com atraso curto).
2. Ordenar pelo teclado redesenha a tabela, e o foco tem que voltar ao mesmo título.
3. O link de pular com `href="#pagina"` dispararia `hashchange` e trocaria a tela, então precisa de `preventDefault()`.
4. Redesenhar o gráfico (tema, "Mostrar anos anteriores") não fecha nem duplica a tabela aberta.
5. Tabela de gráfico aberta e longa (53 semanas) na impressão: o cartão não pode ficar preso com `break-inside: avoid`.

---

### Tarefa 1: dicas que atendem ao 1.4.13 (abrir com foco, poder passar o mouse sobre a dica, fechar com Esc)

**Arquivos:** criar `web/js/nucleo/estado-dica.js` (sem `import`). Modificar `web/js/componentes/dica.js` e `web/css/componentes/blocos.css`. Testes em `tests/test_estado_dica_js.py` (novo, estrutura do `test_faixas_js.py`) e em `tests/test_interface.py`.

**Interface (produz):**
- `alvoDaDica(s: { foco: any|null, mouse: any|null, dispensada: boolean }) -> any|null`: `null` se `dispensada`; senão `mouse ?? foco`. O mouse vale enquanto estiver sobre o elemento **ou sobre a própria dica**, e quem cuida disso é o `dica.js`.
- `juntarId(lista: string|null, id: string) -> string` e `tirarId(lista: string|null, id: string) -> string|null`: mexem só no próprio id dentro de `aria-describedby`, sem duplicar e sem apagar os outros ids.

- [ ] **Passo 1: testes que falham (node)**
```python
def test_modulo_nao_importa_nada(): ...                       # igual ao do test_faixas_js
def test_foco_abre(js):           assert js('alvoDaDica({foco:"a",mouse:null,dispensada:false})') == "a"
def test_esc_fecha(js):           assert js('alvoDaDica({foco:"a",mouse:"a",dispensada:true})') is None
def test_sem_foco_nem_mouse(js):  assert js('alvoDaDica({foco:null,mouse:null,dispensada:false})') is None
def test_mouse_fora_nao_fecha_a_do_foco(js):
    assert js('alvoDaDica({foco:"a",mouse:null,dispensada:false})') == "a"
def test_mouse_em_outro_alvo_vence(js):
    assert js('alvoDaDica({foco:"a",mouse:"b",dispensada:false})') == "b"
def test_ids_preservados(js):
    assert js('juntarId("x", "tooltip")') == "x tooltip"
    assert js('juntarId("x tooltip", "tooltip")') == "x tooltip"
    assert js('tirarId("x tooltip", "tooltip")') == "x"
    assert js('tirarId("tooltip", "tooltip")') is None
    assert js('juntarId(null, "tooltip")') == "tooltip"
```
Em `test_interface.py`:
```python
def test_dicas_abrem_com_o_foco_e_fecham_com_esc():
    dica = (WEB / "js/componentes/dica.js").read_text(encoding="utf-8")
    for t in ('"focusin"', '"focusout"', '"Escape"', "alvoDaDica", "juntarId", "tirarId", "setTimeout"):
        assert t in dica, t
    assert 'role="tooltip"' in (WEB / "index.html").read_text(encoding="utf-8")
    css = (WEB / "css/componentes/blocos.css").read_text(encoding="utf-8")
    assert ".tooltip.interativa" in css and "pointer-events: auto" in css

def test_todo_data_tip_recebe_foco():
    # hoje passa (.info e .kpi-var têm tabindex="0"); protege as dicas futuras
    for arq in MODULOS:
        for tag in re.findall(r"<[^<>]*\sdata-tip=[^<>]*>", arq.read_text(encoding="utf-8")):
            assert re.match(r"<(button|a|input)\b", tag) or 'tabindex="0"' in tag, f"{arq.name}: {tag[:60]}"
```
- [ ] **Passo 2:** `uv run pytest tests/test_estado_dica_js.py tests/test_interface.py -k "dica or data_tip" -v`. Esperado: FALHA.
- [ ] **Passo 3: implementar `estado-dica.js`** com as três funções acima.
- [ ] **Passo 4: implementar em `dica.js`.** Guardar `s = { foco, mouse, dispensada }` e uma função `atualizar()` que chama `alvoDaDica(s)` e abre ou fecha a dica. Regras:
  - `mouseover` num `[data-tip]` define `s.mouse`. `mouseover` em `#tooltip` mantém `s.mouse`. Em qualquer outro lugar, `s.mouse = null` depois de 150 ms (cancelado se o mouse entrar na dica ou num alvo antes disso).
  - `focusin` num `[data-tip]` define `s.foco`, e `focusout` limpa.
  - Toda troca de alvo zera `s.dispensada`. `keydown` com `Escape` e dica aberta faz `s.dispensada = true`, sem mexer no foco.
  - Ao abrir, a dica ganha a classe `interativa` e o alvo recebe `aria-describedby` via `juntarId`, só se o `aria-label` do alvo ainda não tiver o texto da dica (os `.info` já têm, e o leitor leria duas vezes). Ao fechar, `tirarId`.
  - `mostrarDica` e `esconderDica` (mapa) ficam com a mesma assinatura e **sem** a classe `interativa`: a dica do mapa segue o cursor e não pode roubar o `pointermove` do SVG.
  - CSS: `.tooltip.interativa { pointer-events: auto; }`.
- [ ] **Passo 5:** rodar de novo. Esperado: PASSA.
- [ ] **Passo 6:** commit "Abre as dicas com o teclado, deixa passar o mouse sobre elas e fecha com Esc".

### Tarefa 2: tabela de municípios ordenada pelo teclado

**Arquivos:** modificar `web/js/paginas/mapa.js` (`tabelaMunicipios`, linhas 278-316), `web/css/componentes/tabelas.css` e `web/css/base/base.css` (classe `.so-leitor`, para texto que só o leitor de tela lê, reaproveitada na Tarefa 5). Teste em `tests/test_interface.py`.

- [ ] **Passo 1: teste que falha**
```python
def test_titulos_da_tabela_ordenam_pelo_teclado():
    tabela = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8").split("function tabelaMunicipios")[1]
    assert '<button type="button" class="botao-ord"' in tabela
    assert '"none"' not in tabela                    # aria-sort só na coluna ordenada
    assert 'aria-hidden="true"' in tabela            # a seta não é lida, quem informa é o aria-sort
    assert ".focus()" in tabela                      # o foco volta ao título depois de redesenhar
    assert '<caption class="so-leitor">' in tabela   # avisa que os títulos ordenam
    assert 'aria-live="polite"' in tabela and "em ordem" in tabela   # "Tabela ordenada por X, em ordem crescente."
    css = (WEB / "css/componentes/tabelas.css").read_text(encoding="utf-8")
    assert ".botao-ord" in css
    assert ".so-leitor" in (WEB / "css/base/base.css").read_text(encoding="utf-8")
    assert "botao-ord" not in (WEB / "css/impressao.css").read_text(encoding="utf-8")  # título continua impresso
```
- [ ] **Passo 2:** rodar `-k teclado`. Esperado: FALHA.
- [ ] **Passo 3: implementar.**
  - `aria-sort` só no `th` com `ordem.col === c`. O texto e a seta (`<span aria-hidden="true">`) ficam dentro de `<button type="button" class="botao-ord">`.
  - `<caption class="so-leitor">Municípios. Os títulos das colunas ordenam a tabela.</caption>`.
  - Um `<p class="so-leitor" aria-live="polite">` fora de `#tab-mun`, criado uma vez junto com o aviso de privacidade que já existe. Ele recebe "Tabela ordenada por <título>, em ordem crescente/decrescente." só quando a pessoa ordena, não quando a tela é montada.
  - O ouvinte passa a ser `th.ord button`. Depois de `desenhar()`: `$(`th[data-col="${col}"] button`, el).focus()`.
  - CSS: `.botao-ord` herda fonte e cor, sem borda nem fundo, com `width: 100%` e `text-align: inherit`, e o foco visível cobre o título e a seta. O hover e o cursor saem de `th.ord` e vão para `.botao-ord`. `.so-leitor` é o padrão de esconder só da tela (`position:absolute; width:1px; height:1px; overflow:hidden; clip-path: inset(50%); white-space:nowrap`).
- [ ] **Passo 4:** `uv run pytest tests/test_interface.py -v`. Esperado: PASSA, inclusive `test_tabela_no_celular_mostra_so_municipio_e_medida`.
- [ ] **Passo 5:** commit "Permite ordenar a tabela de municípios pelo teclado".

### Tarefa 3: escolher o município sem mouse (um único `<select>`)

**Arquivos:** modificar `web/js/paginas/mapa.js` (HTML do cartão do mapa, clique do SVG nas linhas 230-236, `desenharLateral` e textos), `web/css/paginas/mapa.css`, `web/css/impressao.css` e `docs/analise/2026-11-analise-e-roadmap.md` (ficha N10). Teste em `tests/test_interface.py`.

**Interface (produz):** `selecionarMunicipio(cod: string|null, d: object): void`, função local de `mapa.js`. Ela define `estado.mapaSel = cod` (sem alternar), marca `.sel` nas formas, põe `#sel-mun` no valor `cod ?? ""` e chama `desenharLateral(d)`. Ela **não** mexe em `estado.f` (filtros), não redesenha a tabela nem o mapa e não move o foco. Quem alterna é o clique do SVG: `selecionarMunicipio(estado.mapaSel === cod ? null : cod, d)`.

- [ ] **Passo 1: teste que falha**
```python
def test_municipio_escolhido_sem_mouse():
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert '<select id="sel-mun"' in mapa and 'for="sel-mun"' in mapa and "Ver detalhes do município" in mapa
    assert mapa.count("selecionarMunicipio(") >= 3          # definição + clique no mapa + select
    sel = mapa.split("function selecionarMunicipio")[1].split("\nfunction ")[0]
    assert "estado.f" not in sel and "desenhar()" not in sel and "desenharMapa" not in sel
    assert "tabela" in mapa.split('role="img"')[1].split(">")[0]   # a descrição do mapa aponta para a tabela
    assert "botao-mun" not in mapa                          # nomes da tabela continuam texto
    assert "escolha-mun" in (WEB / "css/impressao.css").read_text(encoding="utf-8")
```
- [ ] **Passo 2:** rodar. Esperado: FALHA.
- [ ] **Passo 3: implementar.**
  - No cartão do mapa, depois do grupo "Colorir por": `<div class="campo escolha-mun"><label for="sel-mun">Ver detalhes do município</label><select id="sel-mun" class="select">`.
  - A primeira opção é `value=""` "Toda a área". Depois vêm os `d.municipios` em ordem de nome (`localeCompare` "pt-BR"), com " (UF)" quando a área tem mais de uma UF, como em `filtros.js:16`.
  - O bloco é escondido (`hidden`) quando `estado.f.mun` já está filtrado. `change` → `selecionarMunicipio(e.target.value || null, d)`.
  - Textos: o `aria-label` do mapa ganha "; os números de cada município estão na tabela abaixo". A nota "clique para ver detalhes" vira "clique no mapa ou escolha na lista para ver detalhes". A dica do painel lateral vira "Clique de novo no município, ou escolha Toda a área, para voltar ao total da área."
  - Impressão: `.escolha-mun` nas duas listas (o nome já sai no título do painel lateral).
  - Roadmap, ficha N10: acrescentar a linha "**Como foi atendida:** município escolhido por uma lista única no cartão do mapa (uma parada de Tab), não por foco em cada forma; motivo: áreas com centenas de municípios."
- [ ] **Passo 4:** `uv run pytest tests/test_interface.py -v`. Esperado: PASSA.
- [ ] **Passo 5:** commit "Permite escolher o município do mapa pelo teclado".

### Tarefa 4: função pura que monta a tabela de um gráfico

**Arquivos:** criar `web/js/nucleo/tabela-grafico.js` (sem `import`) e `tests/test_tabela_grafico_js.py` (estrutura do `test_faixas_js.py`).

**Interface (produz):** `dadosDaTabela(traces: object[]) -> { categorias: (string|number)[], series: { nome: string, valores: (number|string|null)[] }[] }`.
Regras:
- Entram só os traces com `name` (o `q1` invisível da faixa fica de fora).
- A categoria é `y` se `orientation === "h"` e `x` nos outros casos.
- O valor é `customdata[i]` quando existe; senão, o outro eixo.
- As categorias formam uma lista sem repetição. Se todas forem números, vão em ordem crescente; senão, ficam na ordem em que aparecem.
- Valor que falta é `null`, e zero continua zero.

- [ ] **Passo 1: testes que falham**
```python
def test_modulo_nao_importa_nada(): ...
def test_vertical_simples(js):
    assert js('dadosDaTabela([{name:"Casos",x:["2023","2024"],y:[5,0]}])') == \
        {"categorias": ["2023", "2024"], "series": [{"nome": "Casos", "valores": [5, 0]}]}   # zero preservado
def test_horizontal_usa_customdata(js):   # pirâmide: x negativo, customdata positivo
    r = js('dadosDaTabela([{name:"Masculino",orientation:"h",y:["0-4","5-9"],x:[-3,-1],customdata:[3,1]},'
           '{name:"Feminino",orientation:"h",y:["0-4","5-9"],x:[2,4],customdata:[2,4]}])')
    assert r == {"categorias": ["0-4", "5-9"], "series": [{"nome": "Masculino", "valores": [3, 1]},
                                                           {"nome": "Feminino", "valores": [2, 4]}]}
def test_texto_mantem_ordem_e_numero_ordena(js):
    assert js('dadosDaTabela([{name:"A",x:["b","a"],y:[1,2]}]).categorias') == ["b", "a"]
    assert js('dadosDaTabela([{name:"A",x:[3,1],y:[1,2]}]).categorias') == [1, 3]
def test_categoria_repetida_vira_uma_linha(js):
    assert js('dadosDaTabela([{name:"A",x:[1,2],y:[1,2]},{name:"B",x:[2,1],y:[5,6]}])') == \
        {"categorias": [1, 2], "series": [{"nome": "A", "valores": [1, 2]}, {"nome": "B", "valores": [6, 5]}]}
def test_curva_semanal_no_formato_de_visao_js(js):
    # faixa (q1 sem nome, q3 "Faixa histórica" com texto), mediana e dois anos com semanas diferentes
    r = js('dadosDaTabela(['
           '{x:[1,2,3],y:[0,1,1]},'
           '{name:"Faixa histórica",x:[1,2,3],y:[2,3,4],customdata:["0,0 a 2,0","1,0 a 3,0","1,0 a 4,0"]},'
           '{name:"Mediana",x:[1,2,3],y:[1,2,2]},'
           '{name:"2025",x:[1,2,3],y:[4,0,6]},'
           '{name:"2026",x:[1,2],y:[7,8]}])')
    assert r["categorias"] == [1, 2, 3]
    assert [s["nome"] for s in r["series"]] == ["Faixa histórica", "Mediana", "2025", "2026"]
    assert r["series"][0]["valores"][1] == "1,0 a 3,0"
    assert r["series"][3]["valores"] == [7, 8, None]           # semana que não chegou: null, não 0
def test_vazio(js):
    assert js("dadosDaTabela([])") == {"categorias": [], "series": []}
```
- [ ] **Passo 2:** `uv run pytest tests/test_tabela_grafico_js.py -v`. Esperado: FALHA (o módulo ainda não existe).
- [ ] **Passo 3:** implementar `dadosDaTabela` com as regras acima.
- [ ] **Passo 4:** rodar de novo. Esperado: PASSA.
- [ ] **Passo 5:** commit "Monta a tabela de dados de cada gráfico".

### Tarefa 5: "Ver em tabela" em cada gráfico

**Arquivos:** modificar `web/js/componentes/graficos.js` (`plot`), `web/js/paginas/visao.js`, `web/js/paginas/perfil.js`, `web/css/componentes/graficos.css` e `web/css/impressao.css`. Testes em `tests/test_interface.py`.

**Interface:** consome `dadosDaTabela` (Tarefa 4) e `.so-leitor` (Tarefa 2). Produz `plot(el, traces, layout, tabela = {})`, com `tabela: { categoria: string, rotulo?: (c) => string }`. As chamadas antigas continuam funcionando.

- [ ] **Passo 1: testes que falham**
```python
def test_cada_grafico_tem_ver_em_tabela():
    graf = (WEB / "js/componentes/graficos.js").read_text(encoding="utf-8")
    trecho = graf[graf.index("export function plot"):graf.index("export async function salvarImagem")]
    for t in ("dadosDaTabela", "<details", "Ver em tabela", "<caption", 'scope="col"', 'scope="row"',
              '"role", "img"', '"afterend"', "não é zero"):
        assert t in trecho, t                            # tabela é irmã do gráfico, fora do role="img"
    for arq in ("visao.js", "perfil.js"):
        js = (WEB / "js/paginas" / arq).read_text(encoding="utf-8")
        assert js.count("plot($(") == js.count("categoria:"), arq
    assert (WEB / "js/paginas/visao.js").read_text(encoding="utf-8").count("name: t") == 2   # ano e mês entram na tabela

def test_impressao_mostra_tabela_aberta_e_esconde_o_botao():
    css = (WEB / "css/impressao.css").read_text(encoding="utf-8")
    assert ".tabela-grafico > summary" in css
    assert not re.search(r"\.tabela-grafico\s*[,{]", css)    # o details inteiro nunca é escondido
    assert ":not(:has(details[open]))" in css                # cartão com tabela longa pode quebrar a página
```
- [ ] **Passo 2:** rodar. Esperado: FALHA.
- [ ] **Passo 3: implementar no `.then` do `plot`.**
  - O título é `el.closest(".card").querySelector("h2").textContent`, o mesmo de `salvarImagem`.
  - `el.setAttribute("role", "img")` e `aria-label` = "<título>. Os valores estão em “Ver em tabela”, logo abaixo."
  - Se `#${el.id}-tabela` já existe, troca só a `<table>` de dentro, e o `open` continua. Senão, cria com `el.insertAdjacentHTML("afterend", …)` `<details class="tabela-grafico" id="…"><summary>Ver em tabela</summary><div class="tabela-wrap"><table>`.
  - Tabela: `<caption>` com o título e, se houver algum `null`, ` O traço (–) indica valor sem dado, não é zero.`; no `<thead>`, `<th scope="col">${categoria}</th>` mais um `<th scope="col">` por série; em cada linha, `<th scope="row">${rotulo(c)}</th>` e as células.
  - Valores: número com `fmt` (uma casa decimal se não for inteiro), texto com `esc` e `null` como "–".
  - Chamadas: semana com `{ categoria: "Semana epidemiológica" }`, ano com `{ categoria: "Ano" }`, mês com `{ categoria: "Mês", rotulo: (c) => `${c.slice(5, 7)}/${c.slice(0, 4)}` }` e pirâmide com `{ categoria: "Faixa etária (anos)" }`. Pôr `name: t` nas barras de ano e de mês.
  - CSS: `summary` com cursor e foco visível (o `:focus-visible` de `base.css` já cobre).
  - Impressão: `.tabela-grafico > summary` nas duas listas. Trocar `.card:has(.js-plotly-plot)` por `.card:has(.js-plotly-plot):not(:has(details[open]))` no `break-inside: avoid`. A tabela fechada não sai no PDF e a aberta sai inteira.
- [ ] **Passo 4:** `uv run pytest -v`. Esperado: tudo PASSA (inclusive `test_impressao_nao_prende_tabelas_longas`).
- [ ] **Passo 5:** commit "Mostra os números de cada gráfico em tabela para leitor de tela".

### Tarefa 6: link "Pular para o conteúdo"

**Arquivos:** modificar `web/index.html`, `web/js/main.js` e `web/css/base/estrutura.css`.

- [ ] **Passo 1: teste que falha**
```python
def test_link_para_pular_o_menu():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert html.index('class="pular"') < html.index('id="sidebar"')
    assert 'href="#pagina"' in html and '<div id="pagina" tabindex="-1">' in html   # pula também o botão do menu
    main = (WEB / "js/main.js").read_text(encoding="utf-8")
    linha = main.split(".pular")[1].split("\n")[0]
    assert "preventDefault" in linha and '"#pagina"' in linha and "focus()" in linha  # sem troca de tela
    css = (WEB / "css/base/estrutura.css").read_text(encoding="utf-8")
    assert not re.search(r"outline:\s*(none|0)", css)
```
- [ ] **Passo 2:** rodar. Esperado: FALHA.
- [ ] **Passo 3: implementar.** Pôr `<a class="pular" href="#pagina">Pular para o conteúdo</a>` como primeiro filho do `body` e `tabindex="-1"` no `#pagina`. Em `main.js`: `$(".pular").onclick = (e) => { e.preventDefault(); $("#pagina").focus(); };`. CSS: `.pular` fica fora da tela e aparece no canto em `:focus`. O `#pagina` mantém o contorno do `:focus-visible`.
- [ ] **Passo 4:** `uv run pytest`. Esperado: PASSA.
- [ ] **Passo 5:** commit "Adiciona link para pular o menu com o teclado".

### Tarefa 7: conferir no navegador, com leitor de tela e no PDF

- [ ] Subir o servidor: `timeout 600 uv run python -c "import uvicorn; from sinan.api import app; uvicorn.run(app, host='127.0.0.1', port=8599, log_level='warning')"`. Para o critério A3, baixar também uma UF grande (avisar antes, porque o download é demorado), numa pasta de dados temporária.
- [ ] **Teclado (Chrome)**, em `#/visao-geral`, `#/mapa` e `#/perfil`, com Tab, Shift+Tab, Enter, Espaço e Esc. Conferir A1, A2, A3, A4, A6 e A9. Para A9, no Console: `location.hash` igual ao de antes do clique e `document.activeElement.id === "pagina"`.
- [ ] **Árvore de acessibilidade (DevTools → Accessibility):** gráfico como `img` com nome, `details` e tabela fora dele, `aria-sort` em um único `th`, `aria-describedby` da dica.
- [ ] **Leitor de tela:** Orca (Linux) ou NVDA (Windows), feito por uma pessoa do time. Ouvir a dica de um "i", os títulos da tabela com a ordem, o anúncio "Tabela ordenada por…", o nome do gráfico e a tabela dele, e a lista de municípios (A7).
- [ ] **Lighthouse** (Apache-2.0, via `npx`, fora do projeto), nas três telas: `for p in visao-geral mapa perfil; do npx lighthouse "http://127.0.0.1:8599/#/$p" --only-categories=accessibility --chrome-flags="--headless" --quiet --output=json --output-path="$SCRATCH/lh-$p.json"; done`. Esperado: nenhuma reprovação em `aria-*`, `button-name`, `label`, `th-has-data-cells` nem `tabindex`. A nota vai no PR.
- [ ] **Capturas:** `--headless --screenshot` não abre o `<details>`. Abrir as tabelas pelo Console (`document.querySelectorAll("details.tabela-grafico").forEach((d) => d.open = true)`) e capturar pelo DevTools ("Capture full size screenshot"), nos temas claro e escuro.
- [ ] **PDF** (Ctrl+P) da Visão geral com uma tabela aberta e do Mapa: os títulos das colunas, os nomes dos municípios e a tabela aberta aparecem; "Ver em tabela", a lista de municípios e o link de pular não aparecem (A8).
- [ ] Chamar o `reviewer` na branch inteira (CLAUDE.md §8) antes de dar por terminado.

## Critérios de aceite

- **A1:** as dicas abrem com o foco e com o mouse, e o ponteiro pode entrar na dica sem que ela feche (navegador).
- **A2:** Esc fecha a dica e o foco continua no mesmo elemento (teclado e teste node).
- **A3:** dá para escolher qualquer município sem mouse, com uma parada de Tab, numa UF com centenas de municípios (navegador).
- **A4:** só uma coluna tem `aria-sort` (teste automático e árvore de acessibilidade).
- **A5:** a tabela de cada gráfico tem os valores certos e distingue dado ausente de zero (testes node).
- **A6:** a tabela aberta continua aberta depois de redesenhar o gráfico (navegador).
- **A7:** o leitor de tela identifica gráficos, tabelas, cabeçalhos, ordem e município escolhido (Orca ou NVDA).
- **A8:** a impressão não perde os títulos das colunas, os nomes dos municípios nem a tabela aberta (PDF).
- **A9:** o link de pular não troca de tela nem muda o endereço (Console).

**Fora do escopo:** mover o mapa com as setas do teclado (aproximar e afastar já são botões), foco em cada forma do mapa (substituído pela lista, ver o desvio registrado) e contraste do `--muted` (N09, outra ficha).

## Ajustes depois da revisão do plano

- Tarefa 1: o roteador chama `reiniciarDica()` ao trocar de tela (o elemento com foco some sem `focusout` garantido).
- Tarefa 3: a lista é preenchida depois da resposta da API, junto de `tabelaMunicipios(d)`, com desempate por nome, UF e código. O teste `botao-mun not in` sai.
- Tarefa 4: `dadosDaTabela(traces, { zeros })`. Com `zeros: true`, a categoria que falta antes da última de cada série vale 0 (a consulta semanal só devolve semanas com casos) e a que vem depois fica `null`. Na curva semanal, o traço (–) passa a querer dizer "depois da última notificação do ano".
- Tarefa 5: `plot(el, traces, layout, tabela)` com `tabela` obrigatória. Nomes de série e rótulos também passam por `esc`. As casas decimais são decididas por série. Na impressão, `.js-plotly-plot { break-inside: avoid; }`.
- Tarefa 6: `.pular` nas duas listas de impressão.
- Tarefa 7: dados temporários com `SINAN_DADOS=<pasta>` no `baixar_dados.py` e no servidor. O `aria-label` dos `.info`/`.kpi-var` (span/div sem `role`) é conferido no Lighthouse e corrigido se reprovar.
- Revisão do PR: `zeros` virou `limites` ({ano: última semana encerrada}), enviados pela rota em `semanas_encerradas` (`servicos.semanas_encerradas`). Zero até a semana encerrada, "–" depois; ano sem os arquivos baixados não recebe zero.
