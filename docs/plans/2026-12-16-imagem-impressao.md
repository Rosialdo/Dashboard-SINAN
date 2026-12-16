# N22 — Imagem dos gráficos, impressão e aviso de andamento (ISSUE #36) — Plano de implementação

> **Para quem executar com agentes:** use superpowers:subagent-driven-development (recomendado) ou
> superpowers:executing-plans, tarefa por tarefa. Os passos usam caixas (`- [ ]`) para acompanhar.

**Objetivo:** salvar cada gráfico como imagem PNG com o contexto completo do recorte, imprimir a tela (ou
salvar em PDF) de forma limpa e mostrar "Preparando o arquivo..." enquanto uma exportação é montada.

**Arquitetura:** tudo fica na interface (`web/`), sem rota nova nem dependência nova. A exportação troca
`window.location` por `fetch` + `Blob` (exceto a ficha completa), com estado central que trava todos os
controles de exportação e mostra o erro numa área `role="alert"` junto aos botões. A imagem usa
`Plotly.toImage` sobre uma cópia profunda da figura, com título, recorte, fonte, data dos dados, legenda e
fundo do tema, sem mexer no gráfico da tela. A impressão tem uma folha `web/css/impressao.css` e uma
preparação assíncrona (tema claro + disposição de impressão + redesenho e redimensionamento dos gráficos)
chamada pelo botão "Imprimir" e pelo Ctrl+P/Cmd+P **antes** de `window.print()`. A impressão pelo menu do
navegador fica com um ajuste síncrono em `beforeprint` e com o CSS.

**Tecnologias:** JS nativo em módulos (sem build), Plotly.js (já entregue em `/vendor/plotly.min.js`),
CSS, pytest: testes estáticos em `tests/test_interface.py` e testes de comportamento com `node` (molde de
`tests/test_variacao_js.py`). Conferência visual com o Google Chrome sem janela.

**Especificação:** `docs/analise/2026-11-analise-e-roadmap.md`, ficha N22 (linha ~684), origens G11, G17,
B10 e B17 (linhas 342, 348, 400, 407).

## Decisões tomadas na avaliação técnica

- **`Plotly.toImage` com objeto de figura: mantido.** Contra a sugestão de renderizar um `div` temporário:
  o `plotly.min.js` que vem no projeto aceita `{data, layout}` puro. A função tem o ramo
  `isPlainObject(e) ? (r = e.data || [], i = e.layout || {}, ...)` e, nesse caso, já monta e descarta
  sozinha um gráfico fora da tela. Criar outro `div` repetiria o que a biblioteca faz. O que a avaliação
  pedia (o gráfico da tela não muda, a imagem tem configuração própria) fica garantido pela cópia
  profunda e pelo teste da Tarefa 2.
- **A impressão não depende de `async` em `beforeprint`.** O navegador não espera a promessa desse
  evento. O caminho completo e aguardado fica em `imprimir()`, chamada pelo botão e pelo Ctrl+P/Cmd+P.
  Pelo menu do navegador, um ajuste síncrono em `beforeprint` e o CSS são o melhor possível. O limite
  fica registrado num comentário `shortcut:`.
- **Ficha completa (`csv_completo`) continua com download direto** (`window.location`), porque é o
  arquivo que pode ser grande demais para a memória do navegador. Ela fica sem o aviso de andamento.
  Fazer streaming no servidor é assunto de outra issue. O Excel tem teto de linhas (`LIMITE_EXCEL`) e o
  CSV principal tem poucas colunas: os dois vão por `fetch` + `Blob`.
- **A largura dos gráficos na impressão é calculada, não fixa.** A preparação aplica a disposição de
  impressão na própria tela (classe `imprimindo` no `<html>`, com o conteúdo na largura útil do A4) e
  manda o Plotly se redimensionar ao contêiner (`Plotly.Plots.resize`).

## Restrições globais

- Branch `feature/imagem-impressao`, criada a partir da `develop` (`git switch -c feature/imagem-impressao develop`).
- Nenhuma dependência nova. Nada de CDN: `import` só com caminho relativo (o painel funciona offline).
- Textos da tela em português simples: "Salvar imagem", "Imprimir", "Preparando o arquivo...". Valores
  de filtro com os rótulos da tela ("Ignorado" vira "Não informado").
- Cores só por variável de `web/css/base/tema.css`. A impressão é uma exceção à regra "`@media` fica no
  arquivo do elemento": ela vale para todas as telas, por isso fica em `web/css/impressao.css` (fora de
  `base/`, porque precisa vir depois das páginas), importado **por último** em `web/css/main.css`. A
  exceção fica escrita no `CLAUDE.md` (seção 5), no `README.md` e no roadmap (ficha N22, que hoje cita
  `web/css/base/impressao.css`).
- Funciona igual nos modos local e publicado. No publicado, a exportação de fichas continua bloqueada pelo
  servidor (403) e a imagem não pode mostrar nada que a tela não mostra.
- Antes de cada commit: `uv run pytest` e `uv run ruff check .` passando. Mensagens em português, título
  no imperativo, corpo com o problema que o usuário via. Um assunto por commit.
- Fora do escopo (YAGNI): imagem do mapa (é SVG próprio, não Plotly; a impressão já o cobre), outros
  formatos além de PNG, streaming no servidor, relatório em PDF montado no servidor (fica para a N27).

## Foco da revisão

1. **Erro do servidor ou de rede na exportação** (403 de fichas no modo publicado, 400 de filtro inválido,
   servidor fechado): a mensagem aparece em português junto aos botões, e todos os controles voltam ao
   normal. Tarefa 1 (`test_baixar_erro_403`, `test_baixar_erro_de_rede`).
2. **Clique duplo, ou clique em outra opção enquanto prepara:** só um download, e todos os controles de
   exportação ficam desabilitados durante a preparação. Tarefa 1 (`test_baixar_dois_cliques_um_download`).
3. **Gráfico escondido por privacidade** (curva semanal e mês de um município no modo publicado): o botão
   "Salvar imagem" não aparece. Tarefa 2 (estático + conferência com `--dump-dom`).
4. **Imagem ou PDF sem contexto:** o PNG ou PDF solto precisa dizer o que é, de onde, de quando, o que foi
   contado (confirmados, prováveis ou notificações), por qual município (residência ou notificação), com
   quais filtros de sexo e faixa etária, a fonte e a data dos dados. Tarefa 2 (`recorteTexto`) e Tarefa 3
   (cabeçalho e rodapé impressos).
5. **Imprimir no tema escuro ou cancelar a impressão:** sai sempre no claro, com fundo branco e texto escuro
   mesmo que o navegador ignore as cores de fundo. Depois de imprimir ou cancelar, a tela volta ao tema e
   ao tamanho de antes. Tarefa 3.

---

### Tarefa 1: Aviso "Preparando o arquivo..." na exportação

**Arquivos:**
- Criar: `web/js/nucleo/arquivo.js` (funções puras, **sem nenhum `import`**)
- Modificar: `web/js/nucleo/api.js` (`baixar`; o arquivo continua sem `import`, para rodar no `node`)
- Modificar: `web/js/componentes/cabecalho.js:24-31` (área de aviso em `.cabecalho-acoes`) e `:52-61` (`ligarExportar`)
- Modificar: `web/js/paginas/mapa.js:91` (botão `#exp-mun`)
- Modificar: `web/css/componentes/botoes.css` (estado ocupado e aviso de erro)
- Testar: criar `tests/test_arquivo_js.py` e `tests/test_baixar_js.py`; acrescentar em `tests/test_interface.py`

**Interfaces:**
- Produz: `nomeDoAnexo(cabecalho: string | null, padrao: string): string` em `nucleo/arquivo.js`. Lê só
  `filename="..."`, o único formato que `sinan/api/respostas.py:56` envia.
- Produz: `async baixar(caminho: string, botao: HTMLElement): Promise<void>` em `nucleo/api.js`.
- Produz (constante em `api.js`): `CONTROLES_EXPORTAR = "#exportar-btn, [data-exportar], #exp-mun"`.
- Produz (marcação): `<p class="aviso-exportar" role="alert" aria-live="assertive"></p>` dentro de
  `.cabecalho-acoes`. Todas as telas com exportação (cabeçalho, Dados, Mapa) têm esse cabeçalho.

- [ ] **Passo 1: testes que falham**

`tests/test_arquivo_js.py`, no molde de `tests/test_variacao_js.py` (copia o módulo para `.mjs`,
`pytestmark` com `skipif` quando não há node fora da CI, e `test_modulo_nao_importa_nada`):

```python
def test_nome_do_anexo_entre_aspas(js):
    assert js('nomeDoAnexo(\'attachment; filename="sinan_DENG_2020-2024.csv"\', "x")') == "sinan_DENG_2020-2024.csv"

@pytest.mark.parametrize("nome", ["sinan_DENG_2020-2024.xlsx", "sinan_DENG_2020-2024.csv",
                                  "sinan_DENG_2020-2024_completo.csv", "sinan_DENG_2020-2024_municipios.csv"])
def test_nome_do_anexo_quatro_formatos(js, nome):
    assert js(f'nomeDoAnexo(\'attachment; filename="{nome}"\', "x")') == nome

def test_nome_do_anexo_sem_cabecalho(js):
    assert js('nomeDoAnexo(null, "exportacao.csv")') == "exportacao.csv"
```

`tests/test_baixar_js.py`: roda `api.js` copiado para `.mjs` no `node` com objetos falsos instalados em
`globalThis` **antes** do `import` dinâmico:
- `fetch`: devolve a resposta programada no teste (`{ok, status, headers.get, blob(), json()}`) ou rejeita;
- `document.querySelectorAll(CONTROLES_EXPORTAR)`: devolve dois botões falsos (`disabled`, `innerHTML`,
  `setAttribute`, `removeAttribute`);
- `document.querySelector(".aviso-exportar")`: devolve um objeto com `textContent`;
- `document.createElement("a")`: conta os `click()` e guarda o `download`;
- `URL.createObjectURL` e `URL.revokeObjectURL`: contam as chamadas;
- `setTimeout`: executa na hora.

O script imprime um JSON com `{fetches, cliques, download, revogados, aviso, botoes: [{disabled, innerHTML, ariaBusy}]}`.

```python
def test_baixar_dois_cliques_um_download(rodar):
    r = rodar(resposta=OK_CSV, acao="await Promise.all([baixar(URL, b1), baixar(URL, b2)])")
    assert r["fetches"] == 1 and r["cliques"] == 1
    assert r["download"] == "sinan_DENG_2020-2024.csv"

def test_baixar_desabilita_todos_os_controles_durante(rodar):
    r = rodar(resposta=PENDENTE, acao="baixar(URL, b1); await 0")
    assert all(b["disabled"] and b["ariaBusy"] == "true" for b in r["botoes"])
    assert "Preparando o arquivo..." in r["botoes"][0]["innerHTML"]

def test_baixar_restaura_e_libera_url(rodar):
    r = rodar(resposta=OK_CSV, acao="await baixar(URL, b1)")
    assert r["revogados"] == 1
    assert all(not b["disabled"] and b["ariaBusy"] is None and b["innerHTML"] == "ORIGINAL" for b in r["botoes"])

@pytest.mark.parametrize("status,erro", [(403, "Disponível só no painel instalado"), (400, "Agravo inválido")])
def test_baixar_erro_http(rodar, status, erro):
    r = rodar(resposta={"status": status, "json": {"erro": erro}}, acao="await baixar(URL, b1)")
    assert r["aviso"] == f"Não foi possível preparar o arquivo: {erro}"
    assert r["cliques"] == 0 and all(not b["disabled"] for b in r["botoes"])

def test_baixar_erro_500_sem_mensagem(rodar):
    r = rodar(resposta={"status": 500, "json": None}, acao="await baixar(URL, b1)")
    assert r["aviso"] == "O servidor encontrou um erro ao preparar a exportação."

def test_baixar_erro_de_rede(rodar):
    r = rodar(resposta="REJEITA", acao="await baixar(URL, b1)")
    assert r["aviso"] == "Não foi possível conectar ao servidor."
    assert all(not b["disabled"] for b in r["botoes"])

def test_baixar_limpa_aviso_antigo(rodar):
    r = rodar(resposta=OK_CSV, aviso_inicial="erro anterior", acao="await baixar(URL, b1)")
    assert r["aviso"] == ""
```

(Os nomes `test_baixar_erro_403` e `test_baixar_erro_de_rede` do Foco da revisão são os casos
parametrizados acima.) Em `tests/test_interface.py`:

```python
def test_ficha_completa_baixa_direto():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    assert '"csv_completo"' in cab and "window.location" in cab  # arquivo grande não passa pela memória

def test_cabecalho_tem_area_de_aviso():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    assert 'class="aviso-exportar" role="alert"' in cab

def test_todo_baixar_passa_o_botao():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert ', $("#exportar-btn", raiz)' in cab and ', $("#exp-mun"))' in mapa
```

- [ ] **Passo 2: rodar e ver falhar.** `uv run pytest tests/test_arquivo_js.py tests/test_baixar_js.py tests/test_interface.py -k "anexo or baixar or aviso or completa" -v` → FAIL.

- [ ] **Passo 3: implementar.**
  - `nomeDoAnexo`: extrai o nome de `filename="..."`; sem cabeçalho ou sem nome, devolve `padrao`.
  - `baixar(caminho, botao)`:
    1. Trava de módulo: `let ocupado = false`, e `if (ocupado) return`.
    2. Limpa o `.aviso-exportar`.
    3. Em **todos** os `CONTROLES_EXPORTAR`: `disabled = true` e `aria-busy="true"`.
    4. No `botao`: guarda o `innerHTML` e troca o conteúdo por `<span aria-live="polite">Preparando o arquivo...</span>`.
    5. `fetch`. Se `!r.ok`, o aviso recebe `` `Não foi possível preparar o arquivo: ${erro}` `` quando o
       JSON traz `erro`; senão, "O servidor encontrou um erro ao preparar a exportação.". Se o `fetch`
       rejeitar, o aviso recebe "Não foi possível conectar ao servidor.".
    6. Com resposta boa: `r.blob()` → `<a download=nomeDoAnexo(r.headers.get("Content-Disposition"), "exportacao")>`
       com `URL.createObjectURL`, `click()` e `URL.revokeObjectURL` num `setTimeout`.
    7. No `finally`: restaura o conteúdo do botão, reabilita todos os controles, tira o `aria-busy` e faz `ocupado = false`.
  - `ligarExportar`:
    - opção `csv_completo`: `window.location = url`, com o comentário
      `// shortcut: ficha completa baixa direto, sem aviso de andamento (pode não caber na memória do navegador); com streaming no servidor, passar por baixar()`;
    - opções do menu: `baixar(url, $("#exportar-btn", raiz))` (o botão visível depois que o menu fecha);
    - botões soltos (`dados.js`): `baixar(url, b)`.
  - `mapa.js`: `baixar(..., $("#exp-mun"))`.
  - `botoes.css`: `.btn[aria-busy="true"] { cursor: progress; opacity: .75; }` e
    `.aviso-exportar:empty { display: none; }`, com o texto em `var(--erro)` (ou a variável de erro que já
    existir em `tema.css`).

- [ ] **Passo 4: rodar e ver passar.** Mesmo comando → PASS. Depois `uv run pytest` e `uv run ruff check .`.

- [ ] **Passo 5: conferir no navegador.** Subir o servidor numa porta separada e com tempo limite
  (`timeout 120 .venv/bin/python -c "import sys; sys.path.insert(0,'.'); import uvicorn; from sinan.api import app; uvicorn.run(app, host='127.0.0.1', port=8599, log_level='warning')"`).
  Em `#/dados`, exportar nos quatro formatos: o botão mostra "Preparando o arquivo...", os outros ficam
  desabilitados e o arquivo chega com o nome certo. Com `SINAN_MODO=publico`, rodar `baixar("/api/exportar?formato=csv&...", botao)`
  pelo console e conferir a mensagem do 403 junto aos botões.

- [ ] **Passo 6: commit.**

```bash
git add web/js/nucleo/arquivo.js web/js/nucleo/api.js web/js/componentes/cabecalho.js web/js/paginas/mapa.js \
        web/css/componentes/botoes.css tests/test_arquivo_js.py tests/test_baixar_js.py tests/test_interface.py
git commit -m "Mostra \"Preparando o arquivo...\" durante a exportação" -m "Ao exportar, nada mudava na tela até o download começar; a pessoa clicava de novo achando que não tinha funcionado, e um erro do servidor abria uma página com código. Agora o botão mostra o andamento, os outros botões de exportar ficam travados até terminar e o erro aparece em português junto aos botões."
```

---

### Tarefa 2: Botão "Salvar imagem" nos gráficos

**Arquivos:**
- Modificar: `web/js/nucleo/arquivo.js` (nova função pura `nomeDaImagem`)
- Modificar: `web/js/nucleo/filtros.js` (nova `recorteTexto`)
- Modificar: `web/js/componentes/graficos.js` (`plot` devolve a promessa e revela o botão depois de desenhar; nova `salvarImagem`)
- Modificar: `web/js/main.js` (um único ouvinte de clique para `[data-imagem]`)
- Modificar: `web/js/paginas/visao.js:14-22` (botões nos 3 cartões; nomes da faixa e da mediana em `curvaSemanal`)
- Modificar: `web/js/paginas/perfil.js:22-24` (botão no cartão da pirâmide)
- Modificar: `web/js/nucleo/icones.js` (ícone `imagem`)
- Modificar: `web/css/base/base.css` (`[hidden] { display: none !important; }`)
- Modificar: `web/css/componentes/graficos.css` (botão pequeno no título do cartão)
- Testar: `tests/test_arquivo_js.py`, `tests/test_interface.py`

**Interfaces:**
- Consome: `css(nome)` e `esc` de `nucleo/util.js`; `agravoAtual()`, `areaNome()`, `periodoTexto()`, `termo()` de `nucleo/filtros.js`.
- Produz: `nomeDaImagem(titulo: string, recorte: string): string` em `nucleo/arquivo.js`.
- Produz: `recorteTexto(): string` em `nucleo/filtros.js`. Partes separadas por `" · "`, nesta ordem:
  1. agravo, área e período;
  2. `cap(termo())` (ex.: "Casos confirmados");
  3. "Por município de residência" ou "Por município de notificação" (`estado.f.local` = `res`/`not`);
  4. só quando preenchidos: `` Sexo: ${...} `` (com "Ignorado" → "Não informado", o mesmo mapa `SEXOS`
     de `componentes/filtros.js`, que passa para `nucleo/filtros.js` e é exportado) e
     `` Faixa etária: ${f.faixa.join(", ")} anos ``.
- Produz: `plot(el, traces, layout): Promise` em `componentes/graficos.js` (devolve a promessa de
  `Plotly.react`; quando ela resolve, faz `document.querySelector(\`[data-imagem="${el.id}"]\`)?.removeAttribute("hidden")`).
- Produz: `async salvarImagem(el: HTMLElement, titulo: string): Promise<void>` em `componentes/graficos.js`.
- Produz (marcação): `<button class="btn-icone" data-imagem="<id do gráfico>" hidden title="Salvar este gráfico como imagem (PNG)" aria-label="Salvar este gráfico como imagem (PNG)">`
  dentro de `.card-titulo`. O roteador remonta a tela a cada troca de filtro, então um gráfico trocado
  pelo aviso de privacidade nunca chega a revelar o botão.

- [ ] **Passo 1: testes que falham**

```python
# tests/test_arquivo_js.py
def test_nome_da_imagem(js):
    assert js('nomeDaImagem("Casos por semana epidemiológica", "Dengue · Roraima (RR) · 2020 a 2024")') \
        == "casos-por-semana-epidemiologica-dengue-roraima-rr-2020-a-2024.png"

def test_nome_da_imagem_vazio(js):
    assert js('nomeDaImagem("", "")') == "grafico.png"

def test_nome_da_imagem_limita_tamanho(js):
    assert len(js('nomeDaImagem("a".repeat(300), "")')) <= 124  # 120 + ".png"
```

```python
# tests/test_interface.py
def test_graficos_tem_botao_de_imagem():
    visao = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    perfil = (WEB / "js/paginas/perfil.js").read_text(encoding="utf-8")
    for g in ("g-semana", "g-ano", "g-mes"):
        assert f'data-imagem="{g}"' in visao, g
    assert 'data-imagem="g-pir"' in perfil

def test_botao_imagem_so_aparece_depois_de_desenhar():
    graf = (WEB / "js/componentes/graficos.js").read_text(encoding="utf-8")
    trecho = graf[graf.index("export function plot"):graf.index("export function limparGraficos")]
    assert "return Plotly.react" in trecho and ".then(" in trecho and 'removeAttribute("hidden")' in trecho
    # sem esta regra, um display: da classe do botão venceria o atributo hidden
    assert "[hidden] { display: none !important; }" in (WEB / "css/base/base.css").read_text(encoding="utf-8")
    for arq in ("paginas/visao.js", "paginas/perfil.js"):
        texto = (WEB / "js" / arq).read_text(encoding="utf-8")
        assert all(" hidden" in m for m in re.findall(r"<button[^>]*data-imagem[^>]*>", texto)), arq

def test_graficos_ocultos_por_privacidade_nao_chamam_plot():
    visao = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    # nos ramos de privacidade o gráfico vira texto; só plot() revela o botão
    oculto_semana = visao[visao.index("if (d.contagens_ocultas)"):visao.index('plot($("#g-ano")')]
    assert 'plot($("#g-semana")' not in oculto_semana
    assert 'if (d.mes) plot($("#g-mes")' in visao

def test_imagem_leva_titulo_recorte_fonte_data_e_legenda():
    graf = (WEB / "js/componentes/graficos.js").read_text(encoding="utf-8")
    trecho = graf[graf.index("export async function salvarImagem"):]
    assert "Plotly.toImage" in trecho and "structuredClone(el.layout)" in trecho and "structuredClone(el.data)" in trecho
    assert "recorteTexto()" in trecho and "Fonte" in trecho and "atualizado_em" in trecho
    assert "paper_bgcolor" in trecho and "showlegend" in trecho

def test_recorte_tem_todos_os_filtros():
    filtros = (WEB / "js/nucleo/filtros.js").read_text(encoding="utf-8")
    trecho = filtros[filtros.index("export function recorteTexto"):]
    for parte in ("termo()", "residência", "notificação", "Sexo:", "Faixa etária:"):
        assert parte in trecho, parte

def test_curva_semanal_nomeia_faixa_e_mediana():
    visao = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    assert 'name: "Faixa histórica"' in visao and 'name: "Mediana"' in visao

def test_um_unico_ouvinte_de_imagem():
    main = (WEB / "js/main.js").read_text(encoding="utf-8")
    assert "[data-imagem]" in main and "salvarImagem" in main
```

- [ ] **Passo 2: rodar e ver falhar.** `uv run pytest tests/test_arquivo_js.py tests/test_interface.py -k "imagem or mediana or recorte or privacidade" -v` → FAIL.

- [ ] **Passo 3: implementar.**
  - `nomeDaImagem`:
    1. junta `titulo` e `recorte`;
    2. tira os acentos (`normalize("NFD")` + remover `\p{M}`) e passa para minúsculas;
    3. troca tudo que não é `[a-z0-9]` por `-`, junta os hífens repetidos e apara os das pontas;
    4. corta em 120 caracteres; se ficar vazio, usa `"grafico"`;
    5. acrescenta `.png`.
  - `recorteTexto`: conforme o bloco Interfaces.
  - `salvarImagem(el, titulo)`: se `!el.data`, não faz nada.
    - `layout = structuredClone(el.layout)` e `data = structuredClone(el.data)`. A cópia é profunda porque
      mexer em `margin` de uma cópia rasa mudaria o gráfico da tela.
    - Título: `title.text = "<b>título</b><br><sup>recorte<br>Fonte: fonte · Dados atualizados em dd/mm/aaaa</sup>"`.
      A fonte é `agravoAtual().fonte || "SINAN / DATASUS"`. A data vem de `estado.meta.atualizado_em`,
      com `toLocaleDateString("pt-BR")` como em `htmlRodape`, e some quando não houver data. Os textos
      passam por `esc`.
    - Fundo: `paper_bgcolor` e `plot_bgcolor` = `css("--card")`. Margem: `margin.t` + 90.
    - Legenda: `showlegend` verdadeiro só quando há mais de uma série com `name` e `showlegend !== false`.
      Nesse caso, legenda horizontal abaixo do eixo (`legend: { orientation: "h", y: -0.25 }`) e `margin.b` + 40.
    - Tamanho: `width = Math.max(el.clientWidth, 900)` e `height = el.clientHeight + 90` (+ 40 com legenda).
    - `await Plotly.toImage({ data, layout }, { format: "png", width, height, scale: 2 })`. O `dataURL` vai
      para um `<a download=nomeDaImagem(titulo, recorteTexto())>`.
  - `main.js`: `document.addEventListener("click", ...)` para `e.target.closest("[data-imagem]")`. O
    gráfico é achado pelo id, e o título pelo `h2` do mesmo `.card` (`textContent`).
  - `visao.js`:
    - botões nos 3 cartões, dentro de `.card-titulo`. Os cartões `g-ano` e `g-mes` passam a ter
      `<div class="card-titulo"><h2 ...>...</h2>botão</div>`;
    - em `curvaSemanal`, a série `q3` ganha `name: "Faixa histórica"` e perde `showlegend: false`;
    - a da mediana ganha `name: "Mediana"` e perde `showlegend: false`;
    - a `q1` continua com `showlegend: false`;
    - na tela nada muda, porque `layoutBase` já tem `showlegend: false`.
  - `perfil.js`: botão no `.card-titulo` da pirâmide. A pirâmide não tem ramo de privacidade hoje
    (`perfil.js:42` só oculta as listas de barras), então o botão sempre aparece com o gráfico.
  - `icones.js`: ícone `imagem` (moldura com montanha, no mesmo traço dos demais).
  - `graficos.css`: `.btn-icone` pequeno, sem borda, com:
    - `color: var(--text-2)`;
    - `:hover` com `var(--card-2)`;
    - `:focus-visible` com contorno `var(--accent)`.

- [ ] **Passo 4: rodar e ver passar.** Mesmo comando → PASS. Depois `uv run pytest` e `uv run ruff check .`.

- [ ] **Passo 5: conferir no navegador** (servidor na porta 8599, como na Tarefa 1):
  - Em `#/visao-geral` e `#/perfil`, nos temas claro e escuro, salvar cada gráfico e abrir os PNG. Conferir:
    - título; recorte com contagem, local, sexo e faixa quando filtrados;
    - fonte e data dos dados;
    - legenda com os anos, a faixa e a mediana na curva semanal;
    - fundo opaco legível;
    - o gráfico da tela com o mesmo tamanho e as mesmas margens depois do clique.
  - Privacidade: com `SINAN_MODO=publico` e um município no link, rodar
    `timeout 30 google-chrome --headless --disable-gpu --virtual-time-budget=8000 --dump-dom "http://127.0.0.1:8599/#/visao-geral?...&mun=<cod6>" | grep -o '<button[^>]*data-imagem[^>]*>'`.
    Esperado: `g-semana` e `g-mes` com `hidden`, `g-ano` sem `hidden`. No modo local, o mesmo comando
    mostra os três sem `hidden`.

- [ ] **Passo 6: commit.**

```bash
git add web/js/nucleo/arquivo.js web/js/nucleo/filtros.js web/js/componentes/filtros.js web/css/base/base.css \
        web/js/componentes/graficos.js web/js/main.js web/js/paginas/visao.js web/js/paginas/perfil.js \
        web/js/nucleo/icones.js web/css/componentes/graficos.css tests/test_arquivo_js.py tests/test_interface.py
git commit -m "Adiciona botão para salvar cada gráfico como imagem" -m "Para levar um gráfico a uma reunião ou boletim era preciso capturar a tela, e a captura não dizia o recorte. Agora cada gráfico tem \"Salvar imagem\", que gera um PNG com o título, o recorte completo (agravo, área, período, o que foi contado, residência ou notificação, sexo e faixa etária), a fonte, a data dos dados e a legenda."
```

---

### Tarefa 3: Impressão e PDF limpos da tela

**Arquivos:**
- Criar: `web/css/impressao.css`
- Modificar: `web/css/main.css` (importar `impressao.css` como **última** linha)
- Modificar: `web/css/base/tema.css` (o bloco `[data-theme="dark"]` passa para dentro de `@media screen`)
- Modificar: `web/js/componentes/cabecalho.js`:
  - botão "Imprimir" em `.cabecalho-acoes`;
  - subtítulo com `recorteTexto()`;
  - `htmlRodape` com a nota e a data juntas, mais a fonte só na impressão.
- Modificar: `web/js/componentes/graficos.js` (`redesenhar` devolve promessa; nova `redimensionarGraficos`)
- Modificar: `web/js/paginas/visao.js`, `web/js/paginas/perfil.js` (a função registrada em `definirRedesenho` devolve as promessas de `plot`)
- Criar: `web/js/nucleo/impressao.js` (`imprimir`, `prepararImpressao`, `restaurarImpressao`)
- Modificar: `web/js/main.js` (Ctrl+P/Cmd+P, `beforeprint`, `afterprint`)
- Modificar: `web/js/nucleo/icones.js` (ícone `imprimir`)
- Modificar: `CLAUDE.md` (seção 5, linha de `web/css/`), `README.md` (arquitetura) e
  `docs/analise/2026-11-analise-e-roadmap.md:691` (`web/css/base/impressao.css` → `web/css/impressao.css`)
- Testar: `tests/test_interface.py`, `tests/test_tema.py`

**Interfaces:**
- Consome: `redesenhar()` e `aplicarTema`/estado do tema de `main.js` (ler `document.documentElement.dataset.theme`); `recorteTexto()` (Tarefa 2).
- Produz: `redesenhar(): Promise` (devolve `_redesenhar?.()`) e
  `redimensionarGraficos(): Promise` = `Promise.all(graficos.map((g) => Plotly.Plots.resize(g)))` em `componentes/graficos.js`.
- Produz, em `nucleo/impressao.js`:
  - `async prepararImpressao(): Promise<void>`: guarda o tema atual, põe `dataset.theme = "light"` (sem
    gravar a escolha) e a classe `imprimindo` no `<html>`; depois `await redesenhar()` e
    `await redimensionarGraficos()`. Se já estiver preparada, não faz nada;
  - `async restaurarImpressao(): Promise<void>`: o inverso, e só se estiver preparada;
  - `async imprimir(): Promise<void>`: `await prepararImpressao()`, depois `window.print()`.
    A restauração fica no `afterprint`, que o navegador dispara também quando a pessoa cancela.

- [ ] **Passo 1: testes que falham**

```python
def test_impressao_importada_por_ultimo():
    linhas = [l for l in (WEB / "css/main.css").read_text(encoding="utf-8").splitlines() if l.startswith("@import")]
    assert linhas[-1] == '@import url("impressao.css");'

def test_impressao_esconde_o_que_nao_e_conteudo():
    css = (WEB / "css/impressao.css").read_text(encoding="utf-8")
    assert "@media print" in css and "@page" in css and ".imprimindo" in css
    for sel in (".sidebar", ".menu-abrir", ".cabecalho-acoes", ".filtros", ".tooltip", "[data-imagem]"):
        assert sel in css, sel
    assert "print-color-adjust: exact" in css

def test_impressao_nao_prende_tabelas_longas():
    css = (WEB / "css/impressao.css").read_text(encoding="utf-8")
    assert ".card:has(.js-plotly-plot)" in css and "break-inside: avoid" in css
    assert "thead { display: table-header-group; }" in css and "tr { break-inside: avoid; }" in css
    assert not re.search(r"(^|\s)\.card\s*\{[^}]*break-inside:\s*avoid", css)  # cartão genérico pode quebrar

def test_tema_escuro_nao_vale_no_papel():
    tema = (WEB / "css/base/tema.css").read_text(encoding="utf-8")
    assert re.search(r'@media screen\s*\{\s*\[data-theme="dark"\]', tema)

def test_cabecalho_tem_imprimir_e_recorte_completo():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    assert "imprimir()" in cab and "Imprimir" in cab and "recorteTexto()" in cab

def test_rodape_impresso_tem_fonte_nota_e_data():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    trecho = cab[cab.index("export function htmlRodape"):]
    assert "so-impressao" in trecho and "Fonte:" in trecho
    assert "esquerda || quando" not in trecho  # a nota do mapa não pode apagar a data dos dados

def test_impressao_prepara_antes_de_imprimir():
    imp = (WEB / "js/nucleo/impressao.js").read_text(encoding="utf-8")
    trecho = imp[imp.index("export async function imprimir"):]
    assert trecho.index("await prepararImpressao()") < trecho.index("window.print()")
    prep = imp[imp.index("export async function prepararImpressao"):imp.index("export async function restaurarImpressao")]
    assert "await redesenhar()" in prep and "await redimensionarGraficos()" in prep
    assert '"light"' in prep and "aplicarTema" not in prep and "localStorage" not in prep

def test_ctrl_p_e_menu_do_navegador():
    main = (WEB / "js/main.js").read_text(encoding="utf-8")
    assert "preventDefault" in main and '"p"' in main and "metaKey" in main
    assert "beforeprint" in main and "afterprint" in main and "restaurarImpressao" in main
    assert "shortcut:" in main  # o limite do menu do navegador fica registrado
```

`tests/test_tema.py` continua passando: `_tema('[data-theme="dark"]')` acha o bloco também dentro de
`@media screen`. Rodar para conferir.

- [ ] **Passo 2: rodar e ver falhar.** `uv run pytest tests/test_interface.py tests/test_tema.py -k "impressao or imprimir or rodape or tema or ctrl" -v` → FAIL nos novos.

- [ ] **Passo 3: implementar.**
  - **`impressao.css`.** `@page { size: A4; margin: 12mm; }`. As regras de disposição valem para
    `@media print` **e** para `html.imprimindo` (a preparação na tela). Comentário no arquivo: as duas
    listas precisam ficar iguais.
    - esconder `.sidebar`, `.sidebar-fundo`, `.menu-abrir`, `.cabecalho-acoes`, `.filtros`, `.tooltip`,
      `.suspenso-menu`, `[data-imagem]` e a caixa "Mostrar anos anteriores" (`label:has(#anos-ant)`);
    - `.layout { display: block }`;
    - `.conteudo { padding: 0 }`, e em `html.imprimindo .conteudo { width: 186mm }` (A4 menos as margens
      de 12 mm). É isso que dá a largura real ao `Plots.resize`;
    - `.grade { grid-template-columns: 1fr }` (um cartão por linha).

    Só em `@media print`:
    - `.so-impressao { display: inline }` (na tela, `.so-impressao { display: none }`, fora do `@media`);
    - quebras de página:
      - `.card { box-shadow: none }`;
      - `.card:has(.js-plotly-plot), .card:has(svg.mapa), .kpis { break-inside: avoid }`;
      - `thead { display: table-header-group; }` e `tr { break-inside: avoid; }`;
      - `h1, h2 { break-after: avoid }`;
    - `* { print-color-adjust: exact; -webkit-print-color-adjust: exact }` (mantém as cores de mapa,
      barras e faixas quando o navegador deixa);
    - `body, .card { background: #fff; color: var(--text) }`, para ficar legível mesmo sem os fundos.
      `#fff` é a mesma cor de `--card` no claro; usar `var(--card)` se o reviewer preferir.
  - **`tema.css`.** Envolver o bloco `[data-theme="dark"] { ... }` em `@media screen { ... }`. No papel,
    valem sempre as variáveis claras de `:root`, mesmo pelo menu do navegador e sem nenhum JS.
  - **`cabecalho.js`.**
    - O subtítulo passa a ser `esc(recorteTexto())`. Na tela, também mostra contagem, local, sexo e faixa;
      no papel, substitui a barra de filtros, que não é impressa.
    - Em `.cabecalho-acoes`, antes de "Copiar link":
      `<button class="btn" id="imprimir" title="Imprime a tela ou salva em PDF">${ico("imprimir")}Imprimir</button>`,
      com `onclick = () => imprimir()` em `ligarExportar`.
    - `htmlRodape(esquerda)`: o lado esquerdo vira `[esquerda, quando].filter(Boolean).join(" · ")` (no
      mapa, a nota e a data aparecem juntas), mais
      `<span class="so-impressao"> · Fonte: ${esc(agravoAtual()?.fonte || "SINAN / DATASUS")}</span>`.
  - **`graficos.js`, `visao.js` e `perfil.js`.** Conforme o bloco Interfaces. As funções `desenhar`
    registradas devolvem `Promise.all([...])` das chamadas de `plot`.
  - **`main.js`.**
    - `keydown`: com `(e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "p"`, faz `e.preventDefault()`
      e `imprimir()`.
    - `beforeprint`, **síncrono**, para a impressão pelo menu do navegador: se não estiver preparada,
      põe o tema claro e a classe `imprimindo` e chama `redesenhar()` sem `await`. O `Plotly.react` desses
      gráficos simples desenha na mesma chamada. Comentário:
      `// shortcut: pelo menu do navegador não dá para esperar o Plotly; as cores saem certas, a largura pode ficar a da tela. Botão e Ctrl+P esperam tudo.`
    - `afterprint`: `restaurarImpressao()`.
  - **Documentação.** No `CLAUDE.md` e no `README.md`, na descrição de `web/css/`, acrescentar "exceto
    `impressao.css`, importado por último, que reúne as regras de impressão de todas as telas". No roadmap,
    trocar o caminho na ficha N22.

- [ ] **Passo 4: rodar e ver passar.** Mesmo comando → PASS. Depois `uv run pytest` e `uv run ruff check .`.

- [ ] **Passo 5: conferir o PDF** (servidor na porta 8599).
  - **Automático:** gerar `--print-to-pdf` em `/tmp/claude-1000/s/228799751568/scratchpad/` para
    `#/visao-geral`, `#/mapa`, `#/perfil` e `#/dados`, com `?tema=dark` e com filtro de sexo e faixa no
    link. Comando: `timeout 40 google-chrome --headless --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 --print-to-pdf=<arquivo>.pdf "<url>"`.
    Abrir cada PDF e conferir:
    - fundo branco e texto escuro mesmo com `?tema=dark` (o caminho de CSS puro, sem a preparação);
    - sem menu, filtros nem botões;
    - recorte completo no topo;
    - fonte e data no rodapé, e no mapa a nota junto da data;
    - tabela longa (Dados ou Mapa com UF grande) continuando na página seguinte, com o cabeçalho repetido;
    - gráficos sem corte.
  - **À mão, no Chrome normal** (é o caminho do usuário; o Chrome sem janela não passa pela preparação):
    1. tema escuro → botão Imprimir → a visualização sai clara, com os gráficos na largura da página;
    2. cancelar → a tela volta ao escuro, com o menu e os gráficos no tamanho de antes;
    3. repetir com Ctrl+P;
    4. repetir pelo menu ⋮ → Imprimir: cores certas, e a largura pode ser a da tela (limite registrado);
    5. registrar no PR o que foi visto em cada caso.

- [ ] **Passo 6: commit.**

```bash
git add web/css/impressao.css web/css/main.css web/css/base/tema.css web/js/componentes/cabecalho.js \
        web/js/componentes/graficos.js web/js/nucleo/impressao.js web/js/main.js web/js/paginas/visao.js \
        web/js/paginas/perfil.js web/js/nucleo/icones.js CLAUDE.md README.md \
        docs/analise/2026-11-analise-e-roadmap.md tests/test_interface.py
git commit -m "Adiciona impressão limpa da tela, com opção de salvar em PDF" -m "Imprimir a tela levava o menu, os filtros e os botões para o papel, no tema escuro saía um fundo preto e a fonte dos dados sumia junto com o menu. Agora o botão Imprimir (ou Ctrl+P) prepara a página antes de abrir a impressão: A4, tema claro, gráficos na largura da folha, recorte completo no topo e fonte e data no rodapé. Tabelas longas continuam na página seguinte."
```

---

## Fechamento

- [ ] Chamar o `reviewer` sobre a branch inteira (regra do `CLAUDE.md`, seção 8).
- [ ] `push` e PR para a `develop` só quando o usuário pedir. No corpo: `Fecha #36`, a decisão sobre
  `Plotly.toImage`, o limite da ficha completa e da impressão pelo menu do navegador, e o que foi visto
  nas conferências visuais (Tarefa 2, passo 5; Tarefa 3, passo 5).
