# Dashboard SINAN

Painel para explorar os dados de **doenças e agravos de notificação (SINAN)** do Ministério da
Saúde/DATASUS: curva epidêmica por semana epidemiológica, mapa de incidência por município,
perfil dos casos (idade, sexo, raça/cor), evolução, letalidade e exportação para Excel.

**Funciona sem internet.** A internet só é necessária para instalar e para baixar ou atualizar
os dados. Depois disso, tudo fica salvo no computador.

---

## Como usar (Windows)

| Passo | O que fazer | Precisa de internet? |
|---|---|---|
| 1 | Dê dois cliques em **`INSTALAR.bat`** (só na primeira vez) | Sim |
| 2 | Dê dois cliques em **`ABRIR_DASHBOARD.bat`**. O painel abre no navegador | Não |
| 3 | No menu da esquerda, vá em **⬇️ Baixar dados**, escolha UF, doenças e anos e clique em *Baixar e processar* | Sim |
| 4 | Volte ao **📊 Painel** e use os filtros | Não |

Para fechar o dashboard, feche a janela preta que abriu junto.

> A configuração inicial é **Roraima**, com dengue, chikungunya e zika dos últimos anos. Pode mudar
> tudo na tela *Baixar dados*.
>
> Com os 6 anos da configuração inicial, a faixa esperada da curva semanal tem no máximo 5 anos de
> histórico e some se um deles tiver muito mais casos que os outros. Ela usa até 7 anos anteriores ao ano
> escolhido e precisa de pelo menos 5, sem os anos com muito mais casos; baixar 9 anos dá esses 7.

### Levar para outro computador sem internet

Instale e baixe os dados em um computador com internet. Depois copie a pasta `dados/` para a mesma
pasta do projeto no outro computador, que também precisa ter rodado o `INSTALAR.bat` uma vez.

### Atualizar os dados

Os dados dos anos recentes são **preliminares** e o DATASUS os atualiza com frequência. Na tela
*Baixar dados*, clique em **Consultar o que existe no DATASUS**: a tabela "Dados no computador"
mostra o que tem versão nova. Depois clique em *Baixar e processar*, que só baixa o que mudou.

Também dá para atualizar sem abrir o painel, com dois cliques em `ATUALIZAR_DADOS.bat`. Ele usa a
última configuração escolhida.

---

## O que tem no painel

- **Indicadores:** notificações, casos confirmados, incidência por 100 mil habitantes, óbitos,
  letalidade e hospitalizações.
- **📈 Evolução no tempo:** curva epidêmica por semana epidemiológica comparando os anos, mais os
  totais por ano e por mês. As últimas 4 semanas até a data dos dados aparecem sombreadas, porque ainda
  recebem fichas atrasadas. Para dengue, chikungunya e zika com um município escolhido, um link
  leva à página do município no InfoDengue (nível de alerta e estimativa das últimas semanas).
- **🗺️ Mapa e municípios:** mapa de incidência, de incidência suavizada (que aproxima da média os municípios pequenos) ou de número de casos e ranking dos municípios.
- **👥 Perfil dos casos:** pirâmide etária, raça/cor, classificação final, evolução e critério de
  confirmação. No modo local, também a proporção de pessoas indígenas (total e por município,
  com as cidades na fronteira indicadas), os casos em imigrantes (só na tuberculose, a única ficha com essa
  pergunta) e os casos com provável infecção fora do Brasil, por país.
- **⚠️ Exige atenção esta semana:** para cada agravo baixado, se a última semana epidemiológica está acima
  da faixa histórica, com os municípios acima e as fichas em aberto há mais de 60 dias.
- **✅ Qualidade dos dados:** percentual de casos notificados, digitados, investigados e
  encerrados dentro do prazo, com o número de fichas avaliáveis. No painel instalado, também por unidade
  notificadora (nome e código CNES), com as fichas em aberto há mais de 60 dias e exportação para Excel.
- **🔀 Tabulação cruzada:** casos por duas variáveis à escolha (município × semana, faixa etária ×
  evolução...), com totais e exportação em CSV. Só no modo local.
- **📄 Dados e exportação:** tabela dos registros e exportação para Excel ou CSV.
- **🔎 Outras variáveis** (seção "Avançado", no fim do menu): qualquer campo da ficha de
  notificação (sinais, sintomas, exames, escolaridade...), com os rótulos oficiais do TabNet.

**Filtros:** doença, anos, UF, municípios, residência ou local de notificação, confirmados,
prováveis ou todas as notificações, sexo e faixa etária. **Limpar todos os filtros** volta ao recorte de quem
abre o painel pela primeira vez. O rodapé mostra a data do arquivo do DATASUS de cada ano do período
(em "Exige atenção esta semana", que não usa o agravo nem o período escolhidos, a data do arquivo mais recente
usado aparece em cada agravo).

Em **Favoritos**, dá para salvar os filtros escolhidos com um nome e abrir de novo com um clique. Eles ficam
guardados só no navegador.

Na tela **ℹ️ Sobre os dados** estão as definições de cada número (confirmado, óbito, letalidade,
incidência, incidência suavizada, semana epidemiológica) e os cuidados de interpretação.

---

## De onde vêm os dados

| Dado | Fonte |
|---|---|
| Notificações (microdados anonimizados) | FTP do DATASUS, `ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS` (pastas FINAIS e PRELIM) |
| Síndrome respiratória aguda grave (SRAG), só no modo local | SIVEP-Gripe no OpenDataSUS, `dadosabertos.saude.gov.br/dataset/srag-2019-a-2026` (um Parquet nacional por ano) |
| Rótulos das variáveis | Arquivos `.def`/`.cnv` do tabulador TabNet do SINAN (pasta `referencia/tabnet`) |
| Nomes dos países | Tabela `paisnet.dbf` do mesmo tabulador (`referencia/tabnet/paisnet.cnv`) |
| Municípios, população e mapa | IBGE: localidades, estimativas anuais (tabela 6579), Censo 2022 e malha municipal (pasta `referencia`) |
| Regionais de saúde | Base territorial do DATASUS (`referencia/regionais_saude.csv`); a divisão atual vale para todos os anos |
| Nomes das unidades de saúde, só no modo local | Cadastro Nacional de Estabelecimentos de Saúde (CNES), dados abertos do Ministério da Saúde, `cnes_estabelecimentos_csv.zip` (`referencia/unidades_cnes.csv.gz`, arquivo de 23/12/2026) |
| População por sexo e faixa etária (2015 a 2026) | Estimativas do DATASUS por município, sexo e idade, as mesmas do TabNet, `ftp.datasus.gov.br/dissemin/publicos/IBGE/POPSVS` (`referencia/populacao_sexo_idade.csv.gz`, gerado por `scripts/gerar_referencias.py populacao_sexo_idade`) |

**Atualize a população por sexo e idade todo ano.** O arquivo só cobre os anos de `ANOS_SEXO_IDADE`
em `scripts/gerar_referencias.py`. Com filtro de sexo ou faixa etária num período fora deles (por
exemplo, os dados de 2027 que entram em janeiro), o painel não calcula a incidência. Quando o DATASUS
publicar o arquivo do ano novo em `IBGE/POPSVS`, aumente o fim de `ANOS_SEXO_IDADE` e rode
`uv run python scripts/gerar_referencias.py populacao_sexo_idade`.

**Atualize os nomes das unidades de vez em quando** (uma vez por ano basta) com
`uv run python scripts/gerar_referencias.py unidades`, que baixa cerca de 57 MB, e troque a data acima e a
da tela "Sobre os dados". A tabela guarda só o código e o nome atual, inclusive das unidades desativadas.
Os nomes de profissionais autônomos, consultórios, clínicas, laboratórios e serviços de exames particulares
foram retirados, porque muitos levam o nome da pessoa que atende. Ainda pode sobrar nome de pessoa em nome de unidade.

Os arquivos do DATASUS são **nacionais** (um por doença por ano). O programa baixa o arquivo, guarda
só as UFs escolhidas (por residência **ou** notificação) e apaga o original.

**Observações importantes**

- Os arquivos de **dengue** do DATASUS não incluem os casos descartados. Para dengue, "todas as
  notificações" equivale a casos prováveis.
- Na **Amazônia Legal**, a malária é notificada no SIVEP-Malária, não no SINAN.
- A **SRAG** vem do SIVEP-Gripe, não do SINAN: só casos internados ou óbitos, e os anos recentes mudam
  toda semana. Não aparece no modo publicado. Baixe com `--agravos SRAG`. Se o FTP do DATASUS ou o
  OpenDataSUS estiver fora do ar, a outra fonte continua atualizando.
- Para validar números, compare com o TabNet: <http://tabnet.datasus.gov.br>.

---

## Para desenvolvedores

```
iniciar.py           sobe o servidor local (FastAPI + Uvicorn) e abre o navegador
baixar_dados.py      download e tratamento pelo terminal
sinan/
  api/               servidor do painel (FastAPI)
    app.py           monta a aplicação: rotas, erros, arquivos da interface, segurança
    rotas/           um arquivo por tela: meta, painel, variaveis, tabulacao, registros, dados
    filtros.py       filtros da URL (dependência ctx: Filtros)
    servicos.py      cálculos usados por mais de uma rota
    privacidade.py   corte das contagens de 1 a 4 no site publicado (variáveis sensíveis e, em HIV, aids e sífilis, total por município)
    tarefa.py        download em segundo plano · cache.py · seguranca.py · respostas.py
  consultas.py       consultas DuckDB direto nos Parquet
  download.py        FTP do DATASUS (com retomada de download)
  dbc.py             descompressor de .dbc (tradução do blast.c, licença zlib, acelerado com Numba)
  dbf.py             leitor rápido de DBF com filtro por UF (numpy)
  processar.py       .dbc -> Parquet + colunas derivadas
  tabnet.py          leitura dos rótulos oficiais (.def/.cnv)
  rotulos.py         nomes amigáveis das variáveis e "Não informado"
  agravos.py         catálogo das doenças e regras de confirmação
  pipeline.py        junta download + tratamento
web/                 interface: HTML, CSS e módulos JavaScript nativos (sem build), Plotly local
  js/main.js         ponto de entrada
  js/roteador.js     monta a tela atual
  js/nucleo/         estado, filtros, API, utilidades
  js/componentes/    filtros, indicadores, gráficos, cabeçalho, avisos...
  js/paginas/        uma tela por arquivo
  css/main.css       importa os estilos na ordem: base/ (cores do tema, estrutura), componentes/, paginas/
                     e, por último, impressao.css (regras de impressão e PDF de todas as telas)
tests/               testes automáticos (pytest), com uma amostra real de .dbc em tests/fixtures
referencia/          municípios, regionais de saúde, população, mapa e rótulos (já vêm prontos)
scripts/gerar_referencias.py   regenera a pasta referencia/
scripts/atualizar_servidor.sh  atualização dos dados do painel publicado (roda no container)
scripts/painel.sh   gerencia o painel publicado (status, iniciar, atualizar-dados, implantar...)
Dockerfile, compose.yaml, deploy/caddy/   painel publicado com Docker (veja "Publicar com Docker")
dados/               criado ao baixar (não vai para o git)
```

- Python **3.12**. O `uv` instala a versão certa sozinho.
- Instalar tudo, inclusive as ferramentas de desenvolvimento: `uv sync`.
- Rodar: `uv run python iniciar.py`, ou
  `uv run python baixar_dados.py --agravos DENG CHIK --anos 2020-2025 --ufs RR`.
  Use `--listar` para ver os códigos das doenças.
- Testes e qualidade: `uv run pytest` e `uv run ruff check .`.
- Documentação interativa da API: com o painel aberto, acesse `/api/docs` (precisa de internet só
  para carregar o visual dessa página).
- **Nova rota na API:** crie a função em `sinan/api/rotas/<assunto>.py` com `@router.get(...)`. Para
  receber os filtros do painel, use o parâmetro `ctx: Filtros`. Um arquivo novo de rotas precisa
  entrar em `ROUTERS` (`sinan/api/rotas/__init__.py`).
- **Nova tela:** crie `web/js/paginas/<tela>.js` exportando `montar(raiz, pedido)` e registre-a em
  `PAGINAS` (`web/js/nucleo/estado.js`) e em `MONTADORES` (`web/js/roteador.js`). Se a tela tiver estilos próprios,
  crie `web/css/paginas/<tela>.css` e acrescente o `@import` em `web/css/main.css`.
- Cada Parquet tem **todas as colunas originais** da ficha (em maiúsculas, como texto) e as colunas
  derivadas em minúsculas (`data_notificacao`, `sem_epi`, `faixa_etaria`, `situacao`, `confirmado`,
  `obito`, ...). Dá para analisar direto com pandas ou DuckDB.
- **Segurança do servidor local:** ele só escuta em `127.0.0.1`, só aceita `Host` localhost, recusa
  pedidos com `Origin` de outro site e só aceita POST com JSON. Assim, uma página aberta no navegador
  não consegue disparar downloads nem apagar dados. No modo publicado, aceita também os domínios de
  `SINAN_HOSTS` e só pedidos de leitura (veja "Publicar com Docker").
- **Licenças:** só dependências permissivas (MIT, BSD, Apache, zlib). Por isso o leitor de `.dbc` é
  próprio, em vez do `pyreaddbc` (AGPL). O que já vem na imagem base do Docker (por exemplo `bash`,
  `glibc`, `busybox`, `util-linux`/`flock`) e o `shellcheck`, que não vai para a imagem, foram aceitos
  pelo grupo como exceção (detalhes no `CLAUDE.md`).
- Nunca versione o `.env` (já está no `.gitignore`).

## Publicar com Docker

O mesmo painel pode virar um site aberto, **só de leitura e só com números agregados**. Nesse modo não
existem as telas "Dados e exportação" e "Atualizar dados", nenhuma ficha individual sai do servidor (só o
resumo por município é exportado) e os dados são atualizados por uma tarefa agendada. O uso no computador
com os arquivos `.bat` não muda e não precisa de Docker.

No servidor (a VPS do grupo PRISM, fora da infraestrutura da UFRR) tudo roda com Docker Compose: o painel, o Caddy (que cuida do
HTTPS e é a única porta aberta) e a atualização dos dados. O script `scripts/painel.sh` faz todo o
gerenciamento.

**O que o servidor precisa**

- Docker com o Compose v2, ligado na inicialização (`sudo systemctl enable docker`), para o painel voltar
  sozinho depois de reiniciar a máquina; e o `git`;
- um domínio (ex.: `painel.prism.ufrr.br`) com o DNS apontando para o servidor **antes** de ligar o painel,
  senão o certificado HTTPS não é emitido;
- portas 80 e 443 abertas para a internet e saída liberada para `ftp.datasus.gov.br`;
- o usuário que roda o script no grupo `docker` (isso equivale a ser administrador do servidor: escolha bem
  quem entra nele).

**Instalar**

```
git clone https://github.com/Rosialdo/Dashboard-SINAN.git
cd Dashboard-SINAN
cp .env.exemplo .env          # e troque SINAN_HOSTS pelo domínio do painel
scripts/painel.sh conferir    # confere se a máquina está pronta (veja abaixo)
scripts/painel.sh iniciar
scripts/painel.sh conferir    # de novo, agora com o teste do FTP do DATASUS
scripts/painel.sh atualizar-dados
```

**Antes da primeira implantação**, o `scripts/painel.sh conferir` olha a máquina e escreve uma linha por
item: arquitetura, versões do Docker (24 ou mais) e do Compose (2.20 ou mais), se o Docker liga sozinho,
memória (os limites somam 3,25 GB), espaço em disco, fuso do relógio, quem está no grupo `docker`, se o
domínio aponta para esta máquina no DNS, se as portas 80 e 443 estão livres e se o FTP do DATASUS responde.
Resolva toda linha `FALHA` antes do `iniciar`; leia as linhas `AVISO` e decida. O teste do FTP só roda
depois que a imagem existe (depois do primeiro `iniciar`) e cria a rede e o volume de dados do projeto,
ainda vazios. O comando não instala nem muda nada além disso.

O script não consegue ver de dentro da máquina, e é preciso conferir à mão no painel do provedor da VPS: as portas
80 e 443 abertas no firewall do provedor, a saída para o Let's Encrypt (certificado HTTPS) e se existe
um proxy na frente da VPS. Se existir, o limite de pedidos veria um IP só para todo mundo e o HTTPS
talvez termine nele: avise o grupo antes de publicar. Depois da primeira atualização de dengue, confira o
pico de memória com `docker stats`.

A primeira atualização baixa os arquivos nacionais de dengue, chikungunya e zika dos últimos 9 anos
(o canal endêmico usa até 7 anos de histórico; de dezenas a centenas de MB por ano no caso da dengue) e pode levar horas. O painel fica no ar enquanto isso.

**Comandos do `scripts/painel.sh`**

| Comando | O que faz |
|---|---|
| `status` | mostra se o painel está no ar, o uso de CPU e memória, o tamanho dos dados e a data da última atualização |
| `iniciar` / `parar` / `reiniciar` | liga, desliga (os dados ficam guardados) e reinicia relendo o `.env` |
| `logs [painel\|proxy] [-f]` | últimas mensagens; `-f` continua acompanhando |
| `atualizar-dados [--forcar]` | baixa os dados agora; `--forcar` baixa tudo de novo. Duas atualizações nunca rodam ao mesmo tempo |
| `implantar` | baixa a versão nova do código (branch do `SINAN_RAMO`), troca o painel e, se ele não ficar saudável, volta para a versão anterior do painel. A volta não desfaz mudanças no `compose.yaml` nem no `deploy/caddy/Caddyfile`: essas se voltam à mão, com o `git` |
| `conferir` | confere se a máquina está pronta para o painel (rode antes da primeira implantação); não precisa do painel ligado |
| `ajuda` | lista os comandos |

O script sai com código 0 quando deu tudo certo e com outro número quando algo falhou. Um monitoramento
pode rodar `scripts/painel.sh status` de tempos em tempos e avisar quando o código não for 0.

**Atualização semanal**, toda segunda às 3h (no relógio do servidor), com `crontab -e`:

```
0 3 * * 1 /caminho/do/Dashboard-SINAN/scripts/painel.sh atualizar-dados > /dev/null
```

O painel mostra os dados novos sem reiniciar. Os erros chegam pelo e-mail do cron, se o servidor tiver
um configurado; quando a atualização falha, o script manda junto as últimas linhas do registro. O registro completo, com a hora de Boa Vista, fica no volume de dados:

```
docker compose run --rm --no-deps --entrypoint tail atualizar -n 50 /dados/atualizacao.log
```

Os logs dos containers ficam limitados a 30 MB por serviço e não guardam o IP de quem consulta.

**Configuração (`.env`)**

| Variável | Exemplo | Para quê |
|---|---|---|
| `SINAN_HOSTS` | `painel.prism.ufrr.br` | domínio do painel: um só, sem `https://`, sem porta e sem aspas. Obrigatória |
| `SINAN_RAMO` | `main` | branch usada pelo `implantar`: `main` ou `develop` |

O `compose.yaml` já define o resto: `SINAN_MODO=publico` (liga o modo publicado) e `SINAN_DADOS=/dados`
(pasta dos dados, num volume do Docker). Fora do Docker, as mesmas três variáveis `SINAN_MODO`,
`SINAN_HOSTS` e `SINAN_DADOS` funcionam do mesmo jeito.

**Limite de pedidos.** O proxy (`deploy/caddy/Caddyfile`) limita quantos pedidos cada visitante (cada IP) faz,
para que uma pessoa ou um robô não deixe o painel lento para todos. Quem passa do limite recebe a mensagem "Muitos
pedidos em pouco tempo" e pode tentar de novo depois de alguns segundos.

| O que conta | Limite por IP |
|---|---|
| consultas (`/api/...`) | 100 a cada 10 s |
| o resto do site (página, estilos, scripts, gráficos) | 300 a cada 10 s; uma carga da página faz 66 pedidos |
| conexão lenta | cortada se o pedido não chegar inteiro em 10 s, ou parada por mais de 2 min |
| tamanho | cabeçalhos até 16 KB e corpo até 1 MB |

Várias pessoas atrás do mesmo IP (a rede de uma secretaria, a internet do celular) dividem o mesmo limite; os
valores aguentam umas 4 pessoas abrindo a página nos mesmos 10 segundos. Se alguém reclamar de bloqueio, aumente o `events` da zona no
`Caddyfile` e rode `scripts/painel.sh reiniciar`. O limite funciona por visitante porque o provedor da VPS não
põe proxy na frente dela e o domínio só tem endereço IPv4 (conferido em 14/12/2026). Se um dia o domínio ganhar
endereço IPv6 (registro AAAA), confira se o Caddy enxerga o IP de cada visitante: com a rede do Docker só em
IPv4, todos os visitantes em IPv6 apareceriam com o mesmo IP e dividiriam um único limite. Ataques vindos de
milhares de IPs não se resolvem aqui: exigem proteção no provedor.

**Cópias de segurança.** Não copie a pasta de dados: ela se refaz pelo DATASUS, e restaurar só parte dela
pode deixar o painel vazio. Guarde o `.env` (é o único arquivo que só existe no servidor); o
`compose.yaml` e o `deploy/caddy/Caddyfile` vêm do git. Para restaurar: clone o projeto, coloque o `.env`
de volta, rode `scripts/painel.sh iniciar` e `scripts/painel.sh atualizar-dados --forcar`. Os
certificados HTTPS se refazem sozinhos, mas não apague o volume deles sem motivo: o Let's Encrypt limita
quantos certificados novos um domínio recebe por semana.

## Licença

MIT. Os dados são públicos, do Ministério da Saúde e do IBGE.
