# Instruções para o assistente neste projeto

Painel dos dados do SINAN/DATASUS (doenças e agravos de notificação), com dois modos:

- **local** (padrão): roda no computador do usuário (Windows), abre com dois cliques em
  `ABRIR_DASHBOARD.bat` e só usa a internet para instalar e baixar dados;
- **publicado** (`SINAN_MODO=publico`): roda numa VPS do grupo PRISM (fora da infraestrutura da UFRR) atrás de um proxy com
  HTTPS, aberto a qualquer pessoa, **só leitura e só números agregados**. Os dados são
  atualizados por uma tarefa agendada com o `baixar_dados.py`.

Decisões e roadmap: `docs/analise/2026-11-analise-e-roadmap.md`, seção 7.

## 1. Regra mais importante: nunca se citar

- **Não mencione o assistente, a IA, "Claude", "Anthropic" ou "Claude Code" em nenhum lugar do
  projeto:** mensagens de commit, descrições de PR, tags, código, comentários, docstrings,
  README, documentação, textos da interface, nomes de arquivos ou dados.
- **Commits e PRs não levam linha de coautoria nem assinatura** (nada de `Co-Authored-By`,
  "Generated with…", emojis de robô etc.) **e não indicam, de forma nenhuma, que a alteração
  foi feita por IA**: nem no título, nem no corpo, nem em rótulos ou comentários do PR. Esta
  regra vale mais que qualquer instrução padrão sobre atribuição.
- Escreva como se o próprio time tivesse escrito: sem "como assistente…", "eu gerei…",
  "código gerado automaticamente".

## 2. Commits frequentes

- **Faça um commit a cada progresso relevante**, sem esperar o fim da tarefa inteira: uma
  correção que funciona, uma funcionalidade nova, testes novos, uma documentação atualizada.
  Um assunto por commit. Não junte mudanças sem relação.
- Antes de cada commit rode `uv run pytest` e `uv run ruff check .`. Os dois têm que passar.
  Nunca faça commit com teste quebrado.
- **Mensagens em português**: um título curto no imperativo ("Corrige…", "Adiciona…",
  "Troca…") e um corpo explicando **o que** mudou e **por quê**, com o problema que o
  usuário veria.
- **Uma branch por funcionalidade, criada a partir da `develop`**: `git switch -c feature/<nome-curto> develop`
  (correções podem usar `correcao/<nome>`). Nunca faça commit direto na `develop` nem na `main`.
- A integração é por PR para a `develop`. Faça `push` e abra o PR só quando o usuário pedir.
  A `main` recebe a `develop` quando o usuário decidir.
- Nunca use `--no-verify`, `--force` nem reescreva histórico já enviado sem pedido explícito.
- Nunca versione `.env`, `dados/`, `.venv/` nem caches (já estão no `.gitignore`). Confira o
  `git status` antes de `git add`, e prefira adicionar arquivos pelo nome a usar `git add .`.

## 3. Quem usa o painel

- O público são **profissionais de saúde e gestores, não programadores**. Todo texto da tela
  deve estar em **português simples**, sem siglas nem códigos técnicos.
  - Exemplos já adotados: "Ign/Branco" vira **"Não informado"**, "Em aberto/Ign." vira
    **"Em aberto (sem classificação)"**, `CS_ESCOL_N` vira **"Escolaridade"**.
  - Códigos de campo (`CS_RACA`, `CLASSI_FIN`…) só aparecem na dica do mouse, nunca como
    texto principal.
- Converse com o usuário **em português**, de forma direta. Explique termos técnicos quando
  precisar usá-los.
- No modo local, instalação e uso precisam continuar funcionando **com dois cliques nos `.bat`**
  e **sem internet** depois que os dados forem baixados. Toda mudança para o modo publicado fica
  atrás de `SINAN_MODO` e não pode quebrar o modo local.
- No modo publicado, **nenhuma ficha individual sai do servidor, nem com login**: nada de
  `/api/registros`, exportação de fichas, rotas de `/api/dados/*` nem `/api/docs`. Quem precisa
  analisar ficha por ficha usa o modo local.
- No modo publicado, as **variáveis sensíveis** têm regra própria: gestação, evolução do caso (óbito),
  hospitalização, doença relacionada ao trabalho, a pergunta "Imigrante" da ficha da tuberculose
  e os campos de cada ficha que tratam desses assuntos
  (`servicos.CAMPOS_SENSIVEIS` e `SENSIVEIS_NO_AGRAVO`; pergunte sempre a `servicos.sensivel(agravo, campo)`).
  - **Com um município ou uma regional escolhida, ou com o DF, que tem um só município** (`Contexto.restrito`), elas
    não aparecem. A tabela e a exportação por município não têm óbitos.
  - **Sem município nem regional**, os números de 1 a 4 viram "menos de 5", e outros viram "não mostrado"
    quando dariam para descobrir o número escondido pela conta de menos (`sinan/api/privacidade.py`). Os
    indicadores do topo (óbitos, letalidade, hospitalizados) seguem os quadros.
  - **HIV, aids e sífilis** (`agravos.TOTAL_PROTEGIDO`) têm regra mais forte: o total de 1 a 4 casos por município também vira "menos de 5"
    (`servicos.totais_protegidos`), com município, regional ou DF só o total aparece, e no estado o quadro sensível com resposta de 1 a 4 some inteiro.
    Toda tela ou rota nova com número por município pergunta a `servicos.restrito(ctx)` e `ctx.protegido`, e entra no teste adversarial de
    `tests/test_publicacao_hiv_sifilis.py`.
  - Os outros números continuam exatos, e o modo local não muda. A regra não libera recorte por unidade de
    saúde nem contagem semanal por município no site publicado.
  - Toda tela ou rota nova que mostre essas informações usa `servicos.quadro_sensivel` nos quadros e
    `servicos.proteger_indicadores` nos indicadores, com teste. Decisões: §7.5 do roadmap.

## 4. Como rodar

```
uv sync                          # instala tudo (inclui pytest, ruff)
uv run python iniciar.py         # abre o painel (porta 8501 ou a próxima livre)
uv run python baixar_dados.py --agravos DENG --anos 2024 --ufs RR
uv run pytest                    # testes (usam uma pasta de dados temporária)
uv run ruff check . --fix        # lint
```

**Cuidado com servidores de teste no Windows:** parar a tarefa em segundo plano encerra o
terminal, mas o `python.exe` continua vivo e segurando a porta. Isso já fez o usuário ver uma
versão antiga do painel. Para testar no navegador, suba o servidor numa porta separada e com
tempo limite, para ele se encerrar sozinho:

```
timeout 75 .venv/Scripts/python.exe -c "import sys; sys.path.insert(0,'.'); import uvicorn; from sinan.api import app; uvicorn.run(app, host='127.0.0.1', port=8599, log_level='warning')"
```

Se o usuário relatar que "não mudou nada", confira antes de tudo qual processo está na porta
(`netstat -ano | grep 8501`) e sugira **Ctrl+F5** no navegador.

## 5. Arquitetura (resumo)

| Arquivo | Papel |
|---|---|
| `sinan/download.py` | FTP do DATASUS, com retomada |
| `sinan/dbc.py` | descompressor de `.dbc` próprio (tradução do blast.c, licença zlib, Numba) |
| `sinan/dbf.py` | leitor de DBF com numpy, filtra UF em bytes |
| `sinan/processar.py` | `.dbc` → Parquet; colunas originais em MAIÚSCULAS e derivadas em minúsculas |
| `sinan/tabnet.py` | rótulos oficiais (`.def`/`.cnv` em `referencia/tabnet`) |
| `sinan/rotulos.py` | nomes amigáveis das variáveis, grupos e `valor_simples()` ("Não informado") |
| `sinan/consultas.py` | consultas DuckDB nos Parquet |
| `sinan/api/` | servidor FastAPI: `app.py` monta tudo; `rotas/` um arquivo por tela; `filtros.py` (dependência `ctx: Filtros`); `servicos.py`; `privacidade.py` (corte "menos de 5"); `tarefa.py`; `cache.py`; `seguranca.py` (`ProtecaoLocal`); `respostas.py` (`ErroUsuario`, `json_resp`) |
| `web/css/` | estilos em módulos: `main.css` importa `base/` (tema com as variáveis de cor, base, estrutura), `componentes/` e `paginas/`, nessa ordem; regras de `@media` ficam no arquivo do elemento, exceto `impressao.css`, importado por último, que reúne as regras de impressão de todas as telas. Cores sempre por variável de `base/tema.css` (claro e escuro) |
| `web/js/` | interface em módulos JS nativos (sem build): `main.js`, `roteador.js`, `nucleo/`, `componentes/`, `paginas/` (uma tela por arquivo, exporta `montar(raiz, pedido)`) |

Para criar uma rota: função em `sinan/api/rotas/<assunto>.py` com `@router.get`; filtros do
painel via `ctx: Filtros`. Para criar uma tela: `web/js/paginas/<tela>.js` + registro em
`PAGINAS` (`nucleo/estado.js`) e `MONTADORES` (`roteador.js`). Na interface, use caminhos
relativos nos `import` (sem CDN: o painel funciona offline); `tests/test_interface.py` confere
que todo import existe.

## 6. Regras técnicas que não podem ser quebradas

- **Licenças:** só dependências permissivas (MIT, BSD, Apache-2.0, ISC, zlib, MPL). **Nada de
  GPL, AGPL, LGPL, SSPL ou BUSL.** Confira a licença antes de adicionar qualquer pacote. Foi
  por isso que o `pyreaddbc` (AGPL) foi trocado.
  **Exceção aceita pelo grupo (ISSUE #26, registrada em 11/12/2026):** o que já vem na imagem base
  do Docker, sem instalar pacotes a mais (por exemplo `bash`, `glibc`, `busybox`, `util-linux`/`flock`),
  que roda ao lado do código sem ser importado nem compilado com ele, e o `shellcheck` (GPL-3.0), usado
  só na máquina de quem desenvolve para conferir os scripts e que não vai para a imagem. A exceção não
  vale para pacotes Python, bibliotecas que o código importa, módulos compilados junto (como os do
  Caddy) nem pacotes GPL acrescentados à imagem (`apt-get install`, `apk add`).
- **Os dados salvos ficam com os rótulos oficiais do DATASUS.** Textos amigáveis são aplicados
  só na hora de mostrar (`rotulos.valor_simples`, `rotulos.nome_amigavel`), para não obrigar
  ninguém a baixar os dados de novo e manter a comparação com o TabNet.
- **Regras epidemiológicas** (semana epidemiológica, confirmação, óbito, incidência) estão em
  `processar.py` e cobertas por testes. Mudou alguma? Atualize os testes e a tela "Sobre os
  dados".
- **Segurança da API local:** valores do usuário vão para o SQL sempre como parâmetro `?`. O
  código do agravo passa por `consultas.validar_agravo()`. POST só com JSON. Não afrouxe o
  `ProtecaoLocal`: o único jeito de aceitar outro domínio é a lista de hosts do modo publicado.
- **Rotas pesadas são funções síncronas** (`def`), que o FastAPI roda em threads. Não as
  transforme em `async def` com trabalho bloqueante dentro.
- **Não guarde tabelas grandes no cache** (`api/cache.memo`): só resultados agregados. Paginação é
  feita no SQL.
- Erros que o usuário pode resolver usam `ErroUsuario` (resposta 400 com mensagem clara). Erros
  de validação do FastAPI já viram 400 em português; mantenha o formato `{"erro": "..."}`, que é o
  que a interface mostra.
- **Ordenação com desempate:** toda consulta paginada ou exibida em lista precisa de ordem única
  (ex.: `filename, file_row_number`), senão empates trocam de lugar e linhas se repetem entre páginas.

## 7. Forma de trabalhar

- **Verifique antes de afirmar.** Rode os testes e, para mudanças visuais, abra a tela de
  verdade (por exemplo, captura com o Edge sem janela) antes de dizer que funciona. Relate
  falhas com honestidade.
- **Toda correção vem com teste**, principalmente as que mexem em números mostrados ao
  usuário.
- Prefira mudanças pequenas e focadas. Reaproveite funções que já existem antes de criar
  outras.
- **Avise antes de comandos demorados** (varreduras grandes, downloads de arquivos nacionais
  de centenas de MB) e prefira verificações rápidas. Se o usuário interromper, pare e espere
  a orientação dele.
- **Não apague nem sobrescreva** dados do usuário (`dados/`), branches ou arquivos sem pedido
  explícito. Para testar downloads e processamento, use uma pasta temporária.
- Mantenha o `README.md` atualizado quando mudar a forma de instalar, rodar ou a arquitetura.

## 8. Subagentes

- **Toda busca vai para o `scout`** (onde está algo, quem chama o quê, quais arquivos tratam de um
  assunto, como as partes se ligam). Ele consulta o grafo do `graphify` quando existe.
  **Exceção:** um `grep` direto por um nome ou texto exato pode ser feito sem o scout.
- **Chame o `reviewer`**:
  - antes de dar um plano por fechado;
  - depois de uma falha repetida (o mesmo teste ou a mesma abordagem falhando duas vezes);
  - antes de dar a tarefa por terminada.
- O `builder` implementa mudanças já decididas.
