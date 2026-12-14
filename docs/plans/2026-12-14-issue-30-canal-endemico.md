# Issue #30: fechar o que falta do canal endêmico (D1–D6): plano de implementação

**Goal:** deixar o código 100% de acordo com as decisões D1–D6 da #30 e preparar o material que a
vigilância precisa para validar o método (pendências 1 e 3 do comentário da #30).

**Architecture:** D1–D5 já estão implementados e cobertos por testes (PRs #66, #67, #69; `sinan/api/servicos.py`,
seções "canal endêmico", "alerta por município" e "exige atenção"). A conferência item a item achou **uma
divergência**, em D6 (Tarefa 1). O resto é documentação: a tabela de conformidade, a comparação com um canal
publicado e as perguntas para a vigilância (Tarefa 2), e o registro do estado na #30 e no roadmap (Tarefa 3).

**Tech Stack:** Python 3, DuckDB sobre Parquet, pandas, FastAPI, pytest, ruff.

**Spec:** comentário da #30 (D1–D6, "Limites e validações pendentes"):
https://github.com/Rosialdo/Dashboard-SINAN/issues/30#issuecomment-7119437797. Plano anterior, já executado:
`2026-11-23-exige-atencao.md` (plano local, não versionado).

## Conferência D1–D6 contra o código (feita para este plano)

| Decisão | Onde está | Situação |
|---|---|---|
| D1 quartis lineares, até 7 anos, mínimo 5 válidos, sem faixa zero inventada | `servicos.anos_do_canal`, `faixa_esperada`, `canal_endemico` (`CANAL_ANOS`, `CANAL_MINIMO`) | ok |
| D2 exclusão por série, 1,5 × mediana dos candidatos, uma passagem, mediana 0 não exclui | `anos_do_canal` (`CANAL_EPIDEMICO`) | ok |
| D3 ano Y coberto com Y e Y+1 baixados; área = todas as UFs ou `BR`; município = UF dele | `anos_epi_cobertos`, `cq.anos_notificacao_cobertos`, `alerta_municipios` (`por_uf`) | ok |
| D4 acima > Q3, abaixo < Q1, empate = dentro, `faixa_zero` com explicação na tela | `nivel_alerta`; textos em `mapa.js:27` e `atencao.js:37-39` | ok |
| D5 Partes B e C com `situacao <> 'Descartado'`; Parte A com a contagem da tela; API diz `nao_descartadas` | `contagem="provaveis"` em `alerta_municipios`/`atencao_item`; `contagem_alerta`/`contagem` nas respostas | ok |
| D6 em aberto > 60 dias, sem `DT_ENCERRA`, `null` quando não se aplica, janela do ano anterior (+ seguinte na semana 53) | `cq.em_aberto_60`, `cq.classificacao_disponivel`, `servicos.janela_pendencias` | **diverge** (abaixo); depois da Tarefa 1, "ok, com interpretação a validar" |

**A divergência em D6.** `processar.derivar` marca `situacao = "Notificado"` (e `confirmado = True`) em todo
**lote** de 300 mil linhas em que `CLASSI_FIN` está vazio por inteiro (`processar.py:137,147`). Num agravo com
classificação (dengue, por exemplo), um arquivo pequeno ou recém-publicado em que nenhuma ficha foi encerrada
ainda vira "Notificado". Hoje, `classificacao_disponivel` olha só os anos da janela: se lá só há "Notificado",
devolve `False` e a tela diz "não se aplica"; e `em_aberto_60` não conta essas fichas, que estão, de fato, em
aberto. D6 diz o contrário: "a simples contagem zero de situações diferentes de `Notificado` não prova,
sozinha, que o indicador não se aplica". O teste `test_classificacao_toda_notificado` cobre o caso em que o
agravo **nunca** tem classificação, e esse caso continua valendo.

Duas ressalvas:
- Nos dados locais (DENG 2018–2026, CHIK e ZIKA 2026 de RR) nenhuma ficha está "Notificado". A divergência
  pode acontecer pelo código, mas ainda não apareceu nos dados. O corpo do commit diz isso.
- "Notificado" também aparece quando o arquivo do ano **não tem** a coluna `CLASSI_FIN` (`classi is None`).
  Essas fichas não estão "em aberto": o formulário daquele ano simplesmente não tem a classificação. Por isso a
  correção tira esses anos das duas consultas (`cq.anos_sem_coluna`, `consultas.py:211`). Quando a coluna existe
  mas nunca é preenchida em nenhum ano, a regra continua sem distinguir; isso vira pergunta para a vigilância
  (Tarefa 2).
- Contar "Notificado" como em aberto é uma **interpretação** do último parágrafo de D6 (a letra fala em
  "situação derivada `Em aberto/Ign.`"). O documento da Tarefa 2 registra isso como interpretação a validar.

## Global Constraints

- Mensagens de commit em português, título no imperativo, corpo com o quê e o porquê; sem linha de coautoria
  (instruções do projeto, §1).
- Uma branch por assunto, a partir da `develop`; nada de commit na `develop`/`main`; push e PR só quando o
  usuário pedir (instruções do projeto, §2).
- Antes de cada commit: `uv run pytest` e `uv run ruff check .` passando.
- Os dados salvos não mudam: a correção é na consulta, não em `processar.py` (não obriga ninguém a reprocessar).
- Valores do usuário no SQL sempre como parâmetro `?`.
- A #30 **continua aberta** até a validação pela vigilância local; nada neste plano a fecha.
- Comentar na #30 é publicar (repositório público): só com pedido explícito do usuário.
- Downloads grandes (anos históricos de dengue, centenas de MB): avisar o usuário antes.

## Review Focus

1. **Agravo que nunca teve classificação** (todas as fichas de todos os anos "Notificado", como um agravo cujo
   `CLASSI_FIN` nunca é preenchido) **ou ano cujo arquivo não tem a coluna**: `em_aberto_60` não vira um número
   enorme. Testes na Tarefa 1 (`test_classificacao_toda_notificado`, `test_ano_sem_coluna_classi_fin_fica_fora`).
2. **Ano novo só com fichas sem classificação num agravo que classifica** (dengue em janeiro): o indicador se
   aplica e conta essas fichas. Teste na Tarefa 1.
3. **Agravo `todos_casos`** (hanseníase, tuberculose): continua `null` mesmo com fichas "Notificado" antigas.
   Já coberto por `test_classificacao_todos_casos` e `tests/test_atencao.py:240`; não pode quebrar.
4. **Recorte por município sem fichas**: continua `0` (aplicável), não `null`. Já coberto por
   `test_em_aberto_recorte_vazio_continua_aplicavel`; não pode quebrar.
5. **Fichas "Descartado"/"Confirmado" antigas** (mais de 60 dias): continuam fora da contagem. Já coberto por
   `test_em_aberto_conta_so_sem_classificacao`; não pode quebrar.

---

### Task 1: D6 — fichas sem classificação num lote vazio contam como em aberto

Branch: `git switch -c correcao/em-aberto-sem-classificacao develop`

**Files:**
- Modify: `sinan/consultas.py:261-277` (`classificacao_disponivel`, `em_aberto_60`)
- Modify: `sinan/api/servicos.py:276` (guardar `classificacao_disponivel` no cache)
- Modify: `web/js/paginas/sobre.js:40` (uma frase)
- Test: `tests/test_consultas.py` (`_deng_sintetico`, `:81`, e perto de `test_classificacao_toda_notificado`, `:118`)

**Interfaces:**
- Produces (assinaturas não mudam):
  - `classificacao_disponivel(agravo: str, ano_ini: int, ano_fim: int) -> bool | None`, nesta ordem:
    1. `None` se a janela `ano_ini..ano_fim` não tem fichas (contando **todos** os anos da janela, com ou
       sem a coluna `CLASSI_FIN`);
    2. `False` se o agravo é `todos_casos`, **ou** nenhum ano da janela **que tem fichas** tem a coluna
       `CLASSI_FIN` (um ano ainda não baixado, como o seguinte na semana 53, não conta), **ou**
       nenhuma ficha de um ano com a coluna (em qualquer ano baixado do agravo) saiu de "Notificado";
    3. `True` nos outros casos.
  - `em_aberto_60(f: Filtro, referencia: date) -> int` — conta `situacao IN ('Em aberto/Ign.', 'Notificado')`
    com mais de 60 dias, fora dos anos de `anos_sem_coluna(f.agravo, "CLASSI_FIN")`. Docstring em uma linha:
    nos anos com a coluna, "Notificado" é lote ainda sem nenhuma classificação, isto é, em aberto.
  - Os anos sem a coluna entram nas consultas como `ano NOT IN (?, ...)` (parâmetros, não texto); lista vazia,
    sem a condição. "Nenhum ano da janela com fichas tem a coluna" sai da mesma consulta: o total da janela é
    maior que zero e `count(*) FILTER (WHERE ano BETWEEN ? AND ? AND ano NOT IN (...))` é zero.
  - A resposta passa a depender de todos os anos baixados do agravo, não só da janela (a frase nova do "Sobre"
    diz isso). Como ela lê o agravo inteiro, `servicos.atencao_item` passa a chamá-la por
    `cache.memo(("classificacao", a, ini, fim), lambda: cq.classificacao_disponivel(a, ini, fim))`: a chave
    não leva o recorte, então os recortes do mesmo agravo dividem o resultado, e o cache já se renova quando o
    inventário muda. (O `atencao_item` já fica no cache por recorte; este só evita reler o agravo quando o
    recorte muda.)

- [ ] **Step 1: Ajustar o `_deng_sintetico`** (`tests/test_consultas.py:81`). Hoje ele grava um único
  `x.parquet` sem `CLASSI_FIN`. `anos_sem_coluna` só lê arquivos `DENG_<ano>.parquet`, então hoje devolve `[]`
  por acaso. Passar a gravar **um arquivo por ano**, `DENG_<ano>.parquet` (o nome de `processar.caminho_parquet`),
  com a coluna `CLASSI_FIN = "1"` (o valor não importa para as consultas; a coluna precisa existir). Rodar
  `uv run pytest tests/test_consultas.py -v`: tudo continua PASS (os testes antigos não dependem do nome).

- [ ] **Step 2: Escrever os testes novos** (em `tests/test_consultas.py`)

```python
def test_classificacao_ano_so_notificado_com_outro_ano_classificado(tmp_path, monkeypatch):
    _deng_sintetico(tmp_path, monkeypatch, [(2025, "Confirmado", 400, "140010"), (2026, "Notificado", 90, "140010")])
    assert cq.classificacao_disponivel("DENG", 2026, 2026) is True


def test_em_aberto_conta_lote_sem_classificacao(tmp_path, monkeypatch):
    ref = _deng_sintetico(tmp_path, monkeypatch, [
        (2025, "Confirmado", 400, "140010"),
        (2026, "Notificado", 90, "140010"), (2026, "Notificado", 30, "140010")])
    assert cq.em_aberto_60(cq.Filtro("DENG", 2026, 2026), ref) == 1


def test_ano_sem_coluna_classi_fin_fica_fora(tmp_path, monkeypatch):
    # 2025 com a coluna e classificado; 2026 sem a coluna, tudo "Notificado": não se aplica e não conta
    ref = _deng_sintetico(tmp_path, monkeypatch, [(2025, "Confirmado", 400, "140010"),
                                                  (2026, "Notificado", 90, "140010")])
    (tmp_path / "parquet" / "DENG" / "DENG_2026.parquet").unlink()
    pd.DataFrame({"ano": [2026], "situacao": "Notificado", "confirmado": True,
                  "data_notificacao": pd.Timestamp(ref - timedelta(days=90)), "mun_res": "140010",
                  "uf_res": "RR", "sexo": "Feminino", "faixa_etaria": "20-29",
                  }).to_parquet(tmp_path / "parquet" / "DENG" / "DENG_2026.parquet")
    assert cq.classificacao_disponivel("DENG", 2026, 2026) is False
    assert cq.em_aberto_60(cq.Filtro("DENG", 2026, 2026), ref) == 0
    assert cq.classificacao_disponivel("DENG", 2025, 2026) is True  # a janela tem um ano com a coluna
```

(`pd` e `timedelta` importados no topo do arquivo, se ainda não estiverem; `_fonte` usa `union_by_name=true`,
então os dois esquemas se juntam.) `test_classificacao_toda_notificado` fica como está: é o Review Focus 1.

- [ ] **Step 3: Rodar e ver falhar**

Run: `uv run pytest tests/test_consultas.py -k "classificacao or em_aberto" -v`
Expected: `test_classificacao_ano_so_notificado_com_outro_ano_classificado` FAIL (`False is True`) e
`test_em_aberto_conta_lote_sem_classificacao` FAIL (`0 == 1`). `test_ano_sem_coluna_classi_fin_fica_fora` e os
antigos PASS: ele protege contra a correção ir longe demais.

- [ ] **Step 4: Implementar** em `sinan/consultas.py` as duas funções como no bloco Interfaces. Em
  `classificacao_disponivel`, uma só consulta com três contagens: `count(*) FILTER (WHERE ano BETWEEN ? AND ?)`
  (todos os anos da janela), `count(*) FILTER (WHERE ano BETWEEN ? AND ? AND ano NOT IN (...))` (janela, só
  anos com a coluna) e `count(*) FILTER (WHERE situacao <> 'Notificado' AND ano NOT IN (...))` (agravo
  inteiro, só anos com a coluna). Em
  `servicos.atencao_item`, o `cache.memo` do bloco Interfaces.

- [ ] **Step 5: Ajustar "Sobre os dados"** (`sobre.js:40`): acrescentar "Fichas de um arquivo que ainda não tem
  nenhuma classificação também contam como em aberto." e trocar "ou em que as fichas não trazem classificação"
  por "ou em que nenhuma ficha baixada traz classificação (por isso a resposta pode mudar quando outros anos
  são baixados)".

- [ ] **Step 6: Rodar tudo**

Run: `uv run pytest && uv run ruff check .`
Expected: tudo PASS, inclusive `tests/test_atencao.py` (HANS continua `null`, DENG continua `0`).

- [ ] **Step 7: `reviewer` na mudança; commit**

```bash
git add sinan/consultas.py sinan/api/servicos.py web/js/paginas/sobre.js tests/test_consultas.py
git commit -m "Conta como em aberto as fichas de arquivos ainda sem classificação" -m "Quando um arquivo de um agravo que tem classificação final (dengue, por exemplo) chega sem nenhuma ficha classificada, o processamento grava as fichas como \"Notificado\". A tela Exige atenção diria que a pendência não se aplica e não contaria essas fichas, que estão em aberto. Agora o indicador só não se aplica quando o agravo nunca traz classificação em nenhum ano baixado (decisão D6 da #30). Anos cujo arquivo não tem a classificação ficam fora da conta. Nos dados atuais isso ainda não tinha acontecido."
```

---

### Task 2: Material de validação para a vigilância (pendências 1 e 3)

Branch: `git switch -c feature/validacao-canal-endemico develop` (depois do merge da Tarefa 1, para a tabela
de conformidade dizer "ok" em D6).

**Fonte escolhida:** dengue, RR, 2025, **casos prováveis** (`contagem='provaveis'`, isto é, fichas não
descartadas), com o **boletim de arboviroses da SES-RR** como fonte principal (o de 2025 ou o primeiro de 2026,
que trazem o diagrama de Roraima com série de 5 anos, sem exclusão de anos). A Nota Técnica 01/2023 da
CGARB/Ministério entra como referência de método. Alternativa, se mostrar os valores: Painel de Monitoramento
das Arboviroses – Dengue da CGVS/SESAU-RR. Com DENG 2018–2026 baixado, 2025 está coberto (D3) e **não há
download**. Segundo ano, só se preciso: 2024, que exige DENG 2017 (arquivo nacional: avisar o tamanho antes).

**Files:**
- Create: `scripts/comparar_canal.py` (análise; não é importado pelo painel)
- Create: `tests/test_comparar_canal.py` (carrega o script como `tests/test_consultar_dns.py:13-15`)
- Create: `docs/analise/2026-12-validacao-canal-endemico.md`

**Interfaces:**
- Consumes: `servicos.canal_endemico(f: cq.Filtro, area: tuple[str, ...]) -> tuple[dict | None, str | None]`
  (o `dict` traz `ano`, `anos`, `excluidos`, `semanas` com `sem_epi, q1, mediana, q3`); `cq.por_semana(f)`
  (`ano_epi, sem_epi, casos`); tabela `pop` (`cod6, ano, populacao`, uma linha por município e ano).
- Produces, em `scripts/comparar_canal.py`:
  - `faixa_ministerio(semana: pd.DataFrame, anos: list[int], pop: dict[int, float] | None = None) -> pd.DataFrame`
    → `sem_epi, q1, mediana, q3`, com os parâmetros da NT 01/2023: quartis exclusivos como o `QUARTIL.EXC` da
    planilha (`numpy.quantile(..., method="weibull")`), sem excluir anos. Janela de cinco semanas, decidida
    assim: **em cada ano, média móvel centrada** (a semana, as duas anteriores e as duas seguintes) e só
    depois os quartis entre os anos. A semana 53 vale como a 52 (como no painel); nas semanas 1, 2, 51 e 52 a
    janela não atravessa o ano: a média usa só as semanas que existem dentro dele. Comentário de uma linha no
    código e um parágrafo no documento: "escolha nossa, a confirmar no passo a passo da NT". Com `pop`
    (ano → população), cada valor vira incidência por 100 mil antes dos quartis.
  - `main()` imprime, para DENG/RR/2025/prováveis, um CSV com `sem_epi` e estas séries:
    - painel (D1–D3): `servicos.canal_endemico(cq.Filtro("DENG", 2025, 2025, ufs=("RR",), contagem="provaveis"),
      ("RR",))`; sem faixa, a coluna fica vazia e o motivo vai numa linha de comentário (`# motivo: ...`) antes
      do CSV;
    - painel sem exclusão: a mesma chamada depois de `servicos.CANAL_EPIDEMICO = float("inf")` (só no
      processo do script; o painel não muda);
    - Ministério com 7 anos (2018–2024, como a NT) e com 5 anos (2020–2024, como o boletim da SES-RR), em
      casos e em incidência. A população de RR por ano sai de
      `cq._q("SELECT ano, sum(populacao) p FROM pop WHERE cod6 LIKE ? AND ano BETWEEN ? AND ? GROUP BY 1",
      ["14%", 2018, 2024])`.
  - O script começa com `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`: o projeto tem
    `package = false` (`pyproject.toml:31`), e sem isso `uv run python scripts/comparar_canal.py` não acha
    `sinan`.

- [ ] **Step 1: Conferir os dados locais.**
  `uv run python -c "from sinan import processar; print(sorted(k for k in processar.ler_inventario() if k.startswith('DENG')))"`
  Expected: `DENG_2018` a `DENG_2026` presentes. Faltando algum, parar e avisar o usuário.

- [ ] **Step 2: Testes do script** (`tests/test_comparar_canal.py`), com números feitos à mão:
  - `test_quartil_exc_igual_planilha`: valores 1..7 de uma semana em 7 anos → `q1 == 2`, `mediana == 4`,
    `q3 == 6` (posições (n+1)p do `QUARTIL.EXC`; o linear daria 2,5 e 5,5).
  - `test_janela_de_cinco_semanas`: 7 anos em que só a semana 10 tem casos (10 em todo ano) → semanas 8 a 12
    com `q1 == mediana == q3 == 2` (10 / 5); semanas 7 e 13 com 0.
  - `test_janela_no_inicio_do_ano`: 7 anos com 6 casos só na semana 1 → semana 1 com 2 (média de 1, 2 e 3) e
    semana 3 com 1,2 (média de 1 a 5).
  - `test_sem_excluir_anos`: 5 anos, quatro com 1 caso em toda semana e um com 100 → em toda semana
    `q1 == 1`, `mediana == 1`, `q3 == 50.5` (conferido com `numpy`). O painel tiraria esse ano: com ele fora, a
    faixa seria 1 a 1.
  - `test_incidencia`: com `pop = {ano: 100_000}`, a faixa em incidência é igual à de casos.
  Run: `uv run pytest tests/test_comparar_canal.py -v` → FAIL (script não existe).

- [ ] **Step 3: Escrever `scripts/comparar_canal.py`** como no bloco Interfaces e rodar os testes → PASS.

- [ ] **Step 4: Gerar os números.** Da raiz do repositório:
  `uv run python scripts/comparar_canal.py > <caminho absoluto de um diretório temporário>/canal_rr_2025.csv`
  Expected: cabeçalho e 53 linhas de dados (54 linhas no total), além da linha `# motivo`. A série do painel deve dar `poucos_anos_validos` (achado do PR #66: o limite de
  1,5 × a mediana tira 2019, 2020 e 2024 e sobram 4 anos); se der outra coisa, registrar.

- [ ] **Step 5: Escrever `docs/analise/2026-12-validacao-canal-endemico.md`**, em português simples, com:
  1. **O que o painel faz hoje**: a tabela de conformidade D1–D6 deste plano. D6 aparece como "ok, com
     interpretação a validar": fichas "Notificado" de um ano com a coluna de classificação contam como em aberto.
  2. **Perguntas para a vigilância**, uma por linha, com o efeito de cada resposta no código:
     - O limite de 1,5 × a mediana (D2, `CANAL_EPIDEMICO`) faz sentido para dengue? Para RR 2025 o painel não
       mostra faixa, e a SES-RR publica uma para o mesmo ano, sem excluir anos. A série sem exclusão
       (seção 3) mostra o que o painel daria.
     - Série de 5 anos (SES-RR) ou 7 (`CANAL_ANOS`, Ministério)? Mínimo de 5 (`CANAL_MINIMO`)?
     - Quartis lineares (nosso) ou exclusivos (`QUARTIL.EXC`, Ministério)? Janela de 5 semanas? Casos ou
       incidência?
     - Q3 = 0: um caso já basta para "acima" (D4, `nivel_alerta`)? A NT 01/2023 diz que, onde a doença deixou
       de ocorrer, um único caso pode configurar surto: D4 está alinhada; falta a vigilância confirmar.
     - A contagem dos alertas (não descartadas, D5) e a regra dos 60 dias (D6) estão certas? Fichas de um
       arquivo sem nenhuma classificação contam como em aberto? E num agravo cuja coluna de classificação
       existe mas nunca é preenchida?
  3. **Comparação com a série publicada** (pendência 3), separando método de dados:
     - **Diferenças de método** (lista): quartis lineares × `QUARTIL.EXC`; semana isolada × janela de 5
       semanas; 7 anos com exclusão de epidêmicos × 5 (SES-RR) ou 7 (Ministério) sem exclusão; casos ×
       incidência por 100 mil.
     - **Tabela** semana × (painel; painel sem exclusão; parâmetros do Ministério com 7 e com 5 anos; valores do
       boletim da SES-RR).
     - **Diferenças de dados**: o que sobra entre "parâmetros do Ministério" e o boletim (data dos arquivos,
       notificações tardias, residência × notificação, anos da série).
  4. **O que não está resolvido: contagens pequenas** (pendência 2, item 29, #53). Hoje, no site publicado:
     - com município escolhido, o número por município sai das rotas de alerta (D7);
     - **sem** município escolhido, `casos` e `em_aberto_60` da área saem exatos na tela Exige atenção
       (`servicos.py:303` só os apaga com `restrito`; `tests/test_publicacao.py:301`);
     - o nível e a `faixa_zero` continuam: "acima" com faixa zero revela ao menos 1 caso.

     **Proposta para a decisão da #53** (registrar como proposta, não decisão):
     - Área sem município escolhido (UF ou Brasil): manter o número exato; os microdados do DATASUS são
       públicos e o TabNet já publica o SINAN por município.
     - **Dedução por diferença**: com o município suprimido, o total exato da área e os outros municípios com
       0, o número suprimido sai por subtração (fácil em RR, com 15 municípios e um agravo raro). A regra tem
       de olhar o conjunto, não cada número; o mesmo vale para a `faixa_zero`.
     - Com município escolhido, ou com filtro de sexo ou faixa etária: mostrar "1 a 4" em vez de esconder
       (saber se há caso importa para a vigilância). Na área: exato, salvo quando só um município tem casos.
     - Agravos raros: não mostrar o canal (a NT recomenda a curva epidêmica quando há poucos casos ou casos
       concentrados num período), o que resolve parte da #53 pelo lado epidemiológico.
     - `em_aberto_60` segue a mesma regra num município pequeno: cada ficha em aberto é uma pessoa.

- [ ] **Step 6: Rodar `uv run pytest && uv run ruff check .`; `reviewer` no documento e no script; commit**

```bash
git add scripts/comparar_canal.py tests/test_comparar_canal.py docs/analise/2026-12-validacao-canal-endemico.md
git commit -m "Adiciona o material de validação do canal endêmico para a vigilância" -m "Reúne a conferência das decisões D1-D6 da #30 contra o painel, a comparação da faixa de dengue de RR em 2025 com o boletim da SES-RR e com os parâmetros da Nota Técnica 01/2023 do Ministério, separando diferença de método de diferença de dados, e as perguntas que a vigilância precisa responder para o método deixar de ser provisório. O script de comparação não muda o painel."
```

---

### Task 3: Registrar o estado no roadmap e na #30

Mesma branch da Tarefa 2.

**Files:**
- Modify: `docs/analise/2026-11-analise-e-roadmap.md:1111` (item 6 da §7.6) e `:1012` (ponto 11 da §7.2)

- [ ] **Step 1: Roadmap.** No item 6 e no ponto 11, acrescentar: "D1–D6 implementados (PRs #66, #67, #69 e
  a correção de D6); material para a vigilância em `docs/analise/2026-12-validacao-canal-endemico.md`;
  aguarda a validação". Conferir com `grep -n "validacao-canal-endemico" docs/analise/2026-11-analise-e-roadmap.md`
  (2 linhas).

- [ ] **Step 2: Rodar `uv run pytest && uv run ruff check .`; commit**

```bash
git add docs/analise/2026-11-analise-e-roadmap.md
git commit -m "Registra no roadmap que o canal endêmico aguarda só a validação" -m "As decisões D1-D6 da #30 estão no painel; o roadmap passa a apontar para o material que a vigilância vai usar na validação."
```

- [ ] **Step 3: Comentário na #30 — só se o usuário pedir.** Texto curto: o que está implementado, a correção
  de D6, o link do documento da Tarefa 2 e as perguntas abertas. A #30 **não** é fechada.

---

## Fora deste plano

- **Raiz da divergência de D6 em `processar.py`**: o mesmo lote vazio também grava `confirmado = True`, então,
  na contagem "confirmados", fichas ainda sem classificação de um agravo que classifica contam como
  confirmadas. Corrigir isso muda a regra epidemiológica, os números da tela e exige reprocessar os dados:
  decidir à parte (abrir issue).
- **Supressão de contagens menores que 5** (#53): decisão do grupo, não desta issue. Os casos que ela precisa
  cobrir (inclusive os números da área na tela Exige atenção) ficam listados na seção 4 do documento da Tarefa 2.
- **Agravo com a coluna de classificação sempre vazia**: a regra da Tarefa 1 não o distingue de "arquivo ainda
  sem classificação"; depende da resposta da vigilância.
- **Fechar #46 e #47**: os PRs já entraram; fechar ou manter abertas até a validação é decisão do usuário.
